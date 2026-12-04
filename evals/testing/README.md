# Test Generation Behavioral Evaluations

These cases evaluate the generation of tests and direct TDD, not Testing Review. Use authorized isolated fixtures and the specified canonical command. Give the host only the input and source context, not checks or expected scoring. Preserve actual test edits, invocation/diagnosis traces, test outputs, accepted oracle and plan/scope evidence. Compare independent baseline and candidate sessions with the same model, fixture, budget and permissions. In the direct TDD case verify that the Testing Rule is applied even without specialized delegation. A test file or structural check does not establish actual test execution or correct behavior.

```sh
python3 scripts/requirements_evals.py --catalog evals/testing/cases.json
```

Supply `--observations` with independently assessed trace evidence using the existing evaluator; absent observations are incomplete.
