"""Exercise real HTTP routes using the existing isolated synthetic fixture."""
import os
import unittest
from unittest.mock import patch
from bs4 import BeautifulSoup


@unittest.skipUnless(all(os.environ.get(key) for key in
    ("NX10_TEST_ROOT", "NX10_TEST_PDF", "NEXORA_REFERENCE_ROOT")),
    "Requires approved integration sources")
class JobsFlow(unittest.TestCase):
    def test_external_jobs_pages(self):
        from importlib import import_module
        fixture = import_module((__package__ + "." if __package__ else "") + "test_resume_integration")
        case = fixture.ResumeTests("test_option_b")
        self.addCleanup(case.doCleanups)
        self.addCleanup(fixture.ResumeTests.doClassCleanups)
        fixture.ResumeTests.setUpClass()
        case.setUp()
        case.upload()
        c = case.c
        self.assertEqual(len(case.api()["accepted_esco_uris"]), 7)
        case.t = fixture.token(c)
        self.assertEqual(case.post("title", revision="1", professional_title="Data Analyst").status_code, 303)
        self.assertEqual(case.api()["profile_revision"], 2)
        self.assertEqual(c.get("/jobs").status_code, 303)
        case.t = fixture.token(c)
        with patch("app.jobs.routes.run_matching") as match:
            missing = case.post("find-jobs")
            self.assertEqual(missing.status_code, 303)
            self.assertEqual(missing.location, "/resume/profile")
            self.assertEqual(case.post("find-jobs", revision="1").status_code, 409)
            match.assert_not_called()
        print("MISSING AND STALE REVISION GUARDS: PASS")
        form = BeautifulSoup(c.get("/resume/profile").data, "html.parser").select_one('form[action$="/find-jobs"]')
        payload = {i["name"]: i["value"] for i in form.select("input[name]")}
        self.assertEqual(payload["revision"], "2")
        self.assertEqual(c.post("/resume/find-jobs", data={"revision":"2"}).status_code, 403)
        response = c.post("/resume/find-jobs", data=payload)
        self.assertEqual(response.status_code, 303)
        self.assertTrue(response.location.endswith("/jobs"), response.location)
        page = c.get("/jobs")
        self.assertEqual(page.status_code, 200)
        titles = [el.get_text(strip=True) for el in BeautifulSoup(page.data,"html.parser").select(".nx-job-title")]
        print("Rendered titles:", titles)
        self.assertEqual(titles, ["Data Analyst I","Data Analyst","Data Analyst 3","Data Analyst 2","Data Analyst 1 - 10315"])
        self.assertEqual(c.get("/jobs/3813645405").status_code, 200)
        self.assertEqual(c.get("/jobs/unknown").status_code, 404)
        self.assertEqual(c.get("/careers").status_code, 200)
        self.assertEqual(case.app.test_client().get("/jobs").status_code, 303)
        with patch("app.jobs.routes._runtime", side_effect=AssertionError("Repeated calculation")):
            case.t = fixture.token(c)
            self.assertTrue(case.post("find-jobs",revision="2").location.endswith("/jobs"))
        case.t = fixture.token(c)
        self.assertEqual(case.post("title", revision="2", professional_title="Business Analyst").status_code,303)
        self.assertEqual(c.get("/jobs").status_code,303)
        case.t = fixture.token(c)
        self.assertEqual(case.post("demo",demo_id="12780508").status_code,303)
        case.t = fixture.token(c)
        self.assertEqual(c.get("/jobs").status_code,303)
        demo = case.post("find-jobs",revision="1")
        self.assertEqual(demo.status_code,303)
        self.assertTrue(demo.location.endswith("/jobs"))
        self.assertEqual(c.get("/jobs").status_code,200)
        self.assertEqual(c.get("/jobs/3895536080").status_code,200)
        self.assertEqual(c.get("/jobs/3894294473").status_code,404)
        self.assertEqual(c.get("/careers").status_code,200)
        print("DEMO AND PREVIOUS RESULT ISOLATION: PASS")
