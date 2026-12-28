"""Synthetic execution records for adapter contract tests only.

These fixtures are not observations of a real LLM or independent Review.
"""
from copy import deepcopy

NATIVE_FLAGS = (
    "--risk-profile", "R1", "--risk-rationale", "Fixture: local value change",
    "--no-isolated-subagents", "--capability-evidence", "Fixture: no isolated Tasks",
)
RATIONALE_FLAGS = (
    "--risk-rationale", "Fixture: reviewed behavior and assertions",
    "--capability-evidence", "Fixture: declared test host capabilities",
)


def investigations(concerns, path):
    return [
        {"concern": concern, "scenario": "Fixture change and regression",
         "source_refs": [{"path": path, "location": "line 1"}],
         "expected_behavior": "Fixture value remains in accepted range",
         "observed_behavior": "Fixture source changes value from 1 to 2",
         "counterevidence": "Fixture compares changed assertion with source",
         "assessment": "supported", "limitations": []}
        for concern in concerns or ["scope"]
    ]


def native_record(plan):
    """Explicit simulated native evidence bound to a fixture plan."""
    proof = {key: deepcopy(plan[key]) for key in (
        "review_id", "risk_profile", "risk_rationale", "capabilities",
        "capability_evidence", "review_profile",
    )}
    proof["round_risk_profile"] = deepcopy(plan.get("round_risk_profile", plan["risk_profile"]))
    proof["round_concerns"] = deepcopy(plan.get("round_concerns", plan["n_justification"]["distinct_concerns"]))
    proof["round_risk_rationale"] = deepcopy(plan.get("round_risk_rationale", plan["risk_rationale"]))
    proof["cumulative_concerns"] = deepcopy(plan.get("cumulative_concerns", plan["n_justification"]["distinct_concerns"]))
    proof["review_round"] = deepcopy(plan.get("review_round", 1))
    proof.update(
        execution_mode="native-solo", team_members=[], raw_findings=[],
        findings=[], blocking_findings=[],
        coordination={"transport": "none", "real_peer_delivery_observed": False},
        n_justification={**deepcopy(plan["n_justification"]),
                         "omitted_roles": deepcopy(plan["omitted_roles"])},
        independent_verification={"mode": "not-required"},
        floor_activations=[],
        investigations=investigations(plan.get("cumulative_concerns", plan["n_justification"]["distinct_concerns"]),
                                      plan["changed_files"][0]),
        review_rationale="Synthetic complete fixture review",
    )
    if plan["risk_profile"] == "R3":
        proof["independent_verification"] = {
            "mode": "native-second-pass", "independent": False, "completed": True,
            "source_evidence": ["Fixture: independently re-read source and changed assertion"],
        }
    return proof


def unverified_later_round_record(changed_files, profile="advisory"):
    """Complete-looking R2 record attempting to skip the specialist floor."""
    from execution_evidence import CONCERN_ROLES

    return native_record({
        "review_id": "unverified-later-round", "review_profile": profile,
        "risk_profile": "R2", "risk_rationale": "Cumulative fixture risk",
        "capabilities": {"task_available": True, "isolated_tasks": True, "direct_peer_supported": False},
        "capability_evidence": "Fixture isolated Tasks available",
        "changed_files": changed_files, "review_round": 2,
        "round_risk_profile": "R0", "round_risk_rationale": "Claimed correction only",
        "round_concerns": [], "cumulative_concerns": [],
        "n_justification": {"distinct_concerns": [], "selected": 0, "minimum": 0, "maximum": 0},
        "omitted_roles": {role: "No declared concern" for role in CONCERN_ROLES.values()},
    })
