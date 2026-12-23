#!/usr/bin/env python3
"""Trigger and poll the CircleCI macOS Rust CI pipeline from GitHub Actions.

Supports both GitHub App slugs (`circleci/<org-id>/<project-id>`, requiring
`CIRCLECI_PIPELINE_DEFINITION_ID` and calling `/pipeline/run`) and legacy
OAuth slugs (`gh/<org>/<repo>` or `bb/<org>/<repo>`, calling `/pipeline` when
no definition ID is supplied).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_BASE = "https://circleci.com/api/v2"
SLUG_RE = re.compile(r"^(circleci|gh|bb)/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")
ACTIVE_WORKFLOW_STATUSES = frozenset({"running", "on_hold", "failing"})
TERMINAL_WORKFLOW_STATUSES = frozenset(
    {"success", "failed", "error", "canceled", "unauthorized", "not_run"}
)
ALLOWED_REF_TYPES = frozenset({"branch", "tag"})


class CircleCIError(RuntimeError):
    """Non-retryable CircleCI API or protocol error."""


class NotFoundCircleCIError(CircleCIError):
    """HTTP 404 error (may be transient right after triggering a pipeline)."""


class TransientCircleCIError(RuntimeError):
    """Retryable HTTP 429/5xx or network error during polling."""


def _redact(text: str, token: str) -> str:
    if not token:
        return text
    return text.replace(token, "[REDACTED]")


def _encode_slug(slug: str) -> str:
    return "/".join(urllib.parse.quote(part, safe="") for part in slug.split("/"))


def _api_request(
    method: str,
    path: str,
    token: str,
    payload: dict[str, Any] | None = None,
    timeout_sec: float = 30.0,
) -> dict[str, Any]:
    url = f"{API_BASE}{path}"
    headers = {
        "Circle-Token": token,
        "Accept": "application/json",
        "User-Agent": "sculta-variants-ci/1",
    }
    data: bytes | None = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        msg = _redact(f"HTTP {exc.code} for {method} {path}: {body}", token)
        if exc.code == 404:
            raise NotFoundCircleCIError(msg) from None
        if exc.code == 429 or 500 <= exc.code < 600:
            raise TransientCircleCIError(msg) from None
        raise CircleCIError(msg) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        msg = _redact(f"Network error for {method} {path}: {exc}", token)
        raise TransientCircleCIError(msg) from None

    if not raw.strip():
        return {}
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise CircleCIError(
            _redact(f"Invalid JSON for {method} {path}: {exc}", token)
        ) from None
    if not isinstance(parsed, dict):
        raise CircleCIError(f"Expected JSON object for {method} {path}")
    return parsed


def _get_paginated_items(
    path: str,
    token: str,
    timeout_sec: float = 30.0,
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    page_token: str | None = None
    seen_tokens: set[str] = set()
    while True:
        req_path = path
        if page_token:
            if page_token in seen_tokens:
                raise CircleCIError(f"Repeated pagination token for {path}")
            seen_tokens.add(page_token)
            sep = "&" if "?" in path else "?"
            req_path = f"{path}{sep}page-token={urllib.parse.quote(page_token, safe='')}"
        resp = _api_request("GET", req_path, token, timeout_sec=timeout_sec)
        batch = resp.get("items") or []
        if not isinstance(batch, list):
            raise CircleCIError(f"Expected items list for {req_path}")
        for entry in batch:
            if isinstance(entry, dict):
                items.append(entry)
        next_token = resp.get("next_page_token")
        if not next_token:
            break
        page_token = str(next_token)
    return items


def build_trigger_request(
    slug: str,
    definition_id: str,
    ref_type: str,
    ref_name: str,
    git_sha: str,
) -> tuple[str, dict[str, Any]]:
    encoded_slug = _encode_slug(slug)
    params = {"run_macos_ci": True, "git_sha": git_sha}
    if definition_id:
        path = f"/project/{encoded_slug}/pipeline/run"
        body: dict[str, Any] = {
            "definition_id": definition_id,
            "config": {ref_type: ref_name},
            "checkout": {ref_type: ref_name},
            "parameters": params,
        }
        return path, body
    path = f"/project/{encoded_slug}/pipeline"
    return path, {ref_type: ref_name, "parameters": params}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Trigger and poll CircleCI macOS Rust CI for sculta-variants."
    )
    parser.add_argument("--token", default=os.environ.get("CIRCLECI_API_TOKEN", ""))
    parser.add_argument(
        "--project-slug", default=os.environ.get("CIRCLECI_PROJECT_SLUG", "")
    )
    parser.add_argument(
        "--definition-id",
        default=os.environ.get("CIRCLECI_PIPELINE_DEFINITION_ID", ""),
    )
    parser.add_argument("--branch", default=os.environ.get("CIRCLECI_BRANCH", ""))
    parser.add_argument(
        "--ref-type", default=os.environ.get("CIRCLECI_REF_TYPE", "branch")
    )
    parser.add_argument("--git-sha", default=os.environ.get("CIRCLECI_GIT_SHA", ""))
    parser.add_argument("--timeout-sec", type=float, default=1800.0)
    parser.add_argument("--poll-interval-sec", type=float, default=15.0)
    parser.add_argument("--startup-grace-sec", type=float, default=120.0)
    parser.add_argument("--max-poll-errors", type=int, default=5)
    return parser.parse_args(argv)


def _validate_config(args: argparse.Namespace) -> tuple[str, str, str, str, str, str] | None:
    token = (args.token or "").strip()
    slug = (args.project_slug or "").strip()
    definition_id = (args.definition_id or "").strip()
    ref_name = (args.branch or "").strip()
    ref_type = (args.ref_type or "branch").strip()
    git_sha = (args.git_sha or "").strip()

    if not token:
        print(
            "Error: CIRCLECI_API_TOKEN is required (configure it as a GitHub Actions secret).",
            file=sys.stderr,
        )
        return None
    if not slug:
        print(
            "Error: CIRCLECI_PROJECT_SLUG is not set.\n"
            "Connect the CircleCI GitHub App on sculta-variants/sculta-variants, copy the "
            "project slug from Project Settings -> Overview, and run:\n"
            '  gh variable set CIRCLECI_PROJECT_SLUG -R sculta-variants/sculta-variants --body "<project-slug>"',
            file=sys.stderr,
        )
        return None
    if not SLUG_RE.fullmatch(slug):
        print(
            f"Error: invalid CIRCLECI_PROJECT_SLUG {slug!r}; expected "
            "'circleci/<org-id>/<project-id>', 'gh/<org>/<repo>', or 'bb/<org>/<repo>'.",
            file=sys.stderr,
        )
        return None
    if slug.startswith("circleci/") and not definition_id:
        print(
            "Error: CIRCLECI_PIPELINE_DEFINITION_ID is required for GitHub App "
            "('circleci/...') project slugs.\n"
            "Copy the pipeline definition UUID from Project Settings -> Pipelines, and run:\n"
            '  gh variable set CIRCLECI_PIPELINE_DEFINITION_ID -R sculta-variants/sculta-variants --body "<definition-id>"',
            file=sys.stderr,
        )
        return None
    if ref_type not in ALLOWED_REF_TYPES:
        print(
            f"Error: invalid CIRCLECI_REF_TYPE {ref_type!r}; expected 'branch' or 'tag'.",
            file=sys.stderr,
        )
        return None
    if not ref_name:
        print(
            "Error: CIRCLECI_BRANCH (branch or tag ref name) is required.",
            file=sys.stderr,
        )
        return None
    if git_sha and not SHA_RE.fullmatch(git_sha):
        print(
            f"Error: invalid CIRCLECI_GIT_SHA {git_sha!r}; expected a 40-char hex commit SHA.",
            file=sys.stderr,
        )
        return None
    return token, slug, definition_id, ref_type, ref_name, git_sha


def _print_job_summary(
    slug: str,
    pipeline_number: Any,
    workflows: list[dict[str, Any]],
    token: str,
) -> None:
    for wf in workflows:
        wf_id = str(wf.get("id", ""))
        wf_name = str(wf.get("name", wf_id))
        wf_status = str(wf.get("status", "unknown"))
        print(f"Workflow '{wf_name}' ({wf_id}): {wf_status}", flush=True)
        if not wf_id:
            continue
        try:
            jobs = _get_paginated_items(
                f"/workflow/{urllib.parse.quote(wf_id, safe='')}/job", token
            )
        except (CircleCIError, TransientCircleCIError) as exc:
            print(f"  (failed to list jobs: {_redact(str(exc), token)})", flush=True)
            continue
        for job in jobs:
            job_name = str(job.get("name", "unnamed"))
            job_status = str(job.get("status", "unknown"))
            job_number = job.get("job_number")
            link = ""
            if pipeline_number is not None and job_number is not None:
                link = (
                    f" https://app.circleci.com/pipelines/{slug}/{pipeline_number}"
                    f"/workflows/{wf_id}/jobs/{job_number}"
                )
            print(f"  - {job_name}: {job_status}{link}", flush=True)


def run(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    validated = _validate_config(args)
    if validated is None:
        return 2
    token, slug, definition_id, ref_type, ref_name, git_sha = validated

    trigger_path, trigger_body = build_trigger_request(
        slug=slug,
        definition_id=definition_id,
        ref_type=ref_type,
        ref_name=ref_name,
        git_sha=git_sha,
    )
    try:
        pipeline = _api_request("POST", trigger_path, token, payload=trigger_body)
    except (CircleCIError, TransientCircleCIError) as exc:
        print(
            f"Error triggering CircleCI pipeline: {_redact(str(exc), token)}",
            file=sys.stderr,
        )
        return 1

    pipeline_id = str(pipeline.get("id") or "").strip()
    if not pipeline_id:
        print("Error: CircleCI trigger response missing pipeline 'id'.", file=sys.stderr)
        return 1
    pipeline_number = pipeline.get("number")
    pipeline_url = (
        f"https://app.circleci.com/pipelines/{slug}/{pipeline_number}"
        if pipeline_number is not None
        else f"https://app.circleci.com/pipelines/{slug}"
    )
    print(f"Triggered CircleCI pipeline id={pipeline_id} url={pipeline_url}", flush=True)

    encoded_pipeline_id = urllib.parse.quote(pipeline_id, safe="")
    start = time.monotonic()
    deadline = start + args.timeout_sec
    last_summary: tuple[tuple[str, str, str], ...] | None = None
    consecutive_errors = 0
    seen_workflows = False

    while True:
        try:
            workflows = _get_paginated_items(
                f"/pipeline/{encoded_pipeline_id}/workflow", token
            )
            if not workflows:
                p_info = _api_request("GET", f"/pipeline/{encoded_pipeline_id}", token)
                state = str(p_info.get("state") or "")
                errors = p_info.get("errors") or []
                if state == "errored" or errors:
                    print(
                        f"CircleCI pipeline errored (state={state!r}): "
                        f"{_redact(json.dumps(errors), token)}",
                        file=sys.stderr,
                    )
                    return 1
                elapsed = time.monotonic() - start
                if elapsed > args.startup_grace_sec and state == "created":
                    print(
                        f"Error: CircleCI pipeline remained in state='created' with no workflows "
                        f"after {elapsed:.0f}s (check .circleci/config.yml and workflow 'when' condition).",
                        file=sys.stderr,
                    )
                    return 1
                summary = (("__pipeline__", state or "pending", "no-workflows"),)
                if summary != last_summary:
                    print(f"Waiting for workflows (pipeline state={state or 'pending'})...", flush=True)
                    last_summary = summary
            else:
                seen_workflows = True
                summary = tuple(
                    (
                        str(wf.get("id", "")),
                        str(wf.get("name", "")),
                        str(wf.get("status", "")),
                    )
                    for wf in workflows
                )
                if summary != last_summary:
                    rendered = ", ".join(
                        f"{name or wf_id}={status}" for wf_id, name, status in summary
                    )
                    print(f"Workflow status: {rendered}", flush=True)
                    last_summary = summary

                statuses = {str(wf.get("status", "")) for wf in workflows}
                if not (statuses & ACTIVE_WORKFLOW_STATUSES):
                    unknown = statuses - TERMINAL_WORKFLOW_STATUSES
                    if unknown:
                        print(
                            f"Warning: unexpected terminal workflow status(es): {sorted(unknown)}",
                            file=sys.stderr,
                        )
                    _print_job_summary(slug, pipeline_number, workflows, token)
                    all_ok = bool(workflows) and all(
                        str(wf.get("status", "")) == "success" for wf in workflows
                    )
                    return 0 if all_ok else 1

            consecutive_errors = 0
        except TransientCircleCIError as exc:
            consecutive_errors += 1
            print(
                f"Transient poll error ({consecutive_errors}/{args.max_poll_errors}): "
                f"{_redact(str(exc), token)}",
                file=sys.stderr,
                flush=True,
            )
            if consecutive_errors >= args.max_poll_errors:
                print(
                    "Error: exceeded maximum consecutive transient polling errors.",
                    file=sys.stderr,
                )
                return 1
        except NotFoundCircleCIError as exc:
            if not seen_workflows and (time.monotonic() - start) <= args.startup_grace_sec:
                summary = (("__pipeline__", "materializing", "404"),)
                if summary != last_summary:
                    print(
                        "Waiting for CircleCI pipeline to materialize...",
                        flush=True,
                    )
                    last_summary = summary
                consecutive_errors = 0
                if time.monotonic() >= deadline:
                    print(
                        f"Error: timed out after {args.timeout_sec:.0f}s waiting for CircleCI pipeline {pipeline_id}.",
                        file=sys.stderr,
                    )
                    return 1
                time.sleep(min(3.0, args.poll_interval_sec))
                continue
            print(
                f"Error polling CircleCI pipeline: {_redact(str(exc), token)}",
                file=sys.stderr,
            )
            return 1
        except CircleCIError as exc:
            print(
                f"Error polling CircleCI pipeline: {_redact(str(exc), token)}",
                file=sys.stderr,
            )
            return 1

        if time.monotonic() >= deadline:
            print(
                f"Error: timed out after {args.timeout_sec:.0f}s waiting for CircleCI pipeline {pipeline_id}.",
                file=sys.stderr,
            )
            return 1
        time.sleep(args.poll_interval_sec)


if __name__ == "__main__":
    raise SystemExit(run())
