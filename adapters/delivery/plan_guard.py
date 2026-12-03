"""Optional host-facing conformance checks for planned mutation.

The host must authenticate callbacks, isolate the store, and hold exclusive
operation control from inspection through execution and confirmation. This
module does not intercept filesystem writes, Git, or remote provider calls.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess

from adapters.delivery.plans import PlanError


def require(condition, message):
    if not condition:
        raise PlanError(message)


def git(repo, *args):
    try:
        return subprocess.run(
            ["git", "-C", str(repo), *args], check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=30).stdout
    except (subprocess.SubprocessError, OSError) as exc:
        raise PlanError("Git evidence unavailable") from exc


def head(repo):
    return git(repo, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()


def patch_digest(repo, *revisions):
    patch = git(repo, "diff", "--binary", "--no-ext-diff", "--no-textconv",
                "--no-renames", "--no-color", "--ignore-submodules=none",
                "--submodule=short", "--src-prefix=a/", "--dst-prefix=b/",
                *revisions, "--")
    require(bool(patch), "empty intention diff")
    return hashlib.sha256(patch).hexdigest()


class PlanGate:
    """Callbacks are supplied by the trusted host, never by the executor.

    verify_approval(event): authenticate exact developer approval and freshness.
    verify_observation(kind, event): authenticate actual chronological evidence.
    verify_operation(kind, plan, item, event): verify live source/workspace,
      repository identity, operation authority, actual semantic scope, separation,
      required checks, and relevant dependency/remote conditions.
    All callbacks must return literal True for supported evidence.
    """

    def __init__(self, store, verify_approval, verify_observation, verify_operation):
        self.store = store
        self.verify_approval = verify_approval
        self.verify_observation = verify_observation
        self.verify_operation = verify_operation

    def _context(self, event, repo, kind):
        require(isinstance(event, dict), "missing operation evidence")
        plan_id, version = event.get("plan_id"), event.get("version")
        plan, digest = self.store.require_approved(plan_id, version, self.verify_approval)
        require(event.get("digest") == digest, "wrong plan digest")
        root = Path(repo).resolve()
        require(Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve()
                == root, "repository must be the Git root")
        identity = event.get("repository_ref")
        require(any(r["repository_ref"] == identity for r in plan["repositories"]),
                "repository outside plan")
        require(event.get("head_sha") == head(root), "HEAD changed")
        history = []
        for event_kind, observed in self.store.events(plan_id, version):
            if event_kind == "decision":
                continue
            require(observed.get("plan_id") == plan_id and observed.get("version") == version
                    and observed.get("digest") == digest
                    and self.verify_observation(event_kind, observed) is True,
                    "invalid execution history")
            history.append((event_kind, observed))
        # An unresolved blocked/uncertain effect requires host reconciliation,
        # which may be recorded in a revised approved version.
        require(not any(k == "blocked" for k, _ in history), "unresolved execution blocker")
        execution = plan["sections"]["execution_planning"]
        items = execution["pull_requests"] if kind in ("pr", "pr-result") else execution["intentions"]
        field = "pr_ref" if kind in ("pr", "pr-result") else "intention_ref"
        item = next((i for i in items if i["id"] == event.get(field)), None)
        require(item is not None and item["repository_ref"] == identity,
                "item outside approved repository")
        if kind in ("edit", "commit", "commit-result"):
            planned_pr = self._planned_pr(plan, item)
            if planned_pr is not None:
                require(git(root, "symbolic-ref", "--quiet", "HEAD").decode().strip()
                        == "refs/heads/" + planned_pr["head_ref"], "wrong planned PR checkout")
        require(self.verify_operation(kind, plan, item, event) is True,
                "operation, scope, authority or live evidence unverified")
        return plan, item, history, root

    def _record(self, kind, event):
        self.store.record_observation(event["plan_id"], event["version"], kind, event,
                                      lambda e: self.verify_observation(kind, e))

    @staticmethod
    def _completed(history):
        return {e["intention_ref"]: e["commit_sha"] for k, e in history if k in ("commit", "carry-forward")}

    @staticmethod
    def _active(history, item):
        done = PlanGate._completed(history)
        require(item["id"] not in done, "intention already committed")
        require(all(i in done for i in item["depends_on"]), "predecessor not committed")
        starts = [e for k, e in history if k == "start"
                  and e.get("repository_ref") == item["repository_ref"]
                  and e.get("intention_ref") not in done]
        require(len(starts) == 1 and starts[0].get("intention_ref") == item["id"],
                "missing or conflicting pre-edit start")
        return starts[0]

    @staticmethod
    def _planned_pr(plan, item):
        prs = plan["sections"]["execution_planning"]["pull_requests"]
        return next((pr for pr in prs if item["id"] in pr["intention_refs"]), None)

    @staticmethod
    def _branch_head(repo, ref):
        require(isinstance(ref, str) and bool(ref), "missing planned branch")
        git(repo, "check-ref-format", "refs/heads/" + ref)
        return git(repo, "rev-parse", "--verify",
                   "refs/heads/" + ref + "^{commit}").decode().strip()

    def _pr_base(self, plan, pr, history, baseline):
        """Return the approved original base and check all PR predecessors."""
        prs = {p["id"]: p for p in plan["sections"]["execution_planning"]["pull_requests"]}
        dependencies = set()
        pending = list(pr["depends_on"])
        while pending:
            dependency = pending.pop()
            if dependency not in dependencies:
                dependencies.add(dependency)
                pending.extend(prs[dependency]["depends_on"])
        done = self._completed(history)
        require(all(i in done for dep in dependencies for i in prs[dep]["intention_refs"]),
                "PR dependency intentions incomplete")
        base_prs = [p for p in prs.values()
                    if p["repository_ref"] == pr["repository_ref"]
                    and p["head_ref"] == pr["base_ref"]]
        require(len(base_prs) <= 1, "ambiguous planned PR base")
        if not base_prs:
            return baseline["baseline_sha"], False
        predecessor = base_prs[0]
        require(predecessor["id"] in dependencies, "unapproved stacked PR base")
        base_commits = [e for k, e in history if k in ("commit", "carry-forward")
                        and e.get("repository_ref") == pr["repository_ref"]
                        and e["intention_ref"] in predecessor["intention_refs"]]
        return base_commits[-1]["commit_sha"], True

    def _starting_head(self, plan, item, history, repo, baseline):
        """Resolve the chain for this PR, not the last repository-wide commit."""
        pr = self._planned_pr(plan, item)
        prior = [e for k, e in history if k in ("commit", "carry-forward")
                 and e.get("repository_ref") == item["repository_ref"]
                 and (pr is None or e["intention_ref"] in pr["intention_refs"])]
        if pr is None:
            # Local-only plans retain the original repository-wide chain.
            return (prior[-1]["commit_sha"] if prior else baseline["baseline_sha"],
                    not prior)

        require(git(repo, "symbolic-ref", "--quiet", "HEAD").decode().strip()
                == "refs/heads/" + pr["head_ref"], "wrong planned PR checkout")
        expected_base, stacked = self._pr_base(plan, pr, history, baseline)
        require(self._branch_head(repo, pr["base_ref"]) == expected_base,
                "planned PR base requires reconciliation")
        return (prior[-1]["commit_sha"] if prior else expected_base,
                not prior and not stacked)

    def reconcile_completed(self, repo, event):
        """Bind a prior actual commit to a newly approved plan, without rewriting history."""
        plan, item, history, root = self._context(event, repo, "carry-forward")
        declared = next((entry for entry in plan["sections"]["execution_planning"]
                         .get("carried_intentions", [])
                         if entry["intention_ref"] == item["id"]), None)
        require(declared is not None and all(event.get(k) == v for k, v in declared.items()),
                "carry-forward not explicitly approved")
        done = self._completed(history)
        require(item["id"] not in done and all(i in done for i in item["depends_on"]),
                "invalid carry-forward order or replay")
        require(not any(k == "start" and e.get("repository_ref") == item["repository_ref"]
                        and e.get("intention_ref") not in done for k, e in history),
                "active intention must be reconciled first")
        source_version = declared["source_version"]
        source_plan, source_digest = self.store.load(plan["plan_id"], source_version)
        require(source_digest == declared["source_digest"], "carry-forward source digest mismatch")
        source_item = next((i for i in source_plan["sections"]["execution_planning"]["intentions"]
                            if i["id"] == item["id"]), None)
        require(source_item == item, "changed intention cannot be carried forward")
        source_events = self.store.events(plan["plan_id"], source_version)
        matches = [(n, e) for n, (k, e) in enumerate(source_events) if k == "commit"
                   and e.get("evidence_ref") == declared["source_evidence_ref"]]
        require(len(matches) == 1, "missing or ambiguous original commit evidence")
        index, original = matches[0]
        before_commit = source_events[:index]
        decisions = [e for k, e in before_commit if k == "decision"]
        require(bool(decisions) and decisions[-1].get("decision") == "approved"
                and decisions[-1].get("digest") == source_digest,
                "original commit lacks historical approval")
        require(original.get("plan_id") == plan["plan_id"]
                and original.get("version") == source_version
                and original.get("digest") == source_digest
                and original.get("intention_ref") == item["id"]
                and original.get("repository_ref") == item["repository_ref"]
                and original.get("commit_sha") == declared["commit_sha"]
                and self.verify_observation("commit", original) is True,
                "unverified original commit evidence")
        starts = [(n, e) for n, (k, e) in enumerate(before_commit)
                  if k == "start" and e.get("intention_ref") == item["id"]]
        permits = [(n, e) for n, (k, e) in enumerate(before_commit)
                   if k == "verification" and e.get("intention_ref") == item["id"]
                   and e.get("evidence_ref") == original.get("permit_ref")]
        require(len(starts) == len(permits) == 1, "missing original start or permit")
        start_index, source_start = starts[0]
        permit_index, source_permit = permits[0]
        earlier_decisions = [e for k, e in before_commit[:start_index] if k == "decision"]
        require(start_index < permit_index < index and bool(earlier_decisions)
                and earlier_decisions[-1].get("decision") == "approved"
                and earlier_decisions[-1].get("digest") == source_digest
                and source_start.get("evidence_ref") == source_permit.get("start_ref")
                and source_start.get("head_sha") == source_permit.get("head_sha")
                and source_permit.get("intention_refs") == [item["id"]],
                "inconsistent original chronology")
        for kind, observed in (("start", source_start), ("verification", source_permit)):
            require(observed.get("plan_id") == plan["plan_id"]
                    and observed.get("version") == source_version
                    and observed.get("digest") == source_digest
                    and observed.get("repository_ref") == item["repository_ref"]
                    and self.verify_observation(kind, observed) is True,
                    "unverified original start or permit")
        # The host verifies current source/quality obligations and authorization;
        # the local guard proves that the unchanged commit is on the approved chain.
        baseline = next(r for r in plan["repositories"]
                        if r["repository_ref"] == item["repository_ref"])
        expected_parent, _ = self._starting_head(plan, item, history, root, baseline)
        sha = declared["commit_sha"]
        parents = git(root, "rev-list", "--parents", "-n", "1", sha).decode().split()
        require(parents == [sha, expected_parent]
                and source_start.get("head_sha") == expected_parent,
                "carried commit differs from approved chain")
        require(source_permit.get("staged_digest") == patch_digest(root, expected_parent, sha),
                "carried commit differs from original verified staging")
        git(root, "merge-base", "--is-ancestor", sha, event["head_sha"])
        self._record("carry-forward", event)

    def start(self, repo, event):
        plan, item, history, root = self._context(event, repo, "start")
        completed = self._completed(history)
        intentions = plan["sections"]["execution_planning"]["intentions"]
        repo_ids = {i["id"] for i in intentions if i["repository_ref"] == item["repository_ref"]}
        carried = {e["intention_ref"] for e in plan["sections"]["execution_planning"]
                   .get("carried_intentions", [])}
        require((carried & repo_ids) <= completed.keys(), "reconcile carried intentions before new edits")
        require(item["id"] not in completed
                and all(i in completed for i in item["depends_on"]), "invalid intention order")
        require(not any(k == "start" and e.get("repository_ref") == item["repository_ref"]
                        and e.get("intention_ref") not in completed for k, e in history),
                "another intention is active; reconcile before starting")
        baseline = next(r for r in plan["repositories"]
                        if r["repository_ref"] == item["repository_ref"])
        expected_head, initial_workspace = self._starting_head(
            plan, item, history, root, baseline)
        require(event["head_sha"] == expected_head,
                "repository HEAD requires baseline reconciliation")
        require(bool(event.get("workspace_ref")), "missing pre-edit workspace evidence")
        if initial_workspace:
            require(event["workspace_ref"] == baseline["initial_workspace_ref"],
                    "pre-edit workspace differs from approved baseline")
        self._record("start", event)

    def authorize_edit(self, repo, event):
        _, item, history, _ = self._context(event, repo, "edit")
        start = self._active(history, item)
        require(event["head_sha"] == start["head_sha"], "active intention HEAD changed")
        require(event.get("start_ref") == start.get("evidence_ref"), "wrong pre-edit evidence")

    def authorize_commit(self, repo, event):
        _, item, history, root = self._context(event, repo, "commit")
        start = self._active(history, item)
        require(event["head_sha"] == start["head_sha"]
                and event.get("start_ref") == start.get("evidence_ref"), "wrong pre-edit evidence")
        require(event.get("intention_refs") == [item["id"]], "mixed or unknown staged intention")
        require(event.get("staged_digest") == patch_digest(root, "--cached", "HEAD"),
                "staged diff differs from verified intention")
        require(isinstance(event.get("verification_refs"), list)
                and bool(event["verification_refs"]), "missing observed verification")
        self._record("verification", event)

    def confirm_commit(self, repo, event):
        _, item, history, root = self._context(event, repo, "commit-result")
        done = self._completed(history)
        if item["id"] in done:
            require(done[item["id"]] == event.get("commit_sha") == head(root),
                    "conflicting commit result")
            return
        start = self._active(history, item)
        permits = [e for k, e in history if k == "verification"
                   and e.get("intention_ref") == item["id"]
                   and e.get("evidence_ref") == event.get("permit_ref")]
        require(len(permits) == 1, "missing verified pre-commit permit")
        permit = permits[0]
        sha = head(root)
        parents = git(root, "rev-list", "--parents", "-n", "1", sha).decode().split()
        require(event.get("commit_sha") == sha and parents == [sha, start["head_sha"]]
                and permit["head_sha"] == start["head_sha"], "unexpected resulting commit")
        require(permit["staged_digest"] == patch_digest(root, start["head_sha"], sha),
                "committed diff differs from authorized staging")
        self._record("commit", event)

    def authorize_pr(self, repo, event):
        plan, item, history, root = self._context(event, repo, "pr")
        require(event.get("head_ref") == item["head_ref"], "unplanned PR head")
        allowed_bases = [item["base_ref"]] + item.get("conditional_base_refs", [])
        require(event.get("base_ref") in allowed_bases, "unplanned PR base")
        # The host verifier must prove conditions for any pre-approved retarget.
        done = self._completed(history)
        require(all(i in done for i in item["intention_refs"]), "incomplete PR intentions")
        expected = {done[i] for i in item["intention_refs"]}
        base = event.get("base_sha")
        require(isinstance(base, str) and len(base) in (40, 64)
                and all(c in "0123456789abcdef" for c in base), "invalid base SHA")
        baseline = next(r for r in plan["repositories"]
                        if r["repository_ref"] == item["repository_ref"])
        approved_base, _ = self._pr_base(plan, item, history, baseline)
        if event["base_ref"] == item["base_ref"]:
            require(base == approved_base and self._branch_head(root, item["base_ref"]) == base,
                    "planned PR base requires reconciliation")
        # Conditional retargets may refer to a remote-only base. The trusted
        # operation verifier authenticates that exact ref/SHA and condition.
        require(self._branch_head(root, item["head_ref"]) == event["head_sha"], "head ref changed")
        actual = set(git(root, "rev-list", base + ".." + event["head_sha"]).decode().split())
        require(actual == expected, "PR contains missing or unplanned commits")
        # Existing signed Review/check gate remains separate.
        return {"repository": item["repository_ref"], "base_sha": base,
                "head_sha": event["head_sha"], "intention_refs": item["intention_refs"]}

    def confirm_pr(self, repo, event):
        # The trusted host must independently verify the actual remote PR identity.
        self.authorize_pr(repo, event)
        self._context(event, repo, "pr-result")
        require(bool(event.get("remote_pr_ref")), "missing observed remote PR")
        self._record("pr", event)
