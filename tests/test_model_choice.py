"""Deterministic execution choice policy; host application remains unverified."""
import unittest

from adapters.execution.model_choice import (
    ChoiceError, begin, change, close, inherit, resume, validate_choice,
    set_session_preference, revoke_session_preference, refresh_session_choice,
    session_choice_current, validate_session_preference,
)


class ModelChoiceTests(unittest.TestCase):
    def choice(self, mode="automatic", host=True, execution_id="run-1",
               workspace_ref="/workspace/one"):
        return begin(execution_id, workspace_ref, mode=mode,
                     decision_evidence_ref="user-turn-1",
                     user_choice_verified=True,
                     native_auto_available=host)

    def test_root_requires_explicit_answer(self):
        result = begin("run-1", "/workspace/one", native_auto_available=True)
        self.assertEqual(result["action"], "ASK")
        self.assertIsNone(result["choice"])
        self.assertFalse(result["native_auto_request"])

    def test_no_verified_control_returns_no_choice_without_prompt(self):
        for availability in (False, None):
            with self.subTest(availability=availability):
                result = begin("run-1", "/workspace/one", native_auto_available=availability)
                self.assertEqual(result["action"], "FALLBACK")
                self.assertIsNone(result["choice"])
                self.assertFalse(result["native_auto_request"])
                self.assertNotIn("available_scopes", result)
                self.assertEqual(inherit(None, "run-1", "/workspace/one",
                                         handoff_verified=True, native_auto_available=availability)["action"], "FALLBACK")
                self.assertEqual(resume(None, "run-1", "/workspace/one",
                                        checkpoint_reconciled=True, native_auto_available=availability)["action"], "FALLBACK")
                self.assertEqual(inherit(None, "run-1", "/workspace/one",
                                         handoff_verified=True, native_auto_available=True)["action"], "ASK")
                self.assertEqual(resume(None, "run-1", "/workspace/one",
                                        checkpoint_reconciled=True, native_auto_available=True)["action"], "ASK")
                self.assertEqual(resume(None, "run-1", "/workspace/one",
                                        native_auto_available=availability)["action"], "BLOCKED")

    def test_first_choice_after_verified_no_choice_execution(self):
        # Caller has reconciled the same active execution, effects and verified
        # absence of any prior choice; flags and the reducer are not host proof.
        execution, workspace = "run-1", "/workspace/one"
        fallback = begin(execution, workspace, native_auto_available=False)
        self.assertEqual(fallback["action"], "FALLBACK")
        self.assertIsNone(fallback["choice"])
        self.assertFalse(fallback["native_auto_request"])
        self.assertEqual(resume(None, execution, workspace,
                                native_auto_available=True)["action"], "BLOCKED")
        asked = resume(None, execution, workspace, checkpoint_reconciled=True,
                       native_auto_available=True)
        self.assertEqual(asked["action"], "ASK")
        self.assertIsNone(asked["choice"])
        self.assertFalse(asked["native_auto_request"])
        self.assertEqual(begin(execution, workspace, mode="automatic",
                               native_auto_available=True,
                               decision_evidence_ref="user-turn-2")["action"], "BLOCKED")
        for mode in ("automatic", "preserve"):
            with self.subTest(mode=mode):
                first = begin(execution, workspace, mode=mode, native_auto_available=True,
                              decision_evidence_ref="user-turn-2", user_choice_verified=True)
                self.assertEqual(first["action"], "REUSE")
                self.assertEqual(first["native_auto_request"], mode == "automatic")
                record = first["choice"]
                self.assertEqual(record["execution_id"], execution)
                self.assertEqual(record["workspace_ref"], workspace)
                selected = record["model_selection"]
                self.assertEqual(selected["revision"], 1)
                self.assertEqual(selected["decision_source"], "explicit_user_choice")
                self.assertEqual(selected["decision_evidence_ref"], "user-turn-2")
                self.assertEqual(selected["scope"], "execution")
                inherited = inherit(record, execution, workspace, handoff_verified=True,
                                    native_auto_available=True)
                self.assertEqual(inherited["choice"], record)
                self.assertFalse(inherited["native_auto_request"])
                revised = change(record, execution, workspace, mode="preserve",
                                 decision_evidence_ref="user-turn-3", user_choice_verified=True,
                                 handoff_verified=True, native_auto_available=True)
                self.assertEqual(revised["choice"]["model_selection"]["revision"], 2)
                stopped = close(revised["choice"], execution, workspace, handoff_verified=True)
                self.assertEqual(stopped["action"], "CLOSED")
                rejected = change(stopped["choice"], execution, workspace, mode="automatic",
                                  decision_evidence_ref="user-turn-4", user_choice_verified=True,
                                  handoff_verified=True, native_auto_available=True)
                self.assertEqual(rejected["action"], "BLOCKED")
                self.assertIsNone(rejected["choice"])
                self.assertFalse(rejected["native_auto_request"])

    def test_scope_options_require_authenticated_session_and_persistence(self):
        ctx = {"session_ref": "host:chat-1", "principal_ref": "host:user-1",
               "workspace_ref": "/workspace/one", "verified": True, "preference": None}
        self.assertEqual(begin("run-1", "/workspace/one", native_auto_available=True)["available_scopes"], ["execution"])
        self.assertEqual(begin("run-1", "/workspace/one", native_auto_available=True,
                               session_context=ctx)["available_scopes"], ["execution"])
        self.assertEqual(begin("run-1", "/workspace/one", native_auto_available=True,
                               session_scope_available=True, session_context=ctx)["available_scopes"], ["execution", "session"])
        self.assertEqual(begin("run-1", "/workspace/one", native_auto_available=True,
                               session_scope_available=True, session_context={**ctx, "verified": False})["available_scopes"], ["execution"])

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
        for available in (False, None, True):
            for choice in (c, None):
                with self.subTest(available=available, present=choice is not None):
                    result = inherit(choice, "run-1", "/workspace/one",
                                     native_auto_available=available)
                    self.assertEqual(result["action"], "BLOCKED")
                    self.assertEqual(result["reason"], "parent_handoff_not_verified")
                    self.assertIsNone(result["choice"])
                    self.assertFalse(result["native_auto_request"])

    def test_missing_record_cannot_refresh_change_or_close(self):
        for verified in (False, True):
            for result in (
                refresh_session_choice(None, "run-1", "/workspace/one",
                                       session_context=None, handoff_verified=verified),
                change(None, "run-1", "/workspace/one", mode="preserve",
                       decision_evidence_ref="human:choice", user_choice_verified=True,
                       handoff_verified=verified),
                close(None, "run-1", "/workspace/one", handoff_verified=verified),
            ):
                with self.subTest(verified=verified, reason=result["reason"]):
                    self.assertEqual(result["action"], "BLOCKED")
                    self.assertIsNone(result["choice"])
                    self.assertFalse(result["native_auto_request"])

    def test_no_cross_execution_or_workspace_or_concurrent_leakage(self):
        c = self.choice()["choice"]
        self.assertEqual(inherit(c, "run-2", "/workspace/one",
                                 handoff_verified=True)["action"], "BLOCKED")
        self.assertEqual(inherit(c, "run-1", "/workspace/two",
                                 handoff_verified=True)["action"], "BLOCKED")
        self.assertEqual(begin("run-2", "/workspace/one", native_auto_available=True)["action"], "ASK")

    def test_resume_requires_reconciled_checkpoint_and_human_provenance(self):
        c = self.choice()["choice"]
        self.assertEqual(resume(c, "run-1", "/workspace/one")["action"], "BLOCKED")
        self.assertEqual(resume(c, "run-1", "/workspace/one",
                                 checkpoint_reconciled=True, native_auto_available=True)["action"], "ASK")
        self.assertEqual(resume(c, "run-1", "/workspace/one",
                                 checkpoint_reconciled=True,
                                 user_provenance_verified=True)["action"], "REUSE")
        self.assertEqual(resume(None, "run-1", "/workspace/one",
                                 checkpoint_reconciled=True, native_auto_available=True)["action"], "ASK")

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
                                 user_provenance_verified=True, native_auto_available=True)["action"], "BLOCKED")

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


class SessionChoiceTests(unittest.TestCase):
    workspace = "/workspace/one"

    def context(self, preference=None, **changes):
        return {"session_ref": "host:chat-1", "principal_ref": "host:user-1",
                "workspace_ref": self.workspace, "verified": True,
                "preference": preference, **changes}

    def set(self, context=None, mode="automatic", evidence="human:choice-1"):
        context = self.context() if context is None else context
        return set_session_preference(context, self.workspace, mode=mode,
                                      decision_evidence_ref=evidence, user_choice_verified=True)

    def root(self, context, execution="run-1", **kw):
        return begin(execution, self.workspace, session_context=context,
                     native_auto_available=True, **kw)

    def test_session_requires_explicit_verified_write_and_read(self):
        with self.assertRaises(ChoiceError):
            set_session_preference(self.context(), self.workspace, mode="automatic",
                                   decision_evidence_ref="human:choice-1")
        with self.assertRaises(ChoiceError):
            self.set(self.context(verified=False))
        preference = self.set()
        first = self.root(self.context(preference), mode="automatic", scope="session",
                          decision_evidence_ref="human:choice-1", user_choice_verified=True)
        second = self.root(self.context(preference), "run-2")
        self.assertEqual(first["action"], "REUSE")
        self.assertEqual(second["action"], "REUSE")
        self.assertNotEqual(first["choice"]["execution_id"], second["choice"]["execution_id"])
        self.assertEqual(first["choice"]["model_selection"], second["choice"]["model_selection"])
        self.assertEqual(second["choice"]["model_selection"]["scope"], "execution")
        self.assertEqual(second["choice"]["model_selection"]["decision_source"],
                         "verified_session_preference")

    def test_no_persistence_without_committed_matching_consent(self):
        result = self.root(None, mode="preserve", scope="session",
                           decision_evidence_ref="human:choice-1", user_choice_verified=True)
        self.assertTrue(result["session_scope_unavailable"])
        self.assertEqual(result["choice"]["model_selection"]["decision_source"], "explicit_user_choice")
        self.assertEqual(self.root(None, "run-2")["action"], "ASK")
        self.assertEqual(self.root(self.context(self.set()), mode="preserve", scope="session",
                                   decision_evidence_ref="human:choice-2",
                                   user_choice_verified=True)["choice"]["model_selection"]["mode"],
                         "preserve")

    def test_explicit_execution_override_does_not_mutate_session(self):
        context = self.context(self.set())
        override = self.root(context, mode="preserve", scope="execution",
                             decision_evidence_ref="human:choice-2", user_choice_verified=True)
        self.assertFalse(override["native_auto_request"])
        self.assertNotIn("session_binding", override["choice"]["model_selection"])
        self.assertEqual(self.root(context, "run-2")["choice"]["model_selection"]["mode"], "automatic")
        self.assertEqual(context["preference"]["revision"], 1)

    def test_identity_provenance_and_shape_isolation(self):
        preference = self.set()
        current = self.root(self.context(preference))["choice"]
        for ctx in (None, self.context(preference, verified=False),
                    self.context(preference, session_ref="host:chat-2"),
                    self.context(preference, principal_ref="host:user-2"),
                    self.context(preference, workspace_ref="/workspace/two")):
            with self.subTest(ctx=ctx):
                self.assertEqual(self.root(ctx, "run-2")["action"], "ASK")
                self.assertFalse(session_choice_current(current, ctx))
        for mutation in ({"revision": True}, {"scope": "execution"},
                         {"mode": []}, {"status": "revoked"}):
            with self.assertRaises(ChoiceError):
                validate_session_preference({**preference, **mutation})

    def test_current_binding_required_on_handoff_and_resume(self):
        context = self.context(self.set())
        current = self.root(context)["choice"]
        self.assertEqual(inherit(current, "run-1", self.workspace, handoff_verified=True, native_auto_available=True)["action"], "ASK")
        self.assertEqual(inherit(current, "run-1", self.workspace, handoff_verified=True,
                                 session_context=context)["action"], "REUSE")
        self.assertEqual(resume(current, "run-1", self.workspace, checkpoint_reconciled=True,
                                user_provenance_verified=True, native_auto_available=True)["action"], "ASK")
        self.assertEqual(resume(current, "run-1", self.workspace, checkpoint_reconciled=True,
                                user_provenance_verified=True, session_context=context)["action"], "REUSE")
        self.assertEqual(resume(current, "run-1", self.workspace, session_context=context)["action"], "BLOCKED")

    def test_revision_revocation_concurrent_roots_and_independent_override(self):
        ctx = self.context(self.set())
        first = self.root(ctx)["choice"]
        second = self.root(ctx, "run-2")["choice"]
        independent = self.root(ctx, "run-3", mode="preserve", decision_evidence_ref="human:3",
                                user_choice_verified=True)["choice"]
        revised = self.context(self.set(ctx, mode="preserve", evidence="human:change"))
        self.assertFalse(session_choice_current(first, revised))
        rebound = refresh_session_choice(first, "run-1", self.workspace, session_context=revised,
                                         handoff_verified=True)
        self.assertEqual(rebound["choice"]["model_selection"]["revision"], 2)
        self.assertEqual(rebound["choice"]["model_selection"]["mode"], "preserve")
        tombstone = revoke_session_preference(revised, self.workspace,
                                             decision_evidence_ref="human:revoke", user_choice_verified=True)
        revoked = self.context(tombstone)
        self.assertEqual(tombstone["revision"], 3)
        self.assertIsNone(tombstone["mode"])
        for old in (first, second, rebound["choice"]):
            self.assertFalse(session_choice_current(old, revoked))
        for capability, action in ((False, "FALLBACK"), (None, "FALLBACK"), (True, "ASK")):
            result = refresh_session_choice(first, "run-1", self.workspace,
                                            session_context=revoked, handoff_verified=True,
                                            native_auto_available=capability)
            self.assertEqual(result["action"], action)
            self.assertIsNone(result["choice"])
            self.assertFalse(result["native_auto_request"])
        self.assertTrue(session_choice_current(independent, revoked))
        self.assertEqual(self.root(revoked, "run-4")["action"], "ASK")
        self.assertEqual(self.set(revoked)["revision"], 4)

    def test_explicit_change_can_replace_revoked_derived_choice_and_close(self):
        ctx = self.context(self.set())
        current = self.root(ctx)["choice"]
        revoked = self.context(revoke_session_preference(
            ctx, self.workspace, decision_evidence_ref="human:revoke",
            user_choice_verified=True))
        self.assertEqual(inherit(current, "run-1", self.workspace, handoff_verified=True,
                                 session_context=revoked, native_auto_available=True)["action"], "ASK")
        changed = change(current, "run-1", self.workspace, mode="preserve",
                         decision_evidence_ref="human:override", user_choice_verified=True,
                         handoff_verified=True, session_context=revoked)
        self.assertEqual(changed["choice"]["model_selection"]["revision"], 2)
        self.assertNotIn("session_binding", changed["choice"]["model_selection"])
        self.assertEqual(close(current, "run-1", self.workspace, handoff_verified=True)["action"], "CLOSED")
        self.assertEqual(inherit(changed["choice"], "run-1", self.workspace,
                                 handoff_verified=True, session_context=revoked)["action"], "REUSE")
        self.assertEqual(self.root(revoked, "run-2")["action"], "ASK")

    def test_revoked_choice_cannot_route_even_if_no_override_path_continues(self):
        ctx = self.context(self.set())
        current = self.root(ctx)["choice"]
        revoked = self.context(revoke_session_preference(ctx, self.workspace,
                              decision_evidence_ref="human:revoke", user_choice_verified=True))
        for result in (inherit(current, "run-1", self.workspace, handoff_verified=True,
                               session_context=revoked, native_auto_available=False),
                       resume(current, "run-1", self.workspace, checkpoint_reconciled=True,
                              user_provenance_verified=True, session_context=revoked, native_auto_available=False)):
            self.assertEqual(result["action"], "FALLBACK")
            self.assertIsNone(result["choice"])
            self.assertFalse(result["native_auto_request"])
        self.assertEqual(inherit(current, "run-1", self.workspace, handoff_verified=True,
                                 session_context=revoked, native_auto_available=True)["action"], "ASK")
        self.assertFalse(session_choice_current(current, revoked))

    def test_pending_failed_revocation_makes_cached_state_unverified(self):
        ctx = self.context(self.set())
        derived = self.root(ctx)["choice"]
        # Host reports failed/conflicting revocation; old state is not current.
        # The reducer does not simulate persistence or host CAS.
        pending = {**ctx, "verified": False}
        self.assertEqual(self.root(pending, "run-2")["action"], "ASK")
        self.assertEqual(inherit(derived, "run-1", self.workspace, handoff_verified=True,
                                 session_context=pending, native_auto_available=True)["action"], "ASK")
        self.assertEqual(resume(derived, "run-1", self.workspace, checkpoint_reconciled=True,
                                user_provenance_verified=True, session_context=pending, native_auto_available=True)["action"], "ASK")
        self.assertFalse(session_choice_current(derived, pending))
        with self.assertRaises(ChoiceError):
            revoke_session_preference(pending, self.workspace, decision_evidence_ref="human:retry",
                                      user_choice_verified=True)


if __name__ == "__main__":
    unittest.main()
