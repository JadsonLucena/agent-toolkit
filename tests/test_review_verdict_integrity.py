"""Cross-consumer regression tests for contradictory Review decisions."""
import sys
import unittest
from pathlib import Path
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters" / "review"))
from execution_evidence import ExecutionEvidenceError, validate_finding_integrity


class ReviewVerdictIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.finding = {"id": "F1", "raw_source_ids": ["C1"],
                        "verification_status": "confirmed", "lead_confirmed": True,
                        "blocks_review": True, "disposition": "fix"}
        self.record = {"review_status": "PASS", "raw_findings": [{"finding_id": "C1"}],
                       "finding_dispositions": {"C1": "confirmed"},
                       "findings": [self.finding], "blocking_findings": []}

    def test_pass_with_hidden_blocker_rejected(self):
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(self.record)

    def test_omitted_confirmed_candidate_rejected(self):
        self.record["findings"] = []
        with self.assertRaisesRegex(ExecutionEvidenceError, "omitted"):
            validate_finding_integrity(self.record)

    def test_deduplication_preserves_provenance(self):
        self.finding["blocks_review"] = False
        self.record["raw_findings"].append({"finding_id": "C2"})
        self.record["finding_dispositions"]["C2"] = "confirmed"
        self.finding["raw_source_ids"].append("C2")
        validate_finding_integrity(self.record)
        self.finding["raw_source_ids"].pop()
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(self.record)

    def test_fail_precedes_uncertainty(self):
        self.record["blocking_findings"] = [deepcopy(self.finding)]
        self.record["review_status"] = "FAIL"
        validate_finding_integrity(self.record)
        self.record["review_status"] = "INCOMPLETE"
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(self.record)

    def test_unknown_provenance_and_duplicate_ids_rejected(self):
        self.finding["blocks_review"] = False
        self.finding["raw_source_ids"] = ["missing"]
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(self.record)
        self.finding["raw_source_ids"] = ["C1"]
        self.record["findings"].append(deepcopy(self.finding))
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(self.record)

    def test_deferred_material_candidate_cannot_disappear(self):
        self.record["findings"] = []
        self.record["finding_dispositions"]["C1"] = "deferred"
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(self.record)
        self.finding.update(blocks_review=False, disposition="defer",
                            blocking_justification="Fixture: not material to this target")
        self.record["findings"] = [self.finding]
        validate_finding_integrity(self.record)
