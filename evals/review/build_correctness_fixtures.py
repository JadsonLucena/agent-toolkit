#!/usr/bin/env python3
"""Materialize one read-only review benchmark as a disposable two-commit Git repo.

Never runs an agent or claims a review outcome. The destination case directory
must not exist, so existing user data cannot be overwritten.
"""
import argparse
import json
import subprocess
from pathlib import Path
from fixture_repository import materialize


CATALOG = Path(__file__).with_name("correctness-cases.json")


def build(case_id, output):
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    case = next((c for c in catalog["cases"] if c["id"] == case_id), None)
    if case is None:
        raise ValueError(f"unknown case: {case_id}")
    fixture = case["fixture"]
    if fixture["path"] != "src/logic.py":
        raise ValueError("fixture code path is not allowed")

    head_files = {fixture["path"]: fixture["changed"]}
    if "head_tests" in fixture:
        head_files["tests/test_logic.py"] = fixture["head_tests"]
    return {**materialize(case_id, output, {
        "docs/accepted-behavior.md": fixture["contract"],
        fixture["path"]: fixture["base"],
    }, head_files), "contract": "docs/accepted-behavior.md", "code": fixture["path"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, help="CR-01, CR-02, ...")
    parser.add_argument("--out", type=Path, required=True,
                        help="Disposable parent directory (case subdir must not exist)")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.case, args.out), indent=2))
    except (ValueError, FileExistsError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Cannot build fixture: {error}\n")


if __name__ == "__main__":
    main()
