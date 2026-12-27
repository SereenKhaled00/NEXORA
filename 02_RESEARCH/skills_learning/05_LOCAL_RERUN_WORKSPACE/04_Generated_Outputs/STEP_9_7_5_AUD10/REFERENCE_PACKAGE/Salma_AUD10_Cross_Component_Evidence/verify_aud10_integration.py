"""Verify AUD-10 archived evidence against Salma's unchanged operational inputs.
Usage: see README.
This does not regenerate historical extraction or independently establish semantic precision.
"""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import pandas as pd
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for x in ['layan','salma','jobs','concepts','aliases','maymona','out']: p.add_argument('--'+x,required=True)
 a=p.parse_args(); out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 checks=[]
 def check(name,actual,expected):
  checks.append({'check':name,'actual':actual,'expected':expected,'status':'PASS' if actual==expected else 'FAIL'})
 with zipfile.ZipFile(a.layan) as z, zipfile.ZipFile(a.salma) as s:
  read=lambda n,**kw:pd.read_csv(z.open(n),**kw)
  manifest=read('SHA256_MANIFEST.csv')
  selected=manifest[manifest.relative_path.str.contains('aud10|original_sources/ESCO|direct_recommendations/v1_2|source_recovery',case=False)]
  rows=[]
  for r in selected.itertuples(index=False):
   b=z.read(r.relative_path); rows.append({'path':r.relative_path,'size_match':len(b)==r.size_bytes,'sha256_match':sha(b)==r.sha256})
  v=pd.DataFrame(rows); v.to_csv(out/'layan_selected_manifest_verification.csv',index=False)
  check('Selected Layan manifest matches',int((v.size_match&v.sha256_match).sum()),len(v))
  inputs=pd.read_csv(s.open('AUD02_Evidence/input_source_manifest.csv'))
  def input_hash(name):return inputs.loc[inputs.path.str.endswith('/'+name),'sha256'].iloc[0]
  for filename,local in [('clean_skills.csv',a.concepts),('skill_alias_lookup.csv',a.aliases)]:
   check(filename+' identity',sha(Path(local).read_bytes()),sha(z.read('data/reference/aud10/'+filename)))
  check('Maymona archive identity',sha(Path(a.maymona).read_bytes()),sha(z.read('data/raw/16_v1_2_FOR_TEAM.zip')))
  check('Native resume skills identity',sha(z.read('data/corrected_resumes/resume_esco_skill_profiles.csv')),input_hash('resume_esco_skill_profiles.csv'))
  check('411 exclusion register identity',sha(z.read('data/historical/esco_411_exclusion_audit.csv')),input_hash('ESCO_411_Option_B_Exclusion_Audit.csv'))
  check('Salma job profiles identity',sha(Path(a.jobs).read_bytes()),input_hash('job_esco_skill_profiles.csv'))
  check('Direct recommendation input identity',sha(z.read('outputs/direct_recommendations/v1_2/direct_recommendations.csv')),input_hash('direct_recommendations_v1_2.csv'))
  check('Skill evidence input identity',sha(z.read('outputs/direct_recommendations/v1_2/skill_evidence.csv')),input_hash('skill_evidence_v1_2.csv'))
  ev=read('evaluation/aud10_automated/relationship_textual_evidence.csv.gz',compression='gzip',dtype={'job_id':str,'conceptUri':str})
  j=pd.read_csv(a.jobs,dtype={'job_id':str},keep_default_na=False)
  check('Original relationships',len(ev),878724)
  check('Duplicate original pairs',int(ev.duplicated(['job_id','conceptUri']).sum()),0)
  ex=read('data/reference/aud10/job_esco_skill_excluded_relationships_audit.csv',dtype=str)
  excluded=ev.loc[ev.excluded_for_skill_gap,['job_id','conceptUri']]
  check('Excluded pairs',len(excluded),84)
  check('Exact exclusion key agreement',set(excluded.itertuples(index=False,name=None))==set(ex[['job_id','conceptUri']].itertuples(index=False,name=None)),True)
  acc=ev.loc[~ev.excluded_for_skill_gap]
  check('Accepted links',len(acc),878640)
  check('Accepted concepts',acc.conceptUri.nunique(),3350)
  ag=acc.groupby('job_id').conceptUri.agg(lambda x:tuple(sorted(x)))
  old=j.set_index('job_id').accepted_esco_skill_uris.map(lambda x:tuple(sorted(json.loads(x))) if x else ())
  check('Job-level accepted URI disagreements',sum(ag.get(k,())!=v for k,v in old.items()),0)
  check('Accepted evidence job IDs absent in Salma profiles',len(set(ag.index)-set(old.index)),0)
  check('Jobs with accepted skills',len(ag),119626)
  check('Historical jobs',len(j),123849)
  runtime=read('data/processed/job_profiles_runtime.csv',usecols=['job_id'],dtype=str)
  check('Operational jobs',runtime.job_id.nunique(),123842)
  extra=j.loc[~j.job_id.isin(runtime.job_id),['job_id','accepted_skill_count','skill_evidence_status']]
  extra.to_csv(out/'historical_only_jobs.csv',index=False)
  check('Historical-only jobs',len(extra),7)
  check('Historical-only jobs with accepted skills',int((extra.accepted_skill_count!=0).sum()),0)
  check('Operational jobs absent from Salma profiles',len(set(runtime.job_id)-set(j.job_id)),0)
  diag=read('evaluation/aud10_automated/diagnostic_summary.csv')
  diag['recounted']=diag.metric.map(lambda c:int(ev[c].sum()))
  diag['match']=diag['count']==diag.recounted
  diag.to_csv(out/'diagnostic_recount.csv',index=False)
  check('Archived diagnostic metrics recounted',int(diag.match.sum()),len(diag))
  flags=read('evaluation/aud10_automated/diagnostic_flags.csv.gz',compression='gzip',dtype={'job_id':str,'conceptUri':str})
  computed=ev.loc[~(ev.alias_list_valid & ev.all_aliases_in_reference & ev.found_in_any_field & ev.label_matches_reference)]
  check('Flagged relationship count',len(computed),53)
  check('Flagged key agreement',set(computed[['job_id','conceptUri']].itertuples(index=False,name=None))==set(flags[['job_id','conceptUri']].itertuples(index=False,name=None)),True)
  qa=read('evaluation/aud10_automated/qa.csv')
  check('Archived Layan QA passes',int(qa.status.eq('PASS').sum()),12)
  direct=read('outputs/direct_recommendations/v1_2/direct_recommendations.csv',dtype={'resume_id':str,'job_id':str})
  gap=pd.read_csv(s.open(next(n for n in s.namelist() if n.endswith('/operational_top5_skill_gap.csv'))),dtype={'resume_id':str,'job_id':str})
  check('Pair/rank order equality',gap[['resume_id','job_id','rank']].equals(direct[['resume_id','job_id','rank']]),True)
  check('Score equality',gap.recommendation_score.equals(direct.recommendation_score),True)
  check('Direct pairs',len(direct),12355)
  check('Distinct direct jobs',direct.job_id.nunique(),5579)
  check('Direct job IDs missing in Salma profiles',len(set(direct.job_id)-set(j.job_id)),0)
  check('Direct job IDs outside runtime',len(set(direct.job_id)-set(runtime.job_id)),0)
 q=pd.DataFrame(checks);q.to_csv(out/'integration_checks.csv',index=False)
 print(q.to_string(index=False));print(f"{sum(q.status=='PASS')}/{len(q)} PASS")
 if not q.status.eq('PASS').all():raise SystemExit(1)
if __name__=='__main__':main()
