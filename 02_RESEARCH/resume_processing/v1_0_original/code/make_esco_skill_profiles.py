"""Adapter: resume_esco_skills (this package)  ->  resume_esco_skill_profiles (the column format used by the team).

The team file has one row per (resume, ESCO skill) with these columns:
resume_esco_skill_id, resume_id, final_concept_uri, final_esco_skill, skill_type, reuse_level,
representative_resume_skill_text, accepted_skill_record_count, accepted_candidate_count,
accepted_skill_occurrence_count, structure_type_count, extraction_strategy_count,
mapping_method_count, mapping_confidence_count.

How each column is derived from resume_esco_skills (columns of notebook 6):
  final_concept_uri / final_esco_skill / skill_type / reuse_level = conceptUri / canonical_skill / skillType / reuseLevel
  representative_resume_skill_text   = first of the resume texts that were mapped to the skill (matched_from)
  accepted_skill_record_count        = number of distinct resume texts mapped to the skill
  accepted_candidate_count           = same number (one candidate per distinct text)
  accepted_skill_occurrence_count    = mentions
  structure_type_count               = number of resume sections where the skill was found
  extraction_strategy_count          = number of routes (explicit, spotted)
  mapping_method_count, mapping_confidence_count = 1 (every pair has one accepted mapping decision)
Rows are sorted by resume_id (as text) and skill name; resume_esco_skill_id is RES_ + row number (7 digits).

Usage: python make_esco_skill_profiles.py <resume_esco_skills.parquet|csv> <output.csv>
"""
import sys

import pandas as pd


def build(skills: pd.DataFrame) -> pd.DataFrame:
    s = skills
    n_text = s["matched_from"].str.count(r" \| ") + 1
    out = pd.DataFrame({
        "resume_id": s["ID"].astype(str), "final_concept_uri": s["conceptUri"], "final_esco_skill": s["canonical_skill"],
        "skill_type": s["skillType"], "reuse_level": s["reuseLevel"],
        "representative_resume_skill_text": s["matched_from"].str.split(" | ", regex=False).str[0],
        "accepted_skill_record_count": n_text, "accepted_candidate_count": n_text,
        "accepted_skill_occurrence_count": s["mentions"],
        "structure_type_count": s["sections"].str.count(",") + 1, "extraction_strategy_count": s["routes"].str.count(",") + 1,
        "mapping_method_count": 1, "mapping_confidence_count": 1})
    out = out.sort_values(["resume_id", "final_esco_skill"], kind="stable").reset_index(drop=True)
    out.insert(0, "resume_esco_skill_id", [f"RES_{i:07d}" for i in range(1, len(out) + 1)])
    return out


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    df = pd.read_parquet(src) if src.endswith(".parquet") else pd.read_csv(src, dtype={"ID": str})
    build(df).to_csv(dst, index=False, encoding="utf-8-sig")
    print("written", dst)
