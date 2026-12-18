"""Native-first, deterministic model resolution.

Consumes separately established execution consent, capability recommendation
and a trusted *host* snapshot. Pure functions: no host calls, files, network,
model invocation, credentials or persistent host configuration. Caller remains
responsible for validating source provenance and actual tool-event identity.
"""
from __future__ import annotations

import re
from copy import deepcopy

from adapters.execution.model_choice import ChoiceError, session_choice_current, validate_choice

_TIERS = ("economy", "balanced", "advanced")
_EFFORTS = ("low", "medium", "high")
_HOSTS = frozenset({"claude-code", "codex", "gemini-cli", "cursor"})
_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/#-]{0,255}$")
_ALIAS = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
_ALLOWED = frozenset({"host_observed", "trusted_fixture"})
_CONTROLS = frozenset({
    "per_invocation", "model_override", "effort_override",
    "model_observable", "effort_observable", "source_ref",
})
_SNAPSHOT = frozenset({
    "schema_version", "host", "host_version", "surface",
    "execution_id", "workspace_ref", "snapshot_ref", "captured_at",
    "source_kind", "source_ref", "controls", "models",
})
_MODEL = frozenset({
    "model_id", "delegate_alias", "provider", "capability_tier",
    "tier_basis", "tier_source_ref", "supported_efforts",
    "effort_source_ref", "available", "permitted", "features",
    "capability_source_ref",
})
_RECOMMENDATION = frozenset({
    "execution_ref", "decision_revision", "status", "capability_tier",
    "reasoning_effort", "reason_codes", "policy_version", "source_refs",
    "application_status",
})


class RoutingError(ValueError):
    """Invalid trusted data or missing required authority."""


def _reference(value, label):
    if type(value) is not str or not _REF.fullmatch(value):
        raise RoutingError(f"invalid {label}")
    return value


def _boolean(value, label):
    if type(value) is not bool:
        raise RoutingError(f"{label} must be boolean")
    return value


def _result(state, reason, choice, recommendation=None, snapshot=None, **extra):
    selected = choice["model_selection"]
    data = {
        "state": state, "reason_codes": [reason],
        "execution_id": choice["execution_id"],
        "decision_revision": selected["revision"],
        "policy_version": recommendation.get("policy_version") if recommendation else None,
        "snapshot_ref": snapshot.get("snapshot_ref") if snapshot else None,
        "application_status": "not_attempted",
        "model_id": None, "delegate_alias": None,
        "reasoning_effort": None,
    }
    if "session_binding" in selected:
        data["session_choice"] = deepcopy(choice)
    data.update(extra)
    return data


def validate_snapshot(snapshot):
    """Normalize bounded inventory; structural validation is not authentication."""
    if type(snapshot) is not dict or set(snapshot) != _SNAPSHOT:
        raise RoutingError("invalid host snapshot shape")
    if type(snapshot["schema_version"]) is not int or snapshot["schema_version"] != 1:
        raise RoutingError("unknown snapshot schema")
    if type(snapshot["host"]) is not str or snapshot["host"] not in _HOSTS:
        raise RoutingError("unknown host")
    _reference(snapshot["host_version"], "host version")
    if snapshot["surface"] != "agent-tool":
        raise RoutingError("unsupported native delegation surface")
    for field in ("execution_id", "snapshot_ref", "source_ref"):
        _reference(snapshot[field], field)
    if (type(snapshot["workspace_ref"]) is not str or not
            snapshot["workspace_ref"].strip() or len(snapshot["workspace_ref"]) > 1024):
        raise RoutingError("invalid workspace")
    if type(snapshot["captured_at"]) is not int or snapshot["captured_at"] < 0:
        raise RoutingError("invalid freshness timestamp")
    if type(snapshot["source_kind"]) is not str or snapshot["source_kind"] not in _ALLOWED:
        raise RoutingError("unsupported inventory source")
    controls = snapshot["controls"]
    if type(controls) is not dict or set(controls) != _CONTROLS:
        raise RoutingError("invalid host control declaration")
    for flag in _CONTROLS - {"source_ref"}:
        _boolean(controls[flag], flag)
    _reference(controls["source_ref"], "control evidence")
    models = snapshot["models"]
    if type(models) is not list or len(models) > 64:
        raise RoutingError("invalid bounded model inventory")
    known_ids, normalized = set(), []
    for raw in models:
        if type(raw) is not dict or set(raw) != _MODEL:
            raise RoutingError("invalid model capability entry")
        mid = _reference(raw["model_id"], "model identifier")
        if mid in known_ids:
            raise RoutingError("duplicate model identifier")
        known_ids.add(mid)
        alias = raw["delegate_alias"]
        if type(alias) is not str or not _ALIAS.fullmatch(alias):
            raise RoutingError("invalid native model alias")
        _reference(raw["provider"], "provider")
        if type(raw["capability_tier"]) is not str or raw["capability_tier"] not in _TIERS:
            raise RoutingError("invalid model capability tier")
        if type(raw["tier_basis"]) is not str or raw["tier_basis"] not in ("evaluation", "unknown"):
            raise RoutingError("unsupported tier evidence kind")
        for field in ("tier_source_ref", "effort_source_ref", "capability_source_ref"):
            if raw[field] is not None:
                _reference(raw[field], field)
        if raw["tier_basis"] == "evaluation" and not raw["tier_source_ref"]:
            raise RoutingError("evaluated tier requires attributed evidence")
        efforts = raw["supported_efforts"]
        if (type(efforts) is not list or len(efforts) > len(_EFFORTS)
                or any(type(x) is not str or x not in _EFFORTS for x in efforts)
                or len(set(efforts)) != len(efforts)):
            raise RoutingError("invalid effort capabilities")
        for flag in ("available", "permitted"):
            if raw[flag] is not None:
                _boolean(raw[flag], flag)
        features = raw["features"]
        if (type(features) is not list or len(features) > 24
                or any(type(x) is not str or not _ALIAS.fullmatch(x) for x in features)
                or len(set(features)) != len(features)):
            raise RoutingError("invalid model features")
        normalized.append(deepcopy(raw))
    return deepcopy(snapshot)


def resolve_native_model(choice, recommendation, snapshot=None, *,
                         task_ref, host, workspace_ref, current_provider,
                         required_features=(), now, max_age_seconds,
                         consent_provenance_verified=False,
                         snapshot_provenance_verified=False, session_context=None):
    """Select only if ALL verified boundaries agree; no host tool is called.

    Caller must authenticate source of choice and snapshot, not merely set flags.
    The caller authenticates the originating human decision independently.
    """
    try:
        selected = validate_choice(choice)
    except (ChoiceError, TypeError) as exc:
        raise RoutingError("invalid or untrusted execution choice") from exc
    if selected["model_selection"]["status"] != "active":
        raise RoutingError("closed execution")
    _reference(task_ref, "task reference")
    _reference(current_provider, "current provider")
    if type(host) is not str or host not in _HOSTS:
        raise RoutingError("unsupported host")
    if workspace_ref != selected["workspace_ref"]:
        raise RoutingError("execution workspace mismatch")
    if (type(now) is not int or now < 0 or type(max_age_seconds) is not int
            or max_age_seconds <= 0):
        raise RoutingError("invalid freshness bound")
    if (type(required_features) not in (tuple, list)
            or any(type(f) is not str or not _ALIAS.fullmatch(f)
                   for f in required_features)):
        raise RoutingError("invalid requested features")
    if not session_choice_current(selected, session_context):
        raise RoutingError("session preference requires reconciliation")
    if selected["model_selection"]["mode"] == "preserve":
        return _result("NO_OVERRIDE", "explicit_preserve", selected)
    if consent_provenance_verified is not True:
        return _result("FALLBACK", "unverified_user_choice_provenance", selected)
    if (type(recommendation) is not dict or set(recommendation) != _RECOMMENDATION):
        raise RoutingError("malformed capability recommendation")
    if (recommendation["execution_ref"] != selected["execution_id"]
            or recommendation["decision_revision"] != selected["model_selection"]["revision"]):
        raise RoutingError("stale or cross-execution recommendation")
    _reference(recommendation["policy_version"], "policy version")
    if recommendation["application_status"] != "not_attempted":
        raise RoutingError("already applied or fabricated recommendation state")
    if recommendation["status"] != "recommended":
        return _result("FALLBACK", "task_profile_not_verified",
                       selected, recommendation)
    tier = recommendation["capability_tier"]
    effort = recommendation["reasoning_effort"]
    if (type(tier) is not str or tier not in _TIERS
            or type(effort) is not str or effort not in _EFFORTS):
        raise RoutingError("invalid recommended capability or effort")
    if snapshot is None:
        return _result("UNSUPPORTED", "no_host_capability_snapshot",
                       selected, recommendation)
    observed = validate_snapshot(snapshot)
    if (observed["host"] != host or observed["execution_id"] != selected["execution_id"]
            or observed["workspace_ref"] != workspace_ref):
        raise RoutingError("cross-host, cross-workspace or cross-execution snapshot")
    if now < observed["captured_at"] or now - observed["captured_at"] > max_age_seconds:
        return _result("FALLBACK", "stale_host_snapshot",
                       selected, recommendation, observed)
    if (snapshot_provenance_verified is not True
            or observed["source_kind"] != "host_observed"):
        return _result("UNVERIFIED", "host_inventory_provenance_missing",
                       selected, recommendation, observed)
    control = observed["controls"]
    if not (control["per_invocation"] and control["model_override"]
            and control["effort_override"]):
        return _result("UNSUPPORTED", "native_per_task_control_missing",
                       selected, recommendation, observed)
    candidates = []
    for model in observed["models"]:
        if model["available"] is not True or model["permitted"] is not True:
            continue
        if model["provider"] != current_provider:
            continue
        if (model["tier_basis"] != "evaluation"
                or model["tier_source_ref"] is None
                or model["capability_source_ref"] is None
                or model["effort_source_ref"] is None):
            continue
        if _TIERS.index(model["capability_tier"]) < _TIERS.index(tier):
            continue
        if effort not in model["supported_efforts"]:
            continue
        if not set(required_features).issubset(model["features"]):
            continue
        candidates.append(model)
    if not candidates:
        return _result("FALLBACK", "no_proven_eligible_model",
                       selected, recommendation, observed)
    chosen = min(candidates, key=lambda m: (
        _TIERS.index(m["capability_tier"]) - _TIERS.index(tier),
        m["model_id"],
    ))
    return _result(
        "SELECTED", "eligible_native_candidate",
        selected, recommendation, observed,
        host=host, host_version=observed["host_version"],
        workspace_ref=selected["workspace_ref"],
        task_ref=task_ref, current_provider=current_provider,
        model_id=chosen["model_id"], delegate_alias=chosen["delegate_alias"],
        reasoning_effort=effort, capability_tier=chosen["capability_tier"],
        required_features=sorted(set(required_features)),
        provenance_refs=[observed["source_ref"], control["source_ref"],
                         chosen["tier_source_ref"], chosen["effort_source_ref"],
                         chosen["capability_source_ref"]],
    )


def record_host_request(selection, *, event, event_provenance_verified=False):
    """Record observed *native tool call*; never infer execution from selection."""
    if type(selection) is not dict or selection.get("state") != "SELECTED":
        raise RoutingError("must have selected native candidate")
    if type(event) is not dict or set(event) != {
        "host", "execution_id", "task_ref", "delegation_ref",
        "model_alias", "effort", "event_kind", "evidence_ref",
    }:
        raise RoutingError("invalid host request event")
    for key in ("execution_id", "task_ref", "delegation_ref", "evidence_ref"):
        _reference(event[key], key)
    if (event_provenance_verified is not True or event["event_kind"] != "native_agent_tool_call"
            or event["host"] != selection["host"]
            or event["execution_id"] != selection["execution_id"]
            or event["task_ref"] != selection["task_ref"]
            or event["model_alias"] != selection["delegate_alias"]
            or event["effort"] != selection["reasoning_effort"]):
        raise RoutingError("unverified or mismatched native delegation event")
    recorded = deepcopy(selection)
    recorded.update({
        "state": "REQUESTED", "application_status": "requested_not_observed",
        "delegation_ref": event["delegation_ref"],
        "request_evidence_ref": event["evidence_ref"],
    })
    return recorded


def observe_host_result(request, *, event, event_provenance_verified=False):
    """Attest model+effort only using a same-delegation trusted host trace.

    An event object or asserted flag cannot independently authenticate the host.
    The caller must verify source authenticity and appropriate session access.
    """
    if type(request) is not dict or request.get("state") != "REQUESTED":
        raise RoutingError("no matching native request to observe")
    if type(event) is not dict or set(event) != {
        "host", "execution_id", "task_ref", "delegation_ref",
        "observed_model_alias", "observed_effort", "event_kind",
        "evidence_ref",
    }:
        raise RoutingError("invalid host execution event")
    for key in ("execution_id", "task_ref", "delegation_ref", "evidence_ref"):
        _reference(event[key], key)
    if (event_provenance_verified is not True
            or event["host"] != request["host"]
            or event["execution_id"] != request["execution_id"]
            or event["task_ref"] != request["task_ref"]
            or event["delegation_ref"] != request["delegation_ref"]
            or event["event_kind"] != "native_agent_execution"):
        raise RoutingError("unauthenticated or cross-task execution trace")
    updated = deepcopy(request)
    model = event["observed_model_alias"]
    effort = event["observed_effort"]
    if model is not None and (type(model) is not str or not _ALIAS.fullmatch(model)):
        raise RoutingError("invalid observed model alias")
    if effort is not None and (type(effort) is not str or effort not in _EFFORTS):
        raise RoutingError("invalid observed effort")
    if ((model is not None and model != request["delegate_alias"])
            or (effort is not None and effort != request["reasoning_effort"])):
        state, reason = "CONFLICT", "host_configuration_mismatch"
    elif model is None or effort is None:
        state, reason = "UNVERIFIED", "partial_execution_telemetry"
    else:
        state, reason = "OBSERVED", "host_model_and_effort_observed"
    updated.update({
        "state": state, "application_status": state.lower(),
        "reason_codes": [reason], "observed_model_alias": model,
        "observed_effort": effort, "observation_ref": event["evidence_ref"],
    })
    return updated
