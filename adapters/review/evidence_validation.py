"""Portable Review evidence validation shared by subprocess and host-agent adapters.

This checks scope, completeness and verdict consistency. It does not prove
reviewer identity or isolation: the protected PR gate verifies those separately.
"""
from __future__ import annotations

import hashlib
import json
import re
import os
import stat
from pathlib import Path
from typing import Any

from git_scope import GitScopeError, git_inventory
from execution_evidence import ExecutionEvidenceError, validate_execution, validate_finding_integrity
from continuity import ContinuityError, plan as continuity_plan, reconcile, basis, digest

MAX_EVIDENCE_BYTES = 4 * 1024 * 1024


class EvidenceError(Exception):
    """Missing, contradictory or stale Review evidence."""


def read_json(path: Path) -> dict[str, Any]:
    try:
        # Open one bounded regular-file snapshot. POSIX flags prevent blocking
        # on a substituted FIFO or following an untrusted final symlink.
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_EVIDENCE_BYTES:
                raise EvidenceError("review evidence/context is not a bounded regular file")
            payload = stream.read(MAX_EVIDENCE_BYTES + 1)
        if len(payload) > MAX_EVIDENCE_BYTES:
            raise EvidenceError("review evidence/context exceeds size limit")
        value = json.loads(payload.decode("utf-8"))
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise EvidenceError("cannot read review evidence/context JSON") from exc
    if not isinstance(value, dict):
        raise EvidenceError("review evidence/context must be a JSON object")
    return value



def context_sha256(context: dict[str, Any]) -> str:
    """Stable byte commitment to the complete review context; not authentication."""
    try:
        payload = json.dumps(
            context, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise EvidenceError("context cannot be deterministically encoded") from exc
    return hashlib.sha256(payload).hexdigest()


def verify_context_commitment(context: dict[str, Any], expected_sha256: str) -> None:
    """Expected value MUST come from the trusted preparer/caller, never context JSON."""
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise EvidenceError("trusted expected context digest is required")
    if context_sha256(context) != expected_sha256:
        raise EvidenceError("frozen review context digest mismatch")


def review_paths(items: Any, name: str) -> set[str]:
    if not isinstance(items, list):
        raise EvidenceError(f"{name} is missing or is not an array")
    result: set[str] = set()
    for item in items:
        path = item if isinstance(item, str) else item.get("path") if isinstance(item, dict) else None
        if not isinstance(path, str) or not path or path in result:
            raise EvidenceError(f"{name} contains invalid or duplicate paths")
        result.add(path)
    return result


def assert_target_fresh(context: dict[str, Any], repo: Path) -> None:
    scope = context.get("scope")
    if not isinstance(scope, dict):
        raise EvidenceError("unfrozen review scope")
    if not isinstance(context.get("repository"), str) or Path(context["repository"]).resolve() != repo.resolve():
        raise EvidenceError("review context refers to a different repository")
    try:
        current = git_inventory(
            repo=repo.resolve(), timeout=30, from_ref=scope.get("base_ref"),
            to_ref=scope.get("head_ref"), commit_ref=scope.get("commit_ref"),
            base_branch=scope.get("base_branch"),
        )
    except (GitScopeError, OSError, ValueError) as exc:
        raise EvidenceError("cannot establish current Git target") from exc
    if current["target"] != context.get("target") or current["changed_files"] != context.get("changed_files"):
        raise EvidenceError("Git target or workspace fingerprint changed during review")


def validate_evidence(
    evidence: dict[str, Any], context: dict[str, Any], repo: Path, *,
    expected_context_sha256: str,
) -> dict[str, Any]:
    """Validate against a caller-owned frozen context, not a self-authored pack."""
    verify_context_commitment(context, expected_context_sha256)
    assert_target_fresh(context, repo)
    if not isinstance(evidence, dict):
        raise EvidenceError("reviewer evidence must be a JSON object")
    verdict = evidence.get("review_status")
    if verdict not in ("PASS", "FAIL", "INCOMPLETE"):
        raise EvidenceError("reviewer did not supply a valid review_status")
    if evidence.get("target") != context["target"]:
        raise EvidenceError("review result refers to a different base/head or scope")
    expected = review_paths(context["changed_files"], "bootstrap.changed_files")
    declared = review_paths(evidence.get("changed_files"), "review.changed_files")
    if declared != expected:
        raise EvidenceError("reviewer's changed-file inventory does not match bootstrap")
    reviewed = review_paths(evidence.get("reviewed_files"), "review.reviewed_files")
    unreviewed = review_paths(evidence.get("unreviewed_files"), "review.unreviewed_files")
    if not reviewed <= expected or not unreviewed <= expected:
        raise EvidenceError("reviewer declared out-of-scope files")
    covered = reviewed
    continuity_verified = False
    source_basis = context.get("source_basis_sha256")
    frozen = context.get("continuity_plan")
    prior = context.get("prior_evidence")
    if source_basis is not None:
        evidence = dict(evidence)
        for field, value in (("repository", context["evidence_repository"]),
                             ("source_basis_sha256", source_basis)):
            if field in evidence and evidence[field] != value:
                raise EvidenceError(f"review evidence mismatches frozen {field}")
            evidence[field] = value
    elif any(field in evidence for field in ("reuse_basis", "source_basis_sha256", "continuity")):
        raise EvidenceError("cross-round continuity is not verified; full current review required")
    try:
        if frozen is not None:
            actual_plan = continuity_plan(repo, target=context["target"], actual=expected,
                repository=context["evidence_repository"], profile=context["review_profile"],
                source_sha256=source_basis, prior=prior, prior_sha256=frozen["prior_evidence_ref"])
            if actual_plan != frozen:
                raise ContinuityError("frozen continuity plan no longer matches Git")
            covered = reconcile(repo, evidence, expected, prior, frozen, source_basis)
            continuity_verified = True
        elif "continuity" in evidence:
            raise ContinuityError("cross-round continuity is not verified; full current review required")
        elif "reuse_basis" in evidence:
            basis(evidence, expected, repo)
    except (ContinuityError, KeyError, TypeError) as exc:
        raise EvidenceError(str(exc)) from exc
    profile = context.get("review_profile", "advisory")
    if profile not in ("advisory", "gate"):
        raise EvidenceError("unknown review profile")
    declared_profile = evidence.get("review_profile")
    if declared_profile != profile:
        raise EvidenceError("review_profile mismatches frozen review context")
    if verdict == "PASS" and profile == "gate" and evidence.get("reviewer_independent") is not True:
        raise EvidenceError("gate PASS requires affirmative reviewer independence")
    findings = evidence.get("findings")
    blockers = evidence.get("blocking_findings")
    if not isinstance(findings, list):
        raise EvidenceError("findings must be an array")
    if not isinstance(blockers, list):
        raise EvidenceError("blockers must be an array")
    for item in findings + blockers:
        if not isinstance(item, dict):
            raise EvidenceError("finding must be an object")
        likelihood = item.get("likelihood")
        if likelihood is not None and likelihood not in ("high", "medium", "low"):
            raise EvidenceError("likelihood must be high, medium or low")
        origin = item.get("origin")
        if origin is not None and origin not in (
            "introduced", "pre-existing", "amplified-pre-existing"
        ):
            raise EvidenceError("invalid finding origin")
        if origin == "amplified-pre-existing" and (
            not item.get("amplification_reason")
            or item.get("disposition") not in ("fix", "decision-needed")
        ):
            raise EvidenceError("amplified-pre-existing risk requires justification and fix/decision-needed")
    external = evidence.get("external_evidence", [])
    if not isinstance(external, list):
        raise EvidenceError("external_evidence must be an array")
    for item in external:
        if (not isinstance(item, dict) or not isinstance(item.get("repository"), str)
                or not item["repository"].strip() or not isinstance(item.get("sha"), str)
                or len(item["sha"]) not in (40, 64)
                or any(c not in "0123456789abcdefABCDEF" for c in item["sha"])
                or not isinstance(item.get("files"), list)
                or not item["files"]
                or not isinstance(item.get("claim_supported"), str)
                or not item["claim_supported"].strip()):
            raise EvidenceError("external_evidence needs repository, pinned SHA, files and claim_supported")
    blockers = evidence.get("blocking_findings")
    questions = evidence.get("unresolved_questions", [])
    if not isinstance(blockers, list) or not isinstance(questions, list):
        raise EvidenceError("blockers/questions must be arrays")
    material_questions = any(
        not isinstance(question, dict) or question.get("material") is not False
        for question in questions
    )
    if verdict == "FAIL" and any(item.get("lead_confirmed") is not True for item in blockers):
        raise EvidenceError("confirmed blocking finding requires lead_confirmed=true and direct source inspection")
    if verdict == "PASS":
        if context["target"].get("workspace_multiple_versions"):
            raise EvidenceError("PASS cannot establish coverage of distinct staged/worktree versions")
        if (evidence.get("coverage_status") != "complete" or covered != expected
                or unreviewed or blockers or material_questions):
            raise EvidenceError("reviewer claimed PASS without complete native review evidence/coverage")
    if verdict == "INCOMPLETE" and blockers:
        raise EvidenceError("confirmed blockers take precedence as FAIL; retain unresolved questions")
    if verdict == "FAIL" and not blockers:
        raise EvidenceError("FAIL requires blocking findings")
    try:
        validate_finding_integrity(evidence)
    except ExecutionEvidenceError as exc:
        raise EvidenceError(str(exc)) from exc
    risk = context.get("review_risk_profile")
    plan = context.get("team_plan")
    if verdict == "PASS" and (not isinstance(plan, dict) or risk not in ("R0", "R1", "R2", "R3")):
        raise EvidenceError("PASS requires frozen risk and team plan")
    if plan is not None:
        if not isinstance(plan, dict) or plan.get("risk_profile") != risk:
            raise EvidenceError("invalid frozen team plan")
        if evidence.get("review_id") != plan.get("review_id") or evidence.get("risk_profile") != risk:
            raise EvidenceError("reviewer omitted frozen team or risk identity")
        if verdict == "PASS":
            if profile == "gate" and plan.get("lead_implemented_change"):
                raise EvidenceError("implementer/self-review cannot claim an independent PASS")
            try:
                validate_execution(evidence, plan, continuity_verified=continuity_verified)
            except ExecutionEvidenceError as exc:
                raise EvidenceError(str(exc)) from exc
    # Reviewer-supplied helper metadata is never trusted as execution history.
    evidence = dict(evidence)
    evidence["review_profile"] = profile
    evidence["context_sha256"] = expected_context_sha256
    evidence["optional_helpers"] = context["optional_helpers"]
    ocr_status = context["optional_helpers"]["ocr"]["status"]
    evidence["review_preparation"] = {
        "mode": "native-only" if ocr_status == "disabled" else "ocr-first" if ocr_status == "available" else "native-fallback",
        "git_inventory_size": len(expected),
        "execution_adapter": context.get("preparation_adapter", "host-equivalent"),
    }
    assert_target_fresh(context, repo)
    return {
        "kind": "review-invocation", "review_status": verdict,
        "review_profile": profile,
        "review_label": f"{verdict} (advisory)" if profile == "advisory" else verdict,
        "review_evidence": evidence, "native_full_scope": sorted(expected),
        "review_evidence_sha256": digest(evidence),
        "pre_pr_review_independence_verified": False,
        "note": "A separate protected PR gate verifies signed reviewer identity and independence.",
    }
