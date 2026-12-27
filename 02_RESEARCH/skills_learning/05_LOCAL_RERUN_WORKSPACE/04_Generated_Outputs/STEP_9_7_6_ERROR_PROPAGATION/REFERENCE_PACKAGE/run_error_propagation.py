"""Fixed-pair sensitivity, not a correction of official outputs. Run with --inputs directory."""
import argparse, hashlib, io, json, pathlib, zipfile, tempfile, sys, importlib.util
import pandas as pd
from collections import defaultdict
def sha(x): return hashlib.sha256(x).hexdigest()
def zr(z,s):
    n=[n for n in z.namelist() if n.replace('\\','/').endswith(s)]
    assert len(n)==1,(s,n)
    return z.read(n[0])
def read(x): return pd.read_csv(io.BytesIO(x),dtype=str,keep_default_na=False)
def table(z,s): return read(zr(z,s))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--inputs',required=True,type=pathlib.Path);parser.add_argument('--output',required=True,type=pathlib.Path);args=parser.parse_args()
    root=args.inputs; out=args.output;out.mkdir(parents=True,exist_ok=True)
    checks=[]
    def check(name,v):
        checks.append({'check':name,'status':'PASS' if v else 'FAIL'})
        assert v,name
    def save(d,n): d.to_csv(out/n,index=False,encoding='utf-8-sig')
    names=['21_RQ2_SKILLS_FOR_SALMA_ERROR_PROPAGATION.zip','Salma_AUD02_v1_2_Operational_Results_PRELIMINARY.zip','16_v1_2_FOR_TEAM(2).zip','Task5_Course_Recommendations.zip','clean_skills(1).csv','course_catalog_prepared_VERIFIED_SOURCE.csv','NEXORA_v1_2_TEAM_OUTPUTS(3).zip']
    def file(n): return (root/n).read_bytes()
    sources={n:sha(file(n)) for n in names}
    z,b,m,t,l=[zipfile.ZipFile(root/n) for n in [names[0],names[1],names[2],names[3],names[6]]]
    manifest=table(z,'SHA256_MANIFEST.csv')
    check('Maymona 24 listed file hashes',len(manifest)==24 and all(sha(z.read(r.file))==r.sha256 for r in manifest.itertuples()))
    manifest=table(b,'DELIVERED_FILES_SHA256.csv')
    check('Salma 50 listed file hashes and sizes',len(manifest)==50 and all(sha(b.read(r.path))==r.sha256 and len(b.read(r.path))==int(r.size_bytes) for r in manifest.itertuples()))
    im=table(b,'input_source_manifest.csv').set_index('source').sha256.to_dict()
    nb=zr(m,'DATA_v1_2/resume_esco_skill_profiles.csv')
    mb=zr(t,'/esco_course_mapping_approved.csv')
    for name,content in [(names[2]+'::DATA_v1_2/resume_esco_skill_profiles.csv',nb),(names[3]+'::esco_course_mapping_approved.csv',mb),(names[4],file(names[4])),(names[5],file(names[5])),(names[6]+'::direct_recommendations.csv',zr(l,'direct_recommendations.csv'))]:
        check('Original input hash: '+name,sha(content)==im[name])
    a=table(z,'RQ2_SKILL_ITEMS_TP_FP_FN_WITH_URIS.csv')
    ref=table(z,'PRIMARY_ANNOTATED_REFERENCE_120_FORMAT_CORRECTED.csv')
    ids=set(ref.loc[ref.status_skills.eq('PRESENT'),'resume_id'])
    check('Reference scope 120, 90 judged and 30 excluded',len(ref)==120 and len(ids)==90 and ref.status_skills.eq('AMBIGUOUS').sum()==30)
    check('Reference outcome totals',a.outcome.value_counts().to_dict()=={'FP':879,'NOT_JUDGED':441,'TP':299,'FN':18})
    check('Item keys unique',not a.duplicated(['resume_id','esco_uri']).any())
    n=read(nb); native=defaultdict(set)
    for r in n.itertuples():native[r.resume_id].add(r.final_concept_uri)
    ps=set(zip(a.loc[a.in_system.eq('1'),'resume_id'],a.loc[a.in_system.eq('1'),'esco_uri']))
    check('Native prediction URI identity for all 120 sample IDs',ps=={(i,u) for i in ref.resume_id for u in native[i]})
    check('Native links 32099 unique',len(n)==32099 and sum(map(len,native.values()))==32099)
    fp=a[a.outcome.eq('FP')].copy();fp['bucket']=fp.fp_indicator_bucket.str[0]
    check('FP buckets',fp.bucket.value_counts().to_dict()=={'D':488,'B':218,'C':127,'A':46})
    check('FP scope judged only',set(fp.resume_id)<=ids)
    p=table(b,'operational_top5_pair_skill_gap_summary.csv')
    e=table(b,'operational_top5_skill_evidence_details.csv')
    pr=table(b,'operational_top5_missing_skill_priorities.csv')
    c=table(b,'operational_top5_course_recommendations.csv')
    ex=table(b,'operational_top5_course_skill_explanations.csv')
    tr=table(b,'operational_top5_course_to_job_traceability.csv')
    co=table(b,'operational_top5_course_coverage.csv')
    direct=table(l,'direct_recommendations.csv')
    keys=['resume_id','job_id','rank']
    check('Official pair/rank identity',len(p)==12355 and not p.duplicated(keys).any() and set(map(tuple,p[keys].values))==set(map(tuple,direct[keys].values)))
    check('Official evidence totals',e.skill_evidence_status.value_counts().to_dict()=={'not_evidenced':72308,'matched':17476,'requires_verification':41})
    p=p[p.resume_id.isin(ids)].copy();e=e[e.resume_id.isin(ids)].copy()
    pr=pr[pr.resume_id.isin(ids)].copy();c=c[c.resume_id.isin(ids)].copy();ex=ex[ex.resume_id.isin(ids)].copy();tr=tr[tr.resume_id.isin(ids)].copy();co=co[co.resume_id.isin(ids)].copy()
    known=p.policy_evidence_status.eq('observed_partial')
    check('Unknown job evidence unchanged and no detail',set(map(tuple,e[keys].values))==set(map(tuple,p.loc[known,keys].values)))
    check('Baseline matched exactly native intersection',all((r.conceptUri in native[r.resume_id])==(r.skill_evidence_status=='matched') for r in e.itertuples()))
    check('Baseline candidate counts',all(int(r.candidate_esco_skill_count)==len(native[r.resume_id]) for r in p.itertuples()))
    meta=read(file(names[4])).set_index('conceptUri')
    mapping=pd.read_csv(io.BytesIO(mb),low_memory=False)
    catalog=pd.read_csv(io.BytesIO(file(names[5])),usecols=['course_id','course_url','course_data_quality_score'],dtype={'course_id':'string','course_url':'string'})
    with tempfile.TemporaryDirectory() as tmp:
        path=pathlib.Path(tmp)/'course_recommendation_component.py';path.write_bytes(zr(b,'/course_recommendation_component.py'))
        spec=importlib.util.spec_from_file_location('original_course',path);mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
        summary=[]
        basecounts=None
        for scenario,buckets in [('baseline',[]),('C_only',['C']),('C_plus_D',['C','D'])]:
            selected=fp[fp.bucket.isin(buckets)]
            removal=set(zip(selected.resume_id,selected.esco_uri))
            removed=defaultdict(set)
            for i,u in removal:removed[i].add(u)
            ee=e.copy()
            transition=ee.skill_evidence_status.eq('matched') & pd.Series([(i,u) in removal for i,u in zip(ee.resume_id,ee.conceptUri)],index=ee.index)
            ee.loc[transition,'skill_evidence_status']='not_evidenced'
            ee.loc[transition,'operational_skill_policy']='potential_not_evidenced'
            ee.loc[transition,'eligible_for_course_priority']='True'
            pp=p.copy()
            pp['candidate_esco_skill_count']=[len(native[i]-removed[i]) for i in pp.resume_id]
            group=ee.groupby(keys).skill_evidence_status.value_counts().unstack(fill_value=0)
            for col in ['matched','not_evidenced','requires_verification']:
                if col not in group:group[col]=0
            for idx,r in pp.iterrows():
                if r.policy_evidence_status!='observed_partial':continue
                g=group.loc[tuple(r[k] for k in keys)]
                j=int(float(r.job_accepted_esco_skill_count)); nc=int(r.candidate_esco_skill_count);match=int(g['matched'])
                assert int(g.sum())==j
                pp.loc[idx,['matched_skill_count','not_evidenced_skill_count','requires_verification_skill_count','eligible_not_evidenced_count']]=[match,int(g['not_evidenced']),int(g['requires_verification']),int(g['not_evidenced'])]
                cov=round(100*match/j,2)
                pp.loc[idx,['job_skill_coverage_pct','f1_skill_score_pct','skill_gap_score_pct']]=[cov,round(200*match/(nc+j),2),round(100-cov,2)]
                pp.loc[idx,'candidate_skill_coverage_pct']=round(100*match/nc,4) if nc else ''
                pp.loc[idx,'jaccard_similarity']=round(match/(nc+j-match),6)
            if scenario=='baseline':
                numeric=['matched_skill_count','not_evidenced_skill_count','requires_verification_skill_count','job_skill_coverage_pct','f1_skill_score_pct','candidate_skill_coverage_pct','jaccard_similarity']
                check('Baseline pair metrics reproduce',all(pd.to_numeric(pp[k],errors='coerce').fillna(-1).sub(pd.to_numeric(p[k],errors='coerce').fillna(-1)).abs().max()<1e-8 for k in numeric))
            miss=ee[ee.skill_evidence_status.eq('not_evidenced')].copy()
            miss['esco_skill']=miss.esco_preferred_label;miss['skill_type']=miss.conceptUri.map(meta.skillType);miss['reuse_level']=miss.conceptUri.map(meta.reuseLevel)
            miss['rank']=miss['rank'].astype(int)
            pp['rank']=pp['rank'].astype(int)
            for col in ['job_skill_coverage_pct','f1_skill_score_pct']:pp[col]=pd.to_numeric(pp[col],errors='coerce')
            miss=miss.merge(pp[keys+['job_skill_coverage_pct','f1_skill_score_pct']],on=keys,validate='many_to_one')
            priority=(miss.groupby(['resume_id','conceptUri','esco_skill','skill_type','reuse_level'],dropna=False,as_index=False).agg(recommended_jobs_requiring_skill=('job_id','nunique'),best_recommendation_rank=('rank','min'),average_recommendation_rank=('rank','mean'),average_job_coverage_score=('job_skill_coverage_pct','mean'),average_f1_skill_score=('f1_skill_score_pct','mean')))
            for col in ['average_recommendation_rank','average_job_coverage_score','average_f1_skill_score']:priority[col]=priority[col].round(2)
            priority=priority.sort_values(['resume_id','recommended_jobs_requiring_skill','best_recommendation_rank','average_recommendation_rank','esco_skill'],ascending=[True,False,True,True,True],kind='stable').reset_index(drop=True)
            priority['skill_priority_rank']=priority.groupby('resume_id').cumcount()+1
            res=mod.recommend_courses_for_missing_skills(priority,mapping,score_snapshot=catalog)
            trace=res.skill_explanations.merge(miss[['resume_id','job_id','rank','conceptUri']],on=['resume_id','conceptUri'],how='left',validate='many_to_many')
            def tuples(df,cols):return set(map(tuple,df[cols].astype(str).values))
            pk=['resume_id','conceptUri','skill_priority_rank'];ck=['resume_id','course_id','course_recommendation_rank'];ek=['resume_id','course_id','conceptUri','course_recommendation_rank'];tk=ek+['job_id','rank']
            if scenario=='baseline':
                for name,new,old,cols in [('priority',priority,pr,pk),('course',res.courses,c,ck),('explanation',res.skill_explanations,ex,ek),('trace',trace,tr,tk),('coverage',res.skill_coverage,co,pk+['evidence_status'])]:
                    check('Baseline '+name+' keys and ranks reproduce',len(new)==len(old) and tuples(new,cols)==tuples(old,cols))
            check(scenario+' fixed pairs and ranks',tuples(pp,keys)==tuples(p,keys))
            check(scenario+' removal subset of native and judged FP',removal<=ps and {i for i,u in removal}<=ids)
            check(scenario+' evidence accounting',len(ee)==len(e) and int(ee.skill_evidence_status.eq('matched').sum())==int(e.skill_evidence_status.eq('matched').sum())-int(transition.sum()) and int(ee.skill_evidence_status.eq('not_evidenced').sum())==int(e.skill_evidence_status.eq('not_evidenced').sum())+int(transition.sum()))
            check(scenario+' approved mapping only',tuples(res.skill_explanations,['course_id','conceptUri'])<=tuples(mod.prepare_approved_mapping(mapping,catalog)[0],['course_id','conceptUri']))
            check(scenario+' unknowns remain undefined',pp.loc[~known,'job_skill_coverage_pct'].isna().all())
            check(scenario+' verification preserved',tuples(ee[ee.skill_evidence_status.eq('requires_verification')],keys+['conceptUri'])==tuples(e[e.skill_evidence_status.eq('requires_verification')],keys+['conceptUri']))
            check(scenario+' only missing skills trigger courses',tuples(res.skill_explanations,['resume_id','conceptUri'])<=tuples(miss,['resume_id','conceptUri']))
            check(scenario+' course cap',res.courses.groupby('resume_id').size().max()<=10)
            check(scenario+' coverage cannot increase',(pp.loc[known,'job_skill_coverage_pct'].values<=pd.to_numeric(p.loc[known,'job_skill_coverage_pct']).values+1e-10).all())
            oldcourses=tuples(c,['resume_id','course_id']);newcourses=tuples(res.courses,['resume_id','course_id'])
            oldpriority=tuples(pr,['resume_id','conceptUri']);newpriority=tuples(priority,['resume_id','conceptUri'])
            old_rank=tuples(c,ck);new_rank=tuples(res.courses,ck)
            changedpairs=ee.loc[transition,keys].drop_duplicates()
            affected_new=tuples(ee[transition],['resume_id','conceptUri'])
            summary.append(dict(scenario=scenario,judged_resumes=len(ids),resumes_with_direct=p.resume_id.nunique(),direct_pairs=len(p),evaluable_pairs=int(known.sum()),unknown_pairs=int((~known).sum()),removed_resume_skill_links=len(removal),resumes_with_removals=selected.resume_id.nunique(),removed_links_overlapping_job_requirements=len(affected_new),matched_to_not_evidenced_rows=int(transition.sum()),affected_pairs=len(changedpairs),affected_resumes=changedpairs.resume_id.nunique(),matched=int(ee.skill_evidence_status.eq('matched').sum()),not_evidenced=int(ee.skill_evidence_status.eq('not_evidenced').sum()),requires_verification=int(ee.skill_evidence_status.eq('requires_verification').sum()),mean_pair_coverage_pct=pp.loc[known,'job_skill_coverage_pct'].mean(),micro_coverage_pct=100*ee.skill_evidence_status.eq('matched').mean(),priorities=len(priority),new_priorities=len(newpriority-oldpriority),covered_priorities=int(res.skill_coverage.evidence_status.eq('ConfirmedCourseAvailable').sum()),courses=len(res.courses),course_resumes=res.courses.resume_id.nunique(),courses_added=len(newcourses-oldcourses),courses_removed=len(oldcourses-newcourses),course_membership_changed_resumes=len({i for i,j in newcourses^oldcourses}),course_rank_or_membership_changed_resumes=len({i for i,j,r in new_rank^old_rank}),explanations=len(res.skill_explanations),traces=len(trace)))
            save(ee.loc[transition,keys+['conceptUri','esco_preferred_label','skill_evidence_status']],scenario+'_matched_transitions.csv')
            save(pp,scenario+'_pair_metrics.csv');save(priority,scenario+'_priorities.csv');save(res.courses,scenario+'_courses.csv');save(res.skill_explanations,scenario+'_explanations.csv');save(trace,scenario+'_trace.csv');save(res.skill_coverage,scenario+'_course_coverage.csv')
            save(selected[['resume_id','esco_uri','bucket']],scenario+'_removed_links.csv')
        check('Source archive bytes unchanged',all(sha(file(n))==h for n,h in sources.items()))
        save(pd.DataFrame(summary),'scenario_summary.csv')
        save(pd.DataFrame(checks),'qa.csv')
        save(pd.DataFrame([{'file':n,'sha256':h} for n,h in sources.items()]),'source_hashes.csv')
        print(pd.DataFrame(summary).to_string(index=False));print('QA',len(checks),'PASS')
if __name__=='__main__':main()
