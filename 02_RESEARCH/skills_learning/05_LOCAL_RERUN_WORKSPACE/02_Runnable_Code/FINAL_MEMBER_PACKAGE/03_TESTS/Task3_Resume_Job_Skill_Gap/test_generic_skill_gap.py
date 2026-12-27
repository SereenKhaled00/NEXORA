"""Automated, independent technical tests for Task 3 generic skill-gap logic.
These known-outcome fixtures are NOT independent semantic ground truth (RQ4).
Run: python -m unittest discover -s 03_TESTS/Task3_Resume_Job_Skill_Gap -p 'test_generic_skill_gap.py' -v
"""
import csv
import math
import sys
import unittest
from pathlib import Path

THIS_FILE = Path(__file__).resolve()
PACKAGE_ROOT = THIS_FILE.parents[2]
CODE = PACKAGE_ROOT / "01_FINAL_CODE" / "Task3_Resume_Job_Skill_Gap"
sys.path.insert(0, str(CODE))
from generic_skill_gap import calculate_skill_gap, evaluate_pairs
from run_generic_skill_gap import run_sample

U1 = "http://data.europa.eu/esco/skill/0005c151-5b5a-4a66-8aac-60e734beb1ab"
U2 = "http://data.europa.eu/esco/skill/00064735-8fad-454b-90c7-ed858cc993f2"
U3 = "http://data.europa.eu/esco/skill/000709ed-2be5-4193-b056-45a97698d828"
U4 = "http://data.europa.eu/esco/skill/0007bdc2-dd15-4824-b7d6-416522c46f35"


class GenericSkillGapTests(unittest.TestCase):
    def compute(self, r, j, rs="complete", js="complete"):
        return calculate_skill_gap("R", "J", r, j, resume_evidence_status=rs, job_evidence_status=js)

    def test_01_match_is_set_intersection(self):
        self.assertEqual(self.compute([U1, U2], [U2, U3])["matched_skill_uris"], [U2])

    def test_02_not_evidenced_is_job_minus_resume(self):
        self.assertEqual(self.compute([U1, U2], [U2, U3])["not_evidenced_skill_uris"], [U3])

    def test_03_resume_only_is_resume_minus_job(self):
        self.assertEqual(self.compute([U1, U2], [U2, U3])["resume_only_skill_uris"], [U1])

    def test_04_job_coverage(self):
        self.assertAlmostEqual(self.compute([U1, U2], [U2, U3])["job_skill_coverage_pct"], 50)

    def test_05_candidate_coverage(self):
        self.assertAlmostEqual(self.compute([U1, U2], [U2, U3])["candidate_skill_coverage_pct"], 50)

    def test_06_jaccard_ratio(self):
        self.assertAlmostEqual(self.compute([U1, U2], [U2, U3])["jaccard_similarity"], 1/3, delta=0.000001)

    def test_07_full_overlap(self):
        v=self.compute([U1], [U1]);self.assertEqual((v['job_skill_coverage_pct'],v['candidate_skill_coverage_pct'],v['jaccard_similarity']), (100,100,1))

    def test_08_no_overlap(self):
        v=self.compute([U1], [U2]); self.assertEqual(v['matched_skill_count'],0);self.assertEqual(v['jaccard_similarity'],0)

    def test_09_duplicate_uris_deduplicated(self):
        v=self.compute([U1,U1],[U1,U1]);self.assertEqual(v['matched_skill_count'],1);self.assertEqual(v['resume_skill_count'],1)

    def test_10_empty_both_is_undefined_not_perfect(self):
        v=self.compute([],[]);self.assertIsNone(v['jaccard_similarity']);self.assertIsNone(v['job_skill_coverage_pct']);self.assertIsNone(v['candidate_skill_coverage_pct'])

    def test_11_empty_resume_not_missing_evidence(self):
        v=self.compute([],[U1]);self.assertEqual(v['not_evidenced_skill_count'],1);self.assertIsNone(v['candidate_skill_coverage_pct'])

    def test_12_empty_job_undefined_job_coverage(self):
        v=self.compute([U1],[]);self.assertIsNone(v['job_skill_coverage_pct']);self.assertEqual(v['candidate_skill_coverage_pct'],0)

    def test_13_unknown_resume_not_equated_with_empty(self):
        v=self.compute(None,[U1],rs='unknown');self.assertEqual(v['skill_evidence_status'],'unknown_resume');self.assertIsNone(v['not_evidenced_skill_count'])

    def test_14_unknown_job_not_equated_with_empty(self):
        v=self.compute([U1],None,js='unknown');self.assertEqual(v['skill_evidence_status'],'unknown_job');self.assertIsNone(v['job_skill_coverage_pct'])

    def test_15_unknown_both(self):
        self.assertEqual(self.compute(None,None,rs='unknown',js='unknown')['skill_evidence_status'],'unknown_both')

    def test_16_partial_evidence_flagged_provisional(self):
        v=self.compute([U1],[U1,U2],rs='partial');self.assertEqual(v['interpretation'],'provisional_observed_comparison')

    def test_17_complete_evidence_flagged_complete(self):
        self.assertEqual(self.compute([U1],[U1])['skill_evidence_status'],'known_complete')

    def test_18_invalid_uri_rejected(self):
        with self.assertRaises(ValueError):self.compute(['SQL'],[U1])

    def test_18a_bogus_36_hex_chars_rejected_without_reference(self):
        # Regression: the old pattern accepted a 36-character hex run without separators.
        invalid = "http://data.europa.eu/esco/skill/" + "f" * 36
        with self.assertRaisesRegex(ValueError, "invalid ESCO skill URI"):
            self.compute([invalid], [U1])

    def test_18b_malformed_uuid_hyphens_rejected_without_reference(self):
        invalid = "http://data.europa.eu/esco/skill/0005c151-5b5a-4a668-aac-60e734beb1ab"
        with self.assertRaises(ValueError):
            self.compute([invalid], [U1])

    def test_18c_valid_syntax_not_reference_membership(self):
        # A well-formed but unknown URI is still rejected when ESCO reference supplied.
        syntactically_valid = "http://data.europa.eu/esco/skill/ffffffff-ffff-ffff-ffff-ffffffffffff"
        with self.assertRaisesRegex(ValueError, "URI not in approved ESCO reference"):
            calculate_skill_gap("R", "J", [syntactically_valid], [U1], valid_uris={U1})

    def test_19_unknown_reference_uri_rejected(self):
        with self.assertRaises(ValueError):calculate_skill_gap('r','j',[U1],[U2],valid_uris={U1})

    def test_20_unknown_evidence_with_uris_rejected(self):
        with self.assertRaises(ValueError):self.compute([U1],[U2],rs='unknown')

    def test_21_missing_data_not_silently_empty(self):
        with self.assertRaises(ValueError):self.compute(None,[U1])

    def test_22_invalid_evidence_status_rejected(self):
        with self.assertRaises(ValueError):self.compute([U1],[U2],rs='guessed')

    def test_23_duplicate_pair_rejected(self):
        pairs=[{'resume_id':'1','job_id':'2'},{'resume_id':'1','job_id':'2'}]
        with self.assertRaises(ValueError):evaluate_pairs(pairs,{}, {})

    def test_24_preserves_pair_order(self):
        pairs=[{'resume_id':'2','job_id':'x'},{'resume_id':'1','job_id':'y'}]
        results=evaluate_pairs(pairs,{}, {})
        self.assertEqual([(r['resume_id'],r['job_id']) for r in results],[('2','x'),('1','y')])

    def test_25_missing_profiles_mark_unknown(self):
        self.assertEqual(evaluate_pairs([{'resume_id':'x','job_id':'y'}],{}, {})[0]['interpretation'],'unknown')

    def test_26_fixed_expected_outputs(self):
        self.assertEqual(len(run_sample()),13)


if __name__ == '__main__':
    unittest.main()
