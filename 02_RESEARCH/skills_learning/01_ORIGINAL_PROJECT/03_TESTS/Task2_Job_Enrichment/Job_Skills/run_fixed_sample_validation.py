"""Compare package-local synthetic fixtures to explicitly specified expected rows."""
from pathlib import Path
import sys
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CODE_DIR=ROOT/'01_FINAL_CODE'/'Task2_Job_Enrichment'
sys.path.insert(0,str(CODE_DIR))
from job_skills_component import validate_job_skills

sample=HERE/'Sample_Fixtures'
rel=pd.read_csv(sample/'sample_input_job_skill_relations.csv',dtype='string',keep_default_na=False)
skills=pd.read_csv(sample/'sample_input_esco_skills.csv',dtype='string',keep_default_na=False)
jobs=pd.read_csv(sample/'sample_input_jobs.csv',dtype='string',keep_default_na=False)
_,excluded,profiles,_,_=validate_job_skills(rel,skills,jobs)
actual=profiles.set_index('job_id')
rows=[]
for r in pd.read_csv(sample/'sample_expected_job_skill_profiles.csv',dtype='string',keep_default_na=False).itertuples(index=False):
    row=actual.loc[r.job_id]
    for label,correct in [
        ('skill_evidence_status',row['skill_evidence_status']==r.expected_evidence_status),
        ('accepted_skill_count',int(row['accepted_skill_count'])==int(r.expected_accepted_skill_count)),
        ('accepted_esco_skill_uris',row['accepted_esco_skill_uris']==r.expected_accepted_uris),
    ]:
        rows.append({'check_name':f'{r.job_id}: {label}','passed':bool(correct)})
for r in pd.read_csv(sample/'sample_expected_exclusions.csv',dtype='string',keep_default_na=False).itertuples(index=False):
    matches=excluded.loc[(excluded['job_id']==r.job_id)&(excluded['conceptUri']==r.conceptUri)]
    rows.append({'check_name':f'{r.job_id}: {r.expected_reason}','passed':bool(len(matches)==1 and matches.iloc[0]['validation_reason']==r.expected_reason)})
report=pd.DataFrame(rows)
report['status']=report['passed'].map({True:'PASS',False:'FAIL'})
report.to_csv(HERE/'fixed_sample_validation_report.csv',index=False,encoding='utf-8-sig')
print(f'Fixed expected-input / expected-output checks: {int(report.passed.sum())}/{len(report)} PASS')
assert report.passed.all(),f'Failed checks: {report.loc[~report.passed,"check_name"].tolist()}'
