"""Execution-scoped model choice: pure reference transitions, not host routing.

The caller authenticates human decisions and handoffs. This module cannot
intercept prompts, select LLMs, authenticate host events or grant permissions.
"""
from __future__ import annotations

import re
from copy import deepcopy

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}$")
_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:/#-]{0,255}$")
_MODES = frozenset({"automatic", "preserve"})
_APPLICATIONS = frozenset({"supported", "fallback", "unverified", "not-applicable"})
_FIELDS = frozenset({"execution_id", "workspace_ref", "model_selection"})
_SELECTION = frozenset({
    "mode", "decision_source", "decision_evidence_ref", "scope",
    "revision", "status", "host_application",
})


class ChoiceError(ValueError):
    """Malformed or untrusted execution preference."""


def _identity(execution_id: str, workspace_ref: str) -> None:
    if not isinstance(execution_id, str) or not _ID.fullmatch(execution_id):
        raise ChoiceError("invalid execution_id")
    if (not isinstance(workspace_ref, str) or not workspace_ref.strip()
            or len(workspace_ref) > 1024):
        raise ChoiceError("invalid workspace_ref")


def _decision_ref(evidence_ref: str) -> None:
    if not isinstance(evidence_ref, str) or not _REF.fullmatch(evidence_ref):
        raise ChoiceError("invalid decision_evidence_ref")


def validate_choice(choice: dict) -> dict:
    """Validate and copy a bounded handoff. Validation does NOT attest provenance."""
    if not isinstance(choice, dict) or set(choice) != _FIELDS:
        raise ChoiceError("unsupported execution choice fields")
    _identity(choice["execution_id"], choice["workspace_ref"])
    selected = choice["model_selection"]
    required = _SELECTION - {"host_application"}
    if (not isinstance(selected, dict) or not required.issubset(selected)
            or set(selected) - _SELECTION):
        raise ChoiceError("unsupported model_selection fields")
    if not isinstance(selected["mode"], str) or selected["mode"] not in _MODES:
        raise ChoiceError("unsupported selection mode")
    if selected["decision_source"] != "explicit_user_choice":
        raise ChoiceError("selection requires explicit user choice")
    _decision_ref(selected["decision_evidence_ref"])
    if selected["scope"] != "execution":
        raise ChoiceError("selection scope must be execution")
    if type(selected["revision"]) is not int or selected["revision"] < 1:
        raise ChoiceError("invalid selection revision")
    if not isinstance(selected["status"], str) or selected["status"] not in {"active", "closed"}:
        raise ChoiceError("invalid selection status")
    # Optional handoff metadata must not become a second model-choice gate.
    # Normalize it without mutating the caller's record.
    normalized = deepcopy(choice)
    selected = normalized["model_selection"]
    selected.setdefault("host_application",
                        "not-applicable" if selected["mode"] == "preserve" else "unverified")
    if (not isinstance(selected["host_application"], str)
            or selected["host_application"] not in _APPLICATIONS):
        raise ChoiceError("unsupported host_application")
    if selected["mode"] == "preserve" and selected["host_application"] != "not-applicable":
        raise ChoiceError("preserve must not apply host model overrides")
    if selected["mode"] == "automatic" and selected["host_application"] == "not-applicable":
        raise ChoiceError("automatic requires an explicit application status")
    return normalized


def _out(action: str, reason: str, choice: dict | None = None,
         native_auto_request: bool = False) -> dict:
    return {
        "action": action, "reason": reason,
        "choice": deepcopy(choice),
        # This asks a compatible caller to invoke its native selector.
        # It is NOT a model/effort override or evidence that execution happened.
        "native_auto_request": native_auto_request,
    }


def begin(execution_id: str, workspace_ref: str, *, mode: str | None = None,
          decision_evidence_ref: str | None = None,
          user_choice_verified: bool = False,
          native_auto_available: bool | None = None) -> dict:
    """Start a NEW root cycle. Missing choice must be presented, never defaulted."""
    _identity(execution_id, workspace_ref)
    if mode is None:
        return _out("ASK", "explicit_root_choice_required")
    if not isinstance(mode, str) or mode not in _MODES or type(user_choice_verified) is not bool:
        return _out("BLOCKED", "invalid_or_untrusted_user_choice")
    if not user_choice_verified:
        return _out("BLOCKED", "user_decision_not_verified")
    try:
        _decision_ref(decision_evidence_ref)
    except ChoiceError:
        return _out("BLOCKED", "missing_or_invalid_user_evidence")
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    if mode == "preserve":
        application = "not-applicable"
    elif native_auto_available is False:
        application = "fallback"
    else:
        # A capability advertisement is not an authenticated execution event.
        application = "unverified"
    choice = validate_choice({
        "execution_id": execution_id,
        "workspace_ref": workspace_ref,
        "model_selection": {
            "mode": mode,
            "decision_source": "explicit_user_choice",
            "decision_evidence_ref": decision_evidence_ref,
            "scope": "execution", "revision": 1,
            "status": "active", "host_application": application,
        },
    })
    if mode == "automatic" and native_auto_available is not True:
        return _out("FALLBACK", "native_automatic_not_verified", choice)
    return _out("REUSE", "explicit_choice_recorded", choice,
                native_auto_request=(mode == "automatic"))


def inherit(choice: dict | None, execution_id: str, workspace_ref: str, *,
            handoff_verified: bool = False) -> dict:
    """Propagate a parent choice without consulting the user again."""
    _identity(execution_id, workspace_ref)
    if choice is None:
        return _out("ASK", "missing_parent_choice")
    try:
        current = validate_choice(choice)
    except ChoiceError:
        return _out("BLOCKED", "invalid_parent_choice")
    if current["execution_id"] != execution_id or current["workspace_ref"] != workspace_ref:
        return _out("BLOCKED", "execution_or_workspace_mismatch")
    if current["model_selection"]["status"] != "active":
        return _out("BLOCKED", "execution_closed")
    if handoff_verified is not True:
        return _out("BLOCKED", "parent_handoff_not_verified")
    # Child does not invoke a new selector; selection is an execution preference.
    return _out("REUSE", "verified_child_inheritance", current)


def resume(choice: dict | None, execution_id: str, workspace_ref: str, *,
           checkpoint_reconciled: bool = False,
           user_provenance_verified: bool = False) -> dict:
    """Reuse only after separate checkpoint and human-origin reconciliation."""
    _identity(execution_id, workspace_ref)
    if checkpoint_reconciled is not True:
        return _out("BLOCKED", "checkpoint_reconciliation_required")
    if choice is None:
        return _out("ASK", "missing_selection")
    try:
        current = validate_choice(choice)
    except ChoiceError:
        return _out("ASK", "untrusted_persisted_selection")
    if current["execution_id"] != execution_id or current["workspace_ref"] != workspace_ref:
        return _out("BLOCKED", "execution_or_workspace_mismatch")
    if current["model_selection"]["status"] != "active":
        return _out("ASK", "closed_selection")
    if user_provenance_verified is not True:
        return _out("ASK", "decision_provenance_requires_verification")
    return _out("REUSE", "reconciled_execution_selection", current)


def change(choice: dict, execution_id: str, workspace_ref: str, *,
           mode: str, decision_evidence_ref: str,
           user_choice_verified: bool = False,
           handoff_verified: bool = False,
           native_auto_available: bool | None = None) -> dict:
    """A fresh explicit user decision revises only subsequent handoffs."""
    prior = inherit(choice, execution_id, workspace_ref,
                    handoff_verified=handoff_verified)
    if prior["action"] != "REUSE":
        return prior
    if not isinstance(mode, str) or mode not in _MODES or user_choice_verified is not True:
        return _out("BLOCKED", "invalid_or_untrusted_user_choice")
    try:
        _decision_ref(decision_evidence_ref)
    except ChoiceError:
        return _out("BLOCKED", "missing_or_invalid_user_evidence")
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    current = prior["choice"]
    detail = current["model_selection"]
    detail["mode"] = mode
    detail["decision_evidence_ref"] = decision_evidence_ref
    detail["revision"] += 1
    detail["host_application"] = (
        "not-applicable" if mode == "preserve"
        else ("unverified" if native_auto_available is True else "fallback")
    )
    current = validate_choice(current)
    if mode == "automatic" and native_auto_available is not True:
        return _out("FALLBACK", "native_automatic_not_verified", current)
    return _out("REUSE", "explicit_user_revision", current,
                native_auto_request=(mode == "automatic"))


def close(choice: dict, execution_id: str, workspace_ref: str, *,
          handoff_verified: bool = False) -> dict:
    """Close a logical cycle; a new root requires a new choice."""
    current = inherit(choice, execution_id, workspace_ref,
                      handoff_verified=handoff_verified)
    if current["action"] != "REUSE":
        return current
    selected = current["choice"]
    selected["model_selection"]["status"] = "closed"
    return _out("CLOSED", "execution_finished", selected)
