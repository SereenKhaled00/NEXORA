"""Compare pipeline outputs of a re-run (e.g. team library versions) with the official v1.2 outputs.
CSV/JSON/TXT: byte-identical check, then content check if bytes differ. Parquet: content check (metadata differs by pyarrow version).
usage: python compare_repro_outputs.py OFFICIAL_DIR RERUN_DIR OUT_CSV
"""
import csv, hashlib, json, sys
from pathlib import Path
import pandas as pd

A, B, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rows = []
for sub in ('processed', 'quality'):
    for fa in sorted((A / sub).rglob('*')):
        if not fa.is_file():
            continue
        rel = fa.relative_to(A); fb = B / rel
        r = {'file': str(rel), 'official_sha256': sha(fa), 'rerun_sha256': sha(fb) if fb.exists() else 'MISSING'}
        if not fb.exists():
            r['result'] = 'MISSING in re-run'
        elif r['official_sha256'] == r['rerun_sha256']:
            r['result'] = 'byte-identical'
        else:
            try:
                if fa.suffix == '.parquet':
                    da, db = pd.read_parquet(fa), pd.read_parquet(fb)
                elif fa.suffix == '.csv':
                    da, db = pd.read_csv(fa, dtype=str, keep_default_na=False), pd.read_csv(fb, dtype=str, keep_default_na=False)
                elif fa.suffix == '.json':
                    same = json.loads(fa.read_text(encoding='utf-8')) == json.loads(fb.read_text(encoding='utf-8'))
                    r['result'] = 'content-identical (json)' if same else 'DIFFERENT'
                    rows.append(r); continue
                else:
                    r['result'] = 'DIFFERENT (bytes)'; rows.append(r); continue
                if list(da.columns) != list(db.columns) or da.shape != db.shape:
                    r['result'] = f'DIFFERENT shape/columns {da.shape} vs {db.shape}'
                else:
                    da2, db2 = da.astype(str).reset_index(drop=True), db.astype(str).reset_index(drop=True)
                    diff = (da2 != db2)
                    n = int(diff.values.sum())
                    r['result'] = 'content-identical' if n == 0 else f'DIFFERENT: {n} cells in columns {sorted(diff.columns[diff.any()].tolist())[:8]}'
            except Exception as e:  # noqa: BLE001
                r['result'] = f'compare error: {e}'
        rows.append(r)
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['file', 'result', 'official_sha256', 'rerun_sha256']); w.writeheader(); w.writerows(rows)
from collections import Counter
print(Counter(r['result'].split(':')[0] for r in rows))
for r in rows:
    if not r['result'].startswith(('byte-identical', 'content-identical')):
        print(r['file'], '->', r['result'])
