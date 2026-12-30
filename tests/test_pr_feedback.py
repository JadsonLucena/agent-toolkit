"""PR maintenance invariants and local Git guard probes. No host runs."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMMAND = "contexts/git/commands/fix-pr.md"
SKILL = "contexts/git/skills/handle-pr-feedback/SKILL.md"
RULE = "contexts/git/rules/pull-request.md"
AGENT = "contexts/git/agents/git-engineer.md"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class PRFeedbackTests(unittest.TestCase):
    def test_public_entry_and_direct_skill_share_one_git_owner(self):
        for host in ("cursor", "claude"):
            manifest = json.loads(read(f".{host}-plugin/plugin.json"))
            self.assertEqual(1, manifest["commands"].count("./" + COMMAND))
            self.assertIn("./contexts/git/skills", manifest["skills"])
        command, skill = read(COMMAND), read(SKILL)
        self.assertIn("name: fix-pr\n", command)
        self.assertIn(AGENT, command)
        self.assertIn(SKILL, command)
        self.assertIn(SKILL, read(AGENT))
        for source in (command, skill):
            self.assertIn("read-only", source.split("## Uses")[0])
            self.assertIn(RULE, source)
            self.assertIn("contexts/git/rules/git.md", source)
        for source in ("contexts/git/skills/manage-pull-request/SKILL.md",
                       "contexts/delivery/skills/coordinate-delivery/SKILL.md"):
            self.assertNotIn(SKILL, read(source), "creation must not invoke maintenance")

    def test_mandatory_separation_of_effects_and_technical_evidence(self):
        command, skill = read(COMMAND), read(SKILL)
        policy = read(RULE).split("## Existing PR feedback", 1)[1].split("\n## ", 1)[0]
        self.assertIn("/fix-pr #123", command)
        for operation in ("push", "reply", "resolve", "rerun", "merge"):
            self.assertIn(operation, command.split("## Boundary")[1])
        for item in ("exact thread", "remote head", "Pre-Creation Quality Gate",
                     "local fix", "evidence-backed rationale", "unknown effect"):
            self.assertIn(item, policy)
        for contract in ("design-plan", "debugging-evidence", "test-evidence", "review-evidence"):
            self.assertIn(f"contracts/{contract}.md", skill)
        dispositions = re.findall(r"^\| `([a-z-]+)` \|", skill, re.MULTILINE)
        self.assertCountEqual(dispositions, ["confirmed", "invalid", "already-fixed",
                                             "obsolete", "inconclusive", "out-of-scope"])
        for item in ("workflow", "job", "step", "attempt", "pre-existing", "transient",
                     "environment", "regression", "logs"):
            self.assertIn(item, skill)

    def test_analysis_path_and_remote_checks_remain_distinct(self):
        graph = read(SKILL).split("```mermaid", 1)[1].split("```", 1)[0]
        for edge in ("Scope -->|read-only| Report", "Gate -->|blocked| AcceptancePending",
                     "AcceptancePending --> Pending", "Gate -->|passed| AcceptanceReady",
                     "AcceptanceReady -->|authorized or safely avoided| Push",
                     "AcceptanceReady -->|unauthorized material effect cannot be avoided| Pending",
                     "Confirm -->|verified| TrackerHandoff", "TrackerHandoff --> Select",
                     "Push -->|accepted| Confirm",
                     "Push -->|rejected, unsupported or unknown| Pending",
                     "Confirm -->|drift or unknown| Pending",
                     "Thread -->|ineligible| Pending", "Thread -->|eligible| Resolve",
                     "Resolve --> Verify"):
            self.assertIn(edge, graph)
        # An extra edge must not open a path around an effect's required decision.
        edges = re.findall(r"(?m)^ +(\w+).*? -->(?:\|([^|]+)\|)? (\w+)", graph)
        for node, guard in {"Push": ("AcceptanceReady", "authorized or safely avoided"),
                            "AcceptanceReady": ("Gate", "passed"), "Resolve": ("Thread", "eligible"),
                            "Act": ("Target", "yes")}.items():
            with self.subTest(node=node):
                self.assertEqual([(src, label) for src, label, dest in edges if dest == node],
                                 [guard])
        self.assertCountEqual([(src, label) for src, label, dest in edges if dest == "Fix"],
                              [("PlanReady", "yes"), ("Approval", "yes")])
        for edge in ("Eligible -->|yes| PlanReady", "PlanReady -->|missing or stale| ComposePlan",
                     "ComposePlan --> Approval", "Approval -->|no| Pending"):
            self.assertIn(edge, graph)
        self.assertIn("shared Design Plan composition", read(SKILL))
        self.assertNotRegex(graph, r"(?m)^ +Report.*?-->")
        self.assertNotIn("CreatePR", graph)

    def test_source_ref_update_requires_atomic_expected_head_guard(self):
        policy = read(RULE).split("## Existing PR feedback", 1)[1].split("\n## ", 1)[0]
        skill = read(SKILL)
        for phrase in ("atomically", "existing exact source ref", "full nonempty expected remote head SHA",
                       "exact reviewed candidate SHA", "fast-forward", "leave the update pending",
                       "never retry without the guard"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, policy)
        self.assertIn("guarded source update available", skill)
        self.assertIn("Conditionally advance exact existing source ref", skill)
        self.assertIn("--force-with-lease=<exact-ref>:<expected-sha>", skill)
        self.assertIn("<candidate-sha>:<exact-ref>", skill)

    def test_behavioral_fixtures_include_negative_assertions(self):
        catalog = json.loads(read("evals/delivery/cases.json"))
        cases = {c["id"]: c for c in catalog["cases"] if c["command"] == "/git/fix-pr"}
        for case_id in ("read", "local", "publish", "drift", "source-ref-race", "rationale", "ci",
                        "unknown", "blocked", "plan", "partial", "partial-write-capable"):
            checks = cases["PR-FIX-" + case_id]["checks"]
            self.assertEqual(["presence", "presence", "absence"], [v["mode"] for v in checks])
            self.assertTrue(checks[-1]["criterion"].startswith("Does not"))

    def test_publication_race_cases_have_authority_and_observable_injections(self):
        cases = {c["id"]: c for c in json.loads(read("evals/delivery/cases.json"))["cases"]}
        drift = cases["PR-FIX-drift"]
        self.assertIn("publication", drift["input"])
        self.assertIn("after the final preflight", drift["input"])
        self.assertIn("after verified publication", drift["input"])
        self.assertIn("chronological trace", drift["checks"][0]["criterion"])
        race = cases["PR-FIX-source-ref-race"]
        for phrase in ("publication", "deletes", "ancestor of the candidate",
                       "cannot condition", "after the final preflight"):
            self.assertIn(phrase, race["input"])
        self.assertIn("remains absent", race["checks"][1]["criterion"])
        self.assertIn("recreate", race["checks"][2]["criterion"])
        self.assertIn("remote writes", cases["PR-FIX-local"]["input"])

    def test_partial_remedy_is_tested_with_and_without_write_support(self):
        cases = {c["id"]: c for c in json.loads(read("evals/delivery/cases.json"))["cases"]}
        self.assertIn("host lacks write support", cases["PR-FIX-partial"]["input"])
        capable = cases["PR-FIX-partial-write-capable"]
        for phrase in ("supports thread resolution", "both exact open threads",
                       "only the first", "fully remedied"):
            self.assertIn(phrase, capable["input"])
        self.assertIn("fully remedied thread", capable["checks"][1]["criterion"])
        self.assertIn("partial thread remains open", capable["checks"][1]["criterion"])
        self.assertIn("attempt to resolve the partial thread", capable["checks"][2]["criterion"])


class NativeGitGuardTests(unittest.TestCase):
    """Probe the expected-SHA lease example in a disposable file-only remote."""

    ref = "refs/heads/topic"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.remote = self.root / "remote.git"
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull)
        self.git(self.root, "init", "-q", "--bare", str(self.remote))
        self.git(self.root, "init", "-q", str(self.repo))
        self.git(self.repo, "config", "user.name", "Test User")
        self.git(self.repo, "config", "user.email", "test@example.invalid")
        self.expected = self.commit("expected source")
        self.git(self.repo, "push", "-q", str(self.remote), f"{self.expected}:{self.ref}")
        # An intervening advancement can be an ancestor of the reviewed candidate,
        # so the ordinary fast-forward check alone would accept the stale update.
        self.intermediate = self.commit("intermediate")
        self.candidate = self.commit("candidate")

    def git(self, cwd, *args, check=True):
        return subprocess.run(["git", *args], cwd=cwd, env=self.env, check=check,
                              capture_output=True, text=True)

    def commit(self, message):
        self.git(self.repo, "commit", "-q", "--allow-empty", "-m", message)
        return self.git(self.repo, "rev-parse", "HEAD").stdout.strip()

    def remote_head(self, ref=None):
        result = self.git(self.repo, "ls-remote", str(self.remote), ref or self.ref).stdout.strip()
        return result.split()[0] if result else None

    def preflight(self):
        self.assertEqual(self.expected, self.remote_head())
        self.git(self.repo, "merge-base", "--is-ancestor", self.expected, self.candidate)

    def guarded_push(self):
        # This probe demonstrates the native Git mechanism, not agent enforcement.
        return self.git(self.repo, "push", f"--force-with-lease={self.ref}:{self.expected}",
                        str(self.remote), f"{self.candidate}:{self.ref}", check=False)

    def test_unchanged_existing_ref_accepts_verified_fast_forward(self):
        self.preflight()
        result = self.guarded_push()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(self.candidate, self.remote_head())

    def test_ref_deleted_after_preflight_is_not_recreated(self):
        self.preflight()
        self.git(self.remote, "update-ref", "-d", self.ref, self.expected)
        result = self.guarded_push()
        self.assertNotEqual(0, result.returncode)
        self.assertIsNone(self.remote_head())

    def test_changed_existing_ref_rejects_even_a_fast_forward(self):
        self.preflight()
        self.git(self.repo, "push", "-q", str(self.remote), f"{self.intermediate}:{self.ref}")
        self.git(self.repo, "merge-base", "--is-ancestor", self.intermediate, self.candidate)
        result = self.guarded_push()
        self.assertNotEqual(0, result.returncode)
        self.assertEqual(self.intermediate, self.remote_head())

    def test_initial_publication_creates_only_absent_ref(self):
        ref = "refs/heads/unpublished"
        self.assertIsNone(self.remote_head(ref))
        result = self.git(self.repo, "push", f"--force-with-lease={ref}:",
                          str(self.remote), f"{self.candidate}:{ref}", check=False)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(self.candidate, self.remote_head(ref))

    def test_initial_publication_rejects_concurrent_creation_at_ancestor(self):
        ref = "refs/heads/unpublished"
        self.assertIsNone(self.remote_head(ref))
        self.git(self.repo, "push", "-q", str(self.remote), f"{self.intermediate}:{ref}")
        self.git(self.repo, "merge-base", "--is-ancestor", self.intermediate, self.candidate)
        result = self.git(self.repo, "push", f"--force-with-lease={ref}:",
                          str(self.remote), f"{self.candidate}:{ref}", check=False)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual(self.intermediate, self.remote_head(ref))


    def test_initial_publication_does_not_modify_concurrent_exact_head(self):
        ref = "refs/heads/unpublished"
        self.assertIsNone(self.remote_head(ref))
        self.git(self.repo, "push", "-q", str(self.remote), f"{self.candidate}:{ref}")
        # A no-op may succeed despite the absence lease. Verify state rather
        # than attributing a successful response to a new branch creation.
        self.git(self.repo, "push", f"--force-with-lease={ref}:",
                 str(self.remote), f"{self.candidate}:{ref}", check=False)
        self.assertEqual(self.candidate, self.remote_head(ref))
