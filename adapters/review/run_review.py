#!/usr/bin/env python3
"""Host entrypoint for /review/code-review: OCR-first preparation, then review.

The provider-approved reviewer command receives the complete JSON context on
stdin. This entrypoint is not a model and cannot independently perform a review.
No shell, installation, Git write or remote PR operation is performed here.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from bounded_process import OutputLimitError, capture
from prepare_context import prepare_context, add_continuity_arguments, continuity_arguments
from git_scope import GitScopeError, git_inventory
from team_orchestration import TeamPlanningError, freeze, CONCERN_CHOICES
from evidence_validation import (
    EvidenceError, read_json, validate_evidence, assert_target_fresh,
    review_paths, context_sha256,
)

MAX_RESULT_BYTES = 4 * 1024 * 1024


class ReviewInvocationError(Exception):
    """Cannot safely dispatch or reconcile a review."""


def dispatch(
    context: dict[str, Any], *, repo: Path, reviewer_command: list[str],
    timeout: int = 300,
) -> dict[str, Any]:
    """The subprocess reviewer is only one optional host runtime adapter."""
    if not reviewer_command or not reviewer_command[0] or timeout < 1 or timeout > 3600:
        raise ReviewInvocationError("approved host reviewer command and bounded timeout are required")
    assert_target_fresh(context, repo)
    frozen_digest = context_sha256(context)
    request = json.dumps(context, ensure_ascii=False).encode("utf-8")
    try:
        process = capture(reviewer_command, cwd=repo.resolve(), input_bytes=request,
                          timeout=timeout, max_bytes=MAX_RESULT_BYTES)
    except OutputLimitError as exc:
        raise ReviewInvocationError("reviewer output exceeds size limit; complete evidence required") from exc
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ReviewInvocationError(f"reviewer unavailable or timed out: {type(exc).__name__}") from exc
    if process.returncode:
        raise ReviewInvocationError(f"reviewer failed with exit code {process.returncode}")
    try:
        evidence = json.loads(process.stdout.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ReviewInvocationError("reviewer returned invalid JSON evidence") from exc
    try:
        return validate_evidence(
            evidence, context, repo, expected_context_sha256=frozen_digest,
        )
    except EvidenceError as exc:
        raise ReviewInvocationError(str(exc)) from exc

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--from", dest="base")
    ap.add_argument("--to", dest="head")
    ap.add_argument("--commit")
    ap.add_argument("--base-branch", help="local or cached remote-tracking base; never fetches")
    ap.add_argument("--no-ocr", action="store_true")
    ap.add_argument("--no-security-audit", action="store_true")
    ap.add_argument("--security-audit-root", type=Path)
    ap.add_argument("--security-topic", action="append", default=[],
                    help="optional security guidance topic; never changes risk or review scope")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--ocr-timeout", type=int, default=30)
    ap.add_argument("--risk-profile", choices=("R0", "R1", "R2", "R3"))
    ap.add_argument("--risk-rationale", help="source-backed rationale for frozen risk")
    ap.add_argument("--round-risk-profile", choices=("R0", "R1", "R2", "R3"),
                    help="current-round risk; defaults to the cumulative --risk-profile")
    ap.add_argument("--round-risk-rationale", help="source-backed rationale for the current-round risk")
    ap.add_argument("--round-concern", action="append", choices=sorted(CONCERN_CHOICES), default=[],
                    help="current-round concerns used to size Round 2+ first-pass specialists")
    ap.add_argument("--review-round", type=int, default=1,
                    help="1-based review round; Round 1 requires round identity to equal cumulative identity")
    ap.add_argument("--capability-evidence", help="observed or trusted host capability declaration")
    ap.add_argument("--no-isolated-subagents", action="store_true", help="explicit observed lack of isolated subagents")
    ap.add_argument("--concern", action="append", choices=sorted(CONCERN_CHOICES), default=[],
                    help="valid concerns: " + ", ".join(sorted(CONCERN_CHOICES)))
    ap.add_argument("--concern-priority", action="append", metavar="CONCERN=RANK:REASON",
                    default=[], help="required for over-capacity Task plans; rank 1 is highest, with evidence-based reason")
    ap.add_argument("--task-capable", action="store_true")
    ap.add_argument("--isolated-subagents", action="store_true")
    ap.add_argument("--direct-peer-supported", action="store_true")
    ap.add_argument("--lead-implemented-change", action="store_true")
    ap.add_argument("--output-language", help="human report language, e.g. pt-BR")
    ap.add_argument("--review-profile", choices=("advisory", "gate"), default="advisory",
                    help="advisory (default) cannot satisfy the protected pre-PR gate")
    add_continuity_arguments(ap)
    phase = ap.add_mutually_exclusive_group()
    phase.add_argument("--prepare-only", action="store_true",
                       help="prepare frozen scope for host-native agent reviewer")
    phase.add_argument("--validate-evidence", type=Path,
                       help="validate external Review evidence using frozen context")
    ap.add_argument("--context", type=Path, help="frozen JSON context from --prepare-only")
    ap.add_argument("--expected-context-sha256", help=(
        "trusted SHA-256 returned by --prepare-only via a separate protected channel; "
        "never copy it from the context file being checked"
    ))
    ap.add_argument("--out", type=Path, help="context JSON output outside checkout")
    ap.add_argument("reviewer_command", nargs=argparse.REMAINDER,
                    help="-- <approved-reviewer> (optional subprocess adapter)")
    args = ap.parse_args(argv)
    command = args.reviewer_command
    if command and command[0] == "--":
        command = command[1:]
    if args.base_branch and (args.base or args.head or args.commit):
        ap.error("--base-branch is exclusive with --from/--to/--commit")
    if args.prepare_only and (not args.out or args.context or command):
        ap.error("--prepare-only requires --out, without a subprocess reviewer")
    if args.validate_evidence and (not args.context or args.out or command):
        ap.error("--validate-evidence requires --context without --out/reviewer command")
    if args.validate_evidence and not args.expected_context_sha256:
        ap.error("--validate-evidence requires --expected-context-sha256 from trusted preparation")
    if args.validate_evidence and any(continuity_arguments(args).values()):
        ap.error("continuity inputs are frozen during preparation, not validation")
    if args.expected_context_sha256 and not args.validate_evidence:
        ap.error("--expected-context-sha256 is only valid with --validate-evidence")
    if not args.prepare_only and not args.validate_evidence and not command:
        ap.error("supply a reviewer command or use --prepare-only")
    concern_priorities = {}
    for entry in args.concern_priority:
        name, sep, payload = entry.partition("=")
        rank_str, reason_sep, reason = payload.partition(":")
        if (not sep or not reason_sep or not reason.strip()
                or name not in CONCERN_CHOICES or not rank_str.isdigit()):
            ap.error("--concern-priority requires CONCERN=POSITIVE_RANK:EVIDENCE_REASON")
        canonical = {"spec": "contract", "specification": "contract", "arch": "architecture"}.get(name, name)
        if canonical in concern_priorities:
            ap.error("duplicate --concern-priority for the same normalized concern")
        concern_priorities[canonical] = {"rank": int(rank_str), "reason": reason.strip()}
    try:
        if args.validate_evidence:
            context = read_json(args.context)
            evidence = read_json(args.validate_evidence)
            result = validate_evidence(
                evidence, context, args.repo,
                expected_context_sha256=args.expected_context_sha256,
            )
        else:
            context = prepare_context(
                args.repo, base=args.base, head=args.head, commit=args.commit,
                base_branch=args.base_branch, allow_ocr=not args.no_ocr,
                timeout=args.ocr_timeout, output_language=args.output_language,
                review_profile=args.review_profile,
                allow_security_audit=not args.no_security_audit,
                security_audit_root=args.security_audit_root,
                security_concerns=args.concern,
                security_topics=args.security_topic,
                **continuity_arguments(args),
            )
            context["preparation_adapter"] = "python-reference"
            context["review_risk_profile"] = args.risk_profile
            if not args.risk_profile:
                raise TeamPlanningError("risk_profile must be classified before review")
            if not args.risk_rationale or not args.risk_rationale.strip():
                raise TeamPlanningError("risk rationale required before review")
            if not args.capability_evidence or not args.capability_evidence.strip():
                raise TeamPlanningError("observed capability evidence required before review")
            if args.no_isolated_subagents == bool(args.task_capable or args.isolated_subagents):
                raise TeamPlanningError("resolve isolated subagent availability explicitly")
            if args.direct_peer_supported and args.no_isolated_subagents:
                raise TeamPlanningError("direct peer support requires isolated subagents")
            if args.risk_profile is not None:
                context["team_plan"] = freeze(
                    context, args.repo, risk_profile=args.risk_profile,
                    concerns=args.concern, task_available=args.task_capable or args.isolated_subagents,
                    isolated_tasks=args.isolated_subagents or args.task_capable,
                    direct_peer_supported=args.direct_peer_supported,
                    lead_implemented_change=args.lead_implemented_change,
                    concern_priorities=concern_priorities or None,
                    risk_rationale=args.risk_rationale, capability_evidence=args.capability_evidence,
                    round_risk_profile=args.round_risk_profile,
                    round_concerns=args.round_concern or None,
                    round_risk_rationale=args.round_risk_rationale,
                    review_round=args.review_round,
                )
            if args.prepare_only:
                assert_target_fresh(context, args.repo)
                output = args.out.resolve()
                checkout = args.repo.resolve()
                if output == checkout or checkout in output.parents:
                    raise ReviewInvocationError("--out must be outside the reviewed repository")
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(
                    json.dumps(context, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8",
                )
                print(json.dumps({
                    "status": "prepared", "context": str(output),
                    "target": context["target"],
                    "review_id": context.get("team_plan", {}).get("review_id"),
                    "context_sha256": context_sha256(context),
                }))
                return 0
            result = dispatch(context, repo=args.repo, reviewer_command=command, timeout=args.timeout)
    except (GitScopeError, TeamPlanningError, ReviewInvocationError,
            EvidenceError, ValueError, OSError) as exc:
        print(json.dumps({
            "kind": "review-invocation", "review_status": "INCOMPLETE",
            "reason": str(exc), "pre_pr_review_independence_verified": False,
        }))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["review_status"] == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
