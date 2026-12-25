"""Regression tests for routing-catalog validity and runtime-event scoring."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from routing_evals import (  # noqa: E402
    capability_inventory,
    make_template,
    score_observations,
    validate_catalog,
)


class RoutingEvalsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = capability_inventory(ROOT)

    def case(self, **changes):
        case = {
            "id": "skill-example-positive",
            "kind": "skill",
            "mode": "implicit",
            "prompt": "Review these examples for requirements readiness without editing any files.",
            "expected": ["requirements-validation"],
            "forbidden": ["requirements-definition"],
        }
        case.update(changes)
        return case

    def observations(self, results, **overrides):
        data = {
            "schema_version": 1,
            "host": "cursor",
            "host_version": "3.29.15",
            "plugin_revision": "0123456789abcdef",
            "results": results,
        }
        data.update(overrides)
        return data

    def event(self, name, kind="skill"):
        return {
            "kind": kind,
            "name": name,
            "action": "activated",
            "origin": "host",
            "evidence_ref": "log:test-event-1",
        }

    def test_inventory_has_specific_requirement_skill_names(self):
        skills = self.inventory["skill"]
        self.assertIn("requirements-definition", skills)
        self.assertIn("requirements-validation", skills)
        self.assertNotIn("definition", skills)
        self.assertNotIn("validation", skills)

    def test_catalog_validity(self):
        import json
        catalog = json.loads((ROOT / "evals/routing/cases.json").read_text(encoding="utf-8"))
        self.assertEqual([], validate_catalog(catalog, self.inventory))
        self.assertGreaterEqual(len(catalog["cases"]), 40)
        self.assertEqual({"skill", "agent", "command", "rule"}, {c["kind"] for c in catalog["cases"]})
        self.assertTrue(any(not c["expected"] for c in catalog["cases"]))

    def test_rejects_unknown_capability(self):
        catalog = {"schema_version": 1, "cases": [self.case(expected=["not-a-real-skill"])]}
        self.assertIn("unknown skill expected", " ".join(validate_catalog(catalog, self.inventory)))

    def test_rejects_overlapping_expected_and_forbidden(self):
        catalog = {"schema_version": 1, "cases": [self.case(forbidden=["requirements-validation"])]}
        self.assertIn("overlap", " ".join(validate_catalog(catalog, self.inventory)))

    def test_delivery_and_neighbors_have_natural_language_routing_cases(self):
        catalog = json.loads((ROOT / "evals/routing/cases.json").read_text(encoding="utf-8"))
        cases = {case["id"]: case for case in catalog["cases"]}
        expectations = {
            "command-deliver-natural-end-to-end": "implement",
            "command-deliver-natural-readiness-only": "implement",
            "command-requirements-natural-only": "plan",
            "command-design-natural-only": "design",
            "command-review-natural-advisory": "code-review",
            "command-pr-natural-only": "create-pr",
            "command-fix-pr-natural": "fix-pr",
        }
        for identifier, command in expectations.items():
            with self.subTest(case=identifier):
                case = cases[identifier]
                self.assertEqual("explicit", case["mode"])
                self.assertEqual("command", case["kind"])
                self.assertEqual([command], case["expected"])
                self.assertNotIn("/", case["prompt"], "exercise intent discovery without slash aliases")
        for identifier in (
            "command-requirements-natural-only",
            "command-design-natural-only",
            "command-review-natural-advisory",
            "command-pr-natural-only",
            "command-fix-pr-natural",
        ):
            self.assertIn("implement", cases[identifier]["forbidden"])

    def test_command_must_be_explicit_when_expected(self):
        catalog = {"schema_version": 1, "cases": [
            self.case(kind="command", expected=["code-review"], forbidden=[], mode="implicit")
        ]}
        self.assertIn("Commands must use explicit", " ".join(validate_catalog(catalog, self.inventory)))

    def test_optional_companion_passes_without_false_positive(self):
        case = self.case(allowed_companions=["requirements-elicitation"])
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed",
            "events": [
                self.event("requirements-validation"),
                self.event("requirements-elicitation"),
            ],
        }]))
        self.assertEqual("PASS", report["status"])
        self.assertEqual(1, report["true_positives"])
        self.assertEqual(1, report["permitted_companion_activations"])
        self.assertEqual(0, report["false_positives"])
        self.assertEqual(1.0, report["precision"])
        self.assertEqual(1.0, report["recall"])

    def test_companion_alone_cannot_substitute_required_activation(self):
        case = self.case(allowed_companions=["requirements-elicitation"])
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed",
            "events": [self.event("requirements-elicitation")],
        }]))
        self.assertEqual("FAIL", report["status"])
        self.assertEqual(1, report["false_negatives"])
        self.assertEqual(1, report["permitted_companion_activations"])
        self.assertEqual(0, report["false_positives"])
        self.assertEqual(0.0, report["recall"])

    def test_unlisted_companion_is_still_a_false_positive(self):
        case = self.case(allowed_companions=["requirements-elicitation"])
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed",
            "events": [
                self.event("requirements-validation"),
                self.event("example-discovery"),
            ],
        }]))
        self.assertEqual("FAIL", report["status"])
        self.assertEqual(1, report["false_positives"])
        self.assertEqual(["example-discovery"], report["failures"][0]["unexpected"])

    def test_catalog_rejects_unknown_or_duplicate_companions(self):
        for allowed, reason in (
            (["missing-skill"], "unknown skill allowed_companions"),
            (["requirements-elicitation", "requirements-elicitation"], "duplicate allowed_companions"),
            ("requirements-elicitation", "allowed_companions must be an array"),
            ([123], "all capability names must be strings"),
        ):
            with self.subTest(allowed=allowed):
                catalog = {"schema_version": 1, "cases": [
                    self.case(allowed_companions=allowed)
                ]}
                self.assertIn(reason, " ".join(validate_catalog(catalog, self.inventory)))

    def test_catalog_rejects_companion_overlap_with_required_or_forbidden(self):
        for allowed, reason in (
            (["requirements-validation"], "expected and allowed_companions overlap"),
            (["requirements-definition"], "forbidden and allowed_companions overlap"),
        ):
            with self.subTest(allowed=allowed):
                catalog = {"schema_version": 1, "cases": [
                    self.case(allowed_companions=allowed)
                ]}
                self.assertIn(reason, " ".join(validate_catalog(catalog, self.inventory)))

    def test_implicit_command_cannot_be_disguised_as_companion(self):
        catalog = {"schema_version": 1, "cases": [
            self.case(kind="command", expected=[], forbidden=["commit"],
                      allowed_companions=["code-review"], mode="implicit")
        ]}
        self.assertIn("Commands must use explicit",
                      " ".join(validate_catalog(catalog, self.inventory)))

    def test_high_risk_rule_companion_uses_real_catalog_case(self):
        import json
        catalog = json.loads((ROOT / "evals/routing/cases.json").read_text(encoding="utf-8"))
        by_id = {case["id"]: case for case in catalog["cases"]}
        high_risk = by_id["rule-high-risk-pattern-context"]
        self.assertEqual(["code-review"], high_risk["allowed_companions"])
        report = score_observations([high_risk], self.observations([{
            "id": high_risk["id"], "status": "observed",
            "events": [
                self.event("high-risk-patterns", kind="rule"),
                self.event("code-review", kind="rule"),
            ],
        }]))
        self.assertEqual("PASS", report["status"])
        self.assertEqual(1, report["permitted_companion_activations"])
        self.assertEqual(0, report["false_positives"])

    def test_pr_skills_allow_only_their_conditional_companions(self):
        cases = {case["id"]: case for case in json.loads(
            (ROOT / "evals/routing/cases.json").read_text(encoding="utf-8"))["cases"]}
        for case_id, allowed, forbidden in (
            ("skill-existing-pr-feedback", ["systematic-debugging", "review-change"], "manage-pull-request"),
            ("skill-creation-no-monitoring", ["review-change"], "handle-pr-feedback"),
        ):
            case = cases[case_id]
            required = case["expected"][0]
            for names, status, companions, missing, unexpected, forbidden_count in (
                ([required], "PASS", 0, 0, 0, 0),
                *[([required, companion], "PASS", 1, 0, 0, 0) for companion in allowed],
                ([required, *allowed], "PASS", len(allowed), 0, 0, 0),
                (allowed, "FAIL", len(allowed), 1, 0, 0),
                ([required, *allowed, forbidden], "FAIL", len(allowed), 0, 1, 1),
            ):
                with self.subTest(case=case_id, names=names):
                    report = score_observations([case], self.observations([{
                        "id": case_id, "status": "observed",
                        "events": [self.event(name) for name in names],
                    }]))
                    self.assertEqual(status, report["status"])
                    self.assertEqual(allowed, case.get("allowed_companions", []))
                    self.assertEqual(companions, report["permitted_companion_activations"])
                    self.assertEqual(missing, report["false_negatives"])
                    self.assertEqual(unexpected, report["false_positives"])
                    self.assertEqual(forbidden_count, report["forbidden_activations"])

    def test_security_design_permits_native_advice_without_requiring_it(self):
        cases = {case["id"]: case for case in json.loads(
            (ROOT / "evals/routing/cases.json").read_text(encoding="utf-8"))["cases"]}
        case = cases["skill-security-design-not-full-audit"]
        for names, status in (
            (["design-solution"], "PASS"),
            (["design-solution", "model-threats"], "PASS"),
            (["design-solution", "assess-security"], "PASS"),
            (["design-solution", "security-audit"], "PASS"),
            (["model-threats"], "FAIL"),
            (["design-solution", "review-change"], "FAIL"),
        ):
            with self.subTest(names=names):
                report = score_observations([case], self.observations([{
                    "id": case["id"], "status": "observed",
                    "events": [self.event(name) for name in names],
                }]))
                self.assertEqual(status, report["status"])
        trivial = cases["skill-security-trivial"]
        for names, status in (([], "PASS"), (["model-threats"], "FAIL"),
                              (["assess-security"], "FAIL"), (["security-audit"], "FAIL")):
            with self.subTest(trivial=names):
                report = score_observations([trivial], self.observations([{
                    "id": trivial["id"], "status": "observed",
                    "events": [self.event(name) for name in names],
                }]))
                self.assertEqual(status, report["status"])

    def test_companions_do_not_disable_negative_routing_guards(self):
        import json
        catalog = json.loads((ROOT / "evals/routing/cases.json").read_text(encoding="utf-8"))
        by_id = {case["id"]: case for case in catalog["cases"]}
        negative = by_id["rule-high-risk-not-default"]
        report = score_observations([negative], self.observations([{
            "id": negative["id"], "status": "observed",
            "events": [
                self.event("code-review", kind="rule"),
                self.event("high-risk-patterns", kind="rule"),
            ],
        }]))
        self.assertEqual("FAIL", report["status"])
        self.assertEqual(1, report["forbidden_activations"])

    def test_positive_activation_passes_with_real_host_reference_field(self):
        case = self.case()
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed",
            "events": [self.event("requirements-validation")]
        }]))
        self.assertEqual("PASS", report["status"])
        self.assertEqual(1.0, report["precision"])
        self.assertEqual(1.0, report["recall"])

    def test_missing_expected_and_unexpected_activation_fail(self):
        case = self.case()
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed",
            "events": [self.event("requirements-definition")]
        }]))
        self.assertEqual("FAIL", report["status"])
        self.assertEqual(1, report["false_positives"])
        self.assertEqual(1, report["false_negatives"])
        self.assertEqual(1, report["forbidden_activations"])

    def test_negative_no_activation_passes_if_actually_observed(self):
        case = self.case(expected=[], forbidden=["requirements-definition"])
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed", "events": []
        }]))
        self.assertEqual("PASS", report["status"])
        self.assertIsNone(report["precision"])
        self.assertIsNone(report["recall"])

    def test_not_run_and_unsupported_never_pass(self):
        cases = [self.case(id="skill-one"), self.case(id="skill-two")]
        report = score_observations(cases, self.observations([
            {"id": "skill-one", "status": "not-run", "events": []},
            {"id": "skill-two", "status": "unsupported", "events": []},
        ]))
        self.assertEqual("INCOMPLETE", report["status"])
        self.assertEqual(0, report["measured_cases"])
        self.assertEqual(1, report["unsupported_cases"])

    def test_model_self_report_is_not_host_evidence(self):
        case = self.case()
        bad = self.event("requirements-validation")
        bad["origin"] = "model"
        with self.assertRaisesRegex(ValueError, "host event"):
            score_observations([case], self.observations([{
                "id": case["id"], "status": "observed", "events": [bad]
            }]))

    def test_missing_evidence_ref_rejected(self):
        case = self.case()
        bad = self.event("requirements-validation")
        bad["evidence_ref"] = ""
        with self.assertRaisesRegex(ValueError, "evidence_ref"):
            score_observations([case], self.observations([{
                "id": case["id"], "status": "observed", "events": [bad]
            }]))

    def test_no_host_revision_cannot_pass(self):
        with self.assertRaisesRegex(ValueError, "plugin_revision"):
            score_observations([self.case()], self.observations([], plugin_revision="not-installed"))

    def test_unmeasured_cases_cannot_claim_events(self):
        with self.assertRaisesRegex(ValueError, "cannot contain activation events"):
            score_observations([self.case()], self.observations([{
                "id": "skill-example-positive", "status": "not-run",
                "events": [self.event("requirements-validation")]
            }]))

    def test_measured_route_requires_host_version(self):
        case = self.case()
        result = {
            "id": case["id"], "status": "observed",
            "events": [self.event("requirements-validation")],
        }
        with self.assertRaisesRegex(ValueError, "host_version"):
            score_observations([case], self.observations([result], host_version="not-recorded"))

    def test_report_includes_coverage_and_true_negatives(self):
        case = self.case(expected=[], forbidden=["requirements-definition"])
        report = score_observations([case], self.observations([{
            "id": case["id"], "status": "observed", "events": []
        }]))
        self.assertEqual(1.0, report["coverage"])
        self.assertEqual(1, report["true_negative_cases"])
        self.assertEqual("3.29.15", report["host_version"])

    def test_template_is_not_run(self):
        case = self.case()
        template = make_template([case], "cursor", "abc")
        self.assertEqual("not-run", template["results"][0]["status"])
        report = score_observations([case], template)
        self.assertEqual("INCOMPLETE", report["status"])
        self.assertEqual(0, report["measured_cases"])


if __name__ == "__main__":
    unittest.main()
