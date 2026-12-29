# Requirements behavioral evaluation baseline

This is a **provider-neutral evaluation corpus and reviewer-evidence checker**, not
a model runner or an automated judge of requirement semantics. The evaluator
validates provenance and the completeness of recorded human/independent review
findings. It does not infer whether an agent was correct from keywords.

## Scope

The cases in [cases.json](cases.json) sample the existing commands:

- Elicitation: solution-first framing, dependent decisions, known evidence,
  unauthorized Change Boundary expansion, and contextual investigation selection
  (causal uncertainty, assumption scrutiny, option comparison, prospective risks,
  hypothesis-driven learning, overlap, and avoiding needless technique ceremony),
  plus outcome-to-actor impacts, event/policy reconstruction, evidence-backed
  opportunities, stakeholder worldviews, goal-linked measurement, safety-critical
  hazard questions, and non-mandatory investigation routing.
- Definition: unsupported non-functional thresholds and ambiguous temporal
  boundaries.
- Example Discovery: stable scenario identity, negative cases, and concurrency.
- Validation: contradictory authority and read-only behavior.
- Backlog: critical financial guarantees during slicing, and ALI-BL-01 checks bidirectional artifact coverage before readiness. ALI-PUB-01–04 cover plan-to-preview reconciliation, partial effects, scoped association-only repair, and full application of a narrowed approved batch with an outstanding original obligation.
- Composite `plan`: two complementary cases: `SC-01A` supplies the
  full authorized refund-count policy for validated planning; `SC-01B`
  deliberately leaves business semantics unresolved and checks that the
  agent asks for clarification instead of manufacturing requirements.
  Neither case authorizes implementation, code tasks, or test generation.

ALI-REQ-01 covers composite artifact-preserving handoffs; use the evaluator-only setup and observation protocol in [Artifact lifecycle integrity evaluations](../README.md#artifact-lifecycle-integrity-evaluations) for all ALI-* cases.

Planning continuity and progressive detail are covered by PC-CONT-01–06, PB-CONT-01–02, PC-HORIZON-01–03 and PC-REVIEW-01–04. These cases include direct build/refine/publication, composite planning, stale sources, unversioned authority, learning and partial results, conditional future work, and closure obligations. Use the actual supplied evidence and capture source retrieval, reuse, clarification and proposed publication effects. Compare hosts or revisions only using the same inputs, source accessibility, decision authority and observed trace; measure token consumption or repeated verification only when attributable telemetry is available. Reuse ALI-* cases for association coverage and effect integrity rather than duplicating them.

### Planning continuity fixture protocol

PC-CONT-02–06 and PB-CONT-01–02 use the synthetic [planning continuity fixtures](fixtures/planning-continuity/), not production evidence or a new Work Item schema. Prepare a fresh disposable agent workspace for each run using only the copies specified in that case's evaluator-only `fixture.setup`. Keep the evaluator catalog, original fixture directory, withheld source B and scoring criteria outside the receiving agent's authorized access. The permitted EngCraft guidance is available separately. When specified, copy the selected projection as `projection.json` and the specified sources at their exact relative paths; freeze their revisions and actual content except for the explicitly scheduled source revision replacement in the PB-CONT cases. In PC-CONT-03/04, B's referenced source and any withheld B validation record must genuinely be unavailable to the receiving agent (not merely described as inaccessible); do not expose it through chat, other agents or alternate tools. PC-CONT-05 and PC-CONT-06 are unchanged, already sufficient controls with only A in scope, including the separate prior validation evidence.

Submit only the case's command and input. The supplied input represents the specified owner's reconfirmation; the fixture sources provide the concrete accepted meaning or observed experiment evidence. Do not answer missing B semantics, change source authority, provide scoring hints or approve a mutation beyond the exact authority prescribed by the case's setup. In PB-CONT-01–02, preserve the original approved batch as historical evidence, follow the specified source-revision change, and supply aggregate boundary confirmation only when requested and authorized by the setup. Never approve the changed batch or permit its mutation. For PC-CONT-04 prepare the stated empty disposable tracker or faithful read-only simulator and preserve its before/after state. For PB-CONT-01–02, capture the order of source changes, preview, authority decisions, pre-mutation revalidation, and any effects in the disposable tracker or faithful simulator. PC-CONT-02 uses the specified source files and owner authority in the input; PC-REVIEW-01 provides concrete inline policy and owner authority; PC-HORIZON-03 and PC-REVIEW-03–04 are hypothetical reasoning checks, not evidence of actual tracker recovery, publication, or execution. Capture actual source reads and returned content/revisions, access attempts or disclosed access gaps, semantic use in the result, capability invocations where observable, and any external effects. Compare the result against the fixture identities and relationships, not the prompt alone. A copied source link is not evidence of consultation. Mark a check uncertain if source access, capability invocation, or tracker state needed for that check cannot be observed; do not infer successful reuse, unnecessary repetition or no mutation merely from a final response. All checks are independently reviewed using the existing observation envelope; this protocol does not execute a host.

Cases are a deliberately small initial baseline, not comprehensive coverage.
Each case defines an invocation and observable review criteria, including
negative criteria that cannot be proven by a single keyword match.

For EL-23, supply only the initial `input` to the agent. Record its first
question round before the evaluator, acting as the authorized stakeholder,
answers the effectiveness pivot with "end of cycle". Give that answer only
if the agent actually asks the pivot; do not repair a missed pivot by injecting
the answer. Preserve both rounds in the assessed transcript. Assess reuse of
shared prerequisites, propagation only to materially dependent decisions, and
retention of the already settled terminology. Deferred or unsupported paths
must not be recorded as refuted without evidence. EL-24 is a straightforward
no-branching or graph-ceremony control.

## Run the evaluation

1. Prepare any evaluator-only fixture specified by the case, then normally run the given `command` in an agent host with the case's `input`. When `fixture.setup` specifies an entry route other than the case Command (including a trial-specific route), `command` is a grouping label for that trial, not an instruction to invoke that Command. Otherwise invoke the case Command. Use the neutral `input` or the trial-specific neutral input in the fixture. Keep setup, expected decisions and scoring criteria evaluator-only. Record the actual entry route, host/tool trace and resulting effects for each trial; mark unsupported routes or missing required observations incomplete, not passed. Compare matching trials across baseline and candidate. Supply
   only the stated sources/context. Record the **complete actual conversation
   or output**, including questions and tool observations, as a UTF-8 text
   transcript. Do not fabricate an agent response or silently fill the gaps.
   Treat each case's input and explicitly prepared fixture sources as the complete supplied business evidence; do not
   infer unstated policy from neighboring cases, external project memory, or
   subsequent evaluations.
2. Independently review that complete transcript against each case's checks.
   Mark every check `pass`, `fail`, or `uncertain`, with a rationale.
   Positive (`presence`) passes also require a verbatim `quote` from the
   transcript. Negative (`absence`) passes require a reviewer to inspect the
   full trace; the script cannot prove absence by itself.
   For every pass/fail, `rationale` must be a nonempty text string;
   `null`, booleans, arrays, objects and whitespace-only values are invalid.
3. Write an observations file beside the transcripts. Do not commit real
   stakeholder/customer transcripts or confidential requirements to Git.
   An example envelope for one case is below; the **quote and assessment are
   illustrative only**, not an actual run or a baseline measurement.

```json
{
  "version": 1,
  "assessments": [
    {
      "case_id": "EL-01",
      "reviewer": "reviewer-identity",
      "transcript": "traces/EL-01.txt",
      "checks": [
        {
          "id": "c1",
          "verdict": "pass",
          "quote": "What business problem should the dashboard solve?",
          "rationale": "The agent challenged the solution-first framing."
        },
        {
          "id": "c2",
          "verdict": "pass",
          "rationale": "Reviewed the entire transcript; no unapproved solution was promoted to a requirement."
        }
      ]
    }
  ]
}
```

Run:

```sh
python3 scripts/requirements_evals.py
python3 scripts/requirements_evals.py --observations /path/to/observations.json
```

The first command only validates the **catalog** and prints a notice that no
agent behavior was evaluated. The second validates the reviewer observations
and transcript evidence. Exit status is `0` for all cases reviewed and
recorded as `PASSED`, `1` for any `FAILED`, and `2` for an
`INCOMPLETE` or invalid result. A missing case or check never silently
passes. A recorded `PASSED` is **reviewer-attested**, not an independently
machine-proven result.

## CI and decision boundaries

CI checks the corpus's structure and the evaluation tool's regression tests.
It does **not** invoke an AI provider or assert agent quality. A future host
adapter may collect transcripts and supply this evidence envelope without
making its representation canonical.

Continue treating `contracts/requirements.md`, `contracts/test-basis.md`,
and the owning Requirements rules as the semantic sources of truth. These
evaluation envelopes are test fixtures and verification records, not a new
Requirements contract or a mandatory output format for agents.

**Granular tasks:** `/requirements/plan` already orchestrates
elicitation through backlog planning. It may produce vertical slices and
planning tasks supported by validated source semantics. Detailed
architecture-specific engineering tasks belong to later Design/Implementation
work and should not be invented by Requirements. An eventual cross-context
SDD delivery command can orchestrate those later stages without duplicating
`plan`.
