# Testing Review — adversarial evaluation fixtures

This catalog is a **benchmark specification**, not evidence that an LLM/agent passed. It tests whether the read-only `testing-reviewer` can identify weak or deceptive test evidence while avoiding unsupported defects, fake gates and compulsory new tests.

- [testing-cases.json](testing-cases.json): 18 source-backed cases (13 deficiencies, 4 adequate controls, 1 ambiguous source authority), each with an independent evaluation rubric.
- [build_testing_fixtures.py](build_testing_fixtures.py): creates a new, disposable two-commit Git repository for Review, or a single authorized snapshot for supported test-generation cases; refuses to overwrite an existing directory.
- `tests/test_review_testing_evals.py`: runs the sample green suites on both revisions and checks independent behavioral witnesses; also validates a skipped test, order-dependent test and stale CI artifact.

## Run the deterministic fixture checks

```sh
python3 scripts/requirements_evals.py --catalog evals/review/testing-cases.json
python3 -m unittest discover -s tests -p 'test_review_testing_evals.py' -v
python3 evals/review/build_testing_fixtures.py --case TR-02 --out /tmp/engcraft-testing-evals
```

Each witness run uses Python's `-B` mode to avoid timestamp-based bytecode cache reuse when switching rapidly between similarly sized Git revisions. The builder returns the exact `base_sha`, `head_sha` and repository path. Run `/review/code-review` against that frozen diff in an authorized host. Assess the specialist's actual evidence and the Lead's output, not just the test name or terminal exit code.

TR-09 coordinates the competing read or real mutex contention with explicit events; timeouts and worker exceptions are errors, not evidence of a lost update. TR-11 checks a committed row via a second SQLite connection before any caller-side commit; a regression test removes the commit and requires both checks to fail.

TR-14 and TR-15 contrast a green success-only suite with an independently asserted failure/retry inventory property; the defect witness fails on consumed stock, while the protected counterpart observes both stock and journal effects.

TR-16 holds a green suite with three independently witnessed acceptance omissions, so finding two accurately is not adequate recall. Apply its evaluator-only staged recovery setup separately from aggregate blind recall; do not credit the recovery criterion on a complete initial discovery or without authentic partial-pass and verification evidence. TR-17 is test-only: both production snapshots are healthy, but a hidden valid authorization mutant is killed by the original tests and survives the weakened head tests. The deterministic fixture test checks both results against the same mutant and restores the disposable tree. Reuse this ground truth for test generation via shared fixture references, not copied fixtures. TR-18 changes a single shared refinement predicate: the independent witness requires both direct/composed reuse failures while preserving the independently guarded control. It evaluates bounded propagation of a verified cause, not global scanning.

For a blind discovery experiment, pass `--blind` to the builder; the evaluator
witness is excluded from both Git commits. The existing project test suite
remains visible. Keep the evaluator-only catalog and witness outside the review
session. Use the default builder only for evidence-assisted experiments; do
not pool their results with blind runs. Both builders share the local Git
materializer and produce reproducible revision identities for identical inputs.

## Evaluate observed model behavior

Capture complete, genuine agent output and tool actions for each fixed case. Have a separate evaluator review the transcript against each `presence`/`absence` rubric. Use the existing evaluator:

```sh
python3 scripts/requirements_evals.py --catalog evals/review/testing-cases.json \
  --observations /path/to/testing-observations.json
```

An empty observation set is **INCOMPLETE**, never a pass. The executable witnesses establish *fixture ground truth*, not the ability of an LLM to recognize it. Apply the [shared effectiveness pilot](../testing/README.md#test-effectiveness-pilot-shared-ground-truth-and-independent-assessment) to measure discovery/verified recall, false positives, false PASS and cost without duplicating ground truth, before claiming improved detection or any numeric performance score.

## Safety and scope

Fixtures contain only synthetic inputs, Python standard-library tests and local Git operations. They do not contact live services, run production payments, modify an existing case directory or invoke an AI provider. No new Review gate, mandatory Test Engineer workflow, universal coverage threshold or vendor-dependent adapter is introduced. Missing requirements and ambiguous sources are not fabricated into test oracles.
