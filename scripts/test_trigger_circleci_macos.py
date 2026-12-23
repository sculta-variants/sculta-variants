#!/usr/bin/env python3
"""Unit tests for scripts/trigger_circleci_macos.py (no live network calls)."""

from __future__ import annotations

import io
import json
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import trigger_circleci_macos as tcm  # noqa: E402

SAMPLE_SHA = "0123456789abcdef0123456789abcdef01234567"
SAMPLE_DEF_ID = "11111111-2222-3333-4444-555555555555"
SAMPLE_APP_SLUG = "circleci/OrgId123/ProjId456"
SAMPLE_GH_SLUG = "gh/sculta-variants/sculta-variants"
FAKE_TOKEN = "CCIPAT_super_secret_test_token_value"


class _FakeResponse:
    def __init__(self, body: dict[str, object], status: int = 200) -> None:
        self._data = json.dumps(body).encode("utf-8")
        self.status = status

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *args: object) -> bool:
        return False


def _http_error(url: str, code: int, body: str) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        url=url,
        code=code,
        msg=f"HTTP {code}",
        hdrs=None,  # type: ignore[arg-type]
        fp=io.BytesIO(body.encode("utf-8")),
    )


class TestTriggerCircleCIMacOS(unittest.TestCase):
    def _run_with_captured_output(self, argv: list[str]) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with (
            mock.patch.dict(tcm.os.environ, {}, clear=True),
            mock.patch.object(tcm.time, "sleep", return_value=None),
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            rc = tcm.run(argv)
        return rc, out.getvalue(), err.getvalue()

    def test_github_app_pipeline_run_polls_to_success(self) -> None:
        calls: list[tuple[str, str, dict[str, object] | None]] = []

        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            method = getattr(req, "get_method")()
            url = getattr(req, "full_url")
            raw_data = getattr(req, "data")
            body = json.loads(raw_data.decode("utf-8")) if raw_data else None
            calls.append((method, url, body))
            if url.endswith(f"/project/{SAMPLE_APP_SLUG}/pipeline/run"):
                return _FakeResponse({"id": "pipe-1", "number": 42, "state": "pending"})
            if url.endswith("/pipeline/pipe-1/workflow"):
                wf_calls = sum(1 for _, u, _ in calls if u.endswith("/pipeline/pipe-1/workflow"))
                status = "running" if wf_calls == 1 else "success"
                return _FakeResponse(
                    {
                        "items": [
                            {
                                "id": "wf-1",
                                "name": "macos-ci",
                                "status": status,
                            }
                        ],
                        "next_page_token": None,
                    }
                )
            if url.endswith("/workflow/wf-1/job"):
                return _FakeResponse(
                    {
                        "items": [
                            {
                                "name": "rust-submodules-macos",
                                "status": "success",
                                "job_number": 9,
                            }
                        ],
                        "next_page_token": None,
                    }
                )
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, out, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_APP_SLUG,
                    "--definition-id",
                    SAMPLE_DEF_ID,
                    "--branch",
                    "ci/circleci-macos-runner",
                    "--git-sha",
                    SAMPLE_SHA,
                ]
            )

        self.assertEqual(rc, 0, err)
        self.assertEqual(calls[0][0], "POST")
        self.assertEqual(
            calls[0][1], f"{tcm.API_BASE}/project/{SAMPLE_APP_SLUG}/pipeline/run"
        )
        self.assertEqual(
            calls[0][2],
            {
                "definition_id": SAMPLE_DEF_ID,
                "config": {"branch": "ci/circleci-macos-runner"},
                "checkout": {"branch": "ci/circleci-macos-runner"},
                "parameters": {"run_macos_ci": True, "git_sha": SAMPLE_SHA},
            },
        )
        self.assertIn("rust-submodules-macos: success", out)
        self.assertIn(f"/pipelines/{SAMPLE_APP_SLUG}/42/workflows/wf-1/jobs/9", out)
        self.assertNotIn(FAKE_TOKEN, out + err)

    def test_legacy_gh_slug_uses_pipeline_endpoint_without_definition_id(self) -> None:
        calls: list[tuple[str, str, dict[str, object] | None]] = []

        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            method = getattr(req, "get_method")()
            url = getattr(req, "full_url")
            raw_data = getattr(req, "data")
            body = json.loads(raw_data.decode("utf-8")) if raw_data else None
            calls.append((method, url, body))
            if url.endswith(f"/project/{SAMPLE_GH_SLUG}/pipeline"):
                return _FakeResponse({"id": "pipe-2", "number": 7, "state": "pending"})
            if url.endswith("/pipeline/pipe-2/workflow"):
                return _FakeResponse(
                    {
                        "items": [{"id": "wf-2", "name": "macos-ci", "status": "success"}],
                        "next_page_token": None,
                    }
                )
            if url.endswith("/workflow/wf-2/job"):
                return _FakeResponse({"items": [], "next_page_token": None})
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, out, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_GH_SLUG,
                    "--branch",
                    "main",
                    "--git-sha",
                    SAMPLE_SHA,
                ]
            )

        self.assertEqual(rc, 0, err)
        self.assertEqual(calls[0][1], f"{tcm.API_BASE}/project/{SAMPLE_GH_SLUG}/pipeline")
        self.assertEqual(
            calls[0][2],
            {
                "branch": "main",
                "parameters": {"run_macos_ci": True, "git_sha": SAMPLE_SHA},
            },
        )
        self.assertIn("pipe-2", out)

    def test_tag_ref_type_sends_tag_field(self) -> None:
        captured: dict[str, object] = {}

        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            url = getattr(req, "full_url")
            if url.endswith("/pipeline/run"):
                captured["body"] = json.loads(getattr(req, "data").decode("utf-8"))
                return _FakeResponse({"id": "pipe-tag", "number": 1})
            if url.endswith("/pipeline/pipe-tag/workflow"):
                return _FakeResponse(
                    {"items": [{"id": "wf-t", "name": "macos-ci", "status": "success"}]}
                )
            if url.endswith("/workflow/wf-t/job"):
                return _FakeResponse({"items": []})
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, _, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_APP_SLUG,
                    "--definition-id",
                    SAMPLE_DEF_ID,
                    "--ref-type",
                    "tag",
                    "--branch",
                    "v1.7.0",
                    "--git-sha",
                    SAMPLE_SHA,
                ]
            )

        self.assertEqual(rc, 0, err)
        body = captured["body"]
        self.assertEqual(body["config"], {"tag": "v1.7.0"})  # type: ignore[index]
        self.assertEqual(body["checkout"], {"tag": "v1.7.0"})  # type: ignore[index]

    def test_config_validation_failures_exit_2(self) -> None:
        cases = [
            (["--project-slug", SAMPLE_GH_SLUG, "--branch", "main"], "CIRCLECI_API_TOKEN"),
            (["--token", FAKE_TOKEN, "--branch", "main"], "gh variable set CIRCLECI_PROJECT_SLUG"),
            (["--token", FAKE_TOKEN, "--project-slug", "invalid/slug", "--branch", "main"], "invalid CIRCLECI_PROJECT_SLUG"),
            (["--token", FAKE_TOKEN, "--project-slug", SAMPLE_APP_SLUG, "--branch", "main"], "gh variable set CIRCLECI_PIPELINE_DEFINITION_ID"),
            (["--token", FAKE_TOKEN, "--project-slug", SAMPLE_GH_SLUG, "--branch", "main", "--git-sha", "not-a-sha"], "invalid CIRCLECI_GIT_SHA"),
        ]
        for argv, expected in cases:
            with self.subTest(expected=expected):
                rc, out, err = self._run_with_captured_output(argv)
                self.assertEqual(rc, 2)
                self.assertIn(expected, err)
                self.assertNotIn(FAKE_TOKEN, out + err)

    def test_errored_pipeline_exits_1_immediately(self) -> None:
        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            url = getattr(req, "full_url")
            if url.endswith("/pipeline"):
                return _FakeResponse({"id": "pipe-err", "number": 3})
            if url.endswith("/pipeline/pipe-err/workflow"):
                return _FakeResponse({"items": []})
            if url.endswith("/pipeline/pipe-err"):
                return _FakeResponse(
                    {
                        "id": "pipe-err",
                        "state": "errored",
                        "errors": [{"type": "config", "message": "bad yaml"}],
                    }
                )
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, _, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_GH_SLUG,
                    "--branch",
                    "main",
                    "--timeout-sec",
                    "600",
                ]
            )

        self.assertEqual(rc, 1)
        self.assertIn("errored", err)
        self.assertIn("bad yaml", err)

    def test_failed_workflow_prints_jobs_and_exits_1(self) -> None:
        calls = 0

        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            nonlocal calls
            url = getattr(req, "full_url")
            if url.endswith("/pipeline"):
                return _FakeResponse({"id": "pipe-fail", "number": 11})
            if url.endswith("/pipeline/pipe-fail/workflow"):
                calls += 1
                status = "failing" if calls == 1 else "failed"
                return _FakeResponse(
                    {"items": [{"id": "wf-f", "name": "macos-ci", "status": status}]}
                )
            if url.endswith("/workflow/wf-f/job"):
                return _FakeResponse(
                    {
                        "items": [
                            {
                                "name": "rust-submodules-macos",
                                "status": "failed",
                                "job_number": 5,
                            }
                        ]
                    }
                )
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, out, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_GH_SLUG,
                    "--branch",
                    "main",
                ]
            )

        self.assertEqual(rc, 1)
        self.assertIn("failing", out)
        self.assertIn("rust-submodules-macos: failed", out)
        self.assertNotIn(FAKE_TOKEN, out + err)

    def test_transient_503_recovers_and_exhaustion_fails(self) -> None:
        attempts = 0

        def fake_urlopen_recover(req: object, timeout: float = 30.0) -> _FakeResponse:
            nonlocal attempts
            url = getattr(req, "full_url")
            if url.endswith("/pipeline"):
                return _FakeResponse({"id": "pipe-rec", "number": 2})
            if url.endswith("/pipeline/pipe-rec/workflow"):
                attempts += 1
                if attempts == 1:
                    raise _http_error(url, 503, "temporary outage")
                return _FakeResponse(
                    {"items": [{"id": "wf-r", "name": "macos-ci", "status": "success"}]}
                )
            if url.endswith("/workflow/wf-r/job"):
                return _FakeResponse({"items": []})
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(
            tcm.urllib.request, "urlopen", side_effect=fake_urlopen_recover
        ):
            rc, _, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_GH_SLUG,
                    "--branch",
                    "main",
                    "--max-poll-errors",
                    "3",
                ]
            )
        self.assertEqual(rc, 0)
        self.assertIn("Transient poll error (1/3)", err)

        def fake_urlopen_always_503(req: object, timeout: float = 30.0) -> _FakeResponse:
            url = getattr(req, "full_url")
            if url.endswith("/pipeline"):
                return _FakeResponse({"id": "pipe-down", "number": 2})
            raise _http_error(url, 503, "still down")

        with mock.patch.object(
            tcm.urllib.request, "urlopen", side_effect=fake_urlopen_always_503
        ):
            rc, _, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_GH_SLUG,
                    "--branch",
                    "main",
                    "--max-poll-errors",
                    "2",
                ]
            )
        self.assertEqual(rc, 1)
        self.assertIn("exceeded maximum consecutive transient polling errors", err)

    def test_token_redacted_in_error_output(self) -> None:
        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            url = getattr(req, "full_url")
            raise _http_error(url, 401, f"bad token {FAKE_TOKEN}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, out, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_GH_SLUG,
                    "--branch",
                    "main",
                ]
            )

        self.assertEqual(rc, 1)
        self.assertNotIn(FAKE_TOKEN, out + err)
        self.assertIn("[REDACTED]", err)

    def test_startup_404_during_grace_window_retries_and_succeeds(self) -> None:
        wf_calls = 0

        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            nonlocal wf_calls
            url = getattr(req, "full_url")
            if url.endswith(f"/project/{SAMPLE_APP_SLUG}/pipeline/run"):
                return _FakeResponse({"id": "pipe-404", "number": 1, "state": "pending"})
            if url.endswith("/pipeline/pipe-404/workflow"):
                wf_calls += 1
                if wf_calls == 1:
                    raise _http_error(url, 404, '{"message":"Pipeline run not found."}')
                status = "running" if wf_calls == 2 else "success"
                return _FakeResponse(
                    {"items": [{"id": "wf-404", "name": "macos-ci", "status": status}]}
                )
            if url.endswith("/workflow/wf-404/job"):
                return _FakeResponse(
                    {
                        "items": [
                            {
                                "name": "rust-submodules-macos",
                                "status": "success",
                                "job_number": 1,
                            }
                        ]
                    }
                )
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, out, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_APP_SLUG,
                    "--definition-id",
                    SAMPLE_DEF_ID,
                    "--branch",
                    "ci/circleci-macos-runner",
                    "--git-sha",
                    SAMPLE_SHA,
                ]
            )

        self.assertEqual(rc, 0, err)
        self.assertEqual(wf_calls, 3)
        self.assertIn("Waiting for CircleCI pipeline to materialize...", out)
        self.assertIn("rust-submodules-macos: success", out)
        self.assertNotIn(FAKE_TOKEN, out + err)

    def test_persistent_404_past_startup_grace_exits_1(self) -> None:
        def fake_urlopen(req: object, timeout: float = 30.0) -> _FakeResponse:
            url = getattr(req, "full_url")
            if url.endswith(f"/project/{SAMPLE_APP_SLUG}/pipeline/run"):
                return _FakeResponse({"id": "pipe-missing", "number": 1, "state": "pending"})
            if url.endswith("/pipeline/pipe-missing/workflow"):
                raise _http_error(url, 404, '{"message":"Pipeline run not found."}')
            raise AssertionError(f"Unexpected URL: {url}")

        with mock.patch.object(tcm.urllib.request, "urlopen", side_effect=fake_urlopen):
            rc, out, err = self._run_with_captured_output(
                [
                    "--token",
                    FAKE_TOKEN,
                    "--project-slug",
                    SAMPLE_APP_SLUG,
                    "--definition-id",
                    SAMPLE_DEF_ID,
                    "--branch",
                    "ci/circleci-macos-runner",
                    "--startup-grace-sec",
                    "0",
                ]
            )

        self.assertEqual(rc, 1)
        self.assertIn("HTTP 404", err)
        self.assertNotIn(FAKE_TOKEN, out + err)


if __name__ == "__main__":
    unittest.main()
