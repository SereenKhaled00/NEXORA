#!/usr/bin/env python3
"""Validate Task 5 package hashes and 16-check QA; --refresh updates output hashes only."""
from pathlib import Path
import csv,sys,hashlib
ROOT=Path(__file__).resolve().parents[2]
TASK='Task5_Course_Recommendations'
DATA=ROOT/'02_FINAL_DATA'/TASK
MANI=DATA/'Manifests'

def sha256(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def read_csv(p):
    with p.open('r',newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def check_inventory(name):
    f=MANI/name
    rows=read_csv(f)
    for x in rows:
        p=ROOT/x['relative_path']
        if not p.is_file():raise AssertionError(f'Missing file: {p}')
        if sha256(p)!=x['sha256']:raise AssertionError(f'SHA mismatch: {p}')
    print(f'{name}: {len(rows)}/{len(rows)} SHA256 PASS')

def refresh_outputs():
    f=MANI/'task5_output_inventory.csv'
    rows=read_csv(f)
    for x in rows:
        p=ROOT/x['relative_path']
        if not p.is_file():raise FileNotFoundError(p)
        x['size_bytes']=str(p.stat().st_size)
        x['sha256']=sha256(p)
    with f.open('w',newline='',encoding='utf-8-sig') as out:
        w=csv.DictWriter(out,fieldnames=['relative_path','size_bytes','sha256'])
        w.writeheader();w.writerows(rows)
    print('Output SHA manifest updated after local rerun')

if __name__=='__main__':
    check_inventory('task5_input_inventory.csv')
    qa=read_csv(ROOT/'03_TESTS'/TASK/'final_course_recommendation_validation_report.csv')
    assert len(qa)==16 and all(x['status']=='PASS' for x in qa),'Task 5 validation is not 16/16 PASS'
    if '--refresh' in sys.argv:
        refresh_outputs()
    check_inventory('task5_output_inventory.csv')
    print('Task 5 package and final QA: PASS')
