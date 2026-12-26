"""Command line: build candidate profiles from a CSV of raw resumes.

    python run_profile_builder.py --input ../02_FINAL_DATA/sample_inputs/sample_resumes_raw.csv --output profiles.jsonl

Input CSV columns: ID, Resume_str (plain text), Resume_html (optional), Category (optional), pdf_text (optional).
Output: one JSON profile per line (see 02_FINAL_DATA/data_dictionary.csv).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nexora_resume import build_profile  # noqa: E402


def clean(v):
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return None if np.isnan(v) else float(v)
    if isinstance(v, np.bool_):
        return bool(v)
    if isinstance(v, (list, dict, str, bool, int)) or v is None:
        return v
    return None if pd.isna(v) else v


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    df = pd.read_csv(a.input, dtype={"ID": str}).fillna("")
    with open(a.output, "w", encoding="utf-8") as f:
        for r in df.to_dict("records"):
            p = build_profile(r["ID"], csv_text=r.get("Resume_str", ""), html=r.get("Resume_html", ""),
                              pdf_text=r.get("pdf_text", ""), category=r.get("Category", ""))
            f.write(json.dumps({k: clean(v) for k, v in p.items()}, ensure_ascii=False) + "\n")
    print(f"{len(df)} profiles written to {a.output}")
