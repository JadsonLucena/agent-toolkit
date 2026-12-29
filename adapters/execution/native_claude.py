"""Claude Code native Agent tool parameter builder (no invocation).

Official: https://code.claude.com/docs/en/sub-agents
Per-invocation `effort` requires Claude Code v2.1.292+.
The model parameter takes a *model alias*, not a full ID or `inherit`.
"""
from __future__ import annotations

import re

from adapters.execution.native_model_router import RoutingError, validate_snapshot
from adapters.execution.model_choice import ChoiceError, session_choice_current, validate_choice

_VERSION = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+][\w.-]+)?$")
_AGENT = re.compile(r"^[a-z][a-z0-9-]{0,63}(?::[a-z][a-z0-9-]{0,63})*$")
_MODEL_ALIAS = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
_FEATURE = _MODEL_ALIAS


def _valid_agent_name(value):
    # Plugin Agent identifiers can be qualified (including nested paths);
    # model aliases remain a separate, unqualified host value.
    return type(value) is str and len(value) <= 256 and _AGENT.fullmatch(value) is not None
_MIN_EFFORT_VERSION = (2, 1, 292)


def prepare_native_agent_request(selection, *, agent_name, allowed_subagents,
                                 current_snapshot, now, max_age_seconds,
                                 current_choice: dict, choice_provenance_verified: bool,
                                 snapshot_provenance_verified=False, session_context=None):
    """Build only the official Agent call fragment, never a hosted tool call.

    `allowed_subagents` must come from verified host discovery, not
    self-reported Agent definitions or the EngCraft repository alone.
    The caller supplies the independently authenticated latest execution choice,
    current session state if derived, and actual prompt/description. The caller
    must reconcile again at actual invocation; this builder cannot enforce host
    atomicity or authenticate its inputs. No extra model-choice question occurs.
    """
    if type(selection) is not dict or selection.get("state") != "SELECTED":
        raise RoutingError("native request requires a qualified selection")
    # Retrieve current choice independently of the cached selection.
    if choice_provenance_verified is not True:
        raise RoutingError("verified current execution choice required before dispatch")
    try:
        current = validate_choice(current_choice)
        original = validate_choice(selection.get("execution_choice"))
    except ChoiceError as exc:
        raise RoutingError("invalid execution choice at dispatch") from exc
    detail = current["model_selection"]
    original_detail = original["model_selection"]
    # Host application metadata is observational, not the user's decision.
    decision_fields = set(detail) - {"host_application"}
    if (detail["mode"] != "automatic" or detail["status"] != "active"
            or current["execution_id"] != selection.get("execution_id")
            or current["workspace_ref"] != selection.get("workspace_ref")
            or detail["revision"] != selection.get("decision_revision")
            or original["execution_id"] != current["execution_id"]
            or original["workspace_ref"] != current["workspace_ref"]
            or decision_fields != set(original_detail) - {"host_application"}
            or any(detail[k] != original_detail[k] for k in decision_fields)
            or not session_choice_current(current, session_context)):
        raise RoutingError("execution choice requires reconciliation before dispatch")
    if selection.get("host") != "claude-code":
        raise RoutingError("not a Claude Code selection")
    if (not _valid_agent_name(agent_name)
            or type(allowed_subagents) not in (list, tuple)
            or any(not _valid_agent_name(x) for x in allowed_subagents)
            or agent_name not in allowed_subagents):
        raise RoutingError("subagent is not verified available in this host")
    # Reconcile host inventory again at the native invocation boundary.
    # A previous SELECTED decision cannot survive permission/model drift.
    required_features = selection.get("required_features")
    if (type(required_features) is not list or len(required_features) > 24
            or any(type(f) is not str or not _FEATURE.fullmatch(f)
                   for f in required_features)
            or len(set(required_features)) != len(required_features)):
        raise RoutingError("selected task features are missing or invalid")
    if (snapshot_provenance_verified is not True or type(now) is not int
            or type(max_age_seconds) is not int or max_age_seconds <= 0):
        raise RoutingError("trusted fresh host snapshot is required before delegation")
    fresh = validate_snapshot(current_snapshot)
    if (fresh["source_kind"] != "host_observed"
            or fresh["host"] != "claude-code"
            or fresh["execution_id"] != selection["execution_id"]
            or fresh["workspace_ref"] != selection.get("workspace_ref")
            or fresh["snapshot_ref"] != selection["snapshot_ref"]
            or fresh["host_version"] != selection["host_version"]
            or now < fresh["captured_at"]
            or now - fresh["captured_at"] > max_age_seconds):
        raise RoutingError("host capability snapshot changed or expired")
    controls = fresh["controls"]
    if not (controls["per_invocation"] and controls["model_override"]
            and controls["effort_override"]):
        raise RoutingError("native delegation control unavailable at dispatch")
    match_model = [m for m in fresh["models"] if (
        m["model_id"] == selection["model_id"] and
        m["delegate_alias"] == selection["delegate_alias"] and
        m["provider"] == selection["current_provider"] and
        m["permitted"] is True and m["available"] is True and
        m["tier_basis"] == "evaluation" and
        m["capability_tier"] == selection["capability_tier"] and
        m["tier_source_ref"] in selection["provenance_refs"] and
        m["effort_source_ref"] in selection["provenance_refs"] and
        m["capability_source_ref"] in selection["provenance_refs"] and
        set(required_features).issubset(m["features"]) and
        selection["reasoning_effort"] in m["supported_efforts"]
    )]
    if len(match_model) != 1:
        raise RoutingError("selected model no longer verified eligible")

    version = selection.get("host_version")
    match = _VERSION.fullmatch(version) if type(version) is str else None
    if match is None:
        raise RoutingError("unknown Claude Code version")
    if tuple(int(x) for x in match.groups()) < _MIN_EFFORT_VERSION:
        raise RoutingError("per-call effort is not documented for this host version")
    alias, effort = selection.get("delegate_alias"), selection.get("reasoning_effort")
    if (type(alias) is not str or not _MODEL_ALIAS.fullmatch(alias)
            or effort not in ("low", "medium", "high")):
        raise RoutingError("invalid documented native delegation parameters")
    return {
        "state": "PREPARED",
        "tool": "Agent",
        "arguments": {"subagent_type": agent_name, "model": alias, "effort": effort},
        "execution_id": selection["execution_id"],
        "decision_revision": selection["decision_revision"],
        "task_ref": selection["task_ref"],
        "snapshot_ref": selection["snapshot_ref"],
        "application_status": "not_attempted",
        "limitations": [
            "requires authorized caller and actual host Agent tool invocation",
            "host and organization policy, including environment effort, may override",
        ],
    }
