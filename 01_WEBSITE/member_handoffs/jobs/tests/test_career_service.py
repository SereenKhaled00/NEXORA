"""Functional validation of the career service."""

import json
import unittest
from pathlib import Path

from app.jobs.career_service import (
    CareerService,
    CAREER_PATH,
    CAREER_PROFILE_FIELDS,
    career_records,
)

from app.jobs.services import (
    RecommendationService,
    PROFILE_PATH,
    read_csv,
)


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class TestCareerService(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.recommendations = RecommendationService(ROOT)

        cls.service = CareerService(
            ROOT,
            cls.recommendations,
        )

        cls.profiles = read_csv(
            ROOT / PROFILE_PATH,
            usecols=list(CAREER_PROFILE_FIELDS),
        )

        cls.status = read_csv(
            ROOT / CAREER_PATH / "career_status.csv"
        )

        cls.expected = read_csv(
            ROOT / CAREER_PATH / "career_opportunities.csv"
        )

    def sample_id(self, count):

        return self.status.loc[
            self.status["opportunity_count"].eq(str(count)),
            "resume_id",
        ].iloc[0]

    def profile(self, resume_id):

        return self.profiles.loc[
            self.profiles["resume_id"].eq(resume_id)
        ].iloc[0].to_dict()

    def test_demo_exact_reference(self):

        rid = self.sample_id(5)

        result = self.service.demo(rid)

        expected = career_records(
            self.expected.loc[
                self.expected["resume_id"].eq(rid)
            ]
        )

        expected.sort(
            key=lambda row: row["rank"]
        )

        actual = [
            {
                k: v
                for k, v in row.items()
                if k != "job_details"
            }
            for row in result["career_opportunities"]
        ]

        self.assertEqual(actual, expected)

        expected_status = career_records(
            self.status.loc[
                self.status["resume_id"].eq(rid)
            ]
        )[0]

        self.assertEqual(
            result["career_status"],
            expected_status,
        )

        self.assertEqual(
            result["career_state"],
            "opportunities_available",
        )

        for row in result["career_opportunities"]:

            self.assertEqual(
                row["job_id"],
                row["job_details"]["job_id"],
            )

            self.assertIs(
                row["eligibility_verified"],
                False,
            )

        json.dumps(result, allow_nan=False)

    def test_no_direct_overlap(self):

        rid = self.sample_id(5)

        direct = self.recommendations.demo(rid)

        career = self.service.demo(rid)

        direct_ids = {
            r["job_id"]
            for r in direct["direct_recommendations"]
        }

        career_ids = {
            r["job_id"]
            for r in career["career_opportunities"]
        }

        self.assertFalse(
            direct_ids.intersection(career_ids)
        )

    def test_eligible_without_opportunities(self):

        result = self.service.demo(
            self.sample_id(0)
        )

        self.assertEqual(
            result["career_opportunities"], []
        )

        self.assertEqual(
            result["career_status"]["opportunity_count"],
            0,
        )

        self.assertEqual(
            result["career_state"],
            "no_opportunities_found",
        )

    def test_ineligible_profile(self):

        rid = self.profiles.loc[
            ~self.profiles["resume_id"].isin(
                self.status["resume_id"]
            ),
            "resume_id",
        ].iloc[0]

        result = self.service.demo(rid)

        self.assertIsNone(
            result["career_status"]
        )

        self.assertEqual(
            result["career_opportunities"], []
        )

        self.assertEqual(
            result["career_state"],
            "not_eligible_under_career_policy",
        )

    def test_unknown_demo_id(self):

        with self.assertRaises(KeyError):

            self.service.demo(
                "__nexora_unknown_career_test__"
            )

    def test_external_matches_reference(self):

        for count in (5, 0):

            with self.subTest(count=count):

                rid = self.sample_id(count)

                demo = self.service.demo(rid)

                external = self.service.external(
                    self.profile(rid)
                )

                self.assertEqual(
                    external["mode"],
                    "external",
                )

                for field in (
                    "career_opportunities",
                    "career_status",
                    "career_state",
                    "eligibility_verified",
                ):

                    self.assertEqual(
                        external[field],
                        demo[field],
                    )

                json.dumps(
                    external,
                    allow_nan=False,
                )

    def test_external_without_direct_pairs(self):

        # Controlled test profile, not a new real CV.
        profile = self.profile(
            self.sample_id(5)
        )

        profile.update(
            resume_id="__nexora_empty_direct_test__",
            professional_title="",
            latest_title_norm="",
        )

        direct = self.recommendations.external(profile)

        self.assertEqual(
            direct["direct_recommendations"], []
        )

        result = self.service.external(profile)

        rows = result["career_opportunities"]

        self.assertGreater(len(rows), 0)
        self.assertLessEqual(len(rows), 5)

        self.assertIs(
            result["eligibility_verified"],
            False,
        )

    def test_external_no_current_job(self):

        profile = self.profile(
            self.sample_id(5)
        )

        profile["has_current_job"] = "false"

        result = self.service.external(profile)

        self.assertEqual(
            result["career_opportunities"], []
        )

        self.assertEqual(
            result["career_state"],
            "not_eligible_under_career_policy",
        )

    def test_missing_occupation_field(self):

        profile = self.profile(
            self.sample_id(5)
        )

        del profile["primary_onet_soc"]

        with self.assertRaises(ValueError):

            self.service.external(profile)


if __name__ == "__main__":
    unittest.main(verbosity=2)
