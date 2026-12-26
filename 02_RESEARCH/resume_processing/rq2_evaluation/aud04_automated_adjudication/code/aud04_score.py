"""AUD-04 step 2: RQ2 scores on the automated-adjudicated reference, next to the earlier reference conditions.
Refuses to run if the rules, the resolver, the decisions or the predictions differ from FREEZE_AUD04_v1.json.
Scoring rules: rq2_shared_v2.py, unchanged.

usage: python aud04_score.py --freeze F.json --root DIR --labels DIR --reference REF120.csv --predictions PRED.csv --out DIR
"""
import argparse, csv, hashlib, json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from aud04_automated_adjudication import FIRST, SECOND, load, write
from rq2_shared_v2 import FIELDS, UNJUDGEABLE, compare_items, scores, split_items

ap = argparse.ArgumentParser()
for x in ('freeze', 'root', 'labels', 'reference', 'predictions', 'out'):
    ap.add_argument('--' + x, type=Path, required=True)
a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
fz = json.loads(a.freeze.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for rel, h in fz['files'].items():
    if sha(a.root / rel) != h: sys.exit(f'STOP: {rel} differs from the freeze. No metrics produced.')
if sha(a.predictions) != fz['predictions_sha256']: sys.exit('STOP: predictions differ from the freeze. No metrics produced.')
if sha(a.reference) != fz['reference_sha256']: sys.exit('STOP: reference differs from the freeze. No metrics produced.')

first = {r['resume_id']: r for f in FIRST for r in load(a.labels / f)}
second = {r['resume_id']: r for f in SECOND for r in load(a.labels / f)}
ref = {r['resume_id']: r for r in load(a.reference)}
adj = {r['resume_id']: r for r in load(a.root / 'results/REFERENCE_120_WITH_36_AUTOMATED_ADJUDICATED.csv')}
pred = {r['resume_id']: r for r in load(a.predictions)}
assert len(ref) == len(adj) == len(pred) == 120 and set(ref) == set(adj) == set(pred)
same = lambda i, f: first[i]['status_' + f] == second[i]['status_' + f] and (first[i]['status_' + f] != 'PRESENT' or
        Counter(split_items(first[i]['gt_' + f], f)) == Counter(split_items(second[i]['gt_' + f], f)))


def run(get, ids, f):
    t = [0, 0, 0]; n = 0
    for i in ids:
        g = get(i, f)
        if g is None or g['status_' + f] in UNJUDGEABLE: continue
        n += 1; c = compare_items(pred[i]['pred_' + f], g['gt_' + f], f)
        for k in range(3): t[k] += c[k]
    s = scores(*t); r3 = lambda v: '' if v is None else f'{v:.3f}'
    return {'n_judgeable': n, 'tp': t[0], 'fp': t[1], 'fn': t[2], 'precision': r3(s['precision']), 'recall': r3(s['recall']), 'f1': r3(s['f1'])}


D, ALL = sorted(second), sorted(ref)
conds = [('36 double-labelled', D, 'primary labels (reported before)', lambda i, f: ref[i]),
         ('36 double-labelled', D, 'second labels', lambda i, f: second[i]),
         ('36 double-labelled', D, 'agreed-only', lambda i, f: ref[i] if same(i, f) else None),
         ('36 double-labelled', D, 'AUTOMATED ADJUDICATION', lambda i, f: adj[i]),
         ('all 120', ALL, 'primary labels (reported)', lambda i, f: ref[i]),
         ('all 120', ALL, '36 automated-adjudicated + 84 single-labelled', lambda i, f: adj[i])]
rows = [{'scope': s, 'reference': n, 'field': f, **run(g, ids, f)} for s, ids, n, g in conds for f in FIELDS]
write(a.out / 'AUD04_RQ2_SCORES.csv', rows)
for f in FIELDS:
    print(f)
    for r in rows:
        if r['field'] == f: print(f"   {r['scope']:19s} {r['reference']:46s} n={r['n_judgeable']:3d} P={r['precision']} R={r['recall']} F1={r['f1']}  {r['tp']}/{r['fp']}/{r['fn']}")
