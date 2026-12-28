"""Shared semantic validation of Review execution records.

Checks declarations and frozen-plan consistency, not the truth of source
reads, Task identities, risk classification or runtime isolation. A protected
deployment must obtain those observations from a trusted host.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

CONCERN_ROLES = {
    "contract": "specification-reviewer",
    "correctness": "correctness-reviewer",
    "security": "security-reviewer",
    "reliability": "reliability-reviewer",
    "testing": "testing-reviewer",
    "architecture": "architecture-reviewer",
}
CONCERN_ALIASES = {"specification": "contract", "spec": "contract", "arch": "architecture"}
CONCERN_CHOICES = frozenset(CONCERN_ROLES) | frozenset(CONCERN_ALIASES)
BOUNDS = {"R0": (0, 0), "R1": (0, 1), "R2": (2, 4), "R3": (3, 5)}


def required_floor_roles(identity: dict[str, Any], dispatched_roles: set[str]) -> list[str]:
    """Return the cumulative lenses a reduced round still owes before PASS.

    A concern omitted by the cap at the cumulative risk itself is a ranked,
    accepted omission; the same omission in a lower-risk round is not.
    """
    round_concerns = set(identity.get("round_concerns") or [])
    reduced_round = identity.get("round_risk_profile", identity["risk_profile"]) != identity["risk_profile"]
    return [
        CONCERN_ROLES[concern]
        for concern in identity.get("cumulative_concerns") or []
        if concern not in round_concerns
        or (reduced_round and CONCERN_ROLES[concern] not in dispatched_roles)
    ]


class ExecutionEvidenceError(ValueError):
    """Missing or incompatible execution evidence."""


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _strings(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(_text(x) for x in value)


def candidate_digest(candidate: dict[str, Any]) -> str:
    """Bind the exact candidate payload, not just its reusable identifier."""
    return hashlib.sha256(json.dumps(candidate, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def _candidate_coverage(records: Any, candidates: dict[str, dict]) -> dict[str, str]:
    if not isinstance(records, list):
        raise ExecutionEvidenceError("missing candidate verification records")
    covered: dict[str, str] = {}
    for item in records:
        if not isinstance(item, dict) or not _text(item.get("finding_id")):
            raise ExecutionEvidenceError("invalid verified candidate")
        ident = item["finding_id"]
        if ident in covered or ident not in candidates:
            raise ExecutionEvidenceError("unknown or duplicate verified candidate")
        if item.get("candidate_digest") != candidate_digest(candidates[ident]):
            raise ExecutionEvidenceError("candidate verification payload changed")
        if (item.get("verification_status") not in ("confirmed", "supported", "unverified", "refuted")
                or not _text(item.get("location")) or ":" not in item["location"]
                or not _text(item.get("source_evidence"))):
            raise ExecutionEvidenceError("candidate lacks source verification evidence")
        covered[ident] = item["verification_status"]
    return covered


def _validate_candidate_verification(evidence: dict, verification: dict,
                                     raw: list[dict], first_pass_ids: set[str]) -> None:
    """Check coverage of current candidates; does not authenticate host claims."""
    candidates = {item["finding_id"]: item for item in raw}
    if verification["mode"] == "isolated-agent":
        rounds = verification.get("verification_rounds")
        if not raw and rounds is None:
            return  # existing empty-candidate records remain compatible
        if not isinstance(rounds, list) or not rounds:
            raise ExecutionEvidenceError("missing candidate verification rounds")
        covered: dict[str, str] = {}
        seen_tasks = set(first_pass_ids)
        seen_tasks.update(item["source_task_id"] for item in raw
                          if _text(item.get("source_task_id")))
        for round_ in rounds:
            if (not isinstance(round_, dict) or not _text(round_.get("task_id"))
                    or round_["task_id"] in seen_tasks
                    or round_.get("review_id") != evidence.get("review_id")
                    or round_.get("repository") != evidence.get("repository")
                    or round_.get("target") != evidence.get("target")
                    or round_.get("verification_method") != "source-inspection"
                    or not _strings(round_.get("inspected_files"))):
                raise ExecutionEvidenceError("candidate verification round is stale, reused or unsupported")
            seen_tasks.add(round_["task_id"])
            covered.update(_candidate_coverage(round_.get("verified_findings"), candidates))
        if verification["task_id"] != rounds[-1]["task_id"]:
            raise ExecutionEvidenceError("verification summary does not identify final round")
    else:
        if not raw and "candidate_verifications" not in verification:
            return
        covered = _candidate_coverage(verification.get("candidate_verifications"), candidates)
    if set(covered) != set(candidates) or "unverified" in covered.values():
        raise ExecutionEvidenceError("required final candidate verification incomplete")
    reconciliations = evidence.get("verification_reconciliation", {})
    if not isinstance(reconciliations, dict):
        raise ExecutionEvidenceError("invalid candidate verification reconciliation")
    for ident, status in covered.items():
        disposition = evidence.get("finding_dispositions", {}).get(ident)
        if ((status == "refuted" and disposition == "confirmed")
                or (status == "confirmed" and disposition == "refuted")):
            if not _text(reconciliations.get(ident)):
                raise ExecutionEvidenceError("lead disposition contradicts verifier without source-backed reconciliation")


def find_direct_exchange(events: Any, ids: set[str], review_id: str) -> tuple[int, int] | None:
    """Return audit indices of the first delivered, correlated exchange."""
    if not isinstance(events, list):
        return None
    requests: dict[str, tuple[int, dict]] = {}
    for index, event in enumerate(events):
        if (not isinstance(event, dict) or event.get("review_id") != review_id
                or event.get("via") != "direct-peer" or event.get("status") != "delivered"):
            continue
        src, dst = event.get("sender_task_id"), event.get("recipient_task_id")
        thread, message = event.get("thread_id"), event.get("message_id")
        if (not _text(src) or not _text(dst) or src not in ids or dst not in ids
                or src == dst or not _text(thread) or not _text(message)
                or not _strings(event.get("evidence_refs"))
                or any(":" not in ref for ref in event["evidence_refs"])
                or not _text(event.get("subject"))):
            continue
        if event.get("kind") in ("question", "challenge"):
            requests[message] = (index, event)
        response_to = event.get("response_to")
        if event.get("kind") == "response" and _text(response_to):
            match = requests.get(response_to)
            if match is not None:
                prior_index, prior = match
                if (prior["thread_id"] == thread
                        and src == prior["recipient_task_id"] and dst == prior["sender_task_id"]):
                    return prior_index, index
    return None


def direct_exchange_observed(events: Any, ids: set[str], review_id: str) -> bool:
    """Check a bounded direct-peer audit for a delivered, correlated exchange."""
    return find_direct_exchange(events, ids, review_id) is not None


def validate_finding_integrity(evidence: dict[str, Any], *, verdict: str | None = None) -> None:
    """Check relations among declared decisions, not whether source claims are true.

    Both inventories are explicit, and blockers must be exactly the normalized
    inventory's confirmed blocker subset.
    """
    verdict = verdict if verdict is not None else evidence.get("review_status")
    findings = evidence.get("findings")
    blockers = evidence.get("blocking_findings")

    def index(items, label):
        if not isinstance(items, list):
            raise ExecutionEvidenceError(f"{label} must be an array")
        result = {}
        for item in items:
            if not isinstance(item, dict):
                raise ExecutionEvidenceError(f"{label} must contain objects")
            ident = item.get("id")
            if not _text(ident) or ident in result:
                raise ExecutionEvidenceError(f"{label} contains missing or duplicate finding identity")
            if "finding_id" in item:
                raise ExecutionEvidenceError("normalized findings and blocker summaries use id, not finding_id")
            if "blocks_review" in item and type(item["blocks_review"]) is not bool:
                raise ExecutionEvidenceError("blocks_review must be Boolean")
            if "lead_confirmed" in item and type(item["lead_confirmed"]) is not bool:
                raise ExecutionEvidenceError("lead_confirmed must be Boolean")
            result[ident] = item
        return result

    normalized = index(findings, "findings")
    blocking = index(blockers, "blocking_findings")
    declared = {ident: item for ident, item in normalized.items()
                if item.get("blocks_review") is True and item.get("lead_confirmed") is True}
    for item in list(normalized.values()) + list(blocking.values()):
        if item.get("blocks_review") is True and item.get("verification_status") == "refuted":
            raise ExecutionEvidenceError("refuted finding cannot block review")
    for item in declared.values():
        if item.get("verification_status") in ("refuted", "unverified"):
            raise ExecutionEvidenceError("normalized blocker lacks confirmed source inspection")
    for item in blocking.values():
        if (item.get("lead_confirmed") is not True or item.get("blocks_review") is False
                or item.get("verification_status") in ("refuted", "unverified")):
            raise ExecutionEvidenceError("blocker lacks lead_confirmed source inspection")
    if set(declared) != set(blocking):
        raise ExecutionEvidenceError("blocking_findings contradict normalized confirmed blockers")
    for ident, item in blocking.items():
        # Blocker summaries can omit fields, but may not contradict them.
        if any(key in normalized[ident] and value != normalized[ident][key]
               for key, value in item.items()):
            raise ExecutionEvidenceError("blocker summary contradicts normalized finding")
    if verdict == "PASS" and (blocking or any(f.get("blocks_review") is True for f in normalized.values())):
        raise ExecutionEvidenceError("PASS contradicts blocking or unresolved finding")
    if verdict == "FAIL" and not blocking:
        raise ExecutionEvidenceError("FAIL requires confirmed blockers")
    if verdict == "INCOMPLETE" and blocking:
        raise ExecutionEvidenceError("confirmed blockers take precedence as FAIL")
    if verdict != "PASS":
        return

    raw = evidence.get("raw_findings", [])
    dispositions = evidence.get("finding_dispositions", {})
    if not isinstance(raw, list) or not all(isinstance(item, dict) and _text(item.get("finding_id")) for item in raw):
        raise ExecutionEvidenceError("invalid raw finding inventory")
    candidates = {item["finding_id"] for item in raw}
    if len(candidates) != len(raw) or not isinstance(dispositions, dict) or set(dispositions) != candidates or any(
            decision not in ("confirmed", "refuted", "deferred") for decision in dispositions.values()):
        raise ExecutionEvidenceError("candidate disposition coverage incomplete")
    retained: dict[str, list[dict]] = {}
    for item in normalized.values():
        ids = item.get("raw_source_ids", [])
        if not isinstance(ids, list) or any(not _text(x) or x not in candidates for x in ids) or len(set(ids)) != len(ids):
            raise ExecutionEvidenceError("final finding has invalid raw candidate provenance")
        for ident in ids:
            retained.setdefault(ident, []).append(item)
    for ident, decision in dispositions.items():
        linked = retained.get(ident, [])
        if decision == "confirmed" and not any(f.get("verification_status") in ("confirmed", "supported") for f in linked):
            raise ExecutionEvidenceError("confirmed raw candidate omitted from normalized findings")
        if decision == "deferred" and not any(f.get("disposition") == "defer" and f.get("blocks_review") is False
                                              and _text(f.get("blocking_justification")) for f in linked):
            raise ExecutionEvidenceError("deferred candidate lacks explicit nonblocking disposition")
        if decision == "refuted" and any(f.get("verification_status") == "confirmed" for f in linked):
            raise ExecutionEvidenceError("refuted raw candidate contradicts confirmed normalized finding")


def validate_execution(evidence: dict[str, Any], plan: dict[str, Any] | None = None, *,
                       continuity_verified: bool = False) -> None:
    """Validate a complete PASS; only the caller's successful reconciliation establishes continuity."""
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise ExecutionEvidenceError(message)

    validate_finding_integrity(evidence, verdict="PASS")
    risk = evidence.get("risk_profile")
    require(isinstance(risk, str) and risk in BOUNDS, "missing or invalid risk_profile")
    require("round_risk_profile" in evidence, "missing round_risk_profile")
    sizing_risk = evidence.get("round_risk_profile")
    require(isinstance(sizing_risk, str) and sizing_risk in BOUNDS, "missing or invalid round_risk_profile")
    require(("R0", "R1", "R2", "R3").index(sizing_risk) <= ("R0", "R1", "R2", "R3").index(risk),
            "round risk cannot exceed cumulative risk")
    require(_text(evidence.get("round_risk_rationale")), "missing round_risk_rationale")
    round_concerns = evidence.get("round_concerns")
    require(isinstance(round_concerns, list) and all(isinstance(x, str) and x in CONCERN_ROLES for x in round_concerns),
            "missing or invalid round_concerns")
    cumulative_concerns = evidence.get("cumulative_concerns")
    require(isinstance(cumulative_concerns, list) and all(isinstance(x, str) and x in CONCERN_ROLES for x in cumulative_concerns),
            "missing or invalid cumulative_concerns")
    require(set(round_concerns) <= set(cumulative_concerns), "round concerns must be declared cumulative concerns")
    review_round = evidence.get("review_round")
    require(type(review_round) is int and review_round >= 1, "missing or invalid review_round")
    if review_round == 1:
        require(sizing_risk == risk and set(round_concerns) == set(cumulative_concerns),
                "Round 1 round identity must equal the cumulative identity")
    else:
        require(continuity_verified is True, "later review rounds require verified continuity")
    for key in ("review_id", "risk_rationale", "capability_evidence", "review_rationale"):
        require(_text(evidence.get(key)), f"missing {key}")
    caps = evidence.get("capabilities")
    require(isinstance(caps, dict) and all(type(caps.get(k)) is bool for k in
            ("task_available", "isolated_tasks", "direct_peer_supported")),
            "missing observed runtime capabilities")
    require(not caps["isolated_tasks"] or caps["task_available"], "inconsistent isolated Task capability")
    require(not caps["direct_peer_supported"] or caps["isolated_tasks"], "inconsistent peer capability")
    sizing = evidence.get("n_justification")
    require(isinstance(sizing, dict), "missing n_justification")
    concerns = sizing.get("distinct_concerns")
    require(isinstance(concerns, list) and all(isinstance(x, str) and x in CONCERN_ROLES for x in concerns),
            "missing or invalid distinct concerns")
    require(len(set(concerns)) == len(concerns), "duplicate distinct concerns")
    require(set(concerns) == set(round_concerns), "distinct_concerns must match round_concerns")
    minimum, maximum = BOUNDS[sizing_risk]
    require(type(sizing.get("minimum")) is int and type(sizing.get("maximum")) is int
            and (sizing["minimum"], sizing["maximum"]) == (minimum, maximum), "risk sizing bounds mismatch")
    available = caps["task_available"] and caps["isolated_tasks"]
    use_team = available and sizing_risk != "R0" and (sizing_risk in ("R2", "R3") or bool(concerns))
    if sizing_risk == "R2" and available:
        require(len(concerns) >= minimum, "R2 requires at least two distinct concerns")
    if sizing_risk == "R3":
        require(bool(concerns), "R3 requires genuine distinct concerns")
    if risk == "R2" and available:
        require(len(set(cumulative_concerns)) >= BOUNDS[risk][0], "R2 requires at least two distinct cumulative concerns")
    if risk == "R3":
        require(bool(cumulative_concerns), "R3 requires genuine cumulative concerns")
    ranked = concerns
    if use_team and len(concerns) > maximum:
        ranking = sizing.get("priority_ranking")
        require(isinstance(ranking, list) and len(ranking) == len(concerns), "missing evidence-based concern ranking")
        require(all(isinstance(x, dict) and isinstance(x.get("concern"), str)
                    and type(x.get("rank")) is int and x["rank"] > 0
                    and _text(x.get("reason")) for x in ranking), "invalid concern ranking")
        require({x["concern"] for x in ranking} == set(concerns)
                and len({x["rank"] for x in ranking}) == len(concerns), "incomplete concern ranking")
        ranked = [x["concern"] for x in sorted(ranking, key=lambda x: x["rank"])]
    expected_roles = {CONCERN_ROLES[x] for x in ranked[:maximum]} if use_team else set()
    members = evidence.get("team_members")
    require(isinstance(members, list) and all(isinstance(m, dict)
            and _text(m.get("role")) and _text(m.get("reason")) and _text(m.get("task_id"))
            for m in members), "missing specialist Task evidence")
    ids = {m["task_id"] for m in members}
    roles = {m["role"] for m in members}
    require(len(ids) == len(roles) == len(members), "duplicate specialist role or Task ID")
    require(roles == expected_roles, "specialist allocation conflicts with frozen risk/capabilities")
    require(type(sizing.get("selected")) is int and sizing["selected"] == len(members),
            "specialist N mismatch")
    floor_needed = set(required_floor_roles(evidence, roles))
    activations = evidence.get("floor_activations", [])
    require(isinstance(activations, list) and all(
        isinstance(item, dict) and _text(item.get("role")) and _text(item.get("reason"))
        and _text(item.get("task_id")) for item in activations
    ), "invalid still-reachable floor activations")
    activated = {item["role"] for item in activations}
    activation_ids = {item["task_id"] for item in activations}
    require(len(activated) == len(activation_ids) == len(activations),
            "duplicate still-reachable floor activation")
    require(activation_ids.isdisjoint(ids), "floor activation reused a first-pass Task ID")
    if available and floor_needed:
        require(activated == floor_needed, "still-reachable cumulative lens not activated")
    else:
        require(not activations, "unexpected still-reachable floor activation")
    ids |= activation_ids
    omissions = sizing.get("omitted_roles")
    require(isinstance(omissions, dict) and set(omissions) == set(CONCERN_ROLES.values()) - roles
            and all(_text(x) for x in omissions.values()), "missing omitted-role rationale")
    if use_team and sizing_risk == "R3" and len(members) < minimum:
        require(sizing.get("below_ideal_range") is True and _text(sizing.get("below_ideal_reason")),
                "narrow R3 requires explicit below-ideal rationale")
    mode = evidence.get("execution_mode")
    require(mode in (("team-relayed", "team-live") if use_team else ("native-solo",)),
            "execution_mode conflicts with risk and available isolated subagents")
    coordination = evidence.get("coordination")
    require(isinstance(coordination, dict), "missing collaboration transport")
    peer = coordination.get("real_peer_delivery_observed")
    transport = coordination.get("transport")
    if mode == "team-live":
        require(caps["direct_peer_supported"] and peer is True
                and transport == "observed direct-peer audit"
                and direct_exchange_observed(evidence.get("peer_threads"), ids, evidence["review_id"]),
                "team-live requires observed direct peer exchange")
    elif mode == "team-relayed":
        require(peer is False and transport in ("Task+resume", "Task+new Task", "Task (no relay needed)"),
                "team-relayed lacks Task/relay provenance")
    else:
        require(peer is False and transport == "none", "native-solo cannot claim team transport")
    require(not evidence.get("unresolved_collaboration") and not evidence.get("pending_relay_requests"),
            "unresolved material collaboration")
    require(not evidence.get("candidate_verification_pending") and not evidence.get("candidate_reconciliation_blocked"),
            "material candidate verification pending or stopped")
    require(not evidence.get("specialist_uncertainties"), "unresolved specialist uncertainty")
    if plan is not None:
        require(isinstance(plan, dict), "missing frozen team plan")
        for key in ("review_id", "review_profile", "risk_profile", "risk_rationale", "capabilities", "capability_evidence"):
            require(evidence.get(key) == plan.get(key), f"review evidence mismatches frozen {key}")
        for key in ("round_risk_profile", "round_concerns", "round_risk_rationale", "cumulative_concerns", "review_round"):
            if key in plan:
                require(evidence.get(key) == plan.get(key), f"review evidence mismatches frozen {key}")
        require(roles == set(plan.get("selected_roles", [])), "specialists mismatch frozen team plan")
        require(evidence.get("target") == plan.get("target"), "execution target mismatches frozen plan")
        if "lead_implemented_change" in evidence:
            require(evidence["lead_implemented_change"] == plan.get("lead_implemented_change"),
                    "execution author identity mismatches frozen plan")
        require(plan.get("execution_mode") == ("team-relayed" if use_team else "native-solo"),
                "inconsistent frozen team plan")
        require(sizing == {**plan["n_justification"], "omitted_roles": plan["omitted_roles"]},
                "review evidence mismatches frozen N justification")
    verification = evidence.get("independent_verification")
    require(isinstance(verification, dict), "missing verification record")
    method = verification.get("mode")
    raw = evidence.get("raw_findings")
    require(isinstance(raw, list), "missing raw finding inventory")
    require(all(isinstance(f, dict) and _text(f.get("finding_id")) for f in raw), "invalid raw finding inventory")
    if raw:
        candidate_ids = {f["finding_id"] for f in raw}
        dispositions = evidence.get("finding_dispositions")
        require(len(candidate_ids) == len(raw) and isinstance(dispositions, dict)
                and set(dispositions) == candidate_ids
                and all(v in ("confirmed", "refuted", "deferred") for v in dispositions.values()),
                "candidate finding disposition coverage incomplete")
    material_candidate = any(f.get("blocking") is True
                               or f.get("severity") in ("critical", "high") for f in raw)
    needs_verifier = risk == "R3" or (use_team and sizing_risk == "R2" and bool(raw)) or (
        use_team and sizing_risk == "R1" and material_candidate
    ) or (bool(activations) and (
        (risk == "R2" and bool(raw)) or (risk in ("R1", "R2") and material_candidate)))
    isolated_required = available and (use_team or risk == "R3" or bool(activations))
    if needs_verifier or method != "not-required":
        if isolated_required:
            require(method == "isolated-agent" and verification.get("independent") is True and _text(verification.get("task_id"))
                    and verification["task_id"] not in ids
                    and _strings(verification.get("inspected_files")),
                    "required isolated verifier missing, reused or lacks source inspection")
        else:
            require(method == "native-second-pass" and verification.get("independent") is False
                    and verification.get("completed") is True and _strings(verification.get("source_evidence")),
                    "required native second pass lacks observed source evidence")
    if needs_verifier or method != "not-required":
        _validate_candidate_verification(evidence, verification, raw, ids)
        # Final normalized findings may deduplicate candidates, never bypass the
        # required verification inventory by presenting a new finding directly.
        for finding in evidence["findings"]:
            require(isinstance(finding, dict) and _strings(finding.get("raw_source_ids"))
                    and set(finding["raw_source_ids"]) <= {f["finding_id"] for f in raw},
                    "final finding lacks verified raw candidate provenance")
    investigations = evidence.get("investigations")
    require(isinstance(investigations, list) and bool(investigations), "missing material investigations")
    observed = set()
    for entry in investigations:
        require(isinstance(entry, dict), "invalid material investigation")
        concern = entry.get("concern")
        allowed_concerns = set(concerns or ["scope"]) | set(cumulative_concerns)
        require(isinstance(concern, str) and concern in allowed_concerns, "unknown investigation concern")
        for key in ("scenario", "expected_behavior", "observed_behavior", "counterevidence"):
            require(_text(entry.get(key)), f"investigation lacks {key}")
        refs = entry.get("source_refs")
        require(isinstance(refs, list) and bool(refs) and all(isinstance(x, dict)
                and _text(x.get("path")) and _text(x.get("location")) for x in refs),
                "investigation lacks bounded inspected source")
        require(entry.get("assessment") in ("supported", "nonblocking"),
                "material investigation not resolved")
        require(isinstance(entry.get("limitations"), list), "investigation lacks explicit limitations")
        observed.add(concern)
    required_concerns = set(cumulative_concerns or concerns or ["scope"])
    require(required_concerns <= observed, "material investigation coverage incomplete")
