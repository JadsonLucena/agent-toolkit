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

1. At the **root of each new independent user-initiated execution**, ask once before substantive specialist action: **Automatic** (host-native model selection if genuinely supported) or **Preserve** (do not alter current model/effort settings). An explicit mode in the initiating request counts as the answer.
2. Missing or unanswered choice means no substantive specialist work and no silent default. This choice does not replace other authorization or plan-approval gates.
3. A verified child Agent, Command, Skill, test loop, review remediation or multi-PR handoff inherits the **same** execution ID, workspace, mode and revision, without another question. A direct Command without a verified parent handoff is a root even in the same conversation.
4. On resume, reconcile identity, workspace and trusted user-decision provenance before reuse. If missing, conflicting or stale, ask again before specialist work. Matching issue/PR IDs alone cannot establish continuity. Source/Git/external-effect gates apply separately.
5. An explicit user-requested mode change creates a new revision applying only to future handoffs. Closing/abandoning the execution closes the association; never persist an account- or project-wide default. Each new independent execution asks anew.

## Host behavior and boundaries

- `preserve` is a **no-op** for model/effort override; existing host, Agent, session and organization settings remain intact.
- `automatic` requests only an **available, evidenced native automatic selector**. If absent or unverified, leave the settings unchanged, disclose fallback/uncertainty once, and continue under existing authority without a second preference question. Round 1 has no model discovery, ranking, fixed model IDs, per-context effort or failure escalation.
- Host/organization policy prevails. The preference never grants plan approval, source edits, commits, PRs, Review PASS, new provider transmission, spending allowances or bypassed gates.
- The mutable execution preference stays **outside** the immutable approved `contracts/design-plan.md` digest. Changing preference alone does not change an approved technical plan.
- Optional Delivery checkpoints may retain only this bounded metadata, while source, Git and external-effect reconciliation stay mandatory. Old snapshots without this field remain valid but do not establish a selected mode.
- Structural CI and a pure-function test cannot prove host prompt interception or actual model use. Host tests must distinguish `observed`, `unverified` and `unsupported`.

## Optional Round 2 capability recommendation

When the human-selected mode is `automatic`, an authorized caller may
recalculate a **nonbinding** capability/effort recommendation per specialist
task using [reference capability profiles](../adapters/execution/README.md).
The recommendation is separate from this strict execution-choice record and
optional checkpoints: it does not change `revision`, prompt again, add a
model override or update the approved Design Plan. In `preserve`, no
recommendation is applicable. Host application remains unverified unless
observed independently.
