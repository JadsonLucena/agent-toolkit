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


    def test_all_verdicts_require_explicit_normalized_and_blocker_arrays(self):
        for verdict in ("PASS", "INCOMPLETE", "FAIL"):
            with self.subTest(verdict=verdict):
                findings = [self.finding] if verdict == "FAIL" else []
                record = {"review_status": verdict, "findings": findings,
                          "blocking_findings": deepcopy(findings)}
                validate_finding_integrity(record)
                for field in ("findings", "blocking_findings"):
                    invalid = deepcopy(record)
                    del invalid[field]
                    with self.subTest(missing=field), self.assertRaises(ExecutionEvidenceError):
                        validate_finding_integrity(invalid)

    def test_normalized_and_summary_identity_is_id_not_raw_candidate_id(self):
        record = {"review_status": "FAIL", "findings": [deepcopy(self.finding)],
                  "blocking_findings": [deepcopy(self.finding)]}
        for field in ("findings", "blocking_findings"):
            invalid = deepcopy(record)
            invalid[field][0]["finding_id"] = invalid[field][0].pop("id")
            with self.subTest(field=field), self.assertRaises(ExecutionEvidenceError):
                validate_finding_integrity(invalid)

    def test_blocker_summary_must_match_normalized_finding(self):
        record = {"review_status": "FAIL", "findings": [deepcopy(self.finding)],
                  "blocking_findings": [deepcopy(self.finding)]}
        record["blocking_findings"][0]["disposition"] = "defer"
        with self.assertRaisesRegex(ExecutionEvidenceError, "contradicts"):
            validate_finding_integrity(record)

    def test_missing_candidate_disposition_cannot_pass(self):
        self.finding["blocks_review"] = False
        del self.record["finding_dispositions"]
        with self.assertRaisesRegex(ExecutionEvidenceError, "disposition"):
            validate_finding_integrity(self.record)


    def test_unverified_normalized_blocker_cannot_hide_status_in_summary(self):
        record = {"review_status": "FAIL", "findings": [deepcopy(self.finding)],
                  "blocking_findings": [{"id": "F1", "lead_confirmed": True}]}
        record["findings"][0]["verification_status"] = "unverified"
        with self.assertRaises(ExecutionEvidenceError):
            validate_finding_integrity(record)

    def test_dual_normalized_identity_is_not_a_second_format(self):
        self.finding.update(blocks_review=False, finding_id="F1")
        with self.assertRaisesRegex(ExecutionEvidenceError, "use id"):
            validate_finding_integrity(self.record)

    def test_invalid_candidate_disposition_cannot_pass(self):
        self.finding["blocks_review"] = False
        self.record["finding_dispositions"]["C1"] = "unknown"
        with self.assertRaisesRegex(ExecutionEvidenceError, "disposition"):
            validate_finding_integrity(self.record)
