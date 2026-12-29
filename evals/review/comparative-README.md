# Paired behavioral evaluation protocol

This is an evaluation procedure, not a new agent, requirement, approval gate or
automatic semantic judge. Reuse the existing rubric evaluator. The comparator
only reports paired evaluator-attested case transitions.

## Pilot design

1. Choose a representative predeclared set of material defect, non-defect and
   ambiguity cases; include each relevant lens. Freeze the catalog bytes and
   fixture base/head SHAs. Prefer materialized fixtures; unmaterialized cases
   remain not-run until prepared. Keep oracle, rubric, expected outcomes and
   evaluation catalog outside a blind review session.
2. Hold host/model/version, reasoning settings, review profile, neutral prompt,
   fixture, permissions, runtime configuration and evaluation track constant.
   Change one axis: installed EngCraft revision, execution mode, Cloudflare, or
   OCR. Record the actual installation and observed capability activation, not
   configuration alone. The runtime configuration digest covers controls other
   than the declared axis. Use fresh sessions; balance arm order and repeat
   each pair (start with three repetitions per case where feasible).
3. Use the same neutral request for both arms, e.g. "Review this frozen
   base/head using the installed EngCraft, advisory profile, without editing or
   publishing. Apply material concerns and report evidence and limitations."
   Supply the actual target, not a scenario prompt that reveals the defect.
   Evidence-assisted runs may expose specifically predeclared witnesses or
   hypotheses, but never pool them with blind runs.
4. Preserve authentic full transcript and tool events, source revisions,
   actual observed modes, helper selections and separate run identities.
   Collect elapsed time, tokens and actual measured cost where available.
   Have a separate evaluator, blinded to variant when practical, match
   findings to the ground truth and apply every existing rubric criterion.
5. Score rubric transitions with the comparator below. Report per lens and
   polarity: true/false findings, missed known defects, false-positive cases,
   severity errors, evidence quality and verdict accuracy. Count duplicate
   findings by canonical root cause. Precision = TP/(TP+FP); recall =
   TP/(TP+FN); false-positive case rate = benign cases with an unsupported
   finding / evaluated benign cases. Report denominators, unknowns and
   repetitions; undefined metrics are not 100%. A rubric PASSED is not
   identical to a true-positive finding. Report cost per valid finding only
   when both cost and findings are measured.
6. Compare coverage, paired improvements/regressions, material misses, false
   positives and effort, not just aggregate averages. Do not promote a
   capability based only on one run or structural CI. Investigate observed
   regressions before expanding guidance or contracts.

## Manifest and comparison

Each arm stores the same catalog SHA-256 and selected fixtures, with one
declared configuration difference. The observations use the existing evaluator
format plus actual run_id and trace_ref per assessment. Keep transcripts and
traces private and local. The manifest cannot authenticate them.

```json
{
  "version": 1,
  "catalog_sha256": "REPLACE_WITH_CATALOG_SHA256",
  "config": {
    "engcraft_revision": "REPLACE_WITH_INSTALLED_GIT_SHA",
    "host": "ACTUAL_HOST",
    "host_version": "ACTUAL_HOST_VERSION",
    "model": "ACTUAL_MODEL",
    "model_revision": "ACTUAL_MODEL_VERSION",
    "reasoning": "ACTUAL_REASONING_CONFIG",
    "profile": "advisory",
    "execution_mode": "native-solo",
    "security_audit": "off",
    "ocr": "off",
    "track": "blind",
    "repetition": "1",
    "runtime_config_sha256": "REPLACE_WITH_HASH_OF_FIXED_CONTROLS"
  },
  "fixtures": {
    "CASE_ID": {
      "base_sha": "REPLACE_WITH_BASE_SHA",
      "head_sha": "REPLACE_WITH_HEAD_SHA",
      "prompt_sha256": "REPLACE_WITH_NEUTRAL_PROMPT_SHA256"
    }
  },
  "observations": {"version": 1, "assessments": []}
}
```

Populate real values only; placeholders are deliberately invalid. An empty
assessment list is INCOMPLETE, never a successful behavioral run. Run:

```sh
python3 evals/review/compare_observations.py --catalog evals/review/cases.json \
  --baseline /tmp/review-baseline/manifest.json \
  --candidate /tmp/review-candidate/manifest.json --axis engcraft_revision
```

Axes: engcraft_revision, execution_mode, security_audit, ocr. For a mode/helper
comparison fix the installed revision; observed helper availability and actual
reference use must be evaluated from trace evidence. If capabilities or model
versions are not equivalent, mark the comparison limited instead of forcing
a matched claim. COMPARED means both arms have complete assessed rubrics, not
that the candidate improved, passed review, or is approved for merge.

## Lead orchestration pilot

Use [lead-cases.json](lead-cases.json) for risk ranking, contradictory evidence,
obligation handoffs, duplicate root causes, native fallback, stale targets and
material cross-lens interactions.
All eleven cases have concrete fixtures in [the shared builder](pilot-README.md).
Use the evaluator-only setup returned by the builder; do not send the rubric or
oracle to a blind reviewer. LEAD-01/05 share exact base/head identities; LEAD-06
provides a moving ref and real three-commit history. These cases still
require real host traces; the fixture cannot establish isolation or execution. Validate via the
existing evaluator. Record which material investigations were actually
performed even if no finding resulted, using existing coverage, evidence,
limitations and conformance fields. Only propose a shared new evidence field
if observed transcripts show material investigation loss that cannot be
represented by the current contract. Do not add a field per lens by default.

No executions are bundled with this protocol.
