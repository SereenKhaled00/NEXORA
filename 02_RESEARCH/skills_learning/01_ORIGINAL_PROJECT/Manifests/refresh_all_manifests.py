#!/usr/bin/env python3
"""Regenerate task-local SHA-256 inventories and exhaustive root manifest LAST.

Run AFTER all Notebook saves, tests, data regenerations and documentation edits.
Every path is relative to FINAL_MEMBER_PACKAGE, no machine-specific inputs.
The root manifest deliberately excludes itself (self-hash impossible).
"""
from pathlib import Path
import csv,hashlib
R=next((x for x in Path(__file__).resolve().parents if x.name=='FINAL_MEMBER_PACKAGE'),None)
if R is None:raise RuntimeError('FINAL_MEMBER_PACKAGE root missing')

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for z in iter(lambda:f.read(2**20),b''):h.update(z)
    return h.hexdigest()

def refresh(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);header=list(reader.fieldnames or []);items=list(reader)
    if 'sha256' not in header:raise ValueError('No sha256 column in '+str(p))
    for row in items:
        col='relative_path' if 'relative_path' in row else 'file_path'
        rel=row[col].replace('\\','/').lstrip('./')
        rel=Path(rel).as_posix()
        if rel.startswith('../') or Path(rel).is_absolute():raise ValueError('Unsafe manifest path '+rel)
        target=(R/rel).resolve()
        if not target.is_relative_to(R.resolve()) or not target.is_file():
            raise FileNotFoundError('Manifest tracked file missing: '+str(target))
        row[col]=rel
        row['sha256']=sha(target)
        if 'size_bytes' in row:row['size_bytes']=str(target.stat().st_size)
        if 'bytes' in row:row['bytes']=str(target.stat().st_size)
        if 'size_mb' in row:row['size_mb']=f'{target.stat().st_size/1048576:.3f}'
        if 'exists' in row:row['exists']='True'
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=header);writer.writeheader();writer.writerows(items)
    print('REFRESHED',p.relative_to(R).as_posix(),len(items),flush=True)

if __name__=='__main__':
    list_=[
      '02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/Manifests/task1_input_inventory.csv',
      '02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/Manifests/task1_output_inventory.csv',
      '02_FINAL_DATA/Task2_Job_Enrichment/Manifests/task2_input_inventory.csv',
      '02_FINAL_DATA/Task2_Job_Enrichment/Manifests/task2_output_inventory.csv',
      '02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Manifests/task3_input_inventory.csv',
      '02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Manifests/task3_output_inventory.csv',
      '02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Manifests/task3_generic_component_manifest.csv',
      '02_FINAL_DATA/Task4_RQ4_Evaluation/Manifests/rq4_input_inventory.csv',
      '02_FINAL_DATA/Task4_RQ4_Evaluation/Manifests/rq4_output_inventory.csv',
      '02_FINAL_DATA/Task5_Course_Recommendations/Manifests/task5_input_inventory.csv',
      '02_FINAL_DATA/Task5_Course_Recommendations/Manifests/task5_output_inventory.csv',
      '02_FINAL_DATA/Task5_Course_Recommendations/Manifests/task5_closeout_manifest.csv'
    ]
    for name in list_:refresh(R/name)
    root_manifest=R/'Manifests/FINAL_ALL_FILES_SHA256.csv'
    files=sorted(p for p in R.rglob('*') if p.is_file() and p!=root_manifest)
    with root_manifest.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['relative_path','size_bytes','sha256']);w.writeheader()
        for p in files:w.writerow({'relative_path':p.relative_to(R).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p)})
    print('ROOT MANIFEST',len(files),'files (manifest itself excluded)',flush=True)
