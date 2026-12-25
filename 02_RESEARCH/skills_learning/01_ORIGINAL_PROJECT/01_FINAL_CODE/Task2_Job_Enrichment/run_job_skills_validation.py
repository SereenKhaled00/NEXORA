"""Run the OFFICIAL NEXORA GP2 Task 2 LinkedIn–ESCO job-skill component.

Does not alter the frozen legacy Job Recommendation Enrichment component.
Usage: python run_job_skills_validation.py
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd
from job_skills_component import read_inputs, validate_job_skills, sha256_file


def find_package(start: Path) -> Path:
    for path in [start.resolve(), *start.resolve().parents]:
        if path.name == 'FINAL_MEMBER_PACKAGE' and (path/'01_FINAL_CODE').is_dir():
            return path
    raise FileNotFoundError('FINAL_MEMBER_PACKAGE not found; execute from its directory tree')


def locations(root):
    data=root/'02_FINAL_DATA/Task2_Job_Enrichment'
    return {
        'inputs':data/'Input_References',
        'outputs':data/'Final_Outputs'/'Job_Skills',
        'dictionary':data/'Data_Dictionary',
        'qa':root/'03_TESTS/Task2_Job_Enrichment/Job_Skills',
        'experiment':root/'04_EXPERIMENTS/Task2_Job_Enrichment/Job_Skills',
        'manifest':data/'Manifests',
    }


def generate_dictionary(accepted, excluded, profiles):
    descriptions={
        'job_id':'Original LinkedIn job ID (string, no invented IDs).',
        'conceptUri':'Exact ESCO v1.2.1 concept URI. Technical URI validity is not semantic truth.',
        'esco_skill':'Upstream mapped label, preserved from source.',
        'skillType':'Upstream skill type; generic digital competence areas excluded from accepted skills.',
        'reuseLevel':'Upstream ESCO reuse level, validated against available reference metadata.',
        'matched_aliases':'Raw alias evidence from upstream mapping (not independently human-reviewed).',
        'reference_preferredLabel':'Canonical preferred label from ESCO Core v1.2.1.',
        'reference_skillType':'Skill type in ESCO Core. May be blank for generic digital competence areas.',
        'reference_reuseLevel':'Reuse level in ESCO Core.',
        'reference_conceptType':'ESCO reference conceptType.',
        'validation_reason':'Specific technical acceptance/exclusion rule.',
        'validation_status':'Accepted_ESCO_Reference or Excluded_From_Accepted_Evidence.',
        'raw_relation_count':'Number of raw mapped rows for this job.',
        'excluded_relation_count':'Number of relations not treated as accepted evidence.',
        'accepted_skill_count':'Number of unique accepted ESCO skills for this job.',
        'accepted_esco_skill_uris':'JSON list of accepted ESCO skill URIs; sorted, unique.',
        'skill_evidence_status':'accepted if at least one accepted URI, otherwise unknown.',
        'unknown_reason':'Why the job has no accepted ESCO relationship evidence.',
        'evidence_interpretation':'Interpretation and limits of the technical mapping evidence.',
    }
    rows=[]
    for file, frame in [('job_esco_skill_relations_accepted.csv',accepted),('job_esco_skill_excluded_relationships_audit.csv',excluded),('job_esco_skill_profiles.csv',profiles)]:
        for field in frame.columns:
            rows.append({'output_file':file,'column':field,'dtype':str(frame[field].dtype),'description':descriptions.get(field,'Reference or source metadata copied for auditability.')})
    return pd.DataFrame(rows)


def write_manifests(root:Path):
    paths=locations(root)
    input_files=[p for p in paths['inputs'].glob('*.csv') if p.is_file()]
    # Full Task 2 code + QA + experiment + outputs; manifest itself intentionally excluded
    output_files=[]
    for p in [root/'01_FINAL_CODE/Task2_Job_Enrichment',paths['outputs'], paths['dictionary'],root/'03_TESTS/Task2_Job_Enrichment',root/'04_EXPERIMENTS/Task2_Job_Enrichment']:
        if p.exists():output_files.extend(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts and x.suffix!='.pyc')
    def inventory(files):
        return pd.DataFrame([{'relative_path':x.relative_to(root).as_posix(),'bytes':x.stat().st_size,'sha256':sha256_file(x)} for x in sorted(files)])
    paths['manifest'].mkdir(parents=True,exist_ok=True)
    inventory(input_files).to_csv(paths['manifest']/'task2_input_inventory.csv',index=False,encoding='utf-8-sig')
    inventory(output_files).to_csv(paths['manifest']/'task2_output_inventory.csv',index=False,encoding='utf-8-sig')
    return len(input_files),len(output_files)


def run_component(root:Path, finalize_manifest:bool=True):
    p=locations(root)
    for k,v in p.items():v.mkdir(parents=True,exist_ok=True)
    r_file=p['inputs']/'linkedin_esco_job_skill_relations_CONFIRMED.csv'
    s_file=p['inputs']/'clean_skills.csv'
    j_file=p['inputs']/'final_job_dataset_edit.csv'
    for file in [r_file,s_file,j_file]:
        if not file.is_file():raise FileNotFoundError(f'Missing packaged input: {file}')
    relations, skills, jobs=read_inputs(r_file,s_file,j_file)
    accepted,excluded,profiles,metrics,qa=validate_job_skills(relations,skills,jobs)
    outputs={
        'job_esco_skill_relations_accepted.csv':accepted,
        'job_esco_skill_excluded_relationships_audit.csv':excluded,
        'job_esco_skill_profiles.csv':profiles,
    }
    for name,frame in outputs.items():
        frame.to_csv(p['outputs']/name,index=False,encoding='utf-8-sig')
    generate_dictionary(accepted,excluded,profiles).to_csv(p['dictionary']/'job_skills_data_dictionary.csv',index=False,encoding='utf-8-sig')
    qa.to_csv(p['qa']/'job_esco_skill_validation_qa_report.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame([{'metric':k,'value':v} for k,v in metrics.items()]).to_csv(p['qa']/'job_esco_skill_validation_metrics.csv',index=False,encoding='utf-8-sig')
    (p['experiment']/'job_skill_validation_summary.json').write_text(json.dumps({'evaluation_type':'Automated ESCO reference / structural validation; no independent semantic ground truth','esco_version':'1.2.1','metrics':metrics,'qa_passed':int(qa.passed.sum()),'qa_total':len(qa)},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    # A diagnostic sample of *actual* job-profile rows, not manually annotated ground truth.
    with_skills=profiles[profiles['accepted_skill_count']>0].head(3)
    unknown=profiles[profiles['accepted_skill_count']==0].head(3)
    sample=pd.concat([with_skills,unknown],ignore_index=True)
    sample.to_csv(p['experiment']/'job_skills_sample_expected_profiles.csv',index=False,encoding='utf-8-sig')
    if not qa.passed.all():
        raise AssertionError('Official Job Skills QA failed: '+', '.join(qa.loc[~qa.passed,'check_name'].tolist()))
    if finalize_manifest:
        n_input,n_output=write_manifests(root)
    else:n_input=n_output=0
    print('=== Official NEXORA GP2 Task 2: Job–ESCO Skills ===')
    for k,v in metrics.items():print(f'{k}: {v:,}')
    print(f'QA: {int(qa.passed.sum())}/{len(qa)} PASS')
    if finalize_manifest:print(f'Manifests: {n_input} inputs; {n_output} code/output/test files')
    print('TASK 2 OFFICIAL JOB SKILLS: PASS')
    return {'metrics':metrics,'qa':qa,'accepted':accepted,'excluded':excluded,'profiles':profiles}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package-root',type=Path,default=None)
    args=parser.parse_args()
    root=args.package_root.resolve() if args.package_root else find_package(Path(__file__).resolve().parent)
    run_component(root)
