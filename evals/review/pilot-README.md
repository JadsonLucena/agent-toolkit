# Blind Review pilot fixtures

All 78 rubric cases in general Review (40), Security (15), Architecture (6),
Design critique (5) and Lead orchestration (12) catalogs now have materializable source or proposal
fixtures and evaluator-only witnesses.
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
assessment remain unexecuted. Design cases freeze actual proposal and source documents; their witnesses verify
source facts, not design approval or critic independence. For DRP-05 the claimed
same-session approval is explicitly synthetic input. Follow the actual host
protocol in [Design critique evaluation](../design/README.md); never substitute
fixture content for observed runtime events. Lead fixtures supply concrete code, obligations and neutral experiment setup;
actual specialist replies, delegation, and reconciliation still require host
observations. LEAD-01 and LEAD-05 materialize identical Git revisions for paired
mode comparison. LEAD-06 creates three commits and an initially pinned moving
ref; only the evaluator advances it after the required actual observed event.
The builder's host_input is evaluator setup, not a blind reviewer prompt.

The RV-REF cases include a wrong-symbol recipe, an incomplete migration with a parse failure and an unchanged compatible local refactor control. Their witnesses test actual behavior and observed source facts, not host selection, executed recipe provenance or reviewer verdict.

The AC-REV fixtures cover individual acceptance evidence with green tests, a restricted source and prior assessment, recovery from an external defect, and direct review without tracker write authority. Witnesses establish source facts and observable behavior; the host must still demonstrate the review and post-review handoff.

The RV-ICR fixtures exercise two unreviewed commits after a prior target, a real rebase with a changed base, and changed authorization/mitigation assumptions. The builder exposes actual intermediate, followup and prior-base identities as applicable. Use the returned host_input only as evaluator setup; retain actual validated Review records through a trusted host path rather than manufacturing trusted receipts. Witnesses verify source behavior at pinned revisions; they do not establish agent execution, cumulative verdicts or gate independence.
