"""Verify or explicitly refresh SHA-256 manifest for the additive official Task 3 component.

Default is --verify. This does not touch any frozen upstream input/output snapshot.
"""
import argparse
import csv
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[2]
BASE = Path('FINAL_MEMBER_PACKAGE')
TASK = 'Task3_Resume_Job_Skill_Gap'
C = Path('01_FINAL_CODE') / TASK
D = Path('02_FINAL_DATA') / TASK
T = Path('03_TESTS') / TASK
E = Path('04_EXPERIMENTS') / TASK

FILES = [
    C/'generic_skill_gap.py', C/'run_generic_skill_gap.py',
    C/'02_Generic_Skill_Gap_Model.ipynb', C/'README_Generic_Component.md', C/'EXPLANATION_AR.md',
    D/'Data_Dictionary'/'generic_skill_gap_data_dictionary.csv',
    T/'test_generic_skill_gap.py', T/'validate_generic_skill_gap.py',
    T/'generic_skill_gap_qa_report.csv', T/'generic_skill_gap_legacy_sample_comparison.csv',
    T/'generic_skill_gap_input_snapshot_audit.csv',
    E/'generic_skill_gap_scope.md',
    D/'Manifests'/'refresh_generic_manifest.py',
]
for f in ['sample_resume_profiles.csv','sample_job_profiles.csv','sample_resume_job_pairs.csv','real_snapshot_pairs_sample.csv']:
    FILES.append(D/'Generic_Sample_Inputs'/f)
FILES.append(D/'Generic_Expected_Outputs'/'sample_expected_skill_gap.csv')
for f in ['generic_skill_gap_sample_results.csv','generic_skill_gap_sample_skill_details.csv',
          'generic_skill_gap_real_snapshot_results.csv','generic_skill_gap_real_snapshot_skill_details.csv']:
    FILES.append(D/'Generic_Outputs'/f)
MANIFEST = HERE / 'task3_generic_component_manifest.csv'


def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):
            h.update(b)
    return h.hexdigest()


def rows_now():
    out=[]
    for path in sorted(FILES,key=str):
        fp=PKG/path
        if not fp.is_file():raise FileNotFoundError(fp)
        out.append({'relative_path':path.as_posix(), 'size_bytes':fp.stat().st_size,'sha256':digest(fp)})
    return out


def main(refresh=False):
    current=rows_now()
    if refresh:
        with MANIFEST.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=['relative_path','size_bytes','sha256']);w.writeheader();w.writerows(current)
        print('Task 3 additive component manifest refreshed:',len(current),'files')
    else:
        if not MANIFEST.is_file():raise FileNotFoundError(MANIFEST)
        with MANIFEST.open(encoding='utf-8-sig',newline='') as f:
            previous=list(csv.DictReader(f))
        norm=lambda x:{'relative_path':x['relative_path'],'size_bytes':int(x['size_bytes']),'sha256':x['sha256']}
        if [norm(x) for x in previous]!=current:
            modified=[a['relative_path'] for a,b in zip(current,previous) if a!=norm(b)]
            raise AssertionError(f'Manifest mismatch: {modified[:10]} (use --refresh only after reviewing changes)')
        print('Task 3 additive component manifest verification:',len(current),'/',len(current),'PASS')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--verify',action='store_true')
    group.add_argument('--refresh',action='store_true')
    args=ap.parse_args()
    main(refresh=args.refresh)
