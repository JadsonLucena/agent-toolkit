# Automated Code Transformation — Conditional Transformation Reference

Use only for material repeated or structural transformations where native or automated tooling may improve precision, cost or repeatability. The Refactoring Rule owns transformation integrity; the outer implement-slice Skill and Implementation Rule control authorization, integrated verification and completion; Design owns material technical decisions, Testing owns test quality, Git owns atomicity and Review owns the verdict. A codemod is a mechanism, not a change classification: behavior-preserving refactoring, migrations and authorized behavioral changes retain their respective obligations.

## Select a mechanism

Consume the material strategy from Design and existing approved plan. Inspect project-native capabilities first (IDE/LSP rename, compiler, lint fixes, formatter, structural search, official migration recipes); compare direct editing, existing or custom automation, and a hybrid. Prefer the smallest reliable mechanism; do not install a tool just to perform a trivial edit. Reuse a compatible transformation when its identity, configuration and effects are verified. If the chosen approach is unavailable, use an authorized alternative preserving the approved obligations or return material technical drift to Design. No tool, language, plugin, runtime or invocation is mandatory.

Text matching identifies characters; structural matching identifies syntax; symbol/type resolution distinguishes bindings, aliases, shadowing and overloads. A syntax tree alone cannot prove identity or behavioral equivalence. Use dependency, type or data/control-flow analysis when needed; dynamic dispatch, reflection, generated code and external consumers may prevent complete static discovery.

## Discover and define the transformation

1. Inspect actual source, relevant consumers, repository conventions and baseline; enumerate the applicable search scope, exclusions, source revision, discovery method and its limits. Group actual recurring patterns and preserve representative positive and counterexamples; inspect variation (imports, aliases, scope, types, syntax, dynamic references) at the level needed to establish eligibility.
2. Record material matching identity, preconditions, intended postconditions, invariants, exclusions, verification and recovery using the existing Design Evidence, approved execution plan and execution records. Separate observed facts, unresolved eligibility, and authorized behavior changes. A sample guides implementation; it does not establish complete discovery.
3. Use the smallest sufficient matcher. Literal changes can be appropriate when identity is unambiguous; use structural or semantic tooling when textual matching could alter comments, unrelated symbols or different meanings. Leave ambiguous cases untouched and investigate or route unsupported semantic decisions to Requirements; do not guess.

## Validate and compose

Use the [Testing Rule](../../../../testing/rules/testing.md) section Automated Code Transformation Tests for transformation fixtures and product regression evidence. A new transformation algorithm can be test-driven as its own behavior within an approved intention; the product refactor starts with an observable passing characterization baseline where feasible. For an existing tool, validate version, inputs, supported syntax and actual relevant results; do not manufacture RED. Inspect a representative dry run or equivalent safe trial before broad writes when material and feasible.

Prefer focused transformations with clear responsibilities. For a sequence such as remove an authorized obsolete flag, simplify the unreachable branch, clean imports and remove proven unused functions, establish dependencies, order, overlapping matches and pre/postconditions. Later operations may invalidate earlier matching assumptions. Test each component as appropriate and the combined output against the product obligations. Do not remove a public, reflected or framework-invoked function on local name counts alone. A sequence of transforms is not a sequence of commits: apply Git's existing separation test to independently verifiable, reversible intentions.

## Execute within the approved boundary

Before creating/editing any helper, fixture or product code, apply the existing approved pre-edit plan and intention gates. Verify actual tool availability, inputs, versions and write scope. Use existing Implementation safety and effect permissions: third-party scripts, plugins and recipes are executable code, not trusted instructions. Assess provenance, integrity, dependencies, credentials, network and filesystem exposure; do not run unapproved downloads, services or broad writes. Use an authorized isolated copy/worktree or fixture when a dry run is unavailable and risk warrants it; preserve unrelated workspace changes.

Apply the validated mechanism incrementally within the current intention; inspect actual diff, check affected contracts and reconcile after each material transformation. Use Debugging for unexplained failures under the existing diagnosis procedure. Stop for a violated invariant, unapproved scope, uncertain partial writes or missing critical evidence; reconcile actual effects before retrying. Do not erase unrelated changes to recover. An unavailable specialized tool is not itself a failure when an adequate alternative exists.

## Reconcile coverage and evidence

For material scope, retain a recoverable inventory or equivalent evidence bound to the source and transformation identity. Associate each material structural opportunity with its initial problem, expected benefit and applicable verification, and evaluate the actual result against it; do not mistake transformation count for structural value. Use stable candidate references, reconcile changed locations to original candidates, and classify known occurrences as transformed, already compliant, not applicable (with rationale), ambiguous, failed, or not inspected. These are descriptive dispositions, not a required schema. Distinguish initial discovery limits, processing, verification, and behavioral coverage. Rescan relevant residuals and reconcile actual writes against the approved intention; unknown files, parse errors, dynamic consumers and unresolved matches remain explicit limitations. Do not count inapplicable occurrences as successful transformations.

Use incremental retrieval or checkpoints when the host has real resource bounds; do not truncate material candidates or infer total coverage from samples or successful processing alone. Resume only against a reconciled baseline and previously observed effects. Supply relevant commands, actual outputs, tool/version, diff or candidate references, verified guarantees and residual gaps through `contracts/refactoring-evidence.md` and existing execution/test evidence; link rather than duplicate test records. An unresolved material obligation prevents completion; a nonmaterial exclusion may be documented with rationale. Git and Review consume the existing handoffs and retain their own decisions.

## Tool examples (not installation instructions)

| Capability | Examples |
| --- | --- |
| Native semantic rename/refactor | IDE, language server (LSP), compiler |
| JavaScript/TypeScript | jscodeshift, ts-morph |
| Java/JVM | JavaParser, OpenRewrite recipes |
| Python | LibCST |
| PHP | Rector |
| .NET | Roslyn |
| Structural search/rewrites | ast-grep, Comby |
| Mechanical cleanup | Project-native linter/formatter |

Capabilities depend on actual versions and configuration. Prefer a vendor-provided migration recipe or project tool when it fits; otherwise weigh custom implementation and maintenance against direct edits. No tool output replaces behavioral verification.

Source: Juntao Qiu, [Refactoring with Codemods to Automate API Changes](https://martinfowler.com/articles/codemods-api-refactoring.html).
