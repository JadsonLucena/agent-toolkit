# Refactoring Evidence

## Purpose

Portable, neutral assessment or transformation evidence; not a new approval, test record, delivery stage or Review verdict. Inline evidence is sufficient for small changes; no mandatory JSON schema or file.

## Semantic content

Record relevant source/repository identity and inspected baseline, actual scope and intent; observed structural problem/cost and supporting references; accepted behavior and preservation obligations versus observed behavior/known defects; alternatives and selected technique/mechanism with rationale and material uncertainties; reference approved design decisions where applicable. For each material opportunity, retain its own association between source-bound observed cost, Change Boundary, intended improvement, applicable preservation obligations and expected verification. A proportionate inline association is sufficient; do not require separate records for trivial candidates.

For an executed transformation identify the approved plan ID/version/digest, intention and observed start, actual source/target identity, tool/version and operation, actual diff/changed locations, discovery scope and limits, candidate dispositions (transformed, already compliant, not applicable with rationale, ambiguous, failed, not inspected), residuals, recovery/partial effects, and actual verification references/results, including representative baseline evidence and what it actually covers and does not cover, observed structural benefit against the original problem, and reversal/reconciliation when relevant. Distinguish discovery, processing, verification and behavioral coverage. Use stable references or equivalent recoverable evidence; no arbitrary truncation. Assessment must not invent execution evidence. Preserve unknowns and next owner.

## Disposition

Use assessed, no-op, applied, incomplete or blocked as descriptive operation outcomes; applied means the bounded transformation's obligations were verified, not that integrated Implementation, Review or delivery is complete. No-op requires supported rationale, applicable verification and reconciled actual effects, not a silent failure or unmet mandatory outcome. It describes this transformation only, not the whole outer intention's diff or commit state. If a mandatory obligation remains unresolved, preserve incomplete/blocked rather than no-op; assessed is read-only evidence, not executed work. Missing material evidence stays explicit.

## Handoffs

Link existing Design Evidence, Design Plan, Test Evidence and execution records instead of duplicating their authoritative contents. Receiving owners reconcile identity, freshness, scope and obligations; a specialist's claim is not independently corroborated evidence. No new authorization, business/architecture decision, test-quality policy or Review verdict arises from this handoff.
