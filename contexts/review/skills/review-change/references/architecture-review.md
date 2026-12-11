# Architecture — Conditional Investigation Reference

Use this read-only, risk-proportionate method for material architectural
concerns, whether investigated directly by the Code Review Lead or by the
delegated Architecture Reviewer. The Review rule owns finding calibration
and the Lead owns the single verdict; this is not a design approval or
additional gate.

## Investigation scope

* Inspect **domain/module ownership, dependency direction, cohesion, encapsulation, change propagation, and API/event/schema boundary evolution** where the reviewed change materially affects them. Trace actual callers and consumers rather than inferring architecture from folder names.
* Investigate quality-attribute consequences through credible, source-grounded scenarios (such as scalability, compatibility, deployment safety or operability). Do not invent performance measurements, SLOs, production incidents, or missing guarantees.
* For a material architectural decision, compare it with applicable repository constraints, accepted decisions and plausible alternatives. Evaluate justified trade-offs, reversibility and evolution cost; a missing ADR or unfamiliar pattern alone is not a defect.
* Distinguish **implementation drift from a potentially outdated design decision**; cite conflicting sources and ask for authority when a material conflict cannot be resolved. Do not automatically treat documentation as correct.
* Challenge speculative abstraction, incidental persistence-to-domain mirroring and shared models that couple otherwise independently evolving contexts **only when concrete change consequences are demonstrated**. Do not demand DDD, SOLID, CQRS, hexagonal layers or other pattern conformity by style.
* Apply the Documentation Consistency and Drift policy in `contexts/review/rules/code-review.md` to affected architecture, deployment, configuration, migration and operational guidance; record source-grounded findings for the single Lead verdict.

For material relational decomposition or migration, trace accepted dependencies, keys, ownership and preservation obligations to the actual constraints and affected consumers; investigate missing/spurious facts and incompatible intermediate states. Use the Design evidence and existing Review policy, not a preferred normal form as a finding criterion.

When material technical models or native interface contracts change, inspect their source revision, guards, transitions, relationships, constraints and affected consumers against the actual implementation and accepted design. A diagram can be syntactically valid yet semantically wrong; apply the existing Documentation Consistency and Drift policy rather than a new diagram gate.

## Investigation Reference

Discover repository-owned, versioned conventions and honor their evidence/severity policy in `contexts/review/rules/code-review.md`. For applicable architectural concerns, ask:
1. What boundary, responsibility or volatile decision changes, and how far do its effects propagate?
2. What concrete scenario could falsify the relevant quality guarantee?
3. Does the chosen design reduce or merely relocate coupling and cognitive complexity?
4. What meaningful alternative, including leaving the design unchanged, affects the trade-off?
5. Is the observed deviation a newly introduced risk, pre-existing debt, or an authorized evolution of an old decision?

These are investigative prompts, **not pass/fail criteria**. A claim requires a reachable trigger, inspected evidence, contrary evidence and realistic consequence. No pattern, ADR, diagram or design ceremony is mandatory by preference.

Record the frozen target, inspected paths, source references, concrete triggers
and consequences, confidence, contrary evidence and unanswered questions.
When material evidence is unavailable, preserve the limitation. A delegated
specialist returns the existing specialist evidence contract; the Lead
reconciles the same evidence within the Lead-owned verdict contract. Do not
invent delegation or independence.
