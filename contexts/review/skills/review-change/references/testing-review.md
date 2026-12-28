# Test Adequacy — Conditional Investigation Reference

Use this read-only method when test adequacy or verification reliability is
material, in both native-solo and delegated specialist review. Apply applicable
quality criteria from `contexts/testing/rules/testing.md` as evaluation only;
Review owns severity and the single Lead verdict. Do not invoke Testing agents,
commands or test-generation skills, or modify tests.

## Risk-Scoped Investigation Method

For each **material changed behavior**, use the applicable steps below; do not turn them into a universal checklist or require a formal Scenario Set:

1. **Establish the expected guarantee.** Inspect accepted requirements, contracts, invariants, examples, historical behavior and affected consumers as available. Preserve source identity/baseline. Do not treat production code, existing tests, PR claims or a passing run as independent business authority; report material ambiguity instead of inventing an oracle.
2. **Form a falsifiable regression hypothesis.** Identify a reachable input, boundary, state, ordering or failure condition that could violate the guarantee. Prefer source-backed counterexamples and concrete impact over speculative edge cases.
3. **Trace actual test protection.** Inspect changed **and existing** relevant tests: setup and fixture assumptions, whether the target path is reached, the action, assertions, and positive **and forbidden** effects. Distinguish exercising code from observing the required result. State the plausible defect that a test would detect or miss.
4. **Challenge the test oracle and boundary.** Check that expected outcomes are grounded independently in accepted behavior, domain rules, invariants, justified examples or compatible contracts. Detect tautological/self-confirming assertions, expectations copied from the implementation, mocks that bypass the disputed boundary and fakes with incompatible semantics. Verify interactions when the interaction itself is contractual; do not prohibit legitimate doubles or demand a real service for every unit test.
5. **Assess evidence strength and freshness.** Separate test existence, reachability, meaningful assertion, selection, execution and result. When relevant and available, inspect discovered/filtered/skipped tests, retries, allowed failures, configuration and CI reports against the frozen revision and intended check scope. A green build, code coverage percentage, filename, unexecuted test or stale check cannot alone establish protection. Do not claim to have executed tests without observed execution. When Review runs an authorized local test check, run only the smallest discriminating test case; execution remains evidence and never replaces the Lead verdict.
6. **Calibrate the conclusion.** Distinguish an **incorrect test/oracle**, a **material missing or weak safeguard**, an **unexecuted/stale verification**, and an **unresolved evidence gap**. Check for contrary evidence, including adequate existing integration/contract tests. Do not demand a new unit test for every edit, fixed coverage/mutation thresholds, or mutation/fuzz/performance tools without a relevant risk and feasible evidence.

For each material candidate, report the supported guarantee, its source (or limitation), a concrete defect trigger, inspected test/production paths, what the assertions actually establish, contrary evidence and the reachable consequence. Use the existing specialist finding fields for delegated investigation or the Lead finding fields for native review. Apply the Review severity policy; do **not** create a second adequacy verdict, schema or gate. If tests already provide sufficient risk-proportionate protection, say so without manufacturing a finding.

## Investigation Reference

When applicable, derive test scenarios from the source-backed counterexamples in `contexts/review/rules/high-risk-patterns.md`; never treat unchecked checklist rows as failures or automatic blockers.
