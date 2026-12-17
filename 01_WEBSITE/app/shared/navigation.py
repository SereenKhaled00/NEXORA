from flask import request, url_for


WORKSPACE_ITEMS = (
    ("Upload Resume", "upload", "resume.upload"),
    ("Profile", "profile", "resume.profile"),
    ("Job Matches", "jobs", "jobs.recommendations"),
    ("Skill Gaps", "skills", "skills_learning.skill_gaps"),
    ("Learning", "learning", "skills_learning.learning"),
    ("Career Paths", "careers", "jobs.careers"),
)


def build_workspace_navigation(
    context=None,
    active_endpoint=None
):
    if active_endpoint is None:
        active_endpoint = request.endpoint

    has_resume = (
        context is not None
        and bool(context.get("resume_id"))
        and context.get("input_mode") in ("demo", "external")
    )

    navigation = []

    for label, icon, endpoint in WORKSPACE_ITEMS:

        enabled = (
            endpoint == "resume.upload"
            or has_resume
        )

        navigation.append({
            "label": label,
            "icon": icon,
            "endpoint": endpoint,
            "url": url_for(endpoint) if enabled else None,
            "enabled": enabled,
            "active": endpoint == active_endpoint
        })

    return navigation