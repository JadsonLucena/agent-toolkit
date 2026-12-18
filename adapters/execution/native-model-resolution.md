# Native-first model resolution

**Status:** reference resolver and native Claude Code request builder; live host
application **NOT_MEASURED**. Do not claim the selected model or effort ran.

The execution-choice contract owns the *single human choice* for a logical
execution; capability profiles own the *qualitative task recommendation*.
The native resolver validates a trusted, fresh, same-execution host snapshot
and proposes an eligible model/effort pair for an *existing authorized
subagent*. These are independent responsibilities. Failure escalation is
not implemented here.

## Native-First Integration

Only use host-defined and documented delegation/configuration controls.
Never work around host bugs by copying Agent definitions to
`.cursor/agents/`, `~/.cursor/agents/`, `.claude/agents/`, modifying plugin
manifests or user/project/global settings, intercepting undocumented UI,
invoking raw provider APIs or introducing a parallel orchestration service.
Support may arrive in a later host version; report it as unsupported until
a trusted isolated execution proves otherwise. Keep canonical Agent
frontmatters vendor-neutral. In particular, do **not** put model/effort
fields in `.cursor-plugin/plugin.json` or pin the canonical Agents.

## Contracts and trust

- `native_model_router.py`: strict, bounded `HostCapabilitySnapshot`
  with observed host/version/surface, execution/workspace identity,
  freshness timestamp, provenance and models eligible for delegation.
  Each candidate requires an independently attributed **evaluation** for
  its qualitative tier, source-backed effort support, availability,
  permission and feature compatibility. Names and price are **not**
  performance evidence. The resolver has no live model-discovery API.
- `native_claude.py`: conditional **pure request builder** for Claude Code's
  official `Agent` tool `subagent_type` (including host-qualified plugin
  identifiers), per-call `model` *alias*, and per-call `effort`, supported
  from v2.1.292. It does **not** spawn a
  session, set any environment variable or mutate existing settings.
  The host caller must actually invoke the native Agent tool and record
  trusted request/execution events.
- `native_model_router.record_host_request` consumes a separately verified
  *actual Agent tool call*, and `observe_host_result` consumes an
  attributable host execution trace. A Boolean provided by an untrusted
  model, an Agent self-report or our Python tests **cannot authenticate
  telemetry**. If either applied model or effort is unknown, do not
  mark `OBSERVED`. Mismatches are `CONFLICT`.

Do not store inventories by default or place raw private model catalogs,
tokens, credentials, transcripts or host telemetry in Git fixtures.
The caller owns authentication, workspace/session identity, freshness
policy, allowlist verification and existing operation permissions. The
resolver carries verified task-feature requirements into its selection;
the native builder rechecks those features and their evidence source against
the fresh host snapshot before preparing delegation. A qualified Agent
identifier must appear **exactly** in the host-discovered subagent allowlist.

## User choice and provenance

The `automatic` choice authorizes **requesting**, not enforcing, an
eligible task-specific model and effort through verified native host controls
without another model-choice question. The caller independently verifies the
human origin of the decision: `consent_provenance_verified` is a trusted
caller assertion, not authentication performed by the pure resolver.
Neither the choice revision nor a checkpoint proves provenance.
In `preserve`, no discovery or override is attempted.

Unknown task risk, `insufficient_evidence` recommendations, unverifiable
inventories, blocked provider changes, stale candidates and unavailable effort
do **not** permit an override. Existing host settings are retained.

## Host compatibility matrix (not integration claims)

| Host | Native surface to evaluate | Implemented support |
| --- | --- | --- |
| Claude Code | Non-fork `Agent` delegation, per-call model alias and effort | Conditional builder; no live host invocation |
| Codex | Native subagent configuration and reasoning effort | Not integrated; contract fixtures only |
| Gemini CLI | Native subagents and their model overrides | Not integrated; contract fixtures only |
| Cursor | Native Agent model metadata; plugin Agents may ignore it | Not integrated; no workaround |

Official documentation:
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/settings
- https://learn.chatgpt.com/docs/agent-configuration/subagents
- https://geminicli.com/docs/core/subagents/
- https://forum.cursor.com/t/marketplace-plugin-agents-not-using-model-frontmatter/168771/10

## Verification

CI: `python3 -m unittest tests.test_native_model_router -v` and full suite.
Structural catalog checks: `python3 scripts/requirements_evals.py --catalog
evals/execution/cases.json`. They do not establish live host dispatch.

Pilot requires disposable workspace, installed plugin SHA, Claude Code
version, trusted **actual** available-model snapshot and capability evidence,
real `Agent` invocation, matched execution/task/delegation IDs, actual model
and effort where observable, user-choice provenance and permissions/gates.
If not available, report `NOT_MEASURED`, retain Draft PR and never claim
automatic routing is operational.

For session-derived consent, the caller must re-read authenticated current
session state at recommendation, selection and actual dispatch; pass
`session_context` to the resolver and Claude request builder. A cached
selection is not permission to dispatch after revocation or revision change.
A `SELECTED` result carries its bounded `execution_choice`. Before preparing
Claude Agent parameters, supply `current_choice` from independent, authenticated
current execution state and `choice_provenance_verified=True` (both arguments
are required; the Boolean is a caller assertion, not authentication). Never use the cached selection itself as current evidence.
The builder checks matching identity, active automatic mode, provenance and
revision, even for execution-only choices. Session-derived choices also need
current `session_context`. The host must reconcile at actual invocation and
prevent a concurrent change between validation and dispatch; the builder does
not provide runtime atomicity.
