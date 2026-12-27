"""Combined job and career integration tests."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from app.jobs.runtime import JobCareerRuntime

from app.jobs.services import (
    PROFILE_PATH,
    read_csv,
)

from app.jobs.career_service import (
    CAREER_PATH,
    CAREER_PROFILE_FIELDS,
)


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class TestJobCareerIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.runtime = JobCareerRuntime(ROOT)

        status = read_csv(
            ROOT / CAREER_PATH / "career_status.csv"
        )

        cls.rid = status.loc[
            status["opportunity_count"].eq("5"),
            "resume_id",
        ].iloc[0]

        profiles = read_csv(
            ROOT / PROFILE_PATH,
            usecols=list(CAREER_PROFILE_FIELDS),
        )

        cls.profile = profiles.loc[
            profiles["resume_id"].eq(cls.rid)
        ].iloc[0].to_dict()

        cls.new_id = "__nexora_combined_test__"

        if cls.new_id in set(profiles["resume_id"]):
            raise AssertionError(
                "Test ID already exists."
            )

    def check_bundle(self, result, mode, resume_id):

        self.assertEqual(
            set(result),
            {"jobs", "careers"},
        )

        jobs = result["jobs"]
        careers = result["careers"]

        for item in (jobs, careers):

            self.assertEqual(
                item["resume_id"],
                resume_id,
            )

            self.assertEqual(
                item["mode"],
                mode,
            )

        for field in (
            "release_status",
            "resume_processing_version",
        ):

            self.assertEqual(
                jobs[field],
                careers[field],
            )

        direct_ids = {
            row["job_id"]
            for row in jobs["direct_recommendations"]
        }

        career_ids = {
            row["job_id"]
            for row in careers["career_opportunities"]
        }

        self.assertFalse(
            direct_ids.intersection(career_ids)
        )

        self.assertIs(
            careers["eligibility_verified"],
            False,
        )

        json.dumps(result, allow_nan=False)

    def test_combined_demo(self):

        result = self.runtime.demo(self.rid)

        self.check_bundle(
            result,
            "demo",
            self.rid,
        )

        self.assertEqual(
            result["jobs"],
            self.runtime.recommendations.demo(self.rid),
        )

        self.assertEqual(
            result["careers"],
            self.runtime.careers.demo(self.rid),
        )

    def test_external_ranked_once(self):

        profile = dict(
            self.profile,
            resume_id=self.new_id,
        )

        service = self.runtime.recommendations

        with patch.object(
            service,
            "external",
            wraps=service.external,
        ) as call:

            result = self.runtime.external(profile)

            call.assert_called_once_with(profile)

        self.check_bundle(
            result,
            "external",
            self.new_id,
        )

        expected = self.runtime.demo(self.rid)

        for group, key in (
            ("jobs", "direct_recommendations"),
            ("careers", "career_opportunities"),
        ):

            actual_rows = result[group][key]
            expected_rows = expected[group][key]

            for field in ("job_id", "rank"):

                self.assertEqual(
                    [r[field] for r in actual_rows],
                    [r[field] for r in expected_rows],
                )

        self.assertEqual(
            len(result["careers"]["career_opportunities"]),
            5,
        )

    def test_external_empty_direct(self):

        profile = dict(
            self.profile,
            resume_id=self.new_id,
            professional_title="",
            latest_title_norm="",
        )

        result = self.runtime.external(profile)

        self.check_bundle(
            result,
            "external",
            self.new_id,
        )

        self.assertEqual(
            result["jobs"]["direct_recommendations"],
            [],
        )

        self.assertGreater(
            len(result["careers"]["career_opportunities"]),
            0,
        )

    def test_ineligible_external(self):

        profile = dict(
            self.profile,
            resume_id=self.new_id,
            usable_for_matching_final="false",
        )

        result = self.runtime.external(profile)

        self.check_bundle(
            result,
            "external",
            self.new_id,
        )

        self.assertEqual(
            result["jobs"]["direct_recommendations"],
            [],
        )

        self.assertIsNone(
            result["jobs"]["resume_status"]
        )

        self.assertEqual(
            result["careers"]["career_opportunities"],
            [],
        )

    def test_missing_career_field(self):

        profile = dict(self.profile)

        del profile["primary_onet_soc"]

        service = self.runtime.recommendations

        with patch.object(
            service,
            "external",
            wraps=service.external,
        ) as call:

            with self.assertRaises(ValueError):

                self.runtime.external(profile)

            call.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
