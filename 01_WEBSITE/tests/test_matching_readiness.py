"""Synthetic checks for external matching. No private records or runtime data."""

import unittest
from copy import deepcopy
from datetime import UTC, datetime, timedelta

from app.shared.matching_readiness import evaluate_matching_readiness


class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.p = dict(
            input_mode="external", resume_id="ext_0123456789ab",
            professional_title="Data Analyst", title_source="user_provided",
            extracted_professional_title=None, user_provided_title="Data Analyst",
            title_ready=True, profile_revision=2,
            accepted_esco_uris=[
                "http://data.europa.eu/esco/skill/00000000-0000-4000-8000-000000000001"
            ],
            extracted_skills=["synthetic"], skills_status="extracted",
            extraction_status="limited", usable_for_matching=True,
            data_snapshot={"engine_version": "synthetic"}
        )
        self.c = dict(
            session_id="test", input_mode="external", resume_id=self.p["resume_id"],
            data_snapshot="sample", processing_status="completed",
            expires_at=(datetime.now(UTC) + timedelta(hours=1)).isoformat()
        )
        self.kw = dict(
            owner_session_id="test", current_revision=2, approved_snapshot="sample",
            verified_manifest={"passed": True, "data_snapshot": "sample"},
            processing_succeeded=True, validate_title=lambda title: (title, None)
        )

    def decision(self):
        return evaluate_matching_readiness(self.p, self.c, **self.kw)

    def test_option_b_preserves_input(self):
        original = deepcopy(self.p)
        self.assertTrue(self.decision().can_request_jobs)
        self.assertEqual(original, self.p)

    def test_title_required_preserves_flag(self):
        self.p.update(professional_title=None, user_provided_title=None,
                      title_source=None, title_ready=False)
        d = self.decision()
        self.assertIs(d.usable_for_matching_final, True)
        self.assertFalse(d.can_request_jobs)
        self.assertEqual(d.reason, "title_required")

    def test_automatic(self):
        self.p.update(extracted_professional_title="Data Analyst", title_source="latest_job",
                      user_provided_title=None, extraction_status="partial")
        self.assertTrue(self.decision().can_request_jobs)

    def test_no_skills(self):
        self.p.update(accepted_esco_uris=[], usable_for_matching=False,
                      skills_status="no_accepted_esco")
        self.assertEqual(self.decision().reason, "no_accepted_esco")
        self.p.update(extracted_skills=[], skills_status="none_extracted")
        self.assertEqual(self.decision().reason, "none_extracted")

    def test_research_ineligible(self):
        self.p["usable_for_matching"] = False
        self.assertIs(self.decision().usable_for_matching_final, False)
        self.assertFalse(self.decision().can_request_jobs)

    def reject_changes(self, target, changes):
        for key, value in changes:
            with self.subTest(key=key, value=value):
                old = target[key]
                target[key] = value
                self.assertFalse(self.decision().can_request_jobs)
                target[key] = old

    def test_session(self):
        self.reject_changes(self.c, [
            ("expires_at", "2020-01-01T00:00:00+00:00"), ("expires_at", None),
            ("session_id", "other"), ("resume_id", "other"), ("input_mode", "demo"),
            ("processing_status", "failed"), ("data_snapshot", "different")
        ])
        self.c = None
        self.assertFalse(self.decision().can_request_jobs)

    def test_profile(self):
        self.reject_changes(self.p, [
            ("usable_for_matching", "False"), ("usable_for_matching", 1),
            ("input_mode", "demo"), ("profile_revision", 1), ("title_ready", 1),
            ("professional_title", " "), ("title_source", "header_title"),
            ("user_provided_title", "other"), ("extracted_professional_title", "other"),
            ("skills_status", "partial"), ("extraction_status", "failed"),
            ("data_snapshot", "sample"), ("accepted_esco_uris", None),
            ("accepted_esco_uris", ["invalid"]), ("accepted_esco_uris", [])
        ])
        del self.p["title_source"]
        self.assertFalse(self.decision().can_request_jobs)

    def test_runtime(self):
        self.reject_changes(self.kw, [
            ("verified_manifest", {"passed": False, "data_snapshot": "sample"}),
            ("verified_manifest", {"passed": True, "data_snapshot": "other"}),
            ("approved_snapshot", None), ("processing_succeeded", False),
            ("validate_title", None), ("validate_title", lambda t: (None, "invalid"))
        ])
