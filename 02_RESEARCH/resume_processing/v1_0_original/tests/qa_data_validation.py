"""QA of the final resume data (Tasks 1 and 4). Every number is recomputed from the files, nothing is typed by hand.

Run:  python qa_data_validation.py
Writes (03_TESTS/qa_results/): final_resume_data_summary.json, qa_checks.csv, esco_old_vs_new_removed_skills.csv
"""
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01_FINAL_CODE"))
from nexora_resume.config import ESCO_DIR, ONET_DIR, PROCESSED, QUALITY, RAW, ROOT  # noqa: E402
if PROCESSED is None:
    sys.exit("This script needs the full project folder (raw/, processed/, quality/) next to FINAL_MEMBER_PACKAGE.")

OUT = HERE / "qa_results"
OUT.mkdir(exist_ok=True)
checks, summary = [], {}


def check(area, name, ok, detail):
    checks.append({"area": area, "check": name, "result": "PASS" if ok else "FAIL", "detail": detail})


# ---------------- Task 1: dataset ----------------------------------------------------------------
raw = pd.read_csv(RAW / "Resume_pdf.csv", dtype={"ID": str})
prof = pd.read_parquet(PROCESSED / "resume_profiles.parquet")
dups = pd.read_csv(QUALITY / "duplicates_removed.csv", dtype=str)
text_empty = raw["Resume_str"].isna() | (raw["Resume_str"].fillna("").str.strip() == "")
n_pdf = sum(1 for _ in (RAW / "pdf_data").rglob("*.pdf"))
summary["raw"] = {"rows": len(raw), "unique_ids": int(raw["ID"].nunique()), "categories": int(raw["Category"].nunique()),
                  "empty_csv_text": int(text_empty.sum()), "pdf_files": n_pdf,
                  "sha256_Resume_pdf_csv": hashlib.sha256((RAW / "Resume_pdf.csv").read_bytes()).hexdigest()}
summary["cleaning"] = {"duplicates_removed": int(len(dups)), "empty_removed": int(text_empty.sum()),
                       "profiles": int(len(prof)), "usable_for_matching": int(prof["usable_for_matching"].sum()),
                       "profile_status": prof["profile_status"].value_counts().to_dict()}
check("dataset", "raw IDs are unique", raw["ID"].is_unique, f"{len(raw)} rows")
check("dataset", "profiles = raw - duplicates - empty", len(prof) == len(raw) - len(dups) - int(text_empty.sum()),
      f"{len(raw)} - {len(dups)} - {int(text_empty.sum())} = {len(raw) - len(dups) - int(text_empty.sum())} | profiles {len(prof)}")
check("dataset", "one PDF per raw resume", n_pdf == len(raw), f"{n_pdf} PDF files")
check("dataset", "profile IDs are unique and exist in the raw file", prof["ID"].is_unique and set(prof["ID"]) <= set(raw["ID"]), "")
check("dataset", "each removed duplicate points to a kept resume", set(dups["kept_ID"]) <= set(prof["ID"]), f"{len(dups)} duplicates")
check("dataset", "24 categories in the profiles", prof["Category"].nunique() == 24, f"{prof['Category'].nunique()}")

# ---------------- Task 4: ESCO --------------------------------------------------------------------
esco_skills = pd.read_csv(ESCO_DIR / "Skills_output/clean_skills.csv", usecols=["conceptUri", "preferredLabel"])
map_tbl = pd.read_parquet(PROCESSED / "esco_skill_mapping_table.parquet")
rs = pd.read_parquet(PROCESSED / "resume_esco_skills.parquet")
valid = set(esco_skills["conceptUri"])
check("esco", "every URI exists in the official ESCO skills table", rs["conceptUri"].isin(valid).all(), f"{rs['conceptUri'].nunique()} distinct URIs")
check("esco", "no duplicate (resume, skill) pair", not rs.duplicated(["ID", "conceptUri"]).any(), f"{len(rs)} rows")
pref = esco_skills.set_index("conceptUri")["preferredLabel"]
label_ok = (rs["canonical_skill"].values == rs["conceptUri"].map(pref).values).mean()
check("esco", "canonical label equals the official preferred label", label_ok > 0.95,
      f"{label_ok:.1%} equal (the rest are matches through an alternative label of a skill with a different preferred label)")
acc_uris = set(map_tbl.loc[map_tbl["status"] == "accepted", "conceptUri"])
check("esco", "outputs contain ONLY accepted mappings", set(rs["conceptUri"]) <= acc_uris, "all URIs come from status=accepted rows")
non_acc = map_tbl[map_tbl["status"] != "accepted"]
leak = set(rs["matched_from"].str.split(" \\| ").explode()) & set(non_acc["skill"])
check("esco", "no skill that was blocked/ambiguous/rejected/unmapped is in the outputs", len(leak) == 0, f"{len(leak)} found")
summary["esco"] = {"distinct_skills_mapped": int(len(map_tbl)),
                   "status_counts": map_tbl["status"].value_counts().to_dict(),
                   "accepted_by_method": map_tbl.loc[map_tbl["status"] == "accepted", "method"].value_counts().to_dict(),
                   "resume_skill_rows": int(len(rs)), "resumes_with_esco": int(rs["ID"].nunique()),
                   "share_of_mentions": json.load(open(QUALITY / "esco_mapping_report.json"))["status_share_of_mentions"]}

# old (pre-blocklist) vs current resume_esco_skills.csv: explains the row difference
old_path = HERE.parent / "02_FINAL_DATA" / "previous_versions" / "resume_esco_skills_OLD_before_POS_fix.csv"
if old_path.exists():
    old = pd.read_csv(old_path, dtype={"ID": str})
    key_old = set(zip(old["ID"], old["conceptUri"])) if "conceptUri" in old else None
    if key_old is not None:
        key_new = set(zip(rs["ID"], rs["conceptUri"]))
        removed = pd.DataFrame(sorted(key_old - key_new), columns=["ID", "conceptUri"])
        removed = removed.merge(esco_skills.rename(columns={"preferredLabel": "skill"}), on="conceptUri", how="left")
        removed["skill"].value_counts().rename_axis("skill").reset_index(name="pairs_removed").to_csv(
            OUT / "esco_old_vs_new_removed_skills.csv", index=False, encoding="utf-8-sig")
        summary["esco_old_vs_new"] = {"old_rows": int(len(old)), "new_rows": int(len(rs)), "pairs_only_in_old": len(key_old - key_new),
                                      "pairs_only_in_new": len(key_new - key_old), "top_removed": removed["skill"].value_counts().head(5).to_dict()}

# ---------------- Task 4: O*NET -------------------------------------------------------------------
occ = pd.read_csv(ONET_DIR / "clean_occupation_data.csv", usecols=["O*NET-SOC Code", "Title"])
valid_soc = set(occ["O*NET-SOC Code"])
omap = pd.read_parquet(PROCESSED / "onet_title_mapping_table.parquet")
jobs_onet = pd.read_parquet(PROCESSED / "resume_jobs_onet.parquet")
acc = omap[omap["mapping_accepted"]]
check("onet", "accepted titles have a valid SOC code", acc["onet_soc_code"].isin(valid_soc).all(), f"{len(acc)} accepted titles")
check("onet", "profile primary SOC codes are valid", prof["primary_onet_soc"].dropna().isin(valid_soc).all(), f"{prof['primary_onet_soc'].nunique()} codes")
_non = jobs_onet.loc[~jobs_onet["mapping_accepted"], "onet_soc_code"].fillna("")
check("onet", "non-accepted titles carry no SOC code in jobs (empty or null)", (_non == "").all(), f"{len(_non)} jobs not accepted")
check("onet", "every primary SOC comes from an accepted title", set(prof["primary_onet_soc"].dropna()) <= set(acc["onet_soc_code"]), "")
check("onet", "SOC code of each accepted title matches its official title",
      (acc["onet_soc_code"].map(occ.set_index("O*NET-SOC Code")["Title"]) == acc["official_occupation_title"]).mean() > 0.99, "")
summary["onet"] = {"distinct_titles": int(len(omap)), "status_counts": omap["match_status"].value_counts().to_dict(),
                   "accepted_by_method": acc["method"].value_counts().to_dict(),
                   "jobs": int(len(jobs_onet)), "jobs_mapped_share": round(float(jobs_onet["mapping_accepted"].mean()), 4),
                   "resumes_with_primary_occupation": int(prof["primary_onet_soc"].notna().sum()),
                   "accepted_without_shared_word_share_of_uses": round(float(acc.loc[acc["official_overlap"] == 0, "n_uses"].sum() / acc["n_uses"].sum()), 4)}

res = pd.DataFrame(checks)
res.to_csv(OUT / "qa_checks.csv", index=False, encoding="utf-8-sig")
(OUT / "final_resume_data_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
print(res.to_string(index=False))
print(json.dumps(summary, indent=2, default=str)[:3500])
print("\nPASS", int((res["result"] == "PASS").sum()), "FAIL", int((res["result"] == "FAIL").sum()))


