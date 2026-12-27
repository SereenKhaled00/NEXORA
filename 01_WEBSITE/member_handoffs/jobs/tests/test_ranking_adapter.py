"""Functional validation against the corrected research outputs."""

import io
import unittest
from pathlib import Path

import pandas as pd

from app.jobs.ranking_adapter import (
    RankingAdapter,
    PROFILE_FIELDS,
)


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference" / "corrected_source"
OUTPUTS = REFERENCE / "outputs/direct_recommendations/v1_2"


def read_csv(path, **kwargs):
    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        **kwargs,
    )


class TestRankingAdapter(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.profiles = read_csv(
            REFERENCE / "data/processed/resume_profiles_final_v1_2.csv",
            usecols=list(PROFILE_FIELDS),
        )

        cls.expected = {
            name: read_csv(OUTPUTS / f"{name}.csv")
            for name in (
                "direct_recommendations",
                "skill_evidence",
                "resume_status",
            )
        }

        cls.adapter = RankingAdapter(REFERENCE)

    def validate_count(self, count):

        status = self.expected["resume_status"]

        candidates = status.loc[
            status["recommendation_count"].eq(str(count))
        ]

        self.assertFalse(candidates.empty)

        resume_id = candidates.iloc[0]["resume_id"]

        profile = self.profiles.loc[
            self.profiles["resume_id"].eq(resume_id)
        ]

        self.assertEqual(len(profile), 1)

        results = self.adapter.recommend(
            profile.iloc[0].to_dict()
        )

        self.assertEqual(
            len(results["direct_recommendations"]),
            count,
        )

        for name, actual in results.items():

            expected = self.expected[name]

            expected = expected.loc[
                expected["resume_id"].eq(resume_id)
            ].reset_index(drop=True)

            actual = read_csv(
                io.StringIO(actual.to_csv(index=False))
            )

            pd.testing.assert_frame_equal(
                actual,
                expected,
                check_exact=True,
            )

    def test_five_recommendations(self):
        self.validate_count(5)

    def test_two_recommendations(self):
        self.validate_count(2)

    def test_three_recommendations(self):
        self.validate_count(3)

    def test_zero_recommendations(self):
        self.validate_count(0)

    def test_ineligible_profile(self):

        eligible = (
            self.profiles["usable_for_matching_final"]
            .str.lower()
            .isin(["true", "1", "yes"])
        )

        candidates = self.profiles.loc[~eligible]

        self.assertFalse(candidates.empty)

        profile = candidates.iloc[0].to_dict()

        results = self.adapter.recommend(profile)

        for name, actual in results.items():

            self.assertTrue(actual.empty)

            self.assertEqual(
                list(actual.columns),
                list(self.expected[name].columns),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
