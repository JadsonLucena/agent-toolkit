"""Claude Code native Agent tool parameter builder (no invocation).

Official: https://code.claude.com/docs/en/sub-agents
Per-invocation `effort` requires Claude Code v2.1.292+.
The model parameter takes a *model alias*, not a full ID or `inherit`.
"""
from __future__ import annotations

import re

from adapters.execution.native_model_router import RoutingError

_VERSION = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+][\w.-]+)?$")
_AGENT = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
_MIN_EFFORT_VERSION = (2, 1, 292)


def prepare_native_agent_request(selection, *, agent_name, allowed_subagents):
    """Build only the official Agent call fragment, never a hosted tool call.

    `allowed_subagents` must come from verified host discovery, not
    self-reported Agent definitions or the Toolkit repository alone.
    The authorized caller supplies actual prompt/description and invokes
    the host-native Agent tool. No extra model-choice question occurs.
    """
    if type(selection) is not dict or selection.get("state") != "SELECTED":
        raise RoutingError("native request requires a qualified selection")
    if selection.get("host") != "claude-code":
        raise RoutingError("not a Claude Code selection")
    if (type(agent_name) is not str or not _AGENT.fullmatch(agent_name)
            or type(allowed_subagents) not in (list, tuple)
            or any(type(x) is not str or not _AGENT.fullmatch(x)
                   for x in allowed_subagents)
            or agent_name not in allowed_subagents):
        raise RoutingError("subagent is not verified available in this host")
    version = selection.get("host_version")
    match = _VERSION.fullmatch(version) if type(version) is str else None
    if match is None:
        raise RoutingError("unknown Claude Code version")
    if tuple(int(x) for x in match.groups()) < _MIN_EFFORT_VERSION:
        raise RoutingError("per-call effort is not documented for this host version")
    alias, effort = selection.get("delegate_alias"), selection.get("reasoning_effort")
    if (type(alias) is not str or not _AGENT.fullmatch(alias)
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
