# Artifact Matrix

This is the exhaustive declared inventory of canonical Rules, Skills, Commands, Agents and Contracts. The structural linter compares this inventory against discovered artifacts; it is not generated from those artifacts. See [architecture](../ARCHITECTURE.md) for responsibility and dependency boundaries.

| Context | Artifact | Type | Authoritative responsibility |
|---|---|---|---|
| Requirements | `rules/tailoring.md` | Rule | Risk-proportional rigor, applicable-knowledge selection, governance, and anti-bureaucracy invariants |
| Requirements | `rules/requirements.md` | Rule | Strategic framing, requirement semantics, evidence, ambiguity, quality, acceptance, change impact, and traceability invariants |
| Requirements | `rules/backlog.md` | Rule | Backlog integrity, planning horizons, decomposition, readiness, dependency, operational and lifecycle work, acceptance checklists, tracker compatibility, refinement, and closure invariants |
| Requirements | `rules/publication.md` | Rule | External backlog publication preview, aggregate scope reconciliation, batch-bound authorization, and effect-integrity invariants |
| Requirements | `skills/requirements-elicitation/SKILL.md` | Skill | Discover and consolidate supported stakeholder needs and unknowns |
| Requirements | `skills/requirements-definition/SKILL.md` | Skill | Transform supported needs into verifiable requirement definitions at the required rigor |
| Requirements | `skills/example-discovery/SKILL.md` | Skill | Discover domain examples, counterexamples, boundaries, and questions before test automation |
| Requirements | `skills/requirements-validation/SKILL.md` | Skill | Read-only, risk-proportional validation and cross-artifact consistency analysis |
| Requirements | `skills/backlog-planning/SKILL.md` | Skill | Build or refine traceable planning items across horizons, reconcile continuity and dependencies, including operational and lifecycle work, while preserving source semantics |
| Requirements | `skills/backlog-publication/SKILL.md` | Skill | Consume applicable planning handoffs, reconcile aggregate scope, preview and apply approved tracker batches including work-item artifact/PR relationships, and verify effects |
| Requirements | `commands/plan.md` | Command | Route the minimum necessary Requirements capabilities toward validated planning; specialist orchestration remains with agents |
| Requirements | `commands/gather-requirements.md` | Command | Start requirements discovery |
| Requirements | `commands/define-requirements.md` | Command | Start formal requirement definition |
| Requirements | `commands/validate-requirements.md` | Command | Start the separate requirement-quality gate |
| Requirements | `commands/create-backlog.md` | Command | Build a structured backlog from supported sources |
| Requirements | `commands/refine-backlog.md` | Command | Refine existing planning items without changing source semantics |
| Requirements | `commands/publish-backlog.md` | Command | Preview and explicitly authorize one coherent external tracker mutation batch after aggregate boundary reconciliation |
| Requirements | `agents/requirements-elicitor.md` | Agent | Own discovery scope, provenance, clarification, and elicitation handoff |
| Requirements | `agents/requirements-specifier.md` | Agent | Own formal requirement semantics, evidence discipline, and validation routing |
| Requirements | `agents/backlog-planner.md` | Agent | Own backlog decomposition, traceability, dependencies, tracker alignment, and readiness boundaries |
| Security | `rules/security.md` | Rule | Shared secure-development properties, applicability, authority and evidence invariants |
| Security | `agents/security-engineer.md` | Agent | Bounded read-only cross-context security assessment and handoff |
| Security | `commands/security-assessment.md` | Command | Scoped passive security assessment, modeling or investigation; safe advisory output |
| Security | `skills/assess-security/SKILL.md` | Skill | Risk-proportional surface inventory, source investigation, coverage reconciliation and advisory assessment |
| Security | `skills/model-threats/SKILL.md` | Skill | Threat-to-control and intended verification analysis |
| Security | `skills/investigate-vulnerability/SKILL.md` | Skill | Source-grounded adversarial investigation and counterevidence |
| Cross-context | `contracts/security-evidence.md` | Contract | Optional advisory security evidence, observation/impact and overall coverage status, safe output and handoff semantics |
| Design | `rules/design.md` | Rule | Technical decision, risk, traceability, compatibility and reversible slice invariants |
| Design | `skills/design-solution/SKILL.md` | Skill | Synthesize and evaluate Solution Design for the next bounded slice |
| Design | `commands/design.md` | Command | Start scoped technical design without implementation authority |
| Design | `agents/design-engineer.md` | Agent | Own technical design decisions and handoff integrity |
| Debugging | `rules/debugging.md` | Rule | Evidence-based causal diagnosis, safety and read-only authority |
| Debugging | `skills/systematic-debugging/SKILL.md` | Skill | Progressive localization, falsifiable experiments and diagnosis handoff |
| Debugging | `agents/debugging-investigator.md` | Agent | Technical investigator, uncertainty and responsible-owner routing |
| Debugging | `commands/debug.md` | Command | Explicit read-only diagnostic invocation |
| Refactoring | `rules/refactoring.md` | Rule | Structural value, semantic preservation and automated transformation integrity invariants |
| Refactoring | `skills/assess-refactoring/SKILL.md` | Skill | Read-only structural assessment and proportionate alternatives |
| Refactoring | `skills/apply-refactoring/SKILL.md` | Skill | Bounded structural transformation within approved outer Implementation lifecycle |
| Refactoring | `agents/refactoring-engineer.md` | Agent | Specialist assessment, transformation and scoped evidence handoff |
| Refactoring | `commands/refactor.md` | Command | Explicit read-only assessment or authorized structural transformation through existing plan gate |
| Implementation | `rules/implementation.md` | Rule | Authorized slice, verification, reversibility, atomic delivery and recovery invariants |
| Implementation | `skills/implement-slice/SKILL.md` | Skill | Implement and locally verify one bounded increment |
| Implementation | `skills/test-driven-development/SKILL.md` | Skill | Preferred RED/GREEN/REFACTOR inner loop for testable behavior, with evidence and justified exceptions |
| Implementation | `commands/implement-slice.md` | Command | Authorize scoped production/test edits and local implementation |
| Implementation | `agents/implementation-engineer.md` | Agent | Own implementation evidence, scope and safe handoffs |
| Delivery | `rules/delivery.md` | Rule | Cross-context stage, authorization, recovery and handoff integrity |
| Delivery | `skills/coordinate-delivery/SKILL.md` | Skill | Evidence-gated conditional SDD workflow composition |
| Delivery | `skills/assess-feedback/SKILL.md` | Skill | Read-only assessment of operational feedback and observed outcome evidence with owner-routed learning |
| Delivery | `commands/implement.md` | Command | Coordinate a requested stage or end-to-end Requirements-to-PR delivery with operation-specific authorization |
| Delivery | `agents/delivery-coordinator.md` | Agent | Coordinate specialist handoffs and truthful delivery status |
| Testing | `rules/testing.md` | Rule | Automated-testing standards and quality invariants |
| Testing | `skills/generate-tests/SKILL.md` | Skill | Test-design, generation, verification, and diagnosis workflow |
| Testing | `commands/write-tests.md` | Command | Start automated-test creation or modification |
| Testing | `agents/test-engineer.md` | Agent | Own testing specialization, evidence discipline, and scope boundaries |
| Review | `rules/code-review.md` | Rule | Advisory/gate profiles, calibrated findings, documentation drift and evidence-driven Review policy |
| Review | `rules/high-risk-patterns.md` | Rule | Eight source-grounded risk counterexamples used as investigation heuristics |
| Review | `skills/review-change/SKILL.md` | Skill | Native review of a complete diff with context, coverage, risk, optional helpers, and evidence |
| Review | `skills/coordinate-review-team/SKILL.md` | Skill | Risk-based Agent Team coordination, peer messaging, challenge routing, verification and native fallback |
| Review | `skills/verify-findings/SKILL.md` | Skill | Falsification, verification, deduplication, and triage of candidate findings |
| Review | `commands/code-review.md` | Command | Start read-only Code Review with an explicit advisory or attested gate profile |
| Review | `agents/code-reviewer.md` | Agent | Lead scoped reviews, select specialists, coordinate team exchanges and issue one evidence-backed verdict |
| Review | `agents/specification-reviewer.md` | Agent | Investigate specification and contract compliance |
| Review | `agents/correctness-reviewer.md` | Agent | Investigate behavioral correctness and regressions |
| Review | `agents/security-reviewer.md` | Agent | Investigate security and privacy boundaries |
| Review | `agents/reliability-reviewer.md` | Agent | Investigate data integrity, concurrency and resilience |
| Review | `agents/testing-reviewer.md` | Agent | Investigate assertion and test/CI evidence adequacy |
| Review | `agents/architecture-reviewer.md` | Agent | Investigate architectural decisions, domain/module boundaries, coupling and system-level quality risks |
| Review | `agents/finding-verifier.md` | Agent | Independently falsify candidate findings and challenge peer conclusions |
| Git | `rules/git.md` | Rule | Repository-state, history, synchronization, worktree, composition, remote safety, and commit-safety verification gates |
| Git | `rules/gitflow.md` | Rule | Gitflow applicability and branch-lifecycle invariants |
| Git | `rules/semantic-commit.md` | Rule | Commit semantics, message structure, and atomicity invariants |
| Git | `rules/semantic-version.md` | Rule | Semantic-version compatibility and increment invariants |
| Git | `rules/pull-request.md` | Rule | PR boundary, reviewability, decomposition, template, description, readiness, traceability, remote creation and feedback authorization |
| Git | `skills/create-semantic-commits/SKILL.md` | Skill | Atomic staging, verification, message derivation, commit creation, and post-check workflow |
| Git | `skills/determine-semantic-version/SKILL.md` | Skill | Compatibility analysis, version-policy evaluation, and evidence-backed semantic-version recommendation |
| Git | `skills/manage-branch-work/SKILL.md` | Skill | Branch, synchronization, integration, and worktree decision and verification workflow |
| Git | `skills/resolve-merge-conflicts/SKILL.md` | Skill | Three-way intent reconstruction, reconciliation, authorized patching and integrated-behavior verification |
| Git | `skills/manage-pull-request/SKILL.md` | Skill | Plan, prepare, and explicitly create coherent pull requests with scoped authorization and verified work-item association handoffs |
| Git | `skills/handle-pr-feedback/SKILL.md` | Skill | Assess existing PR feedback and checks, coordinate scoped fixes, publish verified updates and close handled review threads with reply and resolution |
| Git | `commands/commit.md` | Command | Start explicitly requested semantic commit creation |
| Git | `commands/semver.md` | Command | Start semantic-version analysis without release mutation |
| Git | `commands/plan-prs.md` | Command | Plan coherent PR boundaries without repository mutation |
| Git | `commands/prepare-pr.md` | Command | Inspect the final change and prepare a truthful PR without remote mutation |
| Git | `commands/resolve-conflicts.md` | Command | Begin read-only conflict diagnosis or explicitly authorized scoped application |
| Git | `commands/create-pr.md` | Command | Create an authorized remote PR, including only required first-time non-force publication of its unpublished source branch |
| Git | `commands/fix-pr.md` | Command | Analyze an existing PR read-only by default; fix-and-publish requests include guarded branch updates, per-thread replies and resolution of handled threads |
| Git | `agents/git-engineer.md` | Agent | Own Git specialization, evidence discipline, operation routing, and boundaries |
| Cross-context | `contracts/execution-preference.md` | Contract | Execution and optional chat-session model preference, provenance, propagation and host limitations |
| Cross-context | `contracts/artifact-reference.md` | Contract | Portable identity, revision, authority, scope and representation semantics for project knowledge |
| Cross-context | `contracts/outcome-evidence.md` | Contract | Optional post-delivery outcome observations and feedback |
| Cross-context | `contracts/refactoring-evidence.md` | Contract | Neutral source-bound assessment and transformation evidence, residual coverage and handoff semantics |
| Cross-context | `contracts/design-evidence.md` | Contract | Portable technical design decisions and handoff to Implementation |
| Cross-context | `contracts/design-plan.md` | Contract | Durable cross-context execution baseline, composed by Delivery with specialist ownership and human approval |
| Cross-context | `contracts/debugging-evidence.md` | Contract | Portable causal findings, provenance, uncertainty and next owner |
| Cross-context | `contracts/review-evidence.md` | Contract | Portable advisory/gate Code Review evidence, individual acceptance conformance and pre-PR eligibility semantics |
| Cross-context | `contracts/review-specialist-evidence.md` | Contract | Self-contained specialist and verifier evidence |
| Cross-context | `contracts/requirements.md` | Contract | Neutral elicitation and requirement-definition handoff semantics |
| Cross-context | `contracts/work-item.md` | Contract | Neutral planning-item and scoped continuity projection semantics, progressive detail, operational obligations, lifecycle closure and acceptance checklists |
| Cross-context | `contracts/backlog-publication.md` | Contract | Vendor-neutral publication preview, batch authorization, checklist synchronization and observed external tracker effect semantics |
| Cross-context | `contracts/test-basis.md` | Contract | Optional portable Scenario Set and behavioral evidence handoff for Testing |
| Cross-context | `contracts/test-evidence.md` | Contract | Scenario-to-automation coverage and verification evidence |
