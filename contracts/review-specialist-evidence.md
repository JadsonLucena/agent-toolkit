# Review Specialist Evidence Contract

## Purpose

A provider-neutral data handoff between independently isolated investigation
lenses, a source-inspecting finding verifier and the Code Review Lead.
JSON is the Python adapter representation; other hosts may use a lossless
structured mapping. No provider-specific transport is normative.

## First-pass Specialist

Require `review_id`, `repository`, `target`, `verified_head_sha`,
`role`, `task_id` (real isolated runtime identity), `reviewed_files`,
`candidate_findings`, `uncertainties` and `relay_requests`.
All specialists must confirm the same frozen target and head.

Each candidate finding requires `finding_id`, `location` (file:line),
`claim`, `trigger`, `evidence`, `consequence`, `severity`
(critical/high/medium/low) and `confidence` (high/medium/low).
For complex security candidates, an optional `security_context` mapping may carry `property`, `affected_asset`, `attacker_capability`, `entry_point`, `trust_boundary`, `violated_invariant`, `existing_controls`, `bypass` and `weakness_id` (e.g. an applicable CWE). Only include fields evidenced by inspected source; unset is not a failure, and unknown external controls must be recorded as uncertainty. This supplements—not replaces—`claim`, `trigger`, evidence, consequence, confidence and the normal verification lifecycle; never include credentials or real personal data.
Cross-lens requests contain `kind`, `recipient_role`, `subject`,
`evidence_refs` and `requested_action`.

First-pass agents must not issue `PASS`, `FAIL`, `review_status` or
`verdict`, must not receive the Lead's unverified hypotheses, and must not
refer to absent previous messages. Never include secrets or full transcripts.

## Optional Material Observation Handoff

Any first-pass lens may return `material_observations`, a bounded array of
source-backed facts relevant to another material concern, including facts that
produce no finding. Each entry has a nonempty `observation_id` (unique within
its Task), `claim`, `scope` and nonempty `evidence_refs` (bounded repository
file:line or file:line-range on the frozen head/workspace). Optional string
arrays `assumptions`, `related_obligations` and `limitations` distinguish
applicability from established fact. Use the existing envelope for target,
role and Task provenance; do not supply an overriding target or imply a global
guarantee. Other revisions require separate source-qualified evidence and
revalidation, not relabeling as current. Never include secrets or full chats.

The optional Python adapter accepts at most 32 observations per specialist,
12 references/items per array and 2048 characters per text value; an exceeded
bound is explicit incomplete evidence, never silently truncated. It preserves
observations, role, Task ID and target as `specialist_observations` for the Lead.
Validation checks bounded shape and source-location existence, not the truth
of a claim or proof that source was read. An absent field is compatible with
older specialists; the Lead still investigates material gaps. `assessed_obligations`
retains its Specification-only meaning. No new finding, verdict or gate.

## Optional Specification Obligation Handoff

For `specification-reviewer`, when applicable authoritative sources are available,
`assessed_obligations` may carry a bounded list of inspected obligations, including
those that produced **no finding**. Each item contains:

* `source_ref` — real applicable requirement/rule/contract location or stable ID;
* `source_baseline_ref` — source revision when established, never an invented ID;
* `expected_behavior` — derived obligation, distinguishing source text from inference;
* `implementation_refs` — inspected paths/locations, including relevant unchanged consumers;
* `assessment` — `satisfied`, `violated` or `unverified`;
* `evidence_refs` and optional `counterevidence_refs` — actual source/check references;
* `limitations` — material gaps or unresolved assumptions; mandatory for `unverified`.

A `satisfied` or `violated` claim needs cited inspected evidence; uncertainty
and conflicting authority remain in `uncertainties`/relay requests, not
fabricated as a satisfied obligation. Do not invent absent requirements or
require this field for other lenses or when no authoritative source applies.
The optional host adapter preserves these entries as `specialist_obligations`
for the Lead to reconcile into the existing `specification_conformance` record
from `contracts/review-evidence.md`. No new verdict or gate is introduced.

## Independent Finding Verifier

Require the same target/review identity and actual isolated `task_id`,
`verified_head_sha`, `verification_method=source-inspection`,
`inspected_files` and `verified_findings`. For **every** candidate,
record `finding_id`, `verification_status`
(confirmed/supported/unverified/refuted), `location`, independent
`source_evidence`, counter-evidence when available, impact and disposition.
The verifier may receive a bounded later batch from the Lead after synthesis;
inspect every supplied candidate against the same frozen target, using a real
isolated identity distinct from originating investigators. The Lead/host binds
actual responses to the submitted candidate version under Review Evidence.
Do not infer coverage of a later claim from an earlier Task. Votes are not evidence.

## Lead Result

The Lead reconciles all original Git paths, preserves each candidate
disposition and alone issues the verdict using
`contracts/review-evidence.md`. English evidence keys remain stable;
human prose follows user/project language.
