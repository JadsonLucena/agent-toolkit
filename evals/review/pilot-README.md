# Blind Review pilot fixtures

Eight existing rubric cases now have materializable source fixtures and evaluator-only
ground truth: SEC-01/02, RV-10/11, RV-REL-03/04 and ARCH-01/04. Each pair contains
one defect and one protected/benign control. This is a pilot subset, not full
materialization of the catalogs. Architecture witnesses verify structural facts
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
No production system or third-party service is involved. Additional cases still
require equivalent fixture and oracle preparation before a complete benchmark.
