# Execution-scoped capability profiles

This optional stdlib-only reference adapter **recommends** a qualitative
capability tier and reasoning effort for a particular authorized task. It
does **not** select, invoke, discover, switch, or rank actual models. The
host remains the only authority on available models and effective settings.

- `model_choice.py`: root/user decision, verified session preference, inheritance and resume.
- `capability_profiles.json`: single reference table for all canonical
  engineering contexts, optional **sparse** Agent overrides and policy version.
- `capability_policy.py`: pure deterministic recommendation calculation.
  `load_reference_policy` and `discover_canonical_agents` are explicitly
  separate, read-only file-loading helpers.

## Semantics and precedence

`capability_tier = economy | balanced | advanced` describes desired
qualitative capability; `reasoning_effort = low | medium | high` is an
**independent, abstract preference**. Neither implies comparative empirical
performance or equivalent thinking-token budgets among models or hosts.

1. A **validated, active execution decision** gates every call.
   `preserve` returns `not_applicable` with no capability/effort override.
   `automatic` permits **recommendation only**.
2. Use the canonical context's baseline. Security starts at `advanced/high`
   for threat modeling and material protection analysis; the same evidence-based
   reduction guards apply. An optional Agent-specific entry may override the
   baseline **only** for a valid Agent in its owning context.
3. Evidenced material risk, critical concerns, or substantive reasoning may
   **raise** the minimum capability and effort; a textually small change is
   not necessarily low risk. Unknown risk is not interpreted as low risk.
4. Only explicit mechanical/non-semantic work with **low risk, checked evidence,
   concrete verification and no critical concerns** may be reduced to
   `economy/low`. R0/R1 Review may reduce only to `balanced/medium`, with
   the same safeguards. R2/R3 Review stays at least `advanced/high`.
   An override cannot bypass these guards.
5. The resolver returns `status`, `reason_codes`, `policy_version`,
   `source_refs` and `application_status: not_attempted`. Missing
   material evidence is reported as `insufficient_evidence` when the
   recommendation is not defensible; conservatively higher guidance may be
   returned but must never be described as executed.

The caller must verify any asserted task evidence against authorized sources
and set `source_evidence_verified=True` only after doing so. A flag or
evidence-reference string is **not** authentication by this adapter. Do not
invent evidence or construct a claim from a natural-language adjective alone.

## Example (read-only, no additional user question)

```python
from adapters.execution.capability_policy import (
    discover_canonical_agents, load_reference_policy, resolve_profile,
)

root = "/path/to/agent-toolkit"
catalog = discover_canonical_agents(root)
policy = load_reference_policy(root, catalog=catalog)

# choice is the verified current execution handoff, not a new prompt.
# session_context is independently reconciled current host state for a
# session-derived choice, or None for an independent execution-only choice.
recommendation = resolve_profile(
    choice, context="requirements",
    task={
        "kind": "requirements_refinement", "risk": "high",
        "evidence_refs": ["accepted-rule:renewal-7"],
    },
    policy=policy, agent="requirements-specifier",
    catalog=catalog, source_evidence_verified=True,
    session_context=session_context,
)
# Output is a recommendation, never a model/effort override.
```

A composite Command (or a directly invoked specialist) reuses its verified
current execution choice across stages while valid, and may **recalculate**
the recommended profile when the task changes. Reconcile changed or revoked
consent through the canonical contract before continuing. No Delivery
Coordinator, additional prompt for valid consent, new permission or change
to the immutable Design Plan is needed. The resolver does not change the
execution-choice schema or checkpoint persistence.

## Limits, verification and evolution

When adding or removing a canonical context, reconcile the explicit resolver
allowlist, all context profiles, policy version and tests with the actual
canonical artifact tree. Never silently infer a baseline for an unknown context.

- A passing unit test proves deterministic computation, **not** that a host
  displayed the user's choice or applied any concrete model/effort.
- Runtime catalog cases in `evals/execution/` are **unmeasured** until a
  supported host provides actual dispatch/model evidence. Unknown is not PASS.
- Review team size, selection R0–R3, isolated verification, the sole Review
  verdict, budgets and operation-specific Git/plan permissions are untouched.
- The optional [native resolver](native-model-resolution.md) validates
  caller-authenticated host snapshots and prepares conditional native Claude
  Code delegation parameters. It does not invoke a model or write settings.
  Actual host discovery/application, cost/latency optimization and escalation
  are not proved by this code; failure escalation is a separate mechanism.

Do not inject the whole policy into every Agent's instructions. Retrieve the
small applicable profile only when the authorized task needs a recommendation.

## Optional chat-session preference

The [canonical contract](../../contracts/execution-preference.md) defines the operational choice and scope; [conditional host lifecycle](preference-lifecycle.md) governs authenticated persistence and dispatch. With no verified applicable control and no valid choice, begin returns FALLBACK with choice=None and native_auto_request=False. This is not user consent. Session questions require verified authenticated state and observed persistence/revocation support; available_scopes on ASK reflects those caller-verified capabilities. For a newly applicable control, resolve fresh consent before issuing any request; never use a fallback as a record. The [lifecycle reference](preference-lifecycle.md#reconciliation-changes-and-native-dispatch) describes how to record the first explicit choice of a verified, already active no-choice execution using `begin` with the same identity, and when to retain the prior record and use `change` instead. The caller supplies authenticated `session_context` with
`session_ref`, `principal_ref`, `workspace_ref`, `verified` and current
`preference` (null only for verified absence). `set_session_preference` and
`revoke_session_preference` propose revisions; the host must commit them with
compare-and-set and re-read current state before passing it to `begin`, or
reconcile an authoritative complete ordered host decision stream as defined
by the contract. A pending failed update or revocation prevents reuse: mark
`session_context.verified` false until the latest decision is reconciled.
The reducer does not persist, authenticate or install hooks. If explicit
session scope cannot be retained, `begin` returns an execution-only choice
with `session_scope_unavailable: true`; report this once. For a derived choice,
pass current authenticated context to `inherit`, `resume`, `resolve_profile`,
`resolve_native_model` and native dispatch. For Claude dispatch, independently
retrieve the active `current_choice` and verify its provenance even for an
execution-only choice; do not reuse a cached selection as current evidence.
`refresh_session_choice` can
rebind a still-active execution to a newer active revision; `change` accepts
fresh explicit consent, including an execution-only override. Never treat an
old cached context as authoritative or replay a prior session record.
