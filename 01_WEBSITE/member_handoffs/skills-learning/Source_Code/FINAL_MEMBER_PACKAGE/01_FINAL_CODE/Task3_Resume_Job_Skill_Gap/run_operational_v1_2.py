#!/usr/bin/env python3
"""NEXORA GP2 — Salma's approved Option-B Operational Top-5 downstream replay.

This script NEVER re-ranks or edits Layan's operational recommendations. It uses
native 32,099 candidate-ESCO records and Task-2's accepted job-ESCO reference;
411 previously disputed candidate links remain excluded_unverified, and if a
required job URI is disputed it is flagged requires_verification (not actionable).
Absent resume evidence is never a confirmed lack of ability. The course adapter
uses only source-approved ESCO–Course mappings. No human semantic truth is claimed.
"""
from __future__ import annotations
import hashlib, json, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = next((p for p in Path(__file__).resolve().parents if p.name == 'FINAL_MEMBER_PACKAGE'), None)
if ROOT is None: raise RuntimeError('Expected FINAL_MEMBER_PACKAGE root')
D=ROOT/'02_FINAL_DATA'; T2=D/'Task2_Job_Enrichment'; T3=D/'Task3_Resume_Job_Skill_Gap'; T5=D/'Task5_Course_Recommendations'
I=T3/'Operational_v1_2_Input_References'; O=T3/'Operational_v1_2_Outputs'; C=T5/'Operational_v1_2_Outputs'
O.mkdir(parents=True,exist_ok=True); C.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'01_FINAL_CODE/Task3_Resume_Job_Skill_Gap'))
sys.path.insert(0,str(ROOT/'01_FINAL_CODE/Task5_Course_Recommendations'))
from generic_skill_gap import calculate_skill_gap, load_esco_reference
from course_recommendation_component import recommend_courses_for_missing_skills


def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def put(df,path): df.to_csv(path,index=False,encoding='utf-8-sig')

def main():
    source=I/'direct_recommendations_v1_2.csv'
    original= pd.read_csv(source,dtype=str,low_memory=False)
    original_cols=original.columns.tolist(); original_sha=sha(source)
    if len(original)!=12355 or original.duplicated(['resume_id','job_id']).any() or original.duplicated(['resume_id','rank']).any():
        raise AssertionError('Operational Top5 invalid pair/key uniqueness/count')
    if not original['rank'].astype(int).between(1,5).all(): raise AssertionError('Invalid rank')
    if not original['skill_evidence_status'].isin(['unknown','available']).all(): raise AssertionError('Unexpected V2 evidence status')
    source_evidence=pd.read_csv(I/'skill_evidence_v1_2.csv',dtype=str)
    if (len(source_evidence)!=len(original) or set(original[['resume_id','job_id','rank']].itertuples(index=False,name=None))!=
        set(source_evidence[['resume_id','job_id','rank']].itertuples(index=False,name=None))):
        raise AssertionError('Layan original skill-evidence pair lineage mismatch')
    statuses=pd.read_csv(I/'resume_status_v1_2.csv',dtype=str)
    if set(original.resume_id)-set(statuses.resume_id): raise AssertionError('Layan resume status missing Top5 resumes')
    refs=load_esco_reference(T3/'Input_References/clean_skills.csv')
    meta=pd.read_csv(T3/'Input_References/clean_skills.csv',usecols=['conceptUri','preferredLabel','skillType','reuseLevel'],dtype=str)
    labels=meta.set_index('conceptUri')[['preferredLabel','skillType','reuseLevel']].to_dict('index')
    native=pd.read_csv(I/'resume_profiles_v1_2.csv',usecols=['ID','esco_skill_uris'],dtype=str).rename(columns={'ID':'resume_id'})
    native['esco_skill_uris']=native['esco_skill_uris'].fillna('')
    native_set={x.resume_id:{u.strip() for u in x.esco_skill_uris.split('|') if u.strip()} for x in native.itertuples(index=False)}
    if len(native_set)!=len(native) or sum(len(s) for s in native_set.values())!=32099:
        raise AssertionError('Integrated operational resumes not the native 32,099 reference')
    task3=pd.read_csv(T3/'Input_References/resume_esco_skill_profiles.csv',usecols=['resume_id','final_concept_uri'],dtype=str)
    t3_links=set(task3[['resume_id','final_concept_uri']].itertuples(index=False,name=None))
    native_links={(rid,u) for rid,us in native_set.items() for u in us}
    if t3_links!=native_links: raise AssertionError('Task3 accepted candidate skills differ from Option B integrated native')
    audit=pd.read_csv(I/'ESCO_411_Option_B_Exclusion_Audit.csv',dtype=str)
    required={'resume_id','esco_skill_uri','operational_decision'}
    if required-set(audit.columns):raise AssertionError('Original 411 exclusion audit schema changed')
    disputed={(x.resume_id,x.esco_skill_uri) for x in audit.itertuples(index=False)}
    if len(audit)!=411 or len(disputed)!=411 or audit.resume_id.nunique()!=383 or not audit.operational_decision.eq('excluded_unverified').all():
        raise AssertionError('Option B exclusions not exactly 411 unique excluded_unverified rows')
    if disputed&native_links:raise AssertionError('Disputed records re-entered accepted operational skills')
    if any(u not in refs for rid,u in disputed|native_links):raise AssertionError('Invalid ESCO URI in candidate or audit source')
    if set(original.resume_id)-set(native_set):raise AssertionError('Top5 resume lacks integrated profile')
    j=pd.read_csv(T2/'Final_Outputs/Job_Skills/job_esco_skill_profiles.csv',dtype=str)
    jobs={x.job_id:(set(json.loads(x.accepted_esco_skill_uris)), x.skill_evidence_status) for x in j.itertuples(index=False)}
    if set(original.job_id)-set(jobs):raise AssertionError('Top5 job absent from Task2 accepted job profiles')
    if any(u not in refs for jid in set(original.job_id) for u in jobs[jid][0]):raise AssertionError('Task2 job has unknown ESCO URI')
    by_resume_disputes=defaultdict(set)
    for rid,u in disputed:by_resume_disputes[rid].add(u)
    # Output aligned one-to-one with Layan's operational recommendation rows.
    all_pair=[];details=[];discrep=[];requires=defaultdict(list)
    for row in original.itertuples(index=False):
        rid,jid=row.resume_id,row.job_id; r=native_set[rid]; jskills,jstatus=jobs[jid]
        if (row.skill_evidence_status=='unknown') != (jstatus=='unknown'):
            raise AssertionError('Unexpected job-evidence status mismatch for '+rid+'/'+jid)
        if jstatus=='unknown':
            if jskills: raise AssertionError('Unknown job contains accepted skill URIs')
            x=calculate_skill_gap(rid,jid,sorted(r),None,resume_evidence_status='partial',job_evidence_status='unknown',valid_uris=refs)
            item=dict(resume_id=rid,job_id=jid,rank=int(row.rank),candidate_esco_skill_count=len(r),job_accepted_esco_skill_count=None,
                      matched_skill_count=None,not_evidenced_skill_count=None,requires_verification_skill_count=0,
                      job_skill_coverage_pct=None,candidate_skill_coverage_pct=None,jaccard_similarity=None,
                      f1_skill_score_pct=None,skill_gap_score_pct=None,eligible_not_evidenced_count=None,
                      policy_evidence_status='unknown_job_skill_evidence',evidence_note='Unknown job skill evidence; null scores; not zero')
        else:
            if not jskills:raise AssertionError('Known job has no accepted ESCO skills')
            x=calculate_skill_gap(rid,jid,sorted(r),sorted(jskills),resume_evidence_status='partial',job_evidence_status='partial',valid_uris=refs)
            match=r&jskills; rv=(jskills-r)&by_resume_disputes.get(rid,set()); missing=jskills-r-rv
            if len(match)+len(rv)+len(missing)!=len(jskills):raise AssertionError('Wrong ESCO partition')
            f1=round(200*len(match)/(len(r)+len(jskills)),2) if (len(r)+len(jskills)) else None
            jobcov=round(100*len(match)/len(jskills),2)
            item=dict(resume_id=rid,job_id=jid,rank=int(row.rank),candidate_esco_skill_count=len(r),job_accepted_esco_skill_count=len(jskills),
                      matched_skill_count=len(match),not_evidenced_skill_count=len(missing),requires_verification_skill_count=len(rv),
                      job_skill_coverage_pct=jobcov,candidate_skill_coverage_pct=x['candidate_skill_coverage_pct'],
                      jaccard_similarity=x['jaccard_similarity'],f1_skill_score_pct=f1,skill_gap_score_pct=round(100-jobcov,2),
                      eligible_not_evidenced_count=len(missing),policy_evidence_status='observed_partial',
                      evidence_note='Skill gap score = 100 - observed job coverage; not proof of confirmed missing skill')
            for classification,uset in [('matched',match),('not_evidenced',missing),('requires_verification',rv)]:
                for uri in sorted(uset):
                    details.append({'resume_id':rid,'job_id':jid,'rank':int(row.rank),'conceptUri':uri,
                          'esco_preferred_label':labels[uri]['preferredLabel'],'skill_evidence_status':classification,
                          'operational_skill_policy':'accepted_native' if classification=='matched' else
                              ('excluded_unverified_from_course' if classification=='requires_verification' else 'potential_not_evidenced'),
                          'eligible_for_course_priority':classification=='not_evidenced'})
                    if classification=='requires_verification':requires[(rid,uri)].append((jid,int(row.rank)))
        if jstatus!='unknown' and int(row.job_skill_count)!=len(jskills):
            discrep.append({'resume_id':rid,'job_id':jid,'rank':row.rank,'layans_original_job_skill_count':row.job_skill_count,
                   'task2_accepted_job_skill_count':len(jskills),
                   'interpretation':'Task2 excludes general Digital Competence Area relations; V2 scores/ranks preserved'})
        all_pair.append(item)
    pairs=pd.DataFrame(all_pair)
    evidence=pd.DataFrame(details)
    if len(pairs)!=12355 or int(pairs.policy_evidence_status.eq('unknown_job_skill_evidence').sum())!=int(original.skill_evidence_status.eq('unknown').sum()):
        raise AssertionError('Wrong pair count or unknown evidence distribution')
    if any(int(d['layans_original_job_skill_count']) != int(j.loc[j.job_id.eq(d['job_id']),'raw_relation_count'].iloc[0]) or int(d['layans_original_job_skill_count'])-d['task2_accepted_job_skill_count'] != int(j.loc[j.job_id.eq(d['job_id']),'excluded_relation_count'].iloc[0]) for d in discrep): raise AssertionError('Unexpected job count discrepancy outside accepted reference exclusion counts')
    if evidence.loc[evidence.skill_evidence_status.eq('requires_verification'),'eligible_for_course_priority'].any():
        raise AssertionError('Disputed skills cannot be eligible for courses')
    if set(evidence.skill_evidence_status)!={'matched','not_evidenced','requires_verification'}:raise AssertionError('Unexpected evidence partitions')
    derived=pairs.rename(columns={c:'downstream_'+c for c in pairs.columns if c in original_cols and c not in {'resume_id','job_id','rank'}})
    merged=original.merge(derived.assign(rank=derived['rank'].astype(str)),on=['resume_id','job_id','rank'],validate='one_to_one',sort=False)
    merged=merged.reindex(columns=original_cols+[col for col in merged.columns if col not in original_cols])
    if not merged[original_cols].reset_index(drop=True).equals(original.reset_index(drop=True)) or sha(source)!=original_sha:
        raise AssertionError('Layan operational Top5 fields or original CSV modified')
    review_rows=[]
    for row in audit.itertuples(index=False):
        rid,u=row.resume_id,row.esco_skill_uri; seen=requires.get((rid,u),[])
        review_rows.append(dict(resume_id=rid,conceptUri=u,operational_decision='excluded_unverified',
             verification_status='requires_verification',valid_esco_uri=u in refs,required_in_operational_top5=len(seen)>0,
             top5_jobs_requiring_uri_count=len(seen),top5_job_ids=' | '.join(j for j,rk in seen),
             top5_ranks=' | '.join(str(rk) for j,rk in seen),course_eligibility='excluded_pending_independent_verification'))
    review=pd.DataFrame(review_rows)
    if evidence.loc[evidence.skill_evidence_status.eq('requires_verification'),['resume_id','job_id']].drop_duplicates().shape[0] < 1:
        raise AssertionError('Review registry did not preserve affected pairs')
    missing=evidence[evidence.skill_evidence_status.eq('not_evidenced')].copy()
    missing['esco_skill']=missing.esco_preferred_label
    missing['skill_type']=missing.conceptUri.map(lambda u:labels[u]['skillType'])
    missing['reuse_level']=missing.conceptUri.map(lambda u:labels[u]['reuseLevel'])
    missing=missing.merge(pairs[['resume_id','job_id','rank','job_skill_coverage_pct','f1_skill_score_pct']],on=['resume_id','job_id','rank'],validate='many_to_one')
    priority=(missing.groupby(['resume_id','conceptUri','esco_skill','skill_type','reuse_level'],dropna=False,as_index=False)
             .agg(recommended_jobs_requiring_skill=('job_id','nunique'),best_recommendation_rank=('rank','min'),
                  average_recommendation_rank=('rank','mean'),average_job_coverage_score=('job_skill_coverage_pct','mean'),
                  average_f1_skill_score=('f1_skill_score_pct','mean')))
    for col in ['average_recommendation_rank','average_job_coverage_score','average_f1_skill_score']:
        priority[col]=priority[col].round(2)
    priority=priority.sort_values(['resume_id','recommended_jobs_requiring_skill','best_recommendation_rank','average_recommendation_rank','esco_skill'],
        ascending=[True,False,True,True,True],kind='stable').reset_index(drop=True)
    priority['skill_priority_rank']=priority.groupby('resume_id').cumcount()+1
    if priority.duplicated(['resume_id','conceptUri']).any():raise AssertionError('Duplicate priorities')
    if any((x.resume_id,x.conceptUri) in disputed for x in priority.itertuples(index=False)):
        raise AssertionError('Excluded URI leaked into priorities')
    mapping=pd.read_csv(T5/'Input_References/esco_course_mapping_approved.csv',low_memory=False)
    catalog=pd.read_csv(T3/'V2_Top5_Input_References/course_catalog_prepared_VERIFIED_SOURCE.csv',
                usecols=['course_id','course_url','course_data_quality_score'],dtype={'course_id':'string','course_url':'string'})
    courses=recommend_courses_for_missing_skills(priority,mapping,score_snapshot=catalog)
    explanations=courses.skill_explanations
    if any((x.resume_id,x.conceptUri) in disputed for x in explanations.itertuples(index=False)):
        raise AssertionError('Excluded URI leaked into recommended course')
    linked=explanations.merge(missing[['resume_id','job_id','rank','conceptUri']],on=['resume_id','conceptUri'],how='left',validate='many_to_many')
    if linked.job_id.isna().any():raise AssertionError('Recommended course lacks operational job lineage')
    if set(linked[['resume_id','job_id']].itertuples(index=False,name=None)) - set(original[['resume_id','job_id']].itertuples(index=False,name=None)):
        raise AssertionError('Course trace references non-recommended job')
    unapproved=courses.excluded_mapping_audit
    uncovered=courses.skill_coverage[courses.skill_coverage.evidence_status.ne('ConfirmedCourseAvailable')].copy()
    out_paths={
      'operational_top5_skill_gap.csv':merged,
      'operational_top5_pair_skill_gap_summary.csv':pairs,
      'operational_top5_skill_evidence_details.csv':evidence,
      'operational_top5_missing_skill_priorities.csv':priority,
      'operational_option_b_411_exclusion_audit_enriched.csv':review,
      'operational_top5_requires_verification_pair_skills.csv':evidence[evidence.skill_evidence_status.eq('requires_verification')],
      'operational_v2_vs_task2_job_skill_count_differences.csv':pd.DataFrame(discrep),
    }
    for name,df in out_paths.items():put(df,O/name)
    course_outputs={
       'operational_top5_course_recommendations.csv':courses.courses,
       'operational_top5_course_skill_explanations.csv':explanations,
       'operational_top5_course_coverage.csv':courses.skill_coverage,
       'operational_top5_course_to_job_traceability.csv':linked,
       'operational_top5_unapproved_mapping_exclusions.csv':unapproved,
       'operational_top5_missing_skills_without_approved_courses.csv':uncovered,
    }
    for name,df in course_outputs.items():put(df,C/name)
    known=int(pairs.policy_evidence_status.eq('observed_partial').sum())
    summary={'release':'OPERATIONAL_V1_2_TEAM_APPROVED','member_component_status':'GENERATED_PENDING_INDEPENDENT_QA',
      'source_top5_file_sha256':original_sha,'source_operational_resume_file_sha256':sha(I/'resume_profiles_v1_2.csv'),
      'source_411_audit_file_sha256':sha(I/'ESCO_411_Option_B_Exclusion_Audit.csv'),
      'source_job_profiles_task2_sha256':sha(T2/'Final_Outputs/Job_Skills/job_esco_skill_profiles.csv'),
      'top5_pairs':len(original),'top5_resumes':original.resume_id.nunique(),
      'candidate_native_links':sum(map(len,native_set.values())), 'candidate_native_profiles':len(native_set),
      'disputed_excluded_unverified_links':len(disputed),'disputed_resumes':audit.resume_id.nunique(),
      'evaluated_pairs':known,'unknown_job_skill_evidence_pairs':len(pairs)-known,
      'pairs_requiring_verification':evidence[evidence.skill_evidence_status.eq('requires_verification')][['resume_id','job_id']].drop_duplicates().shape[0],
      'requires_verification_pair_skill_rows':len(evidence[evidence.skill_evidence_status.eq('requires_verification')]),
      'priority_skills':len(priority),'course_recommendations':len(courses.courses),
      'resumes_with_courses':courses.courses.resume_id.nunique(),'course_to_job_traces':len(linked),
      'layans_original_job_skill_count_different_from_task2_accepted_pairs':len(discrep),
      'source_ranking_untouched':True,'original_frozen_top5_untouched':True,'human_semantic_ground_truth':False,
      'limitations': ['Task2 accepted job ESCO skills may differ from Layan ranking evidence on the reported discrepancy pairs; V2 ranking was not modified',
       '411 excluded_unverified skills are not confirmed missing or confirmed incorrect; affected requirements flagged requires_verification',
       'Observed gap scores and not-evidenced status are not proof of absent candidate capabilities',
       'Source-approved ESCO–Course mapping is not independent course relevance validation',
       'Member-component QA is separate from Sereen final End-to-End Integration']}
    (O/'operational_option_b_run_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if not isinstance(v,list)},indent=2))

if __name__=='__main__':main()
