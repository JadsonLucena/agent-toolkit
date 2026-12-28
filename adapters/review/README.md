# Review Command Runtime Integration

Every Review execution must establish the host-neutral target and complete Git inventory **before analysis**, under `contexts/review/rules/code-review.md`. The optional executable reference integration is `adapters/review/run_review.py`, which calls `adapters/review/prepare_context.py` and sends its context to an approved host reviewer through **stdin**. The wrapper never runs a model itself or grants PR approval.

The runner requires explicit risk classification, source-backed `--risk-rationale`,
`--capability-evidence` and either observed isolated Task support
(`--task-capable` or `--isolated-subagents`) or `--no-isolated-subagents`.
Resolve these from the actual host and diff before invoking the examples;
`RISK`, `RISK_REASON` and `CAPABILITY_EVIDENCE` are caller-supplied facts, not
defaults. Native-only OCR selection does not disable required subagents.
`prepare_context.py` remains available for read-only inventory without a verdict.
`finalize` consumes the original frozen plan, actual material investigations and
review rationale. Older PASS records missing mandatory execution evidence are
not eligible for publication. With a verified prior round, `finalize` raises
`TeamPlanningError` instead of issuing a verdict when a new blocker lacks a valid
`round_eligibility`. Declare the basis that applies, or report the finding as
nonblocking when none does. The shared validator checks consistency, not
authentication of model/tool claims.

## Configure the host runtime

An authorized host may map its Review entry point to the reference runner below (the executable after `--` must be an approved reviewer that reads JSON context from stdin and returns review-evidence JSON on stdout). This integration does not, by itself, establish reviewer independence:

```bash
python3 /path/to/agent-toolkit/adapters/review/run_review.py \
  --repo . --from main --to HEAD \
  --risk-profile "$RISK" --risk-rationale "$RISK_REASON" \
  --no-isolated-subagents --capability-evidence "$CAPABILITY_EVIDENCE" \
  -- /path/to/approved-reviewer [reviewer-args]
```

For single-commit review use `--commit HEAD`; for workspace changes omit `--from`, `--to`, and `--commit`. Both `run_review.py` and `prepare_context.py` also accept `--no-ocr`. An optional native-only review:

```bash
python3 /path/to/agent-toolkit/adapters/review/run_review.py \
  --repo . --from main --to HEAD --no-ocr \
  --risk-profile "$RISK" --risk-rationale "$RISK_REASON" \
  --no-isolated-subagents --capability-evidence "$CAPABILITY_EVIDENCE" \
  -- /path/to/approved-reviewer [reviewer-args]
```

The logical `/review/code-review` Command is **canonical Markdown**, not a guaranteed host slash-command binding. Hosts may invoke this optional runner or implement the same mandatory preflight natively. A host that did not actually perform OCR-first preparation must not claim that it did; native review remains valid when the optional helper is absent.

## Deterministic execution matrix

| Input | Preparation before review | Native reviewer |
| --- | --- | --- |
| Default, OCR >= 1.9.0 and safe result boundary verified | `ocr --version`, `ocr delegate preview`, `ocr delegate rule` | Full review of all Git changed files, with OCR hints |
| Default, OCR missing/old/failing | Git inventory, OCR diagnostic | Full native-only review |
| `--no-ocr`, regardless of installation (including unverified OCR safety) | **Neutral Git scope only; no OCR import or process** | Native-only review within safely inspectable scope |

Before OCR delegation or native diff/context preparation, apply the canonical [Security Rule](../../contexts/security/rules/security.md) and its [safe evidence inspection reference](../../contexts/security/skills/investigate-vulnerability/references/safe-evidence-inspection.md). OCR rule resolution can return rule text; successful version/structure validation is not sanitization. Use OCR only when its inputs, outputs (including errors) and forwarded context can be inspected without exposing sensitive values to the model. Otherwise invoke `--no-ocr` and use authorized safe native metadata/sanitized evidence. If even native reading is unsafe, withhold that read and report the material gap under Review evidence rules; do not claim coverage or PASS from an unread required surface. This is a caller obligation, not a claim that the optional runner automatically enforces redaction.

The bridge uses OCR's **delegation** capabilities (file selection and rule resolution), **not a separate OCR LLM Code Review**. A host reviewer remains responsible for the entire native analysis, even of OCR-excluded test files, and supplies the final `PASS`, `FAIL`, or `INCOMPLETE`. An executable returning OCR hints cannot count as reviewed evidence.

## Team planning and isolated Task adapter

Before **any** Task spawn, the Code Review Lead classifies risk and supplies
separable concerns. The runner freezes the Git target including a SHA-256
workspace fingerprint when reviewing uncommitted changes.

Example for an R3 payment/authorization change with Cursor-like isolated Tasks:

```bash
python3 /path/to/agent-toolkit/adapters/review/run_review.py \
  --repo . --from main --to HEAD \
  --risk-profile R3 --risk-rationale "$RISK_REASON" \
  --capability-evidence "$CAPABILITY_EVIDENCE" \
  --concern correctness --concern reliability --concern security \
  --task-capable \
  -- /path/to/host-reviewer-with-task-api
```

Round 2+ dispatch may pass `--review-round 2` (or later), `--round-risk-profile`,
`--round-risk-rationale` and `--round-concern` so first-pass specialists follow
the current round. Later rounds require verified continuity; a first review
cannot declare `--review-round 2` to undersize the team. Later-round PASS requires successful prior reconciliation at finalization, evidence validation and the signed gate, even when every path is freshly inspected. Round 1 keeps
`--review-round 1` (the default) and requires round identity to equal the
cumulative identity. `--risk-profile` remains the cumulative floor and still
requires the isolated R3 verifier when that floor is R3. PASS material
investigations cover `cumulative_concerns`. When isolated tasks exist, a
still-reachable concern omitted from the first-pass round team is activated
before PASS and recorded in `floor_activations`. This includes a round concern
whose specialist was not dispatched because the round risk is below the
cumulative risk; a ranked cap omission at equal risk stays valid.

`--task-capable` asserts that the runtime supplies *isolated* subagents. Do
not set it for in-process function calls or ordinary subprocesses; doing so
does not create real subagents. In Cursor, each selected specialist is a
separate `Task` within one first-pass turn; the Code Review Lead relays
question/challenge to the same subagent via `resume`, or creates a new
narrow Task if resume is not supported. No direct sibling messaging is
implied. With isolated Tasks but no host-observed direct exchange, the
execution mode is `team-relayed`. `team-live` is permitted only when an
approved runtime audit proves direct peer request AND response delivery.

If more concerns are identified than the risk profile permits as specialists,
the Lead must supply an explicit **evidence-grounded ordering**, rather than
silently relying on the order of `--concern`. For example, an R2 change with
five concerns (capacity four) can include:

```bash
  --concern architecture --concern reliability --concern contract \
  --concern testing --concern correctness \
  --concern-priority architecture=1:Changed-service-boundary \
  --concern-priority reliability=2:External-side-effects \
  --concern-priority contract=3:Published-contract \
  --concern-priority testing=4:Cross-boundary-tests \
  --concern-priority correctness=5:Local-helper-only
```

Every declared concern needs a positive unique rank and nonempty reason when
ranking is provided; rank 1 is highest priority. This is **Lead-supplied
investigation evidence**, not a deterministic severity score or a claim that
omitted concerns are unreviewed. The Lead remains responsible for full diff
coverage even when a specialist is omitted. Hosts calling `freeze` directly
supply the neutral `concern_priorities={concern: {rank, reason}}` mapping.

The host's authorized reviewer process imports
`adapters/review/team_orchestration.py` and implements the `TaskRuntime`
protocol: `task_batch(requests)`, `resume(task_id, message)`, and optional
`direct_message_audit(review_id)`. The module freezes the plan **before**
the first batch, validates common target and distinct task IDs, enforces
R0=0, R1=0–1, R2=2–4, R3=3–5 specialists plus conditional/mandatory
isolated verifier, relays bounded evidence threads, and returns only
candidate evidence until the lead reconciles every file. Optional ordered
`material_observations` from any lens are retained in `specialist_observations`
with actual role, Task ID and target. All accepted entries and their supplied
priority order are preserved; the adapter applies no per-observation count,
array-length or text-length quotas and performs no semantic ranking or pruning.
It checks shape and source locations, caching only line counts during each
observation validation on one target, not claim truth. The Lead independently
investigates material observations, including those without findings, and
reassesses priority across lenses under the Specialist Evidence Contract.
Existing source-read, transport and execution limits still apply. Git and the subprocess reviewer now bound each captured stdout/stderr stream while reading, rather than after accumulating it; overflow fails explicitly without accepting a partial JSON record. The 8 MiB Git and 4 MiB reviewer limits are local transport limits, not model limits. On POSIX a stopped capture kills its subprocess group; other hosts must supervise descendants. This is not process sandboxing. If a host
needs progressive disclosure, it must supply an authorized, recoverable
handoff mechanism and report unresolved gaps; this adapter does not implement
automatic paging or an evidence store.

After `execute`, the authorized host Lead may call
`await reconcile_candidates(plan, result, host, additions=..., reason=...)`
for source-backed late candidates before `finalize`. Use distinct candidate
IDs, explicit discovery origin and actual originating Task ID when delegated;
material revisions preserve the original and may link a superseded ID. This
append-only helper validates the frozen target and preserves every accepted
candidate in the supplied order. Both initial and late isolated verification
use the same coverage engine: each request defaults to 32 uncovered candidates.
The host may select a different positive batch size and per-call verification
budget (default three rounds) in either `execute` or `reconcile_candidates`.
An R3 review with no candidates still requires its independent empty-inventory
source inspection. Initial verification failures retain the specialist inventory,
completed rounds and pending IDs in a stopped record, not a clean verdict.
If no required isolated round has succeeded, its mode is `incomplete`
(not `not-required`); this is never valid PASS evidence. The round count is not a lifetime evidence
limit. The Lead retains the checkpoint and may call
`reconcile_candidates(..., additions=[], reason=..., verification_budget=...)`
to continue pending work. Same target and candidate digests are required.
A round with no newly verified candidate stops automatic processing; a
failed/stale verification requires explicit recovery/replanning, not a blind
retry. Pauses preserve pending IDs and completed rounds; PASS requires
complete coverage. The host owns resource authorization and checkpoint
custody, not the implementation agent. No automatic severity-based pruning.

`execute(..., relay_budget=30)` processes up to that many pending requests per
call, preserving every undispatched request. Use
`resume_relay(plan, result, host, relay_budget=...)` with the latest trusted
checkpoint to continue. Failed attempted threads remain unresolved and are
not automatically replayed. Direct-peer audit retention is separate: retain
all relevant delivered metadata, not entire transcripts, within the enclosing
evidence transport budget. An oversized evidence record fails explicitly;
never use a preview as complete material evidence. Risk/concern changes
require canonical plan reconciliation before further dispatch. Invalid
inputs and stale targets still raise an error. Neither establishes PASS. The host performs actual
synthesis and source investigation, not this adapter. Native second-pass
verification of candidates is supplied to `finalize` as
`native_candidate_verifications` with exact candidate digests, source evidence
and classification. The shared validator checks final inventory coverage and
bindings, not host authenticity.

`run_review.py` forwards the frozen `team_plan` to the reviewer and
checks team/risk identity and the minimum evidence for a claimed `PASS`.
The runner **cannot itself invoke Cursor's internal Task API**: the approved
host must supply this protocol. Without that binding, a `--task-capable`
claim is invalid and must not be used. Implementation authors must use a
separately independent review lead/session; isolated lenses do not erase
the lead's authorship.

## Reviewer contract

The host reviewer receives a single `review-context` JSON object on stdin with `target`, `changed_files`, `review_required_files`, and `optional_helpers.ocr`. It writes an object conforming to `contracts/review-evidence.md` on stdout, including `review_status`, `target`, `changed_files`, `reviewed_files` and `unreviewed_files`, with explicit `findings` and `blocking_findings` arrays (empty when none). Both final inventories use `id`; raw/verifier candidates use `finding_id`. Team `finalize` requires the Lead to supply `normalized_findings` and `verified_blockers` explicitly; inconsistent or missing inventories are rejected, never inferred.

For a full first review, supply `--source-basis-sha256` from the trusted host's actual authoritative source/policy/environment identities, and optionally `--evidence-repository` for the verified portable repository identity. The Lead may record `reuse_basis` for supported inspected paths as specified by the Review Evidence Contract. Store the returned `review_evidence` and its `review_evidence_sha256` receipt in the existing trusted host evidence handoff/checkpoint (separate from the reviewed repository and untrusted reviewer output). The latter is a canonical content commitment, not authentication by itself.

For the next committed round, pass `--prior-evidence /protected/record.json --expected-prior-sha256 <trusted-receipt> --source-basis-sha256 <current-basis>` together with the same repository identity and the full requested base/current head. Preparation retrieves and checks the record, exact Git comparison and linear ancestry; it supplies `continuity_plan`, `prior_evidence`, and `review_required_files` (minimum current investigation, not a coverage cap). The Lead expands scope for affected dependencies and cross-round risks, reconciles all prior findings and emits the full final verdict plus `continuity`. Reused paths are not newly inspected. The validator recomputes the plan and checks coverage, source basis, findings and risk before applying the existing execution/verdict validation. It also rejects a new blocker without a consistent `round_eligibility` as defined by the Review Evidence Contract; it checks the declared basis, not whether the Lead's classification is true. Unavailable/incompatible records, workspace snapshots, rebase or merge fall back to requested-change investigation of modified impact; omit the prior inputs and use Round 1 identity and cumulative sizing for a full review without verified continuity. A protected host must authenticate the prior receipt, source basis and reviewer observations. The reference runner does not independently attest gate identity; the signed gate still verifies that separately. Do not use a fresh hash of an untrusted record as the expected receipt.

The runner compares the returned target/inventory against the preparer's original values. It rejects an unjustified `PASS` with partial native coverage, overwrites any forged helper-execution metadata with bootstrap data, and returns `INCOMPLETE` when dispatch or validation fails. It **does not authenticate the identity or independence of the host reviewer**; the separate signed Git pre-PR gate is responsible for that check. Only run an explicitly authorized reviewer command with permissible source-code access. No shell expansion, software installation, code edits, Git commits or PR operations are performed by the runner.

Use `adapters/review/prepare_context.py` separately for debugging the preparation JSON (without dispatching a reviewer). `tests/test_review_dispatch.py` uses a fake OCR executable, Git fixture, and a fake reviewer to verify end-to-end ordering and all fallback paths. `tests/test_review_context.py` tests the bootstrap alone.

## Context commitment and trust boundary

The reference runner computes a deterministic SHA-256 commitment over the
**entire frozen review-context JSON** (including the risk classification,
`team_plan`, Git scope and helper metadata). It is a correlation digest, **not**
a signature or independent proof of the preparer's identity.

In a single-process invocation, the trusted runner keeps the expected digest
before dispatching the reviewer and checks it before accepting the result. In
the two-phase flow, `--prepare-only` returns `context_sha256` separately in
its stdout receipt. An authorized host MUST retain that value in protected
execution state and supply it through `--expected-context-sha256` at validation.
Never derive the expected digest from the context file under examination or a
reviewer-authored field. A host that cannot preserve the receipt independently
must fail closed instead of reporting a verified review. The implementation uses
sorted-key compact JSON encoding; it does not claim RFC 8785 interoperability.

## Host-Agent Two-Phase Workflow

For a host-native reviewer (regardless of IDE, model or provider) use:

```bash
python3 adapters/review/run_review.py --repo . --base-branch origin/main \
  --risk-profile R3 --concern security --output-language pt-BR \
  --risk-rationale "$RISK_REASON" --no-isolated-subagents \
  --capability-evidence "$CAPABILITY_EVIDENCE" \
  --prepare-only --out /tmp/review-context.json

# Save context_sha256 from the prepare-only stdout response in trusted host state.
# Host independently reviews the frozen context using its own runtime tools.

python3 adapters/review/run_review.py --repo . \
  --validate-evidence /tmp/review-evidence.json \
  --context /tmp/review-context.json \
  --expected-context-sha256 "$TRUSTED_CONTEXT_SHA256"
```

`--prepare-only` does not require or call a subprocess reviewer.
`--validate-evidence` uses exactly the same validator as subprocess dispatch.
Both modes recheck base/head or workspace fingerprint, inventory, team identity,
coverage and verdict consistency. Context files for workspace reviews belong
outside the reviewed checkout.

Valid `--concern`: `contract`, `correctness`, `security`,
`reliability`, `testing`, `architecture`; aliases `spec`,
`specification` and `arch`. `--base-branch` never fetches.
`helper_excluded_requires_native_review` names OCR-skipped Git files that
must still be reviewed natively; OCR system rules are generic, nonbinding.

The `TaskRuntime` protocol is a **reference adapter contract**, not a
requirement for a specific product API. A host with isolated agents uses its
own task creation, resume or new bounded follow-up and (if available)
direct-delivery audit. Observability is required for `team-live`; otherwise
use honest `team-relayed` provenance.

## Advisory and Gate Profiles

`review_profile` is a canonical semantic property, not a provider feature.
The reference CLI accepts `--review-profile advisory|gate` (default:
`advisory`). Both the two-phase and subprocess adapters use the same
validator. Full source inspection, complete coverage and finding verification
remain mandatory in either profile.

```bash
python3 adapters/review/run_review.py --repo . --no-ocr \
  --review-profile advisory --risk-profile "$RISK" --risk-rationale "$RISK_REASON" \
  --no-isolated-subagents --capability-evidence "$CAPABILITY_EVIDENCE" \
  --prepare-only --out /tmp/review-context.json
# An authorized host reviews and supplies /tmp/review-evidence.json.
python3 adapters/review/run_review.py --repo . \
  --validate-evidence /tmp/review-evidence.json \
  --context /tmp/review-context.json
```

The machine field remains `review_status=PASS`, presented to humans as
`PASS (advisory)`. Advisory results do not prove reviewer independence
and cannot be promoted to gate. A ready PR may record them as
`review_profile=advisory`. For a gate attempt, prepare with
`--review-profile gate` and supply separately independent reviewer
evidence. The optional GitHub wrapper requires signed `review_profile=gate`
for **every remote PR it creates, ready or Draft**, even when the description does not claim a gate. This stronger adapter policy does not replace the canonical advisory publication floor for other appropriately controlled hosts.
New optional finding fields are calibrated by `contexts/review/rules/code-review.md`;
the high-risk pattern prompts in `contexts/review/rules/high-risk-patterns.md`
do not themselves prove a defect.
