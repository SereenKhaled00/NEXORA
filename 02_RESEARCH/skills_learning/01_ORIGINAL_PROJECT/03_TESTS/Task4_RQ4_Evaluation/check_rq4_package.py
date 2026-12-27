"""Check task4 manifests & outputs after final packaging.

If notebook or output files were changed on your local computer, refresh manifests first.
"""
from pathlib import Path
import csv
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
TASK='Task4_RQ4_Evaluation'
MANIFEST_ROOT=ROOT/'02_FINAL_DATA'/TASK/'Manifests'

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()

def main():
    for name in ('rq4_input_inventory.csv','rq4_output_inventory.csv'):
        path=MANIFEST_ROOT/name
        with path.open(encoding='utf-8-sig',newline='') as f:
            items=list(csv.DictReader(f))
        if not items: raise AssertionError('Empty '+name)
        for row in items:
            target=ROOT/row['relative_path']
            if not target.is_file() or target.stat().st_size!=int(row['bytes']) or sha(target)!=row['sha256']:
                raise AssertionError(f"Invalid or out-of-date manifest entry: {target}")
        print(f'{name}: {len(items)}/{len(items)} SHA-256 PASS')
    with (ROOT/'02_FINAL_DATA'/TASK/'Outputs'/'rq4_automated_results_summary.json').open() as f:
        s=json.load(f)
    assert s['n_observed_set_oracle_passed']==13
    assert s['n_technical_QA_passed']==18
    assert all(s[x] is None for x in ('real_precision','real_recall','real_f1'))
    assert not s['independent_ground_truth_procedurally_verified']
    print('RQ4 package sanity checks: PASS (semantic accuracy remains not established)')

if __name__=='__main__':main()
