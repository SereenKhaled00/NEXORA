"""NEXORA GP2 — Official Task 5 sample-ready ESCO course recommendation adapter.

This is an independent interface to an APPROVED course mapping; it does not replace
Notebook 09 or its frozen legacy Top-20 results. Returned skills are potential
*not-evidenced* skills, never proof that a candidate lacks a skill.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
import pandas as pd

ESCO_URI = re.compile(r"^http://data\.europa\.eu/esco/skill/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
REQUIRED_MAPPING = [
    "course_id", "course_name", "course_url", "conceptUri", "match_status",
    "human_review_status", "approved_for_recommendations", "match_method",
    "match_score", "course_data_quality_score",
]
METHOD_PRIORITY = {"exact_preferred_label": 3, "exact_alternative_label": 2, "exact_hidden_label": 1}


def _string(values):
    return values.astype("string").fillna("").str.strip()


def _approved_flag(value):
    return str(value).strip().lower() in {"true", "1", "yes"}


def prepare_approved_mapping(mapping: pd.DataFrame, score_snapshot: pd.DataFrame | None = None):
    """Strictly separate approved mappings from suggestions and restore 5 traced scores.

    `approved` here refers only to source metadata, NOT independent expert review.
    """
    missing = set(REQUIRED_MAPPING) - set(mapping.columns)
    if missing:
        raise ValueError(f"Course mapping missing columns: {sorted(missing)}")
    data = mapping.copy()
    for c in ("course_id", "course_name", "course_url", "conceptUri", "match_status", "human_review_status", "match_method"):
        data[c] = _string(data[c])
    valid_uri = data.conceptUri.map(lambda x: bool(ESCO_URI.fullmatch(str(x))))
    flags = data.approved_for_recommendations.map(_approved_flag)
    approved = (flags & data.match_status.str.lower().eq("matched")
                & data.human_review_status.str.lower().eq("approved") & valid_uri
                & data.course_id.ne("") & data.course_url.str.startswith("https://"))
    audit = data.loc[~approved, ["course_id", "conceptUri", "match_status", "human_review_status", "approved_for_recommendations"]].copy()
    audit["reason"] = "NOT_APPROVED_OR_INVALID_MAPPING"
    data = data.loc[approved].copy()
    data["course_data_quality_score"] = pd.to_numeric(data.course_data_quality_score, errors="coerce")
    if score_snapshot is not None and data.course_data_quality_score.isna().any():
        needed = {"course_id", "course_url", "course_data_quality_score"}
        if needed - set(score_snapshot.columns):
            raise ValueError("Score snapshot requires course_id, course_url, course_data_quality_score")
        score = score_snapshot[list(needed)].copy()
        if score.duplicated(["course_id", "course_url"]).any():
            raise ValueError("Duplicate scores in snapshot")
        score["course_data_quality_score"] = pd.to_numeric(score.course_data_quality_score, errors="coerce")
        data = data.merge(score.rename(columns={"course_data_quality_score": "historical_quality_score"}),
                          on=["course_id", "course_url"], how="left", validate="many_to_one")
        data["course_data_quality_score"] = data.course_data_quality_score.fillna(data.historical_quality_score)
        data.drop(columns=["historical_quality_score"], inplace=True)
    if data.course_data_quality_score.isna().any() or not data.course_data_quality_score.between(0,3).all():
        raise ValueError("Approved mapping has unknown/invalid course quality: no invented defaults permitted")
    data["match_score"] = pd.to_numeric(data.match_score, errors="coerce")
    if data.match_score.isna().any() or not data.match_score.between(0,1).all():
        raise ValueError("Approved mapping contains invalid match_score")
    if data.duplicated(["course_id", "conceptUri"]).any():
        raise ValueError("Approved mapping has duplicate course–ESCO URI pairs")
    data["mapping_method_priority"] = data.match_method.map(METHOD_PRIORITY).fillna(0).astype(int)
    return data, audit


@dataclass
class RecommendationOutputs:
    courses: pd.DataFrame
    skill_explanations: pd.DataFrame
    skill_coverage: pd.DataFrame
    excluded_mapping_audit: pd.DataFrame


def recommend_courses_for_missing_skills(
    missing_skills: pd.DataFrame,
    mapping: pd.DataFrame,
    score_snapshot: pd.DataFrame | None = None,
    *,
    max_skills: int = 5,
    max_courses_per_skill: int = 3,
    max_courses_per_resume: int = 10,
) -> RecommendationOutputs:
    """Recommend approved courses for arbitrary resume–ESCO missing-skill pairs.

    Deterministic priority: skill_priority_rank ASC; for each skill, method priority
    DESC, match_score DESC, quality DESC, course_id ASC. First pass gives each
    covered skill a course; second pass fills extra course slots. No per-resume
    duplicate courses. Null/invalid ESCO URIs are *Unknown* (not zero coverage).
    """
    required = {"resume_id", "conceptUri"}
    if required - set(missing_skills.columns):
        raise ValueError(f"Missing skills input needs columns: {sorted(required)}")
    if any(x <= 0 for x in (max_skills, max_courses_per_skill, max_courses_per_resume)):
        raise ValueError("Ranking limits must be positive")
    approved, excluded = prepare_approved_mapping(mapping, score_snapshot)
    inp = missing_skills.copy()
    inp["resume_id"] = _string(inp.resume_id)
    inp["conceptUri"] = _string(inp.conceptUri)
    if inp.resume_id.eq("").any():
        raise ValueError("resume_id cannot be missing")
    if "skill_priority_rank" not in inp:
        inp["skill_priority_rank"] = 1
    inp["skill_priority_rank"] = pd.to_numeric(inp.skill_priority_rank, errors="coerce")
    if inp.skill_priority_rank.isna().any() or (inp.skill_priority_rank < 1).any():
        raise ValueError("skill_priority_rank must be a positive number")
    inp = inp.sort_values(["resume_id", "skill_priority_rank", "conceptUri"], kind="stable")
    inp = inp.drop_duplicates(["resume_id", "conceptUri"], keep="first")
    approved_uris = set(approved.conceptUri)
    inp["evidence_status"] = inp.conceptUri.map(lambda u: (
        "UnknownSkillEvidence" if not ESCO_URI.fullmatch(u) else
        "ConfirmedCourseAvailable" if u in approved_uris else
        "NoConfirmedCourse"
    ))
    coverage = inp[["resume_id", "conceptUri", "skill_priority_rank", "evidence_status"]].copy()
    candidates = inp[inp.evidence_status.eq("ConfirmedCourseAvailable")].copy()
    candidates = candidates.groupby("resume_id", group_keys=False)[["resume_id", "conceptUri", "skill_priority_rank"]].head(max_skills)
    joined = candidates.merge(approved, on="conceptUri", how="inner", validate="many_to_many")
    joined = joined.sort_values(
        ["resume_id", "skill_priority_rank", "conceptUri", "mapping_method_priority", "match_score", "course_data_quality_score", "course_id"],
        ascending=[True,True,True,False,False,False,True], kind="stable"
    )
    joined["course_rank_for_skill"] = joined.groupby(["resume_id", "conceptUri"]).cumcount() + 1
    joined = joined[joined.course_rank_for_skill <= max_courses_per_skill].copy()
    rows = []; explanations = []
    for rid, group in joined.groupby("resume_id", sort=True):
        skills = list(group.conceptUri.drop_duplicates())
        selected_ids = set(); selected = []
        by_skill = {u: group[group.conceptUri.eq(u)].to_dict("records") for u in skills}
        # Coverage-first pass; already picked course may satisfy several skills.
        for uri in skills:
            arr = by_skill[uri]
            if any(x["course_id"] in selected_ids for x in arr):
                continue
            for item in arr:
                if item["course_id"] not in selected_ids:
                    selected.append(item); selected_ids.add(item["course_id"]); break
            if len(selected_ids) >= max_courses_per_resume:
                break
        # Priority-first fill; preserve coverage established by first pass.
        if len(selected_ids) < max_courses_per_resume:
            for uri in skills:
                for item in by_skill[uri]:
                    if item["course_id"] not in selected_ids:
                        selected.append(item); selected_ids.add(item["course_id"])
                    if len(selected_ids) >= max_courses_per_resume:break
                if len(selected_ids) >= max_courses_per_resume:break
        selected = sorted(selected, key=lambda x: (
            x["skill_priority_rank"],-x["mapping_method_priority"],-x["match_score"],
            -x["course_data_quality_score"],x["course_id"]))
        for rank, picked in enumerate(selected, start=1):
            cid = picked["course_id"]
            covered = sorted(set(group.loc[group.course_id.eq(cid), "conceptUri"]))
            rows.append({"resume_id": rid, "course_id": cid, "course_name": picked["course_name"],
                         "course_url": picked["course_url"], "course_recommendation_rank": rank,
                         "covered_missing_skill_count": len(covered),
                         "covered_concept_uris": " | ".join(covered),
                         "best_skill_priority_rank": picked["skill_priority_rank"],
                         "course_data_quality_score": picked["course_data_quality_score"],
                         "match_score": picked["match_score"],
                         "mapping_method": picked["match_method"],
                         "source_evidence_type": "approved_metadata_not_independent_ground_truth"})
            for uri in covered:
                explanations.append({"resume_id":rid, "conceptUri":uri, "course_id":cid,
                                     "course_recommendation_rank":rank,
                                     "explanation":"Course has source-approved ESCO URI mapping"})
    course_cols = ["resume_id","course_id","course_name","course_url","course_recommendation_rank",
                   "covered_missing_skill_count","covered_concept_uris","best_skill_priority_rank",
                   "course_data_quality_score","match_score","mapping_method","source_evidence_type"]
    explain_cols = ["resume_id","conceptUri","course_id","course_recommendation_rank","explanation"]
    result = pd.DataFrame(rows, columns=course_cols)
    explained = pd.DataFrame(explanations, columns=explain_cols)
    if result.duplicated(["resume_id","course_id"]).any():
        raise AssertionError("Duplicate course in final list")
    for _, g in result.groupby("resume_id"):
        if g.course_recommendation_rank.tolist() != list(range(1,len(g)+1)):
            raise AssertionError("Non-sequential course rank")
    return RecommendationOutputs(result, explained, coverage.reset_index(drop=True), excluded)
