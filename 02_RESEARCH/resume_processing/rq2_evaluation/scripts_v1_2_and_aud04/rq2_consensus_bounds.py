"""AUD-04 alternative (no adjudication was performed): consensus subset + reference-uncertainty bounds.

For the 36 double-annotated resumes, every disputed field has two candidate reference answers
(primary annotator, second annotator). Nobody chose between them. This script reports:
  * primary-reference F1 (the reported value),
  * second-annotator F1 (reference swapped on the 36),
  * agreed-only F1 (only fields where both annotators gave the same status and value),
  * LOWER / UPPER bound: the minimum and maximum F1 attainable over ALL 2^k combinations of choosing
    either annotator's answer for each disputed field. Any adjudication that picks one of the two
    existing answers must land inside [lower, upper].
Bounds are exact: F1 = 2TP/(2TP+FP+FN) is a ratio of sums of independent per-field choices, solved
with Dinkelbach's method; verified against brute force where the number of choices is small.
Scopes: the 36 double-annotated resumes, and all 120 (84 single-annotated resumes fixed).
No annotation is created or changed. The scoring code is the unchanged rq2_shared_v2.py.

usage: python rq2_consensus_bounds.py --scripts DIR --reference REF120.csv --reviewers DIR --predictions PRED.csv --out DIR
"""
import argparse, csv, itertools, json, sys
from pathlib import Path


def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    for a in ('scripts', 'reference', 'reviewers', 'predictions', 'out'):
        ap.add_argument('--' + a, type=Path, required=True)
    ap.add_argument('--label', default='v1.2')
    a = ap.parse_args()
    sys.path.insert(0, str(a.scripts))
    from rq2_shared_v2 import FIELDS, UNJUDGEABLE, compare_items, scores
    from reviewer_qa_and_disagreements_v2 import canonical_value

    ref = {r['resume_id']: r for r in load(a.reference)}
    R = a.reviewers
    first = {r['resume_id']: r for r in load(R / 'Layan_FIRST_REVIEW_60.csv') + load(R / 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_FIRST_REVIEW_60.csv')}
    second = {r['resume_id']: r for r in load(R / 'Layan_SECOND_REVIEW_18.csv') + load(R / 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_SECOND_REVIEW_18.csv')}
    pred = {r['resume_id']: r for r in load(a.predictions)}
    assert len(ref) == 120 and len(second) == 36 and set(pred) == set(ref)

    def counts(rid, g, f):
        if g['status_' + f] in UNJUDGEABLE:
            return (0, 0, 0, 0)          # excluded field: contributes nothing, judgeable flag 0
        tp, fp, fn = compare_items(pred[rid]['pred_' + f], g['gt_' + f], f)[:3]
        return (tp, fp, fn, 1)

    def f1(c):
        return scores(c[0], c[1], c[2])['f1']

    def total(opts):
        return tuple(map(sum, zip(*opts))) if opts else (0, 0, 0, 0)

    def bound(fixed, choices, sense):
        """exact max (sense=1) or min (sense=-1) of F1 over one option per choice (Dinkelbach)."""
        base = total(fixed)
        pick = [c[0] for c in choices]
        for _ in range(100):
            cur = total([base] + pick)
            lam = f1(cur) or 0.0
            new = []
            for opts in choices:
                val = lambda o: sense * (2 * o[0] - lam * (2 * o[0] + o[1] + o[2]))
                new.append(max(opts, key=val))
            if new == pick:
                break
            pick = new
        return total([base] + pick)

    rows, detail = [], []
    for scope, ids in (('36 double-annotated', sorted(second)), ('all 120', sorted(ref))):
        for f in FIELDS:
            fixed, choices, prim, sec, agr = [], [], [], [], []
            n_disp = 0
            for rid in ids:
                cp = counts(rid, ref[rid], f)
                prim.append(cp)
                if rid in second:
                    g1, g2 = first[rid], second[rid]
                    cs = counts(rid, g2, f)
                    sec.append(cs)
                    agreed = (g1['status_' + f] == g2['status_' + f] and canonical_value(g1, f) == canonical_value(g2, f))
                    if agreed and g1['status_' + f] not in UNJUDGEABLE:
                        agr.append(cp)
                    if agreed:
                        fixed.append(cp)
                    else:
                        n_disp += 1
                        choices.append([cp, cs])
                        detail.append({'scope': scope, 'field': f, 'resume_id': rid,
                                       'primary_tp_fp_fn': '/'.join(map(str, cp[:3])) if cp[3] else 'excluded',
                                       'second_tp_fp_fn': '/'.join(map(str, cs[:3])) if cs[3] else 'excluded'})
                else:
                    sec.append(cp)
                    fixed.append(cp)
            hi, lo = bound(fixed, choices, 1), bound(fixed, choices, -1)
            # brute-force cross-check when small
            if len(choices) <= 16:
                vals = [f1(total(fixed + list(combo))) for combo in itertools.product(*choices)]
                vals = [v for v in vals if v is not None]
                assert abs(max(vals) - f1(hi)) < 1e-12 and abs(min(vals) - f1(lo)) < 1e-12, (scope, f)
            P, S, A = total(prim), total(sec), total(agr)
            r3 = lambda x: '' if x is None else round(x, 3)
            rows.append({'predictions': a.label, 'scope': scope, 'field': f, 'disputed_fields': n_disp,
                         'judgeable_primary': P[3],
                         'f1_primary_reference': r3(f1(P)), 'f1_second_annotator': r3(f1(S)),
                         'f1_agreed_only': r3(f1(A)) if scope.startswith('36') else '',
                         'agreed_only_fields': A[3] if scope.startswith('36') else '',
                         'f1_lower_bound': r3(f1(lo)), 'f1_upper_bound': r3(f1(hi)),
                         'bound_width': r3(f1(hi) - f1(lo)),
                         'tp_fp_fn_primary': '/'.join(map(str, P[:3])),
                         'tp_fp_fn_lower': '/'.join(map(str, lo[:3])), 'tp_fp_fn_upper': '/'.join(map(str, hi[:3]))})
    a.out.mkdir(parents=True, exist_ok=True)
    for name, data in (('RQ2_CONSENSUS_AND_BOUNDS.csv', rows), ('RQ2_DISPUTED_FIELD_OPTIONS.csv', detail)):
        with open(a.out / name, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    for r in rows:
        print(f"{r['scope']:20s} {r['field']:19s} disp {r['disputed_fields']:2d} | primary {r['f1_primary_reference']} "
              f"second {r['f1_second_annotator']} agreed {r['f1_agreed_only']} | bounds [{r['f1_lower_bound']}, {r['f1_upper_bound']}]")


if __name__ == '__main__':
    main()
