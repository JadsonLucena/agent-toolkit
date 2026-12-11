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

## Consent and contract revision

**Semantic contract version: v2 (Round 3 extension).** The user continues to
answer once per independent execution. Version information is provenance
metadata on the **routing attempt**, not an additional field in the strict
Round 1 choice or approved Design Plan digest. Host implementations must not
treat a Boolean `verified` supplied by an untrusted model as authenticated
consent. A resumed v1 execution remains valid but cannot silently acquire the
broader v2 routing permission.

## Host behavior and boundaries

- `preserve` is a **no-op** for model/effort override; existing host, Agent, session and organization settings remain intact.
- `automatic` (contract semantics **v2**) permits the Toolkit to **request** task-appropriate model and reasoning effort through a **documented, supported and verified host-native delegation control**, when an eligible, permitted candidate is independently established. Alternatively, use a genuinely supported host-native automatic selector. This is **permission to request a configuration within existing host/provider/organization authorization**, not permission to change provider, increase spending allowances, edit global/project/user settings, create new operation authority or assert that a model actually executed. Round 1 itself still provides no model discovery, ranking, per-context effort or failure escalation; later rounds may implement these only through native host interfaces.
- **Compatibility/provenance:** retain the existing strict `automatic | preserve` choice schema and decision revision (which records a *user choice*, not this contract version). A selection originally captured under v1/unknown semantics does **not** retroactively authorize per-task explicit model/effort overrides. Such routing requires separately verified proof that the user's choice was informed by semantics v2; absent proof, limit the inherited cycle to v1 native-auto behavior or preserve existing settings **without a new per-stage prompt**. A new root choice is presented with v2 wording. Do not fabricate consent from a checkpoint or inferred timestamp.
- If native controls or eligibility cannot be verified, keep existing settings, disclose fallback/uncertainty once and continue only within the pre-existing authority and safety gates. `preserve` always remains a no-op.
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

## Optional Round 3 native delegation

For consent confirmed under **v2** semantics, a task-appropriate model and
effort may be **requested** using the host's documented native delegation
interface. See [Native-First model resolution](../adapters/execution/native-model-resolution.md).
This is not a provider migration or new source/Git/plan authority. The
Round 1 preference record remains unchanged and one-time across descendants;
the caller must independently verify that the original human choice covered
v2. Unknown/v1 consent allows only v1 native-auto behavior (or no override),
never a silent explicit model or effort selection. A model selected in a
pure resolver is **not** evidence that the host executed it.
