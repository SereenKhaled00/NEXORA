"""Small fixed synthetic tests; not independent semantic accuracy testing."""
import unittest
from pathlib import Path
import sys
import pandas as pd
# Works when invoked directly from the package QA directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "01_FINAL_CODE" / "Task2_Job_Enrichment"))
from job_skills_component import validate_job_skills

BASE_URI = 'http://data.europa.eu/esco/skill/'
U1 = BASE_URI + '0005c151-5b5a-4a66-8aac-60e734beb1ab'
U2 = BASE_URI + '574257ea-7b64-4100-b7b6-e27c233fe143'

class JobSkillTests(unittest.TestCase):
    def setUp(self):
        self.skills = pd.DataFrame([
            {'conceptUri':U1,'preferredLabel':'manage musical staff','skillType':'skill/competence','reuseLevel':'sector-specific','conceptType':'KnowledgeSkillCompetence'},
            {'conceptUri':U2,'preferredLabel':'digital communication and collaboration','skillType':'','reuseLevel':'','conceptType':'KnowledgeSkillCompetence'},
        ])
        self.jobs = pd.DataFrame({'job_id':['j1','j2','j3']})
        rows = [
            ('j1',U1,'manage musical staff','skill/competence','sector-specific','[]'),
            ('j1',U1,'manage musical staff','skill/competence','sector-specific','[]'), # duplicate, excluded
            ('j2',U2,'digital communication and collaboration','digital competence area','not specified','[]'),
            ('j2','not-an-esco-uri','unknown','skill/competence','transversal','[]'),
        ]
        self.relations = pd.DataFrame(rows,columns=['job_id','conceptUri','esco_skill','skillType','reuseLevel','matched_aliases'])
        for f in [self.relations,self.skills,self.jobs]:
            for c in f.columns:f[c]=f[c].astype('string')
        self.accepted,self.excluded,self.profiles,self.metrics,self.qa = validate_job_skills(self.relations,self.skills,self.jobs)

    def test_accepted_unique_pair(self):
        self.assertEqual(len(self.accepted),1)
        self.assertEqual(self.accepted.iloc[0]['conceptUri'],U1)
    def test_duplicate_audited(self):
        self.assertEqual(self.excluded.validation_reason.eq('duplicate_job_skill_pair').sum(),1)
    def test_generic_area_audited(self):
        self.assertEqual(self.excluded.validation_reason.eq('generic_digital_competence_area').sum(),1)
    def test_invalid_uri_audited(self):
        self.assertEqual(self.excluded.validation_reason.eq('invalid_uri_format').sum(),1)
    def test_unknown_job_has_no_links(self):
        p=self.profiles.set_index('job_id')
        self.assertEqual(p.loc['j3','skill_evidence_status'],'unknown')
        self.assertEqual(p.loc['j3','unknown_reason'],'no_job_skill_relationship_record')
    def test_unknown_category_only_job(self):
        p=self.profiles.set_index('job_id')
        self.assertEqual(p.loc['j2','skill_evidence_status'],'unknown')
        self.assertEqual(p.loc['j2','unknown_reason'],'only_unaccepted_relationships')
    def test_accepted_list_output(self):
        import json
        p=self.profiles.set_index('job_id')
        self.assertEqual(json.loads(p.loc['j1','accepted_esco_skill_uris']),[U1])
        self.assertEqual(json.loads(p.loc['j2','accepted_esco_skill_uris']),[])
    def test_reconciliation(self):
        self.assertEqual(len(self.accepted)+len(self.excluded),len(self.relations))
        self.assertEqual(self.profiles.accepted_skill_count.sum(),len(self.accepted))

if __name__ == '__main__': unittest.main(verbosity=2)
