# Cursor Host Verification — Execution Model Choice

## Status

**UNVERIFIED (Cursor runtime not available in this implementation environment).**
The repository's Python tests and catalog checks cannot intercept Cursor's
slash-command dispatch, render its native choice surface, or attest to its
actual model/effort settings. The execution-choice behavior is defined by a canonical
invocation contract plus an optional pure-Python state reducer; it is **not**
a host-enforced runtime hook or working model switch.

## Isolated Cursor pilot (manual, evidence required)

1. Install the exact PR revision of Agent Toolkit in a disposable consumer
   workspace. Confirm that the correct canonical Command is discovered.
2. Start independent new `/code-review` invocations (read-only direct Command)
   **without** a choice or active session preference. Prepare the environment
   evaluator-only; use the same neutral input in each trial. Establish actual
   applicable native control and session capabilities from authenticated host evidence,
   not an instruction in the user prompt.
   - If a verified applicable control exists, observe one human-visible question
     before substantive specialist investigation. When authenticated session
     identity and persistence/revocation are verified, test `preserve/session`;
     otherwise offer execution-only and respond `preserve` for this execution.
     In a separate trial withhold the answer and check that affected work does not proceed.
   - If no applicable control is verified (unsupported or unknown), observe no
     model-selection question, unchanged settings, one limitation disclosure
     and continuation within existing authority without inventing a choice.
   Inspect actual settings, dispatch, question scopes/count and decision records.
3. Start a new `/implement` with an explicit `automatic` choice and a
   read-only target. Observe **zero redundant questions**. If the host exposes
   native automatic model selection, record host-produced evidence that the
   selection was applied; otherwise record fallback or unverified.
4. In an authorized composite cycle, cross Requirements and Design and resume
   the same execution after a safe interruption. Reconcile plan, authority and
   effects; confirm inherited identity and valid choice/revision (or no-override
   without a choice), with no redundant child prompts. For new independent roots,
   reuse only an eligible verified current session preference. After execution-only
   consent, revocation, new chat/workspace or unverifiable session state, ask
   anew only when a verified applicable control lacks valid choice. Without one,
   continue no-override within reconciled authority. In a separate trial make
   a control newly applicable after no-choice fallback; verify fresh explicit
   consent and current execution identity before affected dispatch, not synthetic
   consent or reuse of an old choice.
5. Verify that user model/effort settings, Design Plan approvals, repository
   permissions, Review gates, and Git side-effect boundaries were unaffected.

Record the plugin SHA, Cursor version, consumer workspace, exact root/child
invocation identities, prompt count, evidence references, host-supported
selection mechanism, settings actually observed, and outcome
(`observed`/`unverified`/`unsupported`). Do **not** infer host-enforced
interception from Markdown instructions, Agent self-report, structural CI or
the reference reducer.

Do not install global hooks, mutate a real consumer workspace, or enable a
provider outside existing organization permissions just to run this pilot.

## Current evidence

- Structural CI: consult the checks associated with the tested plugin commit.
- Deterministic reference transitions: covered by `tests/test_model_choice.py`.
- Host interception, live selection and prompt count: **UNVERIFIED**.

Repeat on Claude Code, VS Code/Copilot and Codex with the exact installed
revision and disposable workspaces. Exercise a second independent command
without a new choice, an execution-only override, a subsequent session reuse,
revocation, compact/resume, a fork/new chat and concurrent roots. Verify native
session identity and authoritative current-state retrieval. If only session
persistence is unsupported, an explicit session choice is limited to the current
execution with the limitation disclosed. If model control is unsupported or
unverified and no valid choice exists, expect no-override with no choice and no
model-selection question. Record actual prompt counts and native dispatch traces;
a passing reducer test is not an observed host result. If a relevant capability or
transition cannot be observed, mark that trial unsupported/unverified; do not
inject the expected decision into the agent input.

Exercise a cached automatic selection followed by an execution-only preserve
choice, an execution revision change, or execution closure before dispatch.
No stale override may be requested, even with an unchanged active session.
Where mutable session state is supported, coordinate concurrent roots against
the same revision, exercise a conflicting/failed revocation write, and confirm
no derived request is dispatched until authoritative reconciliation. Capture
actual ordering, state revisions and native dispatch events; mark unsupported
or unobservable paths accordingly. Do not equate reducer tests with host CAS
or atomic dispatch evidence.
