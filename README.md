# Agent Toolkit

**Engineering discipline for AI-assisted software development.**

AI coding agents can generate code, but reviewable software changes also require coherent requirements, explicit design decisions, meaningful verification, and controlled delivery. Agent Toolkit brings established software engineering practices to AI-assisted work, helping developers and teams move from change requests to reviewable increments.

It provides vendor-neutral, reusable guidance spanning requirements, design, implementation, testing, review, delivery preparation, and Git. Its Rules, Skills, Commands, specialist Agents, and shared Contracts clarify responsibilities, preserve decisions and evidence across handoffs, and support verification proportionate to risk.

**The goal is not simply to generate more code, but to make AI-assisted engineering more disciplined, transparent, and reviewable.**

The [Agent Loop and ReAct](ARCHITECTURE.md#controlled-iteration-and-recovery) define the conceptual execution model and its evidence-driven adaptive interaction pattern: agents use observed evidence to select, revise and verify authorized actions, complementing SDLC, specification-driven development, PDCA, test-driven development and context engineering without requiring a particular runtime.

The toolkit is a collection of portable, version-controlled Markdown artifacts, **not a standalone executable agent or an automatically installed CLI**. Agent runtimes can discover or integrate the relevant artifacts; optional adapters support specific environments. Guidance alone does not prove agent behavior or enforce permissions; execution and safeguards depend on the host runtime.

## What it covers

| Context | Purpose |
| --- | --- |
| [Requirements](contexts/requirements/) | Discover needs, specify and validate requirements, plan a backlog, and safely publish approved planning batches to external trackers. |
| [Design](contexts/design/) | Define technical decisions for a bounded implementation slice. |
| [Debugging](contexts/debugging/) | Investigate observed technical defects without applying changes; provide reusable causal evidence. |
| [Implementation](contexts/implementation/) | Implement and verify an authorized increment. |
| [Delivery](contexts/delivery/) | Coordinate authorized changes from Requirements through reviewable PRs. |
| [Testing](contexts/testing/) | Design, generate, and verify automated tests with traceable evidence. |
| [Review](contexts/review/) | Assess code changes and risks, verify findings, and distinguish advisory review from independently attested gates. |
| [Git](contexts/git/) | Manage repository changes, semantic commits, branches, and pull requests. |

Within each context, **Rules** define durable constraints; **Skills** describe reusable procedures; **Commands** provide explicit invocation entry points; and **Agents** describe specialist roles. Shared [Contracts](contracts/) carry evidence between contexts without forcing them to depend on each other's internal workflows.

## Getting started

1. Explore the [contexts](contexts/) and select the engineering responsibility you need.
2. Use [deliver change](contexts/delivery/commands/deliver-change.md) to coordinate Requirements through PR creation, or select a focused command such as [elicit requirements](contexts/requirements/commands/elicit-requirements.md) or [review code](contexts/review/commands/review-code.md).
3. Make those artifacts available to your agent host using its supported instruction or skill mechanism. Command names such as `/review/review-code` are **logical toolkit entry points**, not universally pre-registered slash commands.
4. Supply the task, relevant sources, and the authorization required by that command. The selected agent or runtime must execute and verify the work; Markdown instructions alone do not enforce permissions.

Canonical Skills follow the [Agent Skills specification](https://agentskills.io/specification). Hosts can load the relevant `SKILL.md` as needed instead of loading the entire toolkit into every session.

## Optional integrations

The [Cursor Plugin](.cursor-plugin/README.md) optionally exposes canonical Skills, Commands, Agents and Rules without duplicating sources; contextual Rule activation must be verified in Cursor.

The [Claude-format plugin](.claude-plugin/README.md) exposes canonical Skills, Commands, and Agents to Claude Code and to VS Code clients that recognize Claude manifests. Rules are not registered; host behavior and cross-workspace source resolution require separate validation.

The [adapters](adapters/) directory contains optional runtime integrations, including [portable Review execution](adapters/review/README.md), [OCR-assisted discovery](adapters/ocr/README.md), [team orchestration](adapters/teams/README.md), [GitHub PR safeguards](adapters/github/README.md), and [context retrieval](adapters/context/README.md). Canonical workflows remain usable without any particular adapter.

## Documentation

- [Architecture](ARCHITECTURE.md) — canonical structure, ownership matrix, dependency rules, and architectural invariants.
- [Agent contributor instructions](AGENTS.md) — how coding agents should navigate, change, and verify this repository.
- [Review runtime guide](adapters/review/README.md) — review integration and execution options.
- [Evaluation principles and catalogs](evals/README.md) — evidence-based assessment methodology, behavioral scenarios, and their limitations.
- [Capability routing evaluations](evals/routing/README.md) — discovery, activation, and negative-selection test protocol with host-observed evidence.

Agent Toolkit favors **composition without duplicating authority**: one owner for each rule, procedure, invocation boundary, or evidence contract.

### Approved Design Plan

Design produces evaluated Solution Design (technical realization, material static/dynamic models, quality mechanisms and traceability); standalone design needs no execution approval. Before implementation (including direct test-only work), Delivery owns the shared composition of a proportional, durable execution plan covering change definition, relevant design evidence or no-new-design rationale, execution intentions and PR boundaries, verification, operational safety and governance. Direct entry uses the same contract without requiring a Coordinator. Preserve long-lived design knowledge separately from the operational plan. The exact version is presented for explicit developer approval before edits. Implementation, Git, Testing, Review and Delivery consume its relevant references and observed execution evidence; material drift requires reapproval. The optional private plan-store adapter is not a runtime permission guard. See the Design Plan Contract and `adapters/delivery/README.md` for portability and evidence limits.
