"""Verify the three shared pages against the synthetic and demo profiles."""
from importlib import import_module
import os
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup


@unittest.skipUnless(all(os.environ.get(k) for k in (
    "NX10_TEST_ROOT", "NX10_TEST_PDF", "NEXORA_REFERENCE_ROOT")), "Requires local integration data")
class SharedPages(unittest.TestCase):
    def test_skills_learning(self):
        fixture = import_module((__package__ + "." if __package__ else "") + "test_resume_integration")
        case = fixture.ResumeTests("test_option_b")
        self.addCleanup(fixture.ResumeTests.doClassCleanups)
        fixture.ResumeTests.setUpClass()
        self.addCleanup(case.doCleanups)
        case.setUp()
        c = case.c
        pages = ("/skills", "/learning", "/learning/traceability")

        def post(action, **data):
            case.t = fixture.token(c)
            response = case.post(action, **data)
            self.assertEqual(response.status_code, 303)
            if action == "find-jobs":
                self.assertTrue(response.location.endswith("/jobs"))

        def inspect(mode, counts):
            with c.session_transaction() as cookie:
                sid = cookie["session_id"]
            store = case.app.extensions["workspace_store"]
            binding, _ = store.read(sid)
            original = store.results(sid, binding)["bundle"]["jobs"]["direct_recommendations"]
            self.assertEqual(len(original), 5)
            selected = original[2]["job_id"]
            # The details panel follows the current selection, defaulting to rank one.
            def inspect_link(path, job_id):
                response = c.get(path)
                self.assertEqual(response.status_code, 200, path)
                doc = BeautifulSoup(response.data, "html.parser")
                actions = doc.select("a.nx-detail-action[href]")
                self.assertEqual([a["href"] for a in actions], ["/skills?job_id=" + job_id], path)
                return actions[0]["href"]

            inspect_link("/jobs", original[0]["job_id"])
            for row in original:
                job_id = row["job_id"]
                target = inspect_link("/jobs/" + job_id, job_id)
                if job_id == selected:
                    opened = c.get(target)
                    self.assertEqual(opened.status_code, 200)
                    active = BeautifulSoup(opened.data, "html.parser").select_one("#job_id option[selected]")
                    self.assertIsNotNone(active)
                    self.assertEqual(active["value"], selected)
            print("JOB DETAIL SKILLS LINKS", mode, "5/5 PASS", flush=True)
            visitor = case.app.test_client()
            for url in pages:
                self.assertEqual(visitor.get(url).status_code, 303)
                self.assertEqual(c.get(url + "?resume_id=123").status_code, 400)
                self.assertEqual(c.get(url + "?job_id=bad").status_code, 404)
                self.assertEqual(c.get(url + "?job_id=" + selected).status_code, 200)
                response = c.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertIn("no-store", response.headers.get("Cache-Control", ""))
                soup = BeautifulSoup(response.data, "html.parser")
                self.assertTrue(soup.select_one('a[href="/jobs"]'))
                if url == "/skills":
                    self.assertEqual([x["value"] for x in soup.select("#job_id option")],
                                     [r["job_id"] for r in original])
                if url == "/learning":
                    cards = soup.select("article.course-card")
                    self.assertEqual(len(cards), counts[0])
                    link = cards[0].select_one('a[href*="course_id="]')
                    self.assertEqual(c.get(link["href"]).status_code, 200)
                if url.endswith("traceability"):
                    self.assertEqual(len(soup.select(".trace-table tbody tr")), counts[1])
            self.assertEqual(c.get("/skills?tab=overview").status_code, 200)
            self.assertEqual(c.get("/skills?status=bad").status_code, 400)
            self.assertEqual(c.get("/learning/traceability?course_id=bad").status_code, 404)
            self.assertEqual(store.results(sid, binding)["bundle"]["jobs"]["direct_recommendations"], original)
            print("SHARED PAGES", mode, "PASS", counts, flush=True)

        case.upload()
        post("title", revision="1", professional_title="Data Analyst")
        post("find-jobs", revision="2")
        with patch("app.jobs.routes._runtime", side_effect=AssertionError("Unexpected reranking")):
            inspect("external", (7, 11))
        post("title", revision="2", professional_title="Business Analyst")
        for url in pages:
            self.assertEqual(c.get(url).status_code, 303)
        post("demo", demo_id="12780508")
        post("find-jobs", revision="1")
        with patch("app.jobs.routes._runtime", side_effect=AssertionError("Unexpected reranking")):
            inspect("demo", (7, 9))
        self.assertEqual(c.get("/skills?job_id=3894294473").status_code, 404)
        with c.get("/static/skills_learning/salma.css") as response:
            self.assertEqual(response.status_code, 200)
        print("SHARED SKILLS FLOW PASS", flush=True)
