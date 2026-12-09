# Behavior-Preserving Refactoring — Conditional Implementation Lens

Use for material structural work, preparatory changes or legacy code. The outer implement-slice workflow owns approval verification, current intention, baseline, integrated verification and Git handoffs. Consult the [Refactoring Rule](../../../../refactoring/rules/refactoring.md), [behavior preservation](../../../../refactoring/skills/apply-refactoring/references/behavior-preservation.md) and [refactoring strategies](../../../../refactoring/skills/assess-refactoring/references/refactoring-strategies.md) when material.

## Implementation-specific lifecycle

TDD REFACTOR is a bounded post-GREEN operation within the current intention. Select representative verification evidence and record baseline coverage and gaps before structural edits; apply the outer Implementation/Testing handoff when authorized characterization or contract tests are needed. Structural-only work establishes a passing baseline without artificial RED; preparatory work uses Git's independent reversible-intention test before edits. A behavior change or defect fix is not refactoring. Follow the approved plan; route unsupported acceptance semantics to Requirements and material design changes to Design.

Compose the specialized transformation procedure at the existing Change/REFACTOR decision, not a new lifecycle. Retain authority over test strategy, required integrated checks, scope and completion. Before a new independent intention, reconcile actual results and hand the verified intention to Git; do not commit from the transformation itself. Stop for missing material evidence, failing required checks, unapproved scope or unresolved effects. No-op is valid.
