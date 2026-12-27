"""Run independent official Task 5 sample test and source-output audit.
Usage from anywhere: python path/to/run_task5_closeout.py
It only writes to dedicated Task5_Official_Closeout paths; original Notebook 09
and its outputs are not modified.
"""
import sys
import hashlib
from pathlib import Path
import pandas as pd
from course_recommendation_component import recommend_courses_for_missing_skills,prepare_approved_mapping

ROOT=next((p for p in Path(__file__).resolve().parents if p.name=='FINAL_MEMBER_PACKAGE'),None)
if ROOT is None:raise RuntimeError('FINAL_MEMBER_PACKAGE path not found')
D=ROOT/'02_FINAL_DATA/Task5_Course_Recommendations'
QA=ROOT/'03_TESTS/Task5_Course_Recommendations/Task5_Official_Closeout'
EXP=ROOT/'04_EXPERIMENTS/Task5_Course_Recommendations/Task5_Official_Closeout'
for p in [QA,EXP]:p.mkdir(parents=True,exist_ok=True)


def check(name,cond,detail):
    return dict(check_name=name,status='PASS' if bool(cond) else 'FAIL',detail=str(detail))


def run():
    src=D/'Input_References'
    mapping=pd.read_csv(src/'esco_course_mapping_approved.csv',low_memory=False)
    scores=pd.read_csv(src/'frozen_course_quality_score_snapshot.csv')
    sample=pd.read_csv(D/'Sample_Inputs/task5_missing_skills_sample.csv',dtype={'resume_id':'string','conceptUri':'string'},keep_default_na=False)
    mapping_suggestion=pd.read_csv(D/'Sample_Inputs/task5_mapping_with_unapproved_suggestion.csv')
    out=recommend_courses_for_missing_skills(sample,mapping_suggestion,scores)
    expected=pd.read_csv(D/'Expected_Outputs/task5_expected_courses.csv',dtype={'resume_id':'string','course_id':'string'})
    expected_coverage=pd.read_csv(D/'Expected_Outputs/task5_expected_skill_coverage.csv',dtype={'resume_id':'string','conceptUri':'string'},keep_default_na=False)
    expected_explanations=pd.read_csv(D/'Expected_Outputs/task5_expected_skill_explanations.csv',dtype={'resume_id':'string','conceptUri':'string','course_id':'string'})
    m,a=prepare_approved_mapping(mapping,scores)
    original=pd.read_csv(D/'Final_Outputs/resume_course_recommendations.csv',low_memory=False)
    original_skills=pd.read_csv(D/'Final_Outputs/resume_skill_course_recommendations.csv',low_memory=False)
    original_nocourses=pd.read_csv(D/'Final_Outputs/resumes_without_course_recommendations.csv',low_memory=False)
    original_uncovered=pd.read_csv(D/'Final_Outputs/missing_skills_without_confirmed_courses.csv',low_memory=False)
    raw_missing=pd.read_csv(src/'resume_missing_skill_priorities.csv',usecols=['resume_id','conceptUri'],low_memory=False)
    source_qa=pd.read_csv(ROOT/'03_TESTS/Task5_Course_Recommendations/final_course_recommendation_validation_report.csv')
    tests=[]
    tests.append(check('Approved source mapping',len(m)==161 and len(a)==0,len(m)))
    tests.append(check('No approved-source duplicate course URI',not m.duplicated(['course_id','conceptUri']).any(),len(m)))
    tests.append(check('All source approval metadata accepted',m.approved_for_recommendations.map(lambda s:str(s).lower()=='true').all(),'source metadata only'))
    tests.append(check('Suggestion excluded',out.excluded_mapping_audit.course_id.eq('SYNTHETIC_SUGGESTION_0001').any() and not out.courses.course_id.eq('SYNTHETIC_SUGGESTION_0001').any(),len(out.excluded_mapping_audit)))
    tests.append(check('Expected sample course table',out.courses.reset_index(drop=True).astype(str).equals(expected.reset_index(drop=True).astype(str)),len(out.courses)))
    tests.append(check('Expected sample coverage table',out.skill_coverage.reset_index(drop=True).astype(str).equals(expected_coverage.reset_index(drop=True).astype(str)),len(out.skill_coverage)))
    tests.append(check('Expected sample explanations',out.skill_explanations.reset_index(drop=True).astype(str).equals(expected_explanations.reset_index(drop=True).astype(str)),len(out.skill_explanations)))
    tests.append(check('Sample unique resume-course pairs',not out.courses.duplicated(['resume_id','course_id']).any(),len(out.courses)))
    tests.append(check('Unknown evidence not converted to missing',out.skill_coverage.query('resume_id=="TEST_004"').evidence_status.eq('UnknownSkillEvidence').all(),'TEST_004'))
    tests.append(check('No-course case does not recommend',not out.courses.resume_id.eq('TEST_003').any(),'TEST_003'))
    tests.append(check('Legacy course outputs rows unchanged',len(original)==22759,len(original)))
    tests.append(check('Legacy unique resume-course pairs',not original.duplicated(['resume_id','course_id']).any(),len(original)))
    tests.append(check('Legacy ranking contiguous',all(sorted(g.tolist())==list(range(1,len(g)+1)) for _,g in original.groupby('resume_id').course_recommendation_rank),original.resume_id.nunique()))
    tests.append(check('Legacy skills matched approved mapping',set(original_skills[['conceptUri','course_id']].itertuples(index=False,name=None)) <= set(m[['conceptUri','course_id']].itertuples(index=False,name=None)),len(original_skills)))
    tests.append(check('Legacy no-course resumes',len(original_nocourses)==10,len(original_nocourses)))
    tests.append(check('Legacy uncovered missing skills',len(original_uncovered)==59714,len(original_uncovered)))
    tests.append(check('Legacy validation 16/16',len(source_qa)==16 and (source_qa.status=='PASS').all(),source_qa.status.value_counts().to_dict()))
    tests.append(check('No synthetic suggestion in real source',not m.course_id.astype(str).str.startswith('SYNTHETIC_').any(),'checked'))
    tests.append(check('Uncovered source URI sample exists',out.skill_coverage.evidence_status.eq('NoConfirmedCourse').any(),'checked'))
    tests.append(check('All sample final courses have https URLs',out.courses.course_url.str.startswith('https://').all(),'checked'))
    report=pd.DataFrame(tests)
    report.to_csv(QA/'task5_closeout_validation_report.csv',index=False,encoding='utf-8-sig')
    out.courses.to_csv(EXP/'sample_actual_courses.csv',index=False,encoding='utf-8-sig')
    out.skill_coverage.to_csv(EXP/'sample_actual_coverage.csv',index=False,encoding='utf-8-sig')
    out.excluded_mapping_audit.to_csv(EXP/'unapproved_suggestions_audit.csv',index=False,encoding='utf-8-sig')
    summary=pd.DataFrame([
        {'metric':'approved_mapping_rows','value':len(m),'scope':'Source-approved; not independent expert labels'},
        {'metric':'mapping_unique_course_ids','value':m.course_id.nunique(),'scope':'Source mapping'},
        {'metric':'legacy_final_course_recommendations','value':len(original),'scope':'Frozen Top-20 output; V2 not involved'},
        {'metric':'legacy_resumes_without_courses','value':len(original_nocourses),'scope':'Frozen Top-20 output'},
        {'metric':'sample_courses','value':len(out.courses),'scope':'Controlled sample'},
        {'metric':'sample_no_course_skills','value':int(out.skill_coverage.evidence_status.eq('NoConfirmedCourse').sum()),'scope':'Controlled sample'},
        {'metric':'sample_unknown_skills','value':int(out.skill_coverage.evidence_status.eq('UnknownSkillEvidence').sum()),'scope':'Controlled sample'},
        {'metric':'independent_human_ground_truth','value':'NOT AVAILABLE','scope':'No semantic precision/recall/F1 established'},
        {'metric':'historical_course_quality_scores_restored','value':len(scores),'scope':'Retrieved from frozen prior outputs, not validated from course catalog'}
    ])
    summary.to_csv(EXP/'task5_closeout_summary.csv',index=False,encoding='utf-8-sig')
    print('TASK 5 CLOSEOUT:',int(report.status.eq('PASS').sum()),'/',len(report),'PASS')
    if not report.status.eq('PASS').all():
        print(report[report.status.ne('PASS')].to_string(index=False))
        raise AssertionError('Task5 closeout checks failed')
    return report

if __name__=='__main__':run()
