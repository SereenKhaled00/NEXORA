import sys, unittest, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Source_Code'))
from salma_services.skill_gap import analyze_top5, resources
from salma_services.courses import recommend_learning, course_resources, build_priorities

class TestWebCourses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        m,mapping,catalog=course_resources()
        approved,_=m.prepare_approved_mapping(mapping,catalog)
        cls.approved=approved
        cls.a,cls.b,cls.c=sorted(set(approved.conceptUri)&resources()[1])[:3]
        cls.unmapped=sorted(resources()[1]-set(approved.conceptUri))[0]
    def gap(self,accepted=(),disputed=(),uris=None,unknown=False):
        return analyze_top5('r',accepted,[{'job_id':'j','rank':1,'recommendation_score':'0.8'}],{'j':{'status':'unknown' if unknown else 'accepted','uris':[] if unknown else (uris or [self.a,self.b,self.c])}},disputed)
    def test_only_not_evidenced(self):
        x=recommend_learning(self.gap([self.a],[self.b])); self.assertEqual([p['conceptUri'] for p in x['priorities']],[self.c]); self.assertTrue(x['courses']); self.assertEqual({p['conceptUri'] for p in x['skill_explanations']},{self.c})
    def test_unknown_job(self):
        x=recommend_learning(self.gap(unknown=True)); self.assertEqual(x['courses'],[]); self.assertEqual(x['evidence_status'],'unknown_evidence')
    def test_unknown_resume(self):
        x=recommend_learning(self.gap(None)); self.assertEqual(x['courses'],[]); self.assertEqual(x['evidence_status'],'unknown_evidence')
    def test_no_jobs(self):
        x=recommend_learning(analyze_top5('r',[],[],{})); self.assertEqual(x['courses'],[]); self.assertEqual(x['evidence_status'],'no_recommendations')
    def test_no_approved_course(self):
        x=recommend_learning(self.gap(uris=[self.unmapped])); self.assertEqual(x['courses'],[]); self.assertEqual(x['uncovered_skills'][0]['evidence_status'],'NoConfirmedCourse')
    def test_all_matched(self):
        x=recommend_learning(self.gap([self.a,self.b,self.c])); self.assertEqual(x['courses'],[]); self.assertEqual(x['priorities'],[])
    def test_limits(self):
        uris=sorted(set(self.approved.conceptUri)&resources()[1])[:12]; x=recommend_learning(self.gap(uris=uris)); self.assertLessEqual(len(x['courses']),10); self.assertLessEqual(len({r['conceptUri'] for r in x['skill_explanations']}),5); self.assertEqual(len({r['course_id'] for r in x['courses']}),len(x['courses'])); self.assertEqual([r['course_recommendation_rank'] for r in x['courses']],list(range(1,len(x['courses'])+1)))
    def test_approved_and_trace(self):
        x=recommend_learning(self.gap()); approved=set(zip(self.approved.course_id,self.approved.conceptUri)); self.assertTrue(x['course_to_job_traceability']); self.assertTrue(all((r['course_id'],r['conceptUri']) in approved and r['job_id']=='j' and r['rank']==1 for r in x['course_to_job_traceability']))
    def test_priority_frequency_and_trace(self):
        rows=[{'job_id':'j','rank':1},{'job_id':'k','rank':2}]; jobs={'j':{'status':'accepted','uris':[self.a,self.b]},'k':{'status':'accepted','uris':[self.b]}}; x=recommend_learning(analyze_top5('r',[],rows,jobs)); self.assertEqual(x['priorities'][0]['conceptUri'],self.b); self.assertEqual(x['priorities'][0]['recommended_jobs_requiring_skill'],2); self.assertEqual({r['job_id'] for r in x['course_to_job_traceability'] if r['conceptUri']==self.b},{'j','k'})
    def test_deterministic_and_json(self):
        g=self.gap(); before=json.dumps(g,sort_keys=True); x=recommend_learning(g); self.assertEqual(x,recommend_learning(g)); json.dumps(x,allow_nan=False); self.assertEqual(before,json.dumps(g,sort_keys=True))
    def test_reject_conflicting_eligibility(self):
        g=self.gap([self.a]); row=next(r for r in g['skill_details'] if r['skill_evidence_status']=='matched'); row['eligible_for_course_priority']=True
        with self.assertRaises(ValueError): recommend_learning(g)
    def test_partial_unknown(self):
        rows=[{'job_id':'j','rank':1},{'job_id':'k','rank':2}]; jobs={'j':{'status':'accepted','uris':[self.a]},'k':{'status':'unknown','uris':[]}}; x=recommend_learning(analyze_top5('r',[],rows,jobs)); self.assertEqual(x['evidence_status'],'partial_evidence'); self.assertTrue(x['courses']); self.assertEqual({r['job_id'] for r in x['course_to_job_traceability']},{'j'})
if __name__=='__main__': unittest.main(verbosity=2)
