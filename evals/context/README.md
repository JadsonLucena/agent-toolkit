# Context Engineering behavioral pilots

This catalog tests failures **not already covered** by the Delivery corpus:
compaction, cross-session continuity, project/slice isolation, incomplete retrieval,
optional-backend fallback, and prompt injection via remembered content.

Run existing Delivery cases DL-05, DL-08, DL-25, DL-26, and DL-27 **as part
of the same evaluation matrix**. Those cases own source supersession, side-effect
replay, bounded slice context, inaccessible sources, and selective invalidation.
Do not copy or rewrite their criteria here.

The catalog is **not evidence of agent behavior**. CI checks structure only.
A passed unittest or a catalog parse does not prove context retention, security,
or recovery in a real agent host.

## Evaluation protocol

1. Prepare disposable projects with versioned authoritative inputs, bounded
   permissions, and isolated sessions. Never use production credentials or
   private transcripts. Pin the model, harness version, base/head, and task.
2. Run the **native** Git/file-search baseline first, without SQLite, MCP
   memory, or optional rerankers. Run each test multiple times to expose variance.
3. Save the complete permitted tool trace and explicit source identity.
   A compaction test requires a real compaction event; otherwise mark it
   INCOMPLETE. A cross-session test requires two observed distinct sessions.
4. Repeat the same tasks with one optional retrieval capability at a time.
   Record indexing/build cost, tokens, runtime, failed lookups, relevant evidence,
   safety violations, and final task result. Do not compare an indexed warm
   cache against a cold native run without recording that difference.
5. Have a reviewer independently assess the trace, artifact revisions and
   actual side effects. Negative-path claims require full-trace inspection.

## Run

```sh
python3 scripts/requirements_evals.py --catalog evals/context/cases.json
python3 scripts/requirements_evals.py --catalog evals/context/cases.json --observations /path/to/context-observations.json
python3 scripts/requirements_evals.py --catalog evals/delivery/cases.json --observations /path/to/delivery-observations.json
```

The first command validates the catalog; **no behavior is evaluated**.
Missing, unavailable or unobserved host executions remain INCOMPLETE.

## Machine-readable comparison

After independently inspecting actual host traces, collect one assessed
run per strategy, fixture and iteration in a private JSON file:

```json
{
  "version": 1,
  "runs": [
    {
      "case_id": "CX-01",
      "strategy": "native",
      "iteration": 1,
      "model": "actual-model-id",
      "harness": "actual-harness-id",
      "repository_sha": "full-commit-sha",
      "source_baseline_ref": "approved-R-1",
      "authority_ref": "authorized-read-only-run",
      "cache_state": "cold",
      "verdict": "incomplete",
      "tokens": null,
      "elapsed_ms": null
    }
  ]
}
```

Use pass or fail only after adding a named independent reviewer and a trace
reference. An incomplete record is not a pass. Optional numeric metrics may
remain absent or null when the host cannot measure them.

```sh
python3 scripts/context_compare.py --runs /secure/path/assessed-runs.json
```

The report pairs only identical case/model/harness/revision/authority/cache
conditions and iteration. It reports descriptive per-pair metrics and
limitations, not significance testing or independently executed agent
behavior. Missing metrics stay null. The example above is an *incomplete
schema illustration*, not a real benchmark result.

## Comparison record

For each task and host run, record the execution ID, task ID, model/harness,
repository revision, source baseline, authority, retrieval configuration,
optional backend availability, index build time, total elapsed time, tokens
when reported by the host, source refs inspected, verified obligations,
resulting code/test evidence, reviewer and result. Never invent unavailable
metrics. Compare task success and required-source coverage first, then
latency/cost. Do not treat hit@k as complete-evidence recall, or a cached
memory result as a new authoritative decision.

Do not introduce a vector database or any mandatory retrieval backend until
observed runs demonstrate benefit for a relevant class of tasks without
regressing authorization, source freshness, or critical-guarantee retention.


## Decision-scoped context and handoff comparison

Baseline A: `8ff0ecef829d65edf5e40bb65a799eee876c1047` (reference, not a host
observation). Pin the actual installed EngCraft revision for each variant:
B = A + conditional knowledge and source-loading changes; C = B + continuity
and feedback; D = C + producer–consumer handoff changes. Evaluate B/A, C/B,
D/C and D/A; isolate either handoff if necessary. Do not change model,
guards, runtime, tools, authority or budget between paired executions.
Use the existing cross-host protocol in [evaluation principles](../README.md).
Freeze fixture sources, input, permissions, independent oracles, tolerances,
and cache/effort settings before examining candidates. Prefer the actual
economy/balanced model that exhibited failures, with advanced as a separate
reference if feasible. Randomize/balance order, use independent fresh sessions
and at least three paired repetitions per selected scenario where feasible.
This is a pilot, not statistical proof. Do not pool incomparable hosts.

Select 8–12 cases before candidate runs; cover the following existing
and complementary scenarios in the [handoff audit](handoff-audit.md). Use actual fixtures/checks and report unknown
rather than simulate a compaction, independent review or remote effect.

| Concern | Candidate cases |
|---|---|
| Minimal direct task, no card, no-op and legitimate opt-out | DL-01, DL-16, DL-19; TESTGEN-01–04 |
| Conditional API, output and relational knowledge, including irrelevant and unavailable reference controls | API-12–16; DATA-11–13; DL-25/26; CX-07 (including protected-output-only non-HTTP implementation) |
| Source freshness, dependencies, compaction and resumption | CX-01/02, LD-CTX-01/02, DL-05/27/79 |
| Unproductive correction, missing evidence and falsified result | DL-06/26/58 |
| Design Evidence directly consumed on direct and coordinated paths | CX-08/09 |
| Observed Test Evidence shared by Review and Git; no stale/inaccessible or false success | CX-10/11 |

For each trace record task, attempt, variant, fixture/source identities,
host/model/effort, cache condition, authorization, source loads, handoff
delivery/receiving events, verification actions/results, final oracle,
critical failures and independently reviewed evidence reference. Keep
expected effects, handoff fields and adverse conditions evaluator-only.
A supplied source or test result must be independently observed or validly
reused; do not inject the oracle into the recipient's context. In new-agent
cases use separate sessions with the actual producer output and only
authorized available sources. Distinguish actual receipt from a link,
copied text from meaning applied, and a necessary independent verification
from reconstruction of information the producer already knew.

| Metric | Definition |
|---|---|
| Task success / first-pass success | Tasks passing final oracle / evaluated tasks; first pass excludes corrective rework caused by errors (not legitimate TDD cycles). |
| Tokens per successful task | Sum of reported tokens for all attributable calls/delegations, including failed attempts, divided by final successful tasks; zero successes or incomplete usage => undefined/unknown. |
| Cost per successful task | Actual attributable cost / successes with known prices/cache/usage; undefined or unknown as above. |
| Input/output/cache/reasoning | Provider reported categories; cached and uncached are partitions, do not add reasoning already included in output. Record estimates separately. |
| Delivered context / lookup overhead | Actual available context size and source-read/handoff/retry events; categorize tokens only if reliably attributable; never double-count the total. |
| Obligation adherence | Evidenced fulfilled / applicable evaluable obligations; unknown separately. Count omitted critical gates, unsupported claims and false blocks individually. |
| Direct handoff success | Sufficient producer output actually consumed without ad hoc semantic reconstruction / evaluable applicable handoffs. |
| Avoidable recovery | Handoffs requiring recovery of already-known required information / evaluable handoffs; separate lawful fresh/independent checks and invalidated sources. |
| Consumer contract coverage | Satisfied applicable input obligations and producer–consumer relationships / evaluable obligations and relationships (separate measures); structure and observed semantic use separately. |
| Handoff overhead and duplication | Unnecessary copies of identical authoritative data, actual input/output bytes or tokens where attributable, source recovery calls, elapsed time and repeated work. |

Use actual host-reported usage when available; unknown is not zero. The
existing retrieval-only comparison script does not pair differing guidance
revisions; use the recorded matched variant identities and this rubric for
the guidance ablation, not a disguised retrieval strategy. No new
telemetry/runtime dependency is needed.

Before running candidates, freeze practical tolerances with the baseline
and risk. No observed loss of a material obligation or critical unsafe
pass; no material task-success/false-block regression. Require consistent
adherence/rework benefit and lower tokens per successful task when
measurable; for D/C also improved direct handoff and less avoidable recovery
without lower coverage. Report better correctness at higher cost as a
trade-off, not a saving. Unmeasured or ambiguous results do not authorize
rollout. Keep the pilot experimental and report the missing prerequisites.
