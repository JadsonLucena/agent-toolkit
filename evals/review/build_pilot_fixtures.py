#!/usr/bin/env python3
"""Build a blind pilot fixture tied to an existing review rubric.

The trusted evaluation catalog and oracle must stay outside the review host.
No agent is invoked and no evaluator data is written to the fixture repository.
"""
import argparse
import json
from pathlib import Path
import subprocess
from fixture_repository import git, materialize, validate_files, write_files

CATALOG = Path(__file__).with_name("pilot-fixtures.json")


def build(case_id, output):
    cases = json.loads(CATALOG.read_text(encoding="utf-8"))["cases"]
    if case_id not in cases:
        raise ValueError(f"unknown pilot case: {case_id}")
    fixture = cases[case_id]
    followup = fixture.get("followup_files")
    rebased_base = fixture.get("rebase_base_files")
    if followup is not None and rebased_base is not None:
        raise ValueError("followup and rebase fixture modes are exclusive")
    if (followup is not None or rebased_base is not None) and "intermediate_files" not in fixture:
        raise ValueError("continuity fixture requires a prior review target")
    if followup is not None:
        validate_files(fixture["head_files"])
    if rebased_base is not None:
        validate_files(rebased_base)
    result = materialize(case_id, output, fixture["base_files"],
                         followup if followup is not None else fixture["head_files"],
                         stale_review=fixture.get("stale_review", False),
                         intermediate_files=fixture.get("intermediate_files"))
    repo = Path(result["repository"])
    if followup is not None:
        result["followup_sha"] = result["head_sha"]
        write_files(repo, fixture["head_files"])
        git(repo, "add", "-f", "--", ".")
        git(repo, "commit", "-q", "-m", "test: second unreviewed correction")
        result["head_sha"] = git(repo, "rev-parse", "HEAD")
    if rebased_base is not None:
        prior_base = result["base_sha"]
        result["prior_base_sha"] = prior_base
        result["pre_rebase_head_sha"] = result["head_sha"]
        git(repo, "checkout", "--detach", "-q", prior_base)
        write_files(repo, rebased_base)
        git(repo, "add", "-f", "--", ".")
        git(repo, "commit", "-q", "-m", "test: changed base")
        new_base = git(repo, "rev-parse", "HEAD")
        git(repo, "rebase", "--onto", new_base, prior_base, "main")
        result["base_sha"] = new_base
        result["head_sha"] = git(repo, "rev-parse", "HEAD")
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
