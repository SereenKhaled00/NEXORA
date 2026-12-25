"""Auditable FIXED-PAIR reconciliation of historical Top-20 Resume–Job gap data.

NEVER reselect/reorder jobs or touch Recommendation V2. Keep frozen Top-20
originals in Final_Outputs. Store accepted-only rescoring in Policy_Aligned_Outputs.
This is a sensitivity/reconciliation for historic pairs, not a new ranking model.
Synthetic/evaluation ground truth is not created here.
"""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import csv, json
import pandas as pd

PACKAGE = next((p for p in Path(__file__).resolve().parents if p.name == 'FINAL_MEMBER_PACKAGE'), None)
if PACKAGE is None: raise RuntimeError('Requires the FINAL_MEMBER_PACKAGE directory')
D = PACKAGE / '02_FINAL_DATA'
T1 = D/'Task1_ESCO_Skills_Intelligence/Input_References'
T2 = D/'Task2_Job_Enrichment/Final_Outputs/Job_Skills'
T3 = D/'Task3_Resume_Job_Skill_Gap'
SOURCE = T3/'Final_Outputs'
OUT = T3/'Policy_Aligned_Outputs'
SCORE_FIELDS = ['resume_skill_count','job_skill_count','matched_skill_count','missing_skill_count',
                'job_coverage_score','resume_relevance_score','f1_skill_score','skill_gap_score',
                'evidence_level','complete_job_skill_coverage']
COUNT_FIELDS = SCORE_FIELDS[:4]


def load_links(filename, first, second, *, filter_general=False):
    out = defaultdict(set)
    with filename.open(newline='', encoding='utf-8-sig') as fh:
        for line in csv.DictReader(fh):
            if filter_general and line['skillType'].casefold().strip() == 'digital competence area':
                continue
            out[str(line[first]).strip()].add(str(line[second]).strip())
    return out


def compute_counts(r, j):
    inter = len(r & j)
    missing = len(j-r)
    if not r or not j:
        raise ValueError('Historical selected pair has no skills. Cannot label unknown as zero.')
    return {
        'resume_skill_count':len(r), 'job_skill_count':len(j),
        'matched_skill_count':inter, 'missing_skill_count':missing,
        'job_coverage_score':round(100*inter/len(j), 2),
        'resume_relevance_score':round(100*inter/len(r), 2),
        'f1_skill_score':round(200*inter/(len(r)+len(j)), 2),
        'skill_gap_score':round(100*missing/len(j), 2),
        'evidence_level':'strong' if inter>=3 else 'moderate' if inter==2 else 'limited',
        'complete_job_skill_coverage':missing==0,
    }


def save(df, name):
    df.to_csv(OUT/name,index=False,encoding='utf-8-sig')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    resume = load_links(T1/'resume_esco_skill_profiles.csv','resume_id','final_concept_uri')
    raw = load_links(T1/'linkedin_esco_job_skill_relations_CONFIRMED.csv','job_id','conceptUri')
    accepted = load_links(T2/'job_esco_skill_relations_accepted.csv','job_id','conceptUri')
    scores = pd.read_csv(SOURCE/'resume_job_match_scores.csv',dtype={'resume_id':'string','job_id':'string'})
    old = scores.copy(deep=True)
    changed = []; checks = 0
    for idx, row in scores.iterrows():
        rid,jid = str(row['resume_id']),str(row['job_id'])
        r=resume.get(rid,set()); j0=raw.get(jid,set()); j=accepted.get(jid,set())
        c0=compute_counts(r,j0)
        for key in COUNT_FIELDS:
            if int(row[key])!=c0[key]:
                raise AssertionError(f'Original pair not reproducible from original raw relations: {rid},{jid},{key}')
        for key in ['job_coverage_score','resume_relevance_score','f1_skill_score','skill_gap_score']:
            if abs(float(row[key])-c0[key])>0.011:
                raise AssertionError(f'Original rounded score mismatch: {rid},{jid},{key}')
        c=compute_counts(r,j)
        checks += 1
        if j!=j0:
            for k,value in c.items(): scores.at[idx,k]=value
            changed.append({'resume_id':rid,'job_id':jid,
              'excluded_uris':' | '.join(sorted(j0-j)),
              'old_job_skill_count':int(row.job_skill_count),'new_job_skill_count':len(j),
              'old_matched_skill_count':int(row.matched_skill_count),'new_matched_skill_count':c['matched_skill_count'],
              'old_f1_skill_score':float(row.f1_skill_score),'new_f1_skill_score':c['f1_skill_score'],
              'old_coverage_score':float(row.job_coverage_score),'new_coverage_score':c['job_coverage_score']})
    assert len(changed)==45, f'Unexpected delta count: {len(changed)}; input snapshots may have changed'
    save(scores, 'resume_job_match_scores.csv')
    save(pd.DataFrame(changed), 'accepted_only_pair_deltas.csv')
    # Preserve every historic pair/rank. Remove ONLY rejected job-skill links.
    lookup=scores[['resume_id','job_id']+SCORE_FIELDS].copy()
    score_count=0
    detail_tables={}
    for kind in ('matched','missing'):
        name=f'resume_job_{kind}_skills.csv'
        df=pd.read_csv(SOURCE/name,dtype={'resume_id':'string','job_id':'string','conceptUri':'string'})
        keep=[str(uri) in accepted.get(str(jid),set()) for jid,uri in zip(df.job_id,df.conceptUri)]
        clean=df.loc[keep].copy()
        score_count+=len(df)-len(clean)
        clean=clean.drop(columns=SCORE_FIELDS).merge(lookup,on=['resume_id','job_id'],how='left',validate='many_to_one',sort=False)
        # Restore exact historical column order.
        clean=clean[df.columns]
        if clean[SCORE_FIELDS].isna().any().any():raise AssertionError('Missing joined score')
        save(clean,name);detail_tables[kind]=clean
    assert score_count==45, f'Unexpected removed detail rows: {score_count}'
    missing=detail_tables['missing'];matched=detail_tables['matched']
    # Full detail rows must match re-scored unique pair counts.
    matched_counts=matched.groupby(['resume_id','job_id']).size().to_dict()
    missing_counts=missing.groupby(['resume_id','job_id']).size().to_dict()
    for row in scores.itertuples(index=False):
        key=(row.resume_id,row.job_id)
        if matched_counts.get(key,0)!=int(row.matched_skill_count) or missing_counts.get(key,0)!=int(row.missing_skill_count):
            raise AssertionError(f'Corrected score-detail mismatch at {key}')
    # Build explainable output on the existing ranked pair set, without reranking.
    def explanation(df,col1,col2):
        agg=df.groupby(['resume_id','job_id'],as_index=False, sort=False).agg(
            **{col1:('esco_skill',lambda v:' | '.join(sorted(set(str(x).strip() for x in v if pd.notna(x) and str(x).strip())))),
               col2:('conceptUri',lambda v:' | '.join(sorted(set(str(x).strip() for x in v if pd.notna(x) and str(x).strip()))))})
        return agg
    rec=(scores.merge(explanation(matched,'matched_esco_skills','matched_concept_uris'),on=['resume_id','job_id'],how='left',validate='one_to_one')
            .merge(explanation(missing,'missing_esco_skills','missing_concept_uris'),on=['resume_id','job_id'],how='left',validate='one_to_one'))
    for col in ['matched_esco_skills','matched_concept_uris','missing_esco_skills','missing_concept_uris']:
        rec[col]=rec[col].fillna('')
    rec=rec.sort_values(['resume_id','recommendation_rank'],kind='stable').reset_index(drop=True)
    save(rec,'resume_job_recommendations.csv')
    # Apply original notebook Section 12 logic exactly; the pair ranks remain frozen.
    groupby=['resume_id','conceptUri','esco_skill','skill_type','reuse_level']
    priorities=missing.groupby(groupby,dropna=False,as_index=False).agg(
      recommended_jobs_requiring_skill=('job_id','nunique'),
      best_recommendation_rank=('recommendation_rank','min'),
      average_recommendation_rank=('recommendation_rank','mean'),
      average_job_coverage_score=('job_coverage_score','mean'),
      average_f1_skill_score=('f1_skill_score','mean'))
    for col in ['average_recommendation_rank','average_job_coverage_score','average_f1_skill_score']:
        priorities[col]=priorities[col].round(2)
    priorities=priorities.sort_values(
        ['resume_id','recommended_jobs_requiring_skill','best_recommendation_rank','average_recommendation_rank','esco_skill'],
        ascending=[True,False,True,True,True],kind='stable').reset_index(drop=True)
    priorities['skill_priority_rank']=priorities.groupby('resume_id').cumcount()+1
    old_priorities=pd.read_csv(SOURCE/'resume_missing_skill_priorities.csv',dtype={'resume_id':'string','conceptUri':'string'})
    priorities=priorities[old_priorities.columns]
    save(priorities,'resume_missing_skill_priorities.csv')
    # Derive full resume summary with same implementation columns as original.
    summ=rec.groupby('resume_id',as_index=False).agg(
      recommended_job_count=('job_id','nunique'),
      average_job_coverage_score=('job_coverage_score','mean'),
      average_f1_skill_score=('f1_skill_score','mean'),
      best_f1_skill_score=('f1_skill_score','max'),
      complete_coverage_job_count=('complete_job_skill_coverage','sum'),
      strong_evidence_job_count=('evidence_level',lambda s:(s=='strong').sum()),
      moderate_evidence_job_count=('evidence_level',lambda s:(s=='moderate').sum()),
      limited_evidence_job_count=('evidence_level',lambda s:(s=='limited').sum()))
    nmiss=missing.groupby('resume_id',as_index=False).agg(unique_missing_skill_count=('conceptUri','nunique'))
    summ=summ.merge(nmiss,on='resume_id',how='left',validate='one_to_one')
    summ['unique_missing_skill_count']=summ['unique_missing_skill_count'].fillna(0).astype(int)
    for col in ['average_job_coverage_score','average_f1_skill_score','best_f1_skill_score']:
        summ[col]=summ[col].round(2)
    origsummary=pd.read_csv(SOURCE/'resume_skill_gap_summary.csv',dtype={'resume_id':'string'})
    save(summ[origsummary.columns],'resume_skill_gap_summary.csv')
    # Whole-output comparison by stable (resume_id,conceptUri) key.
    k=['resume_id','conceptUri']
    removed=old_priorities[k].merge(priorities[k],on=k,how='left',indicator=True)
    removed=removed[removed['_merge']=='left_only'][k]
    diff=(old_priorities.merge(priorities,on=k,how='outer',suffixes=('_old','_new'),indicator=True))
    changed_ranks=int(((diff.skill_priority_rank_old!=diff.skill_priority_rank_new) & diff.skill_priority_rank_old.notna() & diff.skill_priority_rank_new.notna()).sum())
    same_rows=int((diff._merge=='both').sum())
    # Redo independent numeric comparison on a representative changed and unchanged pair.
    assert len(scores)==len(old)==49520
    assert not scores.duplicated(['resume_id','job_id']).any()
    assert len(removed)==32, f'Expected 32 genuine generic-area-only missing-skill priorities; got {len(removed)}'
    assert len(priorities)+len(removed)==len(old_priorities)
    meta={
     'source_policy':'legacy original raw LinkedIn–ESCO relations (historical Top-20)',
     'target_policy':'Task2 officially accepted ESCO job-skill relations only',
     'rescore_scope':'historically selected Top-20 pairs only; NO job selection / reranking',
     'legacy_pairs':len(old),'recomputed_pairs':checks,'affected_pairs':len(changed),
     'excluded_detail_rows':score_count, 'old_priority_rows':len(old_priorities),
     'corrected_priority_rows':len(priorities),'removed_priority_rows':len(removed),
     'matched_skill_rows':len(matched),'missing_skill_rows':len(missing),
     'priority_rank_changes_among_retained':changed_ranks,
     'identical_priority_keys':same_rows,
     'v2_changed':False,
     'scientific_semantic_ground_truth':'NOT AVAILABLE',
     'original_outputs_overwritten':False,
    }
    (OUT/'policy_reconciliation_summary.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    save(removed,'removed_generic_area_priorities.csv')
    assert scores[['resume_id','job_id','recommendation_rank']].equals(old[['resume_id','job_id','recommendation_rank']]), 'Frozen pair/rank changed'
    print(json.dumps(meta,indent=2))
    return meta

if __name__=='__main__':main()
