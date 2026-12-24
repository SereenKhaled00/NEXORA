"""NEXORA jobs and career exploration Blueprint."""

from collections.abc import Mapping

from .job_presentation import (
    source_values,
    recommendation_empty_reason,
)

from flask import (
    Blueprint,
    abort,
    current_app,
    url_for,
)


def create_jobs_blueprint(
    *,
    load_context,
    career_presentation,
    render_page,
    profile_url=None,
    skill_gaps_url=None,
):
    """Create routes for already computed session results.

    Integration callbacks must be supplied by the shared
    application. These routes never execute the ranking engine.

    load_context():
        Return authorized server-side results for the current
        session, or None when results are unavailable.

    render_page(title, body, stylesheet_paths):
        Render the supplied template macro output using
        the shared application layout.

    profile_url():
        Return the current candidate profile URL.

    skill_gaps_url(job_id):
        Return the skill-gap URL for the supplied job ID.
    """

    bp = Blueprint("jobs", __name__)

    bp.add_app_template_filter(
        source_values,
        "nx_job_source_values",
    )

    bp.add_app_template_filter(
        recommendation_empty_reason,
        "nx_job_empty_reason",
    )

    def get_context():

        context = load_context()

        if context is None:
            abort(409)

        if not isinstance(context, Mapping):
            raise ValueError("Invalid results context.")

        required = {
            "resume_id",
            "mode",
            "resume_processing_version",
            "release_status",
            "bundle",
        }

        if not required.issubset(context):
            raise ValueError(
                "Incomplete results context."
            )

        resume_id = context["resume_id"]
        mode = context["mode"]

        if (
            not isinstance(resume_id, str)
            or not resume_id.strip()
        ):
            raise ValueError(
                "Invalid context resume ID."
            )

        if mode not in {"demo", "external"}:
            raise ValueError(
                "Invalid context analysis mode."
            )

        bundle = context["bundle"]

        if not isinstance(bundle, Mapping):
            raise ValueError(
                "Invalid recommendation bundle."
            )

        for name in ("jobs", "careers"):

            result = bundle.get(name)

            if not isinstance(result, Mapping):
                raise ValueError(
                    "Incomplete recommendation bundle."
                )

            for field in (
                "resume_id",
                "mode",
                "resume_processing_version",
                "release_status",
            ):

                if result.get(field) != context[field]:
                    raise ValueError(
                        "Session result context mismatch."
                    )

        direct_rows = bundle["jobs"][
            "direct_recommendations"
        ]

        career_rows = bundle["careers"][
            "career_opportunities"
        ]

        for row in [*direct_rows, *career_rows]:

            if row["resume_id"] != resume_id:
                raise ValueError(
                    "Result ownership mismatch."
                )

            job_id = row["job_id"]

            if (
                not isinstance(job_id, str)
                or not job_id.strip()
            ):
                raise ValueError(
                    "Invalid result job ID."
                )

        direct_ids = [
            row["job_id"] for row in direct_rows
        ]

        career_ids = [
            row["job_id"] for row in career_rows
        ]

        if len(direct_ids) != len(set(direct_ids)):
            raise ValueError(
                "Duplicate direct recommendations."
            )

        if len(career_ids) != len(set(career_ids)):
            raise ValueError(
                "Duplicate career opportunities."
            )

        if set(direct_ids).intersection(career_ids):
            raise ValueError(
                "Direct and career overlap."
            )

        return context

    def get_profile_url():

        if profile_url is None:
            return None

        return profile_url()

    def render_jobs(selected_job_id=None):

        context = get_context()

        result = context["bundle"]["jobs"]

        rows = result["direct_recommendations"]

        valid_ids = {
            row["job_id"] for row in rows
        }

        if (
            selected_job_id is not None
            and selected_job_id not in valid_ids
        ):
            abort(404)

        details_urls = {
            row["job_id"]: url_for(
                ".job_details",
                job_id=row["job_id"],
            )
            for row in rows
        }

        skill_gaps_urls = {}

        if skill_gaps_url is not None:

            skill_gaps_urls = {
                row["job_id"]: skill_gaps_url(
                    row["job_id"]
                )
                for row in rows
            }

        template = current_app.jinja_env.get_template(
            "jobs/recommendations.html"
        )

        module = template.make_module()

        body = module.render_recommendations(
            result,
            details_urls=details_urls,
            skill_gaps_urls=skill_gaps_urls,
            profile_url=get_profile_url(),
            careers_url=url_for(".careers"),
            selected_job_id=selected_job_id,
        )

        return render_page(
            "Your Job Recommendations",
            body,
            (
                "jobs/jobs.css",
                "jobs/recommendations.css",
                "jobs/details.css",
            ),
        )

    @bp.get("/jobs")
    def recommendations():

        return render_jobs()

    @bp.get("/jobs/<job_id>")
    def job_details(job_id):

        return render_jobs(
            selected_job_id=job_id
        )

    @bp.get("/careers")
    def careers():

        context = get_context()

        original = context["bundle"]["careers"]

        result = career_presentation.build(
            original,
            accepted_primary_code=context.get(
                "accepted_primary_code"
            ),
        )

        template = current_app.jinja_env.get_template(
            "jobs/careers.html"
        )

        module = template.make_module()

        body = module.render_careers(
            result,
            jobs_url=url_for(".recommendations"),
            profile_url=get_profile_url(),
        )

        return render_page(
            "Career Exploration",
            body,
            ("jobs/careers.css",),
        )

    @bp.after_request
    def prevent_result_caching(response):

        response.headers["Cache-Control"] = (
            "private, no-store"
        )

        return response

    return bp

# Platform bindings. The original factory above remains independent.
from flask import flash, redirect, render_template
from functools import lru_cache
from .runtime import JobCareerRuntime, resolve_reference_root
from .career_presentation import CareerPresentation
from app.shared.workspace_manager import load_jobs_context, active_workspace
from app.shared.workspace_store import WorkspaceError
from app.shared.recommendation_adapter import build_external_job_input, RecommendationBlocked


def _root():
    return resolve_reference_root(current_app.config.get("NEXORA_REFERENCE_ROOT"))


@lru_cache(maxsize=1)
def _runtime(root):
    return JobCareerRuntime(root)


@lru_cache(maxsize=1)
def _presentation(root):
    return CareerPresentation(root)


class _CareerView:
    def build(self, *args, **kwargs):
        return _presentation(_root()).build(*args, **kwargs)


def _render(title, body, stylesheet_paths):
    return render_template("jobs/platform.html", title=title, body=body,
                           styles=stylesheet_paths)


def _profile_url():
    return url_for("resume.profile")


jobs_bp = create_jobs_blueprint(
    load_context=load_jobs_context, career_presentation=_CareerView(),
    render_page=_render, profile_url=_profile_url,
    skill_gaps_url=lambda job_id: url_for("skills_learning.skill_gaps", job_id=job_id)
)


@jobs_bp.before_request
def _require_results():
    try:
        store, sid = active_workspace()
        binding, _ = store.read(sid)
        if "bundle" not in store.results(sid, binding):
            flash("Select Find Job Matches on your profile first.", "info")
            return redirect(_profile_url(), code=303)
    except WorkspaceError:
        return redirect(url_for("resume.upload"), code=303)


def run_matching(binding, profile, verified):
    from app.resume.services import validate_title
    store, sid = active_workspace()
    if "bundle" in store.results(sid, binding):
        return
    context = current_app.extensions["session_store"].get(sid)
    if not context or not verified or verified.get("passed") is not True or (
            verified.get("data_snapshot") != binding.data_snapshot):
        raise WorkspaceError("profile_unavailable")
    if binding.input_mode == "demo":
        bundle = _runtime(_root()).demo(binding.resume_id)
    elif binding.input_mode == "external":
        row = build_external_job_input(
            profile, context, owner_session_id=binding.session_id,
            current_revision=binding.profile_revision,
            approved_snapshot=verified["data_snapshot"], verified_manifest=verified,
            processing_succeeded=context["processing_status"] in ("completed", "partial"),
            validate_title=validate_title)
        bundle = _runtime(_root()).external(row)
    else:
        raise RecommendationBlocked("wrong_mode")
    try:
        store.publish(sid, binding, bundle)
    except WorkspaceError as exc:
        if str(exc) != "already_published" or "bundle" not in store.results(sid, binding):
            raise
