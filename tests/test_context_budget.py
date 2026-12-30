"""Static source accounting, not host token or activation evidence."""
from pathlib import Path
import tempfile
import unittest

from scripts.context_budget import source_budget


class ContextBudgetTests(unittest.TestCase):
    def test_deduplicates_cycles_and_keeps_conditional_sources_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = {
                "contexts/x/commands/run.md": "## Uses\n* Rule: `contexts/x/rules/x.md`\n* Skill: `contexts/x/skills/go/SKILL.md`\n* Optional input contract: `contracts/extra.md`\n",
                "contexts/x/rules/x.md": "## Uses\n* Rule: `contexts/x/rules/x.md`\n",
                "contexts/x/skills/go/SKILL.md": "## Uses\n* Rule: `contexts/x/rules/x.md`\n## Composes\n* Conditional: `contexts/y/skills/go/SKILL.md`\nRead [detail](references/detail.md).\n",
                "contexts/x/skills/go/references/detail.md": "Read [go](../SKILL.md).",
                "contexts/y/skills/go/SKILL.md": "## Uses\n* Input contract: `contracts/extra.md`\n",
                "contracts/extra.md": "é",
            }
            for name, content in docs.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            report = source_budget(root, ["contexts/x/commands/run.md"])
            declared = set(report["declared_files"])
            self.assertEqual(declared, set(list(docs)[:3]))
            self.assertEqual(set(report["possible_files"]), set(docs))
            self.assertEqual(report["possible_bytes"], sum(len(s.encode()) for s in docs.values()))
            self.assertEqual(report["declared_bytes"], sum(len(docs[s].encode()) for s in declared))
            self.assertEqual(report["broken_references"], [])
            self.assertEqual(report, source_budget(root, ["contexts/x/commands/run.md"]))

    def test_reports_missing_reference_and_refuses_outside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "contexts/x/SKILL.md"
            p.parent.mkdir(parents=True)
            p.write_text("## Uses\n* Rule: `contexts/x/rules/missing.md`\n[escape](../../../outside.md)\n")
            result = source_budget(root, ["contexts/x/SKILL.md"])
            self.assertEqual(len(result["broken_references"]), 2)
            with self.assertRaises(ValueError):
                source_budget(root, ["../outside.md"])

    def test_multi_entry_union_deduplicates(self):
        root = Path(__file__).resolve().parents[1]
        one = "contexts/delivery/commands/implement.md"
        two = "contexts/delivery/skills/coordinate-delivery/SKILL.md"
        result = source_budget(root, [one, two, one])
        self.assertEqual(result, source_budget(root, [two, one]))
        self.assertIn(one, result["declared_files"])
        self.assertIn(two, result["declared_files"])
        self.assertGreaterEqual(result["possible_bytes"], result["declared_bytes"])
