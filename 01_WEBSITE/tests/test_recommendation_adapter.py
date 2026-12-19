"""Synthetic Option B examples. No operational data required."""

import json
import unittest
from copy import deepcopy
from datetime import UTC, datetime, timedelta

from app.shared.recommendation_adapter import (
    RecommendationBlocked, build_external_job_input
)


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.uris = [
            f"http://data.europa.eu/esco/skill/00000000-0000-4000-8000-{i:012d}"
            for i in (2, 1)
        ]
        self.p = dict(
            resume_id="ext_000000000001", input_mode="external",
            professional_title="Data Analyst", title_source="user_provided",
            extracted_professional_title=None, user_provided_title="Data Analyst",
            title_ready=True, profile_revision=2, header_title=None,
            accepted_esco_uris=self.uris, extracted_skills=["synthetic"],
            skills_status="extracted", extraction_status="limited",
            usable_for_matching=True, data_snapshot={"engine_version": "example"},
            latest_title=None, primary_occupation=None, employment_history=[],
            experience_duration=None,
        )
        self.c = dict(
            session_id="test", input_mode="external", resume_id=self.p["resume_id"],
            data_snapshot="sample", processing_status="completed",
            expires_at=(datetime.now(UTC) + timedelta(hours=1)).isoformat(),
        )
        self.kw = dict(
            owner_session_id="test", current_revision=2, approved_snapshot="sample",
            verified_manifest={"passed": True, "data_snapshot": "sample"},
            processing_succeeded=True, validate_title=lambda title: (title, None),
        )

    def build(self):
        return build_external_job_input(self.p, self.c, **self.kw)

    def test_full_row(self):
        original = deepcopy((self.p, self.c))
        row = self.build()
        self.assertEqual(row, dict(
            resume_id="ext_000000000001", professional_title="Data Analyst",
            usable_for_matching_final="True", esco_skill_uris=json.dumps(self.uris),
            occupation_source="", has_current_job="", latest_title_norm="",
            primary_onet_soc="",
        ))
        self.assertEqual(json.loads(row["esco_skill_uris"]), self.uris)
        self.assertEqual(original, (self.p, self.c))

    def test_header(self):
        self.p.update(header_title="Analyst", title_source="header_title",
                      extracted_professional_title="Analyst", professional_title="Analyst",
                      user_provided_title=None, extraction_status="partial")
        self.assertEqual(self.build()["professional_title"], "Analyst")

    def test_no_title(self):
        self.p.update(professional_title=None, user_provided_title=None,
                      title_ready=False, title_source=None)
        with self.assertRaisesRegex(RecommendationBlocked, "^title_required$"):
            self.build()

    def test_inconsistent_header(self):
        self.p["header_title"] = "Other"
        with self.assertRaises(RecommendationBlocked):
            self.build()

    def test_duplicate_skill(self):
        self.uris.append(self.uris[0])
        with self.assertRaises(RecommendationBlocked):
            self.build()

    def test_unverified_occupation(self):
        for key, value in [("primary_occupation", {"source": "latest_job"}),
                           ("has_current_job", False), ("employment_history", [{}])]:
            with self.subTest(field=key):
                p = self.p.copy()
                self.p[key] = value
                with self.assertRaises(RecommendationBlocked):
                    self.build()
                self.p = p

    def test_binding(self):
        for key, value in [("owner_session_id", "other"), ("current_revision", 1),
                           ("approved_snapshot", "other"), ("processing_succeeded", False)]:
            with self.subTest(field=key):
                original = self.kw[key]
                self.kw[key] = value
                with self.assertRaises(RecommendationBlocked):
                    self.build()
                self.kw[key] = original

    def test_demo(self):
        self.c["input_mode"] = "demo"
        with self.assertRaises(RecommendationBlocked):
            self.build()

    def test_no_override(self):
        self.p.update(usable_for_matching=False, usable_for_matching_final="True")
        with self.assertRaisesRegex(RecommendationBlocked, "^research_ineligible$"):
            self.build()
