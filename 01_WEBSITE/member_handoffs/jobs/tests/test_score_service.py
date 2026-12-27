
"""Validate score breakdowns in demo and live service outputs."""

import json
import unittest
from pathlib import Path

from app.jobs.services import (
    RecommendationService,
    read_csv,
    to_records,
    DIRECT_PATH,
    PROFILE_PATH,
    CONFIG_PATH,
)

from app.jobs.ranking_adapter import PROFILE_FIELDS
from app.jobs.score_explanation import build_score_explanation


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class TestScoreService(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.service = RecommendationService(ROOT)

        cls.config = json.loads(
            (ROOT / CONFIG_PATH).read_text(
                encoding="utf-8"
            )
        )

        cls.reference = read_csv(
            ROOT / DIRECT_PATH
            / "direct_recommendations.csv"
        )

        cls.profiles = read_csv(
            ROOT / PROFILE_PATH
        )

        counts = cls.reference.groupby(
            "resume_id"
        ).size()

        cls.resume_id = counts[counts == 5].index[0]

        cls.expected = to_records(
            cls.reference.loc[
                cls.reference["resume_id"].eq(
                    cls.resume_id
                )
            ]
        )

        cls.expected.sort(
            key=lambda row: row["rank"]
        )

    def verify_breakdowns(self, rows):

        self.assertEqual(
            len(rows),
            len(self.expected),
        )

        tolerance = self.config[
            "reproducibility"
        ]["numerical_tolerance"]

        for actual, expected in zip(
            rows, self.expected
        ):

            self.assertEqual(
                actual["resume_id"],
                expected["resume_id"],
            )

            self.assertEqual(
                actual["job_id"],
                expected["job_id"],
            )

            self.assertEqual(
                actual["rank"],
                expected["rank"],
            )

            self.assertAlmostEqual(
                actual["recommendation_score"],
                expected["recommendation_score"],
                delta=tolerance,
            )

            self.assertIn(
                "score_breakdown",
                actual,
            )

            breakdown = actual["score_breakdown"]

            self.assertTrue(
                breakdown["score_verified"]
            )

            self.assertEqual(
                breakdown["final_score"],
                actual["recommendation_score"],
            )

            self.assertEqual(
                breakdown,
                build_score_explanation(
                    actual,
                    self.config,
                ),
            )

    def test_01_demo_score_breakdowns(self):

        result = self.service.demo(
            self.resume_id
        )

        self.assertEqual(result["mode"], "demo")

        self.verify_breakdowns(
            result["direct_recommendations"]
        )

        print(
            "\nDemo score breakdown integration: PASS"
        )

    def test_02_external_score_breakdowns(self):

        profile = self.profiles.loc[
            self.profiles["resume_id"].eq(
                self.resume_id
            )
        ].iloc[0].to_dict()

        profile = {
            field: profile[field]
            for field in PROFILE_FIELDS
        }

        result = self.service.external(profile)

        self.assertEqual(
            result["mode"],
            "external",
        )

        self.verify_breakdowns(
            result["direct_recommendations"]
        )

        print(
            "\nLive engine score breakdown integration: PASS"
        )

    def test_03_unknown_skill_evidence(self):

        unknown = self.reference.loc[
            self.reference["skill_coverage"].eq("")
        ]

        self.assertFalse(unknown.empty)

        sample = unknown.iloc[0]

        result = self.service.demo(
            sample["resume_id"]
        )

        row = next(
            item
            for item in result["direct_recommendations"]
            if item["job_id"] == sample["job_id"]
        )

        breakdown = row["score_breakdown"]

        self.assertIsNone(
            breakdown["skill_coverage"]
        )

        self.assertEqual(
            breakdown["skill_contribution"],
            0.0,
        )

        self.assertTrue(
            breakdown["score_verified"]
        )

        print(
            "\nUnknown skill evidence handling: PASS"
        )


if __name__ == "__main__":
    unittest.main()
