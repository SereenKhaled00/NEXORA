"""Maymona's external Option B export to Layan's JobCareerRuntime.external."""

import json

from .matching_readiness import evaluate_matching_readiness


class RecommendationBlocked(ValueError):
    """A reason code only. Never include profile contents in errors."""


def build_external_job_input(
    profile, context, *, owner_session_id, current_revision,
    approved_snapshot, verified_manifest, processing_succeeded,
    validate_title=None
):
    """Use trusted server records and the resume service's validate_title.

    Pass the returned row directly to runtime.external. Keep profile, session,
    provenance and revision separately. Recheck ownership and revision before
    publishing results. Never accept a caller-supplied readiness decision.
    """
    decision = evaluate_matching_readiness(
        profile, context, owner_session_id=owner_session_id,
        current_revision=current_revision, approved_snapshot=approved_snapshot,
        verified_manifest=verified_manifest,
        processing_succeeded=processing_succeeded, validate_title=validate_title,
    )
    if not decision.can_request_jobs:
        raise RecommendationBlocked(decision.reason)

    # Reviewed external export has no structured employment or ONET data.
    # Reject richer exports until their mapping is verified.
    if (profile.get("employment_history") != []
            or any(key not in profile or profile[key] is not None for key in (
                "experience_duration", "latest_title", "primary_occupation"))
            or any(profile.get(key) not in (None, "") for key in (
                "occupation_source", "has_current_job", "latest_title_norm",
                "primary_onet_soc"))
            or profile["title_source"] == "latest_job"):
        raise RecommendationBlocked("occupation_mapping_unverified")
    if ("header_title" not in profile
            or profile["header_title"] != profile["extracted_professional_title"]):
        raise RecommendationBlocked("title_provenance_mismatch")

    uris = profile["accepted_esco_uris"]
    if len(uris) != len(set(uris)):
        raise RecommendationBlocked("duplicate_accepted_skill")

    return {
        "resume_id": profile["resume_id"],
        "professional_title": profile["professional_title"],
        "esco_skill_uris": json.dumps(uris, ensure_ascii=False),
        "usable_for_matching_final": str(decision.usable_for_matching_final),
        "occupation_source": "",
        "has_current_job": "",
        "latest_title_norm": "",
        "primary_onet_soc": "",
    }
