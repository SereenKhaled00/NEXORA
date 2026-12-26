"""AUD-04: build the blinded adjudication pack for the 36 double-annotated RQ2 resumes.

Reads only the two annotators' sheets (via the coordinator disagreement queue) and the resume PDFs.
Never reads or copies system predictions. Decision columns are left blank: decisions are made
jointly by the annotators (Layan + Salma) from the source PDF, not by the coordinator or by a tool.
"""
import os
import csv, sys, zipfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ.get('NEXORA_RQ2_CHECK', '02_RQ2_FINAL_CHECK'), '02_SCRIPTS'))
from rq2_shared_v2 import split_items, norm  # noqa: E402

CHECK = Path(os.environ.get('NEXORA_RQ2_CHECK', '02_RQ2_FINAL_CHECK'))
RA = Path(os.environ.get('NEXORA_REVIEWER_ANNOTATIONS', 'reviewer_annotations'))
PACKS = [Path(os.environ.get('NEXORA_LAYAN_PACK', 'MAYMONA_RQ2_LAYAN_REVIEW_v2.zip')),
         Path(os.environ.get('NEXORA_SALMA_PACK', 'MAYMONA_RQ2_SALMA_REVIEW_v2.zip'))]
OUT = Path(sys.argv[1])
LIST_FIELDS = ('skills', 'job_titles', 'dates', 'employment_records')


def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(p, rows, cols):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)


def raw_items(v, field):
    """Items as written (original case) for display; matched on the normalized form."""
    s = str(v).strip()
    if not s or s == '__NONE__':
        return []
    return [t.strip() for t in s.split(' | ') if t.strip()]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dis = load(CHECK / '04_SENSITIVITY_AND_AGREED_ONLY' / 'DISAGREEMENTS_FOR_SEREEN_COORDINATOR_ONLY.csv')
    second = {r['resume_id'] for r in load(RA / 'Layan_SECOND_REVIEW_18.csv') + load(RA / 'Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_SECOND_REVIEW_18.csv')}
    assert len(second) == 36 and {d['resume_id'] for d in dis} <= second

    # 1) field-level worksheet (one row per disputed field)
    ws, items = [], []
    for i, d in enumerate(dis, 1):
        f = d['field']
        row = {'case_id': f'C{i:02d}', 'resume_id': d['resume_id'], 'field': f,
               'reviewer_1': d['reviewer_1'], 'status_1': d['status_1'], 'value_1': d['value_1'],
               'reviewer_2': d['reviewer_2'], 'status_2': d['status_2'], 'value_2': d['value_2'],
               'items_in_both': '', 'n_items_only_1': '', 'n_items_only_2': ''}
        if f in LIST_FIELDS and d['status_1'] == 'PRESENT' and d['status_2'] == 'PRESENT':
            n1 = {norm(x): x for x in raw_items(d['value_1'], f)}
            n2 = {norm(x): x for x in raw_items(d['value_2'], f)}
            from collections import Counter
            c1 = Counter(norm(x) for x in raw_items(d['value_1'], f))
            c2 = Counter(norm(x) for x in raw_items(d['value_2'], f))
            both, only1, only2 = c1 & c2, c1 - c2, c2 - c1
            row['items_in_both'] = ' | '.join(n1[k] for k in sorted(both.elements()))
            row['n_items_only_1'] = sum(only1.values()); row['n_items_only_2'] = sum(only2.values())
            for src, cnt, mp in (('only_' + d['reviewer_1'], only1, n1), ('only_' + d['reviewer_2'], only2, n2)):
                for k in sorted(cnt.elements()):
                    items.append({'case_id': row['case_id'], 'resume_id': d['resume_id'], 'field': f,
                                  'item': mp[k], 'listed_by': src, 'decision_KEEP_or_DROP': '',
                                  'evidence_from_pdf': '', 'notes': ''})
        row.update({'final_status': '', 'final_value': '', 'decision_basis': '',
                    'evidence_from_pdf': '', 'decided_by': '', 'notes': ''})
        ws.append(row)
    write(OUT / 'AUD04_ADJUDICATION_WORKSHEET.csv', ws, list(ws[0]))
    write(OUT / 'AUD04_ITEM_DECISIONS.csv', items,
          ['case_id', 'resume_id', 'field', 'item', 'listed_by', 'decision_KEEP_or_DROP', 'evidence_from_pdf', 'notes'])

    # 2) list of the 36 resumes and their status
    disputed = {}
    for d in dis:
        disputed.setdefault(d['resume_id'], []).append(d['field'])
    rows = [{'resume_id': rid, 'n_disputed_fields': len(disputed.get(rid, [])),
             'disputed_fields': ', '.join(disputed.get(rid, [])),
             'status': 'needs adjudication' if rid in disputed else 'full agreement - nothing to decide'}
            for rid in sorted(second)]
    write(OUT / 'AUD04_36_RESUMES.csv', rows, list(rows[0]))

    # 3) source PDFs of the disputed resumes (from the original reviewer packs)
    pdf_dir = OUT / 'pdf'; pdf_dir.mkdir(exist_ok=True)
    need = set(disputed); got = set()
    for z in PACKS:
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                stem = Path(n).stem
                if n.lower().endswith('.pdf') and stem in need and stem not in got:
                    (pdf_dir / f'{stem}.pdf').write_bytes(zf.read(n)); got.add(stem)
    print('cases', len(ws), 'item rows', len(items), 'resumes disputed', len(disputed), 'pdfs', len(got),
          'missing', sorted(need - got))


if __name__ == '__main__':
    main()
