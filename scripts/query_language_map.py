#!/usr/bin/env python3
"""Query and machine-audit the Sculta compiler-tower lowering map (docs/language-map.json).

Zero external dependencies (Python 3.11+ stdlib only).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import deque
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MAP_PATH = ROOT / "docs" / "language-map.json"

REQUIRED_TOP_LEVEL_KEYS = (
    "schema_version",
    "languages",
    "lowerings",
    "narrow_waists",
    "ecosystem_boundaries",
)

LANGUAGE_ROLES = frozenset(
    {
        "intent_authoring",
        "policy_manifest",
        "semantic_ir",
        "solved_ir",
        "target_interchange",
        "binary_render",
        "host_domain",
    }
)
PRETRAINING_EXPOSURES = frozenset({"high", "medium", "low", "none"})
SYNTAX_CLASSES = frozenset(
    {"regular", "cfg", "cfg_extended", "turing_complete_syntax", "binary"}
)
SEMANTICS_CLASSES = frozenset(
    {
        "ground_data",
        "declarative_relational",
        "total_bounded",
        "turing_complete_contained",
        "turing_complete",
    }
)
LANGUAGE_STATUSES = frozenset({"built", "planned", "external"})
LOWERING_TIERS = frozenset({"tier_1", "tier_1_5", "tier_2", "tier_3", "baseline_legacy"})
LOWERING_STATUSES = frozenset({"built", "planned", "baseline"})

TIER3_ALLOWED_SYNTAX = frozenset({"regular", "cfg"})
TIER3_ALLOWED_SEMANTICS = frozenset(
    {"ground_data", "declarative_relational", "total_bounded"}
)
LINT_IR_ROLES = frozenset({"semantic_ir", "solved_ir"})

_CONTAINMENT_TOKEN_SPLIT_RE = re.compile(r"[^a-z0-9]+")
_CONTAINMENT_NEGATION_TOKENS = frozenset(
    {
        "no",
        "not",
        "without",
        "disabled",
        "none",
        "never",
        "unsandboxed",
        "unjailed",
        "unbounded",
        "unlimited",
        "uncontained",
        "unrestricted",
        "uncapped",
    }
)


def _tokenize_containment_entry(entry: str) -> list[str]:
    return [tok for tok in _CONTAINMENT_TOKEN_SPLIT_RE.split(entry.lower()) if tok]


def _is_negated_containment_entry(tokens: list[str]) -> bool:
    return bool(set(tokens) & _CONTAINMENT_NEGATION_TOKENS)


def _matches_sandbox_jail(tokens: list[str]) -> bool:
    token_set = set(tokens)
    if token_set & {"sandbox", "jail"}:
        return True
    return any(
        tokens[idx] == "root" and tokens[idx + 1] == "jail"
        for idx in range(len(tokens) - 1)
    )


def _matches_fuel_bound(tokens: list[str]) -> bool:
    return bool(set(tokens) & {"fuel", "iteration", "cap", "bound", "limit"})


def _matches_post_eval_ir(tokens: list[str]) -> bool:
    token_set = set(tokens)
    has_phase = ("post" in token_set and "eval" in token_set) or ("concrete" in token_set)
    return has_phase and bool(token_set & {"ir", "frame", "scene"})


CONTAINMENT_REQUIREMENTS: tuple[tuple[str, Callable[[list[str]], bool]], ...] = (
    ("sandbox/root-jail", _matches_sandbox_jail),
    ("fuel/iteration cap", _matches_fuel_bound),
    ("post-eval concrete IR", _matches_post_eval_ir),
)


def _match_distinct_containment_controls(
    entries: list[str],
) -> tuple[dict[str, int], dict[str, list[int]]]:
    """Match required containment control classes to distinct entries via bipartite matching."""
    tokenized = [_tokenize_containment_entry(entry) for entry in entries]
    eligible = [
        idx for idx, tokens in enumerate(tokenized) if not _is_negated_containment_entry(tokens)
    ]
    candidates: dict[str, list[int]] = {
        label: [idx for idx in eligible if matcher(tokenized[idx])]
        for label, matcher in CONTAINMENT_REQUIREMENTS
    }
    entry_to_class: dict[int, str] = {}

    def _augment(label: str, visited: set[int]) -> bool:
        for idx in candidates[label]:
            if idx in visited:
                continue
            visited.add(idx)
            if idx not in entry_to_class or _augment(entry_to_class[idx], visited):
                entry_to_class[idx] = label
                return True
        return False

    for label, _ in CONTAINMENT_REQUIREMENTS:
        _augment(label, set())

    matched = {label: idx for idx, label in entry_to_class.items()}
    return matched, candidates


def _is_non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_str_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value)


def _is_non_neg_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _is_baseline_lowering(lowering: dict[str, Any]) -> bool:
    return lowering.get("tier") == "baseline_legacy" and lowering.get("status") == "baseline"


def _is_sculta_lowering(lowering: dict[str, Any]) -> bool:
    return not _is_baseline_lowering(lowering)


def load_json(path: Path | str = DEFAULT_MAP_PATH) -> Any:
    """Load raw parsed JSON from disk without enforcing root object type."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_map(path: Path | str = DEFAULT_MAP_PATH) -> dict[str, Any]:
    """Load the JSON lowering map from disk."""
    raw = load_json(path)
    if not isinstance(raw, dict):
        raise ValueError(f"Expected JSON object at root of {path}")
    return raw


def audit_map(data: dict[str, Any]) -> list[str]:
    """Run all 5 formal audit-power checks (1, 1b, 2, 3, 4); return list of violation messages (empty = clean)."""
    violations: list[str] = []

    if not isinstance(data, dict):
        return ["Schema: root document must be a JSON object."]

    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in data:
            violations.append(f"Schema: missing top-level key '{key}'.")

    if data.get("schema_version") != "1.0":
        violations.append(
            f"Schema: expected schema_version '1.0', got {data.get('schema_version')!r}."
        )

    languages_raw = data.get("languages")
    lowerings_raw = data.get("lowerings")
    waists_raw = data.get("narrow_waists")
    boundaries_raw = data.get("ecosystem_boundaries")

    for name, val in (
        ("languages", languages_raw),
        ("lowerings", lowerings_raw),
        ("narrow_waists", waists_raw),
        ("ecosystem_boundaries", boundaries_raw),
    ):
        if not isinstance(val, list):
            violations.append(f"Schema: '{name}' must be a list.")

    if not isinstance(languages_raw, list) or not isinstance(lowerings_raw, list):
        return violations

    # Check 1: Schema & referential integrity
    languages: dict[str, dict[str, Any]] = {}
    for idx, lang in enumerate(languages_raw):
        if not isinstance(lang, dict):
            violations.append(f"Schema: languages[{idx}] must be an object.")
            continue
        lid = lang.get("id")
        if not _is_non_empty_str(lid):
            violations.append(f"Schema: languages[{idx}] missing non-empty string 'id'.")
            continue
        if lid in languages:
            violations.append(f"Integrity: duplicate language id '{lid}'.")
            continue
        languages[lid] = lang

        if not _is_non_empty_str(lang.get("name")):
            violations.append(f"Schema: language '{lid}' missing non-empty 'name'.")
        role = lang.get("role")
        if not isinstance(role, str) or role not in LANGUAGE_ROLES:
            violations.append(f"Schema: language '{lid}' has invalid role {role!r}.")
        exposure = lang.get("pretraining_exposure")
        if not isinstance(exposure, str) or exposure not in PRETRAINING_EXPOSURES:
            violations.append(
                f"Schema: language '{lid}' has invalid pretraining_exposure {exposure!r}."
            )
        syntax = lang.get("syntax_class")
        if not isinstance(syntax, str) or syntax not in SYNTAX_CLASSES:
            violations.append(
                f"Schema: language '{lid}' has invalid syntax_class {syntax!r}."
            )
        semantics = lang.get("semantics_class")
        if not isinstance(semantics, str) or semantics not in SEMANTICS_CLASSES:
            violations.append(
                f"Schema: language '{lid}' has invalid semantics_class {semantics!r}."
            )
        if not isinstance(lang.get("needs_global_solver"), bool):
            violations.append(
                f"Schema: language '{lid}' field 'needs_global_solver' must be a boolean."
            )
        if not _is_non_empty_str(lang.get("owner")):
            violations.append(f"Schema: language '{lid}' missing non-empty 'owner'.")
        status = lang.get("status")
        if not isinstance(status, str) or status not in LANGUAGE_STATUSES:
            violations.append(
                f"Schema: language '{lid}' has invalid status {status!r}."
            )
        if "containment" in lang and not _is_str_list(lang["containment"]):
            violations.append(
                f"Schema: language '{lid}' field 'containment' must be a list of non-empty strings."
            )
        if "why_agents_fail_direct" in lang and not _is_non_empty_str(
            lang["why_agents_fail_direct"]
        ):
            violations.append(
                f"Schema: language '{lid}' field 'why_agents_fail_direct' must be a non-empty string."
            )

    lowerings: dict[str, dict[str, Any]] = {}
    for idx, lw in enumerate(lowerings_raw):
        if not isinstance(lw, dict):
            violations.append(f"Schema: lowerings[{idx}] must be an object.")
            continue
        lwid = lw.get("id")
        if not _is_non_empty_str(lwid):
            violations.append(f"Schema: lowerings[{idx}] missing non-empty string 'id'.")
            continue
        if lwid in lowerings:
            violations.append(f"Integrity: duplicate lowering id '{lwid}'.")
            continue
        lowerings[lwid] = lw

        for field in ("label", "tool", "solver_value_add"):
            if not _is_non_empty_str(lw.get(field)):
                violations.append(f"Schema: lowering '{lwid}' missing non-empty '{field}'.")
        tier = lw.get("tier")
        if not isinstance(tier, str) or tier not in LOWERING_TIERS:
            violations.append(f"Schema: lowering '{lwid}' has invalid tier {tier!r}.")
        lw_status = lw.get("status")
        if not isinstance(lw_status, str) or lw_status not in LOWERING_STATUSES:
            violations.append(
                f"Schema: lowering '{lwid}' has invalid status {lw_status!r}."
            )
        if (isinstance(tier, str) and tier == "baseline_legacy") != (
            isinstance(lw_status, str) and lw_status == "baseline"
        ):
            violations.append(
                f"Integrity: lowering '{lwid}' has inconsistent baseline classification "
                f"(tier={tier!r}, status={lw_status!r}); baseline_legacy requires "
                "status='baseline' and vice versa."
            )

        src = lw.get("from")
        if not _is_non_empty_str(src) or src not in languages:
            violations.append(f"Integrity: lowering '{lwid}' has unknown 'from' language {src!r}.")

        through = lw.get("through_irs")
        if not isinstance(through, list) or not all(isinstance(x, str) for x in through):
            violations.append(f"Schema: lowering '{lwid}' field 'through_irs' must be a list of strings.")
        else:
            for ir_id in through:
                if ir_id not in languages:
                    violations.append(
                        f"Integrity: lowering '{lwid}' references unknown through_irs '{ir_id}'."
                    )

        targets = lw.get("to")
        if not isinstance(targets, list) or not targets or not all(isinstance(x, str) for x in targets):
            violations.append(
                f"Schema: lowering '{lwid}' field 'to' must be a non-empty list of strings."
            )
        else:
            for tgt in targets:
                if tgt not in languages:
                    violations.append(
                        f"Integrity: lowering '{lwid}' references unknown target '{tgt}' in 'to'."
                    )

        lint_at = lw.get("lints_attached_at")
        if lint_at is not None:
            if not isinstance(lint_at, str) or lint_at not in languages:
                violations.append(
                    f"Integrity: lowering '{lwid}' references unknown lints_attached_at {lint_at!r}."
                )

        sidecar = lw.get("sidecar")
        if sidecar is not None:
            if not isinstance(sidecar, str) or sidecar not in languages:
                violations.append(
                    f"Integrity: lowering '{lwid}' references unknown sidecar {sidecar!r}."
                )

        oracle = lw.get("external_oracle")
        if oracle is not None:
            if not isinstance(oracle, dict):
                violations.append(
                    f"Schema: lowering '{lwid}' field 'external_oracle' must be an object or null."
                )
            else:
                otarget = oracle.get("target")
                overifier = oracle.get("verifier")
                if not isinstance(otarget, str) or otarget not in languages:
                    violations.append(
                        f"Integrity: lowering '{lwid}' external_oracle.target {otarget!r} "
                        "does not exist in languages."
                    )
                if not _is_non_empty_str(overifier):
                    violations.append(
                        f"Schema: lowering '{lwid}' external_oracle.verifier must be a non-empty string."
                    )

        replaces = lw.get("replaces_baselines")
        if not isinstance(replaces, list) or not all(isinstance(x, str) for x in replaces):
            violations.append(
                f"Schema: lowering '{lwid}' field 'replaces_baselines' must be a list of strings."
            )

    for lwid, lw in lowerings.items():
        replaces = lw.get("replaces_baselines")
        if isinstance(replaces, list):
            for rep in replaces:
                if not isinstance(rep, str):
                    continue
                if rep not in lowerings:
                    violations.append(
                        f"Integrity: lowering '{lwid}' replaces_baselines references unknown lowering '{rep}'."
                    )

    if isinstance(waists_raw, list):
        seen_waists: set[str] = set()
        for idx, nw in enumerate(waists_raw):
            if not isinstance(nw, dict):
                violations.append(f"Schema: narrow_waists[{idx}] must be an object.")
                continue
            wid = nw.get("id")
            if not _is_non_empty_str(wid):
                violations.append(f"Schema: narrow_waists[{idx}] missing non-empty string 'id'.")
                continue
            if wid in seen_waists:
                violations.append(f"Integrity: duplicate narrow_waist id '{wid}'.")
                continue
            seen_waists.add(wid)
            if wid not in languages:
                violations.append(
                    f"Integrity: narrow_waist '{wid}' does not exist in languages."
                )
            for field in ("name", "kind", "description"):
                if not _is_non_empty_str(nw.get(field)):
                    violations.append(
                        f"Schema: narrow_waist '{wid}' missing non-empty '{field}'."
                    )
            if not _is_non_neg_int(nw.get("fan_in")):
                violations.append(
                    f"Schema: narrow_waist '{wid}' field 'fan_in' must be a non-negative integer."
                )
            if not _is_non_neg_int(nw.get("fan_out")):
                violations.append(
                    f"Schema: narrow_waist '{wid}' field 'fan_out' must be a non-negative integer."
                )
            if not _is_str_list(nw.get("lint_layers")):
                violations.append(
                    f"Schema: narrow_waist '{wid}' field 'lint_layers' must be a list of non-empty strings."
                )

    if isinstance(boundaries_raw, list):
        for idx, b in enumerate(boundaries_raw):
            if not isinstance(b, dict):
                violations.append(f"Schema: ecosystem_boundaries[{idx}] must be an object.")
                continue
            for field in ("domain", "hand_off_to", "reason"):
                if not _is_non_empty_str(b.get(field)):
                    violations.append(
                        f"Schema: ecosystem_boundaries[{idx}] missing non-empty '{field}'."
                    )

    # Checks 1b (built status integrity) and 2, 3, 4 on non-baseline Sculta lowerings
    for lwid, lw in lowerings.items():
        src_id = lw.get("from")
        if lw.get("status") == "built":
            refs: list[tuple[str, str]] = []
            if isinstance(src_id, str):
                refs.append(("from", src_id))
            through_val = lw.get("through_irs")
            if isinstance(through_val, list):
                for ir_id in through_val:
                    if isinstance(ir_id, str):
                        refs.append(("through_irs", ir_id))
            targets_val = lw.get("to")
            if isinstance(targets_val, list):
                for tgt in targets_val:
                    if isinstance(tgt, str):
                        refs.append(("to", tgt))
            lint_val = lw.get("lints_attached_at")
            if isinstance(lint_val, str):
                refs.append(("lints_attached_at", lint_val))
            sidecar_val = lw.get("sidecar")
            if isinstance(sidecar_val, str):
                refs.append(("sidecar", sidecar_val))
            for field_name, ref_id in refs:
                ref_lang = languages.get(ref_id)
                if ref_lang is not None and ref_lang.get("status") == "planned":
                    violations.append(
                        f"StatusIntegrity: built lowering '{lwid}' references planned language "
                        f"'{ref_id}' in '{field_name}'."
                    )

        if not _is_sculta_lowering(lw):
            continue

        src_lang = languages.get(src_id) if isinstance(src_id, str) else None

        # Check 2: Tier 3 Formal Budget
        if lw.get("tier") == "tier_3" and src_lang is not None:
            syntax = src_lang.get("syntax_class")
            semantics = src_lang.get("semantics_class")
            if not isinstance(syntax, str) or syntax not in TIER3_ALLOWED_SYNTAX:
                violations.append(
                    f"Tier3Budget: lowering '{lwid}' source '{src_id}' has syntax_class "
                    f"'{syntax}' (allowed: {sorted(TIER3_ALLOWED_SYNTAX)})."
                )
            if not isinstance(semantics, str) or semantics not in TIER3_ALLOWED_SEMANTICS:
                violations.append(
                    f"Tier3Budget: lowering '{lwid}' source '{src_id}' has semantics_class "
                    f"'{semantics}' (allowed: {sorted(TIER3_ALLOWED_SEMANTICS)})."
                )

        # Check 3: Type 0 Containment
        if src_lang is not None:
            semantics = src_lang.get("semantics_class")
            if semantics == "turing_complete":
                violations.append(
                    f"Type0Containment: Sculta lowering '{lwid}' uses uncontained "
                    f"turing_complete source '{src_id}'."
                )
            elif semantics == "turing_complete_contained":
                containment = src_lang.get("containment")
                if not isinstance(containment, list) or not containment or not _is_str_list(containment):
                    violations.append(
                        f"Type0Containment: turing_complete_contained source '{src_id}' "
                        f"(lowering '{lwid}') must declare non-empty 'containment' controls."
                    )
                else:
                    matched, candidates = _match_distinct_containment_controls(containment)
                    for label, _ in CONTAINMENT_REQUIREMENTS:
                        if label in matched:
                            continue
                        if not candidates[label]:
                            violations.append(
                                f"Type0Containment: source '{src_id}' (lowering '{lwid}') "
                                f"missing required containment control: {label}."
                            )
                        else:
                            violations.append(
                                f"Type0Containment: source '{src_id}' (lowering '{lwid}') "
                                f"containment control '{label}' must be declared in a distinct "
                                "entry (no single entry may satisfy multiple controls)."
                            )

        # Check 4: Anti-Self-Grading
        lint_at = lw.get("lints_attached_at")
        through = lw.get("through_irs")
        sidecar = lw.get("sidecar")
        if not isinstance(lint_at, str) or not lint_at:
            violations.append(
                f"AntiSelfGrading: Sculta lowering '{lwid}' must declare 'lints_attached_at'."
            )
        else:
            if lint_at in languages:
                lint_role = languages[lint_at].get("role")
                if not isinstance(lint_role, str) or lint_role not in LINT_IR_ROLES:
                    violations.append(
                        f"AntiSelfGrading: lowering '{lwid}' lints_attached_at '{lint_at}' "
                        f"has role '{lint_role}' (must be semantic_ir or solved_ir)."
                    )
            if not isinstance(through, list) or not any(
                isinstance(ir_id, str) and ir_id == lint_at for ir_id in through
            ):
                violations.append(
                    f"AntiSelfGrading: lowering '{lwid}' lints_attached_at '{lint_at}' "
                    "must be listed in 'through_irs'."
                )
            if isinstance(sidecar, str) and lint_at == sidecar:
                violations.append(
                    f"AntiSelfGrading: lowering '{lwid}' lints_attached_at '{lint_at}' "
                    "must not equal 'sidecar'."
                )

        oracle = lw.get("external_oracle")
        targets = lw.get("to") if isinstance(lw.get("to"), list) else []
        if not isinstance(oracle, dict):
            violations.append(
                f"AntiSelfGrading: Sculta lowering '{lwid}' must declare non-null 'external_oracle'."
            )
        else:
            otarget = oracle.get("target")
            if isinstance(otarget, str) and otarget not in targets:
                violations.append(
                    f"AntiSelfGrading: lowering '{lwid}' external_oracle.target '{otarget}' "
                    f"is not in lowering 'to' targets {targets}."
                )

    return violations


def find_paths(
    data: dict[str, Any],
    source: str,
    target: str | None = None,
    max_depth: int = 4,
) -> list[dict[str, Any]]:
    """BFS simple lowering paths from source (optionally to target) up to max_depth hops."""
    adjacency: dict[str, list[dict[str, Any]]] = {}
    for lw in data.get("lowerings", []):
        src = lw["from"]
        for dst in lw.get("to", []):
            adjacency.setdefault(src, []).append(
                {
                    "lowering_id": lw["id"],
                    "tool": lw["tool"],
                    "tier": lw["tier"],
                    "status": lw["status"],
                    "from": src,
                    "through_irs": list(lw.get("through_irs", [])),
                    "to": dst,
                    "lints_attached_at": lw.get("lints_attached_at"),
                    "sidecar": lw.get("sidecar"),
                    "external_oracle": lw.get("external_oracle"),
                }
            )

    results: list[dict[str, Any]] = []
    queue: deque[tuple[str, list[str], list[dict[str, Any]]]] = deque(
        [(source, [source], [])]
    )

    while queue:
        current, nodes, steps = queue.popleft()
        if steps and (target is None or current == target):
            if all(_is_baseline_lowering(s) for s in steps):
                kind = "baseline"
            elif all(_is_sculta_lowering(s) for s in steps):
                kind = "sculta"
            else:
                kind = "hybrid"
            results.append(
                {
                    "source": source,
                    "target": current,
                    "hops": len(steps),
                    "kind": kind,
                    "nodes": nodes,
                    "steps": steps,
                }
            )
        if len(steps) >= max_depth:
            continue
        for edge in adjacency.get(current, []):
            nxt = edge["to"]
            if nxt in nodes:
                continue
            queue.append((nxt, [*nodes, nxt], [*steps, edge]))

    kind_rank = {"sculta": 0, "hybrid": 1, "baseline": 2}
    results.sort(
        key=lambda p: (
            p["hops"],
            kind_rank.get(p["kind"], 3),
            tuple(s["lowering_id"] for s in p["steps"]),
            p["target"],
        )
    )
    return results


def compute_narrow_waists(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Compare declared vs. observed fan-in and fan-out across lowerings for each narrow waist."""
    lowerings = [lw for lw in data.get("lowerings", []) if _is_sculta_lowering(lw)]
    rows: list[dict[str, Any]] = []
    for nw in data.get("narrow_waists", []):
        wid = nw["id"]
        producers = sorted(
            {
                lw["id"]
                for lw in lowerings
                if wid in lw.get("through_irs", [])
                or wid in lw.get("to", [])
                or lw.get("sidecar") == wid
            }
        )
        consumers = sorted(
            {
                tgt
                for lw in lowerings
                if lw.get("from") == wid or wid in lw.get("through_irs", [])
                for tgt in lw.get("to", [])
                if tgt != wid
            }
        )
        obs_in = len(producers)
        obs_out = len(consumers)
        dec_in = nw["fan_in"]
        dec_out = nw["fan_out"]
        rows.append(
            {
                "id": wid,
                "name": nw["name"],
                "kind": nw["kind"],
                "declared_fan_in": dec_in,
                "observed_fan_in": obs_in,
                "fan_in_match": dec_in == obs_in,
                "declared_fan_out": dec_out,
                "observed_fan_out": obs_out,
                "fan_out_match": dec_out == obs_out,
                "producers": producers,
                "consumers": consumers,
                "lint_layers": list(nw.get("lint_layers", [])),
            }
        )
    return rows


def check_proposal(data: dict[str, Any], source: str, target: str) -> dict[str, Any]:
    """Check whether a proposed source -> target lowering is covered or incurs DSL tax."""
    languages = {lang["id"]: lang for lang in data.get("languages", [])}
    waist_ids = {nw["id"] for nw in data.get("narrow_waists", [])}

    if source not in languages or target not in languages:
        missing = [x for x in (source, target) if x not in languages]
        return {
            "status": "UNKNOWN_LANGUAGE",
            "source": source,
            "target": target,
            "missing": missing,
            "reason": f"Unknown language ID(s): {', '.join(missing)}.",
            "existing_sculta_paths": [],
            "existing_baseline_paths": [],
            "high_exposure_alternatives": [],
            "recommended_narrow_waists": [],
        }

    all_paths = find_paths(data, source, target)
    sculta_paths = [p for p in all_paths if p["kind"] == "sculta"]
    baseline_paths = [p for p in all_paths if p["kind"] == "baseline"]

    if sculta_paths:
        rec_waists = sorted(
            {
                ir
                for p in sculta_paths
                for s in p["steps"]
                for ir in s["through_irs"]
                if ir in waist_ids
            }
        )
        return {
            "status": "ALREADY_COVERED",
            "source": source,
            "target": target,
            "reason": (
                f"Existing Sculta lowering path(s) already map '{source}' -> '{target}'."
            ),
            "existing_sculta_paths": sculta_paths,
            "existing_baseline_paths": baseline_paths,
            "high_exposure_alternatives": [],
            "recommended_narrow_waists": rec_waists,
        }

    high_exp_alts: list[dict[str, Any]] = []
    target_waists: set[str] = set()
    for lw in data.get("lowerings", []):
        if not _is_sculta_lowering(lw):
            continue
        if target not in lw.get("to", []):
            continue
        for ir in lw.get("through_irs", []):
            if ir in waist_ids:
                target_waists.add(ir)
        src_lang = languages.get(lw["from"])
        if (
            src_lang is not None
            and src_lang.get("pretraining_exposure") == "high"
            and src_lang.get("role") in {"intent_authoring", "policy_manifest"}
            and lw["from"] != source
        ):
            high_exp_alts.append(
                {
                    "lowering_id": lw["id"],
                    "tool": lw["tool"],
                    "from": lw["from"],
                    "from_name": src_lang["name"],
                    "tier": lw["tier"],
                    "status": lw["status"],
                }
            )

    if high_exp_alts:
        alt_desc = ", ".join(
            f"{a['from']} ({a['lowering_id']})" for a in high_exp_alts
        )
        return {
            "status": "WARN_DSL_TAX",
            "source": source,
            "target": target,
            "reason": (
                f"Target '{target}' is already covered by high-pretraining-exposure "
                f"intent-level Sculta lowering(s): {alt_desc}. "
                "Prefer reusing those or targeting an existing narrow-waist IR."
            ),
            "existing_sculta_paths": [],
            "existing_baseline_paths": baseline_paths,
            "high_exposure_alternatives": high_exp_alts,
            "recommended_narrow_waists": sorted(target_waists),
        }

    return {
        "status": "OPEN_GAP",
        "source": source,
        "target": target,
        "reason": (
            f"No existing Sculta lowering or high-exposure intent alternative covers "
            f"'{source}' -> '{target}'. If adding a Tier 3 DSL, keep it Sub-Turing "
            "(CFG + total_bounded) and attach lints + external oracle."
        ),
        "existing_sculta_paths": [],
        "existing_baseline_paths": baseline_paths,
        "high_exposure_alternatives": [],
        "recommended_narrow_waists": sorted(target_waists),
    }


def _cmd_audit_power(args: argparse.Namespace, data: dict[str, Any]) -> int:
    violations = audit_map(data)
    ok = len(violations) == 0
    if args.json:
        print(
            json.dumps(
                {
                    "ok": ok,
                    "violation_count": len(violations),
                    "violations": violations,
                },
                indent=2,
            )
        )
    elif ok:
        sculta_count = sum(1 for lw in data.get("lowerings", []) if _is_sculta_lowering(lw))
        base_count = len(data.get("lowerings", [])) - sculta_count
        print(
            f"AUDIT OK: 0 violations "
            f"({len(data.get('languages', []))} languages, "
            f"{sculta_count} Sculta lowerings, "
            f"{base_count} legacy baselines, "
            f"{len(data.get('narrow_waists', []))} narrow waists)"
        )
    else:
        print(f"AUDIT FAILED: {len(violations)} violation(s)")
        for v in violations:
            print(f"  - {v}")
    return 0 if ok else 1


def _cmd_path(args: argparse.Namespace, data: dict[str, Any]) -> int:
    paths = find_paths(data, args.source, args.target, max_depth=args.max_depth)
    if args.json:
        print(json.dumps(paths, indent=2))
        return 0
    if not paths:
        dest = f" -> {args.target}" if args.target else ""
        print(f"No paths found from {args.source}{dest} (max_depth={args.max_depth}).")
        return 0
    for p in paths:
        via = " -> ".join(p["nodes"])
        step_desc = ", ".join(
            f"{s['lowering_id']}"
            + (f" [via {', '.join(s['through_irs'])}]" if s["through_irs"] else "")
            for s in p["steps"]
        )
        print(f"[{p['kind']}] {p['hops']}-hop: {via}  ({step_desc})")
    return 0


def _cmd_narrow_waists(args: argparse.Namespace, data: dict[str, Any]) -> int:
    rows = compute_narrow_waists(data)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    header = f"{'Narrow Waist IR':<26} {'In (dec/obs)':>13} {'Out (dec/obs)':>14} {'Status':>8}"
    print(header)
    print("-" * len(header))
    for r in rows:
        in_str = f"{r['declared_fan_in']}/{r['observed_fan_in']}"
        out_str = f"{r['declared_fan_out']}/{r['observed_fan_out']}"
        status = "OK" if (r["fan_in_match"] and r["fan_out_match"]) else "DRIFT"
        print(f"{r['id']:<26} {in_str:>13} {out_str:>14} {status:>8}")
    return 0


def _cmd_check_proposal(args: argparse.Namespace, data: dict[str, Any]) -> int:
    result = check_proposal(data, args.source, args.target)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['status']}: {result['reason']}")
        if result["recommended_narrow_waists"]:
            print(
                f"  Recommended narrow waists: {', '.join(result['recommended_narrow_waists'])}"
            )
    return 1 if result["status"] == "UNKNOWN_LANGUAGE" else 0


def _cmd_summary(args: argparse.Namespace, data: dict[str, Any]) -> int:
    sculta_lowerings = [lw for lw in data.get("lowerings", []) if _is_sculta_lowering(lw)]
    languages = {lang["id"]: lang for lang in data.get("languages", [])}
    if args.json:
        print(json.dumps(sculta_lowerings, indent=2))
        return 0
    header = f"{'ID':<22} {'Tier':<8} {'Status':<8} {'From':<22} {'Syntax/Semantics':<40} {'Oracle'}"
    print(header)
    print("-" * len(header))
    for lw in sculta_lowerings:
        src = languages.get(lw["from"], {})
        formal = f"{src.get('syntax_class', '?')}/{src.get('semantics_class', '?')}"
        oracle_tgt = (lw.get("external_oracle") or {}).get("target", "none")
        print(
            f"{lw['id']:<22} {lw['tier']:<8} {lw['status']:<8} "
            f"{lw['from']:<22} {formal:<40} {oracle_tgt}"
        )
    return 0


def _emit_audit_error(as_json: bool, message: str) -> None:
    if as_json:
        print(
            json.dumps(
                {
                    "ok": False,
                    "violation_count": 1,
                    "violations": [message],
                },
                indent=2,
            )
        )
    else:
        print(f"Error: {message}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Query and audit the Sculta compiler-tower lowering map."
    )
    parser.add_argument(
        "--map",
        type=Path,
        default=DEFAULT_MAP_PATH,
        help="Path to language-map.json (default: docs/language-map.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit-power", help="Run formal budget and integrity audits")
    p_audit.add_argument("--json", action="store_true", help="Emit JSON output")

    p_path = sub.add_parser("path", help="Find lowering paths via BFS")
    p_path.add_argument("--from", dest="source", required=True, help="Source language id")
    p_path.add_argument("--to", dest="target", default=None, help="Optional target language id")
    p_path.add_argument("--max-depth", type=int, default=4, help="Maximum hop count (default: 4)")
    p_path.add_argument("--json", action="store_true", help="Emit JSON output")

    p_nw = sub.add_parser("narrow-waists", help="Compare declared vs. observed narrow-waist fan-in/fan-out")
    p_nw.add_argument("--json", action="store_true", help="Emit JSON output")

    p_prop = sub.add_parser("check-proposal", help="Anti-DSL-tax check for a proposed lowering")
    p_prop.add_argument("--from", dest="source", required=True, help="Proposed source language id")
    p_prop.add_argument("--to", dest="target", required=True, help="Proposed target language id")
    p_prop.add_argument("--json", action="store_true", help="Emit JSON output")

    p_sum = sub.add_parser("summary", help="Print compact summary table of Sculta lowerings")
    p_sum.add_argument("--json", action="store_true", help="Emit JSON output")

    args = parser.parse_args(argv)
    if args.command == "audit-power":
        try:
            data = load_json(args.map)
        except OSError as exc:
            _emit_audit_error(args.json, f"IO: {exc}")
            return 2
        except UnicodeDecodeError as exc:
            _emit_audit_error(args.json, f"Schema: invalid UTF-8: {exc}")
            return 1
        except json.JSONDecodeError as exc:
            _emit_audit_error(args.json, f"Schema: invalid JSON: {exc}")
            return 1
        return _cmd_audit_power(args, data)

    try:
        data = load_map(args.map)
    except OSError as exc:
        _emit_audit_error(args.json, f"IO: {exc}")
        return 2
    except UnicodeDecodeError as exc:
        _emit_audit_error(args.json, f"Schema: invalid UTF-8: {exc}")
        return 1
    except json.JSONDecodeError as exc:
        _emit_audit_error(args.json, f"Schema: invalid JSON: {exc}")
        return 1
    except ValueError as exc:
        _emit_audit_error(args.json, f"Schema: {exc}")
        return 1

    if args.command == "path":
        return _cmd_path(args, data)
    if args.command == "narrow-waists":
        return _cmd_narrow_waists(args, data)
    if args.command == "check-proposal":
        return _cmd_check_proposal(args, data)
    if args.command == "summary":
        return _cmd_summary(args, data)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
