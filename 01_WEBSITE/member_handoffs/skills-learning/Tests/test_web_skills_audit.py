import sys, unittest, copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source_Code'))
from salma_web.skills import make_view
from salma_web.preview_data import mock_gap
from salma_web.runtime_modes import demo_gap
from salma_web import create_preview_app

class SkillsAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mock=mock_gap(); cls.demo=demo_gap()
    def test_original_score(self):
        v=make_view(self.demo,mode='demo'); self.assertEqual(v['selected']['recommendation_score'],self.demo['recommendations'][0]['recommendation_score']); self.assertEqual(v['coverage'],25.0)
    def test_score_missing_and_zero(self):
        self.assertIsNone(make_view(self.mock)['selected']['recommendation_score']); g=copy.deepcopy(self.mock);g['recommendations'][0]['recommendation_score']=0; self.assertEqual(make_view(g)['selected']['recommendation_score'],0)
    def test_requirements_and_distribution(self):
        v=make_view(self.mock);self.assertEqual(v['requirement_count'],4);self.assertEqual([m['count'] for m in v['distribution']],[2,1,1]);self.assertEqual(sum(m['percent'] for m in v['distribution']),100)
    def test_unknown(self):
        v=make_view(self.mock,'mock-4');self.assertIsNone(v['requirement_count']);self.assertIsNone(v['coverage']);self.assertEqual(v['distribution'],[])
    def test_zero_coverage(self):
        v=make_view(self.mock,'mock-5');self.assertEqual(v['coverage'],0);self.assertTrue(v['distribution']);self.assertEqual(v['distribution'][0]['percent'],0)
    def test_filter_and_immutable(self):
        g=copy.deepcopy(self.mock);a=make_view(g);b=make_view(g,status='requires_verification');self.assertEqual(a['distribution'],b['distribution']);self.assertEqual(g,self.mock)
    def test_evidence_reference(self):
        g=copy.deepcopy(self.mock);g['skill_details'][0]['evidence_reference']='verified-source-42';v=make_view(g);self.assertIn('verified-source-42',[d['reference'] for d in v['details']]);self.assertTrue(all(d['reference'] is None for d in make_view(self.mock)['details']))
    def test_routes_display(self):
        c=create_preview_app(mode='demo').test_client();r=c.get('/skills');self.assertEqual(r.status_code,200)
        for text in [b'Recommendation Score',b'0.6378993417535509',b'Job-Skill Requirements',b'Evidence Distribution',b'Explore Learning Recommendations',b'href="/learning"',b'Not available in supplied evidence']:self.assertIn(text,r.data)
        self.assertEqual(c.get('/learning').status_code,200)
    def test_job_selection(self):
        c=create_preview_app(mode='demo').test_client();jid=self.demo['recommendations'][1]['job_id'];r=c.get('/skills',query_string={'job_id':jid,'tab':'evidence'});self.assertEqual(r.status_code,200);self.assertIn(str(self.demo['recommendations'][1]['recommendation_score']).encode(),r.data)
    def test_unknown_render(self):
        r=create_preview_app().test_client().get('/skills?job_id=mock-4');self.assertEqual(r.status_code,200);self.assertIn(b'Not available',r.data);self.assertNotIn(b'class="distribution-track"',r.data)
if __name__=='__main__':unittest.main(verbosity=2)
