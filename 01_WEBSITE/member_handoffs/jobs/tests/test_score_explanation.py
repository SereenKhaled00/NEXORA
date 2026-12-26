"""Validate NEXORA score explanations against reference results."""

import copy
import json
import unittest
from pathlib import Path

from app.jobs.score_explanation import build_score_explanation
from app.jobs.services import (
    read_csv,
    to_records,
    verify_files,
    CONFIG_PATH,
    DIRECT_PATH,
)


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)

DIRECT_FILE = (
    f"{DIRECT_PATH}/direct_recommendations.csv"
)


class TestScoreExplanation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        verify_files(
            ROOT,
            [CONFIG_PATH, DIRECT_FILE],
        )

        cls.config = json.loads(
            (ROOT / CONFIG_PATH).read_text(
                encoding="utf-8"
            )
        )

        cls.recommendation = {
            "recommendation_score": 0.62,
            "title_similarity": 0.80,
            "smoothed_skill_signal": 0.20,
            "matched_skill_count": 2,
            "job_skill_count": 7,
            "skill_coverage": 2 / 7,
        }

    def test_01_title_contribution(self):
        result = build_score_explanation(
            self.recommendation,
            self.config,
        )

        self.assertAlmostEqual(
            result["title_contribution"],
            0.56,
        )

    def test_02_skill_contribution(self):
        result = build_score_explanation(
            self.recommendation,
            self.config,
        )

        self.assertAlmostEqual(
            result["skill_contribution"],
            0.06,
        )

    def test_03_final_score(self):
        result = build_score_explanation(
            self.recommendation,
            self.config,
        )

        self.assertAlmostEqual(
            result["explained_score"],
            0.62,
        )

        self.assertTrue(result["score_verified"])

    def test_04_unknown_skill_evidence(self):
        row = {
            **self.recommendation,
            "recommendation_score": 0.56,
            "smoothed_skill_signal": 0.0,
            "skill_coverage": None,
            "matched_skill_count": None,
            "job_skill_count": None,
        }

        result = build_score_explanation(
            row,
            self.config,
        )

        self.assertIsNone(result["skill_coverage"])
        self.assertEqual(
            result["skill_contribution"],
            0.0,
        )

    def test_05_invalid_score(self):
        row = {
            **self.recommendation,
            "recommendation_score": 0.90,
        }

        with self.assertRaises(ValueError):
            build_score_explanation(
                row,
                self.config,
            )

    def test_06_invalid_weights(self):
        config = copy.deepcopy(self.config)

        config["ranking"]["title_weight"] = 0.90

        with self.assertRaises(ValueError):
            build_score_explanation(
                self.recommendation,
                config,
            )

    def test_07_input_unchanged(self):
        original = copy.deepcopy(
            self.recommendation
        )

        config_before = copy.deepcopy(self.config)

        build_score_explanation(
            self.recommendation,
            self.config,
        )

        self.assertEqual(
            original,
            self.recommendation,
        )

        self.assertEqual(
            config_before,
            self.config,
        )

    def test_08_all_reference_recommendations(self):
        records = to_records(
            read_csv(ROOT / DIRECT_FILE)
        )

        self.assertEqual(len(records), 12355)

        tolerance = self.config[
            "reproducibility"
        ]["numerical_tolerance"]

        max_difference = 0.0

        for row in records:
            original = copy.deepcopy(row)

            result = build_score_explanation(
                row,
                self.config,
            )

            self.assertTrue(
                result["score_verified"]
            )

            self.assertLessEqual(
                result["absolute_difference"],
                tolerance,
            )

            self.assertEqual(
                result["final_score"],
                row["recommendation_score"],
            )

            self.assertEqual(row, original)

            max_difference = max(
                max_difference,
                result["absolute_difference"],
            )

        verify_files(
            ROOT,
            [CONFIG_PATH, DIRECT_FILE],
        )

        print(
            "\nReference recommendations verified:",
            len(records),
        )

        print(
            "Maximum absolute score difference:",
            max_difference,
        )

        print("Reference source integrity: PASS")


if __name__ == "__main__":
    unittest.main()