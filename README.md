# Agent Toolkit

**Engineering discipline for AI-assisted software development.**

Generating code is only part of delivering the right software. Agent Toolkit helps AI agents turn change requests into well-defined, reviewable increments, with evidence that the implementation satisfies the intended behavior.

It brings vendor-neutral, reusable software engineering guidance to existing agent runtimes, from requirements and technical design to implementation, testing, review, and delivery.

## Why Agent Toolkit?

- **Build the right thing:** clarify scope, requirements, and acceptance criteria before implementation.
- **Make decisions explicit:** preserve approved design and implementation intent across handoffs.
- **Verify what matters:** use risk-proportionate tests and evidence-backed review to detect defects.
- **Keep delivery controlled:** respect authorization, repository safety, and publication gates.
- **Compose capabilities:** load relevant guidance rather than imposing an entire workflow on every task.

## Capabilities

| Context | Purpose |
| --- | --- |
| [Requirements](contexts/requirements/) | Discover needs, specify and validate requirements, plan traceable work, and publish approved tracker batches. |
| [Design](contexts/design/) | Make and evaluate technical decisions for a bounded change. |
| [Debugging](contexts/debugging/) | Investigate failures and establish causal evidence. |
| [Implementation](contexts/implementation/) | Implement an authorized increment with appropriate verification. |
| [Security](contexts/security/) | Cross-cutting secure development, threat modeling and read-only vulnerability assessment; no operations or Review gate. |
| [Refactoring](contexts/refactoring/) | Assess or apply justified structural improvements; reuse specialized transformation knowledge across contexts. |
| [Testing](contexts/testing/) | Design and maintain behavior-focused tests. |
| [Review](contexts/review/) | Independently investigate changes, when supported, and report evidence-backed findings. |
| [Delivery](contexts/delivery/) | Coordinate an authorized increment up to verified PR creation. |
| [Git](contexts/git/) | Manage commits, branches, conflicts, pull requests and [PR feedback on demand](contexts/git/commands/fix-pr.md). |

## Getting started

1. Make the toolkit available to your existing agent using the [integration guide](docs/integrations.md) or your host's supported instruction mechanism.
2. Choose a focused capability, such as [gather requirements](contexts/requirements/commands/gather-requirements.md), [design](contexts/design/commands/design.md), or [code review](contexts/review/commands/code-review.md). For coordinated delivery, use [implement](contexts/delivery/commands/implement.md).
3. Provide the task, relevant sources, and the required authorization. Command names are logical toolkit entry points, not universally registered slash commands.

For example, ask your agent to review the changes between two specified commits, report source-backed findings, and make no edits.

Agent Toolkit is not a standalone executable agent or a universal CLI. Its portable [Agent Skills](https://agentskills.io/specification), Rules, Commands, Agents, and Contracts guide the host. Actual discovery, execution, isolation, and permission enforcement depend on the host and configured safeguards.

## Command names

Commands use familiar developer vocabulary and identify user intent rather than internal orchestration. Prefer short, recognizable names without sacrificing scope or authorization clarity. Command names are independent of Agent and Skill identifiers. See the [artifact inventory](docs/artifact-inventory.md) for the current Commands.

## Learn more

- [Architecture](ARCHITECTURE.md) — ownership, composition, Agent Loop, ReAct, and SDLC coverage.
- [Optional integrations](docs/integrations.md)
- [Approved execution plan](contracts/design-plan.md)
- [Evaluation and evidence](evals/README.md)
- [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE).
