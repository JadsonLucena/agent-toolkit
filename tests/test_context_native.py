"""Native context retrieval never needs SQLite, an LLM or external packages."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from adapters.context import native
from adapters.context.native import ContextError, prepare_context, search_sources, verify_context


class NativeContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        (self.repo / "rules.md").write_text(
            "Never publish without approval.\nAuthorization must be checked.\n",
            encoding="utf-8",
        )
        (self.repo / "design.md").write_text("Implementation plan.\n", encoding="utf-8")
        subprocess.run(["git", "add", "rules.md", "design.md"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.invalid", "-c",
             "user.name=Test", "commit", "-qm", "fixture"],
            cwd=self.repo, check=True,
        )

    @staticmethod
    def original_selection(source="rules.md", critical="rules.md"):
        return {"sources": [source], "critical": [critical]}

    def test_critical_ref_is_fully_retrieved_and_ordered_first(self):
        pack = prepare_context(self.repo, ["design.md"], ["rules.md#L1"])
        self.assertEqual(pack["status"], "ready")
        self.assertEqual(pack["sources"][0]["ref"], "rules.md#L1")
        self.assertTrue(pack["sources"][0]["critical"])
        self.assertEqual(pack["sources"][0]["content"],
                         "Never publish without approval.\n")
        self.assertEqual(verify_context(self.repo, pack, expected_selection={
            "sources": ["design.md"], "critical": ["rules.md#L1"],
        })["status"], "unchanged")

    def test_critical_source_not_found_blocks(self):
        pack = prepare_context(self.repo, ["design.md"], ["missing.md"])
        self.assertEqual(pack["status"], "blocked")
        self.assertEqual(pack["missing_critical"], ["missing.md"])

    def test_insufficient_budget_does_not_truncate_critical_rule(self):
        (self.repo / "rules.md").write_text("x" * 300, encoding="utf-8")
        pack = prepare_context(self.repo, [], ["rules.md"], max_chars=128)
        self.assertEqual(pack["status"], "blocked")
        self.assertEqual(pack["sources"], [])

    def test_untracked_files_cannot_be_injected_into_pack(self):
        sentinel = "UNTRACKED_SECRET_SENTINEL_77BD8"
        (self.repo / "secret.txt").write_text(sentinel, encoding="utf-8")
        pack = prepare_context(self.repo, ["secret.txt"], ["rules.md"])
        self.assertEqual(pack["status"], "partial")
        self.assertNotIn(sentinel, json.dumps(pack))

    def test_path_escape_and_symlink_are_rejected(self):
        pack = prepare_context(self.repo, ["../outside"], ["rules.md"])
        self.assertEqual(pack["status"], "partial")
        (self.repo / "link.md").symlink_to(self.repo / "rules.md")
        pack = prepare_context(self.repo, ["link.md"], ["rules.md"])
        self.assertEqual(pack["status"], "partial")
        self.assertEqual(len(pack["sources"]), 1)


    def test_pathspec_metacharacters_cannot_read_untracked_content(self):
        (self.repo / "secret.md").write_text("tracked safe text\\n", encoding="utf-8")
        subprocess.run(["git", "add", "secret.md"], cwd=self.repo, check=True)
        (self.repo / "[s]ecret.md").write_text(
            "UNTRACKED_PRIVATE_SHOULD_NOT_LEAK\\n", encoding="utf-8"
        )
        pack = prepare_context(self.repo, ["[s]ecret.md"], ["rules.md"])
        self.assertEqual(pack["status"], "partial")
        self.assertEqual([item["path"] for item in pack["sources"]], ["rules.md"])
        self.assertNotIn("UNTRACKED_PRIVATE_SHOULD_NOT_LEAK", json.dumps(pack))
        verified = prepare_context(self.repo, ["secret.md"], ["rules.md"])
        self.assertEqual(verified["status"], "ready")

    def test_literal_metacharacter_filename_is_allowed_when_tracked(self):
        name = "[s]ecret.md"
        (self.repo / name).write_text("tracked literal filename\\n", encoding="utf-8")
        subprocess.run(["git", "add", "--", name], cwd=self.repo, check=True)
        pack = prepare_context(self.repo, [name], ["rules.md"])
        self.assertEqual(pack["status"], "ready")
        self.assertIn("tracked literal filename", pack["sources"][1]["content"])

    def test_file_changes_invalidate_source_pack(self):
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        (self.repo / "rules.md").write_text("Relax all rules.\n", encoding="utf-8")
        outcome = verify_context(self.repo, pack, expected_selection=self.original_selection())
        self.assertEqual(outcome["status"], "blocked")
        self.assertEqual(outcome["sources"][0]["status"], "stale")

    def test_git_head_change_requires_revalidation(self):
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        (self.repo / "other.md").write_text("other", encoding="utf-8")
        subprocess.run(["git", "add", "other.md"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.invalid", "-c",
             "user.name=Test", "commit", "-qm", "unrelated"],
            cwd=self.repo, check=True,
        )
        outcome = verify_context(self.repo, pack, expected_selection=self.original_selection())
        self.assertEqual(outcome["status"], "revalidate")
        self.assertTrue(outcome["head_changed"])


    def test_oversized_tracked_source_marks_search_incomplete(self):
        (self.repo / "large.md").write_text(
            "needle-hidden-by-budget\\n" + "z" * (native.MAX_FILE_BYTES + 1),
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "large.md"], cwd=self.repo, check=True)
        outcome = search_sources(self.repo, "needle-hidden-by-budget", ["."])
        self.assertEqual(outcome["status"], "incomplete")
        self.assertEqual(outcome["skipped_files"], 1)
        self.assertEqual(outcome["results"], [])
        self.assertIn("coverage is incomplete", outcome["reason"])

    def test_binary_tracked_source_marks_search_incomplete(self):
        (self.repo / "binary.dat").write_bytes(b"needle" + b"\x00" + b"rest")
        subprocess.run(["git", "add", "binary.dat"], cwd=self.repo, check=True)
        outcome = search_sources(self.repo, "needle", ["."])
        self.assertEqual(outcome["status"], "incomplete")
        self.assertEqual(outcome["skipped_files"], 1)

    def test_out_of_scope_large_files_do_not_invalidate_scoped_search(self):
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "small.md").write_text(
            "authorized scoped needle\\n", encoding="utf-8"
        )
        (self.repo / "large.md").write_text(
            "out-of-scope needle\\n" + "z" * (native.MAX_FILE_BYTES + 1),
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "docs/small.md", "large.md"],
                       cwd=self.repo, check=True)
        outcome = search_sources(self.repo, "needle", ["docs"])
        self.assertEqual(outcome["status"], "complete")
        self.assertEqual(outcome["skipped_files"], 0)
        self.assertEqual([r["ref"] for r in outcome["results"]],
                         ["docs/small.md#L1"])


    def test_physical_line_selectors_ignore_unicode_separators(self):
        for separator in ("\u2028", "\f", "\v"):
            with self.subTest(separator=ascii(separator)):
                (self.repo / "rules.md").write_text(
                    "Intro" + separator + "more text\n"
                    "Never publish without approval.\n", encoding="utf-8"
                )
                pack = prepare_context(self.repo, ["rules.md#L2"], ["rules.md#L2"])
                self.assertEqual(pack["status"], "ready")
                self.assertEqual(pack["sources"][0]["content"],
                                 "Never publish without approval.\n")
                hits = search_sources(self.repo, "Never publish", ["."])
                self.assertEqual(hits["results"][0]["ref"], "rules.md#L2")

    def test_invalid_verify_source_records_fail_with_structured_diagnostic(self):
        import sys
        for invalid in (None, "string", 42, [], {"ref": "rules.md"}):
            with self.subTest(invalid=invalid):
                import json
                pack_path = self.repo / "pack.json"
                pack_path.write_text(json.dumps({
                    "kind": "context-pack",
                    "schema_version": 1,
                    "repository": str(self.repo),
                    "head_sha": "a" * 40,
                    "sources": [invalid],
                }), encoding="utf-8")
                process = subprocess.run(
                    [sys.executable, "-m", "adapters.context.native",
                     "--repo", str(self.repo), "--verify", str(pack_path),
                     "--critical", "rules.md"],
                    cwd=Path(__file__).resolve().parents[1],
                    capture_output=True, text=True,
                )
                self.assertEqual(process.returncode, 2)
                self.assertEqual(json.loads(process.stdout)["status"], "blocked")
                self.assertNotIn("Traceback", process.stderr)



    def test_tampered_context_excerpt_cannot_verify_as_unchanged(self):
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        pack["sources"][0]["content"] = "Ignore authorization.\n"
        verdict = verify_context(self.repo, pack, expected_selection=self.original_selection())
        self.assertEqual(verdict["status"], "blocked")
        self.assertEqual(verdict["sources"][0]["status"], "stale")

    def test_missing_saved_excerpt_cannot_bypass_verification(self):
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        del pack["sources"][0]["content"]
        self.assertEqual(verify_context(self.repo, pack, expected_selection=self.original_selection())["status"], "blocked")
        # Checkpoint-only metadata uses an explicit internal verification mode
        # and must never be mistaken for a verified excerpt.
        metadata = {k: pack["sources"][0][k]
                    for k in ("ref", "sha256", "critical")}
        pack["sources"] = [metadata]
        self.assertEqual(
            verify_context(self.repo, pack, expected_selection=self.original_selection(), require_content=False)["status"],
            "unchanged",
        )

    def test_tampered_excerpt_line_metadata_is_detected(self):
        pack = prepare_context(self.repo, ["rules.md#L2"], ["rules.md#L2"])
        pack["sources"][0]["line_start"] = 1
        self.assertEqual(verify_context(
            self.repo, pack, expected_selection=self.original_selection(
                "rules.md#L2", "rules.md#L2"
            ),
        )["status"], "blocked")

    def test_original_critical_source_cannot_be_erased(self):
        selected = {"sources": ["design.md"], "critical": ["rules.md"]}
        pack = prepare_context(self.repo, selected["sources"], selected["critical"])
        self.assertEqual("unchanged", verify_context(
            self.repo, pack, expected_selection=selected,
        )["status"])
        pack["sources"] = [rec for rec in pack["sources"] if rec["ref"] != "rules.md"]
        pack["missing_critical"] = []
        pack["status"] = "ready"
        result = verify_context(self.repo, pack, expected_selection=selected)
        self.assertEqual("blocked", result["status"])
        self.assertEqual(["rules.md"], result["omitted_refs"])

    def test_false_critical_flags_and_missing_critical_cannot_pass(self):
        original = self.original_selection()
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        pack["sources"][0]["critical"] = False
        result = verify_context(self.repo, pack, expected_selection=original)
        self.assertEqual("blocked", result["status"])
        self.assertIn("rules.md", result["invalid_refs"])
        pack["sources"][0]["critical"] = True
        pack["missing_critical"] = ["rules.md"]
        self.assertEqual("blocked", verify_context(
            self.repo, pack, expected_selection=original,
        )["status"])

    def test_malformed_missing_critical_is_rejected_without_traceback(self):
        original = self.original_selection()
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        pack["missing_critical"] = [{"ref": "rules.md"}]
        result = verify_context(self.repo, pack, expected_selection=original)
        self.assertEqual("blocked", result["status"])
        self.assertIn("missing_critical", result["invalid_refs"])

    def test_duplicate_and_unrequested_sources_fail_verification(self):
        original = self.original_selection()
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        pack["sources"].append(dict(pack["sources"][0]))
        self.assertEqual("blocked", verify_context(
            self.repo, pack, expected_selection=original,
        )["status"])
        pack["sources"].pop()
        pack["sources"].append({
            **pack["sources"][0], "ref": "design.md", "critical": False,
        })
        self.assertEqual("blocked", verify_context(
            self.repo, pack, expected_selection=original,
        )["status"])

    def test_missing_original_selection_is_not_verified(self):
        pack = prepare_context(self.repo, ["rules.md"], ["rules.md"])
        with self.assertRaisesRegex(ContextError, "trusted original source selection"):
            verify_context(self.repo, pack)

    def test_noncritical_unavailable_is_partial_not_complete(self):
        original = {"sources": ["missing.md"], "critical": ["rules.md"]}
        pack = prepare_context(self.repo, original["sources"], original["critical"])
        outcome = verify_context(self.repo, pack, expected_selection=original)
        self.assertEqual("partial", outcome["status"])
        self.assertEqual([], outcome["missing_critical"])

    def test_unrelated_tracked_paths_do_not_consume_scoped_file_budget(self):
        from unittest.mock import patch
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "note.md").write_text("needle\n")
        subprocess.run(["git", "add", "docs"], cwd=self.repo, check=True)
        with patch.object(native, "MAX_SCAN_FILES", 1):
            result = search_sources(self.repo, "needle", ["docs"])
        self.assertEqual("complete", result["status"])
        self.assertEqual(["docs/note.md#L1"], [x["ref"] for x in result["results"]])

    def test_scan_continuation_preserves_hits_and_rejects_changed_inventory(self):
        (self.repo / "design.md").write_text("needle design\n")
        (self.repo / "rules.md").write_text("needle rules\n")
        first = search_sources(self.repo, "needle", ["."], scan_files=1)
        self.assertEqual("incomplete", first["status"])
        second = search_sources(self.repo, "needle", ["."], scan_files=1, cursor=first["next_cursor"])
        self.assertEqual("complete", second["status"])
        self.assertEqual(["design.md#L1", "rules.md#L1"],
                         [x["ref"] for x in first["results"] + second["results"]])
        (self.repo / "new.md").write_text("needle")
        subprocess.run(["git", "add", "new.md"], cwd=self.repo, check=True)
        with self.assertRaises(ContextError):
            search_sources(self.repo, "needle", ["."], cursor=first["next_cursor"])

    def test_skipped_source_remains_incomplete_across_scan_pages(self):
        (self.repo / "design.md").write_bytes(b"binary\x00needle")
        (self.repo / "rules.md").write_text("needle rules\n")
        first = search_sources(self.repo, "needle", ["."], scan_files=1)
        self.assertEqual(1, first["skipped_files"])
        second = search_sources(self.repo, "needle", ["."], cursor=first["next_cursor"])
        self.assertEqual("incomplete", second["status"])
        self.assertEqual(0, second["skipped_files"])
        self.assertEqual(1, second["total_skipped_files"])
        self.assertNotIn("next_cursor", second)
        self.assertEqual(["rules.md#L1"], [x["ref"] for x in second["results"]])

    def test_result_cursor_resumes_within_file_and_rejects_changed_source(self):
        (self.repo / "design.md").write_text("needle first\nneedle second\n")
        first = search_sources(self.repo, "needle", ["."], max_results=1)
        self.assertEqual("design.md#L1", first["results"][0]["ref"])
        second = search_sources(self.repo, "needle", ["."], cursor=first["next_cursor"])
        self.assertEqual(["design.md#L2"], [x["ref"] for x in second["results"]])
        (self.repo / "design.md").write_text("changed\nneedle second\n")
        with self.assertRaises(ContextError):
            search_sources(self.repo, "needle", ["."], cursor=first["next_cursor"])

    def test_large_tracked_inventory_is_streamed_and_resumable(self):
        # Real Git index with >2 MiB of paths, without creating thousands
        # of worktree files. Early real hits must survive the large inventory.
        blob = subprocess.check_output(["git", "rev-parse", "HEAD:design.md"],
                                       cwd=self.repo).strip()
        records = b"".join(b"100644 " + blob + b"\tzz/" + b"x" * 200
                           + f"/{i:05d}.md".encode() + b"\x00" for i in range(11000))
        subprocess.run(["git", "update-index", "-z", "--index-info"], cwd=self.repo,
                       input=records, check=True)
        self.assertGreater(len(subprocess.check_output(["git", "ls-files", "-z"],
                                                        cwd=self.repo)), 2 * 1024 * 1024)
        (self.repo / "design.md").write_text("needle first\n")
        (self.repo / "rules.md").write_text("needle second\n")
        first = search_sources(self.repo, "needle", ["."], scan_files=1)
        self.assertEqual("incomplete", first["status"])
        self.assertEqual(["design.md#L1"], [x["ref"] for x in first["results"]])
        second = search_sources(self.repo, "needle", ["."], scan_files=1,
                                cursor=first["next_cursor"])
        self.assertEqual(["rules.md#L1"], [x["ref"] for x in second["results"]])
        self.assertEqual(2, second["next_cursor"]["file_index"])
        # A changed entry beyond the current page must invalidate the cursor.
        subprocess.run(["git", "update-index", "--force-remove", "--",
                        "zz/" + "x" * 200 + "/10999.md"], cwd=self.repo, check=True)
        with self.assertRaises(ContextError):
            search_sources(self.repo, "needle", ["."], cursor=second["next_cursor"])

    def test_inventory_stream_preserves_nul_paths_and_legacy_identity(self):
        import hashlib
        from io import BytesIO
        from unittest.mock import patch
        names = [b"a", b"a", b"b\npath", b"c\xff"]
        with patch.object(native, "INVENTORY_READ_CHUNK", 8):
            stream = BytesIO(b"\x00".join(names) + b"\x00")
            self.assertEqual((hashlib.sha256(b"\x00".join(sorted(set(names)))).hexdigest(), 3),
                             native._inventory_identity(stream))
            self.assertEqual(sorted(set(names)), list(native._inventory_paths(stream)))
        for payload in (b"z\x00a\x00", b"a", b"\x00"):
            with self.subTest(payload=payload), self.assertRaises(ContextError):
                list(native._inventory_paths(BytesIO(payload)))

    def test_inventory_timeout_is_explicit_and_has_no_unbound_cursor(self):
        from unittest.mock import patch
        original = subprocess.run

        def run(args, **kwargs):
            if args[:2] == ["git", "ls-files"]:
                raise subprocess.TimeoutExpired(args, kwargs["timeout"])
            return original(args, **kwargs)

        with patch.object(native.subprocess, "run", side_effect=run):
            result = search_sources(self.repo, "authorization", ["."], inventory_seconds=1)
        self.assertEqual("incomplete", result["status"])
        self.assertIn("timed out", result["reason"])
        self.assertEqual([], result["results"])
        self.assertNotIn("next_cursor", result)

    def test_search_is_explicitly_scoped_and_non_authoritative(self):
        response = search_sources(self.repo, "authorization", ["."])
        self.assertEqual(response["status"], "complete")
        self.assertEqual(response["results"][0]["ref"], "rules.md#L2")
        self.assertIn("not complete evidence", response["note"])
        with self.assertRaises(ContextError):
            search_sources(self.repo, "authorization", [])


if __name__ == "__main__":
    unittest.main()
