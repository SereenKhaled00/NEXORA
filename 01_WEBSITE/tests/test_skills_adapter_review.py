import unittest
from datetime import datetime, UTC, timedelta
from app.shared.skills_adapter import external_payload

class Review(unittest.TestCase):
    def setUp(self):
        rid='ext_review'
        self.p=dict(resume_id=rid,input_mode='external',professional_title='Data Analyst',
            title_source='user_provided',user_provided_title='Data Analyst',title_ready=True,
            extracted_professional_title=None,profile_revision=2,extraction_status='limited',
            accepted_esco_uris=['http://data.europa.eu/esco/skill/00000000-0000-4000-8000-000000000001'],
            extracted_skills=['synthetic'],skills_status='extracted',usable_for_matching=True,
            data_snapshot={},header_title=None,latest_title=None,primary_occupation=None,
            experience_duration=None,employment_history=[])
        self.b=dict(session_id='s',input_mode='external',resume_id=rid,data_snapshot='sample',profile_revision=2)
        self.c=dict(self.b,processing_status='completed',expires_at=(datetime.now(UTC)+timedelta(minutes=5)).isoformat())
        self.kw=dict(owner_session_id='s',current_revision=2,approved_snapshot='sample',
            verified_manifest=dict(data_snapshot='sample',passed=True),processing_succeeded=True,
            validate_title=lambda t:(t,None))
        self.rows=[dict(resume_id=rid,job_id='j',rank=1,recommendation_score=0.7)]
        self.bundle=dict(jobs=dict(resume_id=rid,mode='external',direct_recommendations=self.rows),
                         careers=dict(career_opportunities=[dict(job_id='other')]))
    def make(self,j=None):
        return external_payload(self.p,self.c,self.bundle,result_binding=self.b,selected_job_id=j,**self.kw)
    def test_direct_only(self):
        out=self.make('j')
        self.assertEqual(out,dict(resume_id=self.p['resume_id'],accepted_uris=self.p['accepted_esco_uris'],recommendations=self.rows))
        self.assertIsNot(out['recommendations'][0],self.rows[0])
    def test_empty(self):
        self.rows.clear()
        self.assertEqual(self.make()['recommendations'],[])
    def test_binding(self):
        for k in self.b:
            with self.subTest(field=k),self.assertRaises(ValueError):
                self.b[k],old=None,self.b[k]
                try: self.make()
                finally: self.b[k]=old
    def test_wrong_selection(self):
        with self.assertRaises(ValueError): self.make('other')
    def test_duplicate(self):
        self.rows.append(self.rows[0])
        with self.assertRaises(ValueError): self.make()
    def test_processing(self):
        self.c['processing_status']='processing'
        with self.assertRaises(ValueError): self.make()
    def test_foreign(self):
        self.rows[0]['resume_id']='someone_else'
        with self.assertRaises(ValueError): self.make()
