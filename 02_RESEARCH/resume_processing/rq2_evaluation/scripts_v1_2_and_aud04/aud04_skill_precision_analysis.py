"""AUD-04: why is ESCO skill precision 0.254? Automated breakdown of the 879 false-positive skill labels.

Every FP = a system ESCO label (v1.2 predictions; identical to v1.0 for skills) absent from the primary-annotated
reference of a judgeable resume. Each FP is described by objective attributes only (no human judgement):
  route      - where the system found it: 'explicit' (skills section) or 'spotted' (found in experience/other text)
  method     - how the phrase was linked to ESCO: exact / fuzzy (RapidFuzz >= 92) / bridge ...
  near_miss  - the reference of the same resume holds a label sharing a content word with it
               (indicator of a granularity difference, e.g. 'accounting' vs 'financial accounting')
  generic    - the label is one of the transversal/cross-sector ESCO concepts (reuseLevel)
The resulting buckets are indicators of the three explanations asked for (over-extraction, granularity,
reference incompleteness); they are not a manual error classification.
"""
import os
import csv, json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ.get('NEXORA_RQ2_CHECK', '02_RQ2_FINAL_CHECK'), '02_SCRIPTS'))
from rq2_shared_v2 import split_items, norm  # noqa: E402

REF = Path(sys.argv[1]); PRED = Path(sys.argv[2]); ESCO = Path(sys.argv[3]); OUT = Path(sys.argv[4])
load = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
STOP = {'and', 'of', 'the', 'to', 'in', 'for', 'a', 'an', 'with', 'on', 'use', 'manage', 'perform', 'apply',
        'skills', 'management', 'systems', 'system', 'techniques', 'principles', 'methods', 'work', 'provide'}
words = lambda s: {w for w in re.findall(r'[a-z0-9+#]+', norm(s)) if w not in STOP and len(w) > 2}

ref = {r['resume_id']: r for r in load(REF)}
pred = {r['resume_id']: r for r in load(PRED)}
esco = {}
for r in load(ESCO):
    esco.setdefault((r['ID'], norm(r['canonical_skill'])), r)

rows = []
for rid, g in ref.items():
    if g['status_skills'] not in ('PRESENT', 'ABSENT'):
        continue
    gt = set(split_items(g['gt_skills'], 'skills'))
    gtw = {lab: words(lab) for lab in gt}
    for lab in sorted(set(split_items(pred[rid]['pred_skills'], 'skills')) - gt):
        e = esco.get((rid, lab), {})
        near = sorted(x for x, w in gtw.items() if words(lab) & w)
        rows.append({'resume_id': rid, 'fp_label': lab, 'route': e.get('routes', ''), 'sections': e.get('sections', ''),
                     'method': e.get('method', ''), 'matched_from': e.get('matched_from', ''),
                     'reuse_level': e.get('reuseLevel', ''), 'near_miss_reference_labels': ' | '.join(near),
                     'reference_status': g['status_skills']})

def bucket(r):
    if r['near_miss_reference_labels']:
        return 'A. granularity / near-variant of a reference label'
    if 'explicit' in r['route']:
        return 'B. listed in the resume skills section but not in the reference'
    if r['method'] == 'fuzzy':
        return 'C. spotted in other text via fuzzy match'
    return 'D. spotted in other text via exact/bridge match'

for r in rows:
    r['indicator_bucket'] = bucket(r)
OUT.mkdir(parents=True, exist_ok=True)
with open(OUT / 'SKILL_FALSE_POSITIVES_v1_2.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
n = len(rows)
per = Counter(r['resume_id'] for r in rows)
summary = {'false_positives': n, 'judgeable_resumes': sum(g['status_skills'] in ('PRESENT', 'ABSENT') for g in ref.values()),
           'by_indicator_bucket': dict(sorted(Counter(r['indicator_bucket'] for r in rows).items())),
           'by_route': dict(Counter(r['route'] for r in rows).most_common()),
           'by_method': dict(Counter(r['method'] for r in rows).most_common()),
           'by_reuse_level': dict(Counter(r['reuse_level'] for r in rows).most_common()),
           'fp_from_resumes_with_reference_ABSENT': sum(r['reference_status'] == 'ABSENT' for r in rows),
           'fp_per_resume_median': sorted(per.values())[len(per) // 2],
           'share_of_fp_in_top10_resumes': round(sum(v for _, v in per.most_common(10)) / n, 3),
           'top_fp_labels': dict(Counter(r['fp_label'] for r in rows).most_common(15)),
           'note': 'Indicators from objective attributes, not a manual classification. Buckets are assigned in order A>B>C>D.'}
(OUT / 'SKILL_PRECISION_BREAKDOWN_v1_2.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps(summary, indent=2, ensure_ascii=False))
