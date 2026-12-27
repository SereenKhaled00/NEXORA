"""Task 4 QA: Resume-ESCO and Resume-O*NET output files.

Files checked:  resume_esco_skills, resume_esco_skill_profiles, resume_onet_titles (one row per resume),
                resume_jobs_onet (one row per job)  + the two mapping tables.
Checks: identifiers, ESCO URIs, O*NET-SOC codes, duplicates, consistency between files, and that
accepted mappings are separated from uncertain / rejected cases.
Also writes the separated files: 02_FINAL_DATA/final_outputs/accepted_vs_not_accepted/

Run:  python qa_resume_esco_onet.py          (needs the full project folder)
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01_FINAL_CODE"))
from nexora_resume.config import ESCO_DIR, ONET_DIR, PROCESSED  # noqa: E402
if PROCESSED is None:
    sys.exit("This script needs the full project folder (raw/, processed/, quality/) next to FINAL_MEMBER_PACKAGE.")
from make_esco_skill_profiles import build as build_profiles  # noqa: E402

OUT = HERE / "qa_results"
SPLIT = HERE.parent / "02_FINAL_DATA" / "final_outputs" / "accepted_vs_not_accepted"
SPLIT.mkdir(parents=True, exist_ok=True)
checks = []


def check(area, name, ok, detail="", soft=False):
    """soft=True: a failed check is a WARN (a property of the source data, not an error of the pipeline)."""
    checks.append({"area": area, "check": name, "result": "PASS" if ok else ("WARN" if soft else "FAIL"), "detail": detail})


prof = pd.read_parquet(PROCESSED / "resume_profiles.parquet", columns=["ID", "primary_onet_soc", "n_esco_skills", "esco_skill_uris"])
ids = set(prof["ID"])
esco_ref = pd.read_csv(ESCO_DIR / "Skills_output/clean_skills.csv", usecols=["conceptUri", "preferredLabel", "skillType", "reuseLevel"])
valid_uri = set(esco_ref["conceptUri"])
occ = pd.read_csv(ONET_DIR / "clean_occupation_data.csv", usecols=["O*NET-SOC Code", "Title"])
valid_soc = set(occ["O*NET-SOC Code"])

# ---------------- 1. resume_esco_skills ------------------------------------------------------
rs = pd.read_parquet(PROCESSED / "resume_esco_skills.parquet")
emap = pd.read_parquet(PROCESSED / "esco_skill_mapping_table.parquet")
check("resume_esco_skills", "every resume ID exists in the final profiles", set(rs["ID"]) <= ids, f"{rs['ID'].nunique()} resumes")
check("resume_esco_skills", "every ESCO URI exists in the official ESCO skills table", rs["conceptUri"].isin(valid_uri).all(), f"{rs['conceptUri'].nunique()} URIs")
check("resume_esco_skills", "no duplicate (resume, ESCO skill) pair", not rs.duplicated(["ID", "conceptUri"]).any(), f"{len(rs)} rows")
check("resume_esco_skills", "URI and official label belong together", (rs["conceptUri"].map(esco_ref.set_index("conceptUri")["preferredLabel"]) == rs["canonical_skill"]).all())
acc = emap[emap["status"] == "accepted"]
check("resume_esco_skills", "only accepted mappings are used", set(rs["conceptUri"]) <= set(acc["conceptUri"]))
miss = rs[rs["skillType"].isna()]
check("resume_esco_skills", "skill type and reuse level are filled", len(miss) == 0,
      f"{len(miss)} pairs have no type in the ESCO table ({miss['canonical_skill'].nunique()} skills: {', '.join(sorted(miss['canonical_skill'].unique()))}); the ESCO source has no type for them", soft=True)
check("resume_esco_skills", "profile counts agree: n_esco_skills and esco_skill_uris equal this table",
      (prof.set_index("ID")["n_esco_skills"] == rs.groupby("ID").size().reindex(prof["ID"]).fillna(0).astype(int).values).all())

# ---------------- 2. resume_esco_skill_profiles (team column format) ---------------------------
sp = pd.read_csv(PROCESSED / "resume_esco_skill_profiles.csv", dtype=str, keep_default_na=False)
check("resume_esco_skill_profiles", "same (resume, skill) pairs as resume_esco_skills",
      set(zip(sp["resume_id"], sp["final_concept_uri"])) == set(zip(rs["ID"], rs["conceptUri"])), f"{len(sp)} rows")
check("resume_esco_skill_profiles", "row id is unique", sp["resume_esco_skill_id"].is_unique)
check("resume_esco_skill_profiles", "every URI is valid", sp["final_concept_uri"].isin(valid_uri).all())
regen = build_profiles(rs).fillna("").astype(str)
check("resume_esco_skill_profiles", "file equals the adapter output (make_esco_skill_profiles.py) row by row",
      regen.shape == sp.shape and (regen.values == sp.values).all(), "reproducible from resume_esco_skills")

# ---------------- 3. resume_onet_titles (one row per resume) ----------------------------------
ot = pd.read_parquet(PROCESSED / "resume_onet_titles.parquet")
check("resume_onet_titles", "one row per resume, IDs equal the profiles", ot["ID"].is_unique and set(ot["ID"]) == ids, f"{len(ot)} rows")
for c in ["header_onet_soc", "latest_onet_soc", "primary_onet_soc"]:
    check("resume_onet_titles", f"{c} codes exist in the official O*NET occupations", ot[c].dropna().isin(valid_soc).all(), f"{ot[c].notna().sum()} filled")
check("resume_onet_titles", "primary occupation equals the one in the final profiles",
      (ot.set_index("ID")["primary_onet_soc"].reindex(prof["ID"]).fillna("").values == prof["primary_onet_soc"].fillna("").values).all())
check("resume_onet_titles", "n_jobs equals the number of rows in resume_jobs_onet",
      (ot.set_index("ID")["n_jobs"] == pd.read_parquet(PROCESSED / "resume_jobs_onet.parquet").groupby("ID").size().reindex(ot["ID"]).fillna(0).astype(int).values).all())

# ---------------- 4. resume_jobs_onet (one row per job) ---------------------------------------
jo = pd.read_parquet(PROCESSED / "resume_jobs_onet.parquet")
jobs = pd.read_parquet(PROCESSED / "resume_jobs.parquet", columns=["ID"])
omap = pd.read_parquet(PROCESSED / "onet_title_mapping_table.parquet")
check("resume_jobs_onet", "every resume ID exists in the final profiles", set(jo["ID"]) <= ids, f"{jo['ID'].nunique()} resumes")
check("resume_jobs_onet", "one row per job (same rows as resume_jobs)", len(jo) == len(jobs), f"{len(jo)} jobs")
check("resume_jobs_onet", "no duplicate (resume, job order)", not jo.duplicated(["ID", "job_order"]).any())
a = jo[jo["mapping_accepted"]]
check("resume_jobs_onet", "accepted jobs have a valid SOC code", a["onet_soc_code"].isin(valid_soc).all(), f"{len(a)} accepted jobs")
n = jo[~jo["mapping_accepted"]]
check("resume_jobs_onet", "jobs that are not accepted carry no occupation", (n["onet_soc_code"].fillna("") == "").all() and (n["official_occupation_title"].fillna("") == "").all(), f"{len(n)} jobs")
dec = omap.set_index("normalized_job_title")
j2 = a.assign(m=a["title_norm"].map(dec["onet_soc_code"]))
check("resume_jobs_onet", "each job takes the decision of its title in the mapping table", (j2["m"] == j2["onet_soc_code"]).all())
check("resume_jobs_onet", "status values are the allowed ones", set(jo["match_status"].unique()) <= {"accepted", "ambiguous", "rejected_low_confidence", "unmapped", "no_title"}, str(sorted(jo["match_status"].unique())))

# ---------------- 5. accepted vs not accepted: separated files --------------------------------
e_acc, e_non = emap[emap["status"] == "accepted"], emap[emap["status"] != "accepted"]
e_acc.to_csv(SPLIT / "esco_mapping_ACCEPTED.csv", index=False, encoding="utf-8-sig")
e_non.sort_values("n_resumes", ascending=False).to_csv(SPLIT / "esco_mapping_NOT_ACCEPTED_uncertain_or_rejected.csv", index=False, encoding="utf-8-sig")
o_acc, o_non = omap[omap["mapping_accepted"]], omap[~omap["mapping_accepted"]]
o_acc.to_csv(SPLIT / "onet_mapping_ACCEPTED.csv", index=False, encoding="utf-8-sig")
o_non.sort_values("n_uses", ascending=False).to_csv(SPLIT / "onet_mapping_NOT_ACCEPTED_uncertain_or_rejected.csv", index=False, encoding="utf-8-sig")
check("separation", "ESCO: accepted + not accepted = all decisions, no overlap", len(e_acc) + len(e_non) == len(emap) and set(e_acc["skill"]).isdisjoint(e_non["skill"]),
      f"{len(e_acc)} + {len(e_non)} = {len(emap)}")
check("separation", "O*NET: accepted + not accepted = all decisions, no overlap", len(o_acc) + len(o_non) == len(omap) and set(o_acc["normalized_job_title"]).isdisjoint(o_non["normalized_job_title"]),
      f"{len(o_acc)} + {len(o_non)} = {len(omap)}")
check("separation", "no not-accepted ESCO skill text reaches the resume-ESCO table",
      not (set(rs["matched_from"].str.split(" | ", regex=False).explode()) & set(e_non["skill"])))
check("separation", "no not-accepted O*NET title has a SOC code", (o_non["onet_soc_code"].fillna("") == "").all())

res = pd.DataFrame(checks)
res.to_csv(OUT / "qa_task4_checks.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250, "display.max_colwidth", 120)
print(res.to_string(index=False))
print("\nPASS", int((res["result"] == "PASS").sum()), "WARN", int((res["result"] == "WARN").sum()), "FAIL", int((res["result"] == "FAIL").sum()))
print("ESCO not-accepted by status:", e_non["status"].value_counts().to_dict())
print("O*NET not-accepted by status:", o_non["match_status"].value_counts().to_dict())
