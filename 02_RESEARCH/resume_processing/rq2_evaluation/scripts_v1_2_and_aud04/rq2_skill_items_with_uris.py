"""RQ2 ESCO skills at item level, for error-propagation analysis (AUD-04 / Defense Q3).

One row per (resume, ESCO skill) that is either predicted or in the reference:
  outcome  TP / FP / FN for judgeable resumes; NOT_JUDGED for resumes whose skills field is excluded (AMBIGUOUS).
URIs: predicted skills from resume_esco_skills.csv (conceptUri); reference-only labels from the ESCO preferred-label
reference (exact normalized preferredLabel). Uses the unchanged rq2_shared_v2 normalization.
usage: python rq2_skill_items_with_uris.py REF.csv PRED.csv resume_esco_skills.csv ESCO_PREFERRED.csv FP_BUCKETS.csv OUT.csv
"""
import os
import csv, sys
from collections import Counter

sys.path.insert(0, os.path.join(os.environ.get('NEXORA_RQ2_CHECK', '02_RQ2_FINAL_CHECK'), '02_SCRIPTS'))
from rq2_shared_v2 import split_items, norm  # noqa: E402

REF, PRED, ESK, ESCO, FPB, OUT = sys.argv[1:7]
load = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
ref = {r['resume_id']: r for r in load(REF)}
pred = {r['resume_id']: r for r in load(PRED)}
sys_uri = {}
for r in load(ESK):
    sys_uri[(r['ID'], norm(r['canonical_skill']))] = r
pref = {}
for r in load(ESCO):
    pref.setdefault(norm(r['preferredLabel']), []).append(r.get('conceptUri') or r.get('uri') or r[list(r)[0]])
bucket = {(r['resume_id'], r['fp_label']): r['indicator_bucket'] for r in load(FPB)}

rows = []
for rid in pred:
    g, p = ref[rid], pred[rid]
    P = set(split_items(p['pred_skills'], 'skills'))
    judged = g['status_skills'] in ('PRESENT', 'ABSENT')
    G = set(split_items(g['gt_skills'], 'skills')) if judged else set()
    for lab in sorted(P | G):
        s = sys_uri.get((rid, lab), {})
        uri = s.get('conceptUri') or ';'.join(pref.get(lab, []))
        outcome = ('TP' if lab in P and lab in G else 'FP' if lab in P else 'FN') if judged else 'NOT_JUDGED'
        rows.append({'resume_id': rid, 'category': p['category_metadata'], 'reference_status_skills': g['status_skills'],
                     'esco_label': lab, 'esco_uri': uri, 'uri_source': 'system' if s else 'preferred-label reference',
                     'in_system': int(lab in P), 'in_reference': int(lab in G), 'outcome': outcome,
                     'system_route': s.get('routes', ''), 'system_method': s.get('method', ''),
                     'system_matched_from': s.get('matched_from', ''), 'esco_reuse_level': s.get('reuseLevel', ''),
                     'fp_indicator_bucket': bucket.get((rid, lab), '') if outcome == 'FP' else ''})
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
c = Counter(r['outcome'] for r in rows)
print(dict(c), 'missing uri:', sum(1 for r in rows if not r['esco_uri']))
