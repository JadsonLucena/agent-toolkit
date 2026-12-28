# Execution Preference — Conditional Host Lifecycle

Read the [canonical execution preference contract](../../contracts/execution-preference.md) for the operational decision first. This reference details authenticated state/persistence and revocation for hosts or tasks implementing, resuming or dispatching a choice; it does not add a second policy or authorization. No-op fallback creates no human choice, and never clears a prior revocation, reopens a closed execution, or authenticates an unrelated handoff.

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

## Reconciliation, changes and native dispatch

1. On resume, reconcile identity, workspace and trusted user-decision provenance
   before reuse. A session-derived execution additionally requires authenticated
   current session state matching its binding, mode and evidence at each future
   handoff, recommendation and native dispatch. A newer verified active revision
   for the same session/principal/workspace may rebind a derived execution,
   incrementing its execution revision; revoked, unavailable, conflicting or
   untrusted state prohibits reuse and native routing until freshly reconciled. When a native control is applicable, obtain a new explicit choice before affected specialist work; without one, only the canonical no-override fallback may continue after independent execution reconciliation.
   A child inheritance attempt without a verified parent must stop for
   identity/authority reconciliation, not ask for model consent. A genuine
   independent direct user-initiated Command, eligible Skill or Agent without
   a verified parent is a new root under the canonical contract. Use `begin`
   to resolve that root, including when no choice exists yet; persist a choice
   only with verified human or session provenance. A no-override fallback does
   not fabricate consent.
   Internal subordinate procedures never start a new root or synthesize a
   parent handoff.
   Never reopen a closed execution or use a session preference to bypass
   checkpoint/effect reconciliation. A missing execution choice requires reconciliation of execution/checkpoint
   identity, authority and effects; require fresh explicit consent before any
   applicable control is used, not a derived choice that resurrects old consent.
   When an active execution has never had a choice (verified absence, not merely
   a missing checkpoint), and a control becomes applicable, retain the same
   execution/workspace identity. After fresh explicit mode and human provenance,
   create the first choice at revision 1; persist/verify that bounded record
   before use under the existing host authority. For the reference reducer,
   use `begin` with that same identity, explicit mode and verified response,
   not `change(None, ...)` or mode-less session derivation. If a choice previously
   existed, reconcile its authoritative revision and use `change` for a still-active
   record; never reset a revoked/stale record or reopen a closed execution.
   If prior existence/status cannot be established, stop the affected routing
   decision pending reconciliation. This is host responsibility, not proof from
   reducer arguments or a checkpoint.
2. An explicit mode change creates a new execution revision applying only to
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
