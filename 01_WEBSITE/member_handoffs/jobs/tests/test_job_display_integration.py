
"""Validate presentation helpers in rendered job pages."""

import re

from copy import deepcopy

from markupsafe import escape

import test_jobs_routes as routes_tests

from app.jobs.job_presentation import source_values
from app.jobs.services import DIRECT_PATH, read_csv


class JobDisplayIntegrationTests(
    routes_tests.JobsRouteTests
):

    @staticmethod
    def get_section(html, heading):

        pattern = (
            r"<h3>"
            + re.escape(heading)
            + r"</h3>(.*?)</section>"
        )

        match = re.search(
            pattern,
            html,
            re.DOTALL,
        )

        if match is None:

            raise AssertionError(
                f"Missing section: {heading}"
            )

        return match.group(1)

    def test_recorded_zero_reason(self):

        client = self.client_for("zero")

        response = client.get("/jobs")

        self.assertEqual(
            response.status_code,
            200,
        )

        normalized = " ".join(
            response.get_data(
                as_text=True
            ).split()
        )

        self.assertIn(
            "The system did not obtain sufficient "
            "professional title evidence for job retrieval",
            normalized,
        )

    def test_actual_source_metadata(self):

        client = self.client_for("main")

        response = client.get("/jobs")

        self.assertEqual(
            response.status_code,
            200,
        )

        html = response.get_data(
            as_text=True
        )

        job = self.main_rows()[0]["job_details"]

        cases = (
            (
                "Original Dataset Metadata (required_skills)",
                job["required_skills"],
            ),
            (
                "Industry",
                job["industries"],
            ),
        )

        for heading, raw in cases:

            with self.subTest(heading=heading):

                section = self.get_section(
                    html,
                    heading,
                )

                values = source_values(raw)

                expected = (
                    str(escape(", ".join(values)))
                    if values
                    else "Not available"
                )

                self.assertIn(
                    " ".join(expected.split()),
                    " ".join(section.split()),
                )

    def test_metadata_escaping_and_empty_values(self):

        context = deepcopy(
            self.contexts["main"]
        )

        job = context["bundle"]["jobs"][
            "direct_recommendations"
        ][0]["job_details"]

        marker = "<script>TEST</script>"

        job["required_skills"] = repr(
            [marker, "Sales"]
        )

        job["industries"] = "[]"

        self.contexts[
            "metadata_display_test"
        ] = context

        try:

            client = self.client_for(
                "metadata_display_test"
            )

            response = client.get("/jobs")

            self.assertEqual(
                response.status_code,
                200,
            )

            html = response.get_data(
                as_text=True
            )

            skills = self.get_section(
                html,
                "Original Dataset Metadata (required_skills)",
            )

            industries = self.get_section(
                html,
                "Industry",
            )

            self.assertNotIn(
                marker,
                skills,
            )

            self.assertIn(
                str(escape(marker)),
                skills,
            )

            self.assertIn(
                "Not available",
                industries,
            )

        finally:

            self.contexts.pop(
                "metadata_display_test",
                None,
            )

    def test_actual_unknown_skill_evidence(self):

        data = read_csv(
            routes_tests.ROOT
            / DIRECT_PATH
            / "direct_recommendations.csv"
        )

        unknown = data.loc[
            data["skill_evidence_status"].eq(
                "unknown"
            )
        ]

        self.assertEqual(
            len(unknown),
            365,
        )

        sample = unknown.iloc[0]

        resume_id = sample["resume_id"]
        job_id = sample["job_id"]

        bundle = self.runtime.demo(
            resume_id
        )

        direct = bundle["jobs"]

        self.contexts["unknown_skill_test"] = {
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

        try:

            client = self.client_for(
                "unknown_skill_test"
            )

            response = client.get(
                f"/jobs/{job_id}"
            )

            self.assertEqual(
                response.status_code,
                200,
            )

            html = response.get_data(
                as_text=True
            )

            for label in (
                "Skill Coverage",
                "Matched Skill Count",
                "Job Skill Count",
            ):

                pattern = (
                    r"<span>\s*"
                    + re.escape(label)
                    + r"\s*</span>\s*"
                    + r"<strong>\s*Not available"
                    + r"\s*</strong>"
                )

                self.assertRegex(
                    html,
                    pattern,
                )

        finally:

            self.contexts.pop(
                "unknown_skill_test",
                None,
            )
