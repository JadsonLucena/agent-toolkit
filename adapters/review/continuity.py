"""Read-only, bounded Review continuity. Trust receipts are supplied by the host.

Git proves revision relationships and changed dependencies, not completeness of
semantic dependency discovery. The Lead must still reconcile every reused
claim, current risks, interactions and findings. No verdict is issued here.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from git_scope import GitScopeError, git, git_inventory
from execution_evidence import ExecutionEvidenceError, validate_finding_integrity

RISKS = ("R0", "R1", "R2", "R3")
LATE_CRITICAL_SEVERITIES = ("high", "critical")
LATE_CRITICAL_CONSEQUENCES = (
    "exploitable-security", "data-loss-or-corruption", "contract-or-acceptance-break")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")


class ContinuityError(ValueError):
    """The prior record or the current reconciliation cannot support reuse."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContinuityError(message)


def text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def digest(record: dict[str, Any]) -> str:
    try:
        return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        raise ContinuityError("record cannot be deterministically encoded") from exc


def sha256(value: Any) -> bool:
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def path_set(items: Any, field: str) -> set[str]:
    require(isinstance(items, list), f"{field} must be an array")
    paths = set()
    for item in items:
        path = item.get("path") if isinstance(item, dict) else item
        require(text(path) and not path.startswith("/") and "\x00" not in path
                and all(part not in ("", ".", "..") for part in path.split("/"))
                and path not in paths, f"invalid or duplicate {field} path")
        paths.add(path)
    return paths


def git_paths(repo: Path, *args: str) -> set[str]:
    try:
        raw = git(list(args), cwd=repo, timeout=30)
        return {p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p}
    except GitScopeError as exc:
        raise ContinuityError("cannot establish Git path inventory") from exc


def inventory(repo: Path, target: Any) -> dict[str, Any]:
    require(isinstance(target, dict) and not target.get("workspace_unpinned"),
            "continuity requires immutable committed range targets")
    base, head = target.get("base_sha"), target.get("head_sha")
    require(all(isinstance(x, str) and COMMIT.fullmatch(x) for x in (base, head)),
            "continuity requires full base/head identities")
    try:
        result = git_inventory(repo=repo, timeout=30, from_ref=base, to_ref=head,
                               commit_ref=None)
    except (GitScopeError, OSError, ValueError) as exc:
        raise ContinuityError("cannot resolve committed review target") from exc
    require(result["target"]["base_sha"] == base and result["target"]["head_sha"] == head,
            "review target does not resolve to exact commits")
    if "merge_base_sha" in target:
        require(target["merge_base_sha"] == result["target"]["merge_base_sha"],
                "review comparison base changed")
    return result


def coverage(record: dict[str, Any], actual: set[str]) -> set[str]:
    require(path_set(record.get("changed_files"), "changed_files") == actual,
            "record inventory differs from actual Git diff")
    reviewed = path_set(record.get("reviewed_files"), "reviewed_files")
    unreviewed = path_set(record.get("unreviewed_files"), "unreviewed_files")
    continuity = record.get("continuity")
    require(continuity is None or isinstance(continuity, dict), "invalid continuity record")
    reused = path_set(continuity.get("reused_files"), "reused_files") if continuity is not None else set()
    require(not reviewed & reused and not (reviewed | reused) & unreviewed
            and (reviewed | reused | unreviewed) <= actual, "contradictory review coverage")
    if record.get("review_status") == "PASS":
        require(record.get("coverage_status") == "complete" and reviewed | reused == actual
                and not unreviewed, "PASS lacks complete coverage")
    return reviewed | reused


def current_source_paths(record: dict[str, Any], investigation: dict[str, Any]) -> set[str]:
    """Unqualified local refs inherit the reviewed head; qualified refs must match it."""
    refs = investigation.get("source_refs", [])
    require(isinstance(refs, list), "invalid investigation source refs")
    target = record["target"]
    head = target.get("head_sha")
    result = set()
    for ref in refs:
        if not isinstance(ref, dict) or not text(ref.get("path")):
            continue
        if "repository" in ref and ref["repository"] != record.get("repository"):
            continue
        # revision is canonical; recognize explicit SHA qualifiers too so a
        # historical observation cannot accidentally inherit the current head.
        if any(key in ref and ref[key] != head for key in ("revision", "sha", "head_sha", "commit_sha", "source_revision")):
            continue
        if ref.get("source_kind") == "external-context":
            continue
        result.add(ref["path"])
    return result


def basis(record: dict[str, Any], actual: set[str], repo: Path) -> dict[str, set[str]]:
    """Validate explicitly observed file-level source/dependency basis, never infer it."""
    entries = record.get("reuse_basis", {})
    require(isinstance(entries, dict), "reuse_basis must be a mapping")
    if not entries:
        return {}
    require(sha256(record.get("source_basis_sha256")), "missing source-authority receipt")
    covered = coverage(record, actual)
    target = record["target"]
    tree = (git_paths(repo, "ls-tree", "-r", "--name-only", "-z", target["head_sha"])
            | git_paths(repo, "ls-tree", "-r", "--name-only", "-z", target["base_sha"]))
    reused = path_set(record["continuity"].get("reused_files"), "reused_files") if record.get("continuity") else set()
    investigations = record.get("investigations", [])
    require(isinstance(investigations, list), "missing prior material investigations")
    result = {}
    for path, entry in entries.items():
        require(path in covered and isinstance(entry, dict) and text(entry.get("rationale")),
                "reuse basis lacks supported inspected coverage/rationale")
        dependencies = path_set(entry.get("dependencies"), "dependencies")
        require(path in dependencies and dependencies <= tree,
                "reuse basis must name the reviewed path and real pinned dependency paths")
        related = []
        for item in investigations:
            if not isinstance(item, dict):
                continue
            refs = current_source_paths(record, item)
            if path in refs:
                related.append((item, refs))
        require((path in reused or bool(related)) and all(
                item.get("assessment") in ("supported", "nonblocking")
                and all(text(item.get(k)) for k in ("expected_behavior", "observed_behavior", "counterevidence"))
                and refs <= dependencies for item, refs in related),
                "reuse basis lacks supported material source investigation or omits inspected dependencies")
        result[path] = dependencies
    return result


def prior_items(record: dict[str, Any], *, strict_questions: bool = True) -> dict[str, tuple[Any, bool, str]]:
    """Use normalized finding IDs; questions may use IDs or exact-payload digests."""
    try:
        validate_finding_integrity(record)
    except ExecutionEvidenceError as exc:
        raise ContinuityError(str(exc)) from exc
    result = {
        "finding:" + item["id"]: (item, item.get("blocks_review") is True, "finding")
        for item in record["findings"]
    }
    questions = record.get("unresolved_questions", [])
    if not isinstance(questions, list):
        require(not strict_questions, "invalid unresolved_questions")
        return result
    for item in questions:
        if not (isinstance(item, dict) or text(item)):
            require(not strict_questions, "invalid unresolved_questions item")
            continue
        payload = item if isinstance(item, dict) else {"question": item}
        identity = payload.get("id") or payload.get("finding_id") or payload.get("question_id")
        key = "question:" + (identity if text(identity) else digest(payload))
        require(not strict_questions or key not in result or result[key][0] == item,
                "duplicate prior item identity")
        material = payload.get("material") is not False
        # In the early eligibility check, retain any material occurrence; full
        # reconciliation still rejects conflicting duplicate identities.
        result[key] = (item, material or (key in result and result[key][1]), "question")
    return result


def plan(repo: Path, *, target: dict[str, Any], actual: set[str], repository: str,
         profile: str, source_sha256: str, prior: dict[str, Any], prior_sha256: str) -> dict[str, Any]:
    """Derive a candidate reuse set from a host-authenticated prior record.

    The expected digest MUST come from a trusted receipt for previously validated
    evidence, not a digest calculated from an untrusted reviewer file at load time.
    """
    require(isinstance(prior, dict) and sha256(prior_sha256) and digest(prior) == prior_sha256,
            "prior evidence receipt mismatch")
    require(text(repository) and prior.get("repository") == repository
            and prior.get("review_profile") == profile and profile in ("advisory", "gate"),
            "prior repository/profile is incompatible")
    require(sha256(source_sha256) and prior.get("source_basis_sha256") == source_sha256,
            "source authority or policy basis changed")
    require(prior.get("review_status") in ("PASS", "FAIL", "INCOMPLETE")
            and prior.get("risk_profile") in RISKS and text(prior.get("review_id")),
            "prior verdict/risk/identity is unsupported")
    if profile == "gate":
        require(prior.get("reviewer_independent") is True and prior.get("review_status") == "PASS",
                "reference gate reuse requires a previously validated independent PASS")
    require(isinstance(prior.get("blocking_findings"), list) and isinstance(prior.get("unresolved_questions"), list),
            "prior verdict lacks finding/uncertainty inventory")
    require((prior.get("review_status") == "FAIL") == bool(prior["blocking_findings"]),
            "prior verdict contradicts blocking findings")
    if prior.get("review_status") == "PASS":
        require(all(isinstance(q, dict) and q.get("material") is False for q in prior["unresolved_questions"]),
                "prior PASS has unresolved material questions")
    previous, current = inventory(repo, prior.get("target")), inventory(repo, target)
    old_target, new_target = previous["target"], current["target"]
    require(actual == set(current["changed_files"]), "current inventory mismatch")
    old_head, new_head = old_target["head_sha"], new_target["head_sha"]
    require(old_target["base_sha"] == new_target["base_sha"]
            and old_target["merge_base_sha"] == new_target["merge_base_sha"]
            and old_head != new_head, "base/comparison changed or no new round")
    try:
        ancestor = git(["merge-base", old_head, new_head], cwd=repo, timeout=30).decode().strip()
        merges = git(["rev-list", "--merges", f"{old_head}..{new_head}"], cwd=repo, timeout=30)
    except GitScopeError as exc:
        raise ContinuityError("cannot establish linear prior ancestry") from exc
    require(ancestor == old_head and not merges.strip(), "rewritten or merged history requires full review")
    delta = git_paths(repo, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                      "--name-only", "-z", old_head, new_head)
    previous_actual = set(previous["changed_files"])
    covered = coverage(prior, previous_actual)
    dependencies = basis(prior, previous_actual, repo)
    # Missing/uncertain basis never gives coverage credit. Changes outside the
    # prior dependency set still require the current Lead's applicability check.
    eligible = {p for p in actual & covered & dependencies.keys() if not dependencies[p] & delta}
    items = prior_items(prior)  # validate shape before dispatch
    # A partial record may retain supported observations, but a lost mandatory
    # candidate/relay/verifier state is not a safe reusable investigation.
    require(not any(prior.get(key) for key in ("unresolved_collaboration", "pending_relay_requests",
        "candidate_verification_pending", "candidate_reconciliation_blocked", "specialist_uncertainties")),
        "prior mandatory investigation remains unresolved; full review required")
    raw = prior.get("raw_findings", [])
    require(isinstance(raw, list), "invalid prior raw candidate inventory")
    dispositions = prior.get("finding_dispositions", {})
    require(isinstance(dispositions, dict), "invalid prior candidate dispositions")
    normalized_ids = set()
    for item, _, kind in items.values():
        if kind != "finding" or not isinstance(item, dict):
            continue
        links = item.get("raw_source_ids", [])
        require(isinstance(links, list) and all(text(x) for x in links), "invalid prior raw finding linkage")
        normalized_ids.update(links)
    require(all(isinstance(item, dict) and text(item.get("finding_id")) and
                (dispositions.get(item["finding_id"]) == "refuted" or item["finding_id"] in normalized_ids)
                for item in raw), "prior candidate is not reconciled; full review required")
    return {"prior_evidence_ref": prior_sha256,
            "investigation_target": {"from_sha": old_head, "to_sha": new_head,
                                     "delta_files": sorted(delta)},
            "eligible_reuse": sorted(eligible), "required_files": sorted(actual - eligible)}


def source_anchor(finding: dict[str, Any]) -> Any:
    """Return the path a finding is anchored to, from `file`, `location` or `path`."""
    if text(finding.get("file")):
        return finding["file"]
    location = finding.get("location")
    if text(location) and ":" in location:
        anchor = re.sub(r":(?:L|line\s*)?\d+(?:-\d+)?(?::\d+)?$", "", location, flags=re.IGNORECASE)
        return anchor if anchor != location else location.rsplit(":", 1)[0]
    return finding.get("path")


def inspected_paths(record: dict[str, Any]) -> set[str]:
    paths = coverage(record, path_set(record.get("changed_files"), "changed_files"))
    for investigation in record.get("investigations") or []:
        if isinstance(investigation, dict):
            paths |= current_source_paths(record, investigation)
    return paths


def require_delta_basis(finding: dict[str, Any], delta: set[str]) -> None:
    refs = path_set(finding["round_eligibility"].get("source_refs"), "round_eligibility source_refs")
    require(bool(refs & delta), "delta blocker must reference a file changed since the prior round")


def require_coverage_gap_basis(finding: dict[str, Any], prior_inspected: set[str]) -> None:
    anchor = source_anchor(finding)
    require(text(anchor) and anchor not in prior_inspected,
            "coverage-gap blocker is anchored to source already inspected in the prior round")


def require_late_critical_basis(finding: dict[str, Any]) -> None:
    severity = finding.get("severity")
    consequence = finding["round_eligibility"].get("critical_consequence")
    require(text(severity) and severity in LATE_CRITICAL_SEVERITIES
            and text(consequence) and consequence in LATE_CRITICAL_CONSEQUENCES,
            "late-critical blocker requires high/critical severity and a recognized critical_consequence")


def require_round_eligibility(finding: dict[str, Any], prior: dict[str, Any], delta: set[str]) -> None:
    """Check the declared basis for a new later-round blocker, not whether it is true."""
    eligibility = finding.get("round_eligibility")
    require(isinstance(eligibility, dict) and text(eligibility.get("rationale")),
            "new later-round blocker requires round_eligibility with basis and rationale")
    basis_name = eligibility.get("basis")
    if basis_name == "delta":
        require_delta_basis(finding, delta)
    elif basis_name == "coverage-gap":
        require_coverage_gap_basis(finding, inspected_paths(prior))
    elif basis_name == "late-critical":
        require_late_critical_basis(finding)
    else:
        raise ContinuityError("unknown round_eligibility basis")


def current_inspection_refs(record: dict[str, Any], *, strict: bool = True) -> set[str]:
    """Collect actual current inspection; reused coverage alone is not inspection."""
    refs = path_set(record.get("reviewed_files"), "reviewed_files")
    investigations = record.get("investigations", [])
    if not isinstance(investigations, list):
        require(not strict, "invalid current investigations")
        return refs
    for investigation in investigations:
        if isinstance(investigation, dict):
            try:
                refs.update(current_source_paths(record, investigation))
            except ContinuityError:
                if strict:
                    raise
                # An unrelated malformed investigation cannot erase valid inspection.
    return refs


def require_resolution(key: str, previous: tuple[Any, bool, str], disposition: dict[str, Any],
                       current_items: dict[str, tuple[Any, bool, str]], current_refs: set[str]) -> None:
    """Validate a single non-open disposition, independent of other reconciliation."""
    item, material, kind = previous
    require(text(disposition.get("rationale")), "prior finding disposition lacks rationale")
    refs = path_set(disposition.get("source_refs"), "finding resolution source_refs")
    require(bool(refs) and refs <= current_refs, "finding resolution lacks current source evidence")
    if material and kind == "finding" and isinstance(item, dict):
        anchor = source_anchor(item)
        require(text(anchor) and anchor in refs,
                "material finding resolution must revisit its original source anchor")
    require(not (key in current_items and current_items[key][1]),
            "resolved finding contradicts current material finding")
    if disposition.get("disposition") == "superseded":
        successor = disposition.get("successor_id")
        require(text(successor) and successor != key and successor in current_items,
                "supersession lacks attributable current finding/question")
        require(not material or current_items[successor][1], "supersession hides a material blocker")


def carried_blockers(previous_items: dict[str, tuple[Any, bool, str]],
                     dispositions: dict[str, Any],
                     current_items: dict[str, tuple[Any, bool, str]],
                     current_refs: set[str]) -> set[str]:
    """Identify current items that continue a prior material finding or question."""
    carried = set()
    for key, previous in previous_items.items():
        if not previous[1]:
            continue
        carried.add(key)
        disposition = dispositions.get(key)
        if isinstance(disposition, dict) and disposition.get("disposition") == "superseded":
            try:
                require_resolution(key, previous, disposition, current_items, current_refs)
            except ContinuityError:
                # An unsupported successor inherits nothing; ordinary eligibility
                # still applies, and full reconciliation diagnoses the disposition.
                continue
            carried.add(disposition["successor_id"])
    return carried


def require_eligible_blockers(blockers: list[dict[str, Any]], record: dict[str, Any],
                              prior: dict[str, Any], frozen: dict[str, Any], continuity: Any) -> None:
    """Reject new later-round blockers without a valid basis, even if other reconciliation is incomplete."""
    if not blockers:
        return
    dispositions = continuity.get("finding_reconciliation") if isinstance(continuity, dict) else None
    current_items = prior_items(record, strict_questions=False)
    carried = carried_blockers(prior_items(prior),
                               dispositions if isinstance(dispositions, dict) else {},
                               current_items, current_inspection_refs(record, strict=False))
    delta = set(frozen["investigation_target"]["delta_files"])
    for blocker in blockers:
        if "finding:" + blocker["id"] not in carried:
            require_round_eligibility(blocker, prior, delta)


def reconcile(repo: Path, record: dict[str, Any], actual: set[str], prior: dict[str, Any],
              frozen: dict[str, Any], source_sha256: str) -> set[str]:
    """Validate exact current reconciliation; final verdict remains Review-owned."""
    continuity = record.get("continuity")
    require(isinstance(continuity, dict), "missing reconciliation of trusted prior review")
    require(continuity.get("prior_evidence_refs") == [frozen["prior_evidence_ref"]]
            and continuity.get("investigation_target") == frozen["investigation_target"],
            "continuity differs from frozen prior record or exact delta")
    require(record.get("source_basis_sha256") == source_sha256 and sha256(source_sha256),
            "current source-authority receipt mismatch")
    require(text(record.get("review_id")) and record["review_id"] != prior.get("review_id"),
            "current round needs a distinct review identity")
    reviewed = path_set(record.get("reviewed_files"), "reviewed_files")
    reused = path_set(continuity.get("reused_files"), "reused_files")
    covered = coverage(record, actual)
    require(reused <= set(frozen["eligible_reuse"]), "reused file is changed, affected or unsupported")
    if record.get("review_status") == "PASS":
        require(set(frozen["required_files"]) <= reviewed, "unexamined affected or uncovered scope")
    current_refs = current_inspection_refs(record)
    if record.get("review_status") == "PASS":
        require(set(frozen["investigation_target"]["delta_files"]) <= current_refs,
                "delta outside final diff lacks current inspection")
    claims = continuity.get("reused_obligations")
    require(isinstance(claims, dict) and set(claims) == reused
            and all(isinstance(x, dict) and text(x.get("rationale")) for x in claims.values()),
            "reuse lacks explicit current applicability reconciliation")
    for claim in claims.values():
        refs = path_set(claim.get("source_refs"), "reuse applicability source_refs")
        require(bool(refs) and refs <= current_refs, "reuse lacks current inspected applicability evidence")
    invalid = continuity.get("invalidated_evidence")
    old_basis = prior.get("reuse_basis", {})
    require(isinstance(invalid, dict) and set(old_basis) - set(frozen["eligible_reuse"]) <= invalid.keys()
            and all(text(x) for x in invalid.values()), "invalidated prior conclusions were not reconciled")
    new_basis = basis(record, actual, repo)
    require(reused <= new_basis.keys(), "reused coverage must retain its dependency basis for the next round")
    for path in reused:
        require(new_basis[path] >= path_set(old_basis[path]["dependencies"], "prior dependencies"),
                "reused coverage silently narrows its dependency basis")
        # Treat every current applicability source conservatively as part of
        # the next-round dependency basis, including newly discovered sources.
        # A source that cannot be pinned locally cannot support this reuse.
        require(path_set(claims[path]["source_refs"], "reuse applicability source_refs") <= new_basis[path],
                "reuse basis omits newly inspected applicability dependencies")
    current_risk, prior_risk = record.get("risk_profile"), prior.get("risk_profile")
    require(current_risk in RISKS and prior_risk in RISKS
            and RISKS.index(current_risk) >= RISKS.index(prior_risk),
            "cumulative risk cannot be reduced")
    round_risk = record.get("round_risk_profile")
    if round_risk is not None:
        require(round_risk in RISKS and RISKS.index(round_risk) <= RISKS.index(current_risk),
                "round risk cannot exceed cumulative risk")
        require(text(record.get("round_risk_rationale")), "round risk lacks rationale")
        round_concerns = record.get("round_concerns")
        require(isinstance(round_concerns, list) and all(text(x) for x in round_concerns),
                "invalid round concerns")
    if reused or (type(record.get("review_round")) is int and record["review_round"] > 1):
        def concerns(value):
            sizing = value.get("n_justification", {})
            items = sizing.get("distinct_concerns", []) if isinstance(sizing, dict) else None
            require(isinstance(items, list) and all(text(x) for x in items), "invalid risk concerns")
            return set(items)
        if record.get("round_risk_profile") is not None or prior.get("round_risk_profile") is not None:
            require(isinstance(prior.get("cumulative_concerns"), list) and isinstance(record.get("cumulative_concerns"), list),
                    "continuity requires cumulative_concerns when round identity is present")
            prior_concerns = set(prior["cumulative_concerns"])
            current_concerns = set(record["cumulative_concerns"])
        else:
            prior_concerns = set(prior.get("cumulative_concerns") or concerns(prior))
            current_concerns = set(record.get("cumulative_concerns") or concerns(record))
        require(prior_concerns <= current_concerns, "continuity loses prior risk concerns")
    previous_items, current_items = prior_items(prior), prior_items(record)
    dispositions = continuity.get("finding_reconciliation")
    require(isinstance(dispositions, dict) and set(dispositions) == set(previous_items),
            "prior findings or questions were omitted from reconciliation")
    for key, (item, material, kind) in previous_items.items():
        disposition = dispositions[key]
        require(isinstance(disposition, dict) and text(disposition.get("rationale")),
                "prior finding disposition lacks rationale")
        status = disposition.get("disposition")
        require(status in ("open", "verified-resolved", "refuted", "superseded"),
                "invalid prior finding disposition")
        if status == "open":
            require(key in current_items and (not material or current_items[key][1]),
                    "open finding/question disappeared or lost materiality")
            if material and kind == "finding":
                require(record.get("review_status") == "FAIL", "open prior blocker requires FAIL")
            if material and kind == "question":
                require(record.get("review_status") != "PASS", "open material question blocks PASS")
        else:
            require_resolution(key, (item, material, kind), disposition, current_items, current_refs)
    require_eligible_blockers([item for item, blocks, kind in current_items.values() if kind == "finding" and blocks],
                              record, prior, frozen, continuity)
    return covered
