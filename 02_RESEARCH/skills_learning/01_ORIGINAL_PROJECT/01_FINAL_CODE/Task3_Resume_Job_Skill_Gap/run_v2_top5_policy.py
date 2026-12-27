#!/usr/bin/env python3
"""Reproduce the Sereen-proposed Task3 accepted-only Top5 skill-gap and Task5 courses.

Immutable V2 recommendation order/scores. 411 V2-only resume–skill observations are
requires_verification only if requested by one of the user's frozen Top-5 jobs;
never included as matched, ordinary not_evidenced, or course input. Per-resume
course ranking uses the pre-existing official Task5 generic adapter with the
original legacy Task3 Section-12 priority ordering. NO human ground truth.
"""
from __future__ import annotations
import csv, json, hashlib, sys, importlib, shutil
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = next((p for p in Path(__file__).resolve().parents if p.name == 'FINAL_MEMBER_PACKAGE'),None)
if ROOT is None: raise RuntimeError('Run from FINAL_MEMBER_PACKAGE')
D = ROOT/'02_FINAL_DATA'
T3 = D/'Task3_Resume_Job_Skill_Gap'
T2 = D/'Task2_Job_Enrichment'
T5 = D/'Task5_Course_Recommendations'
INPUT = T3/'V2_Top5_Input_References'
GAP = T3/'V2_Top5_Policy_Outputs'
COURSE = T5/'V2_Top5_Policy_Outputs'
GAP.mkdir(parents=True,exist_ok=True);COURSE.mkdir(parents=True,exist_ok=True)

sys.path.insert(0,str(ROOT/'01_FINAL_CODE/Task3_Resume_Job_Skill_Gap'))
sys.path.insert(0,str(ROOT/'01_FINAL_CODE/Task5_Course_Recommendations'))
from generic_skill_gap import calculate_skill_gap,load_esco_reference
from course_recommendation_component import recommend_courses_for_missing_skills


def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def save(df,path):
    df.to_csv(path,index=False,encoding='utf-8-sig')


def main():
    top5_path=INPUT/'direct_recommendations_LAYAN_FROZEN.csv'
    v2_path=INPUT/'resume_profiles_final_V2_READONLY.csv'
    orig=pd.read_csv(top5_path,dtype=str,low_memory=False)
    if len(orig)!=12355 or orig.duplicated(['resume_id','job_id']).any() or orig.duplicated(['resume_id','rank']).any():
        raise AssertionError('Frozen Top-5 pair/rank audit failed')
    if not orig['rank'].astype(int).between(1,5).all():raise AssertionError('Invalid V2 rank')
    original_cols=orig.columns.tolist()
    original_sha=digest(top5_path)
    old_rank_fingerprint=hashlib.sha256(orig[['resume_id','job_id','rank','recommendation_score']].to_csv(index=False).encode()).hexdigest()

    refs=load_esco_reference(T3/'Input_References/clean_skills.csv')
    ref=pd.read_csv(T3/'Input_References/clean_skills.csv',dtype=str,low_memory=False)
    refmap=ref.set_index('conceptUri')[['preferredLabel','skillType','reuseLevel']].to_dict('index')
    t3=pd.read_csv(T3/'Input_References/resume_esco_skill_profiles.csv',dtype=str,low_memory=False)
    accepted={str(rid):set(g.final_concept_uri.dropna()) for rid,g in t3.groupby('resume_id')}
    if not all(u in refs for ss in accepted.values() for u in ss):raise AssertionError('Invalid ESCO resume URI')
    v2=pd.read_csv(v2_path,dtype=str,low_memory=False)
    if not {'resume_id','esco_skill_uris'}.issubset(v2.columns):raise AssertionError('V2 profiles missing expected URI columns')
    v2sets={row.resume_id:set(json.loads(row.esco_skill_uris)) for row in v2.itertuples(index=False)}
    if not all(isinstance(ss,set) and all(u in refs for u in ss) for ss in v2sets.values()):raise AssertionError('V2 ESCO URI not in reference')
    if set(orig.resume_id)-set(accepted):raise AssertionError('Missing Task3 Resume ID from Top5')
    if set(orig.resume_id)-set(v2sets):raise AssertionError('Missing native V2 profile')
    disputes={rid:v2sets[rid]-accepted[rid] for rid in set(v2sets)&set(accepted) if v2sets[rid]!=accepted[rid]}
    reverse={rid:accepted[rid]-v2sets[rid] for rid in disputes}
    if any(reverse.values()):raise AssertionError('Unexpected Task3-only URI differences; policy revision required')
    disputed_count=sum(map(len,disputes.values()))
    if disputed_count!=411:raise AssertionError(f'Expected 411 V2-only records, found {disputed_count}; stop for source review')

    job=pd.read_csv(T2/'Final_Outputs/Job_Skills/job_esco_skill_profiles.csv',dtype=str,low_memory=False)
    jobs={row.job_id:(set(json.loads(row.accepted_esco_skill_uris)),row.skill_evidence_status) for row in job.itertuples(index=False)}
    if set(orig.job_id)-set(jobs):raise AssertionError('Missing Task2 job profiles')
    top5_job_ids = set(orig.job_id)
    if not all(u in refs for jid,(ss,status) in jobs.items() if jid in top5_job_ids for u in ss):
        raise AssertionError('Invalid Task2 ESCO URI')

    detail=[]; summaries=[]; required_review=defaultdict(list)
    disputed_rows=[]
    for rid in sorted(disputes):
        for uri in sorted(disputes[rid]):
            disputed_rows.append({'resume_id':rid,'conceptUri':uri,'v2_has_uri':True,'task3_accepted_has_uri':False,
                                  'policy_status':'requires_verification','valid_esco_uri':True,
                                  'candidate_ownership_not_confirmed':True})
    for row in orig.itertuples(index=False):
        rid,jid=str(row.resume_id),str(row.job_id)
        rs=accepted[rid];js,job_status=jobs[jid]
        if (str(row.skill_evidence_status)=='unknown') != (job_status=='unknown'):
            raise AssertionError(f'Unknown Evidence disagreement for {rid}/{jid}')
        if job_status=='unknown':
            if js:raise AssertionError('Unknown job with accepted skill URIs')
            o=calculate_skill_gap(rid,jid,sorted(rs),None,resume_evidence_status='partial',job_evidence_status='unknown',valid_uris=refs)
            summ={'resume_id':rid,'job_id':jid,'rank':int(row.rank),'task3_resume_skill_count':len(rs),
                  'task2_job_skill_count':None,'task3_matched_skill_count':None,'requires_verification_skill_count':0,
                  'ordinary_not_evidenced_skill_count':None,'job_skill_coverage_pct':None,
                  'candidate_skill_coverage_pct':None,'jaccard_similarity':None,'observed_f1_skill_pct':None,
                  'policy_evaluation_status':'unknown_job_skill_evidence',
                  'evidence_interpretation':'Unknown job evidence; no gap inferred'}
        else:
            if not js:raise AssertionError('Job accepted status with no job ESCO skill URIs')
            o=calculate_skill_gap(rid,jid,sorted(rs),sorted(js),resume_evidence_status='partial',job_evidence_status='partial',valid_uris=refs)
            matched=rs&js
            rv=(js-rs)&disputes.get(rid,set())
            ne=js-rs-rv
            if len(matched)+len(ne)+len(rv)!=len(js):raise AssertionError('Incorrect skill partition')
            cov=round(100*len(matched)/len(js),2)
            f1=round(200*len(matched)/(len(rs)+len(js)),2) if (len(rs)+len(js)) else None
            summ={'resume_id':rid,'job_id':jid,'rank':int(row.rank),'task3_resume_skill_count':len(rs),
                  'task2_job_skill_count':len(js),'task3_matched_skill_count':len(matched),
                  'requires_verification_skill_count':len(rv),'ordinary_not_evidenced_skill_count':len(ne),
                  'job_skill_coverage_pct':cov,'candidate_skill_coverage_pct':o['candidate_skill_coverage_pct'],
                  'jaccard_similarity':o['jaccard_similarity'],'observed_f1_skill_pct':f1,
                  'policy_evaluation_status':'evaluated_observed_partial',
                  'evidence_interpretation':'Observed URI overlap only; absent evidence does not prove skill absent'}
            for status,uris in [('matched',matched),('not_evidenced',ne),('requires_verification',rv)]:
                for u in sorted(uris):
                    detail.append({'resume_id':rid,'job_id':jid,'rank':int(row.rank),'conceptUri':u,
                        'skill_status':status,'job_skill_coverage_pct':cov,'observed_f1_skill_pct':f1,
                        'eligible_for_course_priority': status=='not_evidenced',
                        'evidence_note':('V2-only resume-skill URI not accepted in Task3; needs independent verification' if status=='requires_verification' else 'Observed ESCO URI set comparison')})
                    if status=='requires_verification':required_review[(rid,u)].append({'job_id':jid,'rank':int(row.rank)})
        summaries.append(summ)
    pairs=pd.DataFrame(summaries)
    details=pd.DataFrame(detail)
    assert len(pairs)==len(orig)==12355
    assert len(pairs[pairs.policy_evaluation_status=='unknown_job_skill_evidence'])==355
    assert not details.loc[details.skill_status=='requires_verification','eligible_for_course_priority'].any()
    assert set(details.skill_status)=={'matched','not_evidenced','requires_verification'}
    merged=orig.merge(pairs.assign(rank=pairs['rank'].astype(str)),on=['resume_id','job_id','rank'],validate='one_to_one',sort=False)
    merged=merged.reindex(columns=original_cols+[c for c in merged.columns if c not in original_cols])
    if not merged[original_cols].reset_index(drop=True).equals(orig.reset_index(drop=True)):
        raise AssertionError('Frozen Recommendation V2 columns changed')
    if digest(top5_path)!=original_sha:
        raise AssertionError('Frozen V2 bytes changed')

    reviews=[]
    for x in disputed_rows:
        key=x['resume_id'],x['conceptUri']
        job_refs=required_review.get(key,[])
        reviews.append({**x,'top5_jobs_requiring_uri_count':len(job_refs),
                        'top5_job_ids_requiring_uri':' | '.join(x['job_id'] for x in job_refs),
                        'top5_ranks_requiring_uri':' | '.join(str(x['rank']) for x in job_refs),
                        'course_status':'not_eligible_pending_verification'})
    reviews=pd.DataFrame(reviews)
    review_details=details[details.skill_status=='requires_verification'].copy()
    assert len(review_details)>0 and review_details[['resume_id','job_id']].drop_duplicates().shape[0]==54
    # No not_evidenced row may refer to a disputed (resume_id,URI) key.
    disputed_keys=set((r['resume_id'],r['conceptUri']) for r in disputed_rows)
    assert not any((r.resume_id,r.conceptUri) in disputed_keys for r in details[details.skill_status=='not_evidenced'].itertuples(index=False))
    missing=details[details.skill_status=='not_evidenced'].copy()
    for col in ['esco_skill','skill_type','reuse_level']:
        src={'esco_skill':'preferredLabel','skill_type':'skillType','reuse_level':'reuseLevel'}[col]
        missing[col]=missing.conceptUri.map(lambda u:refmap[u][src])
    missing['recommendation_rank']=missing['rank']
    missing['job_coverage_score']=missing['job_skill_coverage_pct']
    missing['f1_skill_score']=missing['observed_f1_skill_pct']
    priority=(missing.groupby(['resume_id','conceptUri','esco_skill','skill_type','reuse_level'],dropna=False,as_index=False)
         .agg(recommended_jobs_requiring_skill=('job_id','nunique'),best_recommendation_rank=('recommendation_rank','min'),
              average_recommendation_rank=('recommendation_rank','mean'),average_job_coverage_score=('job_coverage_score','mean'),
              average_f1_skill_score=('f1_skill_score','mean')))
    for c in ['average_recommendation_rank','average_job_coverage_score','average_f1_skill_score']:
        priority[c]=priority[c].round(2)
    priority=priority.sort_values(['resume_id','recommended_jobs_requiring_skill','best_recommendation_rank',
         'average_recommendation_rank','esco_skill'],ascending=[True,False,True,True,True],kind='stable').reset_index(drop=True)
    priority['skill_priority_rank']=priority.groupby('resume_id').cumcount()+1
    assert not priority.duplicated(['resume_id','conceptUri']).any()
    assert not any((r.resume_id,r.conceptUri) in disputed_keys for r in priority.itertuples(index=False))
    assert set(missing[['resume_id','conceptUri']].itertuples(index=False,name=None))==set(priority[['resume_id','conceptUri']].itertuples(index=False,name=None))

    # Course adapter: use existing APPROVED mapping/ranking rules; original mapping never edited.
    mapping=pd.read_csv(T5/'Input_References/esco_course_mapping_approved.csv',low_memory=False)
    catalog=pd.read_csv(INPUT/'course_catalog_prepared_VERIFIED_SOURCE.csv',usecols=['course_id','course_url','course_data_quality_score'],dtype={'course_id':'string','course_url':'string'})
    needed=mapping.copy();needed['course_data_quality_score']=pd.to_numeric(needed['course_data_quality_score'],errors='coerce')
    null_ids=needed[needed.course_data_quality_score.isna()][['course_id','course_url']].drop_duplicates()
    compare=null_ids.merge(catalog,on=['course_id','course_url'],how='left',validate='one_to_one')
    if len(compare)!=5 or compare.course_data_quality_score.isna().any():
        raise AssertionError('Course catalog cannot validate all five missing course-quality scores')
    old_snapshot=pd.read_csv(T5/'Input_References/frozen_course_quality_score_snapshot.csv',dtype={'course_id':'string','course_url':'string'})
    validate=compare.merge(old_snapshot,on=['course_id','course_url'],suffixes=('_catalog','_legacy'),validate='one_to_one')
    if len(validate)!=5 or not (pd.to_numeric(validate.course_data_quality_score_catalog)==pd.to_numeric(validate.course_data_quality_score_legacy)).all():
        raise AssertionError('Five historical course quality values are not equal to actual catalog')
    results=recommend_courses_for_missing_skills(priority,mapping,score_snapshot=catalog)
    if not results.courses.empty:
        assert not results.courses.duplicated(['resume_id','course_id']).any()
        assert set(results.skill_explanations[['resume_id','conceptUri']].itertuples(index=False,name=None)).isdisjoint(disputed_keys)
        assert set(results.skill_explanations[['resume_id','conceptUri']].itertuples(index=False,name=None))<=set(priority[['resume_id','conceptUri']].itertuples(index=False,name=None))
        assert results.courses.course_recommendation_rank.max()<=10
    # Trace each recommended course back to actual frozen Top-5 jobs needing its eligible (not-evidenced) ESCO URI.
    linked=results.skill_explanations.merge(missing[['resume_id','job_id','rank','conceptUri']],on=['resume_id','conceptUri'],how='left',validate='many_to_many')
    if linked.job_id.isna().any():raise AssertionError('Course explanation without source V2 Top-5 pair')
    assert set(linked[['resume_id','job_id']].itertuples(index=False,name=None))<=set(orig[['resume_id','job_id']].itertuples(index=False,name=None))

    save(merged,GAP/'top5_frozen_pairs_with_accepted_policy_skill_gap.csv')
    save(pairs,GAP/'top5_pair_skill_gap_summary.csv')
    save(details,GAP/'top5_pair_skill_evidence_details.csv')
    save(priority,GAP/'top5_resume_not_evidenced_skill_priorities.csv')
    save(reviews,GAP/'411_requires_verification_register.csv')
    save(review_details,GAP/'top5_requires_verification_pair_skills.csv')
    save(validate,GAP/'five_course_quality_scores_catalog_vs_historical.csv')
    save(results.courses,COURSE/'top5_resume_course_recommendations.csv')
    save(results.skill_explanations,COURSE/'top5_resume_course_skill_explanations.csv')
    save(results.skill_coverage,COURSE/'top5_resume_course_coverage.csv')
    save(results.excluded_mapping_audit,COURSE/'unapproved_mapping_exclusions.csv')
    save(linked,COURSE/'top5_course_to_frozen_pair_traceability.csv')
    meta={
      'status':'QA_GENERATED_AWAITING_SEREEN_FINAL_SIGNOFF',
      'policy':'Task3 accepted resume skills; V2-only required skills flagged requires_verification and excluded from course ranking until review',
      'course_aggregation':'Existing Task5 generic adapter: per-resume, maximum 5 prioritized covered skills, 3 courses per skill, 10 unique courses per resume; pair traces provided',
      'frozen_top5_sha256':original_sha,'frozen_ranking_fingerprint':old_rank_fingerprint,
      'top5_pairs':len(merged),'top5_resumes':orig.resume_id.nunique(),
      'v2_only_disputed_records':len(reviews),'v2_only_disputed_resume_ids':reviews.resume_id.nunique(),
      'pairs_requiring_verification':review_details[['resume_id','job_id']].drop_duplicates().shape[0],
      'requires_verification_pair_skill_rows':len(review_details),
      'known_evidence_pairs':len(pairs)-int(pairs.policy_evaluation_status.eq('unknown_job_skill_evidence').sum()),
      'unknown_job_evidence_pairs':int(pairs.policy_evaluation_status.eq('unknown_job_skill_evidence').sum()),
      'observed_matched_pair_skill_rows':int(details.skill_status.eq('matched').sum()),
      'ordinary_not_evidenced_pair_skill_rows':len(missing),
      'unique_resume_not_evidenced_skill_priorities':len(priority),
      'ranked_course_rows':len(results.courses),'ranked_course_resumes':results.courses.resume_id.nunique(),
      'course_pair_skill_trace_rows':len(linked),'course_quality_catalog_values_confirmed':len(validate),
      'frozen_recommendations_modified':False,'scientific_semantic_ground_truth':False,
      'limitations':['Technical URI overlap only; not scientific semantic correctness',
       'V2-only observations require verification and are not classified as absence or proof of candidate skills',
       'Course ranking uses source-approved mapping metadata; no independent course-outcome evaluation',
       'This is member-component Top-5 alignment, not full team End-to-End Integration']
    }
    (GAP/'top5_policy_run_summary.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in meta.items() if not isinstance(v,list)},indent=2,ensure_ascii=False))

if __name__=='__main__':main()
