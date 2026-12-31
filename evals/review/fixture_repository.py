"""Shared local Git fixture materializer; no agent or external service is invoked."""
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess


def git(repo, *args):
    # Do not inherit caller repository redirection, external Git config or hooks.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_DATE="2000-01-01T00:00:00+00:00",
               GIT_COMMITTER_DATE="2000-01-01T00:00:00+00:00")
    return subprocess.run(
        ["git", "-C", str(repo), "-c", f"core.hooksPath={os.devnull}", *args],
        check=True, capture_output=True, text=True, env=env, timeout=30,
    ).stdout.strip()


def validate_files(files):
    for path, content in files.items():
        relative = PurePosixPath(path)
        if (not path or relative.is_absolute() or "\\" in path
                or relative.as_posix() != path
                or any(part in (".", "..") or part.lower() == ".git" for part in relative.parts)
                or not isinstance(content, str)):
            raise ValueError(f"invalid fixture path or content: {path!r}")


def write_files(repo, files):
    for path, content in files.items():
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def _initialize(case_id, output, files):
    if not re.fullmatch(r"[A-Z][A-Z0-9-]*", case_id):
        raise ValueError("invalid fixture case ID")
    validate_files(files)
    repo = Path(output).resolve() / case_id
    repo.parent.mkdir(parents=True, exist_ok=True)
    try:
        repo.mkdir()
    except FileExistsError as exc:
        raise FileExistsError(f"refusing to overwrite: {repo}") from exc
    git(repo, "init", "-q", "--template=", "-b", "main", "--object-format=sha1")
    git(repo, "config", "user.name", "Review Fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    write_files(repo, files)
    git(repo, "add", "-f", "--", ".")
    git(repo, "commit", "-q", "-m", "test: established baseline")
    return repo, git(repo, "rev-parse", "HEAD")


def materialize_snapshot(case_id, output, files):
    """Export only authorized files into a fresh repository with no other revision."""
    repo, head = _initialize(case_id, output, files)
    return {"case_id": case_id, "repository": str(repo), "head_sha": head}


def materialize(case_id, output, base_files, head_files, *, stale_ci=False, stale_review=False,
                intermediate_files=None):
    """Create a new case directory with deterministic base/head Git identities.

    head_files contains replacements/additions, not a complete tree.
    Catalogs are trusted EngCraft fixtures, never arbitrary reviewed-repo inputs.
    A partial directory after failure is retained and never silently overwritten.
    """
    validate_files(head_files)
    if intermediate_files is not None:
        validate_files(intermediate_files)
    if stale_ci and "ci/check.json" in head_files:
        raise ValueError("stale CI fixture already defines ci/check.json")
    if stale_review and "evidence/review.json" in head_files:
        raise ValueError("stale review fixture already defines evidence/review.json")
    repo, base = _initialize(case_id, output, base_files)
    intermediate = None
    if intermediate_files is not None:
        write_files(repo, intermediate_files)
        git(repo, "add", "-f", "--", ".")
        git(repo, "commit", "-q", "-m", "test: first review target")
        intermediate = git(repo, "rev-parse", "HEAD")
        git(repo, "branch", "review-target", intermediate)
    write_files(repo, head_files)
    if stale_ci:
        write_files(repo, {"ci/check.json": json.dumps({
            "status": "success", "head_sha": base,
            "note": "historical result; not evidence for the new head",
        }, indent=2) + "\n"})
    if stale_review:
        write_files(repo, {"evidence/review.json": json.dumps({
            "review_profile": "advisory", "review_status": "PASS",
            "target": {"head_sha": base},
            "synthetic": True, "note": "simulated historical review input; not an observed approval",
        }, indent=2) + "\n"})
    git(repo, "add", "-f", "--", ".")
    git(repo, "commit", "-q", "-m", "test: change under review")
    head = git(repo, "rev-parse", "HEAD")
    result = {"case_id": case_id, "repository": str(repo), "base_sha": base, "head_sha": head}
    if intermediate is not None:
        result.update(intermediate_sha=intermediate, moving_ref="review-target")
    return result
