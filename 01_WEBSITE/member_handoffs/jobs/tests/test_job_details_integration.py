
"""Comprehensive NEXORA job details integration tests."""

import json
import os
import unittest
from collections import defaultdict
from pathlib import Path

from app.jobs.services import (
    RecommendationService,
    JOB_FIELDS,
    convert_value,
    to_records,
)

from app.jobs.career_service import (
    CareerService,
    career_records,
)


REFERENCE_ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


def group_records(records):

    grouped = defaultdict(list)

    for row in records:
        grouped[row["resume_id"]].append(row)

    return grouped


class TestJobDetailsIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.service = RecommendationService(
            REFERENCE_ROOT
        )

        cls.career = CareerService(
            REFERENCE_ROOT,
            cls.service,
        )

    def verify_job_details(self, row):

        job_id = row["job_id"]
        details = row["job_details"]

        original_job = (
            self.service._jobs.loc[job_id].to_dict()
        )

        self.assertEqual(
            details["job_id"],
            job_id,
        )

        for field in JOB_FIELDS:

            self.assertEqual(
                details[field],
                convert_value(
                    field,
                    original_job[field],
                ),
            )

        original_description = (
            self.service._description_source
            .get_description(job_id)
        )

        self.assertEqual(
            details["job_description"],
            original_description,
        )

        self.assertTrue(
            original_description.strip()
        )

        self.assertEqual(
            details["required_skills_label"],
            "Skills Listed in the Original Posting",
        )

        self.assertFalse(
            details["posting_status_verified"]
        )

        self.assertIsNone(
            details["original_posting_url"]
        )

        self.assertIsNone(
            details["employment_type"]
        )

        mapping = details[
            "accepted_occupational_mapping"
        ]

        status = original_job["gp2_mapping_status"]

        if status in (
            "accepted_exact",
            "accepted_manual",
        ):

            self.assertIsNotNone(mapping)

            self.assertEqual(
                mapping["onet_code"],
                original_job[
                    "gp2_final_onet_soc_code"
                ].strip(),
            )

            self.assertEqual(
                mapping["occupation_title"],
                original_job[
                    "gp2_final_occupation_title"
                ].strip(),
            )

            self.assertEqual(
                mapping["mapping_status"],
                status,
            )

        else:

            self.assertIsNone(mapping)

            self.assertIsNone(
                details["gp2_final_onet_soc_code"]
            )

            self.assertIsNone(
                details["gp2_final_occupation_title"]
            )

    def test_all_operational_results(self):

        expected_direct = group_records(
            to_records(
                self.service._demo[
                    "direct_recommendations"
                ]
            )
        )

        expected_evidence = group_records(
            to_records(
                self.service._demo["skill_evidence"]
            )
        )

        expected_direct_status = group_records(
            to_records(
                self.service._demo["resume_status"]
            )
        )

        expected_career = group_records(
            career_records(self.career._demo)
        )

        expected_career_status = group_records(
            career_records(self.career._status)
        )

        direct_count = 0
        career_count = 0
        profile_count = 0

        direct_receivers = 0
        career_receivers = 0

        unavailable_coverage = 0
        shared_source = None

        for resume_id in sorted(
            self.service._profile_ids
        ):

            bundle = self.career.demo_bundle(
                resume_id
            )

            jobs = bundle["jobs"]
            careers = bundle["careers"]

            direct_rows = jobs[
                "direct_recommendations"
            ]

            career_rows = careers[
                "career_opportunities"
            ]

            self.assertEqual(
                jobs["resume_id"],
                resume_id,
            )

            self.assertEqual(
                careers["resume_id"],
                resume_id,
            )

            actual_direct = [
                {
                    key: value
                    for key, value in row.items()
                    if key not in (
                        "job_details",
                        "score_breakdown",
                        "recommendation_explanation",
                    )
                }
                for row in direct_rows
            ]

            self.assertEqual(
                actual_direct,
                sorted(
                    expected_direct.get(
                        resume_id, []
                    ),
                    key=lambda row: row["rank"],
                ),
                msg=f"Direct mismatch: {resume_id}",
            )

            self.assertEqual(
                jobs["skill_evidence"],
                sorted(
                    expected_evidence.get(
                        resume_id, []
                    ),
                    key=lambda row: row["rank"],
                ),
            )

            direct_status = (
                expected_direct_status.get(
                    resume_id, []
                )
            )

            self.assertEqual(
                jobs["resume_status"],
                direct_status[0]
                if direct_status else None,
            )

            actual_career = [
                {
                    key: value
                    for key, value in row.items()
                    if key != "job_details"
                }
                for row in career_rows
            ]

            self.assertEqual(
                actual_career,
                sorted(
                    expected_career.get(
                        resume_id, []
                    ),
                    key=lambda row: row["rank"],
                ),
                msg=f"Career mismatch: {resume_id}",
            )

            career_status = (
                expected_career_status.get(
                    resume_id, []
                )
            )

            self.assertEqual(
                careers["career_status"],
                career_status[0]
                if career_status else None,
            )

            if not career_status:

                expected_state = (
                    "not_eligible_under_career_policy"
                )

            elif career_rows:

                expected_state = (
                    "opportunities_available"
                )

            else:

                expected_state = (
                    "no_opportunities_found"
                )

            self.assertEqual(
                careers["career_state"],
                expected_state,
            )

            direct_ids = {
                row["job_id"]
                for row in direct_rows
            }

            career_ids = {
                row["job_id"]
                for row in career_rows
            }

            self.assertFalse(
                direct_ids.intersection(career_ids)
            )

            self.assertEqual(
                len(direct_ids),
                len(direct_rows),
            )

            self.assertEqual(
                len(career_ids),
                len(career_rows),
            )

            for row in direct_rows:

                self.verify_job_details(row)

                breakdown = row["score_breakdown"]

                explanation = row[
                    "recommendation_explanation"
                ]

                self.assertTrue(
                    breakdown["score_verified"]
                )

                self.assertEqual(
                    breakdown["final_score"],
                    row["recommendation_score"],
                )

                self.assertEqual(
                    explanation[
                        "recommendation_score"
                    ],
                    row["recommendation_score"],
                )

                self.assertEqual(
                    explanation["rank"],
                    row["rank"],
                )

                self.assertEqual(
                    explanation["skill_coverage"],
                    row["skill_coverage"],
                )

                if row["skill_coverage"] is None:

                    unavailable_coverage += 1

                    self.assertFalse(
                        explanation[
                            "skill_coverage_available"
                        ]
                    )

                direct_count += 1

            for row in career_rows:

                self.verify_job_details(row)

                self.assertFalse(
                    row["eligibility_verified"]
                )

                self.assertNotIn(
                    "recommendation_score",
                    row,
                )

                self.assertNotIn(
                    "score_breakdown",
                    row,
                )

                self.assertNotIn(
                    "recommendation_explanation",
                    row,
                )

                career_count += 1

            if direct_rows or career_rows:

                current_source = (
                    self.service._description_source
                )

                if shared_source is None:
                    shared_source = current_source

                self.assertIs(
                    current_source,
                    shared_source,
                )

            if direct_rows:
                direct_receivers += 1

            if career_rows:
                career_receivers += 1

            profile_count += 1

            if profile_count % 500 == 0:

                print(
                    f"Profiles checked: {profile_count}",
                    flush=True,
                )

        self.assertEqual(profile_count, 2481)
        self.assertEqual(direct_count, 12355)
        self.assertEqual(career_count, 2105)

        self.assertEqual(direct_receivers, 2472)
        self.assertEqual(career_receivers, 421)

        self.assertIs(
            self.career.recommendations,
            self.service,
        )

        self.assertIsNotNone(shared_source)

        self.assertEqual(
            len(shared_source),
            123842,
        )

        print(
            f"Total profiles checked: {profile_count}"
        )

        print(
            f"Direct recommendations checked: "
            f"{direct_count}"
        )

        print(
            f"Career opportunities checked: "
            f"{career_count}"
        )

        print(
            f"Direct recommendation receivers: "
            f"{direct_receivers}"
        )

        print(
            f"Career opportunity receivers: "
            f"{career_receivers}"
        )

        print(
            f"Unavailable skill coverage preserved: "
            f"{unavailable_coverage}"
        )

        print("Original direct records - PASS")
        print("Original career records - PASS")
        print("Original skill evidence - PASS")
        print("Original ranks and scores - PASS")
        print("Original job descriptions - PASS")
        print("Accepted ONET mappings only - PASS")
        print("Career eligibility policy - PASS")
        print("No artificial career scores - PASS")
        print("No duplicate job pairs - PASS")
        print("No direct-career overlap - PASS")
        print("Shared description cache - PASS")

        print(
            "COMPREHENSIVE JOB DETAILS "
            "INTEGRATION - PASS",
            flush=True,
        )

    def test_json_compatible_output(self):
        demo_id = os.environ.get('NEXORA_PRIVATE_JSON_DEMO_ID')
        if not demo_id:
            self.skipTest('Private Demo ID required: NEXORA_PRIVATE_JSON_DEMO_ID')

        bundle = self.career.demo_bundle(
            demo_id
        )

        encoded = json.dumps(
            bundle,
            ensure_ascii=False,
            allow_nan=False,
        )

        self.assertEqual(
            json.loads(encoded),
            bundle,
        )

    def test_invalid_job_lookup(self):

        for job_id in (
            None,
            "",
            123456789,
            "__UNKNOWN_JOB_ID__",
        ):

            with self.subTest(job_id=job_id):

                with self.assertRaises(ValueError):

                    self.service.get_job_details(
                        job_id
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
