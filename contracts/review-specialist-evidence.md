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
When validated Review Continuity narrows the investigation, the Lead supplies the full verdict inventory and current required investigation scope separately. Report only actual source inspection of verdict-inventory paths in `reviewed_files`; report inspected delta/dependency paths outside that inventory separately in `additional_inspected_files` and attach current revision source observations. The verifier may identify these paths in `inspected_files`. Prior coverage is reconciled by the Lead, never by a specialist claiming it as fresh inspection. Expand for affected dependencies, risk and new counterevidence.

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

Any first-pass lens may return `material_observations`, an ordered array of
source-backed facts relevant to another material concern, including facts that
produce no finding. Each entry has a nonempty `observation_id` (unique within
its Task), `claim`, `scope` and nonempty `evidence_refs` (bounded repository
file:line or file:line-range on the frozen head/workspace). Optional string
arrays `assumptions`, `related_obligations` and `limitations` distinguish
applicability from established fact. Use the existing envelope for target,
role and Task provenance; do not supply an overriding target or imply a global
guarantee. Other revisions require separate source-qualified evidence and
revalidation, not relabeling as current. Never include secrets or full chats.

Select observations by materiality and evidence sufficiency, not arbitrary
cardinality or text-length quotas. Keep them concise, self-contained and
nonredundant without losing distinct premises, dependencies, counterevidence
or limitations. Order the array from the most consequential to the least for
the current investigation: consider potential impact, decision relevance,
shared dependencies, uncertainty reduction and cross-concern interactions.
Do not equate weak confidence or absence of a finding with low importance.
The order is the specialist's initial assessment, not a new risk/severity
taxonomy; the Lead reassesses relevance during composition.

Respect established host, transport and authorized resource constraints.
If complete transmission is feasible, preserve and deliver all material
observations. Otherwise prioritize consequential evidence for transmission;
retain deferred material evidence and its provenance through lossless
partitioning or authorized, verifiable retrieval where actually supported.
Priority governs disclosure order, not permission to discard. Omit only
information whose irrelevance or redundancy is established without losing
material distinctions. Do not rely on inaccessible references, invent a
retention or retrieval capability, or claim omitted evidence was assessed.
Report any unresolved material transfer/recovery gap in existing
`uncertainties`, identifying affected obligations and available evidence.
The Lead applies the existing incomplete-review semantics if material
evidence remains insufficient.

The optional Python adapter preserves every accepted observation in supplied
order, with role, Task ID and target as `specialist_observations` for the Lead.
It does not rank, truncate or impose per-observation cardinality or text-length
quotas. Existing applicable transport, source-read and execution bounds remain
in force; the adapter does not implement a separate evidence store or automatic
chunk retrieval. Validation checks shape, unique observation identity, regular
source-file identity and actual line bounds on the frozen commit or workspace,
not claim truth or proof of inspection. Directories, symlinks, unavailable or
non-line-oriented source, and out-of-range lines cannot support an observation.
An absent field remains compatible with older specialists; the Lead still
investigates material gaps. `assessed_obligations` retains its Specification-only
meaning. No new finding, verdict or gate.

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
