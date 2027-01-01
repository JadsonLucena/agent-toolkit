# Contributing to EngCraft

Thank you for helping improve EngCraft. Contributions should make software engineering guidance clearer, more reliable, more composable, or more efficient without weakening its guarantees.

## Discuss a change

For a defect, describe the affected capability, the expected and observed behavior, the EngCraft revision, and a minimal reproduction when possible. For a proposal, explain the problem, its impact, the intended outcome, and relevant alternatives. Do not include credentials or confidential repository content.

Prefer discussing significant architectural or behavioral changes in the issue tracker. Small editorial corrections need no separate discussion unless they change meaning or ownership. This does not replace plan approval.

## Set up the repository

Clone or fork the repository. Use Git and Python 3. Optional adapters document their own prerequisites in their respective guides. From the repository root, run:

```sh
python3 scripts/engcraft_lint.py
python3 -m unittest discover -s tests -v
```

Consult the [validation workflow](.github/workflows/engcraft-validation.yml) for the complete CI check set. Install the optional tools needed for the checks you intend to exercise, and record any unavailable prerequisite or skipped test.

## Prepare the change

When changing who can decide or when a workflow pauses, use [progressive autonomy](ARCHITECTURE.md#progressive-autonomy). Show a case that should proceed and a similar case that needs intervention.

Read the [architecture](ARCHITECTURE.md) when changing artifact ownership, composition, dependencies, or format. Inspect the affected canonical sources and their consumers rather than loading the entire repository.

Preserve the existing responsibility boundaries, stable capability names, portable contracts, and vendor-neutral core. Follow the repository's documented Git, design, implementation, and review policies for the operations you perform. Before implementation, obtain the applicable plan approval; do not infer authority to perform remote effects from authority to edit.

Prefer a small, independently verifiable change. Put the fix in its canonical owner, update affected references and manifests, and add a regression test when the behavior is testable. Keep third-party resources and provider-specific integrations in their owning locations; respect their licenses and provenance.

For evaluation changes, use the [evaluation methodology](evals/README.md). Keep catalog validity, observed host behavior, and runtime enforcement distinct.

## Author canonical artifacts

Use the [responsibility model](ARCHITECTURE.md#responsibility-model) and update the [artifact inventory](docs/artifact-inventory.md) with affected references, manifests, and regression fixtures atomically. Keep supporting references under the owning Skill and preserve required source-loading paths. Update affected links; do not retain obsolete paths or historical compatibility notes as active guidance.

### Naming

* Context names are stable engineering nouns: `requirements`, `design`, `debugging`, `implementation`, `refactoring`, `delivery`, `testing`, `review`, `git`.
* Rule filenames name the governed concern.
* Skill directories name the reusable capability.
* Command names use a clear verb-object engineering intent and should remain understandable when surfaced outside their physical context. The context namespace may remove redundancy only when the remaining name stays unambiguous.
* Agent filenames name the specialist role.
* Contract filenames name the semantic handoff, not a workflow.

For an authorized cross-context Skill execution edge, declare the exact callee in `## Composes`, with trigger, inherited authority, evidence and return owner; use the narrowly validated edges documented in Architecture. Knowledge-only references are not execution dependencies. Do not evade the internal `Uses` boundary or introduce recursive lifecycle calls.

### Discovery and routing metadata

Metadata is a **discovery hint**, not a policy, procedure, permission grant, or runtime execution guarantee. Author the smallest unambiguous public identity and **front-load the matching task and trigger**, since hosts may expose only metadata or truncate descriptions.

- **Skill:** `name` matches its directory and identifies one reusable operation; `description` states what it does, when it should activate, and a non-applicable adjacent task when ambiguity exists. Use explicit domain-qualified names when a generic term such as `validation` would collide in a shared catalog.
- **Agent:** `name` matches the specialist filename; `description` identifies the delegated investigation or authority, the trigger, and its boundary with the lead or neighboring specialists. Never imply independent spawning solely because the file was registered.
- **Command:** `name` matches the command filename; `description` identifies the explicit operation, required target, and meaningful authorization boundary. The existing `## Intent`, `## Invocation`, and `## Boundary` sections remain authoritative. Frontmatter must not confer additional permission.
- **Rule:** `description` states the applicability condition and governed invariant, including exclusions such as Gitflow-only rules. Preserve the requestable Rule metadata required by the [optional integration](.cursor-plugin/README.md); registration is not proof of contextual loading.
- **Contract:** is selected by a canonical reference or handoff obligation; it does not acquire an Agent/Skill routing description.

Stable names must be unique within their public capability kind. Renames update every reference, manifest, ownership entry and regression fixture atomically. Avoid keyword stuffing, unverifiable claims (for example \"guarantees correctness\"), duplicated normative instructions, and generic descriptions that fit unrelated tasks. The linter requires nonempty descriptions and checks the official Skill limits. Description length and vagueness otherwise require editorial assessment, not a minimum or universal maximum. Preserve accurate triggers and exclusions; do not pad descriptions solely to reach a target.

Host-specific discovery and invocation settings belong in optional integrations. Evaluate selection with positive, negative and adjacent prompts plus **observed host events**; structural lint alone cannot establish activation, correct delegation or permission enforcement.

### Skill format and portability

Canonical Skills are stored at `contexts/<context>/skills/<capability>/SKILL.md` and follow the [Agent Skills specification](https://agentskills.io/specification). The file starts with YAML frontmatter:

* `name` matches the capability directory: 1–64 lowercase letters, digits and hyphens, with no leading, trailing or consecutive hyphens.
* `description` is nonempty, at most 1,024 characters, and says what the skill does and when to use it. Hosts that implement metadata-based discovery can select the Skill before loading its body; verify observed behavior rather than assume it.

The body states the procedure once, as a diagram under Workflow or in a State Model explicitly referenced from Workflow. Supporting prose and tables may define conditional selection or evidence criteria, but must not duplicate the diagram as a second numbered procedure. A decision node names the Rule section that owns its invariant without restating the policy. Foundational Guidance stays in the owning Rule. Do not add provider metadata such as model, reasoning effort, or tool allowlists to canonical frontmatter.

A host installation may link or copy the canonical file. That installation is not a second source of truth.

### Command shape

Commands should use a consistent editorial shape:

```text
# <Command>

## Intent
## Invocation
## Uses
## Inputs
## Output
## Boundary
```

Commands remain thin. `Invocation` defines what the call authorizes; `Boundary` defines what it does not authorize or what must be escalated.

### Editorial guidance

Prefer short, informative headings and direct, unambiguous sentences. Group related content into coherent paragraphs and parallel list items. Keep each instruction focused on one principal action or obligation, including its conditions and exceptions. Retain necessary examples and foundational provenance; do not pad text or split a cohesive rule merely to satisfy a size target. Keep normative strength and source precedence intact. Treat size and readability as review signals, not automatic reasons to truncate instructions. See [technical writing guidance](https://developers.google.com/style) and the [Agent Skills specification](https://agentskills.io/specification) for the distinction between editorial guidance and format requirements.

Rules may include an optional `## Foundational Guidance` section when established standards, specifications, books, papers, or engineering practices materially shaped the rule. The section documents conceptual provenance and interpretation; it must not contain reusable procedure or silently override repository, organization, stakeholder, or domain-specific policy. Include only material references, and do not add the section merely for structural symmetry.

## Verify the change

Run the checks relevant to the affected scope—selecting the smallest necessary test cases (individual cases before whole files or suites)—and the required publication checks; reserve the full test suite for CI or fail-closed fallback when impact is unbounded. For a defect, demonstrate that the regression would detect the original failure where practical. Inspect the final diff for unintended scope, stale references, duplicated authority, and incompatible contracts.

For documentation or metadata changes, verify that mandatory guidance remains discoverable and reachable at the applicable decision point. A smaller file is not necessarily a better file if it hides a material obligation. Do not claim compatibility or token savings that have not been measured.

## Submit a pull request

Follow the [pull request rules](contexts/git/rules/pull-request.md) and applicable [Git guidance](contexts/git/rules/git.md). Create coherent commits and present a bounded, reviewed change. Include:

- The problem, objective, and scope of the change.
- Relevant decisions, evidence, and compatibility impact.
- Checks executed, results, and material limitations.
- Dependencies or follow-up work, when applicable.

Review and required checks precede remote PR creation, including draft publication. Resolve review findings with evidence or a reasoned explanation. Do not merge, release, or deploy unless separately authorized.

## Agent-assisted contributions

Coding agents should follow [AGENTS.md](AGENTS.md), the applicable canonical artifacts, and the repository's authorization boundaries. Contributors remain responsible for the content and evidence they submit.

By contributing, follow the repository's [license](LICENSE) and preserve the required notices for third-party material.
