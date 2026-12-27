"""Compare complete historical and corrected direct-recommendation snapshots."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from .data_loader import sha256
from .engine_validation import baseline_qa, NUMERIC

PAIR=['resume_id','job_id']
TABLES=['direct_recommendations','skill_evidence','resume_status']
INPUT_FIELDS=['professional_title','latest_title_norm','occupation_source','has_current_job','esco_skill_uris','usable_for_matching_final']
FLOAT_FIELDS={'recommendation_score','title_similarity','skill_coverage','smoothed_skill_signal'}

def read(p):
    return pd.read_csv(p,dtype=str,keep_default_na=False)

def verified_manifest(root,path):
    m=read(path)
    assert m.relative_path.is_unique
    for row in m.itertuples(index=False):
        p=root/row.relative_path
        assert p.is_file() and p.stat().st_size==int(row.size_bytes) and sha256(p)==row.sha256, f'Fingerprint mismatch: {p}'
    return m

def equal_field(a,b,field,tol):
    if field in NUMERIC:
        return np.isclose(pd.to_numeric(a.replace('',np.nan),errors='raise').to_numpy(float),pd.to_numeric(b.replace('',np.nan),errors='raise').to_numpy(float),atol=tol if field in FLOAT_FIELDS else 0,rtol=0,equal_nan=True)
    return a.eq(b).to_numpy()

def compare_pairs(before,after,tol):
    assert list(before.columns)==list(after.columns)
    assert not before.duplicated(PAIR).any() and not after.duplicated(PAIR).any()
    c=before.merge(after,on=PAIR,how='outer',suffixes=('_before','_after'),indicator=True,validate='one_to_one')
    both=c['_merge'].eq('both')
    changes={}
    for col in before.columns:
        if col in PAIR: continue
        mask=pd.Series(False,index=c.index)
        mask.loc[both]=~equal_field(c.loc[both,col+'_before'],c.loc[both,col+'_after'],col,tol)
        changes[col]=mask
        c[col+'_changed']=mask
    return c,changes

def impact(before,after,old_profiles,new_profiles,tol):
    old_d,old_e,old_s=(before[n] for n in TABLES)
    new_d,new_e,new_s=(after[n] for n in TABLES)
    assert old_s.resume_id.is_unique and new_s.resume_id.is_unique
    ids=set(old_s.resume_id); assert ids==set(new_s.resume_id)
    d,dc=compare_pairs(old_d,new_d,tol)
    e,ec=compare_pairs(old_e,new_e,tol)
    s=old_s.merge(new_s,on='resume_id',suffixes=('_before','_after'),validate='one_to_one')
    status_flags=[]
    for field in old_s.columns:
        if field=='resume_id': continue
        name=field+'_changed'; s[name]=~equal_field(s[field+'_before'],s[field+'_after'],field,tol);status_flags.append(name)
    s['status_fields_changed']=s[status_flags].any(axis=1)
    p=old_profiles[['resume_id']+INPUT_FIELDS].merge(new_profiles[['resume_id']+INPUT_FIELDS],on='resume_id',suffixes=('_before','_after'),validate='one_to_one')
    assert len(p)==len(old_profiles)==len(new_profiles)
    dep_flags=[]
    for field in INPUT_FIELDS:
        name=field+'_changed'
        if field=='esco_skill_uris':
            p[name]=[set(json.loads(a))!=set(json.loads(b)) for a,b in zip(p[field+'_before'],p[field+'_after'])]
        else:
            p[name]=p[field+'_before'].ne(p[field+'_after'])
        dep_flags.append(name)
    p['ranking_input_changed']=p[dep_flags].any(axis=1)
    def ids_where(frame,mask): return set(frame.loc[mask,'resume_id'])
    membership=ids_where(d,d['_merge'].ne('both'))
    ranks=ids_where(d,dc['rank'])
    scores=ids_where(d,dc['recommendation_score'])
    score_components=ids_where(d,pd.DataFrame({k:dc[k] for k in FLOAT_FIELDS if k in dc}).any(axis=1))
    direct_other=ids_where(d,pd.DataFrame({k:v for k,v in dc.items() if k not in FLOAT_FIELDS|{'rank'}}).any(axis=1))
    evidence_changes=ids_where(e,pd.DataFrame({k:v for k,v in ec.items() if k!='rank'}).any(axis=1))
    status_changes=ids_where(s,s.status_fields_changed)
    old_count=old_d.groupby('resume_id').size();new_count=new_d.groupby('resume_id').size()
    removed=d.loc[d['_merge'].eq('left_only')].groupby('resume_id').size(); added=d.loc[d['_merge'].eq('right_only')].groupby('resume_id').size()
    shared=d.loc[d['_merge'].eq('both')].groupby('resume_id').size()
    rows=[]
    for rid in sorted(ids):
        m,r,sc,co,oth,ev,st=[rid in x for x in (membership,ranks,scores,score_components,direct_other,evidence_changes,status_changes)]
        cls=('Membership Changed' if m else 'Order Changed' if r else 'Scores Changed' if sc or co else 'Evidence or Metadata Changed' if oth or ev or st else 'Identical')
        # Rank/score/evidence flags are independent; priority classification is mutually exclusive.
        rows.append(dict(resume_id=rid,before_count=int(old_count.get(rid,0)),after_count=int(new_count.get(rid,0)),removed_jobs=int(removed.get(rid,0)),added_jobs=int(added.get(rid,0)),shared_jobs=int(shared.get(rid,0)),membership_changed=m,shared_rank_changed=r,shared_score_changed=sc,shared_score_component_changed=co,direct_metadata_or_counts_changed=oth,shared_skill_evidence_changed=ev,status_fields_changed=st,impact_class=cls,downstream_review=m or r or sc or co or ev or oth or st))
    result=pd.DataFrame(rows).merge(p[['resume_id']+dep_flags+['ranking_input_changed']],on='resume_id',validate='one_to_one')
    d['pair_status']=d['_merge'].map({'left_only':'REMOVED','right_only':'ADDED','both':'RETAINED'})
    e['pair_status']=e['_merge'].map({'left_only':'REMOVED','right_only':'ADDED','both':'RETAINED'})
    return result,d,e,s,p

def run(root):
    root=Path(root).resolve(); v=root/'validation'; base=v/'engine_baseline'; current=root/'outputs/direct_recommendations/v1_2'; out=root/'evaluation/operational_impact'; out.mkdir(parents=True,exist_ok=True)
    verified_manifest(root,v/'runtime_input_manifest.csv'); verified_manifest(root,current/'run_manifest.csv')
    config=json.loads((root/'config/project_config.json').read_text(encoding='utf-8')); tol=config['reproducibility']['numerical_tolerance']
    old={n:read(base/(n+'.csv')) for n in TABLES};new={n:read(current/(n+'.csv')) for n in TABLES}
    from .data_loader import load_reference
    ref=load_reference(root/'data/raw/NEXORA_Operational_V2_OPTION_B_FINAL_CORRECTED_HANDOFF.zip')
    historical=baseline_qa(old,ref,tol)
    assert len(historical)==37 and historical.status.eq('PASS').all()
    oldp=read(root/'data/historical/resume_profiles_final_v1_0.csv');newp=read(root/'data/processed/resume_profiles_final_v1_2.csv')
    result,d,e,s,p=impact(old,new,oldp,newp,tol)
    checks={}
    def check(k,x): checks[k]=bool(x)
    check('historical comparison 37/37',historical.status.eq('PASS').all())
    check('all eligible resumes compared',len(result)==2476 and result.resume_id.is_unique)
    check('all integrated profiles compared',len(p)==2481)
    for label,t in [('historical',old),('corrected',new)]:
        D,E,S=(t[n] for n in TABLES)
        check(label+' direct/evidence pair and rank alignment',set(map(tuple,D[PAIR+['rank']].values))==set(map(tuple,E[PAIR+['rank']].values)))
        check(label+' unique pairs',not D.duplicated(PAIR).any() and not E.duplicated(PAIR).any())
        check(label+' status count reconciliation',S.recommendation_count.astype(int).eq(S.resume_id.map(D.groupby('resume_id').size()).fillna(0)).all())
    check('before pair accounting',int((result.shared_jobs+result.removed_jobs).sum())==len(old['direct_recommendations']))
    check('after pair accounting',int((result.shared_jobs+result.added_jobs).sum())==len(new['direct_recommendations']))
    check('before per-resume accounting',(result.shared_jobs+result.removed_jobs).eq(result.before_count).all())
    check('after per-resume accounting',(result.shared_jobs+result.added_jobs).eq(result.after_count).all())
    check('no changed outputs outside ranking dependency scope',not (result.downstream_review & ~result.ranking_input_changed).any())
    check('unchanged resume skill sets',not p.esco_skill_uris_changed.any())
    check('unchanged eligibility flags',not p.usable_for_matching_final_changed.any())
    check('membership flag accounting',result.membership_changed.eq((result.removed_jobs+result.added_jobs).gt(0)).all())
    qa=pd.DataFrame([{'check':k,'status':'PASS' if x else 'FAIL'} for k,x in checks.items()]);qa.to_csv(out/'impact_qa.csv',index=False);print(qa.to_string(index=False))
    assert all(checks.values()),'Impact validation failed; inspect impact_qa.csv'
    files={'resume_level_impact.csv':result,'direct_pair_before_after.csv':d,'skill_evidence_before_after.csv':e,'resume_status_before_after.csv':s,'ranking_dependency_changes.csv':p,'downstream_review_list.csv':result.loc[result.downstream_review].copy(),'membership_changed_resumes.csv':result.loc[result.membership_changed].copy()}
    for name,frame in files.items(): frame.to_csv(out/name,index=False)
    summary={'resume_processing_version':'v1.2','release_status':config['release_status'],'eligible_resumes':len(result),'before_pairs':len(old['direct_recommendations']),'after_pairs':len(new['direct_recommendations']),'shared_pairs':int(result.shared_jobs.sum()),'removed_pairs':int(result.removed_jobs.sum()),'added_pairs':int(result.added_jobs.sum()),'changed_ranking_input_resumes_all':int(p.ranking_input_changed.sum()),'changed_ranking_input_resumes_eligible':int(result.ranking_input_changed.sum()),'impact_class_counts':{str(k):int(v) for k,v in result.impact_class.value_counts().items()},'membership_changed_resumes':int(result.membership_changed.sum()),'shared_rank_changed_resumes':int(result.shared_rank_changed.sum()),'shared_score_changed_resumes':int(result.shared_score_changed.sum()),'downstream_review_resumes':int(result.downstream_review.sum()),'qa_passed':sum(checks.values()),'qa_total':len(checks),'absolute_numeric_tolerance':tol,'notes':'Classification is hierarchical; rank and score flags may also occur within membership changes. Full skill-gap and course regeneration still required.'}
    (out/'impact_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    paths=[out/n for n in files]+[out/'impact_qa.csv',out/'impact_summary.json',root/'src/operational_impact.py',root/'03_Operational_Evaluation_and_Impact.ipynb',current/'run_manifest.csv',v/'runtime_input_manifest.csv']
    pd.DataFrame([{'relative_path':x.relative_to(root).as_posix(),'sha256':sha256(x),'size_bytes':x.stat().st_size} for x in paths]).to_csv(out/'impact_manifest.csv',index=False)
    print(json.dumps(summary,indent=2));print('DIRECT RECOMMENDATION IMPACT: PASS');return result,summary,qa
