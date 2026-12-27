"""Native source sign-off files: manifest of the 3 native outputs + audit of the 411 Frozen-V2-only ESCO links.

Run (needs the full project folder: processed/):  python make_native_source_signoff.py
Writes 02_FINAL_DATA/native_source_signoff/: SOURCE_MANIFEST_SHA256.csv, 411_EXCLUSION_AUDIT.csv, 411_SUMMARY_BY_CONCEPT.csv
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nexora_resume.config import PACKAGE, PROCESSED, REF  # noqa: E402
if PROCESSED is None:
    sys.exit("This script needs the full project folder (processed/) next to FINAL_MEMBER_PACKAGE.")

OUT = PACKAGE / "02_FINAL_DATA" / "native_source_signoff"
OUT.mkdir(parents=True, exist_ok=True)
OLD = PACKAGE / "02_FINAL_DATA" / "previous_versions" / "resume_esco_skills_OLD_before_POS_fix.csv"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

# ---- manifest of the native outputs ----------------------------------------------------------
prof = pd.read_csv(PROCESSED / "resume_profiles.csv", dtype={"ID": str}, low_memory=False)
sp = pd.read_csv(PROCESSED / "resume_esco_skill_profiles.csv", dtype={"resume_id": str})
rs = pd.read_csv(PROCESSED / "resume_esco_skills.csv", dtype={"ID": str})
rows = [
    ("resume_profiles.csv", len(prof), prof.shape[1], "ID", int(prof["ID"].nunique())),
    ("resume_esco_skill_profiles.csv", len(sp), sp.shape[1], "resume_id + final_concept_uri", int(sp["resume_id"].nunique())),
    ("resume_esco_skills.csv", len(rs), rs.shape[1], "ID + conceptUri", int(rs["ID"].nunique())),
]
man = pd.DataFrame(rows, columns=["file", "rows", "columns", "key", "distinct_resume_ids"])
man["sha256"] = [sha(PROCESSED / f) for f in man["file"]]
man["bytes"] = [(PROCESSED / f).stat().st_size for f in man["file"]]
man.to_csv(OUT / "SOURCE_MANIFEST_SHA256.csv", index=False)

checks = {
    "profiles: 2,481 unique IDs": prof["ID"].is_unique and len(prof) == 2481,
    "usable_for_matching = 2,476": int(prof["usable_for_matching"].astype(str).str.lower().eq("true").sum()) == 2476,
    "skill_profiles pairs = resume_esco_skills pairs (32,099)": set(zip(sp["resume_id"], sp["final_concept_uri"])) == set(zip(rs["ID"], rs["conceptUri"])) and len(rs) == 32099,
    "every skill-file ID is a profile ID": set(rs["ID"]) <= set(prof["ID"]),
    "n_esco_skills equals rows per resume": (prof.set_index("ID")["n_esco_skills"] == rs.groupby("ID").size().reindex(prof["ID"]).fillna(0).astype(int).values).all(),
}

# ---- the 411 links: old snapshot minus native ------------------------------------------------
old = pd.read_csv(OLD, dtype={"ID": str})
native = set(zip(rs["ID"], rs["conceptUri"]))
extra = old[[(a, b) not in native for a, b in zip(old["ID"], old["conceptUri"])]].copy()
bl = pd.read_csv(REF / "skill_blocklist.csv")
reason = dict(zip(bl["skill_norm"].str.strip().str.lower(), bl["reason"]))
extra["source_term_in_resume"] = extra["matched_from"]
extra["blocklist_reason"] = extra["matched_from"].map(lambda s: " / ".join(reason.get(t.strip(), "NOT IN BLOCKLIST") for t in s.split(" | ")))
audit = pd.DataFrame({
    "resume_id": extra["ID"], "esco_concept_uri": extra["conceptUri"], "esco_preferred_label": extra["canonical_skill"],
    "source_term_in_resume": extra["source_term_in_resume"], "blocklist_reason": extra["blocklist_reason"],
    "in_previous_snapshot_32510": True, "in_native_32099": False,
    "runtime_decision": "excluded",
    "exclusion_reason": "documented_blocklist_rule",
    "semantic_validation": "not_human_reviewed",
}).sort_values(["esco_preferred_label", "resume_id"])
audit.to_csv(OUT / "411_EXCLUSION_AUDIT.csv", index=False, encoding="utf-8-sig")
(audit.groupby(["esco_preferred_label", "source_term_in_resume", "blocklist_reason"]).agg(links=("resume_id", "size"), resumes=("resume_id", "nunique"))
 .reset_index().sort_values("links", ascending=False).to_csv(OUT / "411_SUMMARY_BY_CONCEPT.csv", index=False, encoding="utf-8-sig"))
checks.update({
    "previous snapshot = native + 411, nothing else": len(old) == 32510 and len(audit) == 411 and native <= set(zip(old["ID"], old["conceptUri"])),
    "all 411 come from a blocklisted term": not audit["blocklist_reason"].str.contains("NOT IN BLOCKLIST").any(),
    "411 links: 17 concepts, 383 resumes": audit["esco_concept_uri"].nunique() == 17 and audit["resume_id"].nunique() == 383,
})
rec = Path(r"C:\Users\Dell\OneDrive\Desktop\NEXORA_GP2_411_ESCO_Source_Reconciliation_20261121.csv")
if rec.exists():
    r = pd.read_csv(rec, dtype=str)
    checks["same 411 as Serene's reconciliation file"] = set(zip(r["resume_id"], r["esco_concept_uri"])) == set(zip(audit["resume_id"], audit["esco_concept_uri"]))
for k, v in checks.items():
    print("PASS" if v else "FAIL", "-", k)
print(man[["file", "rows", "sha256"]].to_string(index=False))
