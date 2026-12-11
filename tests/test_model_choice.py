"""Deterministic execution choice policy; host application remains unverified."""
import unittest

from adapters.execution.model_choice import (
    ChoiceError, begin, change, close, inherit, resume, validate_choice,
)


class ModelChoiceTests(unittest.TestCase):
    def choice(self, mode="automatic", host=True, execution_id="run-1",
               workspace_ref="/workspace/one"):
        return begin(execution_id, workspace_ref, mode=mode,
                     decision_evidence_ref="user-turn-1",
                     user_choice_verified=True,
                     native_auto_available=host)

    def test_root_requires_explicit_answer(self):
        result = begin("run-1", "/workspace/one")
        self.assertEqual(result["action"], "ASK")
        self.assertIsNone(result["choice"])
        self.assertFalse(result["native_auto_request"])

    def test_preserve_is_a_no_override_even_if_native_auto_exists(self):
        result = self.choice(mode="preserve")
        self.assertEqual(result["action"], "REUSE")
        self.assertFalse(result["native_auto_request"])
        self.assertEqual(result["choice"]["model_selection"]["host_application"],
                         "not-applicable")

    def test_explicit_auto_may_request_native_selector_but_not_claim_it_ran(self):
        result = self.choice()
        self.assertEqual(result["action"], "REUSE")
        self.assertTrue(result["native_auto_request"])
        self.assertEqual(result["choice"]["model_selection"]["host_application"],
                         "unverified")

    def test_unsupported_host_fallback_never_requests_a_selector(self):
        result = self.choice(host=False)
        self.assertEqual(result["action"], "FALLBACK")
        self.assertFalse(result["native_auto_request"])
        self.assertEqual(result["choice"]["model_selection"]["host_application"],
                         "fallback")
        self.assertEqual(self.choice(host=None)["action"], "FALLBACK")

    def test_no_decision_from_model_or_unverified_provenance(self):
        for checked, ref in ((False, "user-turn-1"), (True, None)):
            self.assertEqual(begin("run-1", "/workspace/one", mode="automatic",
                                   decision_evidence_ref=ref,
                                   user_choice_verified=checked)["action"], "BLOCKED")

    def test_child_inherits_across_commands_and_review_cycles(self):
        current = self.choice()["choice"]
        for _ in range(5):
            result = inherit(current, "run-1", "/workspace/one",
                             handoff_verified=True)
            self.assertEqual(result["action"], "REUSE")
            self.assertEqual(result["choice"], current)
            self.assertFalse(result["native_auto_request"])
            current = result["choice"]
        self.assertEqual(current["model_selection"]["revision"], 1)

    def test_child_without_verified_parent_cannot_reuse(self):
        c = self.choice()["choice"]
        self.assertEqual(inherit(c, "run-1", "/workspace/one")["action"], "BLOCKED")
        self.assertEqual(inherit(None, "run-1", "/workspace/one")["action"], "ASK")

    def test_no_cross_execution_or_workspace_or_concurrent_leakage(self):
        c = self.choice()["choice"]
        self.assertEqual(inherit(c, "run-2", "/workspace/one",
                                 handoff_verified=True)["action"], "BLOCKED")
        self.assertEqual(inherit(c, "run-1", "/workspace/two",
                                 handoff_verified=True)["action"], "BLOCKED")
        self.assertEqual(begin("run-2", "/workspace/one")["action"], "ASK")

    def test_resume_requires_reconciled_checkpoint_and_human_provenance(self):
        c = self.choice()["choice"]
        self.assertEqual(resume(c, "run-1", "/workspace/one")["action"], "BLOCKED")
        self.assertEqual(resume(c, "run-1", "/workspace/one",
                                 checkpoint_reconciled=True)["action"], "ASK")
        self.assertEqual(resume(c, "run-1", "/workspace/one",
                                 checkpoint_reconciled=True,
                                 user_provenance_verified=True)["action"], "REUSE")
        self.assertEqual(resume(None, "run-1", "/workspace/one",
                                 checkpoint_reconciled=True)["action"], "ASK")

    def test_explicit_mode_revision_does_not_mutate_prior_record(self):
        before = self.choice()["choice"]
        after = change(before, "run-1", "/workspace/one", mode="preserve",
                       decision_evidence_ref="user-turn-5", user_choice_verified=True,
                       handoff_verified=True)
        self.assertEqual(after["action"], "REUSE")
        self.assertEqual(after["choice"]["model_selection"]["revision"], 2)
        self.assertEqual(after["choice"]["model_selection"]["mode"], "preserve")
        self.assertEqual(before["model_selection"]["mode"], "automatic")
        self.assertFalse(after["native_auto_request"])

    def test_optional_host_application_is_normalized_without_mutating_source(self):
        for mode, expected in (("automatic", "unverified"),
                               ("preserve", "not-applicable")):
            with self.subTest(mode=mode):
                choice = self.choice(mode=mode)["choice"]
                del choice["model_selection"]["host_application"]
                normalized = validate_choice(choice)
                self.assertEqual(normalized["model_selection"]["host_application"],
                                 expected)
                self.assertNotIn("host_application", choice["model_selection"])
                self.assertEqual(inherit(choice, "run-1", "/workspace/one",
                                         handoff_verified=True)["action"], "REUSE")
                self.assertEqual(resume(choice, "run-1", "/workspace/one",
                                        checkpoint_reconciled=True,
                                        user_provenance_verified=True)["action"], "REUSE")
                choice["model_selection"]["unexpected"] = "unsafe"
                with self.assertRaises(ChoiceError):
                    validate_choice(choice)

    def test_change_to_automatic_requests_native_selection_when_supported(self):
        before = self.choice(mode="preserve")["choice"]
        result = change(before, "run-1", "/workspace/one", mode="automatic",
                        decision_evidence_ref="user-turn-2", user_choice_verified=True,
                        handoff_verified=True, native_auto_available=True)
        self.assertEqual(result["action"], "REUSE")
        self.assertTrue(result["native_auto_request"])
        self.assertEqual(result["choice"]["model_selection"]["revision"], 2)
        self.assertEqual(result["choice"]["model_selection"]["host_application"],
                         "unverified")
        self.assertEqual(before["model_selection"]["mode"], "preserve")
        self.assertFalse(inherit(result["choice"], "run-1", "/workspace/one",
                                 handoff_verified=True)["native_auto_request"])

    def test_change_to_automatic_without_verified_native_support_falls_back(self):
        for supported in (False, None):
            with self.subTest(supported=supported):
                before = self.choice(mode="preserve")["choice"]
                result = change(before, "run-1", "/workspace/one", mode="automatic",
                                decision_evidence_ref="user-turn-2",
                                user_choice_verified=True, handoff_verified=True,
                                native_auto_available=supported)
                self.assertEqual(result["action"], "FALLBACK")
                self.assertFalse(result["native_auto_request"])
                self.assertEqual(result["choice"]["model_selection"]["mode"], "automatic")
                self.assertEqual(result["choice"]["model_selection"]["host_application"],
                                 "fallback")
                self.assertEqual(result["choice"]["model_selection"]["revision"], 2)
        self.assertEqual(change(before, "run-1", "/workspace/one", mode="automatic",
                                decision_evidence_ref="user-turn-2",
                                user_choice_verified=True, handoff_verified=True,
                                native_auto_available=1)["action"], "BLOCKED")

    def test_cannot_self_authorize_mode_change(self):
        c = self.choice()["choice"]
        self.assertEqual(change(c, "run-1", "/workspace/one", mode="preserve",
                                decision_evidence_ref="user-turn-5",
                                handoff_verified=True)["action"], "BLOCKED")

    def test_closed_execution_cannot_be_reused(self):
        c = self.choice()["choice"]
        stopped = close(c, "run-1", "/workspace/one", handoff_verified=True)
        self.assertEqual(stopped["action"], "CLOSED")
        self.assertEqual(inherit(stopped["choice"], "run-1", "/workspace/one",
                                 handoff_verified=True)["action"], "BLOCKED")
        self.assertEqual(resume(stopped["choice"], "run-1", "/workspace/one",
                                 checkpoint_reconciled=True,
                                 user_provenance_verified=True)["action"], "ASK")

    def test_malformed_or_extra_fields_rejected(self):
        c = self.choice()["choice"]
        c["model_selection"]["model"] = "some-model"
        with self.assertRaises(ChoiceError):
            validate_choice(c)
        del c["model_selection"]["model"]
        c["model_selection"]["revision"] = True
        with self.assertRaises(ChoiceError):
            validate_choice(c)

    def test_malicious_unhashable_fields_and_host_flags_do_not_crash(self):
        c = self.choice()["choice"]
        c["model_selection"]["mode"] = []
        with self.assertRaises(ChoiceError):
            validate_choice(c)
        c["model_selection"]["mode"] = "automatic"
        c["model_selection"]["status"] = []
        with self.assertRaises(ChoiceError):
            validate_choice(c)
        c["model_selection"]["status"] = "active"
        c["model_selection"]["host_application"] = []
        with self.assertRaises(ChoiceError):
            validate_choice(c)
        self.assertEqual(begin("run-1", "/workspace/one", mode=[],
                               user_choice_verified=True,
                               decision_evidence_ref="user-turn-1")["action"], "BLOCKED")
        self.assertEqual(begin("run-1", "/workspace/one", mode="automatic",
                               user_choice_verified=True,
                               decision_evidence_ref="user-turn-1",
                               native_auto_available=1)["action"], "BLOCKED")

    def test_model_report_is_not_runtime_attestation(self):
        c = self.choice()["choice"]
        c["model_selection"]["host_application"] = "supported"
        self.assertEqual(validate_choice(c)["model_selection"]["host_application"],
                         "supported")
        # validate_choice checks shape only, not the truth of this claimed event.
        self.assertEqual(inherit(c, "run-1", "/workspace/one",
                                 handoff_verified=True)["action"], "REUSE")


if __name__ == "__main__":
    unittest.main()
