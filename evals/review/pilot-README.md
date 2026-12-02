# Blind Review pilot fixtures

All 46 rubric cases in the general Review (26), Security (14) and Architecture (6)
catalogs now have materializable source fixtures and evaluator-only witnesses.
The corpus includes defects, protected/benign controls and cases where authority
or runtime evidence is uncertain. Witnesses verify factual observations, not
semantic compliance in ambiguous cases. Synthetic workflow files are inert and
must never be published or executed against a remote service. Architecture witnesses verify structural facts
and observable compatibility; they do not automate architectural judgment.

```sh
python3 evals/review/build_pilot_fixtures.py --case SEC-01 --out /tmp/review-fixtures
python3 -m unittest discover -s tests -p 'test_review_pilot_fixtures.py' -v
```

Keep the evaluation catalog and witness code outside the review workspace and
outside the model's available context. Supply only the frozen base/head, a
neutral review request, and accepted sources in the fixture. Do not pass the
catalog scenario, checks, polarity or expected answers to the reviewer. Use the
existing catalog to assess the actual observed transcript in a separate evaluator
context. Ground-truth witness execution is not agent execution.

The builder only writes a new disposable Git repository, not a PR or an approval.
No production system or third-party service is involved. The full source corpus is materializable; real host runs and independent
assessment remain unexecuted. Design and Lead runtime experiments have separate
inputs and evidence requirements.
