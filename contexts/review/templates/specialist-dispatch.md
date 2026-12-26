# Specialist Dispatch — Portable Template

This is a neutral task description. Host adapters translate its contents to their
own task APIs; this template never requires a particular IDE, model or provider.

## Frozen identity

* `review_id`, `repository`, `target` (base/head SHA or workspace fingerprint)
* `risk_profile` (cumulative), `round_risk_profile`, `round_concerns`, `role`, `changed_files` (full verdict inventory), `output_language`
* `review_required_files` (current required verdict paths), `additional_investigation_files` (delta paths outside the verdict inventory), and the frozen continuity plan when applicable
* Inspect that round's modified impact, invalidated dependencies, and open finding anchors; prior findings are leads only
* `read_only=true`, relevant acceptance criteria when available

## First-pass assignment

The Lead supplies verified scope and applicable requirements, **not the Lead's
candidate findings or hypotheses**. Inspect actual source and affected consumers
independently, and confirm the same head SHA and target identity. Return actual
verdict-path inspection in `reviewed_files`, additional inspected delta/dependency paths in
`additional_inspected_files`, and revision-qualified material observations when
needed; no reused coverage, approval or final verdict.

For each issue include `finding_id`, `location` (file:line), `claim`,
`trigger`, `evidence`, `consequence`, `severity` and `confidence`.
Declare uncertainties and targeted cross-lens `relay_requests` separately.
When useful, return material `material_observations` under the Specialist
Evidence Contract, including relevant observations without a finding. Cite
inspected source locations, distinguish assumptions and limitations, and order
observations by decision relevance, potential impact and shared dependencies.
Preserve distinct material observations rather than fitting arbitrary quotas.
If an established resource constraint applies, follow that contract's
prioritized disclosure, evidence retention and explicit uncertainty policy.
Never write "see previous message" or refer to missing transcript content.

The separate verifier receives candidate IDs after the first pass and must
inspect source independently, not merely report agreement.
