# Execution-Scoped Model Selection Preference

## Purpose and ownership

Represent one explicit human choice for a **logical execution**, independent of model/provider, Command, Agent, and immutable approved Design Plan. This contract carries the decision; the global invocation boundary in `ARCHITECTURE.md` governs when to ask. The host owns actual prompt presentation, execution identity, model selection and enforcement. Markdown instructions or persisted checkpoints cannot prove that the host applied a model setting.

## Choice and identity

Minimum handoff:
- `execution_id`: actual host invocation identity, or a generated unique identity bound to this root invocation. An issue, PR, conversation or branch ID alone is **not** an execution identity.
- `workspace_ref`: actual execution workspace/repository identity; never reuse across workspaces or principals.
- `model_selection.mode`: `automatic` or `preserve`; `decision_source`: `explicit_user_choice`; `decision_evidence_ref`: initiating user message or observed response to a host-visible question.
- `model_selection.scope`: `execution`; `revision`: positive integer starting at 1; `status`: `active` or `closed`.
- `model_selection.host_application`: optional `supported`, `fallback`, `unverified`, or `not-applicable`. This indicates selector availability only, **not** the actual model or effort.

Only the bounded decision record travels to descendants, not raw transcripts or hypothetical model IDs. The host must authenticate provenance before trusting a persisted selection; an optional adapter's `user_choice_verified` parameter is a caller assertion, **not** independent authentication.

## Root invocation, handoff and lifecycle

1. At the **root of each new independent user-initiated execution**, ask once before substantive specialist action: **Automatic** (allow task-appropriate model/effort requests through verified, documented host-native delegation controls, or use the host's native automatic selector when supported) or **Preserve** (do not alter current model/effort settings). An explicit mode in the initiating request counts as the answer.
2. Missing or unanswered choice means no substantive specialist work and no silent default. This choice does not replace other authorization or plan-approval gates.
3. A verified child Agent, Command, Skill, test loop, review remediation or multi-PR handoff inherits the **same** execution ID, workspace, mode and revision, without another question. A direct Command without a verified parent handoff is a root even in the same conversation.
4. On resume, reconcile identity, workspace and trusted user-decision provenance before reuse. If missing, conflicting or stale, ask again before specialist work. Matching issue/PR IDs alone cannot establish continuity. Source/Git/external-effect gates apply separately.
5. An explicit user-requested mode change creates a new revision applying only to future handoffs. Closing/abandoning the execution closes the association; never persist an account- or project-wide default. Each new independent execution asks anew.

## Host behavior and boundaries

- `preserve` is a **no-op** for model/effort override; existing host, Agent, session and organization settings remain intact.
- `automatic` permits the Toolkit to **request** task-appropriate model and reasoning effort through a **documented, supported and verified host-native delegation control**, when an eligible, permitted candidate is independently established. Alternatively, use a genuinely supported host-native automatic selector. This is **permission to request a configuration within existing host/provider/organization authorization**, not permission to change provider, increase spending allowances, edit global/project/user settings, create new operation authority or assert that a model actually executed. The choice record does not implement model discovery, ranking, per-context effort or failure escalation; these require separate mechanisms using verified native host interfaces.
- If native controls or eligibility cannot be verified, keep existing settings, disclose fallback/uncertainty once and continue only within the pre-existing authority and safety gates. `preserve` always remains a no-op.
- Host/organization policy prevails. The preference never grants plan approval, source edits, commits, PRs, Review PASS, new provider transmission, spending allowances or bypassed gates.
- The mutable execution preference stays **outside** the immutable approved `contracts/design-plan.md` digest. Changing preference alone does not change an approved technical plan.
- Optional Delivery checkpoints may retain only this bounded metadata, while source, Git and external-effect reconciliation stay mandatory. A checkpoint without a verified execution choice never authorizes model routing or suppresses the root consultation.
- Structural CI and a pure-function test cannot prove host prompt interception or actual model use. Host tests must distinguish `observed`, `unverified` and `unsupported`.

## Capability recommendations

When the human-selected mode is `automatic`, an authorized caller may
recalculate a **nonbinding** capability/effort recommendation per specialist
task using [reference capability profiles](../adapters/execution/README.md).
The recommendation is separate from this strict execution-choice record and
optional checkpoints: it does not change `revision`, prompt again, add a
model override or update the approved Design Plan. In `preserve`, no
recommendation is applicable. Host application remains unverified unless
observed independently.

## Native delegation

An explicit `automatic` choice permits requesting an eligible model and
effort for the task through documented, supported native host controls. The
originating human decision and same-execution handoff must have verified
provenance. A checkpoint or resolver output alone is not consent or evidence
of execution. See [Native-first model resolution](../adapters/execution/native-model-resolution.md).
`preserve` forbids a new override. No additional provider, source/Git/plan,
budget or operational authority is granted.
