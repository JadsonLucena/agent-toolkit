---
name: verify-findings
description: "Falsify, verify, and deduplicate candidate Code Review findings against actual source and tests. Use after findings arise, not for initial review or test generation."
---

# Verify Review Findings

## Purpose

Independently investigate candidate code-review findings and produce traceable, evidence-backed classifications without discarding genuine defects or converting speculation into blockers. This post-candidate procedure requires a frozen review target and existing candidate findings; if invoked without them, return `unverified` or `INCOMPLETE` rather than fabricating findings or issuing a standalone Review `PASS`.

Before any potentially sensitive read, including initial reconnaissance, apply the [owning Rule’s read-safety precondition](../../rules/code-review.md#cross-cutting-security), even on direct Skill invocation and independently of material security impact.

## Uses

* Rule: `contexts/review/rules/code-review.md`
* Output contract: `contracts/review-evidence.md`
* Optional technical diagnosis input: `contracts/debugging-evidence.md`

## Parent Handoff Preflight

Before normalizing or independently falsifying candidates, require a verified,
active `review-change` parent handoff from the owning Lead workflow, directly or
through its authorized team coordination. Reconcile actual invocation/authority
provenance with the current execution and review identity, repository, frozen
base/head (or workspace fingerprint), requested-change scope, review profile
and read-only boundary. Verify that the supplied existing candidate inventory
and its discovery provenance belong to that Review and current target. Valid
candidate payloads and target alone, caller-supplied matching IDs or a model
choice do not verify an active parent. If the parent or candidate binding is
missing, stale, mismatched, closed or unverified, stop before normalization,
source falsification or Task dispatch. Return a blocked/`unverified` or
`INCOMPLETE` handoff status to the invoker, without creating a root, parent
authority, findings or standalone Review verdict.

## Working State

Preserve each raw candidate's identity and originating specialist(s), peer challenge thread IDs and evidence status; inspected file and code location; alleged trigger and consequence; confirming and contradicting evidence; verification status; severity; confidence; deduplication mapping; and remediation disposition.

## Workflow

```mermaid
flowchart TD
    Handoff{"Verified active review-change parent, frozen target and candidates?"}
    Handoff -->|no| Blocked["Return unverified / INCOMPLETE handoff status; no standalone verdict"]
    Handoff -->|yes| Normalize
    Normalize --> Falsify["Independent source inspection, not agreement"]
    Falsify --> Tests["Assertions and a realistic escaped regression"]
    Tests --> Lenses["Challenge through the team runtime when another lens owns the evidence"]
    Lenses --> Truth{"confirmed, supported, unverified, or refuted"}
    Truth --> Impact["Severity and confidence: code-review.md"]
    Impact --> Dedup["Group only a demonstrated shared cause"]
    Dedup --> Disposition{"fix, investigate, decision-needed, or defer"}
    Disposition --> Evidence["Return location, trigger, consequence, and discarded reasons"]
```

The diagram is the procedure. Apply `contexts/review/rules/code-review.md` for severity, external context, amplified pre-existing risk, and Later-Round Blocking Eligibility in Round 2+. Record the result in `contracts/review-evidence.md`.

For late or materially revised candidates, apply the same verification procedure and retain the original raw candidate identities and dispositions. Verify the exact current candidate payload; reuse an earlier verification only if its target, claim, evidence and applicability remain valid. The team coordination Skill owns bounded re-dispatch and the sole Lead owns final reconciliation. On Round 2+, scope verifier inspection to open blocker anchors, the current delta, and invalidated paths while retaining the cumulative verifier floor.

## Output

A normalized, traceable finding set under `contracts/review-evidence.md`, including raw-finding mappings, rejected reasons, unresolved concerns, and whether further verification is required.

## Optional Causal Evidence

When a candidate finding depends on a runtime sequence or distributed mechanism not established by source inspection alone, consume available scoped `contracts/debugging-evidence.md` or request a **separately authorized** read-only diagnosis. Do not invoke another context's internal agent merely to retrieve data. Independently verify that any diagnosis applies to the Review-frozen head/base or explicitly pinned external context, inspect the relevant code and counterevidence, and retain `unverified` when decisive evidence is absent. A Debugging status is not a finding classification, independent reviewer attestation or a second PASS/FAIL.

## Source and External-Context Verification

Apply the single policy in `contexts/review/rules/code-review.md` for
pinned `external-context` evidence, `amplified-pre-existing` risk, conflicting
requirement sources, source inspection and the Lead's independent confirmation
of blocking candidates. Use `contexts/review/rules/high-risk-patterns.md`
only as falsification prompts, never automatic blocking criteria. Specialist
and verifier outputs must be self-contained and anchored to inspected source;
unavailable referenced messages are not evidence.

## Stop Conditions

If Parent Handoff Preflight fails, return only the scoped blocked/unverified or
INCOMPLETE handoff status; do not begin investigation or dispatch. If the target,
parent authority or candidate binding becomes stale during verification, stop
affected work and reconcile with the outer Lead before resuming. Only the
owning `review-change` workflow may reconcile a final Review verdict.

## Boundaries

* Independent, read-only analysis; do not change code or tests, accept risk for a stakeholder, publish PR comments, or determine Git readiness.
* A reviewer cannot prove a claim false merely because the relevant code was not inspected. If evidence is insufficient, use `unverified`.
* A second agent's agreement is not proof. Where the same session performs verification, identify it as a native second pass rather than independently isolated agent verification.
* An external filter or second LLM is optional; the native reviewer must perform the same verification when helpers are absent.

