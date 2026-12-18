"""Pure native-first model-routing contract tests (not host runtime)."""
from __future__ import annotations

import copy
import unittest
from pathlib import Path

from adapters.execution.capability_policy import (
    discover_canonical_agents, load_reference_policy, resolve_profile,
)
from adapters.execution.model_choice import (
    begin, change, close, set_session_preference, revoke_session_preference,
)
from adapters.execution.native_claude import prepare_native_agent_request as _prepare

def prepare_fixture_request(selection, *, agent_name, allowed_subagents,
                                 current_snapshot=None, now=1003,
                                 max_age_seconds=60, snapshot_provenance_verified=True):
    return _prepare(
        selection, agent_name=agent_name, allowed_subagents=allowed_subagents,
        current_snapshot=current_snapshot or snapshot(), now=now,
        max_age_seconds=max_age_seconds,
        snapshot_provenance_verified=snapshot_provenance_verified,
        current_choice=choice(), choice_provenance_verified=True,
    )

from adapters.execution.native_model_router import (
    RoutingError, validate_snapshot, resolve_native_model,
    record_host_request, observe_host_result,
)

ROOT = Path(__file__).resolve().parents[1]
CATALOG = discover_canonical_agents(ROOT)
POLICY = load_reference_policy(ROOT, catalog=CATALOG)


def choice(mode="automatic", execution_id="run-A"):
    return begin(execution_id, str(ROOT), mode=mode,
                 decision_evidence_ref="human-event:choice-7",
                 user_choice_verified=True, native_auto_available=False)["choice"]


def recommendation(selected=None, context="requirements", kind="requirements_refinement",
                   risk="medium", **kw):
    selected = selected or choice()
    return resolve_profile(selected, context=context, policy=POLICY, catalog=CATALOG,
                           task={
                               "kind": kind, "risk": risk,
                               "verification": "concrete",
                               "semantic_change": False,
                               "evidence_refs": ["approved:task-1"],
                               **kw,
                           },
                           source_evidence_verified=True)


def model(mid, alias, tier, effort=None, *, provider="anthropic",
          available=True, permitted=True, tier_basis="evaluation",
          features=None):
    return {
        "model_id": mid, "delegate_alias": alias, "provider": provider,
        "capability_tier": tier, "tier_basis": tier_basis,
        "tier_source_ref": f"eval:{mid}" if tier_basis == "evaluation" else None,
        "supported_efforts": effort if effort is not None else ["low", "medium", "high"],
        "effort_source_ref": f"docs:{mid}",
        "available": available, "permitted": permitted,
        "features": features if features is not None else ["tools"],
        "capability_source_ref": f"host:{mid}",
    }


def snapshot(models=None, host="claude-code", version="2.1.292",
             execution_id="run-A", captured_at=1000, controls=None, provider=None):
    return {
        "schema_version": 1, "host": host, "host_version": version,
        "surface": "agent-tool", "execution_id": execution_id,
        "workspace_ref": str(ROOT), "snapshot_ref": "host:snapshot-1",
        "captured_at": captured_at,
        "source_kind": "host_observed", "source_ref": "host:inventory-1",
        "controls": controls if controls is not None else {
            "per_invocation": True, "model_override": True,
            "effort_override": True, "model_observable": True,
            "effort_observable": True, "source_ref": "host:controls-1",
        },
        "models": models if models is not None else [
            model("fixture-economy", "haiku", "economy"),
            model("fixture-balanced", "sonnet", "balanced"),
            model("fixture-advanced", "opus", "advanced"),
        ],
    }


def resolve(selected=None, recommended=None, observed=None, *,
            consent_proof=True, inventory_proof=True,
            **kwargs):
    return resolve_native_model(
        selected if selected is not None else choice(),
        recommended if recommended is not None else recommendation(selected),
        observed if observed is not None else snapshot(),
        task_ref="task-1", host="claude-code", workspace_ref=str(ROOT),
        current_provider="anthropic", required_features=["tools"],
        now=1003, max_age_seconds=60,
        consent_provenance_verified=consent_proof,
        snapshot_provenance_verified=inventory_proof,
        **kwargs,
    )


def request(selection=None):
    s = selection or resolve()
    return record_host_request(s, event={
        "host": "claude-code", "execution_id": "run-A",
        "task_ref": "task-1", "delegation_ref": "host:delegation-1",
        "model_alias": s["delegate_alias"], "effort": s["reasoning_effort"],
        "event_kind": "native_agent_tool_call", "evidence_ref": "host:tool-call-1",
    }, event_provenance_verified=True)


def observation(alias="opus", effort="high"):
    return {
        "host": "claude-code", "execution_id": "run-A",
        "task_ref": "task-1", "delegation_ref": "host:delegation-1",
        "observed_model_alias": alias, "observed_effort": effort,
        "event_kind": "native_agent_execution", "evidence_ref": "host:run-1",
    }


class NativeRouterTests(unittest.TestCase):
    def test_current_execution_rubric_catalog_covers_recommendation_routing_and_session(self):
        import json
        data = json.loads((ROOT / "evals/execution/cases.json").read_text())
        ids = {case["id"] for case in data["cases"]}
        self.assertEqual({x for x in ids if x.startswith("MS-R3-")},
                         {f"MS-R3-{i:02d}" for i in range(1, 21)})
        self.assertEqual({x for x in ids if x.startswith("MS-R2-")},
                         {f"MS-R2-{i:02d}" for i in range(1, 18)})
        self.assertEqual({x for x in ids if x.startswith("MS-SESSION-")},
                         {f"MS-SESSION-{i:02d}" for i in range(1, 11)})
        self.assertEqual(len(data["cases"]), len(ids))
        for case in data["cases"]:
            self.assertEqual([check["mode"] for check in case["checks"]],
                             ["presence", "presence", "absence"])

    def test_preserve_always_skips_inventory_and_routing(self):
        state = resolve_native_model(
            choice("preserve"), None, None, task_ref="task-1",
            host="claude-code", workspace_ref=str(ROOT),
            current_provider="anthropic", now=1003, max_age_seconds=60,
        )
        self.assertEqual(state["state"], "NO_OVERRIDE")
        self.assertIsNone(state["model_id"])

    def test_unverified_user_choice_provenance_cannot_route(self):
        result = resolve(consent_proof=False)
        self.assertEqual(result["state"], "FALLBACK")
        self.assertIn("unverified_user_choice_provenance", result["reason_codes"])
        self.assertIsNone(result["delegate_alias"])

    def test_advanced_high_finds_attributable_candidate(self):
        x = resolve()
        self.assertEqual(x["state"], "SELECTED")
        self.assertEqual((x["delegate_alias"], x["reasoning_effort"]),
                         ("opus", "high"))
        self.assertEqual(x["application_status"], "not_attempted")
        self.assertIn("eval:fixture-advanced", x["provenance_refs"])

    def test_economy_low_chooses_light_eligible_candidate(self):
        rec = recommendation(context="implementation", kind="mechanical",
                             risk="low")
        self.assertEqual(rec["capability_tier"], "economy")
        x = resolve(recommended=rec)
        self.assertEqual(x["delegate_alias"], "haiku")
        self.assertEqual(x["reasoning_effort"], "low")

    def test_stable_minimal_excess_then_model_id(self):
        ss = snapshot(models=[
            model("test-advanced-z", "opus", "advanced"),
            model("test-advanced-a", "sonnet", "advanced"),
            model("test-balanced", "haiku", "balanced"),
        ])
        a = resolve(observed=ss)
        b = resolve(observed=ss)
        self.assertEqual(a, b)
        self.assertEqual(a["model_id"], "test-advanced-a")

    def test_missing_effort_support_never_falls_back_to_unrequested_level(self):
        ss = snapshot(models=[model("trial", "opus", "advanced", ["low", "medium"])])
        x = resolve(observed=ss)
        self.assertEqual(x["state"], "FALLBACK")
        self.assertIsNone(x["reasoning_effort"])

    def test_missing_evaluated_tier_is_not_advanced(self):
        ss = snapshot(models=[model("marketing", "opus", "advanced", tier_basis="unknown")])
        x = resolve(observed=ss)
        self.assertEqual(x["state"], "FALLBACK")

    def test_unknown_or_blocked_availability_never_selected(self):
        for field, value in (("available", None), ("available", False),
                             ("permitted", None), ("permitted", False)):
            with self.subTest(field=field, value=value):
                mm = model("candidate", "opus", "advanced")
                mm[field] = value
                self.assertEqual(resolve(observed=snapshot(models=[mm]))["state"],
                                 "FALLBACK")

    def test_provider_boundary_never_changes_organization_route(self):
        mm = model("foreign", "opus", "advanced", provider="other")
        self.assertEqual(resolve(observed=snapshot(models=[mm]))["state"], "FALLBACK")

    def test_task_features_are_mandatory_not_assumed(self):
        mm = model("no-tools", "opus", "advanced", features=["vision"])
        self.assertEqual(resolve(observed=snapshot(models=[mm]))["state"], "FALLBACK")

    def test_empty_snapshot_and_missing_discovery(self):
        self.assertEqual(resolve(observed=snapshot(models=[]))["state"], "FALLBACK")
        state = resolve_native_model(
            choice(), recommendation(), None, task_ref="task-1",
            host="claude-code", workspace_ref=str(ROOT),
            current_provider="anthropic", now=1003, max_age_seconds=60,
            consent_provenance_verified=True,
            snapshot_provenance_verified=True,
        )
        self.assertEqual(state["state"], "UNSUPPORTED")

    def test_stale_and_unverified_snapshots_are_not_inferred_usable(self):
        self.assertEqual(resolve(observed=snapshot(captured_at=800))["state"],
                         "FALLBACK")
        self.assertEqual(resolve(inventory_proof=False)["state"], "UNVERIFIED")

    def test_disabled_host_controls_report_unsupported(self):
        controls = snapshot()["controls"]
        controls["effort_override"] = False
        self.assertEqual(resolve(observed=snapshot(controls=controls))["state"],
                         "UNSUPPORTED")

    def test_cross_execution_or_workspace_inventory_rejected(self):
        ss = snapshot(execution_id="run-B")
        with self.assertRaises(RoutingError):
            resolve(observed=ss)
        ss = snapshot()
        ss["workspace_ref"] = "/elsewhere"
        with self.assertRaises(RoutingError):
            resolve(observed=ss)

    def test_invalid_inventory_types_and_duplicate_models_rejected(self):
        bads = []
        a = snapshot()
        a["host"] = []
        bads.append(a)
        a = snapshot()
        a["models"][0]["tier_basis"] = []
        bads.append(a)
        a = snapshot()
        a["models"][0]["available"] = "true"
        bads.append(a)
        a = snapshot()
        a["models"].append(copy.deepcopy(a["models"][0]))
        bads.append(a)
        a = snapshot()
        a["controls"]["per_invocation"] = 1
        bads.append(a)
        for data in bads:
            with self.subTest(case=data):
                with self.assertRaises(RoutingError):
                    validate_snapshot(data)

    def test_insufficient_task_evidence_is_not_a_selection(self):
        rec = recommendation()
        rec["status"] = "insufficient_evidence"
        self.assertEqual(resolve(recommended=rec)["state"], "FALLBACK")

    def test_wrong_round2_execution_revision_is_rejected(self):
        rec = recommendation()
        rec["decision_revision"] += 1
        with self.assertRaises(RoutingError):
            resolve(recommended=rec)
        changed = choice(execution_id="run-B")
        with self.assertRaises(RoutingError):
            resolve(selected=changed)

    def test_builder_uses_documented_claude_native_agent_arguments(self):
        args = prepare_fixture_request(resolve(),
                                           agent_name="requirements-specifier",
                                           allowed_subagents=["requirements-specifier"])
        self.assertEqual(args["state"], "PREPARED")
        self.assertEqual(args["tool"], "Agent")
        self.assertEqual(args["arguments"], {
            "subagent_type": "requirements-specifier", "model": "opus",
            "effort": "high",
        })
        self.assertEqual(args["application_status"], "not_attempted")

    def test_qualified_plugin_subagent_ids_are_accepted_only_if_host_allowed(self):
        selected = resolve()
        for qualified in ("agent-toolkit:requirements-specifier",
                          "agent-toolkit:review:security"):
            with self.subTest(agent=qualified):
                request = prepare_fixture_request(
                    selected, agent_name=qualified, allowed_subagents=[qualified])
                self.assertEqual(request["state"], "PREPARED")
                self.assertEqual(request["arguments"]["subagent_type"], qualified)
        for bad in ("agent-toolkit:", "agent-toolkit::requirements-specifier",
                    "agent-toolkit:review/security", "agent-toolkit:" + "x" * 257):
            with self.subTest(bad=bad):
                with self.assertRaises(RoutingError):
                    prepare_fixture_request(selected, agent_name=bad,
                                                 allowed_subagents=[bad])
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                selected, agent_name="agent-toolkit:requirements-specifier",
                allowed_subagents=["requirements-specifier"])

    def test_pre_dispatch_rechecks_selected_task_features(self):
        selection = resolve()
        self.assertEqual(selection["required_features"], ["tools"])
        fresh = snapshot()
        fresh["models"][-1]["features"] = ["vision"]
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                selection, agent_name="agent-toolkit:requirements-specifier",
                allowed_subagents=["agent-toolkit:requirements-specifier"],
                current_snapshot=fresh)
        # The evaluation still qualifies, but the source of feature evidence
        # can change before delegation: it must be reconciled too.
        changed_provenance = snapshot()
        changed_provenance["models"][-1]["capability_source_ref"] = "host:changed"
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                selection, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"],
                current_snapshot=changed_provenance)
        malformed = copy.deepcopy(selection)
        malformed.pop("required_features")
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                malformed, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"])
        invalid = copy.deepcopy(selection)
        invalid["required_features"] = [[]]
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                invalid, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"])
        valid = prepare_fixture_request(
            selection, agent_name="agent-toolkit:requirements-specifier",
            allowed_subagents=["agent-toolkit:requirements-specifier"])
        self.assertEqual(valid["state"], "PREPARED")

    def test_pre_dispatch_rejects_workspace_drift_and_missing_binding(self):
        selected = resolve()
        self.assertEqual(selected["workspace_ref"], str(ROOT))
        agent = "requirements-specifier"
        allowed = [agent]

        # Unchanged execution and snapshot IDs must not authorize another
        # workspace's permission or capability evidence.
        other_workspace = snapshot()
        other_workspace["workspace_ref"] = "/elsewhere"
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                selected, agent_name=agent, allowed_subagents=allowed,
                current_snapshot=other_workspace)

        missing_binding = copy.deepcopy(selected)
        missing_binding.pop("workspace_ref")
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                missing_binding, agent_name=agent, allowed_subagents=allowed)

        changed_binding = copy.deepcopy(selected)
        changed_binding["workspace_ref"] = "/elsewhere"
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                changed_binding, agent_name=agent, allowed_subagents=allowed)

        self.assertEqual(
            prepare_fixture_request(
                selected, agent_name=agent, allowed_subagents=allowed)["state"],
            "PREPARED")

    def test_pre_dispatch_eligibility_recheck_blocks_disallowed_candidate(self):
        chosen = resolve()
        old = snapshot()
        old["models"][-1]["available"] = False
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                chosen, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"],
                current_snapshot=old)
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                chosen, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"],
                current_snapshot=snapshot(captured_at=800))
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                chosen, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"],
                snapshot_provenance_verified=False)

    def test_model_tier_and_source_drift_requires_reselection(self):
        selected = resolve()
        changed = snapshot()
        changed["models"][-1]["capability_tier"] = "economy"
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                selected, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"],
                current_snapshot=changed)
        changed = snapshot()
        changed["models"][-1]["tier_source_ref"] = "eval:changed"
        with self.assertRaises(RoutingError):
            prepare_fixture_request(
                selected, agent_name="requirements-specifier",
                allowed_subagents=["requirements-specifier"],
                current_snapshot=changed)

    def test_claude_version_and_available_subagent_are_required(self):
        selection = resolve(observed=snapshot(version="2.1.291"))
        with self.assertRaises(RoutingError):
            prepare_fixture_request(selection, agent_name="requirements-specifier",
                                         allowed_subagents=["requirements-specifier"])
        with self.assertRaises(RoutingError):
            prepare_fixture_request(resolve(), agent_name="requirements-specifier",
                                         allowed_subagents=[])
        with self.assertRaises(RoutingError):
            prepare_fixture_request(resolve(), agent_name="requirements-specifier",
                                         allowed_subagents=["git-engineer"])

    def test_request_is_not_observed_and_requires_actual_tool_event(self):
        selected = resolve()
        with self.assertRaises(RoutingError):
            record_host_request(selected, event={}, event_provenance_verified=True)
        requested = request(selected)
        self.assertEqual(requested["state"], "REQUESTED")
        self.assertEqual(requested["application_status"], "requested_not_observed")
        self.assertEqual(selected["state"], "SELECTED")

    def test_partial_host_telemetry_is_unverified_not_observed(self):
        state = observe_host_result(request(), event=observation(effort=None),
                                    event_provenance_verified=True)
        self.assertEqual(state["state"], "UNVERIFIED")
        self.assertIsNone(state["observed_effort"])

    def test_model_or_effort_mismatch_is_conflict_not_silent_success(self):
        for ev in (observation(alias="sonnet"), observation(effort="medium")):
            with self.subTest(event=ev):
                out = observe_host_result(request(), event=ev,
                                          event_provenance_verified=True)
                self.assertEqual(out["state"], "CONFLICT")

    def test_host_observed_model_and_effort_require_same_delegation(self):
        actual = observe_host_result(request(), event=observation(),
                                     event_provenance_verified=True)
        self.assertEqual(actual["state"], "OBSERVED")
        wrong = observation()
        wrong["delegation_ref"] = "host:someone-else"
        with self.assertRaises(RoutingError):
            observe_host_result(request(), event=wrong,
                                event_provenance_verified=True)
        with self.assertRaises(RoutingError):
            observe_host_result(request(), event=observation(),
                                event_provenance_verified=False)

    def test_no_persistent_settings_or_canonical_agent_metadata(self):
        manifest = (ROOT / ".cursor-plugin/plugin.json").read_text()
        canonical = (ROOT / "contexts/requirements/agents/requirements-specifier.md").read_text()
        self.assertNotIn('"model":', manifest)
        self.assertNotIn('"effort":', manifest)
        self.assertNotIn("model:", canonical.split("---", 2)[1])
        self.assertNotIn("effort:", canonical.split("---", 2)[1])
        self.assertEqual(resolve()["application_status"], "not_attempted")

    def test_user_choice_and_plan_remain_unchanged(self):
        c = choice()
        p = recommendation()
        snapshot_c = copy.deepcopy(c)
        snapshot_p = copy.deepcopy(p)
        resolve(selected=c, recommended=p)
        self.assertEqual(c, snapshot_c)
        self.assertEqual(p, snapshot_p)

    def test_review_r3_remains_advanced_and_independent(self):
        rec = recommendation(context="review", kind="review", risk="high",
                             review_risk="R3", critical_concerns=["security"])
        self.assertEqual((rec["capability_tier"], rec["reasoning_effort"]),
                         ("advanced", "high"))
        self.assertEqual(resolve(recommended=rec)["state"], "SELECTED")

    def test_request_host_event_cannot_forge_consent_or_wrong_task(self):
        selected = resolve()
        evt = {
            "host": "claude-code", "execution_id": "run-A",
            "task_ref": "task-another", "delegation_ref": "host:delegation-1",
            "model_alias": "opus", "effort": "high",
            "event_kind": "native_agent_tool_call",
            "evidence_ref": "host:tool-call-1",
        }
        with self.assertRaises(RoutingError):
            record_host_request(selected, event=evt, event_provenance_verified=True)
        with self.assertRaises(RoutingError):
            record_host_request(selected, event={**evt, "task_ref": "task-1"},
                                event_provenance_verified=False)

    def test_routing_alone_does_not_authenticate_execution_event(self):
        out = resolve()
        self.assertEqual(out["state"], "SELECTED")
        self.assertEqual(out["application_status"], "not_attempted")
        self.assertNotIn("delegation_ref", out)
        self.assertEqual(prepare_fixture_request(
            out, agent_name="requirements-specifier",
            allowed_subagents=["requirements-specifier"])["state"], "PREPARED")


class SessionNativeRoutingTests(unittest.TestCase):
    def test_revocation_blocks_recommendation_selection_and_cached_dispatch(self):
        from adapters.execution.capability_policy import PolicyError
        context = {"session_ref": "host:chat", "principal_ref": "host:user",
                   "workspace_ref": str(ROOT), "verified": True, "preference": None}
        context["preference"] = set_session_preference(
            context, str(ROOT), mode="automatic", decision_evidence_ref="human:session",
            user_choice_verified=True)
        selected = begin("run-A", str(ROOT), session_context=context)["choice"]
        def recommend(ctx):
            return resolve_profile(selected, context="requirements", policy=POLICY,
                                   catalog=CATALOG, session_context=ctx,
                                   task={"kind": "requirements_refinement", "risk": "high",
                                         "evidence_refs": ["approved:task-1"]},
                                   source_evidence_verified=True)
        profile = recommend(context)
        routing = resolve(selected=selected, recommended=profile, session_context=context)
        self.assertEqual(routing["state"], "SELECTED")
        dispatch = dict(agent_name="requirements-specifier",
                        allowed_subagents=["requirements-specifier"],
                        current_snapshot=snapshot(), now=1003, max_age_seconds=60,
                        snapshot_provenance_verified=True)
        prepared = _prepare(routing, session_context=context, current_choice=selected,
                            choice_provenance_verified=True, **dispatch)
        self.assertEqual(prepared["state"], "PREPARED")
        self.assertEqual(prepared["arguments"]["model"], routing["delegate_alias"])
        self.assertEqual(prepared["arguments"]["effort"], routing["reasoning_effort"])
        revoked = {**context, "preference": revoke_session_preference(
            context, str(ROOT), decision_evidence_ref="human:revoke", user_choice_verified=True)}
        with self.assertRaises(PolicyError):
            recommend(revoked)
        with self.assertRaises(RoutingError):
            resolve(selected=selected, recommended=profile, session_context=revoked)
        with self.assertRaises(RoutingError):
            _prepare(routing, session_context=revoked, current_choice=selected,
                     choice_provenance_verified=True, **dispatch)
        with self.assertRaises(RoutingError):
            _prepare(routing, current_choice=selected, choice_provenance_verified=True, **dispatch)

        # The session is still active, but a local override changes the execution.
        override = change(selected, "run-A", str(ROOT), mode="preserve",
                          decision_evidence_ref="human:override", user_choice_verified=True,
                          handoff_verified=True)["choice"]
        self.assertEqual(context["preference"]["mode"], "automatic")
        self.assertEqual(override["model_selection"]["revision"], 2)
        with self.assertRaises(RoutingError):
            _prepare(routing, session_context=context, current_choice=override,
                     choice_provenance_verified=True, **dispatch)
        # A new root still inherits the unchanged automatic session preference.
        next_choice = begin("run-B", str(ROOT), session_context=context)["choice"]
        self.assertEqual(next_choice["model_selection"]["mode"], "automatic")
        # Missing or stripped decision binding must never allow a cached dispatch.
        missing = copy.deepcopy(routing)
        del missing["execution_choice"]
        with self.assertRaises(RoutingError):
            _prepare(missing, session_context=context, current_choice=selected,
                     choice_provenance_verified=True, **dispatch)
        with self.assertRaises(RoutingError):
            _prepare(routing, session_context=context, current_choice=selected,
                     choice_provenance_verified=False, **dispatch)

    def test_execution_only_dispatch_requires_current_active_matching_revision(self):
        selected = choice()
        routing = resolve(selected=selected)
        dispatch = dict(agent_name="requirements-specifier",
                        allowed_subagents=["requirements-specifier"],
                        current_snapshot=snapshot(), now=1003, max_age_seconds=60,
                        snapshot_provenance_verified=True, choice_provenance_verified=True)
        self.assertEqual(_prepare(routing, current_choice=selected, **dispatch)["state"],
                         "PREPARED")
        # Required arguments cannot be silently omitted by a caller.
        with self.assertRaises(TypeError):
            _prepare(routing, **dispatch)
        without_proof = {k: v for k, v in dispatch.items() if k != "choice_provenance_verified"}
        with self.assertRaises(TypeError):
            _prepare(routing, current_choice=selected, **without_proof)
        revised = change(selected, "run-A", str(ROOT), mode="automatic",
                         decision_evidence_ref="human:change", user_choice_verified=True,
                         handoff_verified=True)["choice"]
        closed = close(selected, "run-A", str(ROOT), handoff_verified=True)["choice"]
        for current in (None, revised, closed, choice("preserve"), choice(execution_id="run-B")):
            with self.subTest(current=current):
                with self.assertRaises(RoutingError):
                    _prepare(routing, current_choice=current, **dispatch)
        self.assertEqual(_prepare(resolve(selected=revised), current_choice=revised,
                                  **dispatch)["state"], "PREPARED")


if __name__ == "__main__":
    unittest.main()
