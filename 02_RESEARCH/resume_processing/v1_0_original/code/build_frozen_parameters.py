"""Freeze the parameters that notebooks 3, 4 and 5 learn from the whole corpus.

Why: a single new resume must be processed with the SAME vocabulary, heading list and reference year that
were used for the 2,481 resumes, otherwise the same resume could give different results on different days.

Run once (needs processed/ from notebooks 1-9):
    python build_frozen_parameters.py
Output: 02_FINAL_DATA/frozen_parameters/frozen_params.json and skill_vocabulary.csv
"""
import collections
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nexora_resume.config import FROZEN, ONET_DIR, ESCO_DIR, PROCESSED  # noqa: E402
from nexora_resume.sections import norm_heading  # noqa: E402
from nexora_resume.skills import (GENERIC, SPOT_COLS, STOP, norm_skill, tokens)  # noqa: E402

FROZEN.mkdir(parents=True, exist_ok=True)

# --- headings seen at least 5 times in the HTML of the corpus (notebook 3) --------------------------
long_df = pd.read_parquet(PROCESSED / "resume_sections_long.parquet")
html_rows = long_df[long_df["method"] == "html"]
counts = collections.Counter(norm_heading(h) for h in html_rows["heading_raw"] if h)
known = sorted(h for h, c in counts.items() if c >= 5 and h)

# --- reference year and latest year of the corpus (notebook 5) ----------------------------------------
jobs = pd.read_parquet(PROCESSED / "resume_jobs.parquet", columns=["start_year", "end_year"])
all_years = pd.concat([jobs["start_year"], jobs["end_year"]]).dropna()
ref_year, max_year = int(all_years.quantile(0.97)), int(all_years.max())

# --- skill vocabulary (notebook 4) -----------------------------------------------------------------------
sec = pd.read_parquet(PROCESSED / "resume_sections.parquet")
raw = pd.read_parquet(PROCESSED / "resume_skills_raw.parquet")
explicit_freq = (raw[raw["route"] == "explicit"].drop_duplicates(["ID", "skill_norm"])["skill_norm"].value_counts())

esco = pd.read_csv(ESCO_DIR / "Skills_output/clean_skills.csv", usecols=["preferredLabel", "altLabels"])
esco_terms = set(esco["preferredLabel"].dropna().map(norm_skill))
for alts in esco["altLabels"].dropna():
    esco_terms.update(norm_skill(a) for a in alts.split("\n") if a.strip())
onet = pd.read_csv(ONET_DIR / "clean_software_skills_data.csv", usecols=["Workplace Example"])
onet_terms = set(onet["Workplace Example"].dropna().map(norm_skill))
freq_terms = set(explicit_freq[explicit_freq >= 5].index)

cols = [f"{c}_section" for c in SPOT_COLS]
doc_freq = collections.Counter()
for r in sec[cols].itertuples(index=False):
    doc_freq.update(set(tokens(" ".join((t or "") for t in r))))
DF_CAP = 0.03 * len(sec)


def keep_term(t, source):
    words = t.split()
    if not words or len(words) > 6 or len(t) < 3:
        return False
    if all(w in STOP for w in words):
        return False
    if len(words) == 1:
        if t in GENERIC or t in STOP:
            return False
        if source == "esco" and (len(t) < 6 or doc_freq[t] > DF_CAP):
            return False
    return True


vocab = {}
for src, terms in [("esco", esco_terms), ("onet_tool", onet_terms), ("frequent_explicit", freq_terms)]:
    for t in terms:
        if keep_term(t, src):
            vocab[t] = src

pd.DataFrame({"term": list(vocab), "source": list(vocab.values())}).sort_values("term").to_csv(
    FROZEN / "skill_vocabulary.csv", index=False, encoding="utf-8")
params = {"reference_year": ref_year, "max_year": max_year, "known_headings": known,
          "vocabulary_size": len(vocab), "vocabulary_by_source": dict(collections.Counter(vocab.values())),
          "corpus_resumes": int(len(sec))}
with open(FROZEN / "frozen_params.json", "w", encoding="utf-8") as f:
    json.dump(params, f, indent=2)
print({k: v for k, v in params.items() if k != "known_headings"}, "| known headings:", len(known))
