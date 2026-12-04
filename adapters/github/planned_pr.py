"""Trusted-host composition of approved Design Plan and signed Review/check gate.

No CLI, unsigned path, authority discovery or implicit plan applicability.
The trusted host selects this entrypoint for planned work, authenticates its
callbacks and owns exclusive operation control through reconciliation.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

from . import guarded_pr
from adapters.delivery.plans import PlanError
from adapters.delivery.plan_guard import PlanGate


def publish_planned_pr(
    plan_gate: PlanGate, event: dict[str, Any], *,
    repository_binding: Callable[[str, Path], str],
    observe_pr: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]],
    repo: Path, base_ref: str, head_ref: str, evidence_path: Path,
    signature_path: Path, trust_policy_path: Path, title: str, body_file: Path,
    draft: bool = False, remote: str = "origin", timeout: int = 300,
) -> dict[str, Any]:
    """Create once, with both applicable gates bound to one target.

    repository_binding and observe_pr are protected host callbacks, not values
    supplied by an implementation agent. The latter must independently attest
    the actual remote result before PlanGate confirms it.
    """
    repo = repo.resolve()
    event = deepcopy(event)

    def authorize(receipt: dict[str, Any]) -> None:
        try:
            if event.get("base_ref") != base_ref or event.get("head_ref") != head_ref:
                raise PlanError("planned PR refs differ from publication request")
            planned = plan_gate.authorize_pr(repo, deepcopy(event))
            if (planned.get("base_sha") != receipt.get("base_sha")
                    or planned.get("head_sha") != receipt.get("head_sha")
                    or planned.get("repository") != event.get("repository_ref")
                    or repository_binding(planned["repository"], repo) != receipt.get("repository")):
                raise PlanError("plan and signed Review refer to different repository or revisions")
        except PlanError as exc:
            raise guarded_pr.GateError(str(exc)) from exc

    try:
        receipt, revalidate = guarded_pr._prepare_guard(
            repo, base_ref, head_ref, evidence_path, signature_path,
            trust_policy_path, remote=remote, timeout=timeout, authorize=authorize)
        # Refresh plan approval after the earlier signed verification.
        # Publication then rechecks the original signed inputs, so this
        # potentially lengthy host callback cannot reopen a stale grant.
        authorize(receipt)
        outcome = guarded_pr._publish_verified(receipt, repo, base_ref, head_ref,
                                               title, body_file, draft, remote, timeout,
                                               revalidate=revalidate)
    except (guarded_pr.GateError, PlanError) as exc:
        return {"status": "blocked", "reason": str(exc)}
    if outcome["status"] != "passed":
        return outcome  # never replay an uncertain creation automatically
    try:
        observed = observe_pr(deepcopy(event), deepcopy(outcome))
        if (not isinstance(observed, dict)
                or any(observed.get(key) != value for key, value in event.items())
                or observed.get("remote_pr_ref") != outcome["created_pr_url"]):
            raise PlanError("observed PR is not bound to the authorized operation")
        plan_gate.confirm_pr(repo, observed)
    except Exception as exc:
        # The effect already occurred. Do not report a clean denial or retry.
        return {**outcome, "status": "created_unverified",
                "reason": f"plan confirmation unavailable: {type(exc).__name__}: {exc}"}
    return {**outcome, "plan_confirmed": True}
