"""Official Task 5 — Technical test suite, not semantic ground-truth evaluation."""
import unittest, sys
from pathlib import Path
import pandas as pd

ROOT = next((x for x in Path(__file__).resolve().parents if x.name == 'FINAL_MEMBER_PACKAGE'), None)
if ROOT is None: raise RuntimeError('FINAL_MEMBER_PACKAGE not found')
CODE = ROOT/'01_FINAL_CODE'/'Task5_Course_Recommendations'
DATA = ROOT/'02_FINAL_DATA'/'Task5_Course_Recommendations'
sys.path.insert(0,str(CODE))
from course_recommendation_component import prepare_approved_mapping, recommend_courses_for_missing_skills


class TestOfficialTask5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapping = pd.read_csv(DATA/'Input_References/esco_course_mapping_approved.csv',low_memory=False)
        cls.snapshot = pd.read_csv(DATA/'Input_References/frozen_course_quality_score_snapshot.csv',low_memory=False)
        cls.skills = pd.read_csv(DATA/'Sample_Inputs/task5_missing_skills_sample.csv',dtype={'resume_id':'string','conceptUri':'string'},keep_default_na=False)
        cls.with_suggestion = pd.read_csv(DATA/'Sample_Inputs/task5_mapping_with_unapproved_suggestion.csv',low_memory=False)
        cls.out = recommend_courses_for_missing_skills(cls.skills,cls.with_suggestion,cls.snapshot)

    def test_01_approved_rows(self):
        m,a=prepare_approved_mapping(self.mapping,self.snapshot)
        self.assertEqual(len(m),161)
        self.assertEqual(len(a),0)

    def test_02_exclude_unapproved_suggestion(self):
        self.assertIn('SYNTHETIC_SUGGESTION_0001',self.out.excluded_mapping_audit.course_id.tolist())
        self.assertNotIn('SYNTHETIC_SUGGESTION_0001',self.out.courses.course_id.tolist())

    def test_03_expected_course_ids_and_order(self):
        ids={'TEST_001':['COURSE_A1284D9E5D036CD4','COURSE_AA2A7BE275D4A9D0','COURSE_354BAC2B54458EA5','COURSE_52BEAC2A0E3CE3E5','COURSE_8667510C2164EBE5','COURSE_48F38532CC63AE09'],
             'TEST_002':['COURSE_088CD0C22B019476','COURSE_974E1C249B9EF70F','COURSE_46C70CB8EED4D3C9'],
             'TEST_005':['COURSE_A1284D9E5D036CD4','COURSE_AA2A7BE275D4A9D0','COURSE_354BAC2B54458EA5','COURSE_43B55F0CA6EBBBA5','COURSE_CD2A3FEBFF3014F8','COURSE_C9CDD1EB9FE15B8C']}
        for rid,expected in ids.items():
            self.assertEqual(self.out.courses.query('resume_id==@rid').course_id.tolist(),expected)

    def test_04_no_duplicate_resume_courses(self):
        self.assertFalse(self.out.courses.duplicated(['resume_id','course_id']).any())

    def test_05_deduplicate_missing_skill(self):
        self.assertEqual(len(self.out.skill_coverage.query('resume_id=="TEST_001"')),2)

    def test_06_no_course_when_no_approved_uri(self):
        self.assertNotIn('TEST_003',self.out.courses.resume_id.tolist())
        self.assertEqual(self.out.skill_coverage.query('resume_id=="TEST_003"').evidence_status.iloc[0],'NoConfirmedCourse')

    def test_07_unknown_skill_not_assumed_missing(self):
        self.assertNotIn('TEST_004',self.out.courses.resume_id.tolist())
        self.assertEqual(self.out.skill_coverage.query('resume_id=="TEST_004"').evidence_status.iloc[0],'UnknownSkillEvidence')

    def test_08_sequential_ranks(self):
        for _,g in self.out.courses.groupby('resume_id'):
            self.assertEqual(g.course_recommendation_rank.tolist(),list(range(1,len(g)+1)))

    def test_09_capped_course_count(self):
        self.assertLessEqual(self.out.courses.groupby('resume_id').size().max(),10)

    def test_10_output_is_deterministic(self):
        other=recommend_courses_for_missing_skills(self.skills,self.with_suggestion,self.snapshot)
        pd.testing.assert_frame_equal(self.out.courses,other.courses)

    def test_11_missing_required_columns_rejected(self):
        with self.assertRaises(ValueError):
            recommend_courses_for_missing_skills(self.skills.drop(columns=['conceptUri']),self.mapping,self.snapshot)

    def test_12_missing_resume_id_rejected(self):
        bad=self.skills.copy();bad.loc[0,'resume_id']=''
        with self.assertRaises(ValueError):
            recommend_courses_for_missing_skills(bad,self.mapping,self.snapshot)

    def test_13_invalid_priority_rejected(self):
        bad=self.skills.copy();bad.loc[0,'skill_priority_rank']=0
        with self.assertRaises(ValueError):
            recommend_courses_for_missing_skills(bad,self.mapping,self.snapshot)

    def test_14_duplicate_approved_course_uri_rejected(self):
        bad=pd.concat([self.mapping,self.mapping.head(1)],ignore_index=True)
        with self.assertRaises(ValueError):
            prepare_approved_mapping(bad,self.snapshot)

    def test_15_score_missing_without_snapshot_rejected(self):
        with self.assertRaises(ValueError):
            prepare_approved_mapping(self.mapping,None)

    def test_16_invalid_uri_not_a_recommendation(self):
        bad=pd.DataFrame([{'resume_id':'X','conceptUri':'http://invalid','skill_priority_rank':1}])
        r=recommend_courses_for_missing_skills(bad,self.mapping,self.snapshot)
        self.assertTrue(r.courses.empty)
        self.assertEqual(r.skill_coverage.evidence_status.iloc[0],'UnknownSkillEvidence')

    def test_17_capped_ranking(self):
        r=recommend_courses_for_missing_skills(self.skills,self.mapping,self.snapshot,max_courses_per_resume=1)
        self.assertLessEqual(r.courses.groupby('resume_id').size().max(),1)

    def test_18_expected_coverage_snapshot(self):
        expected=pd.read_csv(DATA/'Expected_Outputs/task5_expected_skill_coverage.csv',dtype={'resume_id':'string','conceptUri':'string'},keep_default_na=False)
        pd.testing.assert_frame_equal(self.out.skill_coverage.reset_index(drop=True),expected.reset_index(drop=True),check_dtype=False)

    def test_19_expected_course_snapshot(self):
        expected=pd.read_csv(DATA/'Expected_Outputs/task5_expected_courses.csv',dtype={'resume_id':'string','course_id':'string'})
        pd.testing.assert_frame_equal(self.out.courses.reset_index(drop=True),expected.reset_index(drop=True),check_dtype=False)

    def test_20_approved_metadata_not_semantic_validation(self):
        self.assertTrue(self.out.courses.source_evidence_type.eq('approved_metadata_not_independent_ground_truth').all())

if __name__=='__main__':unittest.main(verbosity=2)
