"""Provider-neutral, risk-sized Review Task coordination.

A host adapter supplies actual isolated task execution, continuations
and, where available, a trusted direct-message audit. This reference code
does not spawn models itself or manufacture an independent PASS.
"""
from __future__ import annotations

import asyncio
from copy import deepcopy
import re
import uuid
from pathlib import Path
from typing import Any, Protocol

from git_scope import GitScopeError, MAX_OUTPUT_BYTES, git as git_bytes, git_inventory
from continuity import (
    ContinuityError, plan as continuity_plan, reconcile, basis, path_set, require_eligible_blockers,
)

# Stable semantic concerns, with one specialist per distinct investigation.
from execution_evidence import (
    CONCERN_ROLES, CONCERN_ALIASES, CONCERN_CHOICES, BOUNDS,
    ExecutionEvidenceError, required_floor_roles, validate_execution, find_direct_exchange,
    candidate_digest, validate_finding_integrity,
)
REQUEST_KINDS = {"question", "challenge", "escalation"}
SUPPORTED_KINDS = REQUEST_KINDS | {"observation", "response", "resolution"}
DEFAULT_RELAY_BATCH = 30
DEFAULT_CANDIDATE_BATCH = 32
DEFAULT_VERIFICATION_BUDGET = 3


def _positive_budget(value: int, name: str) -> int:
    if type(value) is not int or value < 1:
        raise TeamPlanningError(f"{name} must be a positive host-supplied integer")
    return value

AGENT_DIR = Path(__file__).resolve().parents[2] / "contexts" / "review" / "agents"
TESTING_QUALITY_RULE = AGENT_DIR.parent.parent / "testing" / "rules" / "testing.md"
# Supply shared methods to the assigned specialist from the installed EngCraft checkout.
SHARED_INVESTIGATION_REFERENCES = {
    "architecture-reviewer": "architecture-review.md",
    "testing-reviewer": "testing-review.md",
}
REVIEW_REFERENCES = AGENT_DIR.parent / "skills" / "review-change" / "references"


class TeamPlanningError(Exception):
    """Cannot truthfully allocate or verify the requested review team."""


class TaskRuntime(Protocol):
    """Implemented by an *approved* host with isolated Task/subagent support.

    task_batch must submit ALL supplied roles during the same host turn.
    resume targets an existing isolated agent ID, not a sibling agent or
    a lead-authored substitute.
    """
    async def task_batch(self, requests: list[dict[str, Any]]) -> list[dict[str, Any]]: ...
    async def resume(self, task_id: str, message: dict[str, Any]) -> dict[str, Any]: ...
    async def direct_message_audit(self, review_id: str) -> list[dict[str, Any]]: ...


RISK_ORDER = ("R0", "R1", "R2", "R3")


def _normalize_concerns(concerns: list[str], *, label: str) -> tuple[list[str], list[str]]:
    accepted = ", ".join(sorted(CONCERN_ROLES))
    if not isinstance(concerns, list) or any(c not in CONCERN_CHOICES for c in concerns):
        raise TeamPlanningError(f"Unknown {label}; valid canonical concerns: {accepted}; aliases: spec, specification, arch")
    raw = list(concerns)
    normalized = [CONCERN_ALIASES.get(c, c) for c in concerns]
    if len(set(normalized)) != len(normalized):
        raise TeamPlanningError(f"duplicate normalized {label} cannot justify extra specialists")
    return raw, normalized


def freeze(
    context: dict[str, Any], repo: Path, *, risk_profile: str,
    concerns: list[str], task_available: bool, isolated_tasks: bool,
    direct_peer_supported: bool = False, lead_implemented_change: bool = False,
    review_id: str | None = None,
    concern_priorities: dict[str, dict[str, Any]] | None = None,
    risk_rationale: str | None = None, capability_evidence: str | None = None,
    round_risk_profile: str | None = None, round_concerns: list[str] | None = None,
    round_risk_rationale: str | None = None, review_round: int = 1,
) -> dict[str, Any]:
    """Freeze target and assign bounded lenses BEFORE any Task call."""
    if risk_profile not in BOUNDS:
        raise TeamPlanningError("risk_profile must be R0, R1, R2 or R3")
    if type(review_round) is not int or review_round < 1:
        raise TeamPlanningError("review_round must be a positive integer")
    raw_concerns, concerns = _normalize_concerns(concerns, label="concern")
    sizing_risk = risk_profile if round_risk_profile is None else round_risk_profile
    if sizing_risk not in BOUNDS:
        raise TeamPlanningError("round_risk_profile must be R0, R1, R2 or R3")
    if RISK_ORDER.index(sizing_risk) > RISK_ORDER.index(risk_profile):
        raise TeamPlanningError("round risk cannot exceed cumulative risk")
    if round_concerns is None:
        raw_round_concerns, sizing_concerns = raw_concerns, list(concerns)
    else:
        raw_round_concerns, sizing_concerns = _normalize_concerns(round_concerns, label="round concern")
        if not set(sizing_concerns) <= set(concerns):
            raise TeamPlanningError("round concerns must be declared cumulative concerns")
    if review_round == 1 and (sizing_risk != risk_profile or set(sizing_concerns) != set(concerns)):
        raise TeamPlanningError("Round 1 round identity must equal the cumulative identity")
    if review_round > 1 and not context.get("continuity_plan"):
        raise TeamPlanningError("later review rounds require verified continuity")
    if round_risk_profile is not None and (not isinstance(round_risk_rationale, str) or not round_risk_rationale.strip()):
        raise TeamPlanningError("round_risk_rationale required when round_risk_profile is supplied")
    if not isinstance(context.get("changed_files"), list) or not context["changed_files"]:
        raise TeamPlanningError("complete non-empty Git change inventory required")
    if not isinstance(context.get("target"), dict) or not isinstance(context.get("scope"), dict):
        raise TeamPlanningError("resolved target and exact Git scope required")
    if not isinstance(context.get("repository"), str) or Path(context["repository"]).resolve() != repo.resolve():
        raise TeamPlanningError("repository identity mismatch")
    scope = context["scope"]
    try:
        fresh = git_inventory(
            repo=repo.resolve(), timeout=30, from_ref=scope.get("base_ref"),
            to_ref=scope.get("head_ref"), commit_ref=scope.get("commit_ref"),
            base_branch=scope.get("base_branch"),
        )
    except (GitScopeError, OSError) as exc:
        raise TeamPlanningError("cannot freeze current Git target") from exc
    if fresh["target"] != context["target"] or fresh["changed_files"] != context["changed_files"]:
        raise TeamPlanningError("Git target changed between preparation and team planning")
    if context["mode"] == "workspace" and not context["target"].get("workspace_fingerprint_sha256"):
        raise TeamPlanningError("workspace fingerprint missing")
    minimum, maximum = BOUNDS[sizing_risk]
    # A list of concerns identifies possible lenses; its order is not evidence
    # that an omitted specialist is less relevant. Require explicit, grounded
    # ranking only when capacity forces the Lead to omit a genuine concern.
    ranked_evidence: dict[str, dict[str, Any]] = {}
    if concern_priorities is not None:
        if not isinstance(concern_priorities, dict):
            raise TeamPlanningError("concern_priorities must map each concern to rank and reason")
        for name, detail in concern_priorities.items():
            canonical = CONCERN_ALIASES.get(name, name)
            if (canonical not in CONCERN_ROLES or canonical in ranked_evidence
                    or not isinstance(detail, dict)):
                raise TeamPlanningError("invalid or duplicate ranked concern")
            rank, reason = detail.get("rank"), detail.get("reason")
            if (type(rank) is not int or rank < 1 or
                    not isinstance(reason, str) or not reason.strip()):
                raise TeamPlanningError("each ranked concern requires a positive integer rank and evidence-based reason")
            ranked_evidence[canonical] = {"rank": rank, "reason": reason.strip()}
        if set(ranked_evidence) != set(sizing_concerns):
            raise TeamPlanningError("concern_priorities must cover exactly the declared distinct concerns")
        if len({entry["rank"] for entry in ranked_evidence.values()}) != len(ranked_evidence):
            raise TeamPlanningError("concern ranks must be unique to avoid arbitrary tie-breaking")
    if (task_available and isolated_tasks and sizing_risk != "R0"
            and len(sizing_concerns) > maximum and not ranked_evidence):
        raise TeamPlanningError("over-capacity concerns require explicit ranked priorities and evidence; input order is not a risk ranking")
    ranked_concerns = (
        sorted(sizing_concerns, key=lambda concern: ranked_evidence[concern]["rank"])
        if ranked_evidence else list(sizing_concerns)
    )
    selected = ranked_concerns[:maximum] if sizing_risk != "R0" else []
    if sizing_risk == "R2" and task_available and isolated_tasks and len(selected) < minimum:
        raise TeamPlanningError(f"R2 needs {minimum}-{maximum} distinct concerns, not one all-purpose Task")
    if sizing_risk == "R3" and not sizing_concerns:
        raise TeamPlanningError("R3 requires at least one genuine distinct concern")
    if risk_profile == "R2" and task_available and isolated_tasks and len(concerns) < BOUNDS[risk_profile][0]:
        raise TeamPlanningError("R2 needs at least two distinct cumulative concerns")
    if risk_profile == "R3" and not concerns:
        raise TeamPlanningError("R3 requires at least one genuine cumulative concern")
    below_ideal = sizing_risk == "R3" and 0 < len(selected) < minimum
    if sizing_risk == "R1" and not sizing_concerns:
        selected = []
    # R0/R1 without a distinct concern are deliberate native-solo choices.
    use_team = bool(task_available and isolated_tasks and selected)
    if sizing_risk in ("R2", "R3") and task_available and isolated_tasks:
        use_team = True
    if not use_team:
        selected = []
    omitted = {CONCERN_ROLES[k]: (
        "R0 uses the native Lead" if sizing_risk == "R0" else
        ("Task/isolated subagents unavailable" if not use_team else "outside proportional N cap")
    ) for k in ranked_concerns[len(selected):]}
    omitted.update({
        role: (
            "still-reachable cumulative concern omitted from first-pass round team"
            if k in concerns else "no distinct concern in diff"
        )
        for k, role in CONCERN_ROLES.items() if k not in sizing_concerns
    })
    if ranked_evidence and use_team:
        for k in ranked_concerns[len(selected):]:
            omitted[CONCERN_ROLES[k]] += (
                f" (rank {ranked_evidence[k]['rank']}: {ranked_evidence[k]['reason']})"
            )
    mode = "team-relayed" if use_team else "native-solo"
    return {
        "review_id": review_id or uuid.uuid4().hex,
        "repository": str(repo.resolve()), "target": dict(fresh["target"]),
        "scope": dict(scope), "mode": context["mode"],
        "changed_files": list(fresh["changed_files"]), "risk_profile": risk_profile,
        "review_round": review_round,
        "round_risk_profile": sizing_risk, "round_concerns": list(sizing_concerns),
        "cumulative_concerns": list(concerns),
        "round_risk_rationale": (round_risk_rationale.strip() if isinstance(round_risk_rationale, str)
                                 and round_risk_rationale.strip() else risk_rationale),
        "review_required_files": list(context.get("review_required_files", fresh["changed_files"])),
        "continuity_plan": context.get("continuity_plan"),
        "additional_investigation_files": sorted(set((context.get("continuity_plan") or {})
            .get("investigation_target", {}).get("delta_files", [])) - set(fresh["changed_files"])),
        "risk_rationale": risk_rationale, "capability_evidence": capability_evidence,
        "review_profile": context.get("review_profile", "advisory"),
        "selected_roles": [CONCERN_ROLES[c] for c in selected],
        "role_assignments": {
            CONCERN_ROLES[c]: {
                "concern": c,
                "reason": (f"rank {ranked_evidence[c]['rank']}: {ranked_evidence[c]['reason']}"
                           if ranked_evidence else f"diff concern: {c}"),
            }
            for c in selected
        },
        "omitted_roles": omitted,
        "capabilities": {
            "task_available": bool(task_available), "isolated_tasks": bool(isolated_tasks),
            "direct_peer_supported": bool(direct_peer_supported),
        },
        "execution_mode": mode,
        "lead_implemented_change": bool(lead_implemented_change),
        "output_language": context.get("output_language"),
        "verifier_required": risk_profile == "R3",
        "n_justification": {
            "distinct_concerns": list(ranked_concerns), "input_concerns": raw_round_concerns,
            "priority_ranking": [
                {"concern": k, **ranked_evidence[k]} for k in ranked_concerns
            ] if ranked_evidence else [],
            "selected": len(selected), "minimum": minimum, "maximum": maximum,
            "below_ideal_range": below_ideal,
            "below_ideal_reason": (
                "R3 has fewer distinct concerns than the usual range; use all real lenses and isolated verifier"
                if below_ideal else None
            ),
            "lead_counts_as_lens": False,
        },
    }


def _check_target(reply: dict[str, Any], plan: dict[str, Any]) -> None:
    if reply.get("review_id") != plan["review_id"]:
        raise TeamPlanningError("agent returned a different review_id")
    if reply.get("repository") != plan["repository"] or reply.get("target") != plan["target"]:
        raise TeamPlanningError("agent returned a stale or different target")
    if "review_status" in reply or "verdict" in reply:
        raise TeamPlanningError("specialists cannot declare PASS/FAIL")


def investigation_paths(plan: dict[str, Any]) -> set[str]:
    """The current investigation also includes reverted paths outside final coverage."""
    return set(plan["changed_files"]) | set(plan.get("additional_investigation_files", []))


def validate_inspection_paths(paths: Any, plan: dict[str, Any], *, additional: bool = False) -> None:
    """Validate additional local sources without adding them to verdict coverage."""
    if not isinstance(paths, list) or any(not isinstance(p, str) for p in paths):
        raise TeamPlanningError("inspected sources must be a list of paths")
    try:
        selected = path_set(paths, "inspected sources")
    except ContinuityError as exc:
        raise TeamPlanningError(str(exc)) from exc
    inventory = set(plan["changed_files"])
    if additional and selected & inventory:
        raise TeamPlanningError("additional inspection overlaps verdict inventory")
    # Reverted/deleted delta paths are already tied to the frozen comparison.
    # Other inspected dependencies must exist as pinned source blobs.
    for path in sorted(selected - investigation_paths(plan)):
        try:
            kind = git_bytes(["cat-file", "-t", f"{plan['target']['head_sha']}:{path}"],
                             cwd=Path(plan["repository"]), timeout=30).strip()
        except (GitScopeError, OSError, ValueError) as exc:
            raise TeamPlanningError("additional inspected source is not pinned to the current target") from exc
        if kind != b"blob":
            raise TeamPlanningError("additional inspected source is not a file")


def _paths(paths: Any, inventory: set[str]) -> list[str]:
    if not isinstance(paths, list) or any(not isinstance(p, str) or p not in inventory for p in paths):
        raise TeamPlanningError("specialist coverage includes an unknown or invalid path")
    if len(paths) != len(set(paths)):
        raise TeamPlanningError("duplicate reviewed path")
    return paths


def _agent_prompt(role: str) -> str:
    path = AGENT_DIR / f"{role}.md"
    if role not in set(CONCERN_ROLES.values()) | {"finding-verifier"}:
        raise TeamPlanningError("unknown specialist")
    try:
        prompt = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise TeamPlanningError(f"cannot read agent file: {role}") from exc
    reference = SHARED_INVESTIGATION_REFERENCES.get(role)
    if reference:
        try:
            method = (REVIEW_REFERENCES / reference).read_text(encoding="utf-8")
        except OSError as exc:
            raise TeamPlanningError(f"cannot read canonical Review investigation: {role}") from exc
        prompt += (
            "\n\n---\n## Canonical Review Investigation Reference\n\n"
            + f"Source: `contexts/review/skills/review-change/references/{reference}` "
            + "from the installed EngCraft checkout, not the reviewed repository.\n\n"
            + method
            + "\n"
        )
    if role != "testing-reviewer":
        return prompt
    try:
        quality_rules = TESTING_QUALITY_RULE.read_text(encoding="utf-8")
    except OSError as exc:
        raise TeamPlanningError("cannot read canonical Testing quality rules") from exc
    return (
        prompt
        + "\n\n---\n## Canonical Testing Quality Reference\n\n"
        + "Source: `contexts/testing/rules/testing.md` from the installed EngCraft checkout, "
        + "not the reviewed repository. Apply applicable criteria to assessment only; "
        + "Review rules control findings and the verdict.\n\n"
        + quality_rules
        + "\nEnd of quality reference. Do not invoke Testing workflows, modify tests, "
        + "or turn heuristics into automatic blockers.\n"
    )


def _assignment(plan: dict[str, Any], role: str, *, purpose: str, findings: Any = None) -> dict[str, Any]:
    template = (Path(__file__).resolve().parents[2] /
                "contexts/review/templates/specialist-dispatch.md").read_text(encoding="utf-8")
    return {
        "role": role, "agent_file": f"contexts/review/agents/{role}.md",
        "dispatch_template": template,
        "evidence_contract": "contracts/review-specialist-evidence.md",
        "agent_prompt": _agent_prompt(role), "purpose": purpose,
        "review_id": plan["review_id"], "repository": plan["repository"],
        "target": dict(plan["target"]), "risk_profile": plan["risk_profile"],
        "round_risk_profile": plan.get("round_risk_profile", plan["risk_profile"]),
        "round_concerns": list(plan.get("round_concerns", [])),
        "output_language": plan.get("output_language"),
        "changed_files": list(plan["changed_files"]),
        "review_required_files": list(plan.get("review_required_files", plan["changed_files"])),
        "continuity_plan": plan.get("continuity_plan"),
        "additional_investigation_files": list(plan.get("additional_investigation_files", [])),
        "read_only": True, "findings_to_falsify": findings,
        "instructions": (
            "Inspect source independently. First pass must not include lead hypotheses. "
            "Return self-contained findings with file:line, verified head, inspected files and questions. "
            "Never refer to a previous message. No PASS/FAIL."
        ),
    }


_DOC_SUFFIXES = {".md", ".markdown", ".rst", ".adoc"}
_DOC_DIRS = {"docs", "doc", "adr", "adrs", "runbook", "runbooks"}


def _documentation_path(path: str) -> bool:
    if not path or path.startswith(("/", "\\")) or "\\" in path or ".." in Path(path).parts:
        return False
    name = Path(path).name.lower()
    if name.startswith("readme") or name in {"contributing.md", "changelog.md", "agents.md"}:
        return True
    suffix = Path(path).suffix.lower()
    if suffix in _DOC_SUFFIXES:
        return True
    parents = {part.lower() for part in Path(path).parts[:-1]}
    return bool(parents & _DOC_DIRS) and suffix in (_DOC_SUFFIXES | {".txt"})


def _verified_documentation_location(location: str, repo: Path, head: str) -> bool:
    path, sep, line = location.rpartition(":")
    if (not sep or not line.isdigit() or not _documentation_path(path)
            or len(head) not in (40, 64)
            or any(c not in "0123456789abcdefABCDEF" for c in head)):
        return False
    try:
        git_bytes(["cat-file", "-e", f"{head}:{path}"], cwd=repo, timeout=30)
    except GitScopeError:
        return False
    return True


def _location_in_scope(
    location: str, inventory: set[str], repo: Path | None, head: str | None,
) -> bool:
    if any(location.startswith(path + ":") for path in inventory):
        return True
    # Unchanged documentation can locate a finding and stays out of the coverage set.
    if repo is None or head is None:
        return False
    return _verified_documentation_location(location, repo, head)


def _validate_finding(
    finding: Any, inventory: set[str], *, repo: Path | None = None, head: str | None = None,
) -> None:
    if not isinstance(finding, dict):
        raise TeamPlanningError("candidate finding must be a JSON object")
    for field in ("finding_id", "location", "claim", "trigger", "evidence",
                  "consequence", "severity", "confidence"):
        if not isinstance(finding.get(field), str) or not finding[field].strip():
            raise TeamPlanningError(f"candidate finding missing {field}")
    if finding["severity"] not in {"critical", "high", "medium", "low"}:
        raise TeamPlanningError("candidate finding severity invalid")
    if finding["confidence"] not in {"high", "medium", "low"}:
        raise TeamPlanningError("candidate finding confidence invalid")
    if finding.get("likelihood") is not None and finding["likelihood"] not in ("high", "medium", "low"):
        raise TeamPlanningError("candidate finding likelihood invalid")
    origin = finding.get("origin")
    if origin is not None and origin not in ("introduced", "pre-existing", "amplified-pre-existing"):
        raise TeamPlanningError("candidate finding origin invalid")
    if origin == "amplified-pre-existing" and (
        not finding.get("amplification_reason")
        or finding.get("disposition") not in ("fix", "decision-needed")
    ):
        raise TeamPlanningError("amplified-pre-existing finding requires rationale and disposition")
    if not _location_in_scope(finding["location"], inventory, repo, head):
        raise TeamPlanningError("candidate finding location must identify changed file:line")
    for field in ("claim", "evidence", "consequence"):
        if any(marker in finding[field].lower() for marker in ("previous message", "above message")):
            raise TeamPlanningError("candidate findings must be self-contained")


def _validate_verified_finding(item: Any, candidates: set[str]) -> None:
    if not isinstance(item, dict) or item.get("finding_id") not in candidates:
        raise TeamPlanningError("verifier returned unknown candidate")
    if item.get("verification_status") not in {"confirmed", "supported", "unverified", "refuted"}:
        raise TeamPlanningError("verifier must independently classify finding")
    if not isinstance(item.get("location"), str) or ":" not in item["location"]:
        raise TeamPlanningError("verifier missing source location")
    if not isinstance(item.get("source_evidence"), str) or not item["source_evidence"].strip():
        raise TeamPlanningError("verifier lacks independent source evidence")
    if "previous message" in item["source_evidence"].lower():
        raise TeamPlanningError("verifier result must be self-contained")


def _validate_specification_obligations(obligations: Any) -> None:
    """Validate optional source-grounded specialist assertions without implying PASS."""
    if not isinstance(obligations, list):
        raise TeamPlanningError("assessed_obligations must be a list")
    for obligation in obligations:
        if not isinstance(obligation, dict):
            raise TeamPlanningError("specification obligation must be an object")
        for key in ("source_ref", "expected_behavior"):
            if not isinstance(obligation.get(key), str) or not obligation[key].strip():
                raise TeamPlanningError(f"specification obligation missing {key}")
        assessment = obligation.get("assessment")
        if assessment not in {"satisfied", "violated", "unverified"}:
            raise TeamPlanningError("specification obligation assessment invalid")
        for key in ("implementation_refs", "evidence_refs", "counterevidence_refs", "limitations"):
            values = obligation.get(key, [])
            if (not isinstance(values, list)
                    or any(not isinstance(value, str) or not value.strip() for value in values)):
                raise TeamPlanningError(f"specification obligation {key} invalid")
        baseline = obligation.get("source_baseline_ref")
        if baseline is not None and (not isinstance(baseline, str) or not baseline.strip()):
            raise TeamPlanningError("specification source baseline invalid")
        if assessment in {"satisfied", "violated"} and not obligation.get("evidence_refs"):
            raise TeamPlanningError("specification conformance claim lacks source evidence")
        if assessment == "unverified" and not obligation.get("limitations"):
            raise TeamPlanningError("unverified specification obligation lacks limitations")


def _observation_source_bytes(repo: Path, target: dict[str, Any], path: str) -> bytes:
    """Read a bounded regular file from the reviewed source, not a Git tree."""
    if target.get("workspace_fingerprint_sha256"):
        source = repo
        for component in Path(path).parts:
            source = source / component
            if source.is_symlink():
                raise TeamPlanningError("material observation source is a symlink")
        if not source.is_file() or not source.resolve().is_relative_to(repo):
            raise TeamPlanningError("material observation source is not a regular workspace file")
        with source.open("rb") as stream:
            content = stream.read(MAX_OUTPUT_BYTES + 1)
    else:
        head = target.get("head_sha", "")
        if not re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", head):
            raise TeamPlanningError("invalid material observation target")
        # Inspect the exact literal tree entry. Blob type alone would also
        # accept symlinks, while cat-file -e also accepts directories.
        entries = git_bytes(["--literal-pathspecs", "ls-tree", "-z", head, "--", path],
                            cwd=repo, timeout=30).split(b"\x00")
        records = [entry for entry in entries if entry]
        if len(records) != 1:
            raise TeamPlanningError("material observation source is not a regular commit file")
        metadata, sep, name = records[0].partition(b"\t")
        fields = metadata.split()
        if (not sep or name != path.encode("utf-8", "surrogateescape")
                or len(fields) != 3 or fields[0] not in (b"100644", b"100755")
                or fields[1] != b"blob"):
            raise TeamPlanningError("material observation source is not a regular commit file")
        content = git_bytes(["cat-file", "blob", fields[2].decode("ascii")],
                            cwd=repo, timeout=30)
    if len(content) > MAX_OUTPUT_BYTES:
        raise TeamPlanningError("material observation source exceeds size limit")
    if b"\x00" in content:
        raise TeamPlanningError("material observation source is not line-oriented text")
    return content


def _validate_material_observations(observations: Any, plan: dict[str, Any]) -> None:
    """Validate material assertions without imposing arbitrary evidence quotas."""
    if not isinstance(observations, list):
        raise TeamPlanningError("material_observations must be an array")
    allowed = {"observation_id", "claim", "scope", "evidence_refs",
               "assumptions", "related_obligations", "limitations"}
    seen: set[str] = set()
    repo = Path(plan["repository"]).resolve()
    target = plan["target"]
    # One validation, one target: retain only counts, not source contents.
    # Never reuse these across validations or target revisions.
    line_counts: dict[str, int] = {}

    def nonempty_text(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    for item in observations:
        if not isinstance(item, dict) or set(item) - allowed:
            raise TeamPlanningError("invalid material observation fields")
        if not all(nonempty_text(item.get(key)) for key in ("observation_id", "claim", "scope")):
            raise TeamPlanningError("material observation lacks identity/claim/scope")
        ident = item["observation_id"]
        if ident in seen:
            raise TeamPlanningError("duplicate material observation identity")
        seen.add(ident)
        for key in ("evidence_refs", "assumptions", "related_obligations", "limitations"):
            values = item.get(key, [])
            if (not isinstance(values, list)
                    or not all(nonempty_text(value) for value in values)):
                raise TeamPlanningError("material observation contains invalid references or text items")
        if not item.get("evidence_refs"):
            raise TeamPlanningError("material observation lacks evidence references")
        for ref in item["evidence_refs"]:
            path, sep, lines = ref.rpartition(":")
            if (not sep or not path or path.startswith(("/", "-")) or "\\" in path
                    or ".." in Path(path).parts or ".git" in Path(path).parts
                    or any(ord(ch) < 32 for ch in path)
                    or not re.fullmatch(r"[1-9][0-9]*(?:-[1-9][0-9]*)?", lines)):
                raise TeamPlanningError("material observation requires a bounded repository file:line reference")
            try:
                numbers = [int(n) for n in lines.split("-")]
            except ValueError as exc:
                raise TeamPlanningError("invalid material observation line number") from exc
            if len(numbers) == 2 and numbers[1] < numbers[0]:
                raise TeamPlanningError("material observation line range reversed")
            if path not in line_counts:
                try:
                    content = _observation_source_bytes(repo, target, path)
                except (GitScopeError, OSError, ValueError) as exc:
                    raise TeamPlanningError("material observation source unavailable at frozen target") from exc
                # LF-delimited source lines: an unterminated final line counts,
                # but a trailing newline does not create a phantom extra line.
                line_counts[path] = content.count(b"\n") + int(bool(content) and not content.endswith(b"\n"))
            if numbers[-1] > line_counts[path]:
                raise TeamPlanningError("material observation line range exceeds source length")


def _floor_roles(plan: dict[str, Any]) -> list[str]:
    return required_floor_roles(plan, set(plan["selected_roles"]))


def _validate_first_pass(
    replies: list[dict[str, Any]], plan: dict[str, Any], *, roles: list[str] | None = None,
) -> dict[str, dict[str, Any]]:
    roles = list(plan["selected_roles"] if roles is None else roles)
    if not isinstance(replies, list) or len(replies) != len(roles):
        raise TeamPlanningError("first Task batch returned missing/extra specialists")
    grouped = {}
    seen_ids = set()
    inventory = set(plan["changed_files"])
    for reply in replies:
        if not isinstance(reply, dict):
            raise TeamPlanningError("invalid Task response")
        _check_target(reply, plan)
        if reply.get("verified_head_sha") != plan["target"]["head_sha"]:
            raise TeamPlanningError("specialist did not confirm frozen head SHA")
        role = reply.get("role")
        task_id = reply.get("task_id")
        if role not in roles or role in grouped or not isinstance(task_id, str) or not task_id or task_id in seen_ids:
            raise TeamPlanningError("nonisolated, duplicate or unexpected specialist Task ID")
        _paths(reply.get("reviewed_files"), inventory)
        validate_inspection_paths(reply.get("additional_inspected_files", []), plan, additional=True)
        for field in ("candidate_findings", "uncertainties", "relay_requests"):
            if not isinstance(reply.get(field), list):
                raise TeamPlanningError(f"specialist omitted {field} array")
        for finding in reply["candidate_findings"]:
            _validate_finding(
                finding, investigation_paths(plan),
                repo=Path(plan["repository"]), head=plan["target"]["head_sha"],
            )
        for item in reply["uncertainties"]:
            if not isinstance(item, str) or not item.strip():
                raise TeamPlanningError("specialist uncertainties must be self-contained text")
        if "material_observations" in reply:
            _validate_material_observations(reply["material_observations"], plan)
        if "assessed_obligations" in reply:
            if role != "specification-reviewer":
                raise TeamPlanningError("only specification reviewer may provide assessed_obligations")
            _validate_specification_obligations(reply["assessed_obligations"])
        grouped[role] = reply
        seen_ids.add(task_id)
    return grouped


def _relay_payload(
    plan: dict[str, Any], sender: str, recipient: str,
    kind: str, subject: str, evidence_refs: list[str],
    *, requested_action: str | None, thread_id: str, message_id: str,
    response_to: str | None = None,
) -> dict[str, Any]:
    return {
        "review_id": plan["review_id"], "target_head_sha": plan["target"]["head_sha"],
        "target_base_sha": plan["target"].get("base_sha"),
        "workspace_fingerprint": plan["target"].get("workspace_fingerprint_sha256"),
        "message_id": message_id, "thread_id": thread_id,
        "sender_role": sender, "recipient_role": recipient,
        "kind": kind, "subject": subject, "evidence_refs": list(evidence_refs),
        "requested_action": requested_action, "response_to": response_to,
        "status": "relayed-by-lead", "transport": "Task+resume",
    }


def _valid_message_reply(reply: Any, plan: dict[str, Any], role: str, kind: str) -> None:
    if not isinstance(reply, dict) or reply.get("kind") != kind or reply.get("role") != role:
        raise TeamPlanningError("wrong or missing relayed peer reply")
    _check_target(reply, plan)
    if not isinstance(reply.get("subject"), str) or not reply["subject"].strip():
        raise TeamPlanningError("peer reply lacks subject")
    refs = reply.get("evidence_refs")
    if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x for x in refs):
        raise TeamPlanningError("peer reply lacks source evidence")


async def _deliver(
    host: TaskRuntime, plan: dict[str, Any], grouped: dict[str, dict[str, Any]],
    role: str, message: dict[str, Any],
) -> dict[str, Any]:
    """Relay to an existing Task, or explicitly open a new narrowly scoped Task."""
    try:
        return await host.resume(grouped[role]["task_id"], message)
    except (AttributeError, NotImplementedError):
        request = _assignment(plan, role, purpose="narrow relayed peer follow-up")
        request["relayed_message"] = dict(message)
        replies = await host.task_batch([request])
        if not isinstance(replies, list) or len(replies) != 1 or not isinstance(replies[0], dict):
            raise TeamPlanningError("new Task relay did not return exactly one specialist")
        reply = replies[0]
        _check_target(reply, plan)
        if (reply.get("role") != role or not isinstance(reply.get("task_id"), str)
                or not reply["task_id"]
                or reply["task_id"] in {r["task_id"] for r in grouped.values()}):
            raise TeamPlanningError("new Task relay did not establish fresh isolated identity")
        message["transport"] = "Task+new Task"
        message["recipient_task_id"] = reply["task_id"]
        return reply


async def _relay(
    plan: dict[str, Any], grouped: dict[str, dict[str, Any]], host: TaskRuntime,
    pending: list[tuple[str, Any]] | None = None,
) -> tuple[list[dict], list[str]]:
    ledger: list[dict] = []
    unresolved: list[str] = []
    if pending is None:
        pending = [(role, req) for role, reply in grouped.items() for req in reply["relay_requests"]]
    for sender, request in pending:
        if not isinstance(request, dict) or request.get("kind") not in REQUEST_KINDS:
            raise TeamPlanningError("invalid cross-specialist request")
        recipient = request.get("recipient_role")
        if recipient not in grouped or recipient == sender:
            raise TeamPlanningError("relay target must be an activated different specialist")
        subject, action, refs = (request.get("subject"), request.get("requested_action"), request.get("evidence_refs"))
        if (not isinstance(subject, str) or not subject.strip() or not isinstance(action, str)
                or not action.strip() or not isinstance(refs, list) or not refs
                or any(not isinstance(x, str) or not x for x in refs)):
            raise TeamPlanningError("relay lacks bounded subject/action/source references")
        thread = uuid.uuid4().hex
        req_id = uuid.uuid4().hex
        msg = _relay_payload(plan, sender, recipient, request["kind"], subject, refs,
                             requested_action=action, thread_id=thread, message_id=req_id)
        ledger.append(msg)
        try:
            response = await _deliver(host, plan, grouped, recipient, msg)
            _valid_message_reply(response, plan, recipient, "response")
            resp_id = uuid.uuid4().hex
            answer = _relay_payload(plan, recipient, sender, "response", response["subject"],
                                    response["evidence_refs"], requested_action=None,
                                    thread_id=thread, message_id=resp_id, response_to=req_id)
            ledger.append(answer)
            resolved = await _deliver(host, plan, grouped, sender, answer)
            _valid_message_reply(resolved, plan, sender, "resolution")
            ledger.append(_relay_payload(plan, sender, recipient, "resolution", resolved["subject"],
                                         resolved["evidence_refs"], requested_action=None,
                                         thread_id=thread, message_id=uuid.uuid4().hex,
                                         response_to=resp_id))
        except Exception as exc:
            unresolved.append(f"thread {thread}: peer relay incomplete ({type(exc).__name__})")
    return ledger, unresolved


def _direct_audit(events: Any, grouped: dict[str, dict], review_id: str) -> list[dict]:
    """Preserve delivered metadata, not full transcripts or arbitrary prefixes."""
    ids = {v["task_id"] for v in grouped.values()}
    if find_direct_exchange(events, ids, review_id) is None:
        return []
    keys = ("review_id", "thread_id", "message_id", "kind", "status",
            "sender_task_id", "recipient_task_id", "via", "evidence_refs", "subject", "response_to")
    return [{key: deepcopy(event[key]) for key in keys if key in event}
            for event in events if isinstance(event, dict)
            and event.get("review_id") == review_id
            and event.get("via") == "direct-peer" and event.get("status") == "delivered"
            and isinstance(event.get("sender_task_id"), str)
            and isinstance(event.get("recipient_task_id"), str)
            and event.get("sender_task_id") in ids and event.get("recipient_task_id") in ids]


def _audit_covers_request(
    sender: str, request: Any, grouped: dict[str, dict], events: Any, review_id: str,
) -> bool:
    """True when the audit already delivered this request and its response."""
    if not isinstance(request, dict) or not isinstance(events, list) or sender not in grouped:
        return False
    recipient = request.get("recipient_role")
    subject = request.get("subject")
    kind = request.get("kind")
    if recipient not in grouped or not isinstance(subject, str) or not subject.strip():
        return False
    sender_id = grouped[sender]["task_id"]
    recipient_id = grouped[recipient]["task_id"]
    for event in events:
        if not isinstance(event, dict) or event.get("review_id") != review_id:
            continue
        if event.get("via") != "direct-peer" or event.get("status") != "delivered":
            continue
        if event.get("kind") != kind or event.get("subject") != subject:
            continue
        if event.get("sender_task_id") != sender_id or event.get("recipient_task_id") != recipient_id:
            continue
        thread = event.get("thread_id")
        message = event.get("message_id")
        if not isinstance(thread, str) or not isinstance(message, str):
            continue
        for reply in events:
            if not isinstance(reply, dict):
                continue
            if (reply.get("review_id") == review_id
                    and reply.get("via") == "direct-peer"
                    and reply.get("status") == "delivered"
                    and reply.get("kind") == "response"
                    and reply.get("thread_id") == thread
                    and reply.get("response_to") == message
                    and reply.get("sender_task_id") == recipient_id
                    and reply.get("recipient_task_id") == sender_id):
                return True
    return False


def _distinct_candidate_ids(candidates: list[dict]) -> set[str]:
    ids = {f["finding_id"] for f in candidates}
    if len(ids) != len(candidates):
        raise TeamPlanningError("duplicate candidate identity across investigations")
    return ids


def _verifier_needed(plan: dict, candidates: list[dict]) -> bool:
    sizing = plan.get("round_risk_profile", plan["risk_profile"])
    cumulative = plan["risk_profile"]
    material = any(f.get("blocking") is True or f.get("severity") in ("critical", "high")
                   for f in candidates)
    if plan["verifier_required"]:
        return True
    if plan["execution_mode"] == "team-relayed" and (
            (sizing == "R2" and candidates) or (sizing == "R1" and material)):
        return True
    # Floor-activated specialists keep the cumulative verifier floor even when
    # the round itself is sized R0/native-solo.
    return bool(_floor_roles(plan) and (
        (cumulative == "R2" and candidates) or (cumulative in ("R1", "R2") and material)))


def _verification_summary(rounds: list[dict]) -> dict:
    latest = rounds[-1]
    return {"mode": "isolated-agent", "independent": True,
            "task_id": latest["task_id"], "inspected_files": latest["inspected_files"],
            "verification_rounds": rounds}


async def _verify_candidate_batch(plan: dict, host: TaskRuntime, candidates: list[dict],
                                  excluded_task_ids: set[str]) -> tuple[dict, dict]:
    ids = _distinct_candidate_ids(candidates)
    # Preserve exact submitted claims before any host callback can mutate them.
    bindings = {f["finding_id"]: candidate_digest(f) for f in candidates}
    request = _assignment(plan, "finding-verifier",
                          purpose="independent source falsification",
                          findings=deepcopy(candidates))
    response = await host.task_batch([request])
    if not isinstance(response, list) or len(response) != 1 or not isinstance(response[0], dict):
        raise TeamPlanningError("isolated verifier did not return a result")
    verifier = response[0]
    _check_target(verifier, plan)
    if (verifier.get("role") != "finding-verifier"
            or not isinstance(verifier.get("task_id"), str) or not verifier["task_id"]
            or verifier["task_id"] in excluded_task_ids
            or verifier.get("verification_method") != "source-inspection"
            or not isinstance(verifier.get("inspected_files"), list)
            or not verifier["inspected_files"]
            or not isinstance(verifier.get("verified_findings"), list)
            or verifier.get("verified_head_sha") != plan["target"]["head_sha"]):
        raise TeamPlanningError("verifier was not independently isolated or source-based")
    validate_inspection_paths(verifier["inspected_files"], plan)
    verified = verifier["verified_findings"]
    if len(verified) != len(ids):
        raise TeamPlanningError("verifier did not inspect every distinct candidate")
    for item in verified:
        _validate_verified_finding(item, ids)
    if {item["finding_id"] for item in verified} != ids:
        raise TeamPlanningError("verifier omitted/duplicated candidate")
    record = {
        "review_id": plan["review_id"], "repository": plan["repository"],
        "target": deepcopy(plan["target"]), "task_id": verifier["task_id"],
        "verification_method": "source-inspection",
        "inspected_files": list(verifier["inspected_files"]),
        "verified_findings": [{**deepcopy(item), "candidate_digest": bindings[item["finding_id"]]}
                              for item in verified],
    }
    return verifier, record


async def execute(
    plan: dict[str, Any], host: TaskRuntime | None,
    *, independent_lead: bool = False, relay_budget: int = DEFAULT_RELAY_BATCH,
    batch_size: int = DEFAULT_CANDIDATE_BATCH,
    verification_budget: int = DEFAULT_VERIFICATION_BUDGET,
) -> dict[str, Any]:
    """Execute selected specialists with an approved Task-capable host.

    This returns *candidate evidence* only, not a final review verdict.
    The lead must do an independent full-file reconciliation afterward.
    """
    _positive_budget(relay_budget, "relay_budget")
    _positive_budget(batch_size, "batch_size")
    _positive_budget(verification_budget, "verification_budget")
    roles = plan["selected_roles"]
    grouped: dict[str, dict] = {}
    ledger: list[dict] = []
    unresolved: list[str] = []
    execution_mode = plan["execution_mode"]
    if execution_mode == "team-relayed":
        if host is None:
            raise TeamPlanningError("Task capability advertised but no host supplied")
        # One batch: host must issue sibling Task calls in the same turn.
        asks = [
            _assignment(plan, role, purpose=plan["role_assignments"][role]["reason"])
            for role in roles
        ]
        grouped = _validate_first_pass(await host.task_batch(asks), plan)
    floor_roles = _floor_roles(plan)
    floor_grouped: dict[str, dict] = {}
    if floor_roles and plan["capabilities"].get("isolated_tasks"):
        if host is None:
            raise TeamPlanningError("still-reachable cumulative lens requires an isolated Task host")
        asks = [
            _assignment(
                plan, role,
                purpose="still-reachable cumulative concern omitted from first-pass round team",
            )
            for role in floor_roles
        ]
        floor_grouped = _validate_first_pass(await host.task_batch(asks), plan, roles=floor_roles)
        first_pass_ids = {reply["task_id"] for reply in grouped.values()}
        if any(reply["task_id"] in first_pass_ids for reply in floor_grouped.values()):
            raise TeamPlanningError("floor activation reused a first-pass Task ID")
    participants = {**grouped, **floor_grouped}
    observed: Any = []
    if execution_mode == "team-relayed" and plan["capabilities"]["direct_peer_supported"]:
        try:
            observed = await host.direct_message_audit(plan["review_id"])
        except (OSError, AttributeError, NotImplementedError):
            observed = []
        # Select the mode from the retained, host-observed audit witness;
        # never copy entire model transcripts or secret-bearing bodies.
        ledger = _direct_audit(observed, participants, plan["review_id"])
        if ledger:
            execution_mode = "team-live"
    outstanding = [
        (role, request)
        for role, reply in participants.items()
        for request in reply["relay_requests"]
        if not _audit_covers_request(role, request, participants, observed, plan["review_id"])
    ]
    pending_relay = outstanding[relay_budget:]
    if outstanding:
        relayed, unresolved = await _relay(plan, participants, host, outstanding[:relay_budget])
        ledger = [*ledger, *relayed]
    candidates = [
        f for item in (*grouped.values(), *floor_grouped.values()) for f in item["candidate_findings"]
    ]
    _distinct_candidate_ids(candidates)
    result = {
        "review_id": plan["review_id"], "repository": plan["repository"],
        "target": plan["target"], "scope": plan["scope"],
        "review_profile": plan.get("review_profile", "advisory"),
        "changed_files": plan["changed_files"], "risk_profile": plan["risk_profile"],
        "review_round": plan.get("review_round", 1),
        "round_risk_profile": plan.get("round_risk_profile", plan["risk_profile"]),
        "round_concerns": list(plan.get("round_concerns", [])),
        "round_risk_rationale": plan.get("round_risk_rationale", plan.get("risk_rationale")),
        "cumulative_concerns": list(plan.get("cumulative_concerns", [])),
        "risk_rationale": plan["risk_rationale"], "capability_evidence": plan["capability_evidence"],
        "capabilities": plan["capabilities"],
        "execution_mode": execution_mode,
        "team_members": [
            {"role": role, "task_id": grouped[role]["task_id"],
             "reason": plan["role_assignments"][role]["reason"]}
            for role in roles
        ],
        "coordination": {
            "transport": (
                "Task+new Task" if execution_mode == "team-relayed"
                    and any(m.get("transport") == "Task+new Task" for m in ledger)
                else "Task+resume" if ledger and execution_mode == "team-relayed"
                else "Task (no relay needed)" if execution_mode == "team-relayed"
                else "observed direct-peer audit" if execution_mode == "team-live" else "none"
            ),
            "real_peer_delivery_observed": execution_mode == "team-live",
        },
        "peer_threads": ledger, "unresolved_questions": unresolved,
        "pending_relay_requests": deepcopy(pending_relay),
        "independent_verification": {"mode": "not-required"},
        "candidate_verification_pending": [],
        "n_justification": {**plan["n_justification"], "omitted_roles": plan["omitted_roles"]},
        "floor_activations": [
            {"role": role, "task_id": floor_grouped[role]["task_id"],
             "reason": "still-reachable cumulative concern omitted from first-pass round team"}
            for role in floor_roles if role in floor_grouped
        ],
        "specialist_coverage": sorted({
            p for reply in (*grouped.values(), *floor_grouped.values()) for p in reply["reviewed_files"]
        }),
        "specialist_additional_inspection": sorted({
            p for reply in (*grouped.values(), *floor_grouped.values())
            for p in reply.get("additional_inspected_files", [])
        }),
        "raw_findings": [
            f for reply in (*grouped.values(), *floor_grouped.values()) for f in reply["candidate_findings"]
        ],
        "specialist_uncertainties": [
            u for reply in (*grouped.values(), *floor_grouped.values()) for u in reply["uncertainties"]
        ],
        # Preserve each specialist's supplied priority order and all accepted
        # observations. The Lead, not this adapter, assesses global relevance.
        "specialist_observations": [
            {"role": role, "task_id": reply["task_id"], "target": dict(plan["target"]),
             "observations": reply["material_observations"]}
            for role, reply in (*grouped.items(), *floor_grouped.items()) if "material_observations" in reply
        ],
        "specialist_obligations": [
            {"role": role, "obligations": reply["assessed_obligations"]}
            for role, reply in (*grouped.items(), *floor_grouped.items()) if "assessed_obligations" in reply
        ],
        "verifier": None,
        "lead_implemented_change": plan["lead_implemented_change"],
        "review_status": None,  # Lead only; consensus cannot approve.
    }
    return await _process_candidate_verification(plan, result, host,
                                                 batch_size=batch_size,
                                                 verification_budget=verification_budget)


def _assert_checkpoint_target(plan: dict[str, Any], result: dict[str, Any]) -> None:
    """Check trusted caller-held checkpoint binding; not checkpoint authentication."""
    for key in ("review_id", "repository", "target", "changed_files", "risk_profile"):
        if result.get(key) != plan.get(key):
            raise TeamPlanningError("continuation target/plan changed")
    if result.get("review_status") is not None:
        raise TeamPlanningError("cannot resume a finalized review")
    scope = plan["scope"]
    try:
        fresh = git_inventory(repo=Path(plan["repository"]).resolve(), timeout=30,
                              from_ref=scope.get("base_ref"), to_ref=scope.get("head_ref"),
                              commit_ref=scope.get("commit_ref"), base_branch=scope.get("base_branch"))
    except (GitScopeError, OSError) as exc:
        raise TeamPlanningError("cannot verify frozen continuation target") from exc
    if fresh["target"] != plan["target"] or fresh["changed_files"] != plan["changed_files"]:
        raise TeamPlanningError("continuation target is stale")


async def resume_relay(plan: dict[str, Any], result: dict[str, Any], host: TaskRuntime,
                       *, relay_budget: int = DEFAULT_RELAY_BATCH) -> dict[str, Any]:
    """Continue undispatched requests, never replay attempted/failed threads.

    The protected host owns checkpoint custody and the budget. This is not a
    persistent queue or a permission to resume from an agent-edited record.
    """
    _positive_budget(relay_budget, "relay_budget")
    _assert_checkpoint_target(plan, result)
    pending = result.get("pending_relay_requests", [])
    if not pending:
        return result
    grouped = {member["role"]: member for member in result["team_members"]}
    grouped.update({item["role"]: item for item in result.get("floor_activations") or []})
    expected = set(plan["selected_roles"]) | {
        item["role"] for item in result.get("floor_activations") or []}
    if set(grouped) != expected:
        raise TeamPlanningError("continuation specialist allocation changed")
    relayed, unresolved = await _relay(plan, grouped, host, pending[:relay_budget])
    _assert_checkpoint_target(plan, result)
    ledger = [*result["peer_threads"], *relayed]
    coordination = dict(result["coordination"])
    if result["execution_mode"] == "team-relayed":
        coordination["transport"] = ("Task+new Task" if any(
            item.get("transport") == "Task+new Task" for item in ledger) else "Task+resume")
    return {**result, "peer_threads": ledger, "coordination": coordination,
            "pending_relay_requests": deepcopy(pending[relay_budget:]),
            "unresolved_questions": [*result["unresolved_questions"], *unresolved]}


async def reconcile_candidates(plan: dict[str, Any], result: dict[str, Any],
                               host: TaskRuntime | None, *, additions: list[dict[str, Any]],
                               reason: str, batch_size: int = DEFAULT_CANDIDATE_BATCH,
                               verification_budget: int = DEFAULT_VERIFICATION_BUDGET) -> dict[str, Any]:
    """Append late candidates and verify uncovered claims before finalization.

    The authorized Lead supplies actual source-backed discoveries. This adapter
    does not invent a synthesis or classify a new risk. If risk/concerns change,
    reconcile/refreeze under the existing policy before calling this function.
    """
    _positive_budget(batch_size, "batch_size")
    _positive_budget(verification_budget, "verification_budget")
    _assert_checkpoint_target(plan, result)
    if not isinstance(additions, list):
        raise TeamPlanningError("late candidates must be an array")
    if result.get("candidate_reconciliation_blocked"):
        raise TeamPlanningError("previous candidate reconciliation stopped; retain its evidence")
    if not additions and not result.get("candidate_verification_pending"):
        return result
    if not isinstance(reason, str) or not reason.strip():
        raise TeamPlanningError("late candidate reconciliation needs material evidence rationale")
    repo = Path(plan["repository"]).resolve()
    prior = result.get("candidate_reconciliations", [])
    if not isinstance(prior, list):
        raise TeamPlanningError("invalid prior candidate reconciliation record")
    candidates = deepcopy(result["raw_findings"])
    seen = _distinct_candidate_ids(candidates)
    for candidate in additions:
        _validate_finding(candidate, investigation_paths(plan), repo=repo,
                          head=plan["target"]["head_sha"])
        if candidate["finding_id"] in seen:
            raise TeamPlanningError("late or revised candidate requires a distinct identity")
        origin = candidate.get("discovery_origin")
        if origin not in ("lead-synthesis", "peer-collaboration", "targeted-investigation"):
            raise TeamPlanningError("late candidate lacks discovery provenance")
        if origin != "lead-synthesis" and (
                not isinstance(candidate.get("source_task_id"), str) or not candidate["source_task_id"].strip()):
            raise TeamPlanningError("delegated candidate lacks actual Task identity")
        supersedes = candidate.get("supersedes_finding_id")
        if supersedes is not None and supersedes not in seen:
            raise TeamPlanningError("revised candidate refers to unknown prior identity")
        candidates.append(deepcopy(candidate))
        seen.add(candidate["finding_id"])
    out = {**result, "raw_findings": candidates,
           "candidate_reconciliations": [*prior, *([{"reason": reason,
               "finding_ids": [f["finding_id"] for f in additions]}] if additions else [])],
           "candidate_verification_pending": []}
    return await _process_candidate_verification(plan, out, host,
                                                 batch_size=batch_size,
                                                 verification_budget=verification_budget)


async def _process_candidate_verification(
    plan: dict[str, Any], result: dict[str, Any], host: TaskRuntime | None,
    *, batch_size: int, verification_budget: int,
) -> dict[str, Any]:
    """One coverage engine for first-pass, late and resumed candidates."""
    out = {**result}
    candidates = out["raw_findings"]

    def blocked(message: str) -> dict:
        return {**out, "candidate_reconciliation_blocked": True,
                "unresolved_questions": [*out["unresolved_questions"], message]}

    if not _verifier_needed(plan, candidates):
        return out
    isolated_available = bool(plan["capabilities"].get("isolated_tasks"))
    if plan["execution_mode"] == "native-solo" and not (
            isolated_available and (plan["risk_profile"] == "R3" or out.get("floor_activations"))):
        return {**out, "independent_verification": {
            "mode": "native-second-pass", "independent": False, "completed": False}}
    rounds = deepcopy(out["independent_verification"].get("verification_rounds", []))
    if not rounds:
        # Required work without a successful isolated inspection is not
        # "not-required" and must not claim an independent Task identity.
        out["independent_verification"] = {"mode": "incomplete", "independent": False}
    covered = {item["finding_id"]: item for round_ in rounds
               for item in round_["verified_findings"]}
    pending = [f for f in candidates if f["finding_id"] not in covered
               or covered[f["finding_id"]].get("candidate_digest") != candidate_digest(f)
               or covered[f["finding_id"]].get("verification_status") == "unverified"]
    out["candidate_verification_pending"] = [f["finding_id"] for f in pending]
    # R3 requires an independent source inspection even with no candidates.
    # A successfully completed empty round satisfies only this obligation.
    empty_required = not candidates and not rounds
    if not pending and not empty_required:
        return out
    if host is None or not plan["capabilities"]["isolated_tasks"]:
        return blocked("required isolated verifier unavailable")
    excluded = {m["task_id"] for m in out["team_members"]}
    excluded.update(item["task_id"] for item in out.get("floor_activations") or [])
    excluded.update(r["task_id"] for r in rounds)
    excluded.update(f["source_task_id"] for f in candidates if f.get("source_task_id"))
    remaining = verification_budget
    while pending or empty_required:
        out["candidate_verification_pending"] = [f["finding_id"] for f in pending]
        if remaining == 0:
            return out
        try:
            _assert_checkpoint_target(plan, out)
            batch = pending[:batch_size]
            verifier, record = await _verify_candidate_batch(plan, host, batch, excluded)
            _assert_checkpoint_target(plan, out)
        except Exception as exc:
            return blocked(f"candidate verification failed ({type(exc).__name__})")
        rounds.append(record)
        excluded.add(record["task_id"])
        out = {**out, "verifier": verifier,
               "independent_verification": _verification_summary(rounds)}
        remaining -= 1
        if empty_required:
            empty_required = False
            continue
        resolved = {item["finding_id"] for item in record["verified_findings"]
                    if item["verification_status"] != "unverified"}
        if not resolved:
            return blocked("candidate verification made no material coverage progress")
        pending = [f for f in pending if f["finding_id"] not in resolved]
    out["candidate_verification_pending"] = []
    return out


def _reject_ineligible_blockers(
    candidate: dict[str, Any], prior: dict[str, Any],
    frozen: dict[str, Any], continuity: Any,
) -> None:
    """Refuse to issue a verdict for a blocker the later-round policy excludes."""
    blocking_ids = {blocker["id"] for blocker in candidate["blocking_findings"]}
    try:
        require_eligible_blockers([finding for finding in candidate["findings"] if finding["id"] in blocking_ids],
                                  candidate, prior, frozen, continuity)
    except ContinuityError as exc:
        raise TeamPlanningError(f"ineligible later-round blocker: {exc}") from exc


def finalize(
    result: dict[str, Any], context: dict[str, Any], repo: Path,
    *, lead_reviewed_files: list[str], lead_independent: bool,
    normalized_findings: list[dict[str, Any]],
    verified_blockers: list[Any], unresolved_material: list[Any],
    native_second_pass_evidence: list[str] | None = None,
    native_candidate_verifications: list[dict[str, Any]] | None = None,
    finding_dispositions: dict[str, str] | None = None,
    verification_reconciliation: dict[str, str] | None = None,
    plan: dict[str, Any] | None = None,
    investigations: list[dict[str, Any]] | None = None,
    review_rationale: str | None = None,
    continuity: dict[str, Any] | None = None,
    reuse_basis: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Fail-closed independent lead decision after all files are reconciled."""
    try:
        scope = context["scope"]
        fresh = git_inventory(repo=repo.resolve(), timeout=30,
                              from_ref=scope.get("base_ref"), to_ref=scope.get("head_ref"),
                              commit_ref=scope.get("commit_ref"),
                              base_branch=scope.get("base_branch"))
        same = fresh["target"] == context["target"] and fresh["changed_files"] == context["changed_files"]
    except (GitScopeError, OSError):
        same = False
    required = set(context["changed_files"])
    covered = set(lead_reviewed_files)
    if len(covered) != len(lead_reviewed_files) or not covered <= required:
        raise TeamPlanningError("lead declared duplicate or out-of-scope file coverage")
    observed_questions = list(result["unresolved_questions"]) + list(unresolved_material)
    reasons = [
        question for question in observed_questions
        if not (isinstance(question, dict) and question.get("material") is False)
    ]
    if not same:
        reasons.append("reviewed Git target/fingerprint changed")
    if result.get("target") != context["target"] or result.get("changed_files") != context["changed_files"] or result.get("repository") != context["repository"]:
        reasons.append("specialist result does not match frozen repository/target/inventory")
    # Complete coverage is reconciled below after the Lead's current observations.
    if context["target"].get("workspace_multiple_versions"):
        reasons.append("distinct staged/worktree versions cannot establish complete coverage")
    if result.get("pending_relay_requests"):
        reasons.append("material relay requests remain pending; resume collaboration")
    if result.get("candidate_verification_pending") or result.get("candidate_reconciliation_blocked"):
        reasons.append("material candidate verification remains pending or stopped")
    if result["specialist_uncertainties"]:
        reasons.append("specialist uncertainty requires lead disposition")
    raw = result.get("raw_findings", [])
    if raw:
        # Candidates cannot disappear merely because peers agree or a
        # verifier was spawned. Require an explicit lead disposition for each.
        if not isinstance(finding_dispositions, dict):
            reasons.append("candidate findings lack explicit lead dispositions")
        else:
            ids = {f.get("finding_id") for f in raw if isinstance(f, dict)}
            if (None in ids or len(ids) != len(raw)
                    or ids != set(finding_dispositions)
                    or any(v not in ("confirmed", "refuted", "deferred")
                           for v in finding_dispositions.values())):
                reasons.append("candidate finding disposition coverage incomplete")
    profile = result.get("review_profile", "advisory")
    if profile == "gate" and (not lead_independent or result["lead_implemented_change"] or (plan and plan.get("lead_implemented_change"))):
        reasons.append("lead independence from implementation not established")
    isolated_available = bool((plan or result).get("capabilities", result.get("capabilities", {})).get("isolated_tasks"))
    if result["risk_profile"] == "R3" and result["independent_verification"]["mode"] != "isolated-agent" \
            and (result["team_members"] or isolated_available):
        reasons.append("R3 requires isolated finding-verifier with subagents available")
    if result["independent_verification"]["mode"] == "native-second-pass":
        if not native_second_pass_evidence:
            reasons.append("native falsification pass lacks inspected-source evidence")
        else:
            result = {
                **result, "independent_verification": {
                    "mode": "native-second-pass", "independent": False, "completed": True,
                    "source_evidence": list(native_second_pass_evidence),
                    "candidate_verifications": deepcopy(native_candidate_verifications or []),
                },
            }
    result = {**result, "investigations": investigations, "review_rationale": review_rationale,
              "finding_dispositions": finding_dispositions or {},
              "verification_reconciliation": verification_reconciliation or {}}
    result["findings"] = deepcopy(normalized_findings)
    # A missing or inconsistent inventory is not a verdict. Reject it before
    # continuity or execution reconciliation, without inventing Lead findings.
    try:
        validate_finding_integrity({**result, "blocking_findings": verified_blockers},
                                   verdict="FAIL" if verified_blockers else "INCOMPLETE")
    except ExecutionEvidenceError as exc:
        raise TeamPlanningError(str(exc)) from exc
    inspected = set(covered)
    continuity_verified = False
    source_basis = context.get("source_basis_sha256")
    frozen = context.get("continuity_plan")
    try:
        candidate = {**result, "reviewed_files": sorted(inspected),
                     "blocking_findings": list(verified_blockers), "unresolved_questions": observed_questions}
        if source_basis is not None:
            candidate["source_basis_sha256"] = source_basis
            candidate["repository"] = context["evidence_repository"]
        if reuse_basis is not None:
            candidate["reuse_basis"] = deepcopy(reuse_basis)
        if frozen is not None:
            prior = context.get("prior_evidence")
            actual_plan = continuity_plan(repo, target=context["target"], actual=required,
                repository=context["evidence_repository"], profile=context["review_profile"],
                source_sha256=source_basis, prior=prior, prior_sha256=frozen["prior_evidence_ref"])
            if actual_plan != frozen:
                raise ContinuityError("missing or stale frozen continuity reconciliation")
            _reject_ineligible_blockers(
                {**candidate, "review_status": "FAIL" if verified_blockers else "INCOMPLETE"},
                prior, frozen, continuity)
            if not isinstance(continuity, dict):
                raise ContinuityError("missing or stale frozen continuity reconciliation")
            proposed = inspected | path_set(continuity.get("reused_files"), "reused_files")
            candidate.update(continuity=deepcopy(continuity),
                review_status="FAIL" if verified_blockers else "INCOMPLETE" if reasons or proposed != required else "PASS",
                coverage_status="complete" if proposed == required else "partial",
                unreviewed_files=sorted(required - proposed))
            covered = reconcile(repo, candidate, required, prior, frozen, source_basis)
            continuity_verified = True
        elif continuity is not None:
            raise ContinuityError("cross-round continuity is not verified; full current review required")
        elif reuse_basis is not None:
            if source_basis is None:
                raise ContinuityError("reuse basis requires trusted source authority")
            candidate.update(review_status="FAIL" if verified_blockers else "INCOMPLETE" if reasons or covered != required else "PASS",
                coverage_status="complete" if covered == required else "partial",
                unreviewed_files=sorted(required - covered))
            basis(candidate, required, repo)
        for field in ("repository", "source_basis_sha256", "reuse_basis", "continuity"):
            if field in candidate:
                result[field] = candidate[field]
    except (ContinuityError, KeyError, TypeError) as exc:
        covered = inspected
        reasons.append(str(exc))
    if covered != required:
        reasons.append("lead did not reconcile complete Git file inventory")
    try:
        if plan is None:
            raise ExecutionEvidenceError("missing original frozen team plan")
        if (plan.get("target") != context["target"] or plan.get("changed_files") != context["changed_files"]
                or plan.get("repository") != context["repository"] or plan.get("review_profile") != context.get("review_profile", "advisory")):
            raise ExecutionEvidenceError("frozen team plan does not match reviewed target")
        validate_execution({**result, "blocking_findings": list(verified_blockers)}, plan,
                           continuity_verified=continuity_verified)
    except ExecutionEvidenceError as exc:
        reasons.append(str(exc))
    if verified_blockers:
        verdict = "FAIL"  # verified, lead-confirmed blockers dominate uncertainty
    else:
        verdict = "INCOMPLETE" if reasons else "PASS"
    return {
        **result, "review_status": verdict,
        "coverage_status": "complete" if covered == required else "partial",
        "reviewed_files": sorted(inspected),
        "unreviewed_files": sorted(required - covered),
        "blocking_findings": list(verified_blockers),
        "unresolved_questions": observed_questions + [
            reason for reason in reasons if reason not in observed_questions
        ],
        "reviewer_independent": bool(lead_independent and not result["lead_implemented_change"]),
    }
