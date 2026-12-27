"""Project RQ2 system predictions for the 120 sampled resumes from a processed snapshot.

Reconstructs the projection used to build FROZEN_SYSTEM_PREDICTIONS_DO_NOT_SHARE.csv
(freeze manifest: "prepare() projection from frozen resume_profiles.csv, resume_jobs.csv
and resume_esco_skills.csv"). Validity check: run on the v1.0 snapshot and compare the
output byte-for-byte / sha256 with the frozen file before using it on any other snapshot.

usage: python rq2_project_predictions.py --processed DIR --frozen FROZEN.csv --out OUT.csv
"""
import argparse, csv, hashlib
from pathlib import Path
import pandas as pd

COLS = ['resume_id', 'category_metadata', 'pred_skills', 'pred_education_level', 'pred_job_titles',
        'pred_dates', 'pred_employment_records', 'pred_summary_present']


def clean(v):
    return '' if pd.isna(v) else str(v).strip()


def project(processed: Path, ids, categories):
    prof = pd.read_csv(processed / 'resume_profiles.csv', dtype=str).set_index('ID')
    jobs = pd.read_csv(processed / 'resume_jobs.csv', dtype=str)
    jobs['job_order_i'] = jobs['job_order'].astype(int)
    jobs = jobs.sort_values(['ID', 'job_order_i'])
    esco = pd.read_csv(processed / 'resume_esco_skills.csv', dtype=str)
    rows = []
    for rid in ids:
        p = prof.loc[rid]
        sk = sorted(set(esco.loc[esco.ID == rid, 'canonical_skill'].dropna()))
        edu = clean(p['education_level']) or 'unknown'
        jj = jobs[jobs.ID == rid]
        titles, dates, recs = [], [], []
        for _, j in jj.iterrows():
            t, s, e = clean(j['title_raw']), clean(j['start_text']), clean(j['end_text'])
            dates += [x for x in (s, e) if x]
            if t:  # title-less jobs keep their dates but are not title/record predictions
                titles.append(t)
                recs.append(f'{t}#{s}#{e}')
        rows.append({'resume_id': rid, 'category_metadata': categories[rid],
                     'pred_skills': ' | '.join(sk) if sk else '__NONE__',
                     'pred_education_level': edu,
                     'pred_job_titles': ' | '.join(titles) if titles else '__NONE__',
                     'pred_dates': ' | '.join(dates) if dates else '__NONE__',
                     'pred_employment_records': ' | '.join(recs) if recs else '__NONE__',
                     'pred_summary_present': 'true' if clean(p['has_summary']) == 'True' else 'false'})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--processed', type=Path, required=True)
    ap.add_argument('--frozen', type=Path, required=True, help='frozen v1.0 predictions (for ID order/categories)')
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    fr = list(csv.DictReader(open(a.frozen, encoding='utf-8-sig', newline='')))
    ids = [r['resume_id'] for r in fr]
    cats = {r['resume_id']: r['category_metadata'] for r in fr}
    rows = project(a.processed, ids, cats)
    with open(a.out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print('sha256', hashlib.sha256(a.out.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
