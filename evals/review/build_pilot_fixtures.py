#!/usr/bin/env python3
"""Build a blind pilot fixture tied to an existing review rubric.

The trusted evaluation catalog and oracle must stay outside the review host.
No agent is invoked and no evaluator data is written to the fixture repository.
"""
import argparse
import json
from pathlib import Path
import subprocess
from fixture_repository import materialize

CATALOG = Path(__file__).with_name("pilot-fixtures.json")


def build(case_id, output):
    cases = json.loads(CATALOG.read_text(encoding="utf-8"))["cases"]
    if case_id not in cases:
        raise ValueError(f"unknown pilot case: {case_id}")
    fixture = cases[case_id]
    result = materialize(case_id, output, fixture["base_files"], fixture["head_files"],
                         stale_review=fixture.get("stale_review", False),
                         intermediate_files=fixture.get("intermediate_files"))
    if "host_input" in fixture:
        result["host_input"] = fixture["host_input"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.case, args.out), indent=2))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"Cannot build fixture: {exc}\n")


if __name__ == "__main__":
    main()
