"""Gate corrected generation on exact historical keys/text and tolerant numeric equality."""
import numpy as np
import pandas as pd

NUMERIC = {'recommendation_score','title_similarity','skill_coverage','smoothed_skill_signal',
           'matched_skill_count','resume_skill_count','job_skill_count','not_evidenced_skill_count','rank','recommendation_count'}
KEYS = {'direct_recommendations':['resume_id','job_id','rank'], 'skill_evidence':['resume_id','job_id','rank'],
        'resume_status':['resume_id']}

def baseline_qa(generated, reference, tolerance=1e-6):
    records=[]
    def check(table,field,passed,detail=''):
        records.append(dict(table=table,field=field,status='PASS' if passed else 'FAIL',detail=detail))
    for name, expected in reference.items():
        actual = generated[name].copy()
        keys=KEYS[name]
        for k in keys:
            actual[k]=actual[k].astype(str)
        same_schema = list(actual.columns)==list(expected.columns)
        check(name,'schema',same_schema)
        check(name,'row_count',len(actual)==len(expected),f'{len(actual)} / {len(expected)}')
        unique = not actual.duplicated(keys).any() and not expected.duplicated(keys).any()
        check(name,'unique_keys',unique)
        if not unique or not same_schema:
            continue
        actual=actual.sort_values(keys).reset_index(drop=True)
        expected=expected.sort_values(keys).reset_index(drop=True)
        aligned=actual[keys].equals(expected[keys]); check(name,'key_and_rank_alignment',aligned)
        if not aligned:
            continue
        for c in actual.columns:
            if c in keys: continue
            if c in NUMERIC:
                a=pd.to_numeric(actual[c],errors='raise').to_numpy(dtype=float,na_value=np.nan)
                b=pd.to_numeric(expected[c].replace('',np.nan),errors='raise').to_numpy(dtype=float,na_value=np.nan)
                ok=np.isclose(a,b,rtol=0,atol=tolerance if c in {'recommendation_score','title_similarity','skill_coverage','smoothed_skill_signal'} else 0,equal_nan=True)
                check(name,c,bool(ok.all()),f'mismatches={int((~ok).sum())}')
            else:
                a=actual[c].fillna('').astype(str); b=expected[c].astype(str)
                ok=a.eq(b); check(name,c,bool(ok.all()),f'mismatches={int((~ok).sum())}')
    return pd.DataFrame(records)


def structural_qa(result, resumes, jobs, config):
    d,e,s=(result[n] for n in ('direct_recommendations','skill_evidence','resume_status'))
    keys=['resume_id','job_id','rank']; pair=['resume_id','job_id']
    eligible=set(resumes.loc[resumes['usable_for_matching_final'].astype('string').str.lower().isin(['true','1','yes']),'resume_id'])
    counts=d.groupby('resume_id').size()
    checks={
        'unique direct pairs':not d.duplicated(pair).any(),
        'unique evidence pairs':not e.duplicated(pair).any(),
        'direct evidence keys and ranks':set(map(tuple,d[keys].to_numpy()))==set(map(tuple,e[keys].to_numpy())),
        'known job ids':set(d.job_id)<=set(jobs.job_id),
        'eligible resume ids':set(d.resume_id)<=eligible,
        'status coverage':s.resume_id.is_unique and set(s.resume_id)==eligible,
        'status counts':s.recommendation_count.eq(s.resume_id.map(counts).fillna(0).astype(int)).all(),
        'score range':d.recommendation_score.between(0,1).all(),
        'title threshold':d.title_similarity.ge(config['min_title_similarity']-1e-8).all(),
        'top k':counts.le(config['top_k']).all(),
        'consecutive ranks':d.groupby('resume_id')['rank'].apply(lambda x:sorted(x)==list(range(1,len(x)+1))).all(),
        'title diversity':d.groupby(['resume_id','job_title']).size().le(config['max_same_normalized_title']).all(),
        'unknown coverage undefined':d.loc[d.skill_evidence_status.eq('unknown'),'skill_coverage'].isna().all(),
    }
    return pd.DataFrame([{'check':k,'status':'PASS' if v else 'FAIL'} for k,v in checks.items()])
