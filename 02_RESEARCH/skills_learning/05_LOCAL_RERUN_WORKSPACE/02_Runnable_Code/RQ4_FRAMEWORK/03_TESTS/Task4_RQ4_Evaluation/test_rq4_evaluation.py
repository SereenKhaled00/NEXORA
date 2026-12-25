"""Unit tests of RQ4 evaluation math and annotation handling.

Use: python -m unittest discover -s 03_TESTS/Task4_RQ4_Evaluation -p 'test_rq4_evaluation.py' -v
No external human ground truth is used.
"""
from __future__ import annotations
import sys
from pathlib import Path
import unittest

THIS = Path(__file__).resolve().parent
PACKAGE = THIS.parent.parent
CODE = PACKAGE / "01_FINAL_CODE" / "Task4_RQ4_Evaluation"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))
from rq4_evaluation import (
    binary_confusion, check_model_against_oracle, controlled_fault_injection,
    evidence_diagnostic, evaluate_real_annotations, observed_skill_truth,
)

K = {"resume_id":"R", "job_id":"J", "conceptUri":"https://data.europa.eu/esco/skill/00064735-8fad-454b-90c7-ed858cc993f2"}
P = [{**K, "skill_status":"matched"}]

def row(status="unreviewed", gt="", role="", reviewer=""):
    return {**K, "review_status":status, "gt_evidenced_by_resume":gt,
            "reviewer_role":role, "reviewer_id":reviewer}

class SetOracleTests(unittest.TestCase):
    def test_basic_overlap(self):
        x=observed_skill_truth(["a", "b", "c"], ["b", "c", "d"])
        self.assertEqual(x["matched_skill_count"],2)
        self.assertEqual(x["not_evidenced_skill_uris"],["d"])
        self.assertEqual(x["jaccard_similarity"], 0.5)
    def test_duplicate_uri_deduplicated(self):
        self.assertEqual(observed_skill_truth(["a", "a"], ["a", "a"])["matched_skill_count"],1)
    def test_empty_both_undefined_metrics(self):
        x=observed_skill_truth([],[])
        self.assertIsNone(x["jaccard_similarity"])
        self.assertIsNone(x["job_skill_coverage_pct"])
        self.assertIsNone(x["candidate_skill_coverage_pct"])
    def test_empty_resume_not_evidenced(self):
        x=observed_skill_truth([], ["a", "b"])
        self.assertEqual(x["not_evidenced_skill_count"],2)
        self.assertEqual(x["job_skill_coverage_pct"],0)
        self.assertIsNone(x["candidate_skill_coverage_pct"])
    def test_empty_job_no_required_skills(self):
        x=observed_skill_truth(["a"], [])
        self.assertIsNone(x["job_skill_coverage_pct"])
        self.assertEqual(x["candidate_skill_coverage_pct"],0)
    def test_unknown_kept_none(self):
        self.assertIsNone(observed_skill_truth(None, ["a"]))
    def test_pair_unknown_excluded(self):
        pair=[{"resume_id":"R","job_id":"J"}]
        model=[{**pair[0],"interpretation":"unknown","skill_evidence_status":"unknown_resume",
                **{k:None for k in ("matched_skill_count", "not_evidenced_skill_count","resume_only_skill_count", "job_skill_coverage_pct", "candidate_skill_coverage_pct","jaccard_similarity", "matched_skill_uris", "not_evidenced_skill_uris")}}]
        found=check_model_against_oracle(pair,{}, {"J":{"uris":["a"],"evidence_status":"partial"}},model)
        self.assertEqual(found[0]["status"],"PASS")
        self.assertEqual(found[0]["case_kind"],"unknown_excluded")
    def test_oracle_catches_wrong_count(self):
        pair=[{"resume_id":"R","job_id":"J"}]
        model=[{**pair[0],"interpretation":"complete_input_comparison","skill_evidence_status":"known_complete", "matched_skill_count":99,
                "not_evidenced_skill_count":0, "resume_only_skill_count":0, "job_skill_coverage_pct":100,
                "candidate_skill_coverage_pct":100, "jaccard_similarity":1, "matched_skill_uris":["a"], "not_evidenced_skill_uris":[]}]
        found=check_model_against_oracle(pair,{"R":{"uris":["a"],"evidence_status":"complete"}}, {"J":{"uris":["a"],"evidence_status":"complete"}},model)
        self.assertEqual(found[0]["status"],"FAIL")

class MetricTests(unittest.TestCase):
    def test_demo_counts(self):
        _, metrics=controlled_fault_injection()
        self.assertEqual((metrics["TP"],metrics["FP"],metrics["FN"],metrics["TN"]),(3,1,1,3))
    def test_demo_precision_recall_f1(self):
        _, m=controlled_fault_injection()
        self.assertEqual((m["precision"],m["recall"],m["f1"]),(0.75,0.75,0.75))
    def test_perfect_positive(self):
        m=binary_confusion([{"truth":1,"prediction":1}])
        self.assertEqual(m["f1"],1)
    def test_no_true_positive_but_defined(self):
        m=binary_confusion([{"truth":1,"prediction":0},{"truth":0,"prediction":1}])
        self.assertEqual(m["precision"],0)
        self.assertEqual(m["recall"],0)
        self.assertEqual(m["f1"],0)
    def test_zero_denominators_are_undefined(self):
        m=binary_confusion([{"truth":0,"prediction":0}])
        self.assertIsNone(m["precision"])
        self.assertIsNone(m["recall"])
        self.assertIsNone(m["f1"])
    def test_zero_records_undefined(self):
        m=binary_confusion([])
        self.assertEqual(m["n_labeled"],0)
        self.assertIsNone(m["f1"])
    def test_invalid_binary_value_rejected(self):
        with self.assertRaises(ValueError): binary_confusion([{"truth":None,"prediction":1}])

class AnnotationTests(unittest.TestCase):
    def test_empty_template_not_assessed(self):
        x=evaluate_real_annotations(P,[row()])
        self.assertEqual(x["status"],"NOT_ASSESSED_NO_INDEPENDENT_LABELS")
        self.assertIsNone(x["precision"])
    def test_ambiguous_excluded(self):
        x=evaluate_real_annotations(P,[row("ambiguous")])
        self.assertEqual(x["excluded_by_status"], {"ambiguous":1})
    def test_unreadable_excluded(self):
        x=evaluate_real_annotations(P,[row("unreadable")])
        self.assertEqual(x["n_eligible"],0)
    def test_independent_reviewed_positive(self):
        x=evaluate_real_annotations(P,[row("reviewed","yes","independent","reviewer-1")])
        self.assertEqual(x["TP"],1)
        self.assertEqual(x["status"],"CONDITIONAL_REVIEWER_DECLARED_NOT_INDEPENDENTLY_VERIFIED")
    def test_independent_reviewed_negative_fp(self):
        x=evaluate_real_annotations(P,[row("reviewed","no","independent","reviewer-1")])
        self.assertEqual(x["FP"],1)
    def test_wrong_reviewer_role_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P,[row("reviewed","yes","developer","r1")])
    def test_missing_reviewer_id_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P,[row("reviewed","yes","independent","")])
    def test_empty_reviewed_truth_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P,[row("reviewed","","independent","r1")])
    def test_duplicate_annotations_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P,[row(),row()])
    def test_unknown_prediction_key_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P,[{**row(),"conceptUri":"other"}])
    def test_unsupported_status_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P,[row("guess")])
    def test_duplicate_predictions_rejected(self):
        with self.assertRaises(ValueError): evaluate_real_annotations(P+P,[row()])

class RealErrorDiagnosticTests(unittest.TestCase):
    def test_missing_source_status(self):
        x=evidence_diagnostic([{"resume_id":"r","job_id":"j","skill_evidence_status":"unknown_resume"}])
        self.assertEqual(x[0]["diagnostic_category"],"missing_source_evidence")
    def test_partial_not_confirmed_absence(self):
        x=evidence_diagnostic([{"resume_id":"r","job_id":"j","skill_evidence_status":"observed_partial"}])
        self.assertEqual(x[0]["interpretation"],"not_evidenced_only_provisional")
    def test_complete_not_semantic_ground_truth(self):
        x=evidence_diagnostic([{"resume_id":"r","job_id":"j","skill_evidence_status":"known_complete"}])
        self.assertEqual(x[0]["interpretation"],"semantic_correctness_not_verified")

if __name__ == "__main__":
    unittest.main()
