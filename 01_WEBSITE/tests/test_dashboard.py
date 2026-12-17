import re
import tempfile
import unittest

from pathlib import Path

from app import create_app
from app.shared.navigation import build_workspace_navigation


class DashboardTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "synthetic-dashboard-test-key",
            "SESSION_DATABASE_NAME": str(
                Path(self.temp_dir.name) / "test.sqlite3"
            ),
            "SESSION_TTL_SECONDS": 7200
        })

        self.client = self.app.test_client()

    def open_preview(self):
        self.app.config["ENABLE_DASHBOARD_PREVIEW"] = True

        return self.client.get("/dev/dashboard")

    def test_preview_disabled_by_default(self):
        response = self.client.get("/dev/dashboard")

        self.assertEqual(response.status_code, 404)

    def test_preview_renders_successfully(self):
        response = self.open_preview()

        self.assertEqual(response.status_code, 200)

        html = response.get_data(as_text=True)

        self.assertIn("Development Preview", html)
        self.assertIn("Workspace Preview", html)
        self.assertIn("dashboard-sidebar", html)
        self.assertIn("Career Workspace", html)
        self.assertIn("Start New Session", html)
        self.assertIn("dashboard.css", html)

    def test_idle_navigation_availability(self):
        with self.app.test_request_context("/resume/upload"):

            navigation = build_workspace_navigation(
                context=None
            )

            self.assertEqual(len(navigation), 6)

            enabled = [
                item["endpoint"]
                for item in navigation
                if item["enabled"]
            ]

            self.assertEqual(enabled, ["resume.upload"])

            for item in navigation:
                if not item["enabled"]:
                    self.assertIsNone(item["url"])

    def test_active_navigation_item(self):
        with self.app.test_request_context("/resume/upload"):

            navigation = build_workspace_navigation(
                context=None
            )

            active = [
                item["endpoint"]
                for item in navigation
                if item["active"]
            ]

            self.assertEqual(active, ["resume.upload"])

    def test_navigation_with_resume_context(self):
        for mode in ("demo", "external"):

            with self.subTest(mode=mode):

                context = {
                    "resume_id": "synthetic-resume-001",
                    "input_mode": mode
                }

                with self.app.test_request_context("/jobs"):

                    navigation = build_workspace_navigation(
                        context=context
                    )

                    self.assertTrue(
                        all(
                            item["enabled"]
                            for item in navigation
                        )
                    )

                    self.assertEqual(
                        [item["url"] for item in navigation],
                        [
                            "/resume/upload",
                            "/resume/profile",
                            "/jobs",
                            "/skills",
                            "/learning",
                            "/careers"
                        ]
                    )

                    active = [
                        item["endpoint"]
                        for item in navigation
                        if item["active"]
                    ]

                    self.assertEqual(
                        active,
                        ["jobs.recommendations"]
                    )

    def test_result_routes_remain_protected(self):
        self.open_preview()

        paths = [
            "/resume/profile",
            "/jobs",
            "/skills",
            "/learning",
            "/careers"
        ]

        for path in paths:

            with self.subTest(path=path):

                response = self.client.get(path)

                self.assertEqual(
                    response.status_code, 303
                )

                self.assertTrue(
                    response.headers["Location"].endswith(
                        "/resume/upload"
                    )
                )

    def test_support_navigation_links(self):
        response = self.open_preview()
        html = response.get_data(as_text=True)

        self.assertIn('href="/resume/upload"', html)
        self.assertIn('href="/#about"', html)
        self.assertIn('href="/#privacy"', html)
        self.assertIn('href="/"', html)

    def test_session_reset_requires_csrf(self):
        self.open_preview()

        for data in (
            {},
            {"csrf_token": "invalid-token"}
        ):

            with self.subTest(data=data):

                response = self.client.post(
                    "/session/reset",
                    data=data
                )

                self.assertEqual(
                    response.status_code, 403
                )

    def test_session_reset_with_valid_csrf(self):
        response = self.open_preview()
        html = response.get_data(as_text=True)

        token_match = re.search(
            r'name="csrf_token"\s+value="([a-f0-9]{64})"',
            html
        )

        self.assertIsNotNone(token_match)

        with self.client.session_transaction() as session:
            old_session_id = session["session_id"]

        response = self.client.post(
            "/session/reset",
            data={
                "csrf_token": token_match.group(1)
            }
        )

        self.assertEqual(response.status_code, 303)

        with self.client.session_transaction() as session:
            new_session_id = session["session_id"]

        self.assertNotEqual(
            old_session_id,
            new_session_id
        )

        store = self.app.extensions["session_store"]

        self.assertIsNone(
            store.get(old_session_id)
        )

        self.assertIsNotNone(
            store.get(new_session_id)
        )

    def test_dashboard_stylesheets_available(self):
        paths = [
            "/static/css/main.css",
            "/static/css/dashboard.css"
        ]

        for path in paths:

            with self.subTest(path=path):

                response = self.client.get(path)

                try:
                    self.assertEqual(
                        response.status_code, 200
                    )

                    self.assertEqual(
                        response.mimetype, "text/css"
                    )

                finally:
                    response.close()


if __name__ == "__main__":
    unittest.main()