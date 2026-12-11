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
  official `Agent` tool `subagent_type`, per-call `model` *alias*, and
  per-call `effort`, supported from v2.1.292. It does **not** spawn a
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
policy, allowlist verification and existing operation permissions.

## Consent semantics

The `automatic` choice acquired under **v2** contract language allows
the Toolkit to **request**, not enforce, a task-appropriate configuration
using native supported delegation controls without another model-choice
question. Existing v1/unknown selections are still valid for the original
native-auto behavior, but do **not** authorize new per-task overrides.
The `consent_semantics_version` sent to this resolver is a separately
verified provenance claim; it is not inferred from the choice's `revision`
or a checkpoint. `preserve` makes no request or discovery at all.

Unknown task risk, `insufficient_evidence` recommendations, unverifiable
inventories, missing model eligibility, blocked provider changes, stale
candidates and unavailable effort **do not** permit an override. Existing
host settings are retained. No new user prompt per context or subagent.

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
