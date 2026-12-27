"""Reconstructed career selection, validated against the full historical output.
Uses the archived, occupation-level opportunity index (not the old resume-level
transition list). The upstream index construction code was not recovered.
"""
from collections import Counter
from pathlib import Path
import json, zipfile, hashlib
import pandas as pd

COLUMNS = ['resume_id','rank','job_id','job_title','primary_onet_soc',
           'related_onet_soc_code','relatedness_tier','relatedness_index',
           'job_opportunity_rank','recommendation_type','source_occupation_evidence','eligibility_verified']
TIERS = {'Primary-Short':0,'Primary-Long':1}
POLICY = {'top_k':5,'max_per_related_occupation':2,'max_per_normalized_title':2,
          'allowed_tiers':list(TIERS),'require_current_job':True,
          'required_occupation_source':'latest_job','exclude_direct_pairs':True,
          'require_usable_for_matching':True,'eligibility_verified':False}
PREFIX='05_Operational_V2_Release_Candidate/'
SOURCE_HASH='98a81dc1f7ff856b38690aa5a8c42023498b88889cb8113b7c455067640f8402'
REFERENCE_HASH='163d25ed07bd7d10bb9f0a4fee04c540139cf9ba80e53231fe3fa724e8d927a1'

def read(path, **kwargs):
    return pd.read_csv(path,dtype=str,keep_default_na=False,**kwargs)

def sha(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def truth(s):
    return s.astype(str).str.strip().str.lower().eq('true')

def eligible_profiles(profiles):
    return profiles.loc[truth(profiles.usable_for_matching_final) & truth(profiles.has_current_job) & profiles.occupation_source.eq('latest_job') & profiles.primary_onet_soc.str.strip().ne('')]

def generate(profiles, opportunities, direct):
    """Recompute resume-level transitions from current corrected profiles.
    Tier priority, numeric relationship index, numeric opportunity rank, and job ID
    define a deterministic order. Cap two per related SOC and normalized title.
    Exclude direct pairs before selection. Rules inferred from archived evidence.
    """
    src=opportunities.loc[opportunities.relatedness_tier.isin(TIERS)].copy()
    src['_tier']=src.relatedness_tier.map(TIERS)
    src['_index']=pd.to_numeric(src.relatedness_index,errors='raise')
    src['_rank']=pd.to_numeric(src.job_opportunity_rank,errors='raise')
    src=src.sort_values(['_tier','_index','_rank','job_id'],kind='stable')
    groups={k:g.to_dict('records') for k,g in src.groupby('target_onet_soc_code')}
    direct_sets=direct.groupby('resume_id').job_id.agg(set).to_dict()
    rows=[]; statuses=[]
    for r in eligible_profiles(profiles).sort_values('resume_id').itertuples(index=False):
        used=set(); sc=Counter(); tc=Counter(); excluded=0
        for j in groups.get(r.primary_onet_soc,[]):
            job=j['job_id']; soc=j['related_onet_soc_code']; title=j['normalized_job_title']
            if job in direct_sets.get(r.resume_id,set()):
                excluded+=1; continue
            if job in used or sc[soc]>=2 or tc[title]>=2: continue
            used.add(job); sc[soc]+=1; tc[title]+=1
            rows.append([r.resume_id,str(len(used)),job,title,r.primary_onet_soc,soc,j['relatedness_tier'],j['relatedness_index'],j['job_opportunity_rank'],'exploratory_career_transition','latest_job_with_current_flag','False'])
            if len(used)==5: break
        statuses.append({'resume_id':r.resume_id,'primary_onet_soc':r.primary_onet_soc,'opportunity_count':len(used),'direct_candidates_skipped_before_stop':excluded})
    return pd.DataFrame(rows,columns=COLUMNS),pd.DataFrame(statuses)

def qa_frame(checks):
    return pd.DataFrame([{'check':k,'status':'PASS' if bool(v) else 'FAIL'} for k,v in checks.items()])

def source_qa(opportunities, jobs, reference):
    keys=['target_onet_soc_code','related_onet_soc_code','relatedness_tier','relatedness_index']
    ref=reference.rename(columns={'O*NET-SOC Code':keys[0],'Related O*NET-SOC Code':keys[1],'Relatedness Tier':keys[2],'Relatedness Index':keys[3]})
    joined=opportunities.merge(jobs[['job_id','gp2_final_onet_soc_code','gp2_mapping_status','title_normalized']],on='job_id',how='left',validate='many_to_one',indicator=True)
    return qa_frame({'source records':len(opportunities)==78867,'reference records':len(ref)==18460,
      'all relationships in ONET reference':set(map(tuple,opportunities[keys].values)).issubset(set(map(tuple,ref[keys].values))),
      'all source job IDs known':joined['_merge'].eq('both').all(),
      'all source job mappings accepted':joined.gp2_mapping_status.isin(['accepted_exact','accepted_manual']).all(),
      'related occupation equals accepted code':joined.related_onet_soc_code.eq(joined.gp2_final_onet_soc_code).all(),
      'source titles equal runtime normalized titles':joined.normalized_job_title.eq(joined.title_normalized).all(),
      'unique source occupation job keys':not opportunities.duplicated(keys[:2]+['job_id']).any(),
      'unique opportunity ranks per relationship':not opportunities.duplicated(keys+['job_opportunity_rank']).any(),
      'no self relationships':opportunities.target_onet_soc_code.ne(opportunities.related_onet_soc_code).all()})

def structural_qa(career, statuses, profiles, opportunities, direct):
    keys=['target_onet_soc_code','related_onet_soc_code','relatedness_tier','relatedness_index','job_id','job_opportunity_rank']
    eligible=eligible_profiles(profiles)
    joined=career.merge(eligible[['resume_id','primary_onet_soc']],on='resume_id',how='left',suffixes=('','_profile'),validate='many_to_one',indicator=True)
    ranks=career.groupby('resume_id')['rank'].agg(list)
    counts=career.groupby('resume_id').size()
    actual=statuses.resume_id.map(counts).fillna(0).astype(int)
    return qa_frame({'unique exploratory pairs':not career.duplicated(['resume_id','job_id']).any(),
      'no direct overlap':not (set(zip(career.resume_id,career.job_id)) & set(zip(direct.resume_id,direct.job_id))),
      'all resume IDs eligible under career policy':joined['_merge'].eq('both').all(),
      'primary SOC matches resume':joined.primary_onet_soc.eq(joined.primary_onet_soc_profile).all(),
      'source opportunity traceability':set(map(tuple,career.rename(columns={'primary_onet_soc':keys[0]})[keys].values)).issubset(set(map(tuple,opportunities[keys].values))),
      'primary tiers only':career.relatedness_tier.isin(TIERS).all(),
      'max five opportunities':counts.le(5).all(),
      'consecutive ranks':all(list(map(int,v))==list(range(1,len(v)+1)) for v in ranks),
      'max two per related SOC':career.groupby(['resume_id','related_onet_soc_code']).size().le(2).all(),
      'max two per normalized title':career.groupby(['resume_id','job_title']).size().le(2).all(),
      'exploratory classification only':career.recommendation_type.eq('exploratory_career_transition').all(),
      'eligibility remains unverified':career.eligibility_verified.eq('False').all(),
      'status coverage and counts':statuses.resume_id.is_unique and set(statuses.resume_id)==set(eligible.resume_id) and actual.eq(statuses.opportunity_count).all()})

def compare_baseline(generated, expected):
    key=['resume_id','rank']; left=generated.sort_values(key).reset_index(drop=True); right=expected.sort_values(key).reset_index(drop=True)
    checks={'schema':list(left.columns)==list(right.columns),'row count':len(left)==len(right),'unique keys':not left.duplicated(key).any() and not right.duplicated(key).any(),'resume/rank alignment':left[key].equals(right[key])}
    for col in COLUMNS:
        checks['exact field: '+col]=col in right and left[col].equals(right[col])
    return qa_frame(checks)

def impact(before,after,profiles):
    b={k:g for k,g in before.groupby('resume_id')}; a={k:g for k,g in after.groupby('resume_id')}; empty=pd.DataFrame(columns=COLUMNS)
    rows=[]
    for rid in sorted(profiles.resume_id):
        x=b.get(rid,empty); y=a.get(rid,empty); old=set(x.job_id); new=set(y.job_id)
        if old!=new: category='Membership Changed' if old and new else ('Newly Receiving' if new else 'No Longer Receiving')
        elif x.job_id.tolist()!=y.job_id.tolist(): category='Order Changed'
        elif not x.reset_index(drop=True).equals(y.reset_index(drop=True)): category='Metadata Changed'
        else: category='Identical'
        rows.append({'resume_id':rid,'before_count':len(x),'after_count':len(y),'shared_pairs':len(old&new),'removed_pairs':len(old-new),'added_pairs':len(new-old),'impact_class':category})
    return pd.DataFrame(rows)

def run(root):
    root=Path(root).resolve(); v=root/'validation'; out=root/'outputs/related_occupations/v1_2'; hist=v/'career_baseline'; out.mkdir(parents=True,exist_ok=True);hist.mkdir(parents=True,exist_ok=True)
    m=read(v/'runtime_input_manifest.csv'); assert m.role.is_unique; paths={}
    for row in m.itertuples(index=False):
        p=root/row.relative_path; assert p.is_file() and sha(p)==row.sha256 and p.stat().st_size==int(row.size_bytes),row.role;paths[row.role]=p
    config=json.loads(paths['project_configuration'].read_text(encoding='utf-8'))
    jobs=read(paths['job_profiles'],usecols=['job_id','gp2_final_onet_soc_code','gp2_mapping_status','title_normalized']); before=read(paths['historical_resume_profiles']); after=read(paths['corrected_resume_profiles'])
    ref_path=root/'data/reference/related_occupations_master.csv'; assert sha(ref_path)==REFERENCE_HASH
    with zipfile.ZipFile(paths['original_operational_archive']) as z:
        raw=z.read(PREFIX+'02_Inputs/nexora_related_occupation_job_opportunities_edit.csv');assert hashlib.sha256(raw).hexdigest()==SOURCE_HASH
        import io
        source=read(io.BytesIO(raw)); old_direct=read(z.open(PREFIX+'03_Outputs/direct_recommendations.csv')); expected=read(z.open(PREFIX+'03_Outputs/career_opportunities.csv'))
    direct_dir=root/'outputs/direct_recommendations/v1_2'; direct_path=direct_dir/'direct_recommendations.csv'; summary_path=direct_dir/'output_statistics.json'; engine_summary=json.loads(summary_path.read_text(encoding='utf-8'))
    assert engine_summary['runtime_manifest_sha256']==sha(v/'runtime_input_manifest.csv') and engine_summary['configuration_sha256']==sha(paths['project_configuration'])
    assert engine_summary['baseline_qa_passed']==37 and engine_summary['corrected_qa_passed']==13
    dm=read(direct_dir/'run_manifest.csv'); assert dm.relative_path.is_unique
    for p in [direct_path,summary_path]:
        match=dm.loc[dm.relative_path.eq(p.relative_to(root).as_posix())];assert len(match)==1 and sha(p)==match.iloc[0].sha256
    new_direct=read(direct_path); assert not new_direct.duplicated(['resume_id','job_id']).any() and len(new_direct)==engine_summary['direct_pairs']
    sq=source_qa(source,jobs,read(ref_path));sq.to_csv(v/'career_source_qa.csv',index=False);print(sq.to_string(index=False));assert sq.status.eq('PASS').all()
    old,old_status=generate(before,source,old_direct);bq=compare_baseline(old,expected);bs=structural_qa(old,old_status,before,source,old_direct)
    bq.to_csv(hist/'baseline_comparison_qa.csv',index=False);bs.to_csv(hist/'structural_qa.csv',index=False);print(bq.to_string(index=False));print(bs.to_string(index=False));assert bq.status.eq('PASS').all() and bs.status.eq('PASS').all(),'Historical reproduction failed; corrected generation blocked.'
    old.to_csv(hist/'career_opportunities.csv',index=False);old_status.to_csv(hist/'career_status.csv',index=False)
    new,new_status=generate(after,source,new_direct);nq=structural_qa(new,new_status,after,source,new_direct);nq.to_csv(out/'structural_qa.csv',index=False);print(nq.to_string(index=False));assert nq.status.eq('PASS').all()
    changes=impact(old,new,after);assert changes.before_count.sum()==len(old) and changes.after_count.sum()==len(new)
    new.to_csv(out/'career_opportunities.csv',index=False);new_status.to_csv(out/'career_status.csv',index=False);changes.to_csv(out/'career_impact_per_resume.csv',index=False)
    summary={'release_status':config['release_status'],'resume_processing_version':'v1.2','source_index_sha256':SOURCE_HASH,'onet_reference_sha256':REFERENCE_HASH,'direct_recommendations_sha256':sha(direct_path),'runtime_manifest_sha256':sha(v/'runtime_input_manifest.csv'),'policy':POLICY,'source_qa':len(sq),'baseline_comparison_qa':len(bq),'baseline_structural_qa':len(bs),'corrected_structural_qa':len(nq),'historical_pairs':len(old),'corrected_pairs':len(new),'historical_resumes_receiving':old.resume_id.nunique(),'corrected_resumes_receiving':new.resume_id.nunique(),'corrected_policy_eligible_profiles':len(new_status),'distinct_corrected_jobs':new.job_id.nunique(),'corrected_tier_counts':new.relatedness_tier.value_counts().to_dict(),'corrected_count_distribution':{str(k):int(n) for k,n in new_status.opportunity_count.value_counts().sort_index().items()},'impact_class_counts':changes.impact_class.value_counts().to_dict(),'shared_pairs':int(changes.shared_pairs.sum()),'removed_pairs':int(changes.removed_pairs.sum()),'added_pairs':int(changes.added_pairs.sum()),'limitation':'Resume-level generator reconstructed from historical evidence; original upstream occupation-level index generation code not recovered. Archived index reused and independently reconciled to accepted mappings and ONET. No candidate suitability inferred.'}
    (out/'output_statistics.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    artifacts=list(out.glob('*.csv'))+list(hist.glob('*.csv'))+[out/'output_statistics.json',v/'career_source_qa.csv',Path(__file__),ref_path,direct_path]
    artifacts=[p for p in artifacts if p.name!='run_manifest.csv'];pd.DataFrame([{'relative_path':p.relative_to(root).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p)} for p in artifacts]).to_csv(out/'run_manifest.csv',index=False)
    print(json.dumps(summary,indent=2));print('RELATED-OCCUPATION EXPLORATION: PASS');return summary
