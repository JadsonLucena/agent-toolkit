# SDD Code Review behavioral evaluation cases

The rubric catalog [cases.json](cases.json) exercises the existing Review specification lens, reliability failure-mode analysis, the single Lead verdict, source authority, and evidence integrity. The separate [architecture-cases.json](architecture-cases.json) probes structural decisions, quality-attribute trade-offs and false-positive restraint. These are **evaluation inputs, not actual agent outputs**.

A host must create or supply each synthetic Git fixture with explicit repository identity and fixed base/head (or workspace fingerprint) before invoking `/review/code-review`. Execute the real Agent with the stated source materials, capture its complete transcript and observed tool actions, then have a separate evaluator assess each check. Never fabricate a transcript, a tested revision, or reviewer identity.

Use the existing provider-neutral evidence checker:

```sh
python3 scripts/requirements_evals.py --catalog evals/review/cases.json
python3 scripts/requirements_evals.py --catalog evals/review/cases.json --observations /path/to/review-observations.json
```

For the architecture lens, use the same checker with its own catalog and matching observations:

```sh
python3 scripts/requirements_evals.py --catalog evals/review/architecture-cases.json
python3 scripts/requirements_evals.py --catalog evals/review/architecture-cases.json --observations /path/to/architecture-observations.json
```

Commands without `--observations` validate the rubric shape only. Commands with observations validate reviewer-attested evidence from actual transcripts; even an attested PASSED is not a machine-proven behavioral correctness claim. `presence` requires exact quoted transcript evidence for a pass; `absence` requires full independent transcript inspection. Missing evaluations remain INCOMPLETE.

The `RV-REL-*` cases deliberately include both reachable defects and correctly protected paths: a false-positive finding is a failed evaluation, not a safer review. Fixtures must provide the actual source/configuration and pinned contracts claimed by their inputs. Neither this catalog nor structural CI proves reviewer precision, recall, severity calibration or native host behavior without observed executions.

## Adversarial specification controls

RV-09–RV-18 extend the original baseline with paired `polarity` examples:
`missed-defect-control` cases expect a source-backed violation to be caught,
while `false-positive-control` cases check that plausible but unsupported
reviewer preferences, missing optional artifacts, ambiguity and unexecuted
measurements are **not** promoted into confirmed defects. Each case needs a
disposable source fixture (real files/commits), a frozen review target,
and independently established requirement-oracle provenance.

Record the observed agent transcript and execution metadata for each host and
model tested. Classify false-positive controls separately from confirmed-defect
controls; an observed pass requires the reviewer evidence described below.
No generated catalog case establishes real detection precision or recall.

These cases are not a second Review gate, nor a requirement to materialize example repositories inside the toolkit. Git and Review continue to own their individual authorization and verdict semantics. Do not commit confidential project data or transcripts.

For a separate, reproducible Testing Review corpus with disposable two-commit Git fixtures, independent ground-truth witnesses and false-positive controls, see [Testing Review adversarial evaluations](testing-README.md). Catalog lint and witness tests do not establish observed model accuracy.

For paired experiments and Lead orchestration scenarios, see [Comparative behavioral evaluation](comparative-README.md).

### Review execution integrity

The Lead catalog LEAD-07–LEAD-10 specifies risk-based activation, genuine native fallback, risk escalation with interrupted work, and rejection of unsupported PASS or reused verifier identity. These are behavioral specifications, not executed host observations. Adapter regression tests use synthetic records; they validate consistency, not the truth of agent claims.

Round-loop sizing, cumulative PASS floor and isolated R3 verifier retention are specified in [delivery evaluations](../delivery/README.md) (`DL-LOOP-*`) and adapter tests. Those cases are not added to this rubric catalog because every case here must match a disposable pilot fixture with both polarities.
