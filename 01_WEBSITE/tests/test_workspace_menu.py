"""Navigation across actual routes with temporary session storage."""
from importlib import import_module
import os
import unittest
from bs4 import BeautifulSoup


class WorkspaceNavigationTests(unittest.TestCase):
    def check_menu(self, response, current, count):
        self.assertEqual(response.status_code, 200)
        doc = BeautifulSoup(response.data, "html.parser")
        menus = doc.select('nav[aria-label="Workspace"]')
        self.assertEqual(len(menus), 1)
        links = menus[0].select("a[href]")
        self.assertEqual(len(links), count)
        self.assertEqual(len(menus[0].select('[aria-disabled="true"]')), 6-count)
        self.assertEqual([a["href"] for a in links if a.get("aria-current") == "page"], [current])
        self.assertEqual(len(doc.select("main#main-content")), 1)

    @unittest.skipUnless(all(os.getenv(k) for k in ("NX10_TEST_ROOT","NX10_TEST_PDF","NEXORA_REFERENCE_ROOT")),
                         "Requires local integration data")
    def test_workspace_current_section(self):
        fixture = import_module((__package__ + "." if __package__ else "") + "test_resume_integration")
        case = fixture.ResumeTests("test_option_b")
        self.addCleanup(fixture.ResumeTests.doClassCleanups)
        fixture.ResumeTests.setUpClass()
        self.addCleanup(case.doCleanups)
        case.setUp()
        c = case.c
        self.check_menu(c.get("/resume/upload"), "/resume/upload", 1)
        self.assertNotIn(b"nx-rail", c.get("/").data)
        with c.get("/static/css/workspace-nav.css") as css:
            self.assertEqual(css.status_code, 200)
        case.t = fixture.token(c)
        self.assertEqual(case.post("demo",demo_id="12780508").status_code, 303)
        self.check_menu(c.get("/resume/profile"), "/resume/profile", 2)
        case.t = fixture.token(c)
        self.assertTrue(case.post("find-jobs",revision="1").location.endswith("/jobs"))
        for path in ("/resume/upload","/resume/profile","/jobs","/careers","/skills","/learning"):
            with self.subTest(path=path):
                self.check_menu(c.get(path), path, 6)
        self.check_menu(c.get("/jobs/3895536080"), "/jobs", 6)
        self.check_menu(c.get("/learning/traceability"), "/learning", 6)
        self.check_menu(case.app.test_client().get("/resume/upload"), "/resume/upload", 1)
        print("WORKSPACE NAVIGATION PASS", flush=True)
