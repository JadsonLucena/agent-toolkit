# Structural Refactoring Review — Conditional Investigation Lens

For a material refactoring diff, apply the owning Code Review Rule's Structural Refactoring Assessment and normal verification procedure. This is a read-only heuristic, not a second verdict, new Review specialist, or independent gate. Consult the [Refactoring Rule](../../../../refactoring/rules/refactoring.md), [behavior preservation](../../../../refactoring/skills/apply-refactoring/references/behavior-preservation.md), and [refactoring strategies](../../../../refactoring/skills/assess-refactoring/references/refactoring-strategies.md) selectively as knowledge. For automation, use the [transformation reference](../../../../refactoring/skills/apply-refactoring/references/automated-code-transformation.md) only as an investigation lens. Never invoke the mutating transformation procedure.

## Verify behavioral preservation

- Confirm intended refactor scope, frozen source revision, applicable requirements, old and new consumers and relevant baseline tests.
- Check output, exception semantics, state transitions, persistence, transaction boundaries, API/schema/event contracts, retries, concurrency and externally visible side effects when reachable.
- Inspect meaningful differences and test gaps, not just green checks. Characterization evidence describes observed behavior, not automatically desired business policy.
- For branch-by-abstraction, parallel change or strangler migration, inspect mixed-version consumers, state ownership, duplicate effects, cutover and recovery.

## Evaluate structural improvement

- Is the motivating maintainability or architectural problem supported by actual code and change history where available?
- Does the new boundary reduce change propagation, opaque dependencies, information leakage or cognitive load, or merely relocate complexity?
- Does it introduce pass-through wrappers, speculative interfaces, unnecessary patterns or new coupling that outweigh benefits?
- Is a smaller local refactoring or no-op a credible alternative? Do not prescribe a redesign simply because SOLID, Clean Code, GRASP, GoF or Object Calisthenics could be applied.

## Automated transformation investigation

When a material change uses a native automated refactor, recipe or codemod, investigate the relevant mechanism and result; apply the existing team activation, specialist responsibilities and single Lead verdict. Compare declared source, actual tool/version, matching identity and exclusions against changed and residual code. Seek false positives (same-name symbols, unrelated imports, shadowing, reflection), false negatives (aliases, unparsed files, external/dynamic consumers), incorrect ordering and unsupported removal. Inspect representative negative fixtures and product baseline/affected regressions; a successful recipe run or green fixture is not proof of product preservation. Where material, challenge third-party execution exposure, partial writes, safe retry and recovery through existing Security and Reliability responsibilities.

Reconcile the source-bound candidate inventory or equivalent evidence with the actual frozen diff, residual search and declared exclusions; distinguish discovery, processing and verification coverage. Investigate material unknowns rather than treating every skipped candidate as a defect. A confirmed reachable deviation follows existing finding criteria; an unresolved mandatory obligation follows existing INCOMPLETE semantics. Do not modify the reviewed tree or run a mutating transformation on it; safe verification in authorized isolation remains subject to existing Review boundaries. No new specialist in Review, mandatory tool, report contract or automatic gate. Consume supplied `contracts/refactoring-evidence.md` as a claim to corroborate, not proof, permission or substitute for independent findings.

## Findings

Use existing `introduced`, `pre-existing` and `amplified-pre-existing` origin classifications and ordinary severity/likelihood/confidence criteria. A pre-existing smell without material new exposure is not a blocking regression. For material contract deviations, cite concrete reachable behavior; for preferences or unevidenced future risks, report a non-blocking recommendation or uncertainty. The Lead owns verification and the single review verdict.

Foundations: Fowler, Feathers, Meyer, Ousterhout, Parnas, Kerievsky and architectural evolution patterns.