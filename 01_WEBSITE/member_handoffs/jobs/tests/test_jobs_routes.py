
"""Independent route and template validation for NEXORA.

The Flask application in this file is a test harness only.
It is not a separate production website.
"""

import unittest

from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote

from flask import (
    Flask,
    render_template_string,
    session,
)

from jinja2 import StrictUndefined
from markupsafe import Markup, escape

from app.jobs.runtime import JobCareerRuntime
from app.jobs.routes import create_jobs_blueprint
from app.jobs.career_presentation import CareerPresentation
from app.jobs.career_service import CAREER_PATH
from app.jobs.services import (
    DIRECT_PATH,
    read_csv,
    verify_files,
)


PROJECT = Path(__file__).resolve().parents[1]

ROOT = PROJECT / "reference" / "corrected_source"


class PageInspector(HTMLParser):

    def __init__(self, html):

        super().__init__()

        self.selected_links = []
        self.classes = []

        self.feed(html)

    def handle_starttag(self, tag, attrs):

        attrs = dict(attrs)

        self.classes.extend(
            attrs.get("class", "").split()
        )

        if (
            tag == "a"
            and attrs.get("aria-current") == "true"
        ):
            self.selected_links.append(
                attrs.get("href")
            )


class JobsRouteTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        verify_files(
            ROOT,
            [
                f"{DIRECT_PATH}/resume_status.csv",
                f"{CAREER_PATH}/career_status.csv",
            ],
        )

        direct_status = read_csv(
            ROOT
            / DIRECT_PATH
            / "resume_status.csv"
        )

        career_status = read_csv(
            ROOT
            / CAREER_PATH
            / "career_status.csv"
        )

        direct_counts = {
            row["resume_id"]: int(
                row["recommendation_count"]
            )
            for row in direct_status.to_dict("records")
        }

        main_ids = sorted(
            row["resume_id"]
            for row in career_status.to_dict("records")
            if (
                int(row["opportunity_count"]) > 0
                and direct_counts.get(
                    row["resume_id"], 0
                ) == 5
            )
        )

        zero_ids = sorted(
            resume_id
            for resume_id, count in direct_counts.items()
            if count == 0
        )

        fewer_ids = sorted(
            resume_id
            for resume_id, count in direct_counts.items()
            if 0 < count < 5
        )

        no_career_ids = sorted(
            row["resume_id"]
            for row in career_status.to_dict("records")
            if int(row["opportunity_count"]) == 0
        )

        if not all([
            main_ids,
            zero_ids,
            fewer_ids,
            no_career_ids,
        ]):
            raise ValueError(
                "Required operational cases unavailable."
            )

        cls.runtime = JobCareerRuntime(ROOT)

        cls.presentation = CareerPresentation(ROOT)

        cls.contexts = {}

        cases = {
            "main": main_ids[0],
            "zero": zero_ids[0],
            "fewer": fewer_ids[0],
            "no_career": no_career_ids[0],
        }

        # Load stored operational results once per case.
        # No external ranking execution is required.

        for name, resume_id in cases.items():

            bundle = cls.runtime.demo(resume_id)

            direct = bundle["jobs"]

            cls.contexts[name] = {
                "resume_id": resume_id,
                "mode": direct["mode"],
                "release_status": (
                    direct["release_status"]
                ),
                "resume_processing_version": (
                    direct["resume_processing_version"]
                ),
                "bundle": bundle,
            }

        cls.app = Flask(
            __name__,
            template_folder=str(
                PROJECT / "templates"
            ),
            static_folder=str(
                PROJECT / "static"
            ),
        )

        cls.app.config.update(
            TESTING=True,
            SECRET_KEY="isolated-test-only-key",
        )

        cls.app.jinja_env.undefined = StrictUndefined

        def load_context():

            return cls.contexts.get(
                session.get("test_context_key")
            )

        def render_page(
            title,
            body,
            stylesheet_paths,
        ):

            if not isinstance(body, Markup):
                raise TypeError(
                    "Expected escaped Jinja macro output."
                )

            return render_template_string(
                """
                <!doctype html>
                <html lang="en">
                <head>
                    <meta charset="utf-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1">
                    <title>{{ title }}</title>
                    {% for path in stylesheets %}
                    <link rel="stylesheet"
                          href="{{ url_for(
                              'static',
                              filename=path
                          ) }}">
                    {% endfor %}
                </head>
                <body>
                    <main>{{ body }}</main>
                </body>
                </html>
                """,
                title=title,
                body=body,
                stylesheets=stylesheet_paths,
            )

        # These callbacks are isolated test placeholders.
        # They do not implement other team members' pages.

        blueprint = create_jobs_blueprint(
            load_context=load_context,
            career_presentation=cls.presentation,
            render_page=render_page,
            profile_url=lambda: "/__test__/profile",
            skill_gaps_url=lambda job_id: (
                "/__test__/skill-gaps/"
                + quote(job_id, safe="")
            ),
        )

        cls.app.register_blueprint(blueprint)

    def client_for(self, case):

        client = self.app.test_client()

        with client.session_transaction() as current:

            current["test_context_key"] = case

        return client

    def main_rows(self):

        return self.contexts["main"][
            "bundle"
        ]["jobs"]["direct_recommendations"]

    def test_default_recommendations(self):

        client = self.client_for("main")

        response = client.get("/jobs")

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        rows = self.main_rows()

        self.assertEqual(len(rows), 5)

        self.assertIn(
            "Your Job Recommendations",
            html,
        )

        self.assertIn("Demo Mode", html)

        inspector = PageInspector(html)

        self.assertEqual(
            inspector.classes.count("nx-job-card"),
            len(rows),
        )

        for row in rows:

            self.assertIn(
                str(escape(row["job_details"]["title"])),
                html,
            )

            self.assertIn(
                f'{row["recommendation_score"]:.4f}',
                html,
            )

        first_id = rows[0]["job_id"]

        self.assertEqual(
            inspector.selected_links,
            [f"/jobs/{first_id}"],
        )

        self.assertIn(
            "no-store",
            response.headers.get(
                "Cache-Control", ""
            ),
        )

    def test_job_selection_and_skill_gap_link(self):

        client = self.client_for("main")

        selected = self.main_rows()[1]

        job_id = selected["job_id"]

        response = client.get(f"/jobs/{job_id}")

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        inspector = PageInspector(html)

        self.assertEqual(
            inspector.selected_links,
            [f"/jobs/{job_id}"],
        )

        self.assertIn(
            str(
                escape(
                    selected["job_details"]["job_title"]
                )
            ),
            html,
        )

        self.assertIn(
            "/__test__/skill-gaps/"
            + quote(job_id, safe=""),
            html,
        )

        self.assertIn(
            "Read full job description",
            html,
        )

    def test_career_opportunities(self):

        client = self.client_for("main")

        response = client.get("/careers")

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        normalized = " ".join(html.split())

        original = self.contexts["main"][
            "bundle"
        ]["careers"]

        view = self.presentation.build(original)

        self.assertIn("Career Exploration", html)

        self.assertIn(
            str(
                escape(
                    view["primary_occupation"][
                        "occupation_title"
                    ]
                )
            ),
            html,
        )

        self.assertIn(
            "These opportunities are provided for career "
            "exploration. Candidate eligibility has not "
            "been verified.",
            normalized,
        )

        inspector = PageInspector(html)

        self.assertEqual(
            inspector.classes.count("nx-career-card"),
            len(view["career_opportunities"]),
        )

        for row in view["career_opportunities"]:

            self.assertIn(
                str(escape(row["job_id"])),
                html,
            )

            self.assertIn(
                str(
                    escape(
                        row["related_occupation_title"]
                    )
                ),
                html,
            )

            self.assertIn(
                row["relatedness_tier"],
                html,
            )

        self.assertNotIn(
            "Recommendation Score",
            html,
        )

    def test_no_career_opportunities(self):

        client = self.client_for("no_career")

        response = client.get("/careers")

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        self.assertIn(
            "No exploratory opportunities found",
            html,
        )

        inspector = PageInspector(html)

        self.assertEqual(
            inspector.classes.count("nx-career-card"),
            0,
        )

    def test_zero_direct_recommendations(self):

        client = self.client_for("zero")

        response = client.get("/jobs")

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        inspector = PageInspector(html)

        self.assertEqual(
            inspector.classes.count("nx-job-card"),
            0,
        )

        self.assertEqual(
            inspector.selected_links,
            [],
        )

    def test_fewer_than_five_recommendations(self):

        client = self.client_for("fewer")

        response = client.get("/jobs")

        self.assertEqual(response.status_code, 200)

        rows = self.contexts["fewer"][
            "bundle"
        ]["jobs"]["direct_recommendations"]

        self.assertTrue(0 < len(rows) < 5)

        inspector = PageInspector(
            response.get_data(as_text=True)
        )

        self.assertEqual(
            inspector.classes.count("nx-job-card"),
            len(rows),
        )

    def test_invalid_job_id(self):

        client = self.client_for("main")

        response = client.get(
            "/jobs/INVALID-TEST-ID"
        )

        self.assertEqual(response.status_code, 404)

    def test_missing_session_results(self):

        client = self.app.test_client()

        for path in ("/jobs", "/careers"):

            self.assertEqual(
                client.get(path).status_code,
                409,
            )

    def test_session_result_scope(self):

        first = self.client_for("main")

        second = self.client_for("zero")

        job_id = self.main_rows()[0]["job_id"]

        path = f"/jobs/{job_id}"

        self.assertEqual(
            first.get(path).status_code,
            200,
        )

        self.assertEqual(
            second.get(path).status_code,
            404,
        )

        self.assertEqual(
            first.get(path).status_code,
            200,
        )

    def test_context_mismatch_rejected(self):

        context = deepcopy(
            self.contexts["main"]
        )

        context["bundle"]["careers"][
            "resume_id"
        ] = "SYNTHETIC-MISMATCH"

        self.contexts["mismatch"] = context

        try:

            client = self.client_for("mismatch")

            with self.assertRaises(ValueError):

                client.get("/jobs")

        finally:

            self.contexts.pop("mismatch", None)

    def test_navigation_does_not_rerun_engine(self):

        client = self.client_for("main")

        selected_id = self.main_rows()[1][
            "job_id"
        ]

        with patch.object(
            JobCareerRuntime,
            "demo",
            side_effect=AssertionError(
                "Unexpected demo execution."
            ),
        ), patch.object(
            JobCareerRuntime,
            "external",
            side_effect=AssertionError(
                "Unexpected ranking execution."
            ),
        ):

            for path in (
                "/jobs",
                f"/jobs/{selected_id}",
                "/careers",
                "/jobs",
            ):

                self.assertEqual(
                    client.get(path).status_code,
                    200,
                )

    def test_stylesheets_available(self):

        client = self.client_for("main")

        paths = [
            "jobs/jobs.css",
            "jobs/recommendations.css",
            "jobs/details.css",
            "jobs/careers.css",
        ]

        for path in paths:

            response = client.get(
                f"/static/{path}"
            )

            try:

                self.assertEqual(
                    response.status_code,
                    200,
                )

                self.assertIn(
                    "text/css",
                    response.content_type,
                )

            finally:

                response.close()

    def test_template_escapes_job_data(self):

        context = deepcopy(
            self.contexts["main"]
        )

        marker = (
            "<script>alert('TEST')</script>"
        )

        row = context["bundle"]["jobs"][
            "direct_recommendations"
        ][0]

        row["job_title"] = marker

        row["job_details"]["title"] = marker
        row["job_details"]["job_title"] = marker

        self.contexts["escape_test"] = context

        try:

            client = self.client_for("escape_test")

            response = client.get("/jobs")

            self.assertEqual(
                response.status_code,
                200,
            )

            html = response.get_data(as_text=True)

            self.assertNotIn(marker, html)

            self.assertIn(
                str(escape(marker)),
                html,
            )

        finally:

            self.contexts.pop("escape_test", None)


if __name__ == "__main__":

    unittest.main(verbosity=2)
