#!/usr/bin/env python3
"""Independent saved-output QA for policy-approved member Top5 Skill Gap and courses.
Does not call the production skill-gap scorer or course recommender.
"""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import hashlib,json,sys
import pandas as pd
R=next((x for x in Path(__file__).resolve().parents if x.name=='FINAL_MEMBER_PACKAGE'),None)
if R is None: raise RuntimeError('Package root not found')
D=R/'02_FINAL_DATA'; I=D/'Task3_Resume_Job_Skill_Gap/V2_Top5_Input_References';G=D/'Task3_Resume_Job_Skill_Gap/V2_Top5_Policy_Outputs';C=D/'Task5_Course_Recommendations/V2_Top5_Policy_Outputs'

def check(cond,label):
    if not cond: raise AssertionError(label)
    print('PASS',label,flush=True)

orig=pd.read_csv(I/'direct_recommendations_LAYAN_FROZEN.csv',dtype=str,low_memory=False)
paired=pd.read_csv(G/'top5_frozen_pairs_with_accepted_policy_skill_gap.csv',dtype=str)
summary=pd.read_csv(G/'top5_pair_skill_gap_summary.csv',dtype=str)
details=pd.read_csv(G/'top5_pair_skill_evidence_details.csv',dtype=str)
review=pd.read_csv(G/'411_requires_verification_register.csv',dtype=str)
priority=pd.read_csv(G/'top5_resume_not_evidenced_skill_priorities.csv',dtype=str)
courses=pd.read_csv(C/'top5_resume_course_recommendations.csv',dtype=str)
explain=pd.read_csv(C/'top5_resume_course_skill_explanations.csv',dtype=str)
coverage=pd.read_csv(C/'top5_resume_course_coverage.csv',dtype=str)
trace=pd.read_csv(C/'top5_course_to_frozen_pair_traceability.csv',dtype=str)
report=json.loads((G/'top5_policy_run_summary.json').read_text())

check(len(orig)==len(paired)==len(summary)==12355,'Frozen Top5 pairs retained')
check(orig.columns.tolist()==paired.columns[:len(orig.columns)].tolist() and orig.reset_index(drop=True).fillna('').equals(paired[orig.columns].reset_index(drop=True).fillna('')),'All frozen V2 columns byte-value preserved in pair table')
check(hashlib.sha256((I/'direct_recommendations_LAYAN_FROZEN.csv').read_bytes()).hexdigest()=='fb1796933173968b66dcc182dd1f8f04a4096944bdac6a4c9422da6c6e0317a9','Native V2 output SHA-256 preserved')
check(orig.duplicated(['resume_id','job_id']).sum()==orig.duplicated(['resume_id','rank']).sum()==0,'No duplicated Top5 pair/rank')
check(len(review)==411 and review.duplicated(['resume_id','conceptUri']).sum()==0 and review.resume_id.nunique()==383,'411 disputed resume+URI records traced')
revkeys=set(map(tuple,review[['resume_id','conceptUri']].itertuples(index=False,name=None)))
check(not any((x.resume_id,x.conceptUri) in revkeys for x in priority.itertuples(index=False)),'No disputed skills in course priority source')
check(not any((x.resume_id,x.conceptUri) in revkeys for x in explain.itertuples(index=False)),'No disputed skills in course explanation links')
check(len(details[details.skill_status=='requires_verification'][['resume_id','job_id']].drop_duplicates())==54,'Exactly 54 reviewed V2 pair cases')
check(len(summary[summary.policy_evaluation_status=='unknown_job_skill_evidence'])==355,'Unknown job-evidence cases retained, not treated as zero')
unknown=summary[summary.policy_evaluation_status=='unknown_job_skill_evidence']
check(unknown['job_skill_coverage_pct'].isna().all() and unknown['ordinary_not_evidenced_skill_count'].isna().all() and unknown['task3_matched_skill_count'].isna().all(),'No fabricated metrics for unknown jobs')
check(set(details.skill_status)=={'matched','not_evidenced','requires_verification'} and set(details.eligible_for_course_priority.unique())=={'True','False'},'Three-way skill taxonomy output')
check(details[details.skill_status!='not_evidenced']['eligible_for_course_priority'].eq('False').all() and details[details.skill_status=='not_evidenced']['eligible_for_course_priority'].eq('True').all(),'Only not-evidenced eligible for courses')

# Independently calculate all 12,355 pair intersections without imported production helper.
res=pd.read_csv(D/'Task3_Resume_Job_Skill_Gap/Input_References/resume_esco_skill_profiles.csv',usecols=['resume_id','final_concept_uri'],dtype=str)
rset={k:set(g.final_concept_uri) for k,g in res.groupby('resume_id')}
job=pd.read_csv(D/'Task2_Job_Enrichment/Final_Outputs/Job_Skills/job_esco_skill_profiles.csv',dtype=str)
jset={x.job_id:(set(json.loads(x.accepted_esco_skill_uris)),x.skill_evidence_status) for x in job.itertuples(index=False)}
v2=pd.read_csv(I/'resume_profiles_final_V2_READONLY.csv',usecols=['resume_id','esco_skill_uris'],dtype=str)
vset={x.resume_id:set(json.loads(x.esco_skill_uris)) for x in v2.itertuples(index=False)}
# independent set verification of the review set rather than merely counting it.
expected_review={(rid,u) for rid in set(vset)&set(rset) for u in (vset[rid]-rset[rid])}
check(revkeys==expected_review,'411 source differences independently recomputed')
statuses={}
for x in summary.itertuples(index=False):
    rid,jid=x.resume_id,x.job_id
    rs=rset[rid];js,st=jset[jid]
    if st=='unknown':
        check_null=True
        if x.policy_evaluation_status!='unknown_job_skill_evidence':raise AssertionError('Unknown job status mismatch')
    else:
        m=rs&js; v=(js-rs)&(vset[rid]-rs); ne=js-rs-v
        if int(float(x.task3_matched_skill_count))!=len(m) or int(float(x.requires_verification_skill_count))!=len(v) or int(float(x.ordinary_not_evidenced_skill_count))!=len(ne):
            raise AssertionError('Independent skill counts mismatch for '+rid+'/'+jid)
        if abs(float(x.job_skill_coverage_pct)-round(100*len(m)/len(js),2))>1e-5:
            raise AssertionError('Coverage mismatch for '+rid+'/'+jid)
        statuses[(rid,jid)]={'matched':m,'requires_verification':v,'not_evidenced':ne}
check(len(statuses)==12000,'Independent recompute: all 12,000 evaluable pairs')
# Independent full pair-skill set comparison (rather than using same production function).
actual=defaultdict(dict)
for x in details.itertuples(index=False):actual[(x.resume_id,x.job_id)][(x.conceptUri,x.skill_status)]=1
for pair, expected in statuses.items():
    expected={(u,kind) for kind,ss in expected.items() for u in ss}
    if set(actual[pair])!=expected:raise AssertionError('Detailed URI evidence mismatch for '+str(pair))
check(True,'All pair–URI evidence statuses exactly match independent source intersections')
check(len(priority)==priority[['resume_id','conceptUri']].drop_duplicates().shape[0],'No duplicate per-resume priority skills')
check(not courses.duplicated(['resume_id','course_id']).any() and courses.course_recommendation_rank.astype(int).max()<=10,'Unique and bounded course recommendations')
check(set(explain[['resume_id','conceptUri']].itertuples(index=False,name=None))<=set(priority[['resume_id','conceptUri']].itertuples(index=False,name=None)),'Course explanations use only approved priority skills')
mp=pd.read_csv(D/'Task5_Course_Recommendations/Input_References/esco_course_mapping_approved.csv',dtype=str)
ap=mp[(mp.approved_for_recommendations=='True')&(mp.match_status=='matched')&(mp.human_review_status=='approved')]
allowed=set(ap[['course_id','conceptUri']].itertuples(index=False,name=None))
check(set(explain[['course_id','conceptUri']].itertuples(index=False,name=None))<=allowed,'Every recommended course–skill is source approved')
check(not any((x.resume_id,x.conceptUri) in revkeys for x in trace.itertuples(index=False)),'No disputed evidence in course-to-job traces')
check(set(trace[['resume_id','job_id']].itertuples(index=False,name=None))<=set(orig[['resume_id','job_id']].itertuples(index=False,name=None)),'Every course trace points to an authentic frozen Top5 pair')
check(len(trace)>0 and len(courses)>0 and set(courses[['resume_id','course_id']].itertuples(index=False,name=None))==set(trace[['resume_id','course_id']].itertuples(index=False,name=None)),'All course choices have pair lineage')
check(report['status']=='QA_GENERATED_AWAITING_SEREEN_FINAL_SIGNOFF','Final signoff not falsely claimed')
print('ALL 23 INDEPENDENT V2 TOP5 POLICY CHECKS PASS',flush=True)
