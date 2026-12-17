# Optional integrations

Agent Toolkit's canonical guidance does not require a particular model, provider, editor, or execution engine. Select the integration supported by your host. Follow its setup and capability limitations; registration is not proof of activation or enforcement.

## Plugin installation

- [Cursor plugin](../.cursor-plugin/README.md)
- [Claude-format plugin](../.claude-plugin/README.md)

## Runtime adapters

- [Context retrieval](../adapters/context/README.md)
- [Delivery and plan persistence](../adapters/delivery/README.md), including [host plan presentation](../adapters/delivery/README.md#host-plan-presentation)
- [GitHub publication safeguards](../adapters/github/README.md) — the toolkit pre-creation floor is stricter than the host default Draft workflow; [required status checks](https://docs.github.com/en/pull-requests/reference/status-checks) generally govern merging, not creation.
- [Review execution](../adapters/review/README.md)
- [OCR-assisted discovery](../adapters/ocr/README.md)
- [Agent team transport](../adapters/teams/README.md)
- [External security guidance](../adapters/security-audit/README.md)

See [routing evaluations](../evals/routing/README.md) for compatibility assessment and the distinction between structural registration and observed host behavior.

## Refactoring discovery

The Refactoring Engineer, assess-refactoring, apply-refactoring and refactor are registered through the existing manifest mechanisms. The Refactoring Rule is requestable where supported; hosts without automatic Rule discovery must load it through the applicable Skill or explicit knowledge reference. Verify actual host activation and scoped delegation; registration and native composition do not establish independent subagent execution.

## Security discovery

The Security Engineer, security-assessment command and three canonical Security Skills are exposed by the existing Cursor and Claude manifests. The Cursor Security Rule is requestable; hosts without rule discovery must load applicable canonical policy through explicit knowledge references or the selected skill. Codex and VS Code may use canonical files directly under their existing integration guidance. Verify actual discovery, selection, permissions and source-bound handoffs in each host; registration is not activation or independent Review execution. No Ops capability is registered.

## Command name migration

Use the new logical Command names below, with the host's namespace or invocation syntax when required. These are replacements, not additional registered aliases. Existing Agent, Skill, Rule and Contract identifiers and authorization boundaries remain unchanged. Update saved prompts and host configurations before using the renamed entry points.

| Previous Command | Current Command |
| --- | --- |
| `/deliver-change` | `/implement` |
| `/investigate-defect` | `/debug` |
| `/review-code` | `/code-review` |
| `/refactor-code` | `/refactor` |
| `/generate-tests` | `/write-tests` |
| `/design-solution` | `/design` |
| `/assess-security` | `/security-assessment` |
| `/specify-and-plan-change` | `/plan-change` |
| `/elicit-requirements` | `/gather-requirements` |
| `/specify-requirements` | `/define-requirements` |
| `/build-backlog` | `/create-backlog` |
| `/refine-backlog` | `/backlog-refinement` |
| `/create-pull-request` | `/create-pr` |
| `/prepare-pull-request` | `/prepare-pr` |
| `/plan-pull-requests` | `/plan-prs` |
| `/determine-semantic-version` | `/semver` |

`/implement TASK-123` defaults to `implemented` for a new explicit invocation without a different stage or read-only intent. An explicit target or unambiguous requested stage takes precedence; a genuine resumption may preserve its retained target. Scope, approved Design Plan and operation-specific authorization still apply; implementation does not imply remote publication. `/debug` is read-only, `/code-review` retains the existing review profiles and gate, and `/semver` recommends a version without releasing it.
