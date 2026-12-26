
"""NEXORA job details and recommendation explanations.

Enrich presentation data without modifying the original
research sources, recommendation scores, or rankings.
"""


ACCEPTED_ONET_STATUSES = {
    "accepted_exact",
    "accepted_manual",
}


def optional_text(value):
    """Preserve unavailable metadata as None."""

    if value is None:
        return None

    text = str(value).strip()

    return text if text else None


def build_job_details(job, description):
    """Prepare verified job metadata for presentation."""

    job_id = job.get("job_id")

    if (
        not isinstance(job_id, str)
        or not job_id.strip()
    ):
        raise ValueError("Invalid job identifier.")

    if (
        not isinstance(description, str)
        or not description.strip()
    ):
        raise ValueError(
            "Verified job description is required."
        )

    mapping_status = optional_text(
        job.get("gp2_mapping_status")
    )

    onet_code = optional_text(
        job.get("gp2_final_onet_soc_code")
    )

    occupation_title = optional_text(
        job.get("gp2_final_occupation_title")
    )

    accepted_mapping = None

    if mapping_status in ACCEPTED_ONET_STATUSES:

        if not onet_code or not occupation_title:
            raise ValueError(
                "Incomplete accepted ONET mapping."
            )

        accepted_mapping = {
            "onet_code": onet_code,
            "occupation_title": occupation_title,
            "mapping_status": mapping_status,
        }

    return {
        "job_id": job_id,

        "job_title": optional_text(
            job.get("title")
        ),

        "company_name": optional_text(
            job.get("company_name")
        ),

        "location": optional_text(
            job.get("location")
        ),

        "job_description": description,

        "required_skills": optional_text(
            job.get("required_skills")
        ),

        "required_skills_label": (
            "Skills Listed in the Original Posting"
        ),

        "required_skills_notice": (
            "Source job skill information is displayed "
            "for reference and is not equivalent to "
            "validated ESCO skill evidence."
        ),

        "industries": optional_text(
            job.get("industries")
        ),

        "experience_level": optional_text(
            job.get("formatted_experience_level")
        ),

        "employment_type": None,

        "original_posting_url": None,

        "accepted_occupational_mapping": (
            accepted_mapping
        ),

        "onet_mapping_status": mapping_status,

        "esco_mapping_status": optional_text(
            job.get("esco_mapping_status")
        ),

        "posting_status_verified": False,

        "posting_notice": (
            "This posting originates from a historical "
            "dataset. Current vacancy availability "
            "has not been verified."
        ),
    }


def build_recommendation_explanation(recommendation):
    """Explain the original retrieval and ranking evidence."""

    breakdown = recommendation["score_breakdown"]

    if breakdown["score_verified"] is not True:
        raise ValueError(
            "Unverified recommendation score."
        )

    if (
        breakdown["final_score"]
        != recommendation["recommendation_score"]
    ):
        raise ValueError(
            "Recommendation score mismatch."
        )

    coverage = breakdown["skill_coverage"]

    if coverage is None:

        skill_message = (
            "Skill coverage is unavailable because "
            "comparable skill evidence is unavailable. "
            "This does not establish that the candidate "
            "lacks the required skills."
        )

    else:

        skill_message = (
            "Skill coverage represents the proportion "
            "of job skill evidence matched by the "
            "available candidate skill evidence."
        )

    return {
        "summary": (
            "This job was retrieved using professional "
            "title evidence and ranked using the "
            "configured title similarity and ESCO "
            "skill alignment components."
        ),

        "query_used": optional_text(
            recommendation.get("query_used")
        ),

        "query_source": optional_text(
            recommendation.get("query_source")
        ),

        "rank": recommendation["rank"],

        "recommendation_score": (
            breakdown["final_score"]
        ),

        "title_similarity": (
            breakdown["title_similarity"]
        ),

        "esco_alignment": (
            breakdown["esco_alignment"]
        ),

        "title_contribution": (
            breakdown["title_contribution"]
        ),

        "skill_contribution": (
            breakdown["skill_contribution"]
        ),

        "skill_coverage": coverage,

        "skill_coverage_available": (
            coverage is not None
        ),

        "skill_evidence_status": (
            breakdown["skill_evidence_status"]
        ),

        "matched_skill_count": (
            breakdown["matched_skill_count"]
        ),

        "job_skill_count": (
            breakdown["job_skill_count"]
        ),

        "skill_evidence_explanation": skill_message,

        "occupational_mapping_notice": (
            "Occupational mapping is separate from "
            "the recommendation score and does not "
            "establish candidate eligibility."
        ),

        "score_disclaimer": breakdown["disclaimer"],
    }
