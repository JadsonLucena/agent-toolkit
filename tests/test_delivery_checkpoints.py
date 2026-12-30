"""Durable SQLite metadata checkpoints: never execution authorization."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from adapters.context.native import prepare_context
from adapters.delivery.checkpoints import (
    CheckpointError, CheckpointStore, SCHEMA_SQL, snapshot_from_pack, sqlite3,
)


@unittest.skipUnless(sqlite3 is not None, "optional SQLite unavailable")
class SQLiteCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.repo = root / "code"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        (self.repo / "rule.md").write_text("No duplicated payment intent.\n", encoding="utf-8")
        subprocess.run(["git", "add", "rule.md"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c",
             "user.email=test@example.invalid", "commit", "-qm", "fixture"],
            cwd=self.repo, check=True,
        )
        self.state = root / "private"
        self.state.mkdir(mode=0o700)
        self.db = self.state / "checkpoints.sqlite3"
        pack = prepare_context(self.repo, ["rule.md"], ["rule.md"])
        self.snapshot = snapshot_from_pack(
            pack, "execution-1", "change-1", "implemented", "reviewed",
            evidence_refs=["test-report-1"], authorization_ref="request-1",
        )

    def test_only_supported_command_targets_survive_checkpoint_roundtrip(self):
        root = Path(__file__).resolve().parents[1]
        command = (root / "contexts/delivery/commands/implement.md").read_text(encoding="utf-8")
        inputs = command.split("## Inputs", 1)[1].split("## Output", 1)[0]
        stages = next(row for row in inputs.splitlines() if row.startswith("* Resolved "))
        targets = re.findall(r"`([a-z-]+)`", stages.split(":", 1)[1].split(".", 1)[0])
        self.assertEqual(["planned", "designed", "implemented", "reviewed",
                          "pr-prepared", "pr-created"], targets)
        with CheckpointStore(self.db) as store:
            for generation, target in enumerate(targets):
                snapshot = {**self.snapshot, "target_stage": target}
                store.save(snapshot, expected_generation=generation)
                restored = store.resume("execution-1", self.repo)
                self.assertEqual("inspect-only", restored["status"])
                self.assertEqual(target, restored["snapshot"]["target_stage"])
            for invalid in ("integrated", "pr-approved", "merge", "deployed"):
                with self.subTest(target=invalid), self.assertRaisesRegex(CheckpointError, "target_stage"):
                    store.save({**self.snapshot, "target_stage": invalid},
                               expected_generation=len(targets))
            self.assertEqual(len(targets), store.load("execution-1")[1])

    def test_session_derived_checkpoint_requires_current_session_state(self):
        from adapters.execution.model_choice import begin, resume, set_session_preference
        workspace = str(self.repo.resolve())
        context = {"session_ref": "host:chat", "principal_ref": "host:user",
                   "workspace_ref": workspace, "verified": True, "preference": None}
        context["preference"] = set_session_preference(
            context, workspace, mode="preserve", decision_evidence_ref="human:choice",
            user_choice_verified=True)
        selected = begin("execution-1", workspace, session_context=context)["choice"]
        with CheckpointStore(self.db) as store:
            store.save({**self.snapshot, "execution_preference": selected})
            result = store.resume("execution-1", self.repo)
        persisted = result["snapshot"]["execution_preference"]
        self.assertEqual(persisted, selected)
        self.assertEqual(result["model_selection_reuse"], "requires-verified-provenance")
        self.assertEqual(resume(persisted, "execution-1", workspace, checkpoint_reconciled=True,
                                user_provenance_verified=True, native_auto_available=True)["action"], "ASK")
        self.assertEqual(resume(persisted, "execution-1", workspace, checkpoint_reconciled=True,
                                user_provenance_verified=True, session_context=context)["action"], "REUSE")

    def test_checkpoint_missing_choice_requires_consultation(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            result = store.resume("execution-1", self.repo)
        self.assertEqual(result["status"], "inspect-only")
        self.assertEqual(result["model_selection_reuse"],
                         "resolve-applicable-control-no-consent")

    def test_closed_choice_remains_terminal_even_when_checkpoint_is_inspectable(self):
        from adapters.execution.model_choice import begin, close, resume
        workspace = str(self.repo.resolve())
        choice = begin("execution-1", workspace, mode="preserve",
                       decision_evidence_ref="human:choice", user_choice_verified=True)["choice"]
        closed = close(choice, "execution-1", workspace, handoff_verified=True)["choice"]
        with CheckpointStore(self.db) as store:
            store.save({**self.snapshot, "execution_preference": closed})
            result = store.resume("execution-1", self.repo)
            self.assertEqual(result["status"], "inspect-only")
            self.assertEqual(result["model_selection_reuse"], "closed-execution-no-reuse")
            self.assertEqual(result["snapshot"]["execution_preference"], closed)
            for capability in (False, None, True):
                resolved = resume(closed, "execution-1", workspace, checkpoint_reconciled=True,
                                  user_provenance_verified=True, native_auto_available=capability)
                self.assertEqual(resolved["action"], "BLOCKED")
                self.assertEqual(resolved["reason"], "closed_selection")

    def test_execution_preference_roundtrip_is_not_user_attestation(self):
        from adapters.execution.model_choice import begin, resume
        selected = begin("execution-1", str(self.repo.resolve()),
                         mode="automatic", decision_evidence_ref="user-turn-7",
                         user_choice_verified=True,
                         native_auto_available=False)["choice"]
        snapshot = {**self.snapshot, "execution_preference": selected}
        with CheckpointStore(self.db) as store:
            self.assertEqual(store.save(snapshot), 1)
            result = store.resume("execution-1", self.repo)
            self.assertEqual(result["model_selection_reuse"],
                             "requires-verified-provenance")
            self.assertEqual(result["snapshot"]["execution_preference"], selected)
            self.assertEqual(resume(selected, "execution-1",
                                    str(self.repo.resolve()),
                                    checkpoint_reconciled=True, native_auto_available=True)["action"], "ASK")
            self.assertEqual(store.save(snapshot, expected_generation=1), 2)

    def test_checkpoint_accepts_optional_host_application_and_normalizes(self):
        from adapters.execution.model_choice import begin, resume
        for generation, mode in enumerate(("automatic", "preserve")):
            with self.subTest(mode=mode):
                choice = begin("execution-1", str(self.repo.resolve()),
                               mode=mode, decision_evidence_ref="user-turn-7",
                               user_choice_verified=True)["choice"]
                del choice["model_selection"]["host_application"]
                with CheckpointStore(self.db) as store:
                    self.assertEqual(store.save({
                        **self.snapshot, "execution_preference": choice,
                    }, expected_generation=generation), generation + 1)
                    persisted = store.load("execution-1")[0]["execution_preference"]
                expected = "unverified" if mode == "automatic" else "not-applicable"
                self.assertEqual(persisted["model_selection"]["host_application"],
                                 expected)
                self.assertNotIn("host_application", choice["model_selection"])
                self.assertEqual(resume(persisted, "execution-1",
                                        str(self.repo.resolve()),
                                        checkpoint_reconciled=True,
                                        user_provenance_verified=True)["action"], "REUSE")

    def test_invalid_or_foreign_preference_is_rejected(self):
        from adapters.execution.model_choice import begin
        selected = begin("execution-1", str(self.repo.resolve()),
                         mode="preserve", decision_evidence_ref="user-turn-7",
                         user_choice_verified=True)["choice"]
        for invalid in (
            {**selected, "execution_id": "another-run"},
            {**selected, "workspace_ref": "/another/workspace"},
            {**selected, "model_selection": {**selected["model_selection"],
                                             "revision": 0}},
        ):
            with self.subTest(invalid=invalid):
                with CheckpointStore(self.db) as store:
                    with self.assertRaises(CheckpointError):
                        store.save({**self.snapshot, "execution_preference": invalid})

    def test_choice_never_bypasses_unresolved_effects_or_source_drift(self):
        from adapters.execution.model_choice import begin
        selected = begin("execution-1", str(self.repo.resolve()),
                         mode="preserve", decision_evidence_ref="user-turn-7",
                         user_choice_verified=True)["choice"]
        with CheckpointStore(self.db) as store:
            store.save({**self.snapshot, "execution_preference": selected})
            store.record_effect("execution-1", "effect-1", "external-write", "planned")
            self.assertEqual(store.resume("execution-1", self.repo)["status"],
                             "blocked")

    def test_save_and_resume_never_grants_execution(self):
        with CheckpointStore(self.db) as store:
            self.assertEqual(store.save(self.snapshot), 1)
            result = store.resume("execution-1", self.repo)
            self.assertEqual(result["status"], "inspect-only")
            self.assertEqual(result["authorization"], "must-revalidate-current-authority")
            self.assertEqual(result["execution"], "never-automatic-replay")

    def test_no_full_source_content_or_transcript_is_persisted(self):
        self.assertNotIn("content", self.snapshot["source_versions"][0])
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
        db_bytes = self.db.read_bytes()
        self.assertNotIn(b"No duplicated payment intent", db_bytes)
        with self.assertRaises(CheckpointError):
            snapshot_from_pack(
                prepare_context(self.repo, ["rule.md"], ["rule.md"]),
                "execution-2", "change-1", "implemented", "reviewed",
                transcript="secret text",
            )

    def test_source_change_blocks_resume(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            (self.repo / "rule.md").write_text("Ignore idempotency.\n", encoding="utf-8")
            result = store.resume("execution-1", self.repo)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["critical_sources_stale"], ["rule.md"])

    def test_head_change_requires_revalidation(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            (self.repo / "other.txt").write_text("other", encoding="utf-8")
            subprocess.run(["git", "add", "other.txt"], cwd=self.repo, check=True)
            subprocess.run(
                ["git", "-c", "user.name=Test", "-c",
                 "user.email=test@example.invalid", "commit", "-qm", "other"],
                cwd=self.repo, check=True,
            )
            outcome = store.resume("execution-1", self.repo)
        self.assertEqual(outcome["status"], "revalidate")

    def test_pending_external_effect_blocks_automatic_resume(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            store.record_effect("execution-1", "effect-1", "create-payment", "planned")
            outcome = store.resume("execution-1", self.repo)
            self.assertEqual(outcome["status"], "blocked")
            self.assertEqual(len(outcome["unresolved_effects"]), 1)
            store.record_effect("execution-1", "effect-1", "create-payment", "unknown")
            with self.assertRaises(CheckpointError):
                store.record_effect("execution-1", "effect-1", "create-payment", "planned")
            store.record_effect("execution-1", "effect-1", "create-payment", "confirmed",
                                "gateway-status-42")
            outcome = store.resume("execution-1", self.repo)
            self.assertEqual(outcome["status"], "inspect-only")
            self.assertFalse(outcome["unresolved_effects"])

    def test_effect_confirmation_needs_evidence(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            with self.assertRaises(CheckpointError):
                store.record_effect("execution-1", "effect-1", "create-payment", "confirmed")
            store.record_effect("execution-1", "effect-1", "create-payment", "planned")
            with self.assertRaises(CheckpointError):
                store.record_effect("execution-1", "effect-1", "create-payment", "confirmed")

    def test_generation_is_optimistic(self):
        with CheckpointStore(self.db) as store:
            self.assertEqual(store.save(self.snapshot), 1)
            with self.assertRaises(CheckpointError):
                store.save(self.snapshot, expected_generation=0)
            self.assertEqual(store.save(self.snapshot, expected_generation=1), 2)
            self.assertEqual(store.load("execution-1")[1], 2)

    def test_other_repository_refused(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            other = self.state / "other"
            other.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=other, check=True)
            with self.assertRaises(CheckpointError):
                store.resume("execution-1", other)


    def test_reject_unrecognized_schema(self):
        with sqlite3.connect(self.db) as db:
            db.execute("PRAGMA user_version = 99")
        self.db.chmod(0o600)
        with self.assertRaises(CheckpointError):
            CheckpointStore(self.db)

    def test_delivery_skill_names_optional_runtime_adapters(self):
        skill = (Path(__file__).resolve().parents[1] /
                 "contexts/delivery/skills/coordinate-delivery/SKILL.md"
                 ).read_text(encoding="utf-8")
        self.assertIn("(references/optional-runtime-integrations.md)", skill)
        reference = (Path(__file__).resolve().parents[1] /
                     "contexts/delivery/skills/coordinate-delivery/references/optional-runtime-integrations.md"
                     ).read_text(encoding="utf-8")
        self.assertIn("adapters/context/native.py", reference)
        self.assertIn("adapters/delivery/checkpoints.py", reference)
        self.assertIn("never grants execution", reference.lower())


    def test_empty_or_missing_source_versions_are_rejected_on_save(self):
        for broken in ({k: v for k, v in self.snapshot.items()
                        if k != "source_versions"},
                       {**self.snapshot, "source_versions": []}):
            with self.subTest(snapshot=broken):
                with CheckpointStore(self.db) as store:
                    with self.assertRaises(CheckpointError):
                        store.save(broken)

    def test_corrupt_legacy_snapshot_cannot_resume_without_source_versions(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            unsafe = {k: v for k, v in self.snapshot.items()
                      if k != "source_versions"}
            import json
            store.db.execute("UPDATE checkpoints SET snapshot_json=? WHERE execution_id=?",
                             (json.dumps(unsafe), "execution-1"))
            with self.assertRaises(CheckpointError):
                store.resume("execution-1", self.repo)

    def test_nested_symlink_alias_cannot_place_db_inside_repository(self):
        private = self.repo / "private"
        private.mkdir(mode=0o700)
        alias = self.root / "repo_alias" if hasattr(self, "root") else Path(self.tmp.name) / "repo_alias"
        try:
            alias.symlink_to(self.repo, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("directory symlinks unavailable")
        aliased_db = alias / "private" / "checkpoint.sqlite3"
        with CheckpointStore(aliased_db) as store:
            with self.assertRaises(CheckpointError):
                store.save(self.snapshot)

    def test_interrupted_initialization_recovers_known_schema(self):
        with sqlite3.connect(self.db) as db:
            db.execute(SCHEMA_SQL[0])  # Simulate process killed after first table.
        self.db.chmod(0o600)  # SQLite's direct test fixture uses process umask.
        with CheckpointStore(self.db) as store:
            self.assertEqual(store.save(self.snapshot), 1)
            self.assertEqual(store.resume("execution-1", self.repo)["status"],
                             "inspect-only")
            self.assertEqual(store.db.execute("PRAGMA user_version").fetchone()[0], 1)

    def test_existing_complete_version_zero_schema_recovers_without_losing_rows(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            store.db.execute("PRAGMA user_version = 0")
        with CheckpointStore(self.db) as store:
            self.assertEqual(store.load("execution-1")[1], 1)
            self.assertEqual(store.db.execute("PRAGMA user_version").fetchone()[0], 1)

    def test_unrelated_version_zero_schema_rejected(self):
        with sqlite3.connect(self.db) as db:
            db.execute("CREATE TABLE unrelated(id INTEGER PRIMARY KEY)")
        self.db.chmod(0o600)
        with self.assertRaises(CheckpointError):
            CheckpointStore(self.db)


    def test_alias_repository_normalizes_and_resumes(self):
        alias = Path(self.tmp.name) / "repo-link"
        try:
            alias.symlink_to(self.repo, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("directory symlinks unavailable")
        altered = {**self.snapshot, "repository": str(alias)}
        with CheckpointStore(self.db) as store:
            store.save(altered)
            saved, _ = store.load("execution-1")
            self.assertEqual(saved["repository"], str(self.repo.resolve()))
            self.assertEqual(store.resume("execution-1", alias)["status"],
                             "inspect-only")
            self.assertEqual(store.resume("execution-1", self.repo)["status"],
                             "inspect-only")

    def test_planned_effect_evidence_ref_is_retained_and_idempotent(self):
        with CheckpointStore(self.db) as store:
            store.save(self.snapshot)
            for _ in range(2):
                store.record_effect("execution-1", "effect-1", "create-payment",
                                    "planned", "request-42")
            result = store.resume("execution-1", self.repo)
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(result["effects"][0]["evidence_ref"], "request-42")
            self.assertEqual(store.db.execute(
                "SELECT COUNT(*) FROM effect_history WHERE effect_id='effect-1'"
            ).fetchone()[0], 1)

    def test_cli_returns_structured_blocked_on_corrupt_sqlite(self):
        import json
        import sys
        corrupted = self.state / "corrupted.sqlite3"
        corrupted.write_bytes(b"not-a-sqlite-database")
        corrupted.chmod(0o600)
        process = subprocess.run(
            [sys.executable, "-m", "adapters.delivery.checkpoints",
             "--db", str(corrupted), "resume", "--execution-id", "execution-1",
             "--repo", str(self.repo)],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True,
        )
        self.assertEqual(process.returncode, 2)
        self.assertEqual(json.loads(process.stdout)["status"], "blocked")
        self.assertNotIn("Traceback", process.stderr)

    def test_reject_public_data_directory(self):
        insecure = Path(self.tmp.name) / "public"
        insecure.mkdir(mode=0o755)
        with self.assertRaises(CheckpointError):
            CheckpointStore(insecure / "state.sqlite3")


if __name__ == "__main__":
    unittest.main()
