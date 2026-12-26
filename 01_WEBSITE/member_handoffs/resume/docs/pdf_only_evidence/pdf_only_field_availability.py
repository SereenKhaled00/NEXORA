"""Evidence for the External PDF limitation: run the approved engine in PDF-only mode (exactly what the website
does for an upload) on every resume PDF of the dataset, and compare with the official v1.2 profile of the same
resume (built from HTML + text). Website compatibility evidence only; not a research result.

usage: python pdf_only_field_availability.py <data dir with 02_FINAL_DATA and processed/> <out dir>
"""
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
os.environ["NEXORA_RESUME_DATA"] = str(DATA)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app" / "resume" / "engine"))
from nexora_resume.profile_builder import build_profile  # noqa: E402

pdf = pd.read_csv(DATA / "processed" / "pdf_text.csv", dtype=str, keep_default_na=False)
off = pd.read_csv(DATA / "processed" / "resume_profiles.csv", dtype=str, keep_default_na=False).set_index("ID")
lst = lambda s: {x.strip() for x in s.split(" | ") if x.strip()}  # noqa: E731
jac = lambda a, b: (len(a & b) / len(a | b)) if (a or b) else 1.0  # noqa: E731

rows, t0 = [], time.time()
for r in pdf.itertuples():
    if r.ID not in off.index:
        continue
    p = build_profile(r.ID, csv_text="", html="", pdf_text=r.pdf_text, reference_date="2017-12")
    o = off.loc[r.ID]
    rows.append({
        "ID": r.ID, "pdf_has_text": bool(r.pdf_text.strip()), "section_route": p["section_route"],
        "header_title_extracted": bool(p["header_title"]), "latest_title_extracted": isinstance(p["latest_title"], str) and bool(p["latest_title"]),
        "n_jobs_extracted": p["n_jobs_total"], "summary_extracted": bool(p["summary_section"]),
        "education_level_pdf": p["education_level"], "n_skills_pdf": p["n_skills_extracted"], "n_esco_pdf": p["n_esco_skills"],
        "usable_for_matching_engine": p["usable_for_matching"],
        # agreement with the official (HTML-based) v1.2 profile of the same resume
        "official_has_summary": o.has_summary == "True", "official_education_level": o.education_level,
        "education_same": p["education_level"] == o.education_level,
        "summary_presence_same": bool(p["summary_section"]) == (o.has_summary == "True"),
        "skills_jaccard_vs_official": round(jac(set(p["skills_extracted"]), lst(o.skills_extracted)), 4),
        "esco_jaccard_vs_official": round(jac(set(p["esco_skill_uris"]), lst(o.esco_skill_uris)), 4),
        "official_latest_title": o.latest_title, "official_header_title": o.header_title,
    })
d = pd.DataFrame(rows)
OUT.mkdir(parents=True, exist_ok=True)
d.to_csv(OUT / "PDF_ONLY_FIELD_AVAILABILITY.csv", index=False, encoding="utf-8-sig")
t = d[d.pdf_has_text]
pct = lambda s: round(100 * float(s.mean()), 2)  # noqa: E731
summary = {
    "resumes_run": len(d), "with_pdf_text": int(len(t)), "seconds": round(time.time() - t0, 1),
    "section_route_counts": t.section_route.value_counts().to_dict(),
    "header_title_extracted_pct": pct(t.header_title_extracted),
    "latest_title_extracted_pct": pct(t.latest_title_extracted),
    "employment_records_extracted_pct": pct(t.n_jobs_extracted > 0),
    "summary_extracted_pct": pct(t.summary_extracted),
    "education_level_identified_pct": pct(t.education_level_pdf != "unknown"),
    "skills_extracted_pct": pct(t.n_skills_pdf > 0),
    "accepted_esco_pct": pct(t.n_esco_pdf > 0),
    "engine_usable_for_matching_pct": pct(t.usable_for_matching_engine),
    "agreement_with_official_profile": {
        "summary_presence_same_pct": pct(t.summary_presence_same),
        "education_level_same_pct": pct(t.education_same),
        "skills_jaccard_median": float(t.skills_jaccard_vs_official.median()),
        "esco_uri_jaccard_median": float(t.esco_jaccard_vs_official.median()),
        "esco_uri_jaccard_mean": round(float(t.esco_jaccard_vs_official.mean()), 4),
    },
    "note": ("Dataset PDFs share one Kaggle layout; real external PDFs vary more. Website compatibility evidence, "
             "not an RQ2 result. Title and jobs are structurally impossible in PDF-only mode: the header title is "
             "read from the HTML header block and jobs from HTML job elements (sections.py, experience.py)."),
}
(OUT / "PDF_ONLY_SUMMARY.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
