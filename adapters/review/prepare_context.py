#!/usr/bin/env python3
"""Portable review-context entrypoint with automatic optional OCR discovery.

Prepares a Git inventory plus supplementary OCR delegation data; it never
performs Code Review or confers PASS. A host agent consumes the JSON and
performs the full review under the canonical Review context.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from git_scope import git_inventory, GitScopeError
from continuity import ContinuityError, plan as continuity_plan, sha256
from evidence_validation import EvidenceError, read_json


def add_continuity_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--prior-evidence", type=Path, help="retrievable prior validated Review record")
    parser.add_argument("--expected-prior-sha256", help="prior validation receipt from trusted host state")
    parser.add_argument("--source-basis-sha256", help="trusted current authority/policy/environment basis digest")
    parser.add_argument("--evidence-repository", help="verified portable repository identity; defaults to local root")


def continuity_arguments(args: argparse.Namespace) -> dict[str, Any]:
    return {"prior_evidence_path": args.prior_evidence,
            "expected_prior_sha256": args.expected_prior_sha256,
            "source_basis_sha256": args.source_basis_sha256,
            "evidence_repository": args.evidence_repository}


def ocr_adapter(**kwargs: Any) -> dict[str, Any]:
    """Load OCR code only in the explicitly permitted OCR-first branch."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ocr"))
    from delegate import adapter  # noqa: PLC0415

    return adapter(**kwargs)

def security_guidance_adapter(**kwargs: Any) -> dict[str, Any]:
    """Load only the native read-only resolver, never execute vendor scripts."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "security-audit"))
    from resolve import adapter  # noqa: PLC0415

    return adapter(**kwargs)


def prepare_context(
    repo: Path, *, base: str | None = None, head: str | None = None,
    commit: str | None = None, base_branch: str | None = None,
    allow_ocr: bool = True, timeout: int = 30, output_language: str | None = None,
    review_profile: str = "advisory",
    allow_security_audit: bool = True,
    security_audit_root: Path | None = None,
    security_concerns: list[str] | None = None,
    security_topics: list[str] | None = None,
    prior_evidence_path: Path | None = None,
    expected_prior_sha256: str | None = None,
    source_basis_sha256: str | None = None,
    evidence_repository: str | None = None,
) -> dict[str, Any]:
    """Freeze Git scope independently of optional helpers and platform APIs."""
    if review_profile not in ("advisory", "gate"):
        raise ValueError("review_profile must be advisory or gate")
    if timeout < 1 or timeout > 120 or (commit is not None and not commit):
        raise ValueError("invalid timeout or empty commit")
    if bool(base) != bool(head) or (commit is not None and (base or head)):
        raise ValueError("supply either commit or from/to")
    if base_branch and (base or head or commit):
        raise ValueError("--base-branch cannot be combined with explicit scope")
    if output_language is not None and not re.fullmatch(
        r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", output_language,
    ):
        raise ValueError("invalid --output-language")
    repo = repo.resolve()
    inventory = git_inventory(
        repo=repo, timeout=timeout, from_ref=base, to_ref=head,
        commit_ref=commit, base_branch=base_branch,
    )
    repository_identity = evidence_repository or str(repo)
    if source_basis_sha256 is not None and not sha256(source_basis_sha256):
        raise ValueError("invalid source-basis SHA-256")
    prior, continuity = None, None
    if prior_evidence_path is not None or expected_prior_sha256 is not None:
        try:
            if prior_evidence_path is None or not expected_prior_sha256:
                raise ContinuityError("prior record and trusted receipt must both be available")
            prior = read_json(prior_evidence_path)
            continuity = continuity_plan(repo, target=inventory["target"],
                actual=set(inventory["changed_files"]), repository=repository_identity,
                profile=review_profile, source_sha256=source_basis_sha256,
                prior=prior, prior_sha256=expected_prior_sha256)
        except (ContinuityError, EvidenceError, OSError, ValueError) as exc:
            inventory["warnings"].append(f"Review continuity unavailable; full current review required: {exc}")
            prior, continuity = None, None
    if allow_ocr:
        helper = ocr_adapter(
            repo=repo, from_ref=base or base_branch,
            to_ref=head or ("HEAD" if base_branch else None),
            commit_ref=commit, ocr_bin="ocr", timeout=timeout,
        )
        helper_status = helper["status"]
    else:
        helper = {
            "status": "disabled", "ocr_reviewable_files": [],
            "ocr_excluded_files": [], "ocr_rule_groups": [],
            "ocr_unaccounted_files": [], "diagnostics": [],
        }
        helper_status = "disabled"
    groups = []
    for item in helper.get("ocr_rule_groups", []):
        if not isinstance(item, dict):
            continue
        group = dict(item)
        if str(group.get("source", "")).lower() == "system":
            group["generic"] = True
            group["binding"] = False
        groups.append(group)
    if allow_security_audit:
        try:
            security = security_guidance_adapter(
                changed_files=inventory["changed_files"],
                concerns=security_concerns, topics=security_topics,
                skill_root=security_audit_root,
            )
        except (ImportError, OSError, ValueError) as exc:
            security = {
                "status": "unavailable", "mode": "guidance",
                "selected_references": [],
                "diagnostics": [f"optional resolver unavailable: {type(exc).__name__}"],
                "review_performed": False, "review_verdict": None,
            }
    else:
        security = {
            "status": "disabled", "mode": "guidance",
            "selected_references": [], "diagnostics": [],
            "review_performed": False, "review_verdict": None,
        }
    excluded = [
        {"path": item["path"], "reason": item.get("exclude_reason", "helper-filtered")}
        for item in helper.get("ocr_excluded_files", [])
        if isinstance(item, dict) and item.get("path") in inventory["changed_files"]
    ]
    return {
        "kind": "review-context", "schema_version": "1",
        "review_profile": review_profile,
        "repository": str(repo),
        "scope": {"base_ref": base, "head_ref": head,
                  "commit_ref": commit, "base_branch": base_branch},
        "target": inventory["target"], "mode": inventory["mode"],
        "changed_files": inventory["changed_files"],
        "review_required_files": continuity["required_files"] if continuity else inventory["changed_files"],
        "continuity_supported": continuity is not None,
        "continuity_plan": continuity,
        "prior_evidence": prior,
        "source_basis_sha256": source_basis_sha256,
        "evidence_repository": repository_identity,
        "helper_excluded_requires_native_review": excluded,
        "warnings": inventory.get("warnings", []),
        "output_language": output_language,
        "optional_helpers": {"security_audit": security, "ocr": {
            "status": helper_status,
            "reviewable_files": helper.get("ocr_reviewable_files", []),
            "excluded_files": helper.get("ocr_excluded_files", []),
            "rule_groups": groups,
            "unaccounted_files": helper.get("ocr_unaccounted_files", []),
            "diagnostics": helper.get("diagnostics", []),
        }},
        "review_performed": False, "review_verdict": None,
    }

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--from", dest="base")
    ap.add_argument("--to", dest="head")
    ap.add_argument("--commit")
    ap.add_argument("--base-branch")
    ap.add_argument("--no-ocr", action="store_true")
    ap.add_argument("--no-security-audit", action="store_true")
    ap.add_argument("--security-audit-root", type=Path)
    ap.add_argument("--security-topic", action="append", default=[],
                    help="optional explicit security surface used only for guidance selection")
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--output-language")
    ap.add_argument("--review-profile", choices=("advisory", "gate"), default="advisory")
    add_continuity_arguments(ap)
    args = ap.parse_args(argv)
    try:
        payload = prepare_context(
            args.repo, base=args.base, head=args.head, commit=args.commit,
            base_branch=args.base_branch, allow_ocr=not args.no_ocr,
            timeout=args.timeout, output_language=args.output_language,
            review_profile=args.review_profile,
            allow_security_audit=not args.no_security_audit,
            security_audit_root=args.security_audit_root,
            security_topics=args.security_topic,
            **continuity_arguments(args),
        )
    except (GitScopeError, ValueError, OSError) as exc:
        print(json.dumps({"kind": "review-context", "status": "blocked",
                          "diagnostics": [str(exc)], "review_performed": False,
                          "review_verdict": None}))
        return 2
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
