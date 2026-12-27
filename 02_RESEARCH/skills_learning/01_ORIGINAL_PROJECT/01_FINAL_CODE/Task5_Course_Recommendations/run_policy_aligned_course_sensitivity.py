"""Optional fixed-Top20-pair downstream course sensitivity (NOT frozen Notebook09).

Use the official Task5 sample-validated component unchanged on (a) legacy
priorities and (b) Task2-accepted-policy priorities. Save the policy-aligned
adapter output and compare paired runs. No source course-approval changes, no
human semantic ground truth, no Recommendation V2 recomputation.
"""
from pathlib import Path
import json
import pandas as pd
from course_recommendation_component import recommend_courses_for_missing_skills
R=next((p for p in Path(__file__).resolve().parents if p.name=='FINAL_MEMBER_PACKAGE'),None)
if R is None:raise RuntimeError('FINAL_MEMBER_PACKAGE root missing')
D=R/'02_FINAL_DATA'
C=D/'Task5_Course_Recommendations'; G=D/'Task3_Resume_Job_Skill_Gap'
O=C/'Policy_Aligned_Outputs';O.mkdir(parents=True,exist_ok=True)
mapping=pd.read_csv(C/'Input_References/esco_course_mapping_approved.csv',low_memory=False)
score=pd.read_csv(C/'Input_References/frozen_course_quality_score_snapshot.csv')

def load(path):
    return pd.read_csv(path,dtype={'resume_id':'string','conceptUri':'string'},low_memory=False)

def run(priorities):
    return recommend_courses_for_missing_skills(priorities,mapping,score)
affected_ids=set(pd.read_csv(G/'Policy_Aligned_Outputs/accepted_only_pair_deltas.csv',dtype={'resume_id':'string'}).resume_id)
old=run(load(C/'Input_References/resume_missing_skill_priorities.csv').query('resume_id in @affected_ids').copy())
new=run(load(G/'Policy_Aligned_Outputs/resume_missing_skill_priorities.csv').query('resume_id in @affected_ids').copy())
new.courses.to_csv(O/'resume_course_recommendations.csv',index=False,encoding='utf-8-sig')
new.skill_explanations.to_csv(O/'resume_skill_course_explanations.csv',index=False,encoding='utf-8-sig')
new.skill_coverage.to_csv(O/'resume_missing_skill_course_coverage.csv',index=False,encoding='utf-8-sig')
new.excluded_mapping_audit.to_csv(O/'unapproved_mapping_exclusions.csv',index=False,encoding='utf-8-sig')
assert not new.courses.duplicated(['resume_id','course_id']).any()
assert new.courses.course_recommendation_rank.notna().all()
assert set(new.skill_explanations.course_id)<=set(mapping.course_id)
all_approved = mapping[mapping.approved_for_recommendations.astype(str).str.lower()=='true']
assert set(new.skill_explanations[['course_id','conceptUri']].itertuples(index=False,name=None)).issubset(set(all_approved[['course_id','conceptUri']].itertuples(index=False,name=None)))
key=['resume_id','course_id']
a=old.courses[key].merge(new.courses[key],on=key,how='outer',indicator=True)
only_old=a[a._merge=='left_only']; only_new=a[a._merge=='right_only']
# Compare ranks for shared courses while retaining source data lineage.
b=old.courses[key+['course_recommendation_rank']].merge(new.courses[key+['course_recommendation_rank']],on=key,suffixes=('_legacy_input','_accepted_policy'))
changed_rank=int((b.course_recommendation_rank_legacy_input!=b.course_recommendation_rank_accepted_policy).sum())
report={
 'method':'Same Task5 adapter run twice on ONLY the 32 affected resumes: frozen legacy input vs corrected Task2-approved-priority input',
 'limitation':'Only affected resumes replayed; this is NOT a full-course replay, exact reproduction of Notebook09, or independent semantic validation',
 'scope_resumes':len(affected_ids),
 'legacy_adapter_course_rows':len(old.courses),'corrected_adapter_course_rows':len(new.courses),
 'courses_only_in_legacy_adapter':len(only_old),'courses_only_in_corrected_adapter':len(only_new),
 'shared_courses_whose_rank_changed':changed_rank,
 'correction_affected_resume_ids':sorted(affected_ids),
 'approved_course_mapping_rows':len(all_approved),'independent_human_ground_truth':False,
 'legacy_notebook09_outputs_overwritten':False,
 'recommendation_v2_recomputed':False,
}
(O/'course_sensitivity_summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print({k:v if not isinstance(v,list) else f'{len(v)} IDs' for k,v in report.items()})
