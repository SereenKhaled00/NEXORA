"""Functional tests for the NEXORA recommendation service."""

import json
import unittest
from pathlib import Path

import pandas as pd

from app.jobs.ranking_adapter import PROFILE_FIELDS

from app.jobs.services import (
    RecommendationService,
    convert_value,
)


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class TestRecommendationService(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.service = RecommendationService(ROOT)

        cls.profiles = pd.read_csv(
            ROOT / "data/processed/resume_profiles_final_v1_2.csv",
            dtype=str,
            keep_default_na=False,
            usecols=list(PROFILE_FIELDS),
        )

        cls.status = pd.read_csv(
            ROOT / "outputs/direct_recommendations/v1_2/resume_status.csv",
            dtype=str,
            keep_default_na=False,
        )

        cls.direct = pd.read_csv(
            ROOT / "outputs/direct_recommendations/v1_2/direct_recommendations.csv",
            dtype=str,
            keep_default_na=False,
        )

    def sample_id(self, count):

        return self.status.loc[
            self.status["recommendation_count"].eq(
                str(count)
            ),
            "resume_id",
        ].iloc[0]

    def test_demo_five(self):

        rid = self.sample_id(5)

        result = self.service.demo(rid)

        self.assertEqual(result["mode"], "demo")

        rows = result["direct_recommendations"]

        expected = self.direct.loc[
            self.direct["resume_id"].eq(rid)
        ].sort_values("rank")

        self.assertEqual(
            [r["job_id"] for r in rows],
            expected["job_id"].tolist(),
        )

        self.assertEqual(
            [r["rank"] for r in rows],
            [1, 2, 3, 4, 5],
        )

        self.assertEqual(
            [r["recommendation_score"] for r in rows],
            [float(v) for v in expected["recommendation_score"]],
        )

        for row in rows:
            self.assertEqual(
                row["job_details"]["job_id"],
                row["job_id"],
            )

        json.dumps(result, allow_nan=False)

    def test_demo_zero(self):

        result = self.service.demo(
            self.sample_id(0)
        )

        self.assertEqual(
            result["direct_recommendations"], []
        )

        self.assertEqual(
            result["skill_evidence"], []
        )

        self.assertEqual(
            result["resume_status"]["recommendation_count"],
            0,
        )

        self.assertEqual(
            result["resume_status"]["status"],
            "insufficient_evidence",
        )

    def test_demo_ineligible(self):

        eligible = (
            self.profiles["usable_for_matching_final"]
            .str.lower()
            .isin(["true", "1", "yes"])
        )

        rid = self.profiles.loc[
            ~eligible, "resume_id"
        ].iloc[0]

        result = self.service.demo(rid)

        self.assertIsNone(result["resume_status"])

        self.assertEqual(
            result["direct_recommendations"], []
        )

    def test_unknown_demo_id(self):

        with self.assertRaises(KeyError):
            self.service.demo(
                "__nexora_test_unknown_id__"
            )

    def test_unknown_skill_coverage(self):

        self.assertIsNone(
            convert_value("skill_coverage", float("nan"))
        )

        self.assertIsNone(
            convert_value("skill_coverage", "")
        )

        self.assertIsNone(
            convert_value("not_evidenced_skill_count", pd.NA)
        )

        self.assertEqual(
            convert_value("skill_coverage", "0.0"),
            0.0,
        )

        self.assertFalse(
            convert_value("comparison_available", "False")
        )

    def test_external_matches_demo(self):

        rid = self.sample_id(5)

        profile = self.profiles.loc[
            self.profiles["resume_id"].eq(rid)
        ].iloc[0].to_dict()

        demo = self.service.demo(rid)

        external = self.service.external(profile)

        self.assertEqual(external["mode"], "external")

        for field in (
            "direct_recommendations",
            "skill_evidence",
            "resume_status",
        ):
            self.assertEqual(
                external[field],
                demo[field],
            )

        json.dumps(external, allow_nan=False)

    def test_invalid_external_skill_list(self):

        profile = self.profiles.iloc[0].to_dict()

        profile["esco_skill_uris"] = '{"invalid": true}'

        with self.assertRaises(ValueError):
            self.service.external(profile)


if __name__ == "__main__":
    unittest.main(verbosity=2)
