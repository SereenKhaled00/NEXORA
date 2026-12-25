import sys, unittest, importlib.util, copy, json, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source_Code'))
from salma_web.runtime_modes import demo_gap, external_gap, external_example_gap, read_json, DEMO_FILE
from salma_web import create_preview_app
from salma_services.courses import recommend_learning
from salma_web.skills import make_view
from salma_web.learning import make_learning_view, make_traceability_view

class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo=demo_gap();cls.learning=recommend_learning(cls.demo);cls.source=read_json(DEMO_FILE)
        cls.expected=read_json(Path(__file__).with_name('demo_v1_2_expected.json'))
    def compare(self,got,expected,keys):
        self.assertEqual(len(got),len(expected))
        def key(r):return tuple(str(r[k]) for k in keys)
        a={key(r):r for r in got}; b={key(r):r for r in expected}
        self.assertEqual(set(a),set(b));self.assertEqual(len(a),len(got))
        for k in a:
            self.assertEqual(set(a[k]),set(b[k]))
            for c,v in a[k].items():
                e=b[k][c]
                if v is None:self.assertEqual(e,'')
                elif isinstance(v,bool):self.assertEqual(str(v),e)
                elif isinstance(v,(int,float)):self.assertTrue(math.isclose(v,float(e),rel_tol=0,abs_tol=1e-9),(k,c,v,e))
                else:self.assertEqual(v,e,(k,c))
    def test_demo_rank_and_score(self):self.assertEqual(self.demo['recommendations'],self.source['recommendations'])
    def test_demo_pairs(self):self.compare(self.demo['pair_summaries'],self.expected['pairs'],['resume_id','job_id','rank'])
    def test_demo_details(self):self.compare(self.demo['skill_details'],self.expected['details'],['resume_id','job_id','rank','conceptUri'])
    def test_demo_courses(self):self.compare(self.learning['courses'],self.expected['courses'],['resume_id','course_id'])
    def test_demo_trace(self):self.compare(self.learning['course_to_job_traceability'],self.expected['trace'],['resume_id','course_id','conceptUri','job_id','rank'])
    def test_demo_explanations(self):self.compare(self.learning['skill_explanations'],self.expected['explanations'],['resume_id','course_id','conceptUri'])
    def test_demo_priorities(self):self.compare(self.learning['priorities'],self.expected['priorities'],['resume_id','conceptUri'])
    def test_demo_coverage(self):self.compare(self.learning['skill_coverage'],self.expected['coverage'],['resume_id','conceptUri'])
    def test_external_example(self):
        g=external_example_gap();self.assertEqual(len(g['recommendations']),5);self.assertTrue(g['normalization']['accepted_esco_skill_uris']);self.assertEqual(g['normalization']['skill_mappings'][-1]['mapping_status'],'Unmapped');self.assertEqual(make_view(g,mode='external')['mode'],'external')
        self.assertEqual(make_learning_view(g,mode='external')['mode'],'external');self.assertEqual(make_traceability_view(g,mode='external')['mode'],'external')
    def test_no_candidate_evidence(self):
        r=dict(resume_id='new',job_id=self.source['recommendations'][0]['job_id'],rank=1);g=external_gap(dict(resume_id='new',raw_skills=[],recommendations=[r]),self.source['job_profiles']);self.assertIsNone(g['pair_summaries'][0]['job_skill_coverage_pct']);self.assertEqual(recommend_learning(g)['courses'],[])
    def test_external_conflicting_inputs(self):
        with self.assertRaises(ValueError):external_gap(dict(resume_id='x',raw_skills=[],accepted_uris=[],recommendations=[]),{})
    def test_external_no_jobs(self):self.assertEqual(external_gap(dict(resume_id='x',raw_skills=['communication'],recommendations=[]),{})['pair_summaries'],[])
    def test_no_cross_candidate_reuse(self):
        with self.assertRaises(ValueError):external_gap(dict(resume_id='new',raw_skills=['communication'],recommendations=self.source['recommendations']),self.source['job_profiles'])
    def test_external_unknown_job(self):
        g=external_gap(dict(resume_id='new',raw_skills=['communication'],recommendations=[dict(job_id='missing',rank=1)]),{});self.assertIsNone(g['pair_summaries'][0]['job_skill_coverage_pct']);self.assertFalse(g['skill_details'])

@unittest.skipUnless(importlib.util.find_spec('flask'),'Flask required for route tests')
class RuntimeRoutes(unittest.TestCase):
    def test_demo_skills(self):
        r=create_preview_app(mode='demo').test_client().get('/skills');self.assertEqual(r.status_code,200);self.assertIn(b'Research demo',r.data);self.assertIn(b'25.0%',r.data)
    def test_demo_learning_trace(self):
        c=create_preview_app(mode='demo').test_client()
        for path in ['/learning','/learning/traceability']:
            r=c.get(path);self.assertEqual(r.status_code,200);self.assertIn(b'Research demo',r.data)
    def test_external_routes(self):
        c=create_preview_app(external_example_gap,'external').test_client()
        for path in ['/skills','/learning','/learning/traceability']:
            r=c.get(path);self.assertEqual(r.status_code,200);self.assertIn(b'External candidate',r.data)
    def test_external_requires_provider(self):
        with self.assertRaises(ValueError):create_preview_app(mode='external')
if __name__=='__main__':unittest.main(verbosity=2)
