"""Writes the list of input files with their size and sha256 (the version of every input of this package).

Output: 02_FINAL_DATA/input_versions_manifest.csv and 02_FINAL_DATA/reference_snapshot/VERSIONS.md
Run: python make_input_manifest.py
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nexora_resume.config import PACKAGE  # noqa: E402

D = PACKAGE / "02_FINAL_DATA"
snap, raw = D / "reference_snapshot", D / "raw_data"
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
rows_in = lambda f: len(pd.read_csv(f, usecols=[0]))

used_by = {
    "esco/Processed_Data/Skills_output/clean_skills.csv": ("ESCO skills", "notebooks 4, 6, 9; builder"),
    "esco/Processed_Data/Skills_output/skill_alias_lookup.csv": ("ESCO preferred / alternative / hidden labels, normalized", "notebook 6; builder"),
    "esco/Processed_Data/Broader_Skill_Relations_output/clean_broader_relations_skill_pillar.csv": ("ESCO broader skill groups", "notebook 6"),
    "onet/clean_occupation_data.csv": ("O*NET occupations", "notebooks 7, 9; builder"),
    "onet/clean_job_titles_data.csv": ("O*NET alternate job titles", "notebook 7; builder"),
    "onet/clean_job_zones_data.csv": ("O*NET Job Zones", "notebook 7; builder"),
    "onet/clean_software_skills_data.csv": ("O*NET software and tools examples", "notebook 4 (skill vocabulary)"),
    "onet/Integration/onet_unique_job_title_lookup.csv": ("Team lookup (Serene): unique normalized titles", "notebook 7; builder"),
    "onet/Integration/onet_ambiguous_job_title_lookup.csv": ("Team lookup (Serene): ambiguous titles", "notebook 7; builder"),
    "skill_bridge.csv": ("Curated skill bridge (Maymona)", "notebook 6; builder"),
    "skill_blocklist.csv": ("Blocklist of ambiguous short skills (Maymona)", "notebook 6; builder"),
}
manifest, md_rows = [], []
f = raw / "Resume_pdf.csv"
manifest.append({"file": "raw_data/Resume_pdf.csv", "what": "Raw resume dataset (Kaggle, 2,484 rows)", "rows": rows_in(f), "bytes": f.stat().st_size, "sha256": sha(f)})
n_pdf = sum(1 for _ in (raw / "pdf_data").rglob("*.pdf"))
manifest.append({"file": "raw_data/pdf_data/<Category>/<ID>.pdf", "what": "One PDF per resume", "rows": n_pdf, "bytes": sum(p.stat().st_size for p in (raw / "pdf_data").rglob("*.pdf")), "sha256": ""})
for rel, (what, used) in used_by.items():
    f = snap / rel
    manifest.append({"file": f"reference_snapshot/{rel}", "what": what, "rows": rows_in(f), "bytes": f.stat().st_size, "sha256": sha(f)})
    md_rows.append(f"| `{rel}` | {what} | {rows_in(f):,} | {used} | `{sha(f)}` |")
pd.DataFrame(manifest).to_csv(D / "input_versions_manifest.csv", index=False)

md = f"""# Inputs and versions

## Raw data: `02_FINAL_DATA/raw_data/`
`Resume_pdf.csv` (2,484 resumes: ID, Resume_str, Resume_html, Category; Kaggle Resume Dataset, Snehaan Bhawal, CC0) and `pdf_data/<Category>/<ID>.pdf` ({n_pdf:,} PDF files, one per resume).
sha256 of `Resume_pdf.csv`: `{manifest[0]['sha256']}`

## References used: `02_FINAL_DATA/reference_snapshot/`
Exactly the reference files read by the notebooks and by the builder. Nothing was updated while working, so every result in this package comes from these files.

| Source | Version as stated in the report (Table 3.2) | Note |
|---|---|---|
| ESCO | v1.2.1, English, downloaded from the official ESCO portal on 22 July 2026, CC BY 4.0, 13,939 prepared skills | Prepared tables of Salma. Row counts below were recomputed |
| O*NET | Database Release 30.3 (May 2026), accessed July 2026, CC BY 4.0, 1,016 occupations | Prepared tables of Serene. Row counts below were recomputed |

The version labels come from the report; the CSV files do not store a version number, so they cannot be verified from the files themselves. The row counts and the hashes can.

| File | Content | Rows | Used by | sha256 |
|---|---|---|---|---|
""" + "\n".join(md_rows) + "\n\nThe bridge and the blocklist are made by this component (not from ESCO or O*NET).\n"
(snap / "VERSIONS.md").write_text(md, encoding="utf-8")
print(len(manifest), "inputs listed")
