# Refactoring and Legacy Displacement — Conditional Design Reference

Use for material decisions on structural improvement; not a mandatory stage or a design-pattern checklist. The canonical `contexts/design/rules/design.md` owns design constraints and `design-solution` owns the decision workflow.

## Problem and evidence

- Name the observed maintenance or operational problem, code and consumers affected, and evidence of change amplification, cognitive load, hidden dependencies, leakage of volatile decisions or testing difficulty.
- Separate accidental implementation complexity from genuine domain constraints. A code smell is a lead to investigate, not proof of architectural failure.
- Establish existing observable contract obligations and differences between accepted requirements, observed behavior, known defects and newly desired behavior. Requirements owns unsupported business semantics.
- Consider no refactoring when the current structure is stable and expected benefit cannot justify cost and risk.

## Candidate strategies

| Boundary | Candidate | Safety focus |
| --- | --- | --- |
| Local function/class/module | Fowler's small transformations (Extract/Move/Encapsulate) | Characterization, tests, local contracts |
| In-process implementation substitution | Branch by Abstraction | Consumer compatibility and separate verified intentions |
| Public API or persistent schema | Parallel Change (expand, migrate, contract) | Mixed-version compatibility, data migration and retirement criteria |
| Legacy business capability | Strangler Fig / incremental displacement | Seam or routing boundary, coexistence, state ownership and recovery |
| Parallel implementation comparison | Differential or shadow testing | Observational equivalence and suppression of irreversible effects |

Do not call all replacements "refactoring": modernization may include authorized behavior changes, migrations and operational transitions. A Strangler Fig is an architectural migration pattern, not a default remedy for a long method.

## Transformation mechanism (orthogonal to architecture)

| Mechanism | Candidate when | Limitation |
| --- | --- | --- |
| No-op or direct editing | Local or context-specific problem; automation cost exceeds benefit | Repeated manual interpretation can diverge |
| Native semantic refactoring | Existing IDE, compiler or language-server operation supports the target | Verify actual symbol resolution, language and workspace coverage |
| Existing deterministic tool | Project formatter, linter fix, structural query or official migration recipe matches the intended operation | Configuration, versions and side effects may exceed the boundary |
| Custom codemod | Repeated, formalizable change with no suitable validated tool | Development, negative cases, maintenance and correlated failure cost |
| Hybrid | Regular patterns plus context-dependent exceptions | Track unresolved occurrences and verify the combined result |

Investigate representative real patterns, consumer boundaries, aliases, types and dynamic references as relevant before choosing. Compare expected total effort (discovery, tool setup, implementation, validation, exception resolution and maintenance), not only editing effort. Avoid both speculative automation and repeated generative edits when a validated mechanism is cheaper and more precise. A local rename need not produce a separate options document or automation plan.

For a material automated strategy, capture the supported matching identity, eligibility/preconditions, exclusions, observable postconditions, preservation invariants, coverage/exception obligations, verification and recovery in the existing design-evidence contract. The approved execution plan binds material constraints and intentions; Implementation selects compatible execution details within them. A material strategy change returns to Design. Automation is also applicable to authorized migrations or behavior changes; their acceptance semantics remain distinct from structural preservation.

Source: Juntao Qiu, [Refactoring with Codemods to Automate API Changes](https://martinfowler.com/articles/codemods-api-refactoring.html).

## Tradeoffs

Consider at least two credible options ("leave as is" may be one) when the decision is materially risky. Evaluate the expected reduction in propagation cost and information leakage against extra interfaces, pass-through layers, operational complexity, testing burden, rollout risks and reversibility. Prefer a deep interface that hides volatile details to speculative pattern compliance. Do not demand this analysis for a simple safe rename.

## Handoff to Implementation

When relevant, record: chosen/alternative strategies and rationale; affected behavior and versioned consumers; preconditions/postconditions, invariants, side effects; characterization/contract test targets; migration steps and intermediate safe states; rollback, forward-fix and reconciliation obligations; assumptions and decisions requiring approval. Use the existing design-evidence contract and source references.

Foundations: Parnas (1972), Fowler (*Refactoring*), Feathers (*Working Effectively with Legacy Code*), Ousterhout (*A Philosophy of Software Design*), Kerievsky (*Refactoring to Patterns*), and Fowler's legacy displacement patterns.