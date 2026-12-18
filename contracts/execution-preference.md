# Execution and Session Model Selection Preference

## Purpose and ownership

Represent an explicit human choice for a **logical execution**, optionally derived from a verified chat-session preference, independent of model/provider, Command, Agent, and immutable approved Design Plan. This contract carries the decision; the global invocation boundary in `ARCHITECTURE.md` governs when to ask. The host owns actual prompt presentation, execution identity, model selection and enforcement. Markdown instructions or persisted checkpoints cannot prove that the host applied a model setting.

## Choice and identity

Minimum handoff:
- `execution_id`: actual host invocation identity, or a generated unique identity bound to this root invocation. An issue, PR, conversation or branch ID alone is **not** an execution identity.
- `workspace_ref`: actual execution workspace/repository identity; never reuse across workspaces or principals.
- `model_selection.mode`: `automatic` or `preserve`; `decision_source`: `explicit_user_choice` or `verified_session_preference`; `decision_evidence_ref`: initiating user message or observed response to a host-visible question. A derived choice additionally carries `session_binding` (opaque `session_ref`, `principal_ref`, positive session `revision`); its evidence and mode must match the current authenticated session record.
- `model_selection.scope`: `execution`; `revision`: positive integer starting at 1; `status`: `active` or `closed`.
- `model_selection.host_application`: optional `supported`, `fallback`, `unverified`, or `not-applicable`. This indicates selector availability only, **not** the actual model or effort.

Only the bounded decision record travels to descendants, not raw transcripts or hypothetical model IDs. The host must authenticate provenance before trusting a persisted selection; an optional adapter's `user_choice_verified` parameter is a caller assertion, **not** independent authentication.

## Session preference and lifecycle

The optional session record is separate from the execution handoff: `session_ref`,
`principal_ref`, `workspace_ref`, `mode`, `scope: session`,
`decision_source: explicit_user_choice`, `decision_evidence_ref`, positive
`revision`, and `status: active | revoked` (revoked has null mode).
Use only authenticated host identities, namespaced to the actual host and chat.
Never use issue IDs, branch names, model memory, or generated identifiers as
proof of a session. A fork/new chat, workspace or principal mismatch cannot
inherit the preference. Use verified native session state and current human
provenance. Store only bounded metadata, not transcripts, secrets, or models.

The host owns authoritative state and authenticated read/write. For mutable
state, use atomic compare-and-set against the current revision (including
verified absence). Alternatively, a host-authenticated, complete ordered
stream of current-chat human decisions may be the authoritative append-only
source if the host can establish session/workspace/principal binding and
latest revision without ambiguity. Do not infer completeness from compacted
or copied conversation text. The pure reducer proposes transitions; only an
authoritative, reconciled record is eligible for reuse. Maintain a revocation tombstone until the session ends;
do not reset revisions or restore a stale record. Failed or conflicting
updates/revocations block reuse until authoritative state is reconciled; do
not continue using an older choice after an unresolved explicit change.
Never store a project-,
account-, or provider-wide default. On session end discard or invalidate the
preference. If current identity, persistence, or provenance is not verifiable,
do not reuse it. The current explicitly authorized execution may continue
with its independent choice; disclose the session-scope fallback once.

## Root invocation, handoff and lifecycle

1. At the **root of each new independent user-initiated execution**, resolve a
   fresh explicit choice first, then a current verified active session preference.
   Otherwise ask once before substantive specialist work, using the host's
   human-visible question surface when available (or a concise chat question):
   - Automatic — this execution only
   - Automatic — entire chat session
   - Preserve current settings — this execution only
   - Preserve current settings — entire chat session

   Automatic permits task-appropriate model/effort requests through verified,
   documented host-native delegation controls or the native automatic selector.
   Preserve means a no-op against the settings currently in effect, not a
   frozen model. No option is preauthorized. An explicit mode in the initiating
   request without scope counts as execution-only; ambiguous mode or persistence
   intent requires clarification. An explicit session choice sets the session
   record before deriving the new execution. If storage/identity is unavailable,
   use that explicit choice for this execution only and disclose the limitation.
2. Missing or unanswered choice and no verified active session preference means
   no substantive specialist work and no silent default. This choice does not
   replace other authorization or plan-approval gates.
3. A verified child Agent, Command, Skill, test loop, review remediation or
   multi-PR handoff inherits the **same** execution ID, workspace, mode and
   revision, without another question while valid. A direct Command without a
   verified parent is a new root even in the same conversation; derive a fresh
   execution ID and revision 1 from the session when applicable.
4. On resume, reconcile identity, workspace and trusted user-decision provenance
   before reuse. A session-derived execution additionally requires authenticated
   current session state matching its binding, mode and evidence at each future
   handoff, recommendation and native dispatch. A newer verified active revision
   for the same session/principal/workspace may rebind a derived execution,
   incrementing its execution revision; revoked, unavailable, conflicting or
   untrusted state requires a new explicit choice before affected specialist work.
   Never reopen a closed execution or use a session preference to bypass
   checkpoint/effect reconciliation. A missing execution record still requires
   reconciliation of the execution and a fresh explicit execution choice.
5. An explicit mode change creates a new execution revision applying only to
   future handoffs. A one-execution override leaves session state untouched.
   An explicit session update or revocation (including "ask every time") creates
   a new session revision; invalidate old derived handoffs and cached routing
   requests before their next use, even in concurrent executions. Independent
   execution choices are unaffected. Process explicit changes before reuse;
   never retroactively alter observed calls. Before a native model/effort request,
   reconcile the independently authenticated current execution choice (identity,
   workspace, active status, mode, provenance and revision) against the cached
   selection, and current session state if derived. A missing, changed or closed
   execution choice blocks dispatch even if session preference has not changed.
   The host owns ordering/atomicity at actual invocation; preparing parameters
   is not a grant to dispatch later. Closing/abandoning an execution
   closes only its association, not the session. No new Command is required.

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
