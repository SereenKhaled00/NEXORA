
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
