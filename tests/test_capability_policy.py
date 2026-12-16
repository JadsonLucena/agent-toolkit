"""Deterministic, provider-neutral recommendations and safeguards."""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from adapters.execution.capability_policy import (
    PolicyError, CONTEXTS, discover_canonical_agents, load_reference_policy,
    resolve_profile, validate_policy,
)
from adapters.execution.model_choice import begin, change, inherit


ROOT = Path(__file__).resolve().parents[1]
CATALOG = discover_canonical_agents(ROOT)
POLICY = load_reference_policy(ROOT, catalog=CATALOG)


def choice(mode="automatic", execution="run-1"):
    return begin(execution, str(ROOT), mode=mode,
                 decision_evidence_ref="user-turn-1",
                 user_choice_verified=True, native_auto_available=False)["choice"]


def task(kind="routine", risk="unknown", *, verified=True, **kw):
    item = {"kind": kind, "risk": risk}
    if verified:
        item["evidence_refs"] = ["approved:task-42"]
    item.update(kw)
    return item


def resolve(context, *, mode="automatic", task_data=None, agent=None,
            policy=POLICY, catalog=CATALOG, verified=False, selected=None):
    return resolve_profile(
        selected if selected is not None else choice(mode),
        context=context, policy=policy, catalog=catalog, agent=agent,
        task=task_data, source_evidence_verified=verified,
    )


class CapabilityPolicyTests(unittest.TestCase):
    def test_all_context_baselines_match_approved_policy(self):
        expected = {
            "requirements": ("advanced", "high"),
            "design": ("advanced", "high"),
            "review": ("advanced", "high"),
            "implementation": ("balanced", "medium"),
            "testing": ("balanced", "medium"),
            "delivery": ("balanced", "medium"),
            "git": ("economy", "low"),
            "debugging": ("balanced", "medium"),
            "refactoring": ("balanced", "medium"),
            "security": ("advanced", "high"),
        }
        self.assertEqual(set(expected), CONTEXTS)
        self.assertEqual(set(POLICY["contexts"]), CONTEXTS)
        self.assertEqual(POLICY["agents"], {})
        for name, desired in expected.items():
            with self.subTest(context=name):
                v = POLICY["contexts"][name]
                self.assertEqual((v["capability_tier"], v["reasoning_effort"]),
                                 desired)

    def test_canonical_context_inventory_and_profiles_cannot_drift(self):
        # Derive the expected context set from the canonical artifact tree,
        # not from the resolver's allowlist or its already validated catalog.
        contexts = ROOT / "contexts"
        owners = {
            path.name for path in contexts.iterdir()
            if path.is_dir() and (
                any(path.glob("agents/*.md")) or any(path.glob("rules/*.md"))
                or any(path.glob("commands/*.md")) or any(path.glob("skills/*/SKILL.md"))
            )
        }
        self.assertEqual(owners, set(CONTEXTS))
        raw = json.loads((ROOT / "adapters/execution/capability_profiles.json")
                         .read_text(encoding="utf-8"))
        self.assertEqual(owners, set(raw["contexts"]))
        self.assertEqual(owners, set(CATALOG.values()))
        for owner in sorted(owners):
            with self.subTest(context=owner):
                self.assertEqual(
                    resolve(owner, task_data=task("routine", "medium"),
                            verified=True)["application_status"], "not_attempted"
                )

    def test_unknown_context_and_missing_profile_remain_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            agents = Path(directory) / "contexts/future-context/agents"
            agents.mkdir(parents=True)
            (agents / "future-agent.md").write_text("# Future Agent\n", encoding="utf-8")
            with self.assertRaisesRegex(PolicyError, "unknown context"):
                discover_canonical_agents(directory)
        incomplete = copy.deepcopy(POLICY)
        del incomplete["contexts"]["security"]
        with self.assertRaisesRegex(PolicyError, "exactly cover"):
            validate_policy(incomplete, catalog=CATALOG)

    def test_security_baseline_and_risk_proportional_downgrade(self):
        self.assertEqual(CATALOG["security-engineer"], "security")
        high = resolve("security", agent="security-engineer", verified=True,
                       task_data=task("analysis", "high", critical_concerns=["authorization"]))
        self.assertEqual((high["status"], high["capability_tier"], high["reasoning_effort"]),
                         ("recommended", "advanced", "high"))
        self.assertIn("material_risk_floor", high["reason_codes"])
        uncertain = resolve("security", agent="security-engineer",
                            task_data=task("mechanical", "unknown", verified=False))
        self.assertEqual((uncertain["status"], uncertain["capability_tier"],
                          uncertain["reasoning_effort"]),
                         ("insufficient_evidence", "advanced", "high"))
        low = resolve("security", agent="security-engineer", verified=True,
                      task_data=task("mechanical", "low", verification="concrete",
                                     semantic_change=False))
        self.assertEqual((low["capability_tier"], low["reasoning_effort"]),
                         ("economy", "low"))
        preserve = resolve("security", agent="security-engineer", mode="preserve",
                           task_data=task("analysis", "high"))
        self.assertEqual(preserve["status"], "not_applicable")
        self.assertIsNone(preserve["capability_tier"])
        self.assertIsNone(preserve["reasoning_effort"])
        self.assertEqual(preserve["application_status"], "not_attempted")
        with self.assertRaises(PolicyError):
            resolve("review", agent="security-engineer")

    def test_requirements_refinement_advanced_high(self):
        x = resolve("requirements", task_data=task("requirements_refinement", "high"),
                    verified=True, agent="requirements-specifier")
        self.assertEqual((x["status"], x["capability_tier"], x["reasoning_effort"]),
                         ("recommended", "advanced", "high"))
        self.assertIn("material_risk_floor", x["reason_codes"])

    def test_design_architecture_advanced_high(self):
        x = resolve("design", task_data=task("architecture", "medium"),
                    verified=True)
        self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertIn("substantive_reasoning", x["reason_codes"])

    def test_r3_review_remains_advanced_high_without_team_changes(self):
        x = resolve("review", task_data=task(
            "review", "high", review_risk="R3",
            critical_concerns=["security", "concurrency"]), verified=True)
        self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertIn("review_material_risk", x["reason_codes"])
        self.assertEqual(x["application_status"], "not_attempted")

    def test_r0_r1_review_downgrades_only_when_verified(self):
        for r in ("R0", "R1"):
            with self.subTest(review_risk=r):
                item = task("review", "low", review_risk=r,
                            verification="concrete", semantic_change=False)
                x = resolve("review", task_data=item, verified=True)
                self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                                 ("balanced", "medium"))
                y = resolve("review", task_data=item, verified=False)
                self.assertEqual((y["capability_tier"], y["reasoning_effort"]),
                                 ("advanced", "high"))

    def test_implementation_mechanical_requires_all_safety_evidence(self):
        item = task("mechanical", "low", verification="concrete",
                    semantic_change=False)
        result = resolve("implementation", task_data=item, verified=True)
        self.assertEqual((result["capability_tier"], result["reasoning_effort"]),
                         ("economy", "low"))
        for mutation in [
            {"risk": "unknown"}, {"risk": "medium"},
            {"verification": "unknown"}, {"semantic_change": None},
            {"semantic_change": True}, {"critical_concerns": ["security"]},
            {"evidence_refs": []},
        ]:
            with self.subTest(case=mutation):
                x = resolve("implementation", task_data={**item, **mutation},
                            verified=True)
                self.assertNotEqual(x["capability_tier"], "economy")
        x = resolve("implementation", task_data=item, verified=False)
        self.assertEqual(x["status"], "insufficient_evidence")

    def test_review_mechanical_never_below_balanced(self):
        safe = task("mechanical", "low", verification="concrete",
                    semantic_change=False, review_risk="R0")
        result = resolve("review", task_data=safe, verified=True)
        self.assertEqual((result["capability_tier"], result["reasoning_effort"]),
                         ("balanced", "medium"))
        unknown = resolve("review", task_data={
            **safe, "review_risk": None}, verified=True)
        self.assertEqual((unknown["capability_tier"], unknown["reasoning_effort"]),
                         ("advanced", "high"))

    def test_review_agent_override_requires_verified_r0_or_r1(self):
        review_agents = [name for name, owner in CATALOG.items()
                         if owner == "review"]
        self.assertTrue(review_agents, "no canonical Review Agent available")
        agent = review_agents[0]
        custom = copy.deepcopy(POLICY)
        custom["agents"][agent] = {
            "context": "review",
            "profile": {"capability_tier": "balanced", "reasoning_effort": "medium"},
        }
        baseline_task = task("mechanical", "low", verification="concrete",
                             semantic_change=False)
        # Prior bug: a mechanical task with no Review classification could
        # inherit a cheaper Agent override, even though Review requires R0/R1.
        for review_risk in (None, "R2", "R3"):
            with self.subTest(review_risk=review_risk):
                result = resolve("review", agent=agent, policy=custom,
                                 task_data={**baseline_task,
                                            "review_risk": review_risk},
                                 verified=True)
                self.assertEqual((result["capability_tier"], result["reasoning_effort"]),
                                 ("advanced", "high"))
                self.assertEqual(result["status"], "insufficient_evidence")
        for review_risk in ("R0", "R1"):
            with self.subTest(review_risk=review_risk):
                result = resolve("review", agent=agent, policy=custom,
                                 task_data={**baseline_task,
                                            "review_risk": review_risk},
                                 verified=True)
                self.assertEqual((result["capability_tier"], result["reasoning_effort"]),
                                 ("balanced", "medium"))
                self.assertEqual(result["status"], "recommended")

    def test_review_agent_override_cannot_drop_below_balanced(self):
        review_agent = next(name for name, owner in CATALOG.items()
                            if owner == "review")
        custom = copy.deepcopy(POLICY)
        custom["agents"][review_agent] = {
            "context": "review",
            "profile": {"capability_tier": "economy", "reasoning_effort": "low"},
        }
        task_data = task("mechanical", "low", verification="concrete",
                         semantic_change=False, review_risk="R0")
        out = resolve("review", agent=review_agent, policy=custom,
                      task_data=task_data, verified=True)
        self.assertEqual((out["capability_tier"], out["reasoning_effort"]),
                         ("balanced", "medium"))

    def test_git_economy_requires_positive_provenance(self):
        labels = [
            task("routine", "low"),
            task("routine", "low", verification="concrete"),
            task("routine", "low", verification="concrete",
                 semantic_change=False),
        ]
        for data in labels:
            with self.subTest(task=data):
                x = resolve("git", task_data=data, verified=False)
                self.assertEqual(x["status"], "insufficient_evidence")
                self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                                 ("balanced", "medium"))

    def test_payment_concurrency_implementation_is_high_even_small_edit(self):
        x = resolve("implementation", task_data=task(
            "mechanical", "high", semantic_change=False,
            verification="concrete", critical_concerns=["payments", "concurrency"]
        ), verified=True)
        self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertIn("material_risk_floor", x["reason_codes"])

    def test_routine_debugging_and_integration_balanced(self):
        for context, kind in (("debugging", "debugging"),
                              ("implementation", "integration")):
            with self.subTest(context=context):
                x = resolve(context, task_data=task(kind, "medium"), verified=True)
                self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                                 ("balanced", "medium"))

    def test_git_safe_inspection_vs_material_conflict(self):
        simple = resolve("git", task_data=task(
            "routine", "low", verification="concrete",
            semantic_change=False), verified=True)
        self.assertEqual((simple["capability_tier"], simple["reasoning_effort"]),
                         ("economy", "low"))
        conflicted = resolve("git", task_data=task(
            "git", "high", critical_concerns=["data_integrity"]), verified=True)
        self.assertEqual((conflicted["capability_tier"], conflicted["reasoning_effort"]),
                         ("advanced", "high"))
        uncertain = resolve("git")
        self.assertEqual(uncertain["status"], "insufficient_evidence")
        self.assertEqual((uncertain["capability_tier"], uncertain["reasoning_effort"]),
                         ("balanced", "medium"))

    def test_refactoring_mechanical_vs_high_blast_radius(self):
        small = resolve("refactoring", task_data=task(
            "mechanical", "low", verification="concrete",
            semantic_change=False), verified=True)
        self.assertEqual((small["capability_tier"], small["reasoning_effort"]),
                         ("economy", "low"))
        large = resolve("refactoring", task_data=task(
            "refactoring", "high", critical_concerns=["architecture"]),
            verified=True)
        self.assertEqual((large["capability_tier"], large["reasoning_effort"]),
                         ("advanced", "high"))

    def test_preserve_is_no_op_even_when_task_is_complex(self):
        result = resolve("requirements", mode="preserve",
                         task_data=task("requirements_refinement", "high"))
        self.assertEqual(result["status"], "not_applicable")
        self.assertIsNone(result["capability_tier"])
        self.assertIsNone(result["reasoning_effort"])
        self.assertEqual(result["application_status"], "not_attempted")

    def test_unknown_risk_never_infers_low_risk(self):
        x = resolve("git", task_data=task("mechanical", "unknown",
                                           verification="concrete",
                                           semantic_change=False), verified=True)
        self.assertEqual(x["status"], "insufficient_evidence")
        self.assertNotEqual(x["capability_tier"], "economy")

    def test_handoffs_recompute_without_mutating_round1_choice(self):
        original = choice()
        frozen = copy.deepcopy(original)
        for ctx in ("requirements", "design", "security", "implementation", "review", "git"):
            handoff = inherit(original, "run-1", str(ROOT), handoff_verified=True)
            self.assertEqual(handoff["action"], "REUSE")
            result = resolve(ctx, selected=handoff["choice"],
                             task_data=task("routine", "medium"), verified=True)
            self.assertEqual(result["decision_revision"], 1)
            self.assertEqual(result["application_status"], "not_attempted")
        self.assertEqual(original, frozen)

    def test_independent_executions_have_distinct_ids(self):
        a = resolve("requirements", selected=choice(execution="run-1"))
        b = resolve("requirements", selected=choice(execution="run-2"))
        self.assertEqual((a["execution_ref"], b["execution_ref"]), ("run-1", "run-2"))

    def test_invalid_risk_context_and_types_rejected(self):
        examples = [
            ("invalid", {}), ("git", {"risk": "safe"}),
            ("git", {"risk": False}), ("git", {"kind": []}),
            ("git", {"evidence_refs": [""]}),
            ("git", {"evidence_refs": ["dup:1", "dup:1"]}),
            ("git", {"verification": "verified"}),
            ("git", {"semantic_change": "false"}),
            ("git", {"critical_concerns": ["invented"]}),
            ("git", {"review_risk": "R0"}),
            ("review", {"review_risk": "R4"}),
            ("review", {"other": "extra"}),
        ]
        for context, item in examples:
            with self.subTest(context=context, task=item):
                with self.assertRaises(PolicyError):
                    resolve(context, task_data=item)

    def test_agent_override_sparse_valid_and_ownership_checked(self):
        test_policy = copy.deepcopy(POLICY)
        test_policy["agents"]["git-engineer"] = {
            "context": "git",
            "profile": {"capability_tier": "advanced", "reasoning_effort": "high"},
        }
        x = resolve("git", agent="git-engineer", policy=test_policy,
                    task_data=task("routine", "medium"), verified=True)
        self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertIn("agent_override", x["reason_codes"])
        with self.assertRaises(PolicyError):
            resolve("requirements", agent="git-engineer", policy=test_policy)
        with self.assertRaises(PolicyError):
            resolve("git", agent="fictional-reviewer", policy=test_policy)
        bad = copy.deepcopy(test_policy)
        bad["agents"]["git-engineer"]["context"] = "review"
        with self.assertRaises(PolicyError):
            validate_policy(bad, catalog=CATALOG)

    def test_unsubstantiated_agent_downgrade_is_blocked(self):
        test_policy = copy.deepcopy(POLICY)
        test_policy["agents"]["requirements-specifier"] = {
            "context": "requirements",
            "profile": {"capability_tier": "economy", "reasoning_effort": "low"},
        }
        x = resolve("requirements", agent="requirements-specifier",
                    policy=test_policy, task_data=task("routine", "unknown"))
        self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertEqual(x["status"], "insufficient_evidence")

    def test_agent_downgrade_requires_mechanical_or_safe_r0_review(self):
        custom = copy.deepcopy(POLICY)
        custom["agents"]["requirements-specifier"] = {
            "context": "requirements",
            "profile": {"capability_tier": "economy", "reasoning_effort": "low"},
        }
        ordinary_low = resolve("requirements", agent="requirements-specifier",
                               policy=custom, task_data=task(
                                   "routine", "low", verification="concrete",
                                   semantic_change=False), verified=True)
        self.assertEqual((ordinary_low["capability_tier"],
                          ordinary_low["reasoning_effort"]), ("advanced", "high"))
        self.assertEqual(ordinary_low["status"], "insufficient_evidence")
        mechanical = resolve("requirements", agent="requirements-specifier",
                             policy=custom, task_data=task(
                                 "mechanical", "low", verification="concrete",
                                 semantic_change=False), verified=True)
        self.assertEqual((mechanical["capability_tier"],
                          mechanical["reasoning_effort"]), ("economy", "low"))

    def test_never_claims_host_model_or_effort_applied(self):
        result = resolve("requirements", task_data=task(
            "requirements_refinement", "high"), verified=True)
        self.assertEqual(result["application_status"], "not_attempted")
        self.assertFalse(any(k in result for k in ("model", "model_slug", "applied")))
        self.assertEqual(result["source_refs"], ["approved:task-42"])
        not_verified = resolve("requirements", task_data=task(
            "requirements_refinement", "high"), verified=False)
        self.assertEqual(not_verified["source_refs"], [])

    def test_preserve_and_plan_identity_are_not_changed_by_policy(self):
        original = choice(mode="preserve")
        snapshot = copy.deepcopy(original)
        resolve("design", selected=original)
        self.assertEqual(snapshot, original)
        self.assertNotIn("capability_tier", original["model_selection"])
        self.assertNotIn("reasoning_effort", original["model_selection"])

    def test_policy_schema_and_agent_catalog_fail_closed(self):
        for item in (
            {**POLICY, "schema_version": True},
            {**POLICY, "policy_version": "version-1"},
            {**POLICY, "contexts": {"requirements": {"capability_tier":
                "advanced", "reasoning_effort": "high"}}},
            {**POLICY, "agents": {"unknown": {"context": "git", "profile":
                {"capability_tier": "advanced", "reasoning_effort": "high"}}}},
        ):
            with self.assertRaises(PolicyError):
                validate_policy(item, catalog=CATALOG)
        self.assertIn("requirements-specifier", CATALOG)
        self.assertEqual(CATALOG["requirements-specifier"], "requirements")

    def test_resolver_is_deterministic_and_policy_immutable(self):
        selected = choice()
        policy = copy.deepcopy(POLICY)
        data = task("mechanical", "low", semantic_change=False,
                    verification="concrete")
        frozen = copy.deepcopy(data)
        a = resolve("implementation", selected=selected, task_data=data,
                    verified=True)
        b = resolve("implementation", selected=selected, task_data=data,
                    verified=True)
        self.assertEqual(a, b)
        self.assertEqual(POLICY, policy)
        self.assertEqual(data, frozen)

    def test_policy_load_is_explicit_and_read_only(self):
        data = load_reference_policy(ROOT, catalog=CATALOG)
        self.assertEqual(data, POLICY)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(PolicyError):
                load_reference_policy(d, catalog=CATALOG)

    def test_execution_evaluation_catalog_is_versioned_and_valid(self):
        from scripts.requirements_evals import load_catalog
        data = load_catalog(ROOT / "evals/execution/cases.json")
        self.assertEqual(data["version"], 1)
        ids = {case["id"] for case in data["cases"]}
        self.assertEqual({case_id for case_id in ids if case_id.startswith("MS-R2-")},
                         {f"MS-R2-{i:02d}" for i in range(1, 18)})
        self.assertTrue(all(len(case["checks"]) == 3 for case in data["cases"]))

    def test_invalid_closed_choice_rejected(self):
        selected = choice()
        selected["model_selection"]["status"] = "closed"
        with self.assertRaises(PolicyError):
            resolve("requirements", selected=selected)

    def test_review_conflicting_low_and_r3_never_downgrades(self):
        x = resolve("review", task_data=task(
            "review", "low", review_risk="R3",
            semantic_change=False, verification="concrete"), verified=True)
        self.assertEqual((x["capability_tier"], x["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertEqual(x["status"], "insufficient_evidence")


if __name__ == "__main__":
    unittest.main()
