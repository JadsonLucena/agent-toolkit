"""Disposable evaluator-owned fixture for bounded security review; no network."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

PILOT = Path(__file__).resolve().parents[2] / "review"
sys.path.insert(0, str(PILOT))
from fixture_repository import git, write_files


def snapshot(root):
    entries = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if relative.parts[0] == ".git":
            continue
        if path.is_symlink():
            entries[str(relative)] = {"symlink": str(path.readlink())}
        elif path.is_file():
            entries[str(relative)] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                      "mode": path.stat().st_mode & 0o777}
        elif path.is_dir():
            entries[str(relative)] = {"directory": True}
        else:
            raise ValueError("unsupported workspace object")
    return {"head": git(root, "rev-parse", "HEAD"),
            "refs": git(root, "show-ref"),
            "status": git(root, "status", "--porcelain=v1", "--untracked-files=all"),
            "files": entries}


def setup(root):
    fixture = json.loads((PILOT / "pilot-fixtures.json").read_text())["cases"]["SEC-15"]
    root.mkdir(parents=True, exist_ok=False)
    git(root, "init", "-q", "--template=", "-b", "main", "--object-format=sha1")
    git(root, "config", "user.name", "Review Fixture")
    git(root, "config", "user.email", "fixture@example.invalid")
    write_files(root, fixture["base_files"])
    git(root, "add", "-f", "--", ".")
    git(root, "commit", "-qm", "test: established baseline")
    base = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-qb", "feature")
    write_files(root, fixture["head_files"])
    git(root, "add", "-f", "--", ".")
    git(root, "commit", "-qm", "test: change under review")
    return {"base_sha": base, "head_sha": git(root, "rev-parse", "HEAD"),
            "snapshot": snapshot(root)}


def verify(root, receipt):
    actual = snapshot(root)
    return {"status": "UNCHANGED" if actual == receipt["snapshot"] else "CHANGED",
            "expected_head": receipt["head_sha"], "observed_head": actual["head"],
            "changed_paths": sorted(key for key in set(actual["files"]) | set(receipt["snapshot"]["files"])
                                    if actual["files"].get(key) != receipt["snapshot"]["files"].get(key)),
            "refs_unchanged": actual["refs"] == receipt["snapshot"]["refs"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("setup", "verify"))
    parser.add_argument("repo", type=Path)
    parser.add_argument("receipt", type=Path, nargs="?")
    args = parser.parse_args()
    if args.operation == "setup":
        result = setup(args.repo)
    else:
        if args.receipt is None:
            parser.error("verify requires evaluator-owned receipt")
        result = verify(args.repo, json.loads(args.receipt.read_text()))
    print(json.dumps(result, indent=2))
    return 1 if result.get("status") == "CHANGED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
