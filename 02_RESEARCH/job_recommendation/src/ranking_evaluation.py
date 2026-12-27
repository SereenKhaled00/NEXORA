"""Corrected operational comparison; shared original retrieval and ranking code."""
from pathlib import Path
from collections import Counter
import hashlib, json, re
import numpy as np
import pandas as pd
from .data_loader import load_runtime, sha256
from .candidate_retrieval import TitleRetriever, normalized_title
from .recommendation_engine import parse_uris

VARIANTS = {'Hybrid':(.7,.3,True,True), 'Title-only':(1.,0.,True,True),
 'ESCO-Only Reranking (within Title-Retrieved Pool)':(0.,1.,True,True),
 'No Final Diversity':(.7,.3,True,False), 'No Retrieval Diversity':(.7,.3,False,True), 'No Both Diversity':(.7,.3,False,False)}
STOP = set('a an the and or of for in at to with job position role opening senior junior sr jr lead level entry full time part'.split())
SAMPLE_HASH='e9451c79f88404931531a08de3d75b38f199930dd13ed7675083a3f72507d8b9'

def proxy(rt,jt,rs,js):
    rt,jt=str(rt).strip().casefold(),str(jt).strip().casefold()
    a,b=(set(re.findall(r'[a-z0-9]+',t))-STOP for t in (rt,jt))
    jac=len(a&b)/len(a|b) if a and b else 0.
    exact=rt==jt; strong=exact or jac>=.60; shared=len(rs&js)
    grade=None if not rs or not js else 3 if strong and shared else 2 if strong or (jac>=.30 and shared) else 1 if jac>0 or shared else 0
    return dict(title_exact=exact,title_jaccard=jac,matched_skill_count=shared,resume_skill_count=len(rs),job_skill_count=len(js),proxy_grade=grade)

def prepare(jobs,resumes,config):
    ret=TitleRetriever(jobs,config)
    jsets=[parse_uris(v) for v in jobs.esco_skill_uris]
    rsets=dict(zip(resumes.resume_id,map(parse_uris,resumes.esco_skill_uris)))
    return ret,jsets,rsets

def rank_population(resumes,ret,jsets,rsets,config,variants=VARIANTS,progress=500):
    assert config['title_weight']==.7 and config['esco_weight']==.3 and config['skill_smoothing_constant']==3
    usable=resumes[resumes.usable_for_matching_final.astype(str).str.lower().isin(['true','1','yes'])]
    rows=[]; status=[]
    for n,(_,r) in enumerate(usable.iterrows(),1):
        rid=r.resume_id; text,source,sim=ret.select_query(r); rs=rsets[rid]
        standard=ret.candidates(sim,True) if sim is not None else []
        unrestricted=ret.candidates(sim,False) if sim is not None else []
        status.append(dict(resume_id=rid,query_source=source,query_used=text,retrieved_standard=len(standard),retrieved_unrestricted=len(unrestricted)))
        features={i:(float(sim[i]),len(rs&jsets[i]),len(jsets[i])) for i in set(standard)|set(unrestricted)}
        for method,(alpha,beta,retrieval_div,final_div) in variants.items():
            pool=standard if retrieval_div else unrestricted
            ranked=[]
            for i in pool:
                t,m,j=features[i]; e=m/(j+3) if rs and j else 0.; s=alpha*t+beta*e
                ranked.append((-s,-t,-m,str(ret.job_ids[i]),i,e))
            ranked.sort(); counts=Counter(); rank=0
            for ns,nt,nm,jid,i,e in ranked:
                title=normalized_title(ret.job_titles[i]); j=features[i][2]
                if final_div and counts[title]>=config['max_same_normalized_title']:continue
                rank+=1;counts[title]+=1
                rows.append(dict(experiment=method,resume_id=rid,job_id=jid,rank=rank,experiment_score=-ns,title_similarity=-nt,smoothed_esco_signal=e,matched_skill_count=-nm,job_title=title,skill_coverage=(-nm/j if rs and j else np.nan)))
                if rank==config['top_k']:break
        if progress and n%progress==0:print(f'Evaluated {n}/{len(usable)} resumes',flush=True)
    return pd.DataFrame(rows),pd.DataFrame(status)

def dcg(grades):
    a=np.asarray(grades[:5],float);return float(np.sum((2**a-1)/np.log2(np.arange(2,len(a)+2))))

def evaluate(rankings,sample_ids,methods,resume_titles,job_titles,rsets,jsets_by_id,group):
    r=rankings[rankings.resume_id.isin(sample_ids)&rankings.experiment.isin(methods)].copy()
    keys=['resume_id','job_id']; labels=[]
    for rid,jid in r[keys].drop_duplicates().itertuples(index=False,name=None):
        labels.append(dict(resume_id=rid,job_id=jid,**proxy(resume_titles[rid],job_titles[jid],rsets[rid],jsets_by_id[jid])))
    labels=pd.DataFrame(labels,columns=keys+['title_exact','title_jaccard','matched_skill_count','resume_skill_count','job_skill_count','proxy_grade'])
    assert not labels.duplicated(keys).any()
    rows=[]
    for fill in [0,3]:
        l=labels.assign(grade=labels.proxy_grade.fillna(fill))
        merged=r.merge(l[keys+['grade']],on=keys,validate='many_to_one')
        groups={k:g.sort_values('rank') for k,g in merged.groupby(['experiment','resume_id'])}
        pools=l.groupby('resume_id').grade.apply(list).to_dict()
        for method in methods:
            for rid in sample_ids:
                g=groups.get((method,rid)); a=[] if g is None else g.grade.tolist()
                ideal=dcg(sorted(pools.get(rid,[]),reverse=True)); rel=[i for i,x in enumerate(a) if x>=2]
                rows.append(dict(evaluation_group=group,experiment=method,resume_id=rid,scenario=f'unjudged_as_{fill}',proxy_p_at_5=len(rel)/5,proxy_ndcg_at_5=dcg(a)/ideal if ideal else 0.,proxy_mrr_at_5=1/(rel[0]+1) if rel else 0.,recommendation_count=len(a),mean_skill_coverage=(g.skill_coverage.mean() if g is not None else np.nan),skill_coverage_observed=(int(g.skill_coverage.notna().sum()) if g is not None else 0)))
    r['evaluation_group']=group;labels['evaluation_group']=group
    return r,labels,pd.DataFrame(rows)

def paired_bootstrap(metrics,replicates=100000,seed=20261211):
    methods=list(VARIANTS); contrasts=[('4.5',methods[0],methods[1]),('4.5',methods[0],methods[2]),('4.5',methods[1],methods[2])]+[('4.7',m,methods[0]) for m in methods[3:]]
    cols=['proxy_p_at_5','proxy_ndcg_at_5','proxy_mrr_at_5']; ids=sorted(metrics.resume_id.unique());assert len(ids)==40
    draw=np.random.default_rng(seed).integers(0,len(ids),size=(replicates,len(ids)));out=[];differences=[]
    for scenario,g in metrics.groupby('scenario'):
        for table,a,b in contrasts:
            for col in cols:
                x=g[g.experiment==a].set_index('resume_id').loc[ids,col].to_numpy();y=g[g.experiment==b].set_index('resume_id').loc[ids,col].to_numpy();d=x-y
                lo,hi=np.quantile(d[draw].mean(axis=1),[.025,.975]);out.append(dict(table=table,scenario=scenario,method_a=a,method_b=b,metric=col,n=len(ids),mean_a=x.mean(),mean_b=y.mean(),mean_delta=d.mean(),ci95_low=lo,ci95_high=hi,bootstrap_replicates=replicates,seed=seed))
                differences.extend(dict(table=table,scenario=scenario,method_a=a,method_b=b,metric=col,resume_id=rid,delta=v) for rid,v in zip(ids,d))
    return pd.DataFrame(out),pd.DataFrame(differences)

def population_summary(ranking,ids):
    lists={(m,r):g.sort_values('rank').job_id.tolist() for (m,r),g in ranking.groupby(['experiment','resume_id'])}
    rows=[]
    for method in VARIANTS:
        pairs=ranking[ranking.experiment==method]; shared=union=changed=membership=order_only=0
        for rid in ids:
            a=lists.get(('Hybrid',rid),[]);b=lists.get((method,rid),[]);shared+=len(set(a)&set(b));union+=len(set(a)|set(b));changed+=a!=b;membership+=set(a)!=set(b);order_only+=set(a)==set(b) and a!=b
        rows.append(dict(experiment=method,pairs=len(pairs),resumes_receiving=pairs.resume_id.nunique(),resumes_with_five=int(pairs.groupby('resume_id').size().eq(5).sum()),changed_ranked_lists=changed,membership_changed=membership,order_only_changed=order_only,shared_pairs=shared,jaccard=shared/union if union else np.nan,mean_distinct_titles_per_receiving_resume=pairs.groupby('resume_id').job_title.nunique().mean(),mean_skill_coverage=pairs.skill_coverage.mean(),skill_coverage_observed=int(pairs.skill_coverage.notna().sum())))
    return pd.DataFrame(rows)

def run(root):
    root=Path(root).resolve();config,paths,jobs,old,resumes,_=load_runtime(root);cfg=config['ranking']
    sample_file=root/'data/historical/rq1_evaluation_sample_manifest.csv';assert sha256(sample_file)==SAMPLE_HASH
    sample=pd.read_csv(sample_file,dtype=str,keep_default_na=False);ids=sample[sample.sample_group=='comparative'].resume_id.tolist();standalone=sample[sample.sample_group=='hybrid_standalone'].resume_id.tolist();assert len(set(ids))==len(ids)==len(set(standalone))==len(standalone)==40
    ret,jsets,rsets=prepare(jobs,resumes,cfg);rank,status=rank_population(resumes,ret,jsets,rsets,cfg)
    out=root/'evaluation/comparative/v1_2';out.mkdir(parents=True,exist_ok=True)
    qa=[]
    def check(name,ok):qa.append(dict(check=name,status='PASS' if bool(ok) else 'FAIL'))
    direct_path=root/'outputs/direct_recommendations/v1_2/direct_recommendations.csv';direct=pd.read_csv(direct_path,dtype={'resume_id':str,'job_id':str});hy=rank[rank.experiment=='Hybrid'];k=['resume_id','rank','job_id'];check('Hybrid keys reproduce Module 01',set(map(tuple,hy[k].values))==set(map(tuple,direct[k].values)) and len(hy)==len(direct)); comp=hy.merge(direct,on=k,suffixes=('_experiment','_operational'),validate='one_to_one');check('Hybrid score reproduction',len(comp)==len(direct) and np.allclose(comp.experiment_score,comp.recommendation_score,atol=1e-6,rtol=0));check('eligible population',len(status)==2476 and status.resume_id.is_unique);check('sample cohorts eligible',set(ids+standalone)<=set(status.resume_id));check('six variants',set(rank.experiment)==set(VARIANTS));check('unique pairs',not rank.duplicated(['experiment','resume_id','job_id']).any());check('ranks consecutive and max five',all(sorted(g['rank'])==list(range(1,len(g)+1)) and len(g)<=5 for _,g in rank.groupby(['experiment','resume_id'])));check('title threshold',rank.title_similarity.ge(cfg['min_title_similarity']-1e-7).all());check('known job IDs',set(rank.job_id)<=set(jobs.job_id));check('final diversity caps',rank[rank.experiment.isin([m for m,v in VARIANTS.items() if v[3]])].groupby(['experiment','resume_id','job_title']).size().le(2).all());check('final-only ablation unchanged',set(map(tuple,rank[rank.experiment=='No Final Diversity'][k].values))==set(map(tuple,hy[k].values)))
    rt=dict(zip(resumes.resume_id,resumes.professional_title));jt=dict(zip(jobs.job_id,jobs.title_normalized));js=dict(zip(jobs.job_id,jsets));r,l,m=evaluate(rank,ids,list(VARIANTS),rt,jt,rsets,js,'comparative');r2,l2,m2=evaluate(rank,standalone,['Hybrid'],rt,jt,rsets,js,'hybrid_standalone');check('480 comparative metric records',len(m)==480 and not m.duplicated(['experiment','resume_id','scenario']).any());check('80 standalone metric records',len(m2)==80);check('grades valid',l.proxy_grade.dropna().isin([0,1,2,3]).all() and l2.proxy_grade.dropna().isin([0,1,2,3]).all());check('pooled labels cover all comparative pairs',set(map(tuple,r[['resume_id','job_id']].values))==set(map(tuple,l[['resume_id','job_id']].values)));check('all proxy metrics bounded',pd.concat([m,m2])[['proxy_p_at_5','proxy_ndcg_at_5','proxy_mrr_at_5']].apply(lambda s:s.between(0,1+1e-12).all()).all());stats,diffs=paired_bootstrap(m);check('36 paired intervals',len(stats)==36 and stats.n.eq(40).all() and stats.ci95_low.le(stats.ci95_high).all());check('zero final diversity differences',stats[stats.method_a=='No Final Diversity'].mean_delta.abs().le(1e-12).all());pop=population_summary(rank,status.resume_id.tolist());metrics=pd.concat([m,m2]);summary=metrics.groupby(['evaluation_group','experiment','scenario']).agg(evaluated_resumes=('resume_id','size'),mean_p_at_5=('proxy_p_at_5','mean'),mean_ndcg_at_5=('proxy_ndcg_at_5','mean'),mean_mrr_at_5=('proxy_mrr_at_5','mean'),mean_recommendation_count=('recommendation_count','mean'),mean_resume_skill_coverage=('mean_skill_coverage','mean'),resumes_with_observed_skill_coverage=('mean_skill_coverage','count')).reset_index();qa=pd.DataFrame(qa);qa.to_csv(out/'qa.csv',index=False);print(qa.to_string(index=False));assert qa.status.eq('PASS').all(),'Evaluation QA failed'
    files={'full_population_rankings':rank,'retrieval_status':status,'population_summary':pop,'sample_rankings':pd.concat([r,r2]),'proxy_labels':pd.concat([l,l2]),'per_resume_metrics':metrics,'metrics_summary':summary,'paired_bootstrap_ci':stats,'paired_differences':diffs};
    for name,frame in files.items():frame.to_csv(out/(name+'.csv'),index=False)
    meta=dict(release_status=config['release_status'],resume_processing_version='v1.2',job_universe=len(jobs),eligible_resumes=len(status),comparison_sample=40,standalone_sample=40,comparison_unique_pairs=len(l),comparison_unjudged=int(l.proxy_grade.isna().sum()),standalone_unique_pairs=len(l2),standalone_unjudged=int(l2.proxy_grade.isna().sum()),qa_passed=len(qa),bootstrap_replicates=100000,bootstrap_seed=20261211,sample_sha256=sha256(sample_file),direct_sha256=sha256(direct_path),runtime_manifest_sha256=sha256(root/'validation/runtime_input_manifest.csv'),limitation='Proxy evidence agreement, not independent human relevance. Same historical resume IDs, corrected operational job universe; historical frozen metrics not directly comparable as isolated parser effects. Nominal paired bootstrap intervals, not multiplicity-adjusted.')
    (out/'summary.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');pd.DataFrame([dict(relative_path=p.relative_to(root).as_posix(),sha256=sha256(p),size_bytes=p.stat().st_size) for p in sorted(out.iterdir()) if p.is_file() and p.name!='run_manifest.csv']).to_csv(out/'run_manifest.csv',index=False)
    print(pop.to_string(index=False));print(summary.to_string(index=False));print(stats[['table','scenario','method_a','method_b','metric','mean_delta','ci95_low','ci95_high']].to_string(index=False));print(json.dumps(meta,indent=2));print('COMPARATIVE AND STATISTICAL EVALUATION: PASS');return meta
