# Optional durable Delivery checkpoints

This optional SQLite adapter stores **bounded execution metadata**, not
repository policy, chat transcripts, approved Requirements, or source code.
The native context adapter is the dependency for verifying stored source
hashes on save and on resume. The database is **not** a memory database,
source of truth for authorization, or a substitute for real Git/external
state inspection.

Requirements: Python stdlib sqlite3 with SQLite available; a caller-created
private (0700) local directory; explicit absolute database path.
Do not put the DB in the source tree or on a shared network filesystem.
The adapter does not install SQLite or create the parent directory.

## API

- Construct a source-linked pack with
  adapters.context.native.prepare_context(repo, sources, critical).
- Build bounded checkpoint metadata using snapshot_from_pack(pack,
  execution_id, context_id, stage, target_stage, ...). Only a supported
  [Delivery target](../../contexts/delivery/commands/implement.md#inputs)
  can be saved or restored. The latest target is `pr-created`. The observed
  stage remains descriptive metadata, never a request to continue.
- Save with an expected generation (new execution uses zero). Generation
  mismatches fail rather than overwriting concurrent or newer state.
- Before attempting an external effect, record_effect(..., status="planned")
  with a stable execution-scoped effect ID. After observing the actual result,
  record "confirmed" with a checked evidence reference, or "unknown".
- Resume using resume(execution_id, repo). It verifies recorded file hashes
  and Git HEAD; critical source drift and outstanding external effects block.
  Even inspect-only is **not authorization to execute**.

### Optional execution model choice

A checkpoint may include `execution_preference` using the bounded
[execution preference contract](../../contracts/execution-preference.md).
It must bind to the same execution ID and normalized repository workspace.
A checkpoint without this field cannot authorize routing: resolve applicable native control; ask only when applicable and no valid fresh choice, otherwise keep settings without invented consent. Checkpoint data alone does **not** authenticate the user's choice or current session state: resume reports `model_selection_reuse` as `requires-verified-provenance` for an active record, `closed-execution-no-reuse` for a closed record (never reopen or request a new choice for that execution), or `resolve-applicable-control-no-consent` for an absent record (reconcile identity/history and applicable control first). These are inspection guidance, not an authorization or capability attestation; an inspectable checkpoint is not permission to resume a closed execution.
The host must reconcile the decision evidence and existing source, Git, plan,
authority and external-effect gates before continuing. This does not change
the SQLite schema or alter an approved Design Plan digest.

No integration automatically calls external APIs, mutates the Git tree,
publishes branches/PRs or replays effects. This adapter is a reference
persistence component, not an executable Delivery Coordinator or native Agent
Loop. The host owns invocation, interruption, actual tool permissions and
technical execution limits; the canonical Delivery workflow owns stage
completion. A saved checkpoint does not prove that a stopped specialist
completed its work or that an in-flight operation was canceled. See the
[Agent Loop execution model](../../ARCHITECTURE.md#agent-loop-execution-model).

Example CLI (metadata file must come from approved host state):

```sh
python3 -m adapters.delivery.checkpoints --db "$HOME/.local/state/agent-toolkit/checkpoints.sqlite3" \
  save --snapshot /secure/path/checkpoint.json --expected-generation 0

python3 -m adapters.delivery.checkpoints --db "$HOME/.local/state/agent-toolkit/checkpoints.sqlite3" \
  effect --execution-id execution-1 --effect-id effect-1 \
  --operation create-payment-intent --status planned

python3 -m adapters.delivery.checkpoints --db "$HOME/.local/state/agent-toolkit/checkpoints.sqlite3" \
  resume --execution-id execution-1 --repo /path/to/git-worktree
```

The state directory must already exist, be private and be backed by a
local filesystem. Keep it outside tracked repositories. The DB is created
as owner-only (0600); SQLite WAL files follow the DB's local access rules.

## Failure and authority semantics

- Missing sqlite3: only checkpoint persistence is unavailable. Native
  context selection and all canonical Markdown procedures remain usable.
- Missing or stale source: never silently trust the saved stage.
- Changed HEAD with unchanged selected files: require source/dependency
  reconciliation rather than assuming unchanged behavior.
- Planned or unknown effect: block automatic replay. Journal status does
  not prove whether the external operation occurred; independently inspect
  the real provider and use its idempotency/reconciliation mechanisms.
- A confirmed journal entry stores an evidence *reference*, not external
  proof. A host must verify that evidence remains valid at resumption.
- Saved authorization_ref is historical context, never a new permission.
- Checkpoint writes are a local operational side effect and require the
  host/user's explicit persistence permission. No automatic capture.
- Store only references and hashes; do not copy secrets, raw prompts or
  production payloads into SQLite. Protect backups and retention.

This module intentionally does **not** create an FTS index, install
ai-memory, infer outcomes, or auto-run specialist stages.

## Optional Design Plan persistence

`plans.py` provides a separate private SQLite plan store (do not reuse the
checkpoint database: its schema is deliberately strict). Supply a caller-owned
private directory outside all source repositories and use the adapter's JSON
encoding of the portable plan contract. Propose freezes a version; load verifies
its digest; record_decision requires an external verifier of the exact user
event, version/digest and prior presentation; require_approved rechecks that
authority and the current version. Observations are separate ordered records.
A host must supply authentic approval and observation verifiers and reconcile
actual source and Git state. A callback that blindly returns true is not a
trusted verifier. No tool interception, independent attestation or host
integration is claimed by this storage API. Native hosts may use another
durable store with equivalent semantics.

## Host plan presentation

The portable [Design Plan Contract](../../contracts/design-plan.md#host-plan-presentation-and-approval) owns the presentation obligation and discovery order. The private SQLite/JSON plan record is not a human-visible approval surface. Prefer the current session's native tools and loaded host instructions; these optional documentation adapters are fallback discovery references, not mandatory runtimes or universal formats:

- [Cursor](../cursor/plan-presentation.md)
- [Claude Code](../claude-code/plan-presentation.md)
- [VS Code with Copilot](../vscode/plan-presentation.md)

Hosts not listed here may expose a native plan surface; discover it using the same contract. If none is available, use one accessible full Markdown artifact and explicit version/digest approval. Do not infer approval from an artifact write or claim host enforcement from these documents.

## Optional host conformance gate

`plan_guard.py` provides PlanGate for trusted hosts that can authenticate user
approval and observations and control actual repository mutations. Call start
before the first edit, authorize_edit before each write, authorize_commit after
staging/checks and immediately before the actual commit, then confirm_commit
against real Git parent and patch. For planned PRs, authorize_pr reconciles the
actual local range and planned head/base; the host must verify remote refs and
conditions and retain the existing Review/check floor. Confirm actual remote
identity via confirm_pr. Keep exclusive control between check and effect,
including staging, permissions and store access; reconcile uncertain effects
instead of replaying. Semantic hunk classification, source freshness and
operation authority must come from trusted host evidence, not a self-issued
boolean from an untrusted agent. This module cannot intercept a raw terminal
or editor; no supported host integration is claimed solely from these APIs.

For a planned PR, start on its approved head branch. Independent PRs start from
the approved repository baseline on their own base; subsequent intentions in a
PR extend that PR's verified tip. A stacked PR starts from the completed,
verified tip of its declared base PR. Unexpected base advancement or checkout
requires reconciliation (and a new approved plan if material); local-only work
retains the repository-wide chain. The host still authenticates workspace and
remote evidence.

### JSON structural minimums (schema 1, initial unreleased adapter)

The portable contract remains representation-neutral. This optional encoding
requires change_definition: objective, in_scope, out_of_scope, acceptance,
source_refs (or an empty list with source_limitations); solution_design:
constraints plus decision_refs or no_new_design_reason; execution_planning:
strategy and existing intention/PR fields; quality_planning: verification and
definition_of_done; operational_safety: considerations or not_applicable;
governance: authority, change_control, provenance and limitations. Use strings
and lists of strings as appropriate, with nonempty material obligations and
explicit rationale for nonapplicability. Additional material fields remain
allowed. These checks do not prove source authority, technical adequacy,
semantic completeness or actual approval; the composing capability and host
retain those responsibilities. Early pre-release sparse fixtures must be
reproposed with these fields, not silently rewritten as approved versions.

### Reconciliation after plan revision

The approved new version may declare `execution_planning.carried_intentions`
entries with intention_ref, source_version, source_digest, source_evidence_ref
and commit_sha. Refer to the original authenticated commit event, not an
intermediate carry-forward event. Keep unchanged intentions and the applicable
original PR/chain baseline. Call reconcile_completed in dependency/commit order
on the appropriate checked-out branch, before new edits in that repository.
The host authenticates the reconciliation and revalidates current requirements,
verification obligations and operation authority; the guard checks the exact
original intention, authenticated original commit event and actual Git ancestry
and parent chain. No synthetic start or commit is created in the new version.
Rewrites, changed intentions or a different chain need explicit separate
reconciliation outside this conservative adapter; never relabel old work as new.

The guard also verifies completion of declared PR dependency intentions, the
original base identity against the approved baseline or verified stacked tip,
and the local head/base refs before PR authorization. Conditional retargeting
requires explicitly frozen base refs and conditions; the host must authenticate
the actual remote ref/SHA and prove the condition, and the guard checks the
resulting exact commit range. Publication/merge state and remote authority
remain host responsibilities. Local ancestry checks do not prove them.

### Verified no-change outcomes

The optional commit-backed PlanGate recognizes completed predecessors through verified commit/carry-forward events. It does not currently record a whole-intention no-op as a completed predecessor. Report a verified standalone no-change outcome through the canonical Design Plan execution-evidence policy without inventing a commit or guard event. For remaining dependent work or PR coverage, reconcile actual prerequisites and obtain a revised approved plan where needed before using this guard again. A no-op in REFACTOR does not erase legitimate RED/GREEN or other authorized net changes. Never treat adapter limitations as permission to bypass the guard.

Session preferences are not stored by Delivery checkpoints. A derived execution
handoff retains only its session binding; authenticate the current host session,
principal, workspace, active revision and evidence independently on resume.
Checkpoint status alone never authorizes reuse. Reconcile the execution and
external effects first; a session preference cannot replace that reconciliation.
