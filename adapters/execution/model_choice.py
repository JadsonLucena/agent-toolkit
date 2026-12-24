"""Execution and session model preferences: pure reference transitions, not host routing.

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
    "revision", "status", "host_application", "session_binding",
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


def _validate_binding(binding):
    if type(binding) is not dict or set(binding) != {"session_ref", "principal_ref", "revision"}:
        raise ChoiceError("invalid session binding")
    _decision_ref(binding["session_ref"])
    _decision_ref(binding["principal_ref"])
    if type(binding["revision"]) is not int or binding["revision"] < 1:
        raise ChoiceError("invalid session revision")


def validate_session_preference(preference: dict) -> dict:
    """Validate shape only; a record is not proof of consent or current state."""
    if type(preference) is not dict or set(preference) != {
        "session_ref", "principal_ref", "workspace_ref", "mode", "scope",
        "decision_source", "decision_evidence_ref", "revision", "status",
    }:
        raise ChoiceError("invalid session preference fields")
    _validate_binding({k: preference[k] for k in ("session_ref", "principal_ref", "revision")})
    _identity("session", preference["workspace_ref"])
    if preference["scope"] != "session" or preference["decision_source"] != "explicit_user_choice":
        raise ChoiceError("session preference requires explicit session consent")
    _decision_ref(preference["decision_evidence_ref"])
    if type(preference["status"]) is not str or preference["status"] not in {"active", "revoked"}:
        raise ChoiceError("invalid session status")
    if preference["status"] == "active":
        if type(preference["mode"]) is not str or preference["mode"] not in _MODES:
            raise ChoiceError("invalid session mode")
    elif preference["mode"] is not None:
        raise ChoiceError("revoked preference must not retain a mode")
    return deepcopy(preference)


def _session_state(context, workspace_ref):
    """Caller authenticates current session identity, state and human provenance.

    Null preference means verified absence, not missing context. A flag alone
    cannot authenticate a host event or a user decision.
    """
    if type(context) is not dict or set(context) != {
        "session_ref", "principal_ref", "workspace_ref", "verified", "preference",
    } or context["verified"] is not True:
        raise ChoiceError("current session state not verified")
    _decision_ref(context["session_ref"])
    _decision_ref(context["principal_ref"])
    _identity("session", workspace_ref)
    if context["workspace_ref"] != workspace_ref:
        raise ChoiceError("session workspace mismatch")
    prior = context["preference"]
    if prior is not None:
        prior = validate_session_preference(prior)
        if any(prior[k] != context[k] for k in ("session_ref", "principal_ref", "workspace_ref")):
            raise ChoiceError("session preference identity mismatch")
    return prior


def set_session_preference(context, workspace_ref, *, mode, decision_evidence_ref,
                           user_choice_verified=False):
    """Propose a revision; caller commits atomically to verified host state."""
    prior = _session_state(context, workspace_ref)
    if user_choice_verified is not True or type(mode) is not str or mode not in _MODES:
        raise ChoiceError("explicit verified session choice required")
    _decision_ref(decision_evidence_ref)
    return validate_session_preference({
        "session_ref": context["session_ref"], "principal_ref": context["principal_ref"],
        "workspace_ref": workspace_ref, "mode": mode, "scope": "session",
        "decision_source": "explicit_user_choice", "decision_evidence_ref": decision_evidence_ref,
        "revision": 1 if prior is None else prior["revision"] + 1, "status": "active",
    })


def revoke_session_preference(context, workspace_ref, *, decision_evidence_ref,
                              user_choice_verified=False):
    """Propose a revocation tombstone; never reset the session revision."""
    prior = _session_state(context, workspace_ref)
    if user_choice_verified is not True or prior is None:
        raise ChoiceError("verified revocation of an existing preference required")
    _decision_ref(decision_evidence_ref)
    return validate_session_preference({
        **prior, "mode": None, "status": "revoked",
        "revision": prior["revision"] + 1, "decision_evidence_ref": decision_evidence_ref,
    })


def session_choice_current(choice, session_context=None):
    """Check a derived execution against authenticated current session state."""
    current = validate_choice(choice)
    selected = current["model_selection"]
    if selected["status"] != "active":
        return False
    if selected["decision_source"] == "explicit_user_choice":
        return True
    try:
        prior = _session_state(session_context, current["workspace_ref"])
    except ChoiceError:
        return False
    binding = selected["session_binding"]
    return (prior is not None and prior["status"] == "active"
            and all(prior[k] == binding[k] for k in binding)
            and prior["mode"] == selected["mode"]
            and prior["decision_evidence_ref"] == selected["decision_evidence_ref"])


def validate_choice(choice: dict) -> dict:
    """Validate and copy a bounded handoff. Validation does NOT attest provenance."""
    if not isinstance(choice, dict) or set(choice) != _FIELDS:
        raise ChoiceError("unsupported execution choice fields")
    _identity(choice["execution_id"], choice["workspace_ref"])
    selected = choice["model_selection"]
    required = _SELECTION - {"host_application", "session_binding"}
    if (not isinstance(selected, dict) or not required.issubset(selected)
            or set(selected) - _SELECTION):
        raise ChoiceError("unsupported model_selection fields")
    if not isinstance(selected["mode"], str) or selected["mode"] not in _MODES:
        raise ChoiceError("unsupported selection mode")
    if selected["decision_source"] == "verified_session_preference":
        _validate_binding(selected.get("session_binding"))
    elif selected["decision_source"] != "explicit_user_choice" or "session_binding" in selected:
        raise ChoiceError("selection requires explicit user choice or verified session preference")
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


def _missing_choice(reason, native_auto_available, *, session_scope_available=False):
    """No consent is synthesized when a verified applicable control is absent.

    Host verifies actual applicability; flags aren't authentication. FALLBACK
    without choice cannot be routed/persisted as consent.
    """
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    if native_auto_available is not True:
        return _out("FALLBACK", "native_control_not_verified_no_choice")
    result = _out("ASK", reason)
    result["available_scopes"] = ["execution", "session"] if session_scope_available else ["execution"]
    return result


def _new_choice(execution_id, workspace_ref, mode, evidence, native_auto_available,
                *, session=None, revision=1):
    application = ("not-applicable" if mode == "preserve" else
                   "unverified" if native_auto_available is True else "fallback")
    detail = {
        "mode": mode, "decision_source": "explicit_user_choice",
        "decision_evidence_ref": evidence, "scope": "execution",
        "revision": revision, "status": "active", "host_application": application,
    }
    if session is not None:
        detail["decision_source"] = "verified_session_preference"
        detail["session_binding"] = {
            k: session[k] for k in ("session_ref", "principal_ref", "revision")
        }
    choice = validate_choice({
        "execution_id": execution_id, "workspace_ref": workspace_ref,
        "model_selection": detail,
    })
    if mode == "automatic" and native_auto_available is not True:
        return _out("FALLBACK", "native_automatic_not_verified", choice)
    return _out("REUSE", "verified_session_preference" if session else "explicit_choice_recorded",
                choice, native_auto_request=(mode == "automatic"))


def begin(execution_id: str, workspace_ref: str, *, mode: str | None = None,
          decision_evidence_ref: str | None = None,
          user_choice_verified: bool = False,
          native_auto_available: bool | None = None,
          scope: str | None = None, session_context: dict | None = None,
          session_scope_available: bool = False) -> dict:
    """Resolve a new root, or record the first choice of a reconciled execution.

    For a new root, explicit choice wins, then verified live session state.
    For an existing no-choice execution when a control becomes applicable,
    the host must verify the same active execution/workspace, authority and
    absence of any earlier execution choice, then call begin with fresh explicit
    mode and verified human evidence. This creates revision 1, not a new
    execution or recovered consent. Never use begin to replace a stale, revoked,
    untrusted or closed existing choice: reconcile the authoritative record
    and use change for an active record, or stop if it cannot be reconciled.
    The reducer cannot authenticate or persist this history.

    For explicit session scope, caller first stores and re-reads the result
    of set_session_preference using its authenticated session surface and CAS.
    If this is not possible, consent is limited to this execution.
    """
    _identity(execution_id, workspace_ref)
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    if scope is not None and (type(scope) is not str or scope not in {"execution", "session"}):
        return _out("BLOCKED", "invalid_selection_scope")
    if type(session_scope_available) is not bool:
        return _out("BLOCKED", "invalid_session_capability")
    try:
        prior = _session_state(session_context, workspace_ref)
        can_offer_session = session_scope_available
    except ChoiceError:
        prior = None
        can_offer_session = False
    if mode is None:
        if scope is not None or decision_evidence_ref is not None:
            return _missing_choice("explicit_root_choice_required", native_auto_available,
                                   session_scope_available=can_offer_session)
        if prior is None or prior["status"] != "active":
            return _missing_choice("explicit_root_choice_required", native_auto_available,
                                   session_scope_available=can_offer_session)
        return _new_choice(execution_id, workspace_ref, prior["mode"],
                           prior["decision_evidence_ref"], native_auto_available, session=prior)
    if type(mode) is not str or mode not in _MODES or user_choice_verified is not True:
        return _out("BLOCKED", "invalid_or_untrusted_user_choice")
    try:
        _decision_ref(decision_evidence_ref)
    except ChoiceError:
        return _out("BLOCKED", "missing_or_invalid_user_evidence")
    if scope == "session":
        if (prior is not None and prior["status"] == "active"
                and prior["mode"] == mode and prior["decision_evidence_ref"] == decision_evidence_ref):
            return _new_choice(execution_id, workspace_ref, mode, decision_evidence_ref,
                               native_auto_available, session=prior)
        result = _new_choice(execution_id, workspace_ref, mode, decision_evidence_ref,
                             native_auto_available)
        result["session_scope_unavailable"] = True
        return result
    return _new_choice(execution_id, workspace_ref, mode, decision_evidence_ref,
                       native_auto_available)


def _active_handoff(choice, execution_id, workspace_ref, *, handoff_verified=False):
    """Propagate a parent choice without consulting the user again."""
    _identity(execution_id, workspace_ref)
    if handoff_verified is not True:
        return _out("BLOCKED", "parent_handoff_not_verified")
    if choice is None:
        return _out("BLOCKED", "missing_parent_choice")
    try:
        current = validate_choice(choice)
    except ChoiceError:
        return _out("BLOCKED", "invalid_parent_choice")
    if current["execution_id"] != execution_id or current["workspace_ref"] != workspace_ref:
        return _out("BLOCKED", "execution_or_workspace_mismatch")
    if current["model_selection"]["status"] != "active":
        return _out("BLOCKED", "execution_closed")
    return _out("REUSE", "verified_child_inheritance", current)


def inherit(choice: dict | None, execution_id: str, workspace_ref: str, *,
            handoff_verified: bool = False, session_context: dict | None = None,
            native_auto_available: bool | None = None) -> dict:
    _identity(execution_id, workspace_ref)
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    if choice is None and handoff_verified is True:
        return _missing_choice("missing_parent_choice", native_auto_available)
    result = _active_handoff(choice, execution_id, workspace_ref, handoff_verified=handoff_verified)
    if result["action"] == "REUSE" and not session_choice_current(result["choice"], session_context):
        return _missing_choice("session_preference_requires_reconciliation", native_auto_available)
    return result


def refresh_session_choice(choice, execution_id, workspace_ref, *, session_context,
                           handoff_verified=False, native_auto_available=None):
    """Rebind a derived execution to a newer verified active session revision."""
    result = _active_handoff(choice, execution_id, workspace_ref, handoff_verified=handoff_verified)
    if result["action"] != "REUSE":
        return result
    current = result["choice"]
    detail = current["model_selection"]
    binding = detail.get("session_binding")
    if binding is None:
        return _out("BLOCKED", "execution_choice_is_independent")
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    try:
        prior = _session_state(session_context, workspace_ref)
    except ChoiceError:
        return _missing_choice("session_preference_requires_reconciliation", native_auto_available)
    if (prior is None or prior["status"] != "active"
            or any(prior[k] != binding[k] for k in ("session_ref", "principal_ref"))
            or prior["revision"] <= binding["revision"]):
        return _missing_choice("session_preference_requires_reconciliation", native_auto_available)
    return _new_choice(execution_id, workspace_ref, prior["mode"],
                       prior["decision_evidence_ref"], native_auto_available,
                       session=prior, revision=detail["revision"] + 1)


def resume(choice: dict | None, execution_id: str, workspace_ref: str, *,
           checkpoint_reconciled: bool = False,
           user_provenance_verified: bool = False,
           session_context: dict | None = None,
           native_auto_available: bool | None = None) -> dict:
    """Reuse only after separate checkpoint and human-origin reconciliation."""
    _identity(execution_id, workspace_ref)
    if checkpoint_reconciled is not True:
        return _out("BLOCKED", "checkpoint_reconciliation_required")
    if native_auto_available is not None and type(native_auto_available) is not bool:
        return _out("BLOCKED", "invalid_host_capability")
    if choice is None:
        return _missing_choice("missing_selection", native_auto_available)
    try:
        current = validate_choice(choice)
    except ChoiceError:
        return _missing_choice("untrusted_persisted_selection", native_auto_available)
    if current["execution_id"] != execution_id or current["workspace_ref"] != workspace_ref:
        return _out("BLOCKED", "execution_or_workspace_mismatch")
    if current["model_selection"]["status"] != "active":
        return _out("BLOCKED", "closed_selection")
    if user_provenance_verified is not True:
        return _missing_choice("decision_provenance_requires_verification", native_auto_available)
    if not session_choice_current(current, session_context):
        return _missing_choice("session_preference_requires_reconciliation", native_auto_available)
    return _out("REUSE", "reconciled_execution_selection", current)


def change(choice: dict, execution_id: str, workspace_ref: str, *,
           mode: str, decision_evidence_ref: str,
           user_choice_verified: bool = False,
           handoff_verified: bool = False,
           native_auto_available: bool | None = None,
           scope: str | None = None, session_context: dict | None = None) -> dict:
    """Explicit fresh consent can replace even a stale derived active choice.

    A missing record is not an existing choice and cannot be changed: resolve
    the first choice with begin only after host reconciliation of verified absence.
    """
    prior = _active_handoff(choice, execution_id, workspace_ref,
                            handoff_verified=handoff_verified)
    if prior["action"] != "REUSE":
        return prior
    if mode is None:
        return _out("BLOCKED", "invalid_or_untrusted_user_choice")
    result = begin(execution_id, workspace_ref, mode=mode, scope=scope,
                   decision_evidence_ref=decision_evidence_ref,
                   user_choice_verified=user_choice_verified,
                   native_auto_available=native_auto_available, session_context=session_context)
    if result["choice"] is not None:
        result["choice"]["model_selection"]["revision"] = (
            prior["choice"]["model_selection"]["revision"] + 1)
        if result["reason"] == "explicit_choice_recorded":
            result["reason"] = "explicit_user_revision"
    return result


def close(choice: dict, execution_id: str, workspace_ref: str, *,
          handoff_verified: bool = False) -> dict:
    """Close a logical cycle without changing session state or granting routing."""
    current = _active_handoff(choice, execution_id, workspace_ref,
                      handoff_verified=handoff_verified)
    if current["action"] != "REUSE":
        return current
    selected = current["choice"]
    selected["model_selection"]["status"] = "closed"
    return _out("CLOSED", "execution_finished", selected)
