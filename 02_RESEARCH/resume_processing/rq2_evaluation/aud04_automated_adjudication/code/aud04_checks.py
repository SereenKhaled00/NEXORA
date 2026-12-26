"""AUD-04 step 3: checks on the adjudicated reference. Independent recount (does not import the resolver or the scorer).
usage: python aud04_checks.py --root DIR --labels DIR --reference REF120.csv --predictions PRED.csv --published CONSENSUS_AND_BOUNDS.csv
"""
import argparse, csv, re, shutil, subprocess, sys, tempfile, unicodedata
from collections import Counter
from pathlib import Path
ap = argparse.ArgumentParser()
for x in ('root', 'labels', 'reference', 'predictions', 'published'): ap.add_argument('--' + x, type=Path, required=True)
a = ap.parse_args()
load = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
n = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s).strip().casefold())
F = ('skills', 'education_level', 'job_titles', 'dates', 'employment_records', 'summary_present')
BAD = ('AMBIGUOUS', 'UNREADABLE', 'UNKNOWN_EDUCATION')
def bag(v, f):
    if n(v) in ('', '__none__', 'unknown') or (f == 'summary_present' and n(v) != 'true'): return Counter()
    c = Counter(n(x) for x in v.split(' | ') if n(x)); return Counter(set(c)) if f == 'skills' else c
one = {r['resume_id']: r for r in load(a.labels / 'Layan_FIRST_REVIEW_60.csv') + load(a.labels / 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_FIRST_REVIEW_60.csv')}
two = {r['resume_id']: r for r in load(a.labels / 'Layan_SECOND_REVIEW_18.csv') + load(a.labels / 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_SECOND_REVIEW_18.csv')}
old = {r['resume_id']: r for r in load(a.reference)}; new = {r['resume_id']: r for r in load(a.root / 'results/REFERENCE_120_WITH_36_AUTOMATED_ADJUDICATED.csv')}
P = {r['resume_id']: r for r in load(a.predictions)}; S = load(a.root / 'scores/AUD04_RQ2_SCORES.csv'); out = []
def check(name, ok, detail=''): out.append({'check': name, 'status': 'PASS' if ok else 'FAIL', 'detail': detail}); print('PASS' if ok else 'FAIL', name, detail)
ch = [(i, f) for i in old for f in F if (old[i]['status_' + f], bag(old[i]['gt_' + f], f)) != (new[i]['status_' + f], bag(new[i]['gt_' + f], f))]
dis = {(i, f) for i in two for f in F if one[i]['status_' + f] != two[i]['status_' + f] or bag(one[i]['gt_' + f], f) != bag(two[i]['gt_' + f], f)}
check('53 disputed fields in 28 resumes', len(dis) == 53 and len({i for i, _ in dis}) == 28, f'{len(dis)} / {len({i for i, _ in dis})}')
check('only disputed fields changed', set(ch) <= dis, f'{len(ch)} of the 53 now differ from the primary labels')
check('84 single-labelled resumes unchanged', not [c for c in ch if c[0] not in two])
bad = [(i, f) for i, f in dis if bag(new[i]['gt_' + f], f) - (bag(one[i]['gt_' + f], f) | bag(two[i]['gt_' + f], f))]
check('no item added that neither file lists', not [x for x in bad if x[1] != 'summary_present'])
lost = [(i, f) for i, f in dis if new[i]['status_' + f] == 'PRESENT' and one[i]['status_' + f] == two[i]['status_' + f] == 'PRESENT' and (bag(one[i]['gt_' + f], f) & bag(two[i]['gt_' + f], f)) - bag(new[i]['gt_' + f], f)]
check('items listed by both files always kept', not lost)
def score(R, ids, f):
    t = [0, 0, 0]
    for i in ids:
        if R[i]['status_' + f] in BAD: continue
        p, g = bag(P[i]['pred_' + f], f), bag(R[i]['gt_' + f], f)
        t[0] += sum((p & g).values()); t[1] += sum((p - g).values()); t[2] += sum((g - p).values())
    return t
for scope, ids, R, name in (('36 double-labelled', two, new, 'AUTOMATED ADJUDICATION'), ('all 120', old, new, '36 automated-adjudicated + 84 single-labelled'), ('all 120', old, old, 'primary labels (reported)')):
    m = [f for f in F if score(R, ids, f) != [int(next(r for r in S if r['scope'] == scope and r['reference'] == name and r['field'] == f)[k]) for k in ('tp', 'fp', 'fn')]]
    check(f'independent recount = scores file ({scope}; {name})', not m, ', '.join(m))
pub = {(r['scope'][:3], r['field']): r for r in load(a.published)}; g = lambda s, nme, f: float(next(r for r in S if r['scope'].startswith(s) and r['reference'].startswith(nme) and r['field'] == f)['f1'])
check('earlier published F1 reproduced (Table 4.13 and the 120 results)', all(abs(g('36', 'primary', f) - float(pub['36 ', f]['f1_primary_reference'])) < .0006 and abs(g('36', 'second', f) - float(pub['36 ', f]['f1_second_annotator'])) < .0006 and abs(g('36', 'agreed', f) - float(pub['36 ', f]['f1_agreed_only'])) < .0006 and abs(g('all', 'primary', f) - float(pub['all', f]['f1_primary_reference'])) < .0006 for f in F))
with tempfile.TemporaryDirectory() as t:
    r = Path(t) / 'r'; shutil.copytree(a.root, r); p = r / 'RULES_AUD04_AUTOMATED_v1.md'; p.write_text(p.read_text(encoding='utf-8-sig') + 'x', encoding='utf-8')
    q = subprocess.run([sys.executable, str(r / 'code/aud04_score.py'), '--freeze', str(r / 'FREEZE_AUD04_v1.json'), '--root', str(r), '--labels', str(a.labels), '--reference', str(a.reference), '--predictions', str(a.predictions), '--out', str(r / 'x')], capture_output=True, text=True)
    check('scorer refuses to run after the rules are edited', q.returncode != 0 and 'STOP' in q.stderr)
both = [i for i in two if one[i]['status_skills'] == two[i]['status_skills'] == 'PRESENT']; A = {i: (bag(one[i]['gt_skills'], 'skills'), bag(two[i]['gt_skills'], 'skills')) for i in both}
inter = sum(sum((x & y).values()) for x, y in A.values()); tot = sum(sum(x.values()) + sum(y.values()) for x, y in A.values())
ab = sum((one[i]['status_skills'] in BAD) != (two[i]['status_skills'] in BAD) for i in two)
print(f'INFO skills: both files list skills for {len(both)} resumes, identical in {sum(x == y for x, y in A.values())}, item-level overlap (Dice) {2 * inter / tot:.3f}; one file abstained in {ab}')
out.append({'check': 'info: skills agreement', 'status': 'INFO', 'detail': f'both list skills: {len(both)}; identical: {sum(x == y for x, y in A.values())}; Dice {2 * inter / tot:.3f}; one abstained: {ab}'})
with open(a.root / 'scores/AUD04_CHECKS.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['check', 'status', 'detail']); w.writeheader(); w.writerows(out)
sys.exit(any(o['status'] == 'FAIL' for o in out))
