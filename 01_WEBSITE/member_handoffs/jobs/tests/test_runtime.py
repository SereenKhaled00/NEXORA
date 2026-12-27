"""Validate shared runtime and configurable source paths."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.jobs.runtime import (
    JobCareerRuntime,
    resolve_reference_root,
    REFERENCE_ENV,
)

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


class TestRuntimeConfiguration(unittest.TestCase):

    def test_explicit_reference_root(self):

        self.assertEqual(
            resolve_reference_root(ROOT),
            ROOT.resolve(),
        )

    def test_environment_reference_root(self):

        with patch.dict(
            os.environ,
            {REFERENCE_ENV: str(ROOT)},
        ):

            self.assertEqual(
                resolve_reference_root(),
                ROOT.resolve(),
            )

    def test_missing_reference(self):

        with tempfile.TemporaryDirectory() as folder:

            with self.assertRaises(FileNotFoundError):

                JobCareerRuntime(folder)

    def test_lazy_initialization(self):

        with patch(
            "app.jobs.runtime.RecommendationService"
        ) as service:

            runtime = JobCareerRuntime(ROOT)

            service.assert_not_called()

            first = runtime.recommendations
            second = runtime.recommendations

            self.assertIs(first, second)

            service.assert_called_once_with(
                ROOT.resolve()
            )


class TestRuntimeIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.runtime = JobCareerRuntime(ROOT)

        cls.status = read_csv(
            ROOT / CAREER_PATH / "career_status.csv"
        )

        cls.resume_id = cls.status.loc[
            cls.status["opportunity_count"].eq("5"),
            "resume_id",
        ].iloc[0]

    def test_shared_services(self):

        jobs = self.runtime.recommendations
        careers = self.runtime.careers

        self.assertIs(
            careers.recommendations,
            jobs,
        )

        self.assertIs(
            self.runtime.careers,
            careers,
        )

    def test_integrated_demo(self):

        direct = self.runtime.recommendations.demo(
            self.resume_id
        )

        career = self.runtime.careers.demo(
            self.resume_id
        )

        self.assertEqual(
            direct["resume_id"],
            career["resume_id"],
        )

        self.assertEqual(
            direct["resume_processing_version"],
            career["resume_processing_version"],
        )

        direct_ids = {
            row["job_id"]
            for row in direct["direct_recommendations"]
        }

        career_ids = {
            row["job_id"]
            for row in career["career_opportunities"]
        }

        self.assertEqual(len(career_ids), 5)

        self.assertFalse(
            direct_ids.intersection(career_ids)
        )

        json.dumps(
            {"jobs": direct, "careers": career},
            allow_nan=False,
        )

    def test_new_external_identifier(self):

        profiles = read_csv(
            ROOT / PROFILE_PATH,
            usecols=list(CAREER_PROFILE_FIELDS),
        )

        profile = profiles.loc[
            profiles["resume_id"].eq(self.resume_id)
        ].iloc[0].to_dict()

        new_id = "__nexora_external_runtime_test__"

        self.assertNotIn(
            new_id,
            set(profiles["resume_id"]),
        )

        profile["resume_id"] = new_id

        result = self.runtime.recommendations.external(
            profile
        )

        self.assertEqual(result["resume_id"], new_id)
        self.assertEqual(result["mode"], "external")

        expected = self.runtime.recommendations.demo(
            self.resume_id
        )

        actual_ids = [
            row["job_id"]
            for row in result["direct_recommendations"]
        ]

        expected_ids = [
            row["job_id"]
            for row in expected["direct_recommendations"]
        ]

        self.assertEqual(actual_ids, expected_ids)

        with self.assertRaises(KeyError):

            self.runtime.recommendations.demo(new_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
