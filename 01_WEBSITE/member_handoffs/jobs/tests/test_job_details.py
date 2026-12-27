
"""Tests for NEXORA job details and explanations."""

import os
import unittest
from copy import deepcopy
from pathlib import Path

from app.jobs.job_details import (
    build_job_details,
    build_recommendation_explanation,
)

from app.jobs.services import RecommendationService


REFERENCE_ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class TestJobDetails(unittest.TestCase):

    def setUp(self):

        self.job = {
            "job_id": "123456789",
            "title": "Data Analyst",
            "company_name": "Example Company",
            "location": "Example Location",
            "required_skills": "Python, SQL",
            "industries": "Technology",
            "formatted_experience_level": "",
            "gp2_mapping_status": "accepted_exact",
            "gp2_final_onet_soc_code": "15-2051.00",
            "gp2_final_occupation_title": (
                "Data Scientists"
            ),
            "esco_mapping_status": "mapped",
        }

        self.description = (
            "Original description.\n"
            "Responsibilities and requirements."
        )

        self.recommendation = {
            "rank": 1,
            "recommendation_score": 0.65,
            "query_used": "data analyst",
            "query_source": "professional_title",
            "score_breakdown": {
                "score_verified": True,
                "final_score": 0.65,
                "title_similarity": 0.8,
                "esco_alignment": 0.3,
                "title_contribution": 0.56,
                "skill_contribution": 0.09,
                "skill_coverage": 0.5,
                "matched_skill_count": 3,
                "job_skill_count": 6,
                "skill_evidence_status": "available",
                "disclaimer": (
                    "The recommendation score represents "
                    "ranking relevance, not hiring probability."
                ),
            },
        }

    def test_original_description_preserved(self):

        result = build_job_details(
            self.job,
            self.description,
        )

        self.assertEqual(
            result["job_description"],
            self.description,
        )

    def test_original_metadata_preserved(self):

        original = deepcopy(self.job)

        result = build_job_details(
            self.job,
            self.description,
        )

        self.assertEqual(
            result["job_id"],
            self.job["job_id"],
        )

        self.assertEqual(
            result["job_title"],
            self.job["title"],
        )

        self.assertEqual(
            result["company_name"],
            self.job["company_name"],
        )

        self.assertEqual(
            result["location"],
            self.job["location"],
        )

        self.assertEqual(
            result["industries"],
            self.job["industries"],
        )

        self.assertEqual(self.job, original)

    def test_unavailable_metadata(self):

        self.job["company_name"] = ""

        result = build_job_details(
            self.job,
            self.description,
        )

        self.assertIsNone(result["company_name"])
        self.assertIsNone(result["experience_level"])
        self.assertIsNone(result["employment_type"])
        self.assertIsNone(result["original_posting_url"])

        self.assertFalse(
            result["posting_status_verified"]
        )

    def test_required_skills_display_only(self):

        result = build_job_details(
            self.job,
            self.description,
        )

        self.assertEqual(
            result["required_skills"],
            "Python, SQL",
        )

        self.assertEqual(
            result["required_skills_label"],
            "Skills Listed in the Original Posting",
        )

        self.assertIn(
            "not equivalent",
            result["required_skills_notice"],
        )

    def test_accepted_exact_onet_mapping(self):

        result = build_job_details(
            self.job,
            self.description,
        )

        mapping = result[
            "accepted_occupational_mapping"
        ]

        self.assertEqual(
            mapping["onet_code"],
            "15-2051.00",
        )

        self.assertEqual(
            mapping["mapping_status"],
            "accepted_exact",
        )

    def test_accepted_manual_onet_mapping(self):

        self.job["gp2_mapping_status"] = (
            "accepted_manual"
        )

        result = build_job_details(
            self.job,
            self.description,
        )

        self.assertEqual(
            result[
                "accepted_occupational_mapping"
            ]["mapping_status"],
            "accepted_manual",
        )

    def test_unaccepted_onet_mappings_hidden(self):

        statuses = (
            "hold_content_review",
            "rejected_manual",
            "pending_uncertain",
            "proposed_unreviewed",
            "unmatched_unconfirmed",
            "",
        )

        for status in statuses:

            with self.subTest(status=status):

                self.job["gp2_mapping_status"] = status

                result = build_job_details(
                    self.job,
                    self.description,
                )

                self.assertIsNone(
                    result[
                        "accepted_occupational_mapping"
                    ]
                )

    def test_incomplete_accepted_mapping_rejected(self):

        self.job["gp2_final_onet_soc_code"] = ""

        with self.assertRaises(ValueError):

            build_job_details(
                self.job,
                self.description,
            )

    def test_invalid_job_inputs_rejected(self):

        for description in (None, "", "   "):

            with self.subTest(description=description):

                with self.assertRaises(ValueError):

                    build_job_details(
                        self.job,
                        description,
                    )

        for job_id in (None, "", 123456789):

            with self.subTest(job_id=job_id):

                self.job["job_id"] = job_id

                with self.assertRaises(ValueError):

                    build_job_details(
                        self.job,
                        self.description,
                    )

    def test_original_score_and_rank_preserved(self):

        original = deepcopy(self.recommendation)

        result = build_recommendation_explanation(
            self.recommendation
        )

        self.assertEqual(
            result["recommendation_score"],
            0.65,
        )

        self.assertEqual(result["rank"], 1)

        self.assertEqual(
            result["title_contribution"],
            0.56,
        )

        self.assertEqual(
            result["skill_contribution"],
            0.09,
        )

        self.assertEqual(
            self.recommendation,
            original,
        )

    def test_missing_skill_coverage_preserved(self):

        breakdown = self.recommendation[
            "score_breakdown"
        ]

        breakdown["skill_coverage"] = None

        result = build_recommendation_explanation(
            self.recommendation
        )

        self.assertIsNone(
            result["skill_coverage"]
        )

        self.assertFalse(
            result["skill_coverage_available"]
        )

        self.assertIn(
            "unavailable",
            result["skill_evidence_explanation"],
        )

    def test_invalid_score_explanations_rejected(self):

        breakdown = self.recommendation[
            "score_breakdown"
        ]

        breakdown["score_verified"] = False

        with self.assertRaises(ValueError):

            build_recommendation_explanation(
                self.recommendation
            )

        breakdown["score_verified"] = True
        breakdown["final_score"] = 0.99

        with self.assertRaises(ValueError):

            build_recommendation_explanation(
                self.recommendation
            )


class TestActualScoreContract(unittest.TestCase):

    def test_real_backend_score_breakdown(self):
        demo_id = os.environ.get('NEXORA_PRIVATE_SCORE_DEMO_ID')
        if not demo_id:
            self.skipTest('Private Demo ID required: NEXORA_PRIVATE_SCORE_DEMO_ID')

        service = RecommendationService(
            REFERENCE_ROOT
        )

        result = service.demo(demo_id)

        recommendations = result[
            "direct_recommendations"
        ]

        self.assertTrue(recommendations)

        for recommendation in recommendations:

            with self.subTest(
                job_id=recommendation["job_id"]
            ):

                original = deepcopy(recommendation)

                explanation = (
                    build_recommendation_explanation(
                        recommendation
                    )
                )

                self.assertEqual(
                    explanation["recommendation_score"],
                    recommendation["recommendation_score"],
                )

                self.assertEqual(
                    explanation["rank"],
                    recommendation["rank"],
                )

                self.assertEqual(
                    explanation["skill_coverage"],
                    recommendation[
                        "score_breakdown"
                    ]["skill_coverage"],
                )

                self.assertEqual(
                    recommendation,
                    original,
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
