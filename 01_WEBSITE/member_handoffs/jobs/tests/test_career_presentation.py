
"""Validate career presentation against stored results."""

import unittest
from collections import defaultdict
from pathlib import Path

from app.jobs.career_presentation import CareerPresentation
from app.jobs.career_service import (
    CAREER_PATH,
    career_records,
)
from app.jobs.services import read_csv, verify_files


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class CareerPresentationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.adapter = CareerPresentation(ROOT)

        verify_files(
            ROOT,
            [
                f"{CAREER_PATH}/career_opportunities.csv",
                f"{CAREER_PATH}/career_status.csv",
            ],
        )

        cls.rows = career_records(
            read_csv(
                ROOT
                / CAREER_PATH
                / "career_opportunities.csv"
            )
        )

        cls.statuses = career_records(
            read_csv(
                ROOT
                / CAREER_PATH
                / "career_status.csv"
            )
        )

        cls.grouped = defaultdict(list)

        for row in cls.rows:
            cls.grouped[row["resume_id"]].append(row)

        cls.status_index = {
            row["resume_id"]: row
            for row in cls.statuses
        }

    def make_result(self, resume_id):

        rows = sorted(
            self.grouped.get(resume_id, []),
            key=lambda row: row["rank"],
        )

        status = self.status_index.get(resume_id)

        state = (
            "opportunities_available"
            if rows
            else (
                "no_opportunities_found"
                if status is not None
                else "not_eligible_under_career_policy"
            )
        )

        return {
            "resume_id": resume_id,
            "mode": "demo",
            "career_opportunities": rows,
            "career_status": status,
            "career_state": state,
            "eligibility_verified": False,
        }

    def test_all_operational_opportunities(self):

        total = 0

        self.assertEqual(len(self.rows), 2105)
        self.assertEqual(len(self.grouped), 421)

        self.assertEqual(
            len(self.status_index),
            len(self.statuses),
        )

        self.assertTrue(
            set(self.grouped).issubset(
                self.status_index
            )
        )

        for resume_id in self.status_index:

            original = self.make_result(resume_id)

            view = self.adapter.build(original)

            self.assertEqual(
                view["opportunity_count"],
                len(original["career_opportunities"]),
            )

            self.assertTrue(
                view["primary_occupation"][
                    "occupation_title"
                ]
            )

            for source, displayed in zip(
                original["career_opportunities"],
                view["career_opportunities"],
            ):

                for key, value in source.items():

                    self.assertEqual(
                        displayed[key],
                        value,
                    )

                self.assertTrue(
                    displayed[
                        "related_occupation_title"
                    ]
                )

                self.assertIs(
                    displayed["eligibility_verified"],
                    False,
                )

                self.assertNotIn(
                    "recommendation_score",
                    displayed,
                )

                total += 1

            keys = [
                (
                    occupation["onet_code"],
                    occupation["relationship_type"],
                )
                for occupation
                in view["related_occupations"]
            ]

            self.assertEqual(
                len(keys),
                len(set(keys)),
            )

        self.assertEqual(total, 2105)

        print(
            "\nVerified career opportunities:",
            total,
        )

    def test_no_opportunities(self):

        resume_id = next(
            row["resume_id"]
            for row in self.statuses
            if row["opportunity_count"] == 0
        )

        view = self.adapter.build(
            self.make_result(resume_id)
        )

        self.assertEqual(
            view["career_state"],
            "no_opportunities_found",
        )

        self.assertEqual(
            view["opportunity_count"],
            0,
        )

        self.assertEqual(
            view["related_occupations"],
            [],
        )

    def test_not_eligible(self):

        result = {
            "resume_id": "SYNTHETIC_TEST",
            "mode": "external",
            "career_opportunities": [],
            "career_status": None,
            "career_state": (
                "not_eligible_under_career_policy"
            ),
            "eligibility_verified": False,
        }

        view = self.adapter.build(result)

        self.assertIsNone(
            view["primary_occupation"]["onet_code"]
        )

        self.assertEqual(
            view["opportunity_count"],
            0,
        )

    def test_invalid_relationship_rejected(self):

        resume_id = next(iter(self.grouped))

        result = self.make_result(resume_id)

        result["career_opportunities"] = [
            dict(row)
            for row in result["career_opportunities"]
        ]

        result["career_opportunities"][0][
            "related_onet_soc_code"
        ] = "INVALID-TEST-CODE"

        with self.assertRaises(ValueError):
            self.adapter.build(result)

    def test_eligibility_claim_rejected(self):

        resume_id = next(iter(self.grouped))

        result = self.make_result(resume_id)

        result["eligibility_verified"] = True

        with self.assertRaises(ValueError):
            self.adapter.build(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
