"""Compare RQ2 strict results v1.0 vs v1.2 and list resume-level changes on the 120 sample.
usage: python rq2_compare_versions.py RQ2_DIR FROZEN_V10_CSV REFERENCE_CSV
"""
import os
import csv, json, sys
from pathlib import Path
sys.path.insert(0, os.path.join(os.environ.get('NEXORA_RQ2_CHECK', '02_RQ2_FINAL_CHECK'), '02_SCRIPTS'))
from rq2_shared_v2 import compare_items, UNJUDGEABLE

R = Path(sys.argv[1]); F10 = Path(sys.argv[2]); REF = Path(sys.argv[3])
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
a = json.load(open(R / 'results_v1_0_recheck/RQ2_RESULTS_STRICT_v2.json', encoding='utf-8'))['field_metrics']
b = json.load(open(R / 'results_v1_2/RQ2_RESULTS_STRICT_v2.json', encoding='utf-8'))['field_metrics']
rows = []
for f in a:
    x, y = a[f], b[f]
    row = {'field': f, 'n_judgeable': y['n_judgeable'], 'n_excluded': y['n_excluded']}
    for tag, m in (('v1_0', x), ('v1_2', y)):
        for k in ('tp', 'fp', 'fn'):
            row[f'{tag}_{k}'] = m[k]
        for k in ('precision', 'recall', 'f1'):
            row[f'{tag}_{k}'] = round(m[k], 4)
    row['delta_f1'] = round(y['f1'] - x['f1'], 4)
    rows.append(row)
    print(f"{f:20s} v1.0 P{x['precision']:.3f} R{x['recall']:.3f} F1 {x['f1']:.3f} (TP{x['tp']} FP{x['fp']} FN{x['fn']})"
          f" | v1.2 P{y['precision']:.3f} R{y['recall']:.3f} F1 {y['f1']:.3f} (TP{y['tp']} FP{y['fp']} FN{y['fn']})")
with open(R / 'RQ2_v1_0_vs_v1_2_FIELD_METRICS.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

p10 = {r['resume_id']: r for r in rd(F10)}
p12 = {r['resume_id']: r for r in rd(R / 'SYSTEM_PREDICTIONS_v1_2_DO_NOT_SHARE.csv')}
g = {r['resume_id']: r for r in rd(REF)}
out = []
for rid in p10:
    for f in ('dates', 'employment_records', 'job_titles', 'skills', 'education_level', 'summary_present'):
        v0, v2 = p10[rid]['pred_' + f], p12[rid]['pred_' + f]
        if v0 == v2:
            continue
        st = g[rid]['status_' + f]
        if st in UNJUDGEABLE:
            r0 = r2 = ('excluded',) * 3
        else:
            r0 = compare_items(v0, g[rid]['gt_' + f], f)[:3]
            r2 = compare_items(v2, g[rid]['gt_' + f], f)[:3]
        out.append({'resume_id': rid, 'field': f, 'gt_status': st,
                    'pred_v1_0': v0, 'pred_v1_2': v2,
                    'tp_fp_fn_v1_0': '/'.join(map(str, r0)), 'tp_fp_fn_v1_2': '/'.join(map(str, r2))})
with open(R / 'RQ2_RESUME_LEVEL_CHANGES_v1_0_vs_v1_2_DO_NOT_SHARE.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out:
    print(o['resume_id'], o['field'], o['tp_fp_fn_v1_0'], '->', o['tp_fp_fn_v1_2'])
