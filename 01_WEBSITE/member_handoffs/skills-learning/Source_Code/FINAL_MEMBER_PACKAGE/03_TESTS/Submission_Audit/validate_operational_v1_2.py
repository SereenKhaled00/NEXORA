#!/usr/bin/env python3
"""Independent Option-B downstream QA. Never invokes production gap/course functions."""
from __future__ import annotations
from pathlib import Path
from collections import defaultdict
import pandas as pd
import json, hashlib, math, csv
R=next((p for p in Path(__file__).resolve().parents if p.name=='FINAL_MEMBER_PACKAGE'),None)
if R is None:raise RuntimeError('Package root missing')
D=R/'02_FINAL_DATA';T3=D/'Task3_Resume_Job_Skill_Gap';T2=D/'Task2_Job_Enrichment';T5=D/'Task5_Course_Recommendations'
I=T3/'Operational_v1_2_Input_References';G=T3/'Operational_v1_2_Outputs';C=T5/'Operational_v1_2_Outputs'
checks=[]
def check(ok,name):
    if not bool(ok):raise AssertionError('FAILED: '+name)
    checks.append(name);print('PASS:',name,flush=True)
def fnum(x):return float(x)

o=pd.read_csv(I/'direct_recommendations_v1_2.csv',dtype=str)
joined=pd.read_csv(G/'operational_top5_skill_gap.csv',dtype=str)
pairs=pd.read_csv(G/'operational_top5_pair_skill_gap_summary.csv',dtype=str)
details=pd.read_csv(G/'operational_top5_skill_evidence_details.csv',dtype=str)
priority=pd.read_csv(G/'operational_top5_missing_skill_priorities.csv',dtype=str)
review=pd.read_csv(G/'operational_option_b_411_exclusion_audit_enriched.csv',dtype=str)
issues=pd.read_csv(G/'operational_v2_vs_task2_job_skill_count_differences.csv',dtype=str)
reco=pd.read_csv(C/'operational_top5_course_recommendations.csv',dtype=str)
expl=pd.read_csv(C/'operational_top5_course_skill_explanations.csv',dtype=str)
coverage=pd.read_csv(C/'operational_top5_course_coverage.csv',dtype=str)
trace=pd.read_csv(C/'operational_top5_course_to_job_traceability.csv',dtype=str)
uncovered=pd.read_csv(C/'operational_top5_missing_skills_without_approved_courses.csv',dtype=str)
audit=pd.read_csv(I/'ESCO_411_Option_B_Exclusion_Audit.csv',dtype=str)
res=pd.read_csv(I/'resume_profiles_v1_2.csv',usecols=['ID','esco_skill_uris'],dtype=str).rename(columns={'ID':'resume_id'})
res['esco_skill_uris']=res['esco_skill_uris'].fillna('')
t3=pd.read_csv(T3/'Input_References/resume_esco_skill_profiles.csv',usecols=['resume_id','final_concept_uri'],dtype=str)
job=pd.read_csv(T2/'Final_Outputs/Job_Skills/job_esco_skill_profiles.csv',dtype=str)
ref=pd.read_csv(T3/'Input_References/clean_skills.csv',usecols=['conceptUri'],dtype=str)
refset=set(ref.conceptUri)
rset={row.resume_id:{u.strip() for u in row.esco_skill_uris.split('|') if u.strip()} for row in res.itertuples(index=False)}
jset={row.job_id:(set(json.loads(row.accepted_esco_skill_uris)),row.skill_evidence_status) for row in job.itertuples(index=False)}
disputed={(row.resume_id,row.esco_skill_uri) for row in audit.itertuples(index=False)}
disputed_r=defaultdict(set)
for rid,u in disputed:disputed_r[rid].add(u)

check(len(o)==len(joined)==len(pairs)==12355,'Exactly 12,355 authentic operational pairs')
check(not o.duplicated(['resume_id','job_id']).any() and not o.duplicated(['resume_id','rank']).any(),'Unique operational pair and rank')
check(o.columns.tolist()==joined.columns[:len(o.columns)].tolist() and o.reset_index(drop=True).fillna('').equals(joined[o.columns].reset_index(drop=True).fillna('')),
      'Layan operational Top5 all original columns/ranks/scores unchanged')
check(hashlib.sha256((I/'direct_recommendations_v1_2.csv').read_bytes()).hexdigest()=='4a6c59b352d78f571330be10cda84d2f785f3bd2f4fa4d40ecca4539d3dc3388','Original v1.2 Layan direct Top5 file SHA-256')
check(len(res)==2481 and sum(map(len,rset.values()))==32099 and len(t3)==32099,'Native resumes and 32,099 accepted links')
check({(rid,u) for rid,ss in rset.items() for u in ss}==set(t3[['resume_id','final_concept_uri']].itertuples(index=False,name=None)),'Integrated native candidate skill identifiers agree exactly with Task3')
check(len(disputed)==411 and len(audit)==411 and audit.resume_id.nunique()==383 and audit.operational_decision.eq('excluded_unverified').all(),'All 411 excluded_unverified records match source')
check(not disputed & {(rid,u) for rid,ss in rset.items() for u in ss},'None of 411 enters operational candidate skill set')
check(all(u in refset for rid,u in disputed),'All audited URI IDs present in ESCO reference')
check(set(o[['resume_id','job_id','rank']].itertuples(index=False,name=None))==set(pairs[['resume_id','job_id','rank']].itertuples(index=False,name=None)),'Every policy score belongs to original Top5 pair')
check(int(pairs.policy_evidence_status.eq('unknown_job_skill_evidence').sum())==int(o.skill_evidence_status.eq('unknown').sum()) and int(pairs.policy_evidence_status.eq('observed_partial').sum())==int(o.skill_evidence_status.eq('available').sum()),'Unknown / evaluable status counts reconcile to source')
unknown=pairs[pairs.policy_evidence_status.eq('unknown_job_skill_evidence')]
check(unknown[['job_accepted_esco_skill_count','matched_skill_count','not_evidenced_skill_count','job_skill_coverage_pct','candidate_skill_coverage_pct','jaccard_similarity','f1_skill_score_pct','skill_gap_score_pct']].isna().all().all(),
      'Unknown job evidence preserves null, never zero')
check(not priority.duplicated(['resume_id','conceptUri']).any(),'Priorities unique by resume/ESCO URI')
check(not any((row.resume_id,row.conceptUri) in disputed for row in priority.itertuples(index=False)),'Excluded 411 never appear in course priorities')
check(not any((row.resume_id,row.conceptUri) in disputed for row in expl.itertuples(index=False)),'Excluded 411 never appear in course skill links')
check(not reco.duplicated(['resume_id','course_id']).any(),'No duplicate course per resume')
check(all(g.course_recommendation_rank.astype(int).tolist()==list(range(1,len(g)+1)) and len(g)<=10 for _,g in reco.groupby('resume_id')),'Sequential course rankings capped at ten')
check(set(expl[['resume_id','conceptUri']].itertuples(index=False,name=None))<=set(priority[['resume_id','conceptUri']].itertuples(index=False,name=None)),'All courses descend from valid priority skills')
check(set(trace[['resume_id','job_id']].itertuples(index=False,name=None))<=set(o[['resume_id','job_id']].itertuples(index=False,name=None)),'Course traces refer exclusively to operational Layan Top5 job pairs')
check(set(reco[['resume_id','course_id']].itertuples(index=False,name=None))==set(trace[['resume_id','course_id']].itertuples(index=False,name=None)),'Every course has job-level traceability')
check(len(priority)==len(coverage) and set(priority[['resume_id','conceptUri']].itertuples(index=False,name=None))==set(coverage[['resume_id','conceptUri']].itertuples(index=False,name=None)),
      'Every actionable skill has an explicit course coverage classification')
check(set(uncovered[['resume_id','conceptUri']].itertuples(index=False,name=None))==set(coverage[coverage.evidence_status.ne('ConfirmedCourseAvailable')][['resume_id','conceptUri']].itertuples(index=False,name=None)),
      'No-approved-course cases accounted for without fabricated mappings')
mp=pd.read_csv(T5/'Input_References/esco_course_mapping_approved.csv',dtype=str)
ap=mp[(mp.approved_for_recommendations.eq('True'))&(mp.match_status.eq('matched'))&(mp.human_review_status.eq('approved'))]
allowed=set(ap[['course_id','conceptUri']].itertuples(index=False,name=None))
check(set(expl[['course_id','conceptUri']].itertuples(index=False,name=None))<=allowed,'Every chosen skill–course mapping approved in source')
# Five previously missing course-quality scores must match actual prepared catalog and historical snapshot.
missing_score=mp[mp.course_data_quality_score.isna()][['course_id','course_url']].drop_duplicates()
cat=pd.read_csv(T3/'V2_Top5_Input_References/course_catalog_prepared_VERIFIED_SOURCE.csv',usecols=['course_id','course_url','course_data_quality_score'],dtype=str)
old_scores=pd.read_csv(T5/'Input_References/frozen_course_quality_score_snapshot.csv',dtype=str)
sc=missing_score.merge(cat,on=['course_id','course_url'],how='left',validate='one_to_one').merge(old_scores,on=['course_id','course_url'],how='left',suffixes=('_catalog','_historical'),validate='one_to_one')
check(len(missing_score)==len(sc)==5 and sc['course_data_quality_score_catalog'].notna().all() and all(float(a)==float(b) for a,b in sc[['course_data_quality_score_catalog','course_data_quality_score_historical']].itertuples(index=False,name=None)),
      'All five originally missing course quality scores match raw catalog provenance')
job_count=job.set_index('job_id')
check(all(int(x.layans_original_job_skill_count)==int(job_count.loc[x.job_id,'raw_relation_count']) and int(x.layans_original_job_skill_count)-int(x.task2_accepted_job_skill_count)==int(job_count.loc[x.job_id,'excluded_relation_count']) for x in issues.itertuples(index=False)), 'All source job skill discrepancies reconcile to original excluded relationship counts')
check(job[['raw_relation_count','accepted_skill_count','excluded_relation_count']].astype(int).sum().tolist()==[878724,878640,84], 'Job reference totals match approved policy')
# Fully independent set arithmetic (no import of production scorer or ranking functions).
expected_by_pair={}; source_discrep=set()
for x in o.itertuples(index=False):
    rid,jid=x.resume_id,x.job_id;rs=rset[rid];js,jsstat=jset[jid]
    if jsstat=='unknown':
        check_status = x.skill_evidence_status=='unknown'
        if not check_status:raise AssertionError('Unknown source evidence differs from Task2')
        continue
    m=rs&js;v=(js-rs)&disputed_r.get(rid,set());ne=js-rs-v
    expected_by_pair[(rid,jid)]={'matched':m,'requires_verification':v,'not_evidenced':ne}
    if int(x.job_skill_count)!=len(js):source_discrep.add((rid,jid))
    # below use indexed dict for O(1) lookup
pair_dict={(x.resume_id,x.job_id):x for x in pairs.itertuples(index=False)}
for (rid,jid),d in expected_by_pair.items():
    x=pair_dict[(rid,jid)];rs=rset[rid];js=jset[jid][0];m=d['matched'];v=d['requires_verification'];ne=d['not_evidenced']
    if int(float(x.matched_skill_count))!=len(m) or int(float(x.not_evidenced_skill_count))!=len(ne) or int(float(x.requires_verification_skill_count))!=len(v):
        raise AssertionError('Independent skill partition mismatch for '+rid+'/'+jid)
    if abs(float(x.job_skill_coverage_pct)-round(100*len(m)/len(js),2))>1e-7:raise AssertionError('Coverage mismatch')
    if abs(float(x.jaccard_similarity)-round(len(m)/len(rs|js),6))>1e-7:raise AssertionError('Jaccard mismatch')
    if abs(float(x.f1_skill_score_pct)-round(200*len(m)/(len(rs)+len(js)),2))>1e-7:raise AssertionError('F1 mismatch')
    if abs(float(x.skill_gap_score_pct)-round(100-100*len(m)/len(js),2))>1e-7:raise AssertionError('Observed gap score mismatch')
check(len(expected_by_pair)==len(pairs)-len(unknown),'Independent calculations for all evaluable job pairs')
actual=defaultdict(lambda:defaultdict(set))
for x in details.itertuples(index=False):actual[(x.resume_id,x.job_id)][x.skill_evidence_status].add(x.conceptUri)
check(all(dict(actual.get(pair,{}))=={k:v for k,v in expected.items() if v} for pair,expected in expected_by_pair.items()),'All 89k+ pair–skill records match independent set partitions')
check(len(source_discrep)==len(issues) and source_discrep==set(issues[['resume_id','job_id']].itertuples(index=False,name=None)),'All v1.2 vs Task2 accepted job skill discrepancies isolated')
check(int(review.required_in_operational_top5.eq('True').sum())>0 and len(review)==411,'411 audit includes operational relevance annotations')
rvpairs={(rid,jid) for rid,jid in actual if actual[(rid,jid)].get('requires_verification')}
check(len(rvpairs)==int(review.top5_jobs_requiring_uri_count.astype(int).sum())==int(pairs.requires_verification_skill_count.fillna('0').astype(int).sum()),'Requires-verification counts and lineage reconcile')
check(len(reco)>0 and len(priority)>0,'Real-data outputs are populated')
check(not details.duplicated(['resume_id','job_id','conceptUri']).any() and set(actual)==set(expected_by_pair),'No duplicate or orphan detail keys')
check(not expl.duplicated(['resume_id','course_id','conceptUri']).any(),'No duplicate course-skill explanations')
check(set(expl[['resume_id','course_id']].itertuples(index=False,name=None))==set(reco[['resume_id','course_id']].itertuples(index=False,name=None)),'All recommendations have explanations and no orphan explanations')
check(set(priority[['resume_id','conceptUri']].itertuples(index=False,name=None))=={(rid,u) for (rid,jid),d in expected_by_pair.items() for u in d['not_evidenced']},'Independent actionable priority keys match every Not Evidenced requirement')
approved_uris={u for _,u in allowed}
check(set(coverage.loc[coverage.evidence_status.eq('ConfirmedCourseAvailable'),['resume_id','conceptUri']].itertuples(index=False,name=None))=={(x.resume_id,x.conceptUri) for x in priority.itertuples(index=False) if x.conceptUri in approved_uris},'Independent approved mapping coverage')
print('INDEPENDENT V1.2 QA RESULT:',len(checks),'PASS checks; checked',len(expected_by_pair),'evaluable pairs')
(R/'03_TESTS/Submission_Audit/operational_v1_2_independent_qa_results.json').write_text(json.dumps({'status':'PASS','check_count':len(checks),'checks':checks,'source_recommendation_sha256':'4a6c59b352d78f571330be10cda84d2f785f3bd2f4fa4d40ecca4539d3dc3388','evaluable_pairs':len(expected_by_pair),'unknown_pairs':len(unknown),'course_recommendations':len(reco),'notes':'Independent technical set-algebra QA, not human semantic ground truth'},indent=2)+'\n')
