"""Pure, vendor-neutral task capability recommendations.

No provider lookup, host model selection, invocation or effort override.
Only load_reference_policy/discover_canonical_agents perform local reads.
"""
from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path

from adapters.execution.model_choice import ChoiceError, session_choice_current, validate_choice

CONTEXTS = frozenset({
    "requirements", "design", "review", "implementation", "testing",
    "delivery", "git", "debugging", "refactoring", "security",
})
CAPABILITIES = ("economy", "balanced", "advanced")
EFFORTS = ("low", "medium", "high")
KINDS = frozenset({
    "mechanical", "routine", "analysis", "requirements_refinement",
    "architecture", "review", "integration", "debugging", "refactoring",
    "git",
})
RISKS = frozenset({"low", "medium", "high", "unknown"})
VERIFICATION = frozenset({"concrete", "unknown"})
REVIEW_RISKS = frozenset({"R0", "R1", "R2", "R3"})
CRITICAL = frozenset({
    "security", "privacy", "payments", "authorization", "data_integrity",
    "concurrency", "migration", "irreversible_effect", "domain_invariants",
    "architecture", "reliability",
})
PROFILE_FIELDS = frozenset({"capability_tier", "reasoning_effort"})
TASK_FIELDS = frozenset({
    "kind", "risk", "evidence_refs", "verification", "semantic_change",
    "critical_concerns", "review_risk",
})
_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/#-]{0,255}$")
_VERSION = re.compile(r"^[1-9][0-9]{0,8}$")


class PolicyError(ValueError):
    """Malformed inputs or configuration: never silently infer a profile."""


def discover_canonical_agents(root: str | Path) -> dict[str, str]:
    """Discover actual canonical agent names/owners; no duplicate authority."""
    base = Path(root) / "contexts"
    if not base.is_dir():
        raise PolicyError("canonical contexts directory unavailable")
    catalog: dict[str, str] = {}
    for path in sorted(base.glob("*/agents/*.md")):
        context, name = path.parent.parent.name, path.stem
        if context not in CONTEXTS:
            raise PolicyError("agent belongs to an unknown context")
        if name in catalog:
            raise PolicyError("duplicate canonical agent name")
        catalog[name] = context
    if not catalog:
        raise PolicyError("canonical Agent inventory unavailable")
    return catalog


def _profile(data: object, label: str) -> dict:
    if not isinstance(data, dict) or set(data) != PROFILE_FIELDS:
        raise PolicyError(f"{label}: expected capability_tier and reasoning_effort")
    if (type(data["capability_tier"]) is not str
            or data["capability_tier"] not in CAPABILITIES
            or type(data["reasoning_effort"]) is not str
            or data["reasoning_effort"] not in EFFORTS):
        raise PolicyError(f"{label}: invalid capability/effort")
    return deepcopy(data)


def validate_policy(policy: dict, *, catalog: dict[str, str] | None = None) -> dict:
    """Validate a policy without mutating it; catalog binds Agent ownership."""
    if not isinstance(policy, dict) or set(policy) != {
        "schema_version", "policy_version", "description", "contexts", "agents"
    }:
        raise PolicyError("invalid capability policy fields")
    if type(policy["schema_version"]) is not int or policy["schema_version"] != 1:
        raise PolicyError("unsupported capability policy schema")
    if (type(policy["policy_version"]) is not str
            or not _VERSION.fullmatch(policy["policy_version"])):
        raise PolicyError("invalid capability policy version")
    if (type(policy["description"]) is not str
            or not policy["description"].strip()
            or len(policy["description"]) > 512):
        raise PolicyError("missing capability policy description")
    contexts, agents = policy["contexts"], policy["agents"]
    if not isinstance(contexts, dict) or set(contexts) != CONTEXTS:
        raise PolicyError("context profiles must exactly cover the canonical contexts")
    if not isinstance(agents, dict):
        raise PolicyError("Agent overrides must be a mapping")
    if catalog is not None and (not isinstance(catalog, dict) or any(
            type(name) is not str or type(owner) is not str
            or owner not in CONTEXTS for name, owner in catalog.items())):
        raise PolicyError("invalid canonical Agent catalog")
    normalized = {
        "schema_version": 1, "policy_version": policy["policy_version"],
        "description": policy["description"],
        "contexts": {name: _profile(profile, f"context {name}")
                     for name, profile in contexts.items()},
        "agents": {},
    }
    for name, entry in agents.items():
        if (type(name) is not str or catalog is None
                or name not in catalog or not isinstance(entry, dict)
                or set(entry) != {"context", "profile"}
                or entry["context"] != catalog[name]):
            raise PolicyError(f"invalid Agent override/ownership: {name!r}")
        normalized["agents"][name] = {
            "context": entry["context"],
            "profile": _profile(entry["profile"], f"Agent {name}"),
        }
    return normalized


def load_reference_policy(root: str | Path, *,
                          catalog: dict[str, str] | None = None) -> dict:
    """Read/validate the reference JSON; resolve_profile itself is pure."""
    root = Path(root)
    if catalog is None:
        catalog = discover_canonical_agents(root)
    filename = root / "adapters/execution/capability_profiles.json"
    try:
        data = json.loads(filename.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PolicyError("reference capability policy unavailable or invalid") from exc
    return validate_policy(data, catalog=catalog)


def _task(value: dict | None, context: str) -> dict:
    if value is None:
        value = {}
    if not isinstance(value, dict) or set(value) - TASK_FIELDS:
        raise PolicyError("unsupported task profile fields")
    kind = value.get("kind", "routine")
    risk = value.get("risk", "unknown")
    verification = value.get("verification", "unknown")
    semantic = value.get("semantic_change", None)
    refs = value.get("evidence_refs", [])
    concerns = value.get("critical_concerns", [])
    review_risk = value.get("review_risk", None)
    if type(kind) is not str or kind not in KINDS:
        raise PolicyError("unknown task kind")
    if type(risk) is not str or risk not in RISKS:
        raise PolicyError("unknown task risk")
    if type(verification) is not str or verification not in VERIFICATION:
        raise PolicyError("unsupported verification status")
    if semantic is not None and type(semantic) is not bool:
        raise PolicyError("semantic_change requires a boolean or unknown")
    if (not isinstance(refs, list) or len(refs) > 24
            or any(type(x) is not str or not _REF.fullmatch(x) for x in refs)
            or len(set(refs)) != len(refs)):
        raise PolicyError("invalid task evidence references")
    if (not isinstance(concerns, list) or len(concerns) > len(CRITICAL)
            or any(type(x) is not str or x not in CRITICAL for x in concerns)
            or len(set(concerns)) != len(concerns)):
        raise PolicyError("invalid critical concerns")
    if review_risk is not None and (context != "review"
                                    or type(review_risk) is not str
                                    or review_risk not in REVIEW_RISKS):
        raise PolicyError("review_risk must be R0-R3 in Review")
    return {
        "kind": kind, "risk": risk, "verification": verification,
        "semantic_change": semantic, "evidence_refs": list(refs),
        "critical_concerns": list(concerns), "review_risk": review_risk,
    }


def _max_profile(current: dict, floor: dict) -> dict:
    return {
        "capability_tier": CAPABILITIES[max(CAPABILITIES.index(current["capability_tier"]),
                                            CAPABILITIES.index(floor["capability_tier"]))],
        "reasoning_effort": EFFORTS[max(EFFORTS.index(current["reasoning_effort"]),
                                       EFFORTS.index(floor["reasoning_effort"]))],
    }


def _below(one: dict, other: dict) -> bool:
    return (CAPABILITIES.index(one["capability_tier"])
            < CAPABILITIES.index(other["capability_tier"])
            or EFFORTS.index(one["reasoning_effort"])
            < EFFORTS.index(other["reasoning_effort"]))


def resolve_profile(choice: dict, *, context: str, policy: dict,
                    task: dict | None = None, agent: str | None = None,
                    catalog: dict[str, str] | None = None,
                    source_evidence_verified: bool = False,
                    session_context: dict | None = None) -> dict:
    """Return a task recommendation, never actual host model/effort selection.

    source_evidence_verified is a caller assertion, not host authentication.
    Neither this function nor task.evidence_refs proves actual evidence exists.
    """
    try:
        selected = validate_choice(choice)
    except (ChoiceError, TypeError) as exc:
        raise PolicyError("invalid execution choice") from exc
    if selected["model_selection"]["status"] != "active":
        raise PolicyError("execution choice is not active")
    if not session_choice_current(selected, session_context):
        raise PolicyError("session preference requires reconciliation")
    if type(context) is not str or context not in CONTEXTS:
        raise PolicyError("unknown canonical context")
    validated = validate_policy(policy, catalog=catalog)
    if agent is not None:
        if (type(agent) is not str or catalog is None
                or agent not in catalog or catalog[agent] != context):
            raise PolicyError("unknown Agent or mismatched owning context")
    if type(source_evidence_verified) is not bool:
        raise PolicyError("invalid source-evidence verification flag")
    selection = selected["model_selection"]
    output = {
        "execution_ref": selected["execution_id"],
        "decision_revision": selection["revision"],
        "status": "not_applicable",
        "capability_tier": None,
        "reasoning_effort": None,
        "reason_codes": ["preserve_mode"],
        "policy_version": validated["policy_version"],
        "source_refs": [],
        "application_status": "not_attempted",
    }
    if selection["mode"] == "preserve":
        return output

    task_data = _task(task, context)
    has_sources = bool(task_data["evidence_refs"]) and source_evidence_verified
    risk = task_data["risk"]
    kind = task_data["kind"]
    review_risk = task_data["review_risk"]
    concerns = task_data["critical_concerns"]
    reasons = ["context_baseline"]
    insufficient = False
    result = deepcopy(validated["contexts"][context])

    # Only a caller-verified evidence record qualifies a task for reduction.
    safe_low = (
        has_sources and risk == "low"
        and task_data["verification"] == "concrete"
        and task_data["semantic_change"] is False
        and not concerns
        and review_risk not in {"R2", "R3"}
    )
    # Review needs an explicit R0/R1 classification even when the work
    # looks mechanical; Agent overrides cannot bypass that evidence gate.
    safe_agent_reduction = safe_low and (
        (context != "review" and kind == "mechanical")
        or (context == "review" and kind in {"mechanical", "review"}
            and review_risk in {"R0", "R1"})
    )
    agent_override = validated["agents"].get(agent) if agent is not None else None
    if agent_override is not None:
        agent_profile = agent_override["profile"]
        if _below(agent_profile, result) and not safe_agent_reduction:
            insufficient = True
            reasons.append("unsubstantiated_agent_downgrade")
        else:
            result = deepcopy(agent_profile)
            reasons.append("agent_override")

    if context == "review" and review_risk in {"R2", "R3"}:
        result = _max_profile(result, {"capability_tier": "advanced",
                                       "reasoning_effort": "high"})
        reasons.append("review_material_risk")
        if risk == "low":
            insufficient = True
            reasons.append("inconsistent_review_risk")

    # Critical concern/high risk is a conservative *floor*, even without
    # attested sources. Never downgrade a known materially risky task.
    if risk == "high" or concerns:
        result = _max_profile(result, {"capability_tier": "advanced",
                                       "reasoning_effort": "high"})
        reasons.append("material_risk_floor")
        if not has_sources:
            insufficient = True
            reasons.append("material_risk_evidence_unverified")
    elif risk == "medium":
        result = _max_profile(result, {"capability_tier": "balanced",
                                       "reasoning_effort": "medium"})
        reasons.append("moderate_risk_floor")

    if kind in {"architecture", "requirements_refinement", "analysis"}:
        if has_sources:
            result = _max_profile(result, {"capability_tier": "advanced",
                                           "reasoning_effort": "high"})
            reasons.append("substantive_reasoning")
        elif _below(result, {"capability_tier": "advanced",
                             "reasoning_effort": "high"}):
            insufficient = True
            reasons.append("unverified_reasoning_signal")

    if kind == "mechanical":
        if safe_low and context != "review":
            result = {"capability_tier": "economy", "reasoning_effort": "low"}
            reasons.append("verified_mechanical_low_risk")
        elif safe_low and context == "review" and review_risk in {"R0", "R1"}:
            result = {"capability_tier": "balanced", "reasoning_effort": "medium"}
            reasons.append("verified_low_risk_review")
        else:
            insufficient = True
            reasons.append("mechanical_downgrade_not_proven")

    if context == "review" and review_risk in {"R0", "R1"} and kind == "review":
        if safe_low:
            result = {"capability_tier": "balanced", "reasoning_effort": "medium"}
            reasons.append("verified_low_risk_review")
        else:
            reasons.append("review_downgrade_not_proven")

    # A cheap tier requires *positive* proof, not a low-risk label alone.
    # Git read-only routines are legitimate economical work if the checked
    # evidence also proves non-semantic behavior and concrete verification.
    safe_git_inspection = (
        context == "git" and safe_low and kind in {"routine", "git", "mechanical"}
    )
    if (_below(result, {"capability_tier": "balanced",
                        "reasoning_effort": "medium"})
            and not (safe_git_inspection
                     or (context != "review" and kind == "mechanical" and safe_low))):
        result = _max_profile(result, {"capability_tier": "balanced",
                                       "reasoning_effort": "medium"})
        insufficient = True
        reasons.append("economy_requires_verified_safe_task")

    # An inherently inexpensive Git baseline requires evidence of low risk.
    # "Unknown" never means a cheap/low-effort decision.
    if risk == "unknown" and _below(result, {
        "capability_tier": "balanced", "reasoning_effort": "medium",
    }):
        result = _max_profile(result, {"capability_tier": "balanced",
                                       "reasoning_effort": "medium"})
        insufficient = True
        reasons.append("unknown_risk_conservative_floor")

    # The high-risk floor must win over mechanical markers or R0/R1 claims.
    if risk == "high" or concerns or (context == "review"
                                      and review_risk in {"R2", "R3"}):
        result = _max_profile(result, {"capability_tier": "advanced",
                                       "reasoning_effort": "high"})

    output.update({
        "status": "insufficient_evidence" if insufficient else "recommended",
        "capability_tier": result["capability_tier"],
        "reasoning_effort": result["reasoning_effort"],
        "reason_codes": list(dict.fromkeys(reasons)),
        "source_refs": list(task_data["evidence_refs"]) if has_sources else [],
    })
    return output
