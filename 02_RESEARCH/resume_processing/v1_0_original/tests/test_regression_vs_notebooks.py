"""Regression test: the standalone Candidate Profile Builder must give the same profiles as notebooks 1-9.

For every one of the 2,481 profiles, the builder starts from the RAW resume (CSV text, HTML, PDF text),
and every column is compared with processed/resume_profiles.parquet.

Run:  python test_regression_vs_notebooks.py [max_resumes]
Writes: regression_results.json and regression_differences.csv (this folder)
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01_FINAL_CODE"))
from nexora_resume import build_profile  # noqa: E402
from nexora_resume.config import PROCESSED, RAW  # noqa: E402
if PROCESSED is None:
    sys.exit("This script needs the full project folder (raw/, processed/, quality/) next to FINAL_MEMBER_PACKAGE.")

limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
ref = pd.read_parquet(PROCESSED / "resume_profiles.parquet")
raw = pd.read_csv(RAW / "Resume_pdf.csv", dtype={"ID": str})
pdf = pd.read_parquet(PROCESSED / "pdf_text.parquet")[["ID", "pdf_text"]]
raw = raw.merge(pdf, on="ID", how="left").set_index("ID")
ids = list(ref["ID"])[:limit]

t0 = time.time()
built = []
for i, rid in enumerate(ids):
    r = raw.loc[rid]
    built.append(build_profile(rid, csv_text=r["Resume_str"], html=r["Resume_html"],
                               pdf_text=r["pdf_text"] if isinstance(r["pdf_text"], str) else "", category=r["Category"]))
    if (i + 1) % 500 == 0:
        print(i + 1, "profiles", round(time.time() - t0), "s", flush=True)
new = pd.DataFrame(built).set_index("ID")
old = ref.set_index("ID").loc[ids]


def same(a, b):
    if isinstance(a, (list, np.ndarray)) or isinstance(b, (list, np.ndarray)):
        return list(a) == list(b)
    if pd.isna(a) and pd.isna(b):
        return True
    if isinstance(a, (float, np.floating)) and isinstance(b, (float, np.floating)):
        return abs(float(a) - float(b)) < 1e-9
    return a == b


summary, diffs = {}, []
for col in old.columns:
    if col not in new.columns:
        summary[col] = "MISSING IN BUILDER"
        continue
    bad = [rid for rid in ids if not same(new.at[rid, col], old.at[rid, col])]
    summary[col] = len(bad)
    for rid in bad[:20]:
        diffs.append({"ID": rid, "column": col, "builder": str(new.at[rid, col])[:150], "notebook": str(old.at[rid, col])[:150]})

n_cols = len(old.columns)
cols_equal = sum(1 for v in summary.values() if v == 0)
result = {"resumes_compared": len(ids), "columns_compared": n_cols, "columns_identical": cols_equal,
          "differences_per_column": {k: v for k, v in summary.items() if v != 0}, "seconds": round(time.time() - t0)}
(HERE / "regression_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
pd.DataFrame(diffs).to_csv(HERE / "regression_differences.csv", index=False, encoding="utf-8-sig")
print(json.dumps(result, indent=2))

