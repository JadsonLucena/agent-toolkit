# Round 2 — Execution capability recommendation evaluations

[Capability Profiles](../../adapters/execution/README.md) calculate a
**recommendation**, not a selected model. The 17 cases in [cases.json](cases.json)
are portable behavior rubrics. A real host must invoke an already-authorized
Command, inherit the Round 1 choice and (only in automatic mode) consult the
reference policy for the current task. No additional choice prompt is allowed.

## Structural CI (not runtime evidence)

```sh
python3 scripts/requirements_evals.py --catalog evals/execution/cases.json
python3 -m unittest tests.test_capability_policy -v
```

The catalog check verifies only fixture structure and check semantics.
Unit tests validate the pure Python resolver, not task signals, provider
availability, host invocation or model quality. In the absence of an actual
host run, every behavioral case is `INCOMPLETE` / **NOT_MEASURED**.

## Host study (later integration)

Use an isolated, synthetic workspace and a **verified, supported** Round 1
execution handoff. Record installed plugin SHA, host version, source/trace
references, chosen mode, Command/Agent identity, task evidence, policy
version, recommendation, actual delegate/host events (if any), and host
capability status (`observed`, `unsupported`, `unverified`). A
self-reported model name, a generated preference or this catalog does not
prove the host applied any parameter.

Run independent reviews of task classification, prohibited re-prompts,
untrusted evidence, plan/permission boundaries, and unaffected Review
R0-R3 specialist activation. No production data or private transcripts
should be committed.

```sh
python3 scripts/requirements_evals.py --catalog evals/execution/cases.json \
  --observations /path/to/real-host-observations.json
```

Round 3 is responsible for host model discovery and concrete mapping; Round 4
for escalation after diagnosed failures. Neither is implemented here.

## Round 3 — Native-first model resolution

MS-R3-01–MS-R3-20 exercise candidate eligibility, official host delegation,
consent semantics v1/v2, missing effort, stale inventory, provider allowlists,
cross-session evidence, substitution conflicts and preservation of Review,
Design and Git boundaries. Validate structure with the same catalog command;
**no host behavior is proven** by CI. Fixtures use fictional model identities
and attributed mock evaluations; these are **not** claims about real model
performance or availability.

The optional [native host resolution](../../adapters/execution/native-model-resolution.md)
is a deterministic reference implementation. Its Claude Code builder emits
documented `Agent` call parameters but does not invoke the host. The
isolated real-host pilot remains NOT_MEASURED until source-authenticated
native Agent requests and execution observations exist.
