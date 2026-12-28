# Guarded GitHub PR Creation

`adapters/github/guarded_pr.py` is an optional **GitHub-specific, executable
pre-creation gate** for the portable Review → Git evidence contract.

The adapter verifies an **SSH-signed independent Code Review attestation** for **every remote PR, including Draft**, and executes all checks specified in a **deployment-protected policy**.
Only after success, and only with explicit `--create`, does it invoke
`gh pr create`. It then queries the created PR through `gh api` and checks
the returned repository, base/head refs **and SHAs**, title, and Draft state.
A mismatch returns `created_unverified` with the remote URL and a nonzero exit
code; it never claims success based only on the creation command's stdout.

## Trust model and setup

An invoking **trusted runtime/operator** must own the following, outside the
target repository and outside the implementation author's control:

1. An SSH private signing key **held only by an authorized independent reviewer
   or independent review service**, not the developer who authored the change.
2. A protected OpenSSH allowed-signers file with that reviewer's public key.
3. A protected trust policy listing the authorized review identities, exact
   remote URL, GitHub repository identity and **complete required check argv**.
4. A fixed, protected invocation of this gate. Do not allow untrusted authors
   to supply substitute `--trust-policy` paths or override required check
   configuration.

Example protected trust policy (outside the checked-out repository):

```json
{
  "schema_version": 1,
  "github_repository": "org/repo",
  "remote_url": "git@github.com:org/repo.git",
  "allowed_signers_file": "/protected/review-allowed-signers",
  "reviewers": ["reviewer@example.com"],
  "checks": {
    "lint": ["python3", "scripts/toolkit_lint.py"],
    "tests": ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"]
  }
}
```

The deployment-protected `checks` list represents the full applicable project
pipeline as the identity and fail-closed fallback (matching CI). For the `tests`
check, when the protected command is Python `unittest discover -s tests` and
`base..head` impact is safely bounded to specific `tests/test_*.py` cases or
modules, the adapter keeps that discovery command and adds `-k` filters for the
smallest necessary affected cases. Removed lines count too: deleting shared code,
editing a decorated case, a case referenced by another member or helper, a class
with in-class dynamic dispatch or referenced outside its definition (such as
direct or aliased inheritance), or adding or deleting a whole case selects the
module. A changed module imported anywhere under `tests/`, including subpackages
(statically or via dynamic/unbounded loaders such as `importlib.import_module`,
`__import__`, `spec_from_file_location`, or `runpy`), or using `load_tests`
hooks (including `tests/__init__.py`), star
imports, module-scope dynamic reflection or mutation of test classes, decorated
or keyword-parameterized classes, custom `id()` hooks, or external non-`unittest`
test bases keeps the full command. Any unbounded change, global trigger, or
uncertain selection falls back to the protected full-pipeline command. Add build,
type checking,
established coverage and other mandated checks when applicable; do not invent
a build for a buildless project. The optional committed `.github/toolkit-pr-checks.json` is **not an authority**:
when it exists, this wrapper additionally rejects differences from the protected
check list. The protected policy, not a user-supplied manifest, selects the
fallback commands; if a deployment runs an older copy of the adapter, it will
continue executing the literal protected argv until updated.

Checks run in a disposable local clone checked out at the exact proposed head, not in the author's working tree. Ignored local files and index flags are not copied; the protected commands must provision any required dependencies or submodules. The original checkout must also have verifiable index flags. This is source isolation, not hermetic execution, a credential sandbox, or proof against a concurrent/malicious check process; the trusted host must protect execution and Git configuration.

An SSH allowed-signers file contains a principal and a public key per line:

```text
reviewer@example.com ssh-ed25519 <PUBLIC_KEY> comment
```

For cumulative gate Review, the deployment-protected policy may supply `source_basis_sha256` (trusted authority/policy/environment source identity) and `continuity_records`, a mapping from canonical prior Review evidence SHA-256 to `{ "evidence": "/protected/round.json", "signature": "/protected/round.json.sig" }`. Use the existing protected evidence handoff; do not take these paths or receipts from the reviewed repository. The gate verifies each original signed independent PASS, exact Git target, repository, reviewer, current signer authorization, prior chain and current reconciliation. It repeats these checks at pre-creation revalidation. Advisory, partial, missing, revoked, altered or incompatible prior records cannot establish gate reuse; perform a full current independent review instead. The current final evidence must itself be signed and satisfy all original checks. No new publication authority is granted.

The authorized independent reviewer produces a portable JSON file with the
semantics of `contracts/review-evidence.md`. The signed profile includes all mandatory Review Execution Evidence and Material
Investigation Evidence fields from the contract. The following excerpt only
illustrates the identity and scope fields; it is **not** a valid complete PASS
record. A signed but semantically inconsistent team allocation is rejected
by the same execution validator used by the Review adapter. The deployment
must protect that sibling validator with the gate itself and corroborate
actual host capabilities, Task identities and material source observations.

Identity and scope excerpt:

```json
{
  "repository": "org/repo",
  "review_profile": "gate",
  "review_status": "PASS",
  "coverage_status": "complete",
  "reviewer": "reviewer@example.com",
  "reviewer_independent": true,
  "target": {
    "base_sha": "<full-base-SHA>",
    "head_sha": "<full-head-SHA>"
  },
  "changed_files": [{"path": "src/app.py"}],
  "reviewed_files": [{"path": "src/app.py"}],
  "unreviewed_files": [],
  "findings": [],
  "blocking_findings": [],
  "unresolved_questions": []
}
```

After completing the **actual independent review**, the authorized signer
signs the **exact JSON bytes** (the private key must not be committed, copied
to the implementation workspace, or handed to the code author):

```bash
ssh-keygen -Y sign -f /protected/reviewer_key \
  -n agent-toolkit-code-review /protected/review-evidence.json
# produces /protected/review-evidence.json.sig
```

The wrapper uses `ssh-keygen -Y verify` with a dedicated signature namespace.
It refuses unsigned/tampered evidence, unknown signers, missing complete file
coverage, unresolved review blockers, self-review by matching Git author
email, stale base/head, dirty worktrees, unpublished branches, mismatched
check commands and any failed mandatory check.
Evidence and signatures are captured as bounded regular-file byte snapshots,
checked again after repository checks, and tied to the **exact** remote branch
reference rather than a suffix match.
The remote ref query uses `git ls-remote <remote> refs/heads/<branch>` without
version-dependent branch-filter options; exact returned ref and SHA are checked
separately. The original frozen signature is verified **again after checks**
so an OpenSSH allowed-signer validity window expiring during checks blocks
publication, without reopening a substituted signature. Both publication
entrypoints also revalidate the original evidence, signature and protected
trust inputs immediately before invoking creation, after reference checks
and any final host authorization. They do not rerun successful checks or
accept a replacement signed record. A failed revalidation blocks creation;
the remaining external race is subject to the trusted host's controls.

**The SSH signature authenticates the signing key, not human independence by
itself.** Trusted reviewer provisioning, private-key custody, author-to-signer
identity mapping and the protected launch path are deployment obligations.
The wrapper's author-email comparison is an additional defense, not sufficient
proof of separation. An attacker allowed to alter the trust policy, review
signing keys or invocation can defeat the gate.

## Usage

```bash
# Non-mutating preflight:
python3 /path/to/agent-toolkit/adapters/github/guarded_pr.py \
  --repo . --base main --head feature/example \
  --evidence /protected/review-evidence.json \
  --signature /protected/review-evidence.json.sig \
  --trust-policy /protected/review-policy.json

# Only the explicit --create authorizes remote PR creation.
# A ready PR requires the signed gate evidence:
python3 /path/to/agent-toolkit/adapters/github/guarded_pr.py \
  --repo . --base main --head feature/example \
  --evidence /protected/review-evidence.json \
  --signature /protected/review-evidence.json.sig \
  --trust-policy /protected/review-policy.json \
  --create --title "feat: example" --body-file /tmp/pr-description.md

# Draft also requires a completed signed Code Review and passing checks.
# It can remain Draft for other pending work or reviewer discussion:
python3 /path/to/agent-toolkit/adapters/github/guarded_pr.py \
  --repo . --base main --head feature/example \
  --evidence /protected/review-evidence.json \
  --signature /protected/review-evidence.json.sig \
  --trust-policy /protected/review-policy.json \
  --draft --create --title "feat: example" --body-file /tmp/pr-description.md
```

Requires Python 3.10+, Git, OpenSSH `ssh-keygen`, and authenticated GitHub CLI
only for `--create`. The wrapper does not install or configure these tools.
It will fail closed if any required trust anchor or verification is unavailable.

## Boundaries

* `gh pr create` is not invoked when preflight fails. A PR may have been
  created **before** post-creation verification fails: the wrapper reports
  `created_unverified` and the URL rather than claiming success, closing
  the PR or creating a duplicate automatically.
* This is **not a global GitHub authorization boundary**. Other clients
  can still bypass it unless enforced through an approved runtime,
  permission model and repository/organization policy.
* The wrapper cannot prove that repository tests truly cover every relevant
  behavior; the protected policy must represent effective project checks.
* Check subprocesses receive an allowlisted environment and an isolated temporary
  HOME, not the parent process's GitHub/cloud tokens. This **is not a sandbox**:
  trusted callers must still isolate filesystem, network, credentials and PATH
  when executing repository-controlled test commands.
  CI triggered only by PR creation is not a substitute for preflight checks.
* The actual code review belongs to the separate Review context. Neither
  the SSH signature nor the output of the adapter performs a review.

## Tests

`tests/test_guarded_pr.py` uses real local Git and bare remote fixtures,
generates temporary SSH signing keys, tests signed/forged/stale evidence and
protected check-policy failures, and simulates `gh pr create` plus subsequent
`gh api` verification. No real PR is created by the tests.

## Gate Profile Integrity

The protected pre-PR validator accepts only SSHSIG-signed evidence explicitly
declaring `review_profile: gate` for any remote PR, including Draft. Signed `advisory` results,
missing or invalid profiles and independent-looking flags cannot bypass the gate.
The profile is part of the **exact signed JSON bytes**; no adapter may
retroactively promote an advisory finding. An advisory PASS may satisfy the canonical pre-publication review record
when otherwise valid, but does not satisfy this adapter's signed gate. Explicitly nonmaterial questions with
`material:false` may remain without granting false certainty about
material unresolved issues. The signer and protected runtime remain
responsible for actual reviewer independence.

There is **no unsigned Draft path**. Both ready and Draft creation require
`--evidence` and `--signature`, a complete signed independent `PASS`
review for the current base/head, and trusted lint/tests. `--draft` changes
the GitHub PR status only; it cannot bypass review or checks. An incomplete
review may still be reported during **local preparation** without publication.

This optional adapter enforces a **stronger** reviewer-authenticity policy
than the portable canonical advisory pre-publication floor, which permits an
observed complete `advisory` review under an appropriately enforced host.
Neither policy nor this wrapper can prevent direct GitHub API creation
through unrelated credentials or clients. Production enforcement requires
routing PR creation through a trusted entrypoint and limiting bypass paths.

## Planned changes

The signed Review/check gate is not a Design Plan gate. A trusted host handling
planned implementation must also invoke the optional PlanGate (or equivalent
portable contract checks) immediately before publication, reconcile its
repository/head/base with the signed gate result and revalidate actual remote
identity. The existing CLI alone does not authenticate plan approval or
classify retrospective provenance; do not claim that it enforces the whole
plan workflow. No Draft or direct CLI bypass is permitted in a protected host.

For a host that enforces planned work, `adapters.github.planned_pr.publish_planned_pr`
is the reference Python composition entrypoint. Supply the protected PlanGate,
its approved operation event, a host-owned mapping of plan repository identity
to the trusted GitHub repository, and a host callback that attests the
observed remote PR. The function runs the signed gate, authorizes the plan
against the same repo/head/base after checks, revalidates approval before
creation, rechecks the original signed Review and protected trust inputs
after that final authorization, verifies the external result and confirms
it with PlanGate. A
failed confirmation after creation reports `created_unverified`; an uncertain
creation is never automatically repeated.

The host decides applicability from authoritative workflow state, not an
implementation-agent flag. It must restrict direct CLI/API access when this
composition is required, authenticate callback observations and hold exclusive
operation control. Reference rechecks narrow but cannot eliminate the remote
race; GitHub does not provide an atomic plan/review/branch transaction.
