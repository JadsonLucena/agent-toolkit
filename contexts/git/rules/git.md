---
description: "Apply when inspecting or changing Git state, synchronization, history, branches, worktrees, remote refs, or pre-commit/PR checks; preserve repository safety and explicit authorization."
alwaysApply: false
---

# Git Rules

## Core Principles

* Preserve repository integrity, traceability, and recoverability.
* Inspect repository state before performing operations that modify the working tree, index, history, branches, tags, worktrees, or remotes.
* Follow the repository's established branch, merge, rebase, review, signing, and release conventions.
* Prefer explicit, reversible operations over destructive or ambiguous ones.
* Distinguish local state from remote state; never assume remote-tracking references are current without refreshing them when freshness matters.
* Do not infer semantic intent from repository state alone when multiple plausible interpretations remain.

## Repository State

* Before mutating repository state, inspect the current branch, working tree, staged changes, upstream configuration, active Git operation, relevant worktrees, and relevant remote references.
* Do not mix unrelated working-tree or staged changes into the current Git operation.
* Preserve uncommitted work before switching branches, rebasing, resetting, or performing another operation that may affect it.
* Before the first commit of a new change, identify the repository's default/integration branch and any established branch policy. Use a topic branch where the repository expects one; direct commits to the default branch are appropriate only when separately authorized and compatible with its workflow (including trunk-based development). If the distinction matters and policy/authority is unclear, resolve it before committing rather than silently choosing a convention.
* Keep temporary PR descriptions and other working artifacts outside Git's internal `.git/` administration directory (for example in a disposable OS temporary directory); do not treat internal Git metadata as workspace storage.
* Do not discard local changes unless the intent is explicit and the affected state is understood.

## Branch Freshness and Synchronization

* Before starting branch-based work that depends on remote state, fetch the configured upstream remote or remotes and refresh the relevant remote-tracking references.
* If required remote state cannot be fetched, report branch freshness as unverified and do not claim that the branch is current.
* Determine the correct synchronization base and integration target from the branch's role and lifecycle as defined by the repository's workflow; do not assume one base applies to every branch type.
* Immediately before a merge or other integration operation, fetch remote state again and verify that the intended source and target have not changed unexpectedly.
* Refreshing a target branch does not itself require merging or rebasing that target into the source branch; follow the repository's integration policy.
* Treat `origin`, `main`, and `develop` as conventional names only; use the repository's configured remote, production branch, integration branch, and upstream relationships.
* Prefer `fetch` before choosing an integration operation; do not assume an implicit `pull` strategy when merge or rebase policy is unknown.

## Worktrees and Parallel Work

* Use worktrees when independent tasks need concurrent access to different branches or revisions without repeatedly switching branches, stashing changes, or disturbing the main working tree.
* Prefer a dedicated worktree and branch for each parallel task or agent that may modify files, run stateful commands, or create commits.
* Do not allow multiple agents or tasks to modify the same worktree concurrently.
* Keep writable worktrees on distinct branches; do not bypass Git safeguards to check out the same branch in multiple worktrees.
* Before creating a worktree, refresh the relevant remote state and select its base with the same care required for any branch-based work.
* Treat each worktree as working-tree isolation, not repository isolation: refs, objects, and repository-level configuration may still be shared across worktrees.
* Coordinate concurrent operations that mutate shared repository state, such as branch deletion, tag creation, history rewriting, or other ref updates.
* Use a detached worktree for temporary experiments, inspection, or validation when the work does not require a persistent branch.
* Prefer a normal branch switch when only one task is active and parallel isolation provides no meaningful benefit.
* Avoid worktree-based parallelization when tasks are tightly coupled, modify substantially overlapping code, or depend on serialized changes from one another.
* Remove linked worktrees when their task is complete and preserve any required changes before removal.
* Use `git worktree prune` only to clean stale administrative metadata for worktrees that no longer exist.
* Exercise additional caution in repositories using submodules because multiple-worktree support for submodules is incomplete.

## Repository Composition

* Distinguish intra-repository isolation from inter-repository composition: a worktree shares one repository; a fork or submodule relates two repositories.
* Do not create a fork or add a submodule unless the intended relationship to the other repository is explicit.
* Do not clone another repository into a subdirectory of this working tree as a substitute for a composition relationship.
* If the relationship cannot be determined with sufficient confidence, ask the developer rather than choosing a composition mechanism.

### Prefer a Submodule When

* This repository must consume another repository at a pinned commit while keeping histories, remotes, and release cycles separate.
* Updating the consumed repository must be a deliberate commit in this repository, not an implicit fetch of latest history.
* Do not use a submodule to contribute to or diverge from a repository you do not control.
* Do not use a submodule as a substitute for a package-manager dependency, a one-off snapshot, or a branch in the same repository.

### Prefer a Fork When

* The intent is to contribute to or diverge from a repository you do not control, while remaining able to fetch upstream and publish an independent history.
* Treat a fork as a separate repository with its own remotes, protections, and publication state; do not treat it as a branch of the original repository.
* Do not create a fork merely to consume another repository as a pinned dependency.

### Other Composition Mechanisms

* Prefer a package manager when the other project is consumed as a versioned artifact rather than as a Git repository.
* Prefer a vendor copy when a snapshot must live in this tree without a live Git link.
* Prefer subtree only when repository policy already imports foreign history into this tree; do not introduce subtree as a substitute for a fork or submodule without explicit intent.
* Do not replace an existing composition mechanism with another merely to complete the task.

## History Classification

* Treat local or unpublished history as commits and references that have not been made available for collaborators, automation, or consumers to depend upon.
* Treat published or shared history as commits or references that have been pushed or otherwise made available for others to depend upon.
* Local unpublished history may be rewritten when doing so is safe and does not discard required work.
* Treat published or shared history as immutable by default.
* When publication status is uncertain, assume the history may be shared until repository evidence shows otherwise.

## History Safety

* Do not rebase, amend, reset, or otherwise rewrite commits that others may already depend on without explicit intent, sufficient context, and coordination.
* Prefer `revert` for undoing published changes because it preserves history.
* Use `reset` only when its effect on the index, working tree, and reachable commits is understood.
* Use `cherry-pick` only when intentionally copying specific commits across histories; do not use it as a substitute for correcting an unclear branch strategy.
* Use squash only when it improves history without hiding meaningful independent changes required for review, traceability, or rollback.
* Use `reflog` to investigate and recover previous local reference states before assuming local commits are lost.
* Treat reflog as local recovery evidence, not as a remote backup or guarantee that deleted remote history can be recovered.

## Merge and Rebase

* Follow the repository's established integration strategy; do not impose merge, rebase, squash, or fast-forward policies universally.
* Choose between merge and rebase based on history ownership, publication state, branch lifecycle, and whether branch topology carries useful information.

### Prefer Rebase When

* The commits are local or otherwise unpublished and rewriting them cannot disrupt collaborators, automation, or consumers.
* A topic or feature branch needs to be replayed onto its current base before integration and the repository prefers a linear history.
* Cleaning, reordering, combining, or otherwise preparing your own unpublished commits improves the history before publication.
* The integration policy expects the topic branch to apply cleanly on the target and then be integrated by fast-forward.
* Do not rebase merely because another branch has advanced; first determine whether the current branch lifecycle should actually incorporate that branch.

### Prefer Merge When

* The commits are already published or shared and rewriting them could invalidate references or disrupt collaborators.
* Preserving the actual branch topology, integration boundary, or parallel development history is valuable.
* Integrating long-lived or lifecycle-significant branches such as release or hotfix lines where the merge relationship itself provides useful history.
* The repository intentionally records integration events with merge commits.
* Rewriting the source history would provide little benefit relative to the coordination or conflict-resolution cost.

### Fast-Forward Policy

* When the target is an ancestor of the source, a fast-forward can integrate the change without creating a merge commit.
* Prefer fast-forward when a linear history is desired and no explicit integration event needs to be recorded.
* Use a merge commit, including `--no-ff` when repository policy requires it, when preserving the branch integration event is meaningful.
* Use `--ff-only` when the operation must fail rather than silently create a merge commit after unexpected divergence.

### Safety and Verification

* Never rebase shared or published history by default; rewrite it only when explicitly authorized and coordinated.
* A rebase creates new commits by replaying changes onto another base; verify the rewritten history before publication.
* A merge preserves both lines of ancestry and may create a merge commit when histories have diverged.
* Do not use squash as a synonym for rebase or merge: squashing collapses changes and may intentionally discard intermediate commit topology.
* Never resolve conflicts by blindly accepting one side; preserve the intended behavior represented by both relevant histories.
* Review the resulting diff and history after merge, rebase, squash, or conflict resolution before continuing.
* Rerun relevant tests and quality gates after reconciliation, integration, conflict resolution, or history rewriting when the resulting changes can affect behavior.

## Remote Operations

* Verify the destination remote, ref, upstream relationship, and intended update before pushing.
* For an explicitly authorized PR creation, Git may publish **only the previously unpublished, in-scope topic branch** to the intended authorized hosting remote when needed for that PR. This is a bounded initial branch-creation effect, not permission to update an existing remote ref, change the destination, push unrelated commits, force-update a branch, publish a tag or merge.
* Before first publication, verify the exact local head SHA and intended base, remote and permissions, repository branch policy (including protected/default refs), absence of the exact remote source ref, and any explicit no-push restriction. Run relevant safe local checks before this external effect. For a PR-purpose push, satisfy the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md` **before the push**, then revalidate before PR creation, unless an explicit user-only Draft waiver applies. Missing or invalid evidence blocks both operations; report the blocker. After publishing, independently confirm the exact remote source SHA and reconcile any changed state.
* First publication must be atomically conditioned on the exact remote source ref remaining absent, with the write pinned to the verified candidate SHA. A prior absence check followed by an ordinary push cannot guarantee creation-only authority. If the host cannot perform this conditional creation, leave publication and the dependent PR creation pending. After a rejected guard or unknown result, reconcile actual remote state before any further action; never retry without the guard. A remote ref verified at the exact intended SHA can be reused without a write, subject to current plan, checks, Review and PR-creation authority.
* If the ref already exists but differs from the intended head, or the remote/ref is ambiguous, do not convert publication authority into an update or force-push. Stop and require the appropriate additional authorization. A PR target stage alone, read-only PR planning/preparation or an implementation request does not authorize publication.
* Do not use an unconditional force push to rewrite shared or published history.
* Rewrite a published remote ref only when the rewrite is explicitly authorized, repository policy permits it, and the expected remote state has been established.
* Before an authorized force update, refresh or otherwise inspect the remote ref and determine the exact remote state that the update is allowed to replace.
* Prefer an explicit lease such as `--force-with-lease=<ref>:<expected>` when the expected remote object can be established.
* If the expected remote state cannot be established with sufficient confidence, stop instead of forcing the update.
* Treat plain `--force-with-lease` as weaker than an explicit expected-value lease because its safety depends on remote-tracking state.
* Never replace a rejected guarded force update with unconditional `--force` merely to complete the push.
* Do not delete remote branches or tags without confirming the intended target and that deletion is authorized.
* Do not claim a push succeeded until the relevant remote state provides evidence of publication.

## Tags and Release Integrity

* Treat published release tags as immutable references to released history.
* A release tag must point to the exact commit intended for that release.
* Follow repository conventions for tag naming, including any prefix applied to the version identifier.
* Prefer annotated tags for releases when the repository has no conflicting convention.
* Reserve lightweight tags primarily for private, temporary, or non-release labels unless project convention explicitly uses them differently.
* When release authenticity is required, create a signed release tag and verify its signature before publication.
* Treat commit signing and tag signing as distinct authenticity mechanisms and follow repository policy for each.
* If required signing material or verification infrastructure is unavailable, report the blocker; do not silently disable the signing requirement.
* Do not move, replace, or reuse a published release tag for different content.
* If released content must change, publish it as a new release under a new tag rather than mutating the previous release tag.
* Before creating or publishing a release tag, verify the version, target commit, tag name, relevant metadata, and whether the tag already exists locally or remotely.
* Do not claim a release exists merely because a local tag exists; distinguish tagged, pushed, published, deployed, and released states.
* When a release operation must update multiple remote refs together and the remote supports atomic pushes, consider an atomic push when repository policy benefits from all-or-nothing publication.

## Intent-Preserving Conflict Resolution

* Before any resolution edit (including a revised patch), reconcile the applicable approved execution plan, actual conflict snapshot, valid intentions and separately authorized integration operation. A behavior-preserving resolution within those intentions needs no new technical Design; record the resolution evidence and revalidate the affected checks and commit/PR bindings. Material technical drift returns to Design, changed business meaning to Requirements, and execution-only drift to the shared planning owner for a revised, presented and approved plan before affected edits. For independently existing external work, a separately authorized integration-only resolution may preserve supported existing intentions under recorded retrospective provenance; it must not regularize prior unauthorized agent edits. New implementation behavior requires the normal pre-edit plan even during conflict resolution. Missing provenance, approval or unresolved prior blockers stop affected edits; diagnosis stays read-only.

* Resolve integration conflicts against the **required integrated behavior**, not syntactic appearance or age of either side. Preserve still-valid prior guarantees and each side's valid intent; explicitly superseded behavior need not survive.
* Reconstruct the original behavior and independent changes from a verified common ancestor or available Git index stages, plus commit history, affected consumers, tests and authoritative requirements when available. Record missing ancestry/provenance; commit messages and branch names are clues, not proof.
* Inspect the active operation before interpreting `ours` and `theirs`. In a regular merge, stage 2 is the checked-out side and stage 3 the incoming side; rebase/cherry-pick can invert intuitive branch ownership. Stage 1, 2 or 3 may be absent in deletion/addition cases. Never assume all three versions exist.
* Investigate textual overlap, structural changes (symbols, signatures, imports, moves), and **semantic interference without conflict markers** (cross-file contracts, state transitions, ordering, side effects, security and persistence invariants). A clean merge, compilation or passing tests of each original branch is not proof of integrated correctness.
* Establish valid source precedence and explicit supersession; the newest commit, a named branch, a PR narrative or a helper recommendation is not automatically authoritative. When material intentions conflict without reliable precedence, preserve the evidence and report `decision-needed` rather than inventing a business decision.
* Evaluate `ACCEPT_OURS`, `ACCEPT_THEIRS`, `COMBINE_BOTH`, `PARTIAL_COMBINATION`, `SYNTHESIZE_NEW` and `DEFER_DECISION` as **reasoned semantic outcomes**, not Git command flags or priorities. Choose the smallest implementation that satisfies integrated requirements within the authorized Change Boundary; do not concatenate code merely to retain both sides.
* Justify each material decision with the previous behavior, each change's intent, required after-state, preserved or superseded invariants, source identity, rejected alternatives, and verification method. Rewriting unrelated behavior or fixing an unrelated defect requires separate authorization.
* Protect pre-existing worktree/index changes, branches and published history. Diagnosis is read-only by default; modifying or staging selected paths requires explicit authorization. Resolving conflicts does not authorize `merge --continue`, `rebase --continue`, `cherry-pick --continue`, commit, push, force-update, deploy or release.
* Verify the **integrated snapshot** proportionally to risk: inspect unresolved index entries, accidental conflict markers, resulting diff/history, preserved legacy behavior, each valid branch behavior and interaction tests between changes, plus impacted consumers, contracts, documentation, security and data invariants. Test results from either original branch alone do not verify their integration.
* Bind checks to the exact resolved snapshot. Record observed command, outcome, limitations and stale/not-run results; marker removal, `git add`, a clean exit code or an unexecuted test does not establish semantic correctness. Stop if ambiguity, unsafe mutation, missing permission, or missing required verification prevents a credible result.


## Conflict and Failure Handling

* Surface merge conflicts, divergent history, rejected pushes, missing upstreams, unavailable remotes, and ambiguous repository state instead of hiding or bypassing them.
* Diagnose repository state before retrying a failed Git operation.
* Abort or stop an in-progress merge, rebase, or cherry-pick when continuing would require guessing at intended history or behavior.
* Do not bypass hooks, branch protections, required checks, signing requirements, or review policies merely to complete an operation.

## Shared Quality-Gate Discovery and Evidence

Apply these invariants to commit creation, pull-request preparation, PR-purpose push and PR creation, with the **target and timing of each operation** determining which evidence is valid.

* **Discover required checks:** identify repository-defined lint, test, build, type checking, and any other required commands from scripts, test configuration, documentation, policy, and CI. Tests and lint are mandatory when the repository provides them; discover build and other applicable pipeline obligations explicitly. A missing local capability is not non-applicability. Do not invent a build or tool when the project has none, or quietly waive repository-wide checks because a change seems trivial.
* **Select verification scope by boundary:** every round, including Round 1 and publication, prefer **affected-scope** checks on that round's modifications and relevant impact. Round 1 modified scope is the PR diff `base..H1` and its affected consumers, not the untouched repository. Round 2+ modified scope is `Hprev..Hcurr` and its affected consumers, invalidated dependencies, and open finding anchors. Assume the pre-change base was already acceptable; do not re-run checks on unchanged, unaffected code. Broaden only the invalidated check to the full applicable scope when a closed invalidation trigger fires or impact cannot be bounded. Closed invalidation triggers are: lockfiles or dependency manifests; build/lint/test/type/coverage/CI config; shared public contracts or types; generators; rebase/merge/reset/moving base; unbounded deletions/renames; uncertain impact; missing/stale/uncorroborated/mismatched round evidence; material environment change; repository policy requiring a full check. An engine may use a trustworthy cache or incremental compilation internally if the semantic scope remains the required one. Repository-mandated full checks still apply.
* **Determine affected scope conservatively:** prefer the project's existing reliable selectors, dependency graph and runner capabilities down to the **smallest necessary executable test unit** (individual test case/method first, broadening to class, file, module, or suite only when the runner lacks narrower selection or impact spans that unit), including dependent modules, tests, consumers and shared contracts. A whole test file is not the default when the runner can select individual affected cases. Inspect actual changed content, including deletions, renames, pending/untracked authorized work and previously unverified changes. Do not assume changed paths or HEAD~1 identify all affected behavior. Reconcile unrelated workspace changes without altering them. If a check's impact cannot be reliably bounded, broaden only the affected check to the smallest still-safe scope; fall back to the full applicable scope only when impact remains unbounded or a closed invalidation trigger fires. Shared contracts, global configuration, lockfiles, generators, type/build/lint settings and CI changes can invalidate prior selection. Do not add a universal dependency engine or disable mandatory hooks to obtain a narrower result.
* **Coverage is conditional:** require coverage-enabled tests only when coverage is an established project capability or policy, evidenced by an explicit coverage command, runner configuration, CI enforcement, or documentation. A dependency alone is not proof. Otherwise use normal tests; do not install coverage tooling, create thresholds, or rewrite project policy under Git-only authorization. For planned Implementation/Testing, also reconcile the applicable internal verification obligations and their disposition in the approved Design Plan and [Test Evidence](../../../contracts/test-evidence.md#consumer-ready-handoff); the [Testing Rule](../../testing/rules/testing.md#code-coverage-policy) owns their resolution. Git does not recalculate thresholds or impose a retroactive internal obligation on Git-only work; an internal exception never waives established project checks or PR policy.
* **Inspect effective automation:** determine the actual Git hook path (including `core.hooksPath` and repository hook managers when applicable), relevant pre-commit/pre-push hooks, and any CI or other automated check. Determine whether each mechanism is enabled, actually triggered for the intended operation, and covers the required command and scope. A configured hook, an unexecuted workflow, or a successful step with an unrelated scope is not evidence that the check passed.
* **Validate each reusable result:** the check must have completed successfully and be corroborated by its log/status or equivalent reliable source; record check identity, command/source, covered content and scope (incremental or full), relevant configuration, dependency and environment inputs, code revision or snapshot, and observed outcome. Record the actual selection and its rationale for an incremental result. Reuse only if the checked content matches the **exact target being gated** at equivalent or stronger scope and all material inputs remain equivalent. A prior check on an individual staged commit does not necessarily cover the full PR diff. Subsequent changes that can invalidate evidence require rechecking; for publication restore current affected-scope evidence on the final candidate, not a union of unrelated partial results. Same-SHA reuse is allowed across implement-slice, commit, T06, and review-change when identity, command, inputs, and scope match.
* **Execute missing checks:** do not run an equivalent check twice when current valid evidence exists. Otherwise run the project's established non-destructive lint, test, build, type checking, and other applicable commands (including coverage when established) explicitly **before** the operation, if the invocation and runtime authorize their execution. If checks have only partial hook coverage, run just the missing checks. Do not weaken commands, skip tests, or install tooling to manufacture a pass.
* **Fail closed on required uncertainty:** a failed, bypassed, not-run, unavailable, stale, or uncorroborated required check is not a pass. If an authorized check cannot be executed or the observed result cannot be trusted, stop the affected commit, PR-purpose push or remote PR creation decision (including Draft) and report the blocker. An explicit user-only Draft waiver may apply only to the first PR-purpose push and remote Draft creation under `contexts/git/rules/pull-request.md`; it does not waive commit checks. A local Draft preparation may document missing evidence but does not authorize publication; apply `contexts/git/rules/pull-request.md`. Genuine non-applicability requires a repository-grounded justification, not a convenience exception.
* **State evidence precisely:** record per-check `passed`, `failed`, `not-run`, `blocked`, `stale`, or justified `not-applicable` status and whether it came from the effective hook, CI, or explicit execution. Markdown instructions are policy, not runtime enforcement.

## Pre-Commit Verification

Apply **Shared Quality-Gate Discovery and Evidence** to each staged atomic commit. Inspect the *effective pre-commit path* and determine which checks it actually executes for that staged content. An explicit pre-run may be omitted only when the effective hook will enforce an equivalent or stronger check on that same staged unit and its execution/result can be verified during commit creation. An untriggered hook is not yet a passed check; if its execution cannot be observed, run the missing check explicitly before committing.

If the hook covers lint but not tests, run tests explicitly; if it covers tests but not lint, run lint explicitly. Discover and cover missing applicable build, type and other obligations at the required boundary. If project coverage is established but the hook does not verify it, use the established coverage-enabled test command at the required scope. Reevaluate checks when staged content, the relevant configuration, or hook behavior changes. The default is affected verification, not an unconditional full pipeline per commit; preserve full checks required by project policy or uncertain impact.

All applicable checks must pass before the commit is accepted as verified: either through successful explicit preflight runs or successfully observed hook execution during commit creation. Failure or missing evidence blocks or invalidates the commit workflow without authorizing production/test changes.

## Pre-Pull-Request Verification

Apply **Shared Quality-Gate Discovery and Evidence** to the *final intended PR head/base and the publication round's affected scope*, in addition to the Code Review requirement in `contexts/git/rules/pull-request.md`. Advisory does not require an independent reviewer.

Require current **affected-scope** checks for the publication round before any PR-purpose push and before creating a ready or Draft PR, unless a closed invalidation trigger or unbounded impact requires the full applicable pipeline. Run missing applicable tests, lint, build, type checking, established coverage and other mandated checks before final Review reconciliation. Reuse already-observed equivalent results only for the exact candidate and material inputs; otherwise execute the missing checks. A check failure or unavailable required execution blocks publication under the existing policy.

* Evaluate evidence from effective pre-commit/pre-push hooks, explicit commands, and **already completed** CI runs. Reuse their results only when equivalent in scope and valid for the final PR revision. Merely pushing a branch, configuring CI, or assuming a hook fired does not demonstrate success.
* CI triggered by the intended push or PR creation cannot satisfy the gate preceding that operation. Execute missing required checks before the first PR-purpose push or reuse already completed, scope-equivalent evidence for the exact head/base. Completed push CI may supplement subsequent PR revalidation, never retroactively authorize the push.
* Recheck head/base and relevant code/configuration against verified checks and the complete Review `PASS` immediately before any PR-purpose push and before creating **any** remote PR, including Draft, unless an explicit user-only Draft waiver applies. Missing or invalid evidence blocks both operations; preparing a local Draft description remains read-only and may report incomplete results without publication.
* The ready review record is decided by the Pre-Creation Quality Gate in `contexts/git/rules/pull-request.md`. A test, lint, hook, or CI result does not replace that record, and that record does not replace the checks.

## Quality Guardrails

* Every history-changing operation must have a clear intent and understood effect.
* Keep Git operations scoped to the authorized change; do not include unrelated cleanup or repository restructuring.
* Verify the resulting working tree, staged state, branch, history, tag, worktree, and remote state relevant to the operation before declaring success.
* Do not infer that a branch is current, a push succeeded, a merge completed, a worktree is safe to remove, or a tag was published without evidence from the corresponding Git state.
* Prefer recoverable failure over destructive success.


## Foundational Guidance

These rules synthesize Git's own reference semantics with established guidance on safe history manipulation, branching, integration, recoverability, and continuous integration. Git's documented behavior and the repository's explicit workflow remain authoritative over generic workflow advice.

Foundational references used to shape this rule include:

* The official Git reference documentation for revisions, branches, worktrees, merge, rebase, reset, reflog, push, tags, and hooks.
* Scott Chacon and Ben Straub, *Pro Git*, 2nd Edition.
* Susan Horwitz, Jan Prins and Thomas Reps (1989), *Integrating Non-Interfering Versions of Programs*.
* Tom Mens (2002), *A State-of-the-Art Survey on Software Merging*.
* Sven Apel et al. (2011), *Semistructured Merge: Rethinking Merge in Revision Control Systems*.
* Martin Fowler, *Continuous Integration* and *Patterns for Managing Source Code Branches*.
* Jez Humble and David Farley (2010), *Continuous Delivery*.

These references inform safety and integration principles; they do not impose a universal branching or merge strategy.

## Cross-cutting security

Before any potentially sensitive read (including initial reconnaissance and direct Skill entry), apply the [canonical safe evidence inspection reference](../../security/skills/investigate-vulnerability/references/safe-evidence-inspection.md) independently of material security impact. This is a read-safety precondition, not a requirement for a Security specialist or artifact.

Screen the affected decisions, including direct entry; when material, load and apply the [canonical Security Rule](../../security/rules/security.md). Assess secrets exposure, repository and pipeline permissions, untrusted build inputs and artifact integrity in the authorized Git operation. Do not transmit secrets or broaden Git authorization.
