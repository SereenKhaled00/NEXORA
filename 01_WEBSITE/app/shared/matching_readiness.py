"""External Option B readiness. No Flask, storage or engine side effects."""

import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


_SKILL = re.compile(
    r"https?://data\.europa\.eu/esco/skill/"
    r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}"
)
_REQUIRED = frozenset("""
    resume_id input_mode professional_title title_source
    extracted_professional_title user_provided_title title_ready
    profile_revision accepted_esco_uris extracted_skills skills_status
    extraction_status usable_for_matching data_snapshot
""".split())


@dataclass(frozen=True)
class MatchingDecision:
    usable_for_matching_final: bool | None
    reason: str

    @property
    def can_request_jobs(self):
        return self.reason == "ready" and self.usable_for_matching_final is True


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _active(context):
    try:
        expiry = datetime.fromisoformat(context.get("expires_at"))
    except (TypeError, ValueError):
        return False
    return expiry.utcoffset() == timedelta(0) and expiry > datetime.now(UTC)


def _title_valid(p, validate_title):
    title = p["professional_title"]
    source = p["title_source"]
    extracted = p["extracted_professional_title"]
    supplied = p["user_provided_title"]
    if title is None:
        return (source is None and extracted is None and supplied is None
                and p["title_ready"] is False)
    if not _text(title) or p["title_ready"] is not True:
        return False
    if extracted is not None:
        return (source in ("latest_job", "header_title")
                and title == extracted and supplied is None)
    if source != "user_provided" or title != supplied or not callable(validate_title):
        return False
    return validate_title(title) == (title, None)


def evaluate_matching_readiness(
    profile, context, *, owner_session_id, current_revision,
    approved_snapshot, verified_manifest, processing_succeeded,
    validate_title=None
):
    """Use a freshly loaded live context and a trusted server-side profile.

    Obtain owner_session_id from the stored profile binding and current_revision
    from the active server record. Supply the approved runtime snapshot and
    verify_manifest result independently of client input. processing_succeeded
    concerns resume processing only. Pass the resume service's validate_title
    for Option B. Recheck bindings before publishing asynchronous results.
    """
    def block(reason):
        return MatchingDecision(None, reason)

    if not isinstance(context, dict) or not _active(context):
        return block("inactive_session")
    if not _text(owner_session_id) or context.get("session_id") != owner_session_id:
        return block("wrong_session")
    if not isinstance(profile, dict) or not _REQUIRED.issubset(profile):
        return block("invalid_profile")
    p = profile
    if context.get("input_mode") != "external" or p["input_mode"] != "external":
        return block("wrong_mode")
    if (not _text(p["resume_id"]) or p["resume_id"] == "ext_<generated>"
            or context.get("resume_id") != p["resume_id"]):
        return block("wrong_resume")
    if (type(current_revision) is not int or current_revision < 1
            or type(p["profile_revision"]) is not int
            or p["profile_revision"] != current_revision):
        return block("stale_revision")
    if (not _text(approved_snapshot) or context.get("data_snapshot") != approved_snapshot
            or not isinstance(verified_manifest, dict)
            or verified_manifest.get("passed") is not True
            or verified_manifest.get("data_snapshot") != approved_snapshot):
        return block("snapshot_unverified")
    if processing_succeeded is not True or context.get("processing_status") == "failed":
        return block("processing_failed")
    flag = p["usable_for_matching"]
    if type(flag) is not bool or not isinstance(p["data_snapshot"], dict):
        return block("invalid_profile")
    uris, mentions = p["accepted_esco_uris"], p["extracted_skills"]
    if (not isinstance(uris, list) or not isinstance(mentions, list)
            or any(not _text(uri) or not _SKILL.fullmatch(uri) for uri in uris)):
        return block("invalid_skills")
    expected = "extracted" if uris else (
        "no_accepted_esco" if mentions else "none_extracted"
    )
    if p["skills_status"] != expected or (flag and not uris):
        return block("inconsistent_skills")
    if not _title_valid(p, validate_title):
        return block("invalid_title")
    status = p["extraction_status"]
    if not p["extracted_professional_title"] or not uris:
        if status != "limited":
            return block("invalid_extraction")
    else:
        if status not in ("complete", "partial"):
            return block("invalid_extraction")
        sections = ("summary", "education_level", "employment_history")
        if all(key in p for key in sections):
            complete = all(p[key] for key in sections)
            if complete != (status == "complete"):
                return block("invalid_extraction")
    if not flag:
        return MatchingDecision(False, "research_ineligible" if uris else expected)
    if not p["title_ready"]:
        return MatchingDecision(True, "title_required")
    return MatchingDecision(True, "ready")
