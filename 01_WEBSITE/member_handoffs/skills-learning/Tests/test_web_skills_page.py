import sys, unittest, importlib.util
from pathlib import Path
from urllib.parse import urlencode
from jinja2 import Environment, FileSystemLoader, select_autoescape
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source_Code'))
from salma_web.skills import make_view
from salma_web.preview_data import mock_gap
from salma_web import create_preview_app

class TestSkillsView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gap=mock_gap()
        cls.env=Environment(loader=FileSystemLoader(Path(__file__).resolve().parents[1]/'Source_Code/salma_web/templates'),autoescape=select_autoescape(['html']))
        cls.env.globals['url_for']=lambda endpoint,**kw: '/salma-assets/'+kw['filename'] if endpoint.endswith('.static') else '/skills?'+urlencode(kw)
    def render(self,**kw):
        return self.env.get_template('salma/skills.html').render(view=make_view(self.gap,**kw))
    def test_default(self):
        v=make_view(self.gap); self.assertEqual(v['selected']['rank'],1); self.assertEqual(v['coverage'],50.0); self.assertEqual([m['count'] for m in v['metrics']],[2,1,1])
    def test_select_job(self):
        self.assertEqual(make_view(self.gap,'mock-2')['selected']['rank'],2)
    def test_filter(self):
        v=make_view(self.gap,status='requires_verification'); self.assertEqual(len(v['details']),1);self.assertFalse(v['details'][0]['eligible']);self.assertEqual(v['coverage'],50.0)
    def test_unknown(self):
        v=make_view(self.gap,'mock-4');self.assertIsNone(v['coverage']);self.assertEqual([m['count'] for m in v['metrics']],[None]*3);self.assertIn('N/A',self.render(job_id='mock-4'));self.assertIn('not zero',self.render(job_id='mock-4'))
    def test_zero(self):
        self.assertEqual(make_view(self.gap,'mock-5')['coverage'],0.0);self.assertIn('0.0%',self.render(job_id='mock-5'))
    def test_no_jobs(self):
        v=make_view(dict(recommendations=[],pair_summaries=[],skill_details=[]));self.assertIsNone(v['selected']);self.assertIn('No direct recommendations',self.env.get_template('salma/skills.html').render(view=v))
    def test_bad_query(self):
        with self.assertRaises(KeyError): make_view(self.gap,'invalid')
        with self.assertRaises(ValueError): make_view(self.gap,status='invalid')
        with self.assertRaises(ValueError): make_view(self.gap,tab='invalid')
    def test_render_tabs(self):
        self.assertIn('Development preview',self.render());self.assertIn('Coverage Overview',self.render(tab='overview'));self.assertIn('ESCO URI',self.render(tab='evidence'))
    def test_preserves_inputs(self):
        import copy
        old=copy.deepcopy(self.gap);make_view(self.gap);self.assertEqual(self.gap,old)

@unittest.skipUnless(importlib.util.find_spec('flask'),'Flask not installed; install the pinned web dependency to run route tests')
class TestSkillsRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.client=create_preview_app().test_client()
    def test_route(self):
        self.assertEqual(self.client.get('/').status_code,302);r=self.client.get('/skills');self.assertEqual(r.status_code,200);self.assertIn(b'50.0%',r.data)
    def test_unknown_route(self):
        r=self.client.get('/skills?job_id=mock-4');self.assertEqual(r.status_code,200);self.assertIn(b'N/A',r.data)
    def test_filter_and_assets(self):
        r=self.client.get('/skills?status=requires_verification&tab=evidence');self.assertEqual(r.status_code,200);self.assertIn(b'ESCO URI',r.data)
        with self.client.get('/salma-assets/salma.css') as asset:
            self.assertEqual(asset.status_code,200)
        self.assertEqual(self.client.get('/skills?job_id=invalid').status_code,404);self.assertEqual(self.client.get('/skills?tab=invalid').status_code,400)
if __name__=='__main__': unittest.main(verbosity=2)
