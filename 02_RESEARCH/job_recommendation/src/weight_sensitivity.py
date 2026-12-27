"""AUD-07: fixed 40-resume alpha/k grid; shared retrieval and proxy rubric."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from .data_loader import load_runtime, sha256
from .ranking_evaluation import prepare, evaluate, SAMPLE_HASH
from .hybrid_scoring import score_candidates

ALPHAS=(0.,.3,.5,.7,.9,1.)
KS=(1,3,5)
GRID={f'alpha={a:.1f}|k={k}':(a,k) for a in ALPHAS for k in KS}
BASE='alpha=0.7|k=3'
KEYS=['resume_id','job_id','rank']

def compute(jobs,resumes,ids,cfg):
    selected=resumes[resumes.resume_id.isin(ids)].copy()
    assert len(ids)==len(set(ids))==len(selected)==40
    assert selected.usable_for_matching_final.astype(str).str.lower().isin(['true','1','yes']).all()
    ret,jsets,rsets=prepare(jobs,selected,cfg)
    rows=[]; status=[]
    for _,r in selected.iterrows():
        rid=r.resume_id; text,source,sim=ret.select_query(r)
        pool=ret.candidates(sim,True) if sim is not None else []
        status.append(dict(resume_id=rid,query_source=source,query_used=text,candidate_count=len(pool)))
        for method,(alpha,k) in GRID.items():
            settings=dict(cfg,title_weight=alpha,esco_weight=round(1-alpha,12),skill_smoothing_constant=k)
            for item in score_candidates(r,rsets[rid],jsets,ret,pool,sim,text,source,settings):
                rows.append(dict(experiment=method,alpha=alpha,k=k,**item))
    rank=pd.DataFrame(rows).rename(columns={'recommendation_score':'experiment_score'})
    status=pd.DataFrame(status)
    rt=dict(zip(selected.resume_id,selected.professional_title)); jt=dict(zip(jobs.job_id,jobs.title_normalized)); js=dict(zip(jobs.job_id,jsets))
    _,labels,metrics=evaluate(rank,ids,list(GRID),rt,jt,rsets,js,'sensitivity')
    summary=metrics.groupby(['experiment','scenario']).agg(evaluated_resumes=('resume_id','size'),mean_p_at_5=('proxy_p_at_5','mean'),mean_ndcg_at_5=('proxy_ndcg_at_5','mean'),mean_mrr_at_5=('proxy_mrr_at_5','mean'),mean_resume_skill_coverage=('mean_skill_coverage','mean'),resumes_with_observed_skill_coverage=('mean_skill_coverage','count'),mean_recommendation_count=('recommendation_count','mean'),observed_skill_pairs=('skill_coverage_observed','sum')).reset_index()
    summary['alpha']=summary.experiment.map(lambda m:GRID[m][0]);summary['k']=summary.experiment.map(lambda m:GRID[m][1]);summary['esco_weight']=1-summary.alpha
    summary=summary.sort_values(['scenario','alpha','k']).reset_index(drop=True)
    return rank,status,labels,metrics,summary

def validate(rank,status,labels,metrics,summary,ids,cfg,direct,previous_labels):
    checks=[]
    def ck(name,ok):checks.append(dict(check=name,status='PASS' if bool(ok) else 'FAIL'))
    ck('18 configured settings',len(GRID)==18 and set(rank.experiment)==set(GRID))
    ck('same 40 eligible resumes',len(status)==40 and status.resume_id.is_unique and set(status.resume_id)==set(ids))
    ck('unique setting resume job pairs',not rank.duplicated(['experiment','resume_id','job_id']).any())
    ck('max five and consecutive ranks',all(sorted(g['rank'])==list(range(1,len(g)+1)) and len(g)<=5 for _,g in rank.groupby(['experiment','resume_id'])))
    ck('title threshold',rank.title_similarity.ge(cfg['min_title_similarity']-1e-7).all())
    ck('title diversity cap',rank.groupby(['experiment','resume_id','job_title']).size().le(cfg['max_same_normalized_title']).all())
    ck('candidate cap',status.candidate_count.le(cfg['max_candidates']).all())
    ck('score range',rank.experiment_score.between(0,1+1e-7).all())
    ck('score formula',np.allclose(rank.experiment_score,rank.alpha*rank.title_similarity+(1-rank.alpha)*rank.smoothed_skill_signal,atol=1e-12,rtol=0))
    ck('1440 paired per-resume metric rows',len(metrics)==1440 and not metrics.duplicated(['experiment','resume_id','scenario']).any())
    ck('36 summary rows',len(summary)==36 and summary.evaluated_resumes.eq(40).all())
    ck('proxy label coverage',not labels.duplicated(['resume_id','job_id']).any() and set(map(tuple,labels[['resume_id','job_id']].values))==set(map(tuple,rank[['resume_id','job_id']].values)))
    ck('proxy grade range',labels.proxy_grade.dropna().isin([0,1,2,3]).all())
    ck('metric ranges',metrics[['proxy_p_at_5','proxy_ndcg_at_5','proxy_mrr_at_5']].apply(lambda s:s.between(0,1+1e-12).all()).all() and metrics.mean_skill_coverage.dropna().between(0,1).all())
    base=rank[rank.experiment==BASE];d=direct[direct.resume_id.isin(ids)]
    ck('original configuration matches Module 01 keys',len(base)==len(d) and set(map(tuple,base[KEYS].values))==set(map(tuple,d[KEYS].values)))
    merged=base.merge(d,on=KEYS,validate='one_to_one');ck('original configuration matches Module 01 scores',len(merged)==len(d) and np.allclose(merged.experiment_score,merged.recommendation_score,atol=1e-6,rtol=0))
    title_lists=[set(map(tuple,rank[rank.experiment==f'alpha=1.0|k={k}'][KEYS].values)) for k in KS]
    ck('title-only invariant across smoothing constants',title_lists[0]==title_lists[1]==title_lists[2])
    g=labels.merge(previous_labels[['resume_id','job_id','proxy_grade']],on=['resume_id','job_id'],suffixes=('_grid','_comparative'),validate='one_to_one')
    ck('shared Module 04 proxy grades agree',len(g)>0 and g.proxy_grade_grid.fillna(-1).eq(g.proxy_grade_comparative.fillna(-1)).all())
    return pd.DataFrame(checks)

def run(root):
    root=Path(root).resolve();config,paths,jobs,old,resumes,_=load_runtime(root);cfg=config['ranking']
    assert tuple(config['sensitivity_experiment']['alpha_values'])==ALPHAS and tuple(config['sensitivity_experiment']['smoothing_constants'])==KS
    assert cfg['title_weight']==.7 and cfg['skill_smoothing_constant']==3
    sample=root/'data/historical/rq1_evaluation_sample_manifest.csv';assert sha256(sample)==SAMPLE_HASH
    cohort=pd.read_csv(sample,dtype=str,keep_default_na=False);ids=cohort[cohort.sample_group=='comparative'].resume_id.tolist()
    direct_path=root/'outputs/direct_recommendations/v1_2/direct_recommendations.csv';direct=pd.read_csv(direct_path,dtype={'resume_id':str,'job_id':str})
    previous=root/'evaluation/comparative/v1_2';meta=json.loads((previous/'summary.json').read_text(encoding='utf-8'));assert meta['qa_passed']==18 and meta['sample_sha256']==sha256(sample) and meta['direct_sha256']==sha256(direct_path) and meta['runtime_manifest_sha256']==sha256(root/'validation/runtime_input_manifest.csv')
    prev_manifest=pd.read_csv(previous/'run_manifest.csv',dtype=str);row=prev_manifest[prev_manifest.relative_path.eq('evaluation/comparative/v1_2/proxy_labels.csv')];assert len(row)==1 and row.iloc[0].sha256==sha256(previous/'proxy_labels.csv')
    labels04=pd.read_csv(previous/'proxy_labels.csv',dtype={'resume_id':str,'job_id':str});labels04=labels04[labels04.evaluation_group=='comparative']
    rank,status,labels,metrics,summary=compute(jobs,resumes,ids,cfg)
    qa=validate(rank,status,labels,metrics,summary,ids,cfg,direct,labels04)
    out=root/'evaluation/weight_sensitivity/v1_2';out.mkdir(parents=True,exist_ok=True);qa.to_csv(out/'qa.csv',index=False);print(qa.to_string(index=False));assert qa.status.eq('PASS').all() and len(qa)==18,'Sensitivity QA failed'
    for name,frame in {'grid_rankings':rank,'retrieval_status':status,'proxy_labels':labels,'per_resume_metrics':metrics,'sensitivity_summary':summary}.items():frame.to_csv(out/(name+'.csv'),index=False)
    summary[summary.scenario=='unjudged_as_0'].to_csv(out/'report_sensitivity_table.csv',index=False)
    info=dict(release_status=config['release_status'],resume_processing_version='v1.2',sample_size=len(ids),job_universe=len(jobs),configurations=len(GRID),grid_unique_pairs=len(labels),unjudged_pairs=int(labels.proxy_grade.isna().sum()),metric_rows=len(metrics),qa_passed=len(qa),sample_sha256=sha256(sample),direct_sha256=sha256(direct_path),runtime_manifest_sha256=sha256(root/'validation/runtime_input_manifest.csv'),original_configuration=BASE,limitation='Proxy labels, not human relevance. Common ideal DCG pool from union of 18 settings; nDCG denominator can differ from Module 04 six-variant pool. Skill coverage averaged within each resume then across observed resumes. No automatic change to operational settings.')
    (out/'summary.json').write_text(json.dumps(info,indent=2),encoding='utf-8');pd.DataFrame([dict(relative_path=p.relative_to(root).as_posix(),size_bytes=p.stat().st_size,sha256=sha256(p)) for p in sorted(out.iterdir()) if p.is_file() and p.name!='run_manifest.csv']).to_csv(out/'run_manifest.csv',index=False)
    print(summary[['alpha','k','scenario','mean_p_at_5','mean_ndcg_at_5','mean_resume_skill_coverage','resumes_with_observed_skill_coverage']].to_string(index=False));print(json.dumps(info,indent=2));print('WEIGHT AND SMOOTHING SENSITIVITY: PASS');return info
