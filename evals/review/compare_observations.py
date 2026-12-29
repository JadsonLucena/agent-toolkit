#!/usr/bin/env python3
"""Compare paired, evaluator-attested Review runs; never invokes or scores an LLM itself."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from requirements_evals import evaluate, load_catalog

AXES = {"engcraft_revision", "execution_mode", "security_audit", "ocr"}
CONFIG_FIELDS = {"engcraft_revision", "host", "host_version", "model", "model_revision",
                 "reasoning", "profile", "execution_mode", "security_audit", "ocr",
                 "track", "repetition", "runtime_config_sha256"}


def digest(value, lengths=(64,)):
    return isinstance(value, str) and len(value) in lengths and re.fullmatch(r"[0-9a-f]+", value) is not None


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_arm(arm, catalog, catalog_digest):
    if arm.get("version") != 1 or arm.get("catalog_sha256") != catalog_digest:
        raise ValueError("arm must bind the exact catalog bytes")
    config = arm.get("config")
    if not isinstance(config, dict) or set(config) != CONFIG_FIELDS or not all(nonempty(v) for v in config.values()):
        raise ValueError("complete experiment configuration required")
    if not digest(config["engcraft_revision"], (40, 64)) or not digest(config["runtime_config_sha256"]):
        raise ValueError("pinned EngCraft revision and runtime configuration digest required")
    if config["track"] not in ("blind", "evidence-assisted"):
        raise ValueError("invalid evaluation track")
    if config["profile"] not in ("advisory", "gate"):
        raise ValueError("invalid review profile")
    if config["execution_mode"] not in ("native-solo", "team-relayed", "team-live"):
        raise ValueError("invalid execution mode")
    if any(config[k] not in ("on", "off") for k in ("security_audit", "ocr")):
        raise ValueError("helpers must be explicitly on/off")
    fixtures = arm.get("fixtures")
    known = {case["id"] for case in catalog["cases"]}
    if not isinstance(fixtures, dict) or not fixtures or not set(fixtures) <= known:
        raise ValueError("nonempty selected fixture IDs must match the catalog")
    for item in fixtures.values():
        if (not isinstance(item, dict) or set(item) != {"base_sha", "head_sha", "prompt_sha256"}
                or not all(digest(item[k], (40, 64)) for k in ("base_sha", "head_sha"))
                or item["base_sha"] == item["head_sha"] or not digest(item["prompt_sha256"])):
            raise ValueError("each fixture needs distinct frozen revisions and neutral prompt digest")
    observations = arm.get("observations")
    if not isinstance(observations, dict) or not isinstance(observations.get("assessments"), list):
        raise ValueError("existing observations envelope required")
    run_ids = set()
    for item in observations["assessments"]:
        if not isinstance(item, dict) or item.get("case_id") not in fixtures:
            raise ValueError("observation must belong to the selected fixture set")
        if (not nonempty(item.get("run_id")) or item["run_id"] in run_ids
                or not nonempty(item.get("trace_ref"))):
            raise ValueError("distinct observed run ID and trace reference required")
        run_ids.add(item["run_id"])
    return run_ids


def compare(catalog, catalog_digest, baseline, candidate, baseline_dir, candidate_dir, axis):
    if axis not in AXES:
        raise ValueError("unsupported comparison axis")
    a_ids = validate_arm(baseline, catalog, catalog_digest)
    b_ids = validate_arm(candidate, catalog, catalog_digest)
    if a_ids & b_ids:
        raise ValueError("baseline and candidate must not reuse run identities")
    a, b = baseline["config"], candidate["config"]
    if {key for key in CONFIG_FIELDS if a[key] != b[key]} != {axis}:
        raise ValueError("exactly the declared configuration axis must differ")
    if baseline["fixtures"] != candidate["fixtures"]:
        raise ValueError("paired arms require identical selected fixture revisions and prompts")
    selected = baseline["fixtures"]
    subset = {**catalog, "cases": [case for case in catalog["cases"] if case["id"] in selected]}
    result_a = evaluate(subset, baseline["observations"], baseline_dir)
    result_b = evaluate(subset, candidate["observations"], candidate_dir)
    # The existing evaluator intentionally lets a failed check dominate unknown
    # checks. For *paired completeness*, do not count partially assessed failures
    # as complete just because a failure is already known.
    def complete_cases(arm):
        assessed = {item["case_id"]: item for item in arm["observations"]["assessments"]}
        return {case["id"] for case in subset["cases"]
                if case["id"] in assessed
                and {check["id"] for check in assessed[case["id"]]["checks"]
                     if check["verdict"] in ("pass", "fail")} == {check["id"] for check in case["checks"]}}

    complete_a, complete_b = complete_cases(baseline), complete_cases(candidate)
    before = {d["case_id"]: d["status"] for d in result_a["details"]}
    after = {d["case_id"]: d["status"] for d in result_b["details"]}
    counts = {"improved": 0, "regressed": 0, "unchanged": 0, "incomplete": 0}
    details = []
    for case in subset["cases"]:
        key = case["id"]
        x, y = before[key], after[key]
        transition = ("incomplete" if key not in complete_a or key not in complete_b
                      else "unchanged" if x == y
                      else "improved" if y == "PASSED" else "regressed")
        counts[transition] += 1
        details.append({"case_id": key, "baseline": x, "candidate": y, "transition": transition})
    return {"status": "INCOMPLETE" if counts["incomplete"] else "COMPARED",
            "axis": axis, "baseline_value": a[axis], "candidate_value": b[axis],
            "cases_total": len(selected), "paired_complete": len(selected) - counts["incomplete"],
            **counts, "details": details,
            "limitation": "Evaluator-attested rubric transitions, not authenticated traces, finding precision/recall, or gate approval."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--axis", required=True, choices=sorted(AXES))
    args = parser.parse_args()
    try:
        catalog = load_catalog(args.catalog)
        result = compare(catalog, hashlib.sha256(args.catalog.read_bytes()).hexdigest(),
                         json.loads(args.baseline.read_text(encoding="utf-8")),
                         json.loads(args.candidate.read_text(encoding="utf-8")),
                         args.baseline.parent, args.candidate.parent, args.axis)
        print(json.dumps(result, indent=2))
        return 2 if result["status"] == "INCOMPLETE" else 0
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        print(f"INVALID comparison: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
