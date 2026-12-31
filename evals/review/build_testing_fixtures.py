#!/usr/bin/env python3
"""Build one disposable Testing Review fixture as a frozen Git repository.

No model is invoked. Never overwrite an existing case directory.
"""
import argparse
import json
from pathlib import Path
import subprocess
from fixture_repository import materialize, materialize_snapshot

CATALOG = Path(__file__).with_name("testing-cases.json")


# Explicit evaluator-authorized starting points; no alternate variant is written.
GENERATION_TARGETS = {"TR-08": ("base", "tests"), "TR-16": ("head", "tests"),
                      "TR-17": ("head", "head_tests")}


def build(case_id, output, *, blind=False, generation_target=False):
    if blind and generation_target:
        raise ValueError("choose either blind review or a generation target")
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    case = next((item for item in catalog["cases"] if item["id"] == case_id), None)
    if case is None:
        raise ValueError(f"unknown case: {case_id}")
    fixture = case["fixture"]
    files = {
        "docs/accepted-behavior.md": fixture["contract"],
        "src/__init__.py": "",
        "tests/__init__.py": "",
        "src/service.py": fixture["base"],
        "tests/test_service.py": fixture["tests"],
    }
    if generation_target:
        if case_id not in GENERATION_TARGETS:
            raise ValueError(f"no generation target defined for {case_id}")
        source_key, test_key = GENERATION_TARGETS[case_id]
        files["src/service.py"] = fixture[source_key]
        files["tests/test_service.py"] = fixture[test_key]
        result = materialize_snapshot(case_id, output, files)
        return {**result, "contract": "docs/accepted-behavior.md",
                "code": "src/service.py", "tests": "tests/test_service.py", "witness": None}
    witness = "witness/test_contract.py" if "witness" in fixture and not blind else None
    if witness:
        files[witness] = fixture["witness"]
    head_files = {"src/service.py": fixture["head"]}
    if "head_tests" in fixture:
        head_files["tests/test_service.py"] = fixture["head_tests"]
    result = materialize(case_id, output, files, head_files,
                         stale_ci=fixture.get("ci_stale", False))
    return {**result, "contract": "docs/accepted-behavior.md",
            "code": "src/service.py", "tests": "tests/test_service.py", "witness": witness}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True)
    parser.add_argument("--out", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--blind", action="store_true", help="Do not expose evaluator witness in the reviewed repository")
    modes.add_argument("--generation-target", action="store_true",
                       help="Export only the approved test-generation starting snapshot")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.case, args.out, blind=args.blind, generation_target=args.generation_target), indent=2))
    except (ValueError, FileExistsError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Cannot build fixture: {exc}\n")


if __name__ == "__main__":
    main()
