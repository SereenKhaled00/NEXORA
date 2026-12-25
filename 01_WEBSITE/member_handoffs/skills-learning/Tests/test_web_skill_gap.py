import sys, unittest, tempfile, csv, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source_Code'))
from salma_services.skill_gap import analyze_top5, resources, load_job_profiles

class TestWebGap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.b,cls.c=sorted(resources()[1])[:3]
    def run_gap(self, accepted, disputed=(), jobs=None, rows=None):
        return analyze_top5('r',accepted,rows if rows is not None else [{'resume_id':'r','job_id':'j','rank':1,'recommendation_score':'0.72'}],jobs if jobs is not None else {'j':{'status':'accepted','uris':[self.a,self.b,self.c]}},disputed)
    def test_partition(self):
        result=self.run_gap([self.a],[self.b]); x=result['pair_summaries'][0]
        self.assertEqual((x['matched_skill_count'],x['not_evidenced_skill_count'],x['requires_verification_skill_count']),(1,1,1))
        self.assertEqual(x['job_skill_coverage_pct'],33.33)
    def test_eligibility(self):
        details=self.run_gap([self.a],[self.b])['skill_details']; self.assertEqual([d['conceptUri'] for d in details if d['eligible_for_course_priority']],[self.c])
    def test_unknown_job(self):
        x=self.run_gap([self.a],jobs={'j':{'status':'unknown','uris':[]}}); self.assertIsNone(x['pair_summaries'][0]['job_skill_coverage_pct']); self.assertEqual(x['skill_details'],[])
    def test_unknown_resume(self):
        x=self.run_gap(None); self.assertIsNone(x['pair_summaries'][0]['job_skill_coverage_pct']); self.assertEqual(x['skill_details'],[])
    def test_known_empty_resume(self):
        self.assertEqual(self.run_gap([])['pair_summaries'][0]['job_skill_coverage_pct'],0)
    def test_reject_overlap(self):
        with self.assertRaises(ValueError): self.run_gap([self.a],[self.a])
    def test_reject_unknown_uri(self):
        with self.assertRaises(ValueError): self.run_gap(['bad'])
    def test_preserve_order_and_score(self):
        rows=[{'job_id':'j','rank':2,'recommendation_score':'0.71'},{'job_id':'k','rank':1,'recommendation_score':'0.82'}]; x=self.run_gap([self.a],rows=rows,jobs={'j':{'status':'accepted','uris':[self.a]},'k':{'status':'accepted','uris':[self.b]}}); self.assertEqual(x['recommendations'],rows); self.assertEqual([s['rank'] for s in x['pair_summaries']],[2,1])
    def test_duplicate_rank(self):
        with self.assertRaises(ValueError): self.run_gap([self.a],rows=[{'job_id':'j','rank':1},{'job_id':'k','rank':1}])
    def test_status_mismatch(self):
        with self.assertRaises(ValueError): self.run_gap([self.a],rows=[{'job_id':'j','rank':1,'skill_evidence_status':'unknown'}])
    def test_no_jobs(self):
        self.assertEqual(self.run_gap([self.a],rows=[])['pair_summaries'],[])
    def test_load_profiles(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'jobs.csv'
            with p.open('w',newline='',encoding='utf-8') as f:
                w=csv.writer(f); w.writerow(['job_id','accepted_esco_skill_uris','skill_evidence_status']); w.writerow(['j',json.dumps([self.a]),'accepted']); w.writerow(['k','[]','unknown'])
            self.assertEqual(load_job_profiles(p,['j']),{'j':{'uris':[self.a],'status':'accepted'}})
if __name__=='__main__': unittest.main(verbosity=2)
