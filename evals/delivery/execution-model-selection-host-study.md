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
2. Start a new `/code-review` (read-only direct Command) **without** a choice.
   Observe one human-visible question before any specialist investigation.
   Respond `preserve/session`; inspect actual host settings and request count.
3. Start a new `/implement` with an explicit `automatic` choice and a
   read-only target. Observe **zero redundant questions**. If the host exposes
   native automatic model selection, record host-produced evidence that the
   selection was applied; otherwise record fallback or unverified.
4. In one authorized composite cycle, cross Requirements and Design and then
   resume the same execution after a safe interruption. Confirm inherited
   execution identity, mode, revision, and **no child prompts**. Confirm that
   new independent invocations ask anew only after execution-only consent,
   revocation, new chat/workspace or unverifiable current session state.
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
session identity and authoritative current-state retrieval; absent capability
must produce an execution-only fallback, not a fabricated persistent choice.
Record actual prompt counts and native dispatch traces; a passing reducer test
is not an observed host result.

Exercise a cached automatic selection followed by an execution-only preserve
choice, an execution revision change, or execution closure before dispatch.
No stale override may be requested, even with an unchanged active session.
Where mutable session state is supported, coordinate concurrent roots against
the same revision, exercise a conflicting/failed revocation write, and confirm
no derived request is dispatched until authoritative reconciliation. Capture
actual ordering, state revisions and native dispatch events; mark unsupported
or unobservable paths accordingly. Do not equate reducer tests with host CAS
or atomic dispatch evidence.
