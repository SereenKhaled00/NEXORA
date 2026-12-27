"""Nexora ESCO-Course review and release pipeline.

Consumes only the pending-review outputs of Notebook 08. It does not auto-approve
lexical aliases, fuzzy suggestions, or semantic pilot candidates. A reviewer
must explicitly approve each course-skill-to-ESCO candidate with evidence.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import tempfile
from typing import Optional

import pandas as pd


SOURCE_TYPES = ("exact_alias", "ambiguous_alias", "tfidf_candidate")
DECISION_FIELDS = (
    "review_decision", "reviewer", "reviewed_at", "review_confidence", "review_notes"
)
CANDIDATE_FIELDS = [
    "candidate_id", "course_id", "course_name", "course_url",
    "course_category_normalized", "language", "course_data_quality_score",
    "course_skill", "normalized_course_skill", "conceptUri",
    "esco_preferred_label", "skillType", "reuseLevel", "matched_esco_alias",
    "alias_type", "match_method", "candidate_source", "review_priority",
    "lexical_match_score", "suggestion_similarity", "quality_flag"
]
APPROVED_FIELDS = [
    "course_id", "course_name", "course_url", "course_category_normalized",
    "language", "course_data_quality_score", "course_skill",
    "normalized_course_skill", "conceptUri", "esco_preferred_label",
    "skillType", "reuseLevel", "matched_esco_alias", "alias_type",
    "match_method", "lexical_match_score", "match_score", "match_status",
    "human_review_status", "review_priority", "approved_for_recommendations",
    "reviewer", "reviewed_at", "review_notes", "candidate_id"
]


# ============================================
# 1 — Read and Validate Source CSV Files
# ============================================
def _read(path: Path, cols: list[str]) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Missing pending-review input: {path}")
    df = pd.read_csv(path, low_memory=False, dtype={"course_id": "string"}, encoding="utf-8-sig")
    missing = sorted(set(cols).difference(df.columns))
    if missing:
        raise ValueError(f"{path.name} missing columns: {missing}")
    return df


# ============================================
# 2 — Safely Save CSV Files
# ============================================
def _atomic_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8-sig", newline="", dir=path.parent,
                                     prefix=".draft_", suffix=".csv", delete=False) as file:
        tmp = Path(file.name)
        try:
            df.to_csv(file, index=False)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
    os.replace(tmp, path)


# ============================================
# 3 — Normalize Candidate Source Fields
# ============================================
def _prepare_source(df: pd.DataFrame, source: str, rename: dict[str, str]) -> pd.DataFrame:
    frame = df.rename(columns=rename).copy()
    frame["candidate_source"] = source
    if source == "exact_alias":
        frame["review_priority"] = frame["review_priority"].fillna("standard")
        # The value 1.0 is lexical equality only, not semantic confidence.
    else:
        frame["review_priority"] = "high"
    if source == "ambiguous_alias":
        frame["match_method"] = "ambiguous_alias_candidate"
    if source == "tfidf_candidate":
        frame["match_method"] = "tfidf_candidate"
    for col in CANDIDATE_FIELDS:
        if col not in frame:
            frame[col] = pd.NA
    return frame[CANDIDATE_FIELDS[1:-1]].copy()


# ============================================
# 4 — Build Stable Candidate Identifiers
# ============================================
def _candidate_id(row: pd.Series) -> str:
    # Stable identity across runs and ordering; does NOT use display labels.
    raw = "\x1f".join(str(row[k]) for k in (
        "course_id", "normalized_course_skill", "conceptUri"
    ))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


# ============================================
# 5 — Build Deduplicated Review Candidates
# ============================================
def build_review_candidates(pending_dir: Path) -> tuple[pd.DataFrame, dict]:
    exact = _read(pending_dir / "esco_course_mapping.csv", [
        "course_id", "normalized_course_skill", "conceptUri", "course_skill",
        "course_name", "match_status", "approved_for_recommendations"
    ])
    ambig = _read(pending_dir / "ambiguous_course_skill_matches.csv", [
        "course_id", "normalized_course_skill", "candidate_conceptUri", "course_skill",
        "candidate_esco_skill"
    ])
    unmatched = _read(pending_dir / "unmatched_course_skills.csv", [
        "course_id", "normalized_course_skill", "suggested_conceptUri",
        "suggestion_status", "course_skill"
    ])
    if not exact["match_status"].eq("exact_alias_pending_review").all():
        raise ValueError("Exact-alias input is not an entirely pending-review snapshot")
    if exact["approved_for_recommendations"].astype(str).str.lower().ne("false").any():
        raise ValueError("Review inputs must not contain pre-approved lexical matches")

    sources = [
        _prepare_source(exact, "exact_alias", {}),
        _prepare_source(ambig, "ambiguous_alias", {
            "candidate_conceptUri": "conceptUri", "candidate_esco_skill": "esco_preferred_label",
            "matched_ambiguous_alias": "matched_esco_alias"
        }),
        _prepare_source(unmatched.loc[unmatched["suggestion_status"].eq("candidate_review")].copy(),
                        "tfidf_candidate", {
                            "suggested_conceptUri": "conceptUri",
                            "suggested_esco_skill": "esco_preferred_label",
                            "suggested_skillType": "skillType",
                            "suggested_reuseLevel": "reuseLevel",
                        }),
    ]
    # Normalize sparse candidate schemas before concatenation (pandas future-safe).
    candidates = pd.concat([source.astype(object) for source in sources], ignore_index=True)
    required_key = ["course_id", "normalized_course_skill", "conceptUri"]
    if candidates[required_key].isna().any().any():
        raise ValueError("Review candidates contain a null course, skill label, or ESCO URI")
    if candidates[required_key].astype("string").apply(lambda c: c.str.strip().eq("")).any().any():
        raise ValueError("Review candidates contain an empty course, skill label, or ESCO URI")
    if not candidates["conceptUri"].astype("string").str.startswith(
        ("http://data.europa.eu/esco/skill/", "https://data.europa.eu/esco/skill/")
    ).all():
        raise ValueError("Unrecognized ESCO skill URI in review candidates")

    issue_path = pending_dir / "source_skill_quality_issues.csv"
    quarantined = set()
    if issue_path.exists():
        quarantined = set(_read(issue_path, ["course_id"])["course_id"].dropna().astype(str))
    num_quarantined = int(candidates["course_id"].isin(quarantined).sum())
    candidates = candidates.loc[~candidates["course_id"].isin(quarantined)].copy()

    # If multiple methods propose the same course-skill concept, prefer lexical
    # evidence in the review queue. This DOES NOT constitute validation.
    candidates["_source_priority"] = candidates["candidate_source"].map({
        "exact_alias": 0, "ambiguous_alias": 1, "tfidf_candidate": 2
    }).astype(int)
    candidates = candidates.sort_values(
        ["_source_priority", "course_id", "normalized_course_skill", "conceptUri"],
        kind="stable"
    )
    num_deduped = int(candidates.duplicated(required_key).sum())
    candidates = candidates.drop_duplicates(required_key, keep="first").drop(
        columns="_source_priority"
    )
    # Recover course quality from the authoritative prepared catalog when a
    # candidate came from a sparse ambiguous/TF-IDF source. A real catalog
    # score of zero is valid; unknown scores must not be silently set to zero.
    module_dir = pending_dir.parent.parent
    catalog_candidates = [
        module_dir.parent / "02_Courses_Data" / "Processed_Data" / "course_catalog_prepared.csv",
        module_dir.parent.parent / "02_Courses_Data" / "Processed_Data" / "course_catalog_prepared.csv",
    ]
    catalog_path = next((path for path in catalog_candidates if path.is_file()), None)
    if catalog_path is not None:
        catalog = _read(catalog_path, ["course_id", "course_data_quality_score"])
        if catalog["course_id"].duplicated().any():
            raise ValueError("Duplicate course_id in prepared catalog")
        catalog_score = pd.to_numeric(catalog["course_data_quality_score"], errors="coerce")
        if catalog_score.isna().any() or not catalog_score.between(0, 3).all():
            raise ValueError("Catalog has missing or out-of-range course quality scores")
        quality_lookup = pd.Series(catalog_score.to_numpy(), index=catalog["course_id"].astype(str))
        stored_score = pd.to_numeric(candidates["course_data_quality_score"], errors="coerce")
        source_score = pd.to_numeric(
            candidates["course_id"].astype(str).map(quality_lookup), errors="coerce"
        )
        mismatch = stored_score.notna() & source_score.notna() & stored_score.ne(source_score)
        if mismatch.any():
            raise ValueError("Course candidate quality disagrees with the prepared catalog")
        candidates["course_data_quality_score"] = stored_score.fillna(source_score)

    candidates["candidate_id"] = candidates.apply(_candidate_id, axis=1)
    candidates["quality_flag"] = candidates["skillType"].isna().map({
        True: "missing_skillType_check_core_source", False: ""
    })
    candidates = candidates[CANDIDATE_FIELDS].sort_values(
        ["review_priority", "candidate_source", "course_id", "conceptUri"],
        ascending=[True, True, True, True], kind="stable"
    ).reset_index(drop=True)
    assert candidates["candidate_id"].is_unique
    return candidates, {
        "exact_lexical_rows": len(exact),
        "ambiguous_candidate_rows": len(ambig),
        "tfidf_review_candidate_rows": int(unmatched["suggestion_status"].eq("candidate_review").sum()),
        "unmatched_without_candidate_rows": int(unmatched["suggestion_status"].ne("candidate_review").sum()),
        "quarantined_candidate_rows_excluded": num_quarantined,
        "duplicate_candidate_rows_merged": num_deduped,
    }


# ============================================
# 6 — Validate Human Review Decisions
# ============================================
def _validated_decisions(df: pd.DataFrame) -> pd.DataFrame:
    decisions = df.copy()
    for col in DECISION_FIELDS:
        if col not in decisions:
            raise ValueError(f"Review decisions missing column: {col}")
    for col in ("review_decision", "reviewer", "reviewed_at", "review_notes"):
        decisions[col] = decisions[col].fillna("").astype(str).str.strip()
    decisions["review_decision"] = decisions["review_decision"].replace("", "pending").str.lower()
    bad = ~decisions["review_decision"].isin(("pending", "approved", "rejected"))
    if bad.any():
        raise ValueError("Unexpected review_decision values: " + str(decisions.loc[bad, "review_decision"].unique()))
    scores = pd.to_numeric(decisions["review_confidence"], errors="coerce")
    approved = decisions["review_decision"].eq("approved")
    reviewed = decisions["review_decision"].isin(("approved", "rejected"))
    bad_evidence = reviewed & (
        decisions["reviewer"].eq("")
        | decisions["review_notes"].eq("")
        | decisions["reviewed_at"].eq("")
    )
    if bad_evidence.any():
        sample = decisions.loc[bad_evidence, "candidate_id"].head(8).tolist()
        raise ValueError("Decided rows require reviewer, reviewed_at and notes: " + str(sample))
    invalid_score = approved & (scores.isna() | ~scores.between(0.01, 1.0))
    if invalid_score.any():
        sample = decisions.loc[invalid_score, "candidate_id"].head(8).tolist()
        raise ValueError("Approved rows require review_confidence in (0,1]: " + str(sample))
    dated = pd.to_datetime(decisions.loc[reviewed, "reviewed_at"], errors="coerce", utc=True)
    if dated.isna().any():
        raise ValueError("reviewed_at must be a valid ISO datetime or date for reviewed decisions")
    decisions["review_confidence"] = scores
    return decisions


# ============================================
# 7 — Prioritize Frequent Review Groups
# ============================================
def _build_review_groups(candidates: pd.DataFrame) -> pd.DataFrame:
    grouped = candidates.groupby([
        "normalized_course_skill", "conceptUri", "esco_preferred_label", "candidate_source"
    ], dropna=False).agg(
        course_count=("course_id", "nunique"),
        candidate_count=("candidate_id", "count"),
        sample_course=("course_name", "first")
    ).reset_index()
    return grouped.sort_values(
        ["course_count", "candidate_count", "normalized_course_skill"],
        ascending=[False, False, True]
    ).reset_index(drop=True)


# ============================================
# 8 — Preserve Decisions and Publish Verified CSV
# ============================================
def run_review_pipeline(project_module_dir: str | Path) -> dict:
    """Build review queue; publish only reviewed & validated approval records.

    Run from a full Nexora project or the supplied mapping ZIP with Output/Pending_Review.
    Reviewer manually updates Output/Review_Workflow/review_decisions.csv and reruns.
    """
    module_dir = Path(project_module_dir).resolve()
    pending_dir = module_dir / "Output" / "Pending_Review"
    workflow_dir = module_dir / "Output" / "Review_Workflow"
    release_dir = module_dir / "Output" / "Approved"
    workflow_dir.mkdir(parents=True, exist_ok=True)
    candidates, input_counts = build_review_candidates(pending_dir)
    _atomic_csv(candidates, workflow_dir / "review_candidates.csv")
    _atomic_csv(_build_review_groups(candidates), workflow_dir / "review_group_summary.csv")

    decision_file = workflow_dir / "review_decisions.csv"
    old = None
    if decision_file.is_file():
        old = _read(decision_file, ["candidate_id", *DECISION_FIELDS])
        if old["candidate_id"].duplicated().any():
            raise ValueError("Duplicated candidate_id in saved review decisions")
        old = old[["candidate_id", *DECISION_FIELDS]].copy()
    decisions = candidates.copy()
    if old is None:
        for col in DECISION_FIELDS:
            decisions[col] = "pending" if col == "review_decision" else ""
    else:
        decisions = decisions.merge(old, on="candidate_id", how="left", validate="one_to_one")
        decisions["review_decision"] = decisions["review_decision"].fillna("pending")
        stale = old.loc[~old["candidate_id"].isin(candidates["candidate_id"])].copy()
        _atomic_csv(stale, workflow_dir / "stale_review_decisions.csv")
    # Check before rewriting file so an error does not destroy reviewer edits.
    decisions = _validated_decisions(decisions)
    _atomic_csv(decisions, decision_file)

    approved = decisions.loc[decisions["review_decision"].eq("approved")].copy()
    # An ambiguous course label must not be simultaneously assigned multiple
    # ESCO concepts. The user must select one for that course label.
    ambiguous_approved = approved.loc[approved["candidate_source"].eq("ambiguous_alias")]
    disputed = ambiguous_approved.groupby(["course_id", "normalized_course_skill"])["conceptUri"].nunique()
    if disputed.gt(1).any():
        raise ValueError("Conflicting approved ESCO concepts for one ambiguous course-skill label")

    approved["_source_rank"] = approved["candidate_source"].map({
        "exact_alias": 0, "ambiguous_alias": 1, "tfidf_candidate": 2
    })
    approved = approved.sort_values(
        ["review_confidence", "_source_rank", "candidate_id"],
        ascending=[False, True, True], kind="stable"
    )
    duplicate_mask = approved.duplicated(["course_id", "conceptUri"], keep="first")
    dedup_audit = approved.loc[duplicate_mask].copy().drop(columns="_source_rank")
    _atomic_csv(dedup_audit, workflow_dir / "approved_pair_dedup_audit.csv")
    approved = approved.loc[~duplicate_mask].drop(columns="_source_rank").copy()
    approved["match_score"] = approved["review_confidence"]
    # This is a reviewer-supplied confidence judgment, NOT model calibration.
    approved["match_status"] = "matched"  # legacy contract ONLY for verified pairs
    approved["human_review_status"] = "approved"
    approved["approved_for_recommendations"] = True
    # Fail closed instead of converting an unknown quality score to zero.
    approved_quality = pd.to_numeric(approved["course_data_quality_score"], errors="coerce")
    if approved_quality.isna().any() or not approved_quality.between(0, 3).all():
        raise ValueError(
            "Approved course quality missing or invalid. "
            "Make the prepared course catalog available and rerun Notebook 09."
        )
    approved["course_data_quality_score"] = approved_quality
    approved = approved[APPROVED_FIELDS]
    assert not approved.duplicated(["course_id", "conceptUri"]).any()
    assert approved["conceptUri"].notna().all()
    assert approved["match_score"].between(0.01, 1.0).all()

    release_file = release_dir / "esco_course_mapping_approved.csv"
    release_dir.mkdir(parents=True, exist_ok=True)
    if len(approved):
        _atomic_csv(approved, release_file)
    elif release_file.exists():
        # Fail closed: no stale approved mapping can be consumed if approvals vanish.
        release_file.unlink()

    metrics = {
        **input_counts,
        "unique_review_candidates": len(candidates),
        "repeated_course_esco_pairs_in_review_queue": int(candidates.duplicated(["course_id", "conceptUri"]).sum()),
        "review_groups": len(_build_review_groups(candidates)),
        "missing_skillType_candidates": int(candidates["skillType"].isna().sum()),
        "pending_review_candidates": int(decisions["review_decision"].eq("pending").sum()),
        "rejected_review_candidates": int(decisions["review_decision"].eq("rejected").sum()),
        "approved_review_candidates": int(decisions["review_decision"].eq("approved").sum()),
        "duplicate_approved_pairs_removed": len(dedup_audit),
        "published_verified_course_skill_pairs": len(approved),
        "release_status": "APPROVED_ROWS_AVAILABLE" if len(approved) else "BLOCKED_AWAITING_HUMAN_REVIEW",
    }
    report = pd.DataFrame([{"metric": k, "value": v} for k, v in metrics.items()])
    _atomic_csv(report, workflow_dir / "recommendation_readiness_report.csv")
    return {"metrics": metrics, "review_file": str(decision_file),
            "approved_file": str(release_file) if len(approved) else None}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Prepare ESCO-course review and verified-only release")
    parser.add_argument("module_dir", nargs="?", default=str(Path(__file__).parent))
    args = parser.parse_args()
    result = run_review_pipeline(args.module_dir)
    for name, value in result["metrics"].items():
        print(f"{name}: {value}")
    print("Review decisions:", result["review_file"])
    print("Approved file:", result["approved_file"] or "None until manual approval")
