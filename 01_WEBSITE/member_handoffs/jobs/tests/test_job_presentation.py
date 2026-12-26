
"""Validate display-only transformations against source data."""

import ast
import unittest

from pathlib import Path

from app.jobs.job_presentation import (
    MISSING_SOURCE_VALUES,
    source_values,
    recommendation_empty_reason,
)

from app.jobs.services import (
    DIRECT_PATH,
    JOB_PATH,
    read_csv,
    verify_files,
)


ROOT = (
    Path(__file__).resolve().parents[1]
    / "reference"
    / "corrected_source"
)


class JobPresentationTests(unittest.TestCase):

    def test_original_list_format(self):

        self.assertEqual(
            source_values("['Marketing', 'Sales']"),
            ("Marketing", "Sales"),
        )

        self.assertEqual(
            source_values("['Real Estate']"),
            ("Real Estate",),
        )

    def test_missing_values(self):

        for value in (
            None,
            "",
            "[]",
            "{}",
            "null",
            "None",
            "nan",
        ):

            with self.subTest(value=value):

                self.assertEqual(
                    source_values(value),
                    (),
                )

    def test_unexpected_text_preserved(self):

        raw = "Unstructured source metadata"

        self.assertEqual(
            source_values(raw),
            (raw,),
        )

        raw = "['Incomplete list"

        self.assertEqual(
            source_values(raw),
            (raw,),
        )

    def test_all_original_job_metadata(self):

        verify_files(ROOT, [JOB_PATH])

        jobs = read_csv(
            ROOT / JOB_PATH,
            usecols=[
                "required_skills",
                "industries",
            ],
        )

        self.assertEqual(len(jobs), 123842)

        for column in jobs.columns:

            missing = 0
            verified = 0

            counts = jobs[column].value_counts(
                dropna=False
            )

            for raw, frequency in counts.items():

                frequency = int(frequency)

                if raw.strip().lower() in (
                    MISSING_SOURCE_VALUES
                ):

                    self.assertEqual(
                        source_values(raw),
                        (),
                    )

                    missing += frequency
                    continue

                parsed = ast.literal_eval(
                    raw.strip()
                )

                self.assertIsInstance(
                    parsed,
                    (list, tuple),
                )

                self.assertTrue(
                    all(
                        isinstance(item, str)
                        for item in parsed
                    )
                )

                expected = tuple(
                    item.strip()
                    for item in parsed
                    if item.strip()
                )

                self.assertEqual(
                    source_values(raw),
                    expected,
                )

                verified += frequency

            self.assertEqual(
                verified + missing,
                len(jobs),
            )

            print(
                f"\nField: {column}"
                f"\nVerified non-placeholder rows: {verified}"
                f"\nMissing or empty placeholders: {missing}"
                f"\nTotal rows: {verified + missing}"
            )

    def test_actual_zero_recommendation_cases(self):

        path = f"{DIRECT_PATH}/resume_status.csv"

        verify_files(ROOT, [path])

        statuses = read_csv(ROOT / path)

        zero = statuses.loc[
            statuses["recommendation_count"].eq("0")
        ]

        self.assertEqual(len(zero), 4)

        for row in zero.to_dict("records"):

            self.assertEqual(
                row["query_source"],
                "insufficient_title_evidence",
            )

            message = recommendation_empty_reason(row)

            self.assertIn(
                "professional title evidence",
                message,
            )

        print(
            "\nVerified zero-recommendation cases:",
            len(zero),
        )

    def test_unavailable_status(self):

        self.assertIn(
            "No retrieval status is available",
            recommendation_empty_reason(None),
        )

        self.assertIn(
            "available evidence was insufficient",
            recommendation_empty_reason({
                "status": "insufficient_evidence",
            }),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
