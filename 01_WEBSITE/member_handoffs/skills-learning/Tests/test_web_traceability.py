import copy, importlib.util, sys, unittest
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source_Code'))
from salma_web.learning import make_traceability_view, make_learning_view
from salma_web.preview_data import mock_gap
from salma_services.courses import recommend_learning
from salma_web import create_preview_app

class TraceabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gap=mock_gap();cls.view=make_traceability_view(cls.gap)
        cls.env=Environment(loader=FileSystemLoader(Path(__file__).resolve().parents[1]/'Source_Code/salma_web/templates'),autoescape=select_autoescape(['html']))
        cls.env.globals['url_for']=lambda endpoint,**kw: '/salma-assets/'+kw['filename'] if endpoint.endswith('.static') else '/'+endpoint
    def render(self,v=None):return self.env.get_template('salma/traceability.html').render(view=v or self.view,active_page='learning')
    def test_exact_lineage(self):
        keys=['resume_id','course_id','conceptUri','job_id','rank','course_recommendation_rank']
        self.assertEqual([tuple(r[k] for k in keys) for r in self.view['rows']],[tuple(r[k] for k in keys) for r in recommend_learning(self.gap)['course_to_job_traceability']])
    def test_counts(self):
        self.assertEqual((len(self.view['cards']),self.view['skill_count'],self.view['job_count'],len(self.view['rows'])),(3,1,1,3))
    def test_course_filter(self):
        cid=self.view['cards'][1]['course_id'];v=make_traceability_view(self.gap,course_id=cid)
        self.assertEqual(len(v['cards']),1);self.assertTrue(all(r['course_id']==cid for r in v['rows']));self.assertEqual(len(v['options']),3)
    def test_invalid_course(self):
        with self.assertRaises(KeyError):make_traceability_view(self.gap,course_id='unavailable')
    def test_no_jobs(self):
        v=make_traceability_view(dict(recommendations=[],pair_summaries=[],skill_details=[]));self.assertFalse(v['rows']);self.assertIn('No traceability links',self.render(v))
    def test_unknown(self):
        g={k:[r for r in self.gap[k] if r['job_id']=='mock-4'] for k in self.gap};v=make_traceability_view(g);self.assertFalse(v['rows']);self.assertEqual(v['state'],'unknown_evidence');self.assertIn('unavailable evidence',self.render(v))
    def test_evidence_policy(self):
        for r in self.view['rows']:
            d=next(d for d in self.gap['skill_details'] if (d['job_id'],d['conceptUri'])==(r['job_id'],r['conceptUri']));self.assertEqual(d['skill_evidence_status'],'not_evidenced')
    def test_render(self):
        h=self.render();self.assertIn('Not research results',h);self.assertIn('Payroll Assistant',h);self.assertIn('Approved Mapping',h);self.assertIn('accounting',h);self.assertIn('ESCO URI',h)
    def test_no_mutation(self):
        old=copy.deepcopy(self.gap);make_traceability_view(self.gap);self.assertEqual(old,self.gap)
    def test_multi_job_lineage(self):
        from unittest.mock import patch
        v=make_learning_view(self.gap); c=v['cards'][0]; c['links'].append(dict(c['links'][0],job_id='mock-2',rank=2,job_title='HR Generalist'))
        with patch('salma_web.learning.make_learning_view',return_value=v):
            t=make_traceability_view(self.gap,course_id=c['course_id']);self.assertEqual(t['job_count'],2);self.assertEqual(len(t['rows']),2)

@unittest.skipUnless(importlib.util.find_spec('flask'),'Flask required for route tests')
class TraceabilityRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.client=create_preview_app().test_client();cls.course=make_traceability_view(mock_gap())['cards'][0]['course_id']
    def test_route(self):
        r=self.client.get('/learning/traceability');self.assertEqual(r.status_code,200);self.assertIn(b'Course-to-job evidence',r.data);self.assertIn(b'/skills?job_id=mock-5',r.data)
    def test_filter(self):
        r=self.client.get('/learning/traceability',query_string={'course_id':self.course});self.assertEqual(r.status_code,200);self.assertEqual(r.data.count(b'Job ID: mock-5'),1)
    def test_invalid(self):self.assertEqual(self.client.get('/learning/traceability?course_id=not-valid').status_code,404)
    def test_navigation(self):self.assertIn(b'/learning/traceability',self.client.get('/learning').data)
if __name__=='__main__':unittest.main(verbosity=2)
