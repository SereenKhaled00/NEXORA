"""Verify saved NEXORA artifacts and build report-ready CSVs; not a clean rerun."""
from pathlib import Path
import hashlib, json, shutil
import pandas as pd
import numpy as np

def sha(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def read(path): return pd.read_csv(path,dtype=str,keep_default_na=False)
def load(path): return json.loads(path.read_text(encoding='utf-8'))
def verify_manifest(root, manifest):
    m=read(manifest); key='relative_path' if 'relative_path' in m else 'file'
    if m.empty or not m[key].is_unique: return False, len(m), 'empty or duplicate manifest entries'
    errors=[]; notes=[]
    for r in m.to_dict('records'):
        p=((root if key=='relative_path' else manifest.parent)/r[key]).resolve()
        if not p.is_relative_to(root) or not p.is_file(): errors.append(r[key]+': missing or unsafe'); continue
        if p.stat().st_size!=int(r['size_bytes']) or sha(p)!=r['sha256']:
            # Jupyter autosave can alter outputs and metadata. Only accept this
            # specific notebook if its ordered cell sources still match the release.
            if r[key]=='03_Operational_Evaluation_and_Impact.ipynb':
                n=load(p); cells=[(c['cell_type'], ''.join(c['source'])) for c in n['cells']]
                digest=hashlib.sha256(json.dumps(cells,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
                if digest=='fd73246a08b56c31e8c9f34b6ea8a469b4300db6fdb0ffc39f7781fcff9fc780':
                    notes.append(r[key]+': byte hash changed; released cell sources match');continue
            errors.append(r[key]+': fingerprint/size mismatch')
    return not errors,len(m),'; '.join(errors+notes)

def run(root):
    root=Path(root).resolve(); out=root/'validation/final_cross_module'; out.mkdir(parents=True,exist_ok=True)
    v=root/'validation'; d=root/'outputs/direct_recommendations/v1_2'; c=root/'outputs/related_occupations/v1_2'; i=root/'evaluation/operational_impact'; e=root/'evaluation/comparative/v1_2'; s=root/'evaluation/weight_sensitivity/v1_2'; a=root/'evaluation/aud10_automated'; checks=[]
    def check(name,ok,detail=''): checks.append({'check':name,'status':'PASS' if bool(ok) else 'FAIL','detail':str(detail)})
    for p in [v/'runtime_input_manifest.csv',d/'run_manifest.csv',c/'run_manifest.csv',i/'impact_manifest.csv',e/'run_manifest.csv',s/'run_manifest.csv',a/'run_manifest.csv']:
        ok,n,detail=verify_manifest(root,p); check('Manifest: '+p.relative_to(root).as_posix(),ok,f'{n} entries; {detail}')
    qa_specs=[('job_id_integrity_qa.csv',7),('job_title_qa.csv',7),('job_universe_and_onet_qa.csv',26),('esco_resume_integration_qa.csv',26),('runtime_handoff_qa.csv',12),('engine_baseline/baseline_comparison_qa.csv',37),('engine_baseline/baseline_structural_qa.csv',13),('corrected_engine_structural_qa.csv',13),('career_source_qa.csv',10),('career_baseline/baseline_comparison_qa.csv',16),('career_baseline/structural_qa.csv',13)]
    for p,n in [(v/f,n) for f,n in qa_specs]+[(c/'structural_qa.csv',13),(i/'impact_qa.csv',17),(e/'qa.csv',18),(s/'qa.csv',18),(a/'qa.csv',12)]:
        q=read(p);check('Saved QA: '+p.relative_to(root).as_posix(),len(q)==n and q.status.eq('PASS').all(),f'{q.status.eq("PASS").sum()}/{len(q)}; expected {n}')
    # Stop before using unverified artifacts for report generation.
    def gate():
        q=pd.DataFrame(checks);q.to_csv(out/'final_qa.csv',index=False);print(q.to_string(index=False));assert q.status.eq('PASS').all(),'Final QA failed. Inspect validation/final_cross_module/final_qa.csv.'
    gate()
    config=load(root/'config/project_config.json'); dm=load(d/'output_statistics.json'); cm=load(c/'output_statistics.json'); im=load(i/'impact_summary.json'); em=load(e/'summary.json'); sm=load(s/'summary.json'); am=load(a/'summary.json'); dh=sha(d/'direct_recommendations.csv'); rh=sha(v/'runtime_input_manifest.csv'); sample=sha(root/'data/historical/rq1_evaluation_sample_manifest.csv')
    check('Same runtime snapshot',all(x['runtime_manifest_sha256']==rh for x in [dm,cm,em,sm]))
    check('Same corrected recommendation snapshot',cm['direct_recommendations_sha256']==em['direct_sha256']==sm['direct_sha256']==dh)
    check('Same evaluation sample',em['sample_sha256']==sm['sample_sha256']==sample)
    check('Same resume processing version',all(x['resume_processing_version']==config['resume_processing_version']=='v1.2' for x in [dm,cm,im,em,sm]))
    check('Same approval status',all(x['release_status']==config['release_status'] for x in [dm,cm,im,em,sm]))
    check('Original ranking configuration retained',config['ranking']['title_weight']==0.7 and config['ranking']['esco_weight']==0.3 and config['ranking']['skill_smoothing_constant']==3)
    direct=read(d/'direct_recommendations.csv'); evidence=read(d/'skill_evidence.csv'); status=read(d/'resume_status.csv'); career=read(c/'career_opportunities.csv'); old=read(v/'engine_baseline/direct_recommendations.csv'); oldc=read(v/'career_baseline/career_opportunities.csv'); jobs=read(root/'data/processed/job_profiles_runtime.csv'); resumes=read(root/'data/processed/resume_profiles_final_v1_2.csv'); eligible=set(resumes.loc[resumes.usable_for_matching_final.str.lower().eq('true'),'resume_id']); pair=lambda f:set(zip(f.resume_id,f.job_id)); ranks=lambda f:set(zip(f.resume_id,f.job_id,f['rank']))
    check('Direct/evidence row and rank agreement',len(direct)==len(evidence)==len(pair(direct))==len(pair(evidence))==dm['direct_pairs'] and ranks(direct)==ranks(evidence))
    check('Eligible status coverage',status.resume_id.is_unique and set(status.resume_id)==eligible and len(eligible)==dm['eligible_resumes'])
    check('Direct counts reconcile',status.recommendation_count.astype(int).eq(status.resume_id.map(direct.groupby('resume_id').size()).fillna(0)).all())
    check('Direct coverage reconciles',direct.resume_id.nunique()==dm['resumes_receiving_recommendations'] and abs(100*direct.resume_id.nunique()/len(eligible)-dm['coverage_percent'])<1e-9)
    check('Career counts reconcile',len(career)==len(pair(career))==cm['corrected_pairs'] and career.resume_id.nunique()==cm['corrected_resumes_receiving'] and career.job_id.nunique()==cm['distinct_corrected_jobs'])
    check('Career tiers reconcile',career.relatedness_tier.value_counts().to_dict()==cm['corrected_tier_counts'])
    check('No direct-career overlap',not(pair(career)&pair(direct)))
    check('Career eligibility remains unverified',career.eligibility_verified.str.lower().eq('false').all())
    check('All job and resume IDs known',set(direct.job_id)|set(career.job_id)<=set(jobs.job_id) and (set(direct.resume_id)|set(career.resume_id))<=eligible)
    for label,b,f,meta in [('Direct',old,direct,im),('Career',oldc,career,cm)]:
        x,y=pair(b),pair(f);check(label+' pair change accounting',len(x&y)==meta['shared_pairs'] and len(x-y)==meta['removed_pairs'] and len(y-x)==meta['added_pairs'])
    pop=read(e/'population_summary.csv'); metrics=read(e/'metrics_summary.csv'); ci=read(e/'paired_bootstrap_ci.csv'); sens=read(s/'sensitivity_summary.csv'); diag=read(a/'diagnostic_summary.csv')
    check('Comparative outputs complete',len(pop)==6 and len(metrics)==14 and len(ci)==36 and em['comparison_sample']==40 and em['bootstrap_replicates']==100000)
    check('Sensitivity grid complete',len(sens)==36 and sm['configurations']==18 and sm['sample_size']==40 and not sens.duplicated(['alpha','k','scenario']).any())
    mc=metrics[(metrics.evaluation_group=='comparative')&(metrics.experiment=='Hybrid')].set_index('scenario'); sc=sens[(sens.alpha.astype(float)==.7)&(sens.k.astype(int)==3)].set_index('scenario');check('Original sensitivity precision and coverage agree with Module 04',set(mc.index)==set(sc.index) and all(np.allclose(mc[col].astype(float).sort_index(),sc[col].astype(float).sort_index(),atol=1e-9,rtol=0) for col in ['mean_p_at_5','mean_resume_skill_coverage']))
    observed=int(diag.loc[diag.metric.eq('found_in_any_field'),'count'].iloc[0]);check('AUD-10 accounting',am['population']==878724 and observed+am['flagged_relationships']==am['population'] and am['semantic_precision'] is None and am['manual_semantic_review']=='NOT_CONDUCTED' and not am['ranking_inputs_changed'])
    gate()
    report=root/'handoff/report_evidence_candidate'; report.mkdir(parents=True,exist_ok=True)
    for p,name in [(pop,'ranking_population_and_ablation.csv'),(metrics,'comparative_proxy_metrics.csv'),(ci,'paired_bootstrap_95ci.csv'),(sens,'weight_smoothing_sensitivity.csv'),(diag,'aud10_textual_diagnostics.csv')]:p.to_csv(report/name,index=False)
    rows=[('Direct pairs',len(old),len(direct)),('Resumes receiving direct recommendations',old.resume_id.nunique(),direct.resume_id.nunique()),('Direct coverage (%)',100*old.resume_id.nunique()/len(eligible),dm['coverage_percent']),('Career pairs',len(oldc),len(career)),('Resumes receiving career opportunities',oldc.resume_id.nunique(),career.resume_id.nunique()),('Distinct career job postings',oldc.job_id.nunique(),career.job_id.nunique()),('Primary-Short career pairs',int(oldc.relatedness_tier.eq('Primary-Short').sum()),int(career.relatedness_tier.eq('Primary-Short').sum())),('Primary-Long career pairs',int(oldc.relatedness_tier.eq('Primary-Long').sum()),int(career.relatedness_tier.eq('Primary-Long').sum()))]
    pd.DataFrame(rows,columns=['metric','historical_v1_0','corrected_v1_2']).to_csv(report/'operational_comparison.csv',index=False)
    for source,name in [(d/'output_statistics.json','direct_summary.json'),(c/'output_statistics.json','career_summary.json'),(i/'impact_summary.json','direct_impact_summary.json'),(e/'summary.json','comparative_summary.json'),(s/'summary.json','sensitivity_summary.json'),(a/'summary.json','aud10_summary.json')]:shutil.copyfile(source,report/name)
    audit=[('AUD-02','Operational reruns verified for recommendation and career modules','Team approval; skill-gap/course rerun; report and team reconciliation'),('AUD-03','Saved artifact and code manifest checks completed','Original mapping/extraction/career-index generation code; clean rerun; full team test logs and web setup'),('AUD-05','Proxy evaluation and nominal paired bootstrap evidence available','Insert exact rubric, intervals and limitations into report'),('AUD-06','Pool-restricted baseline named in experiment','Update report'),('AUD-07','18-setting sensitivity evidence available','Document rationale; no automatic weight changes'),('AUD-10','Automated textual/reference consistency only','Original extraction method/code and supervisor acceptance of alternative to manual evaluation')]
    pd.DataFrame(audit,columns=['audit_id','evidence','open_requirements']).to_csv(report/'audit_status_matrix.csv',index=False)
    summary={'status':'SAVED_ARTIFACT_QA_PASS','release_status':config['release_status'],'checks_passed':len(checks),'clean_environment_reproduction':'NOT_RUN_BY_THIS_MODULE','official_delivery':'NOT_FINAL','aud10_status':am['audit_status']};(report/'verification_status.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    pd.DataFrame([{'file':p.name,'size_bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(report.iterdir()) if p.is_file() and p.name!='report_manifest.csv']).to_csv(report/'report_manifest.csv',index=False)
    print(json.dumps(summary,indent=2));print('SAVED ARTIFACT QA AND REPORT EVIDENCE: PASS');return summary
