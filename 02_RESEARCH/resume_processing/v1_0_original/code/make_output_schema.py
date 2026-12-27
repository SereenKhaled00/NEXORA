"""Writes the output schema of the Resume Processing component (names, types, nullability, meaning, example).

Everything is read from real data: the profile table, the builder output for one sample resume, and the data dictionary.
Output: 02_FINAL_DATA/output_schema.csv, 02_FINAL_DATA/OUTPUT_SCHEMA_example_profile.json

Run (needs the full project folder for the null shares):  python make_output_schema.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nexora_resume import build_profile  # noqa: E402
from nexora_resume.config import PACKAGE, PROCESSED  # noqa: E402
if PROCESSED is None:
    sys.exit("This script needs the full project folder (processed/) next to FINAL_MEMBER_PACKAGE.")

D = PACKAGE / "02_FINAL_DATA"
prof = pd.read_parquet(PROCESSED / "resume_profiles.parquet")
dic = pd.read_csv(D / "data_dictionary.csv").set_index("column")["meaning"].to_dict()
sample = pd.read_csv(D / "sample_inputs" / "sample_resumes_raw.csv", dtype={"ID": str}).fillna("")
r = sample.iloc[0]
ex = build_profile(r["ID"], csv_text=r["Resume_str"], html=r["Resume_html"], pdf_text="", category=r["Category"])


def jtype(v, col):
    if isinstance(v, (bool, np.bool_)):
        return "boolean"
    if isinstance(v, (int, np.integer)):
        return "integer"
    if isinstance(v, (float, np.floating)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array<string>"
    if isinstance(v, dict):
        return "object"
    return None


rows = []
for col, val in ex.items():
    if col in prof.columns:
        s = prof[col]
        t = jtype(val, col)
        if t is None:  # sample value was null: use the table
            t = {"object": "string", "str": "string", "float64": "number", "int64": "integer", "bool": "boolean"}.get(str(s.dtype), str(s.dtype))
        if col in ("skills_extracted", "esco_skills", "esco_skill_uris"):
            t = "array<string>"
        if str(s.dtype) == "float64" and col in ("primary_job_zone",):
            t = "number (whole numbers 1-5)"
        null_share = float(s.isna().mean()) if not (str(s.dtype) in ("str", "object", "string") and s.map(lambda x: isinstance(x, str)).any()) else float((s.fillna("") == "").mean())
        source = "notebooks + builder"
    else:
        t = jtype(val, col) or "string"
        if col == "candidate_title":
            null_share = float(((prof["latest_title"].fillna("") == "") & (prof["header_title"].fillna("") == "")).mean())
        else:
            null_share = 0.0
        source = "builder only"
    rows.append({"column": col, "type": t, "empty_or_null_share": round(null_share, 4), "source": source,
                 "meaning": dic.get(col, "")})
schema = pd.DataFrame(rows)
schema.insert(0, "position", range(1, len(schema) + 1))
schema.to_csv(D / "output_schema.csv", index=False, encoding="utf-8-sig")

# example: long texts shortened, nothing else changed
short = {}
for k, v in ex.items():
    if isinstance(v, str) and len(v) > 60:
        v = f"<text, {len(v):,} characters>"   # no resume content in the example
    if isinstance(v, list) and len(v) > 5:
        v = v[:5] + [f"... ({len(v)} items)"]
    if isinstance(v, (np.integer,)):
        v = int(v)
    if isinstance(v, (np.floating, float)):
        v = None if pd.isna(v) else float(v)
    if isinstance(v, np.bool_):
        v = bool(v)
    short[k] = v
(D / "OUTPUT_SCHEMA_example_profile.json").write_text(json.dumps(short, indent=2, ensure_ascii=False), encoding="utf-8")
print(len(schema), "columns |", schema["type"].value_counts().to_dict())


# ---------------- OUTPUT_SCHEMA.md (for the team lead) -------------------------------------------------
def dtype_name(s):
    d = str(s.dtype)
    if d.startswith(("int", "Int")):
        return "integer"
    if d.startswith(("float", "Float")):
        return "number"
    if d.startswith("bool"):
        return "boolean"
    return "string"


def table_md(df, cols):
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] +
                     ["| " + " | ".join(str(v).replace("|", "/") for v in row) + " |" for row in df[cols].itertuples(index=False)])


related = {
    "resume_esco_skills": ("(resume, accepted ESCO skill)", "ID + conceptUri"),
    "resume_esco_skill_profiles": ("(resume, accepted ESCO skill), team column format", "resume_id + final_concept_uri"),
    "resume_onet_titles": ("resume", "ID"),
    "resume_jobs_onet": ("job of a resume", "ID + job_order"),
}
rel_md = []
for name, (grain, key) in related.items():
    t = pd.read_parquet(PROCESSED / f"{name}.parquet") if (PROCESSED / f"{name}.parquet").exists() else pd.read_csv(PROCESSED / f"{name}.csv", nrows=2000, dtype={"resume_id": str})
    n = len(pd.read_csv(PROCESSED / f"{name}.csv", usecols=[0]))
    cols = pd.DataFrame({"column": t.columns, "type": [dtype_name(t[c]) for c in t.columns]})
    rel_md.append(f"### `{name}` : one row per {grain}; {n:,} rows; key: {key}\n\n" + table_md(cols, ["column", "type"]))

md = f"""# Resume Processing: output schema (Maymona)

**Resume key.** Every table is keyed by the resume identifier, a **string** of digits (for example `"10001727"`), never a number (to keep leading digits safe). It is `ID` in the profile table and in the notebook outputs, and `resume_id` in the team-format file `resume_esco_skill_profiles`. Proposal: freeze the name **`resume_id`** for the integration, and treat `ID` in the profile table as the same field (a one-line rename in an adapter). The identifier is unique: 2,481 profiles, taken from the 2,484 source resumes after removing 1 empty and 2 duplicate resumes.

**Candidate Profile.** One profile per resume, produced by `nexora_resume.build_profile(...)` (49 fields: 43 in the notebook table `resume_profiles` and 6 builder-only). `usable_for_matching` is the flag for the matching stage (true for 2,476 of 2,481: text not empty and at least one accepted ESCO skill). Column `empty_or_null_share` is the share of the 2,481 profiles where the value is empty or null.

{table_md(schema, ["position", "column", "type", "empty_or_null_share", "source", "meaning"])}

## Related tables

{chr(10).join(rel_md)}

## Example profile (one resume of the sample; long texts replaced by their length, lists shortened)

```json
{json.dumps(short, indent=2, ensure_ascii=False)}
```

Notes: lists (`skills_extracted`, `esco_skills`, `esco_skill_uris`) are real JSON arrays in the `.jsonl` / `.parquet` files and are joined with ` | ` in the `.csv` files; `esco_skills` and `esco_skill_uris` have the same order. Contacts (email, link, phone) are masked in all text columns.
"""
(D / "OUTPUT_SCHEMA.md").write_text(md, encoding="utf-8")
print("OUTPUT_SCHEMA.md written", len(md))
