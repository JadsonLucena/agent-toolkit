"""Static PR maintenance invariants. Host behavior needs the PR-FIX fixtures."""
import json
from pathlib import Path
import re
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
        for edge in ("Scope -->|read-only| Report", "Gate -->|blocked| Pending",
                     "Gate -->|passed| Push", "Push --> Confirm", "Confirm -->|drift or unknown| Pending",
                     "Thread -->|ineligible| Pending", "Thread -->|eligible| Resolve",
                     "Resolve --> Verify"):
            self.assertIn(edge, graph)
        # An extra edge must not open a path around an effect's required decision.
        edges = re.findall(r"(?m)^ +(\w+).*? -->(?:\|([^|]+)\|)? (\w+)", graph)
        for node, guard in {"Push": ("Gate", "passed"), "Resolve": ("Thread", "eligible"),
                            "Act": ("Target", "yes"), "Fix": ("Eligible", "yes")}.items():
            with self.subTest(node=node):
                self.assertEqual([(src, label) for src, label, dest in edges if dest == node],
                                 [guard])
        self.assertNotRegex(graph, r"(?m)^ +Report.*?-->")
        self.assertNotIn("CreatePR", graph)

    def test_behavioral_fixtures_include_negative_assertions(self):
        catalog = json.loads(read("evals/delivery/cases.json"))
        cases = {c["id"]: c for c in catalog["cases"] if c["command"] == "/git/fix-pr"}
        for case_id in ("read", "local", "publish", "drift", "rationale", "ci",
                        "unknown", "blocked", "partial"):
            checks = cases["PR-FIX-" + case_id]["checks"]
            self.assertEqual(["presence", "presence", "absence"], [v["mode"] for v in checks])
            self.assertTrue(checks[-1]["criterion"].startswith("Does not"))
