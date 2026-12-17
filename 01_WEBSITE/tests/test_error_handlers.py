import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from flask import abort, url_for

from app import create_app


class ErrorHandlingTests(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.app = create_app({
            "TESTING": True,
            "DEBUG": False,
            "PROPAGATE_EXCEPTIONS": False,
            "SECRET_KEY": "synthetic-error-test-key",
            "SESSION_DATABASE_NAME": str(
                Path(self.temp_dir.name) / "test.sqlite3"
            )
        })

        self.app.add_url_rule(
            "/test-400",
            "test_400",
            lambda: abort(
                400,
                description="PRIVATE_TEST_INFORMATION"
            )
        )

        self.app.add_url_rule(
            "/test-500",
            "test_500",
            lambda: abort(
                500,
                description="PRIVATE_TEST_INFORMATION"
            )
        )

        def raise_test_exception():
            raise RuntimeError(
                "SYNTHETIC_INTERNAL_EXCEPTION"
            )

        self.app.add_url_rule(
            "/test-exception",
            "test_exception",
            raise_test_exception
        )

        self.client = self.app.test_client()

    def assert_error_response(
        self,
        response,
        expected_code,
        expected_title
    ):

        self.assertEqual(
            response.status_code,
            expected_code
        )

        self.assertEqual(
            response.mimetype,
            "text/html"
        )

        self.assertIn(
            expected_title.encode("utf-8"),
            response.data
        )

        self.assertIn(
            b"error-card",
            response.data
        )

        self.assertIn(
            b"Return to Home",
            response.data
        )

        self.assertNotIn(
            b"PRIVATE_TEST_INFORMATION",
            response.data
        )

        self.assertNotIn(
            b"SYNTHETIC_INTERNAL_EXCEPTION",
            response.data
        )

        self.assertNotIn(
            b"Traceback (most recent call last)",
            response.data
        )

        self.assertIn(
            "no-store",
            response.headers["Cache-Control"]
        )

        self.assertEqual(
            response.headers["X-Content-Type-Options"],
            "nosniff"
        )

        self.assertEqual(
            response.headers["X-Frame-Options"],
            "DENY"
        )

        self.assertEqual(
            response.headers["Referrer-Policy"],
            "no-referrer"
        )

        self.assertEqual(
            response.headers["Permissions-Policy"],
            "camera=(), microphone=(), geolocation=()"
        )

    def test_custom_400_page(self):

        response = self.client.get("/test-400")

        self.assert_error_response(
            response,
            400,
            "Bad Request"
        )

    def test_custom_403_page(self):

        self.client.get("/")

        response = self.client.post(
            "/session/reset",
            data={}
        )

        self.assert_error_response(
            response,
            403,
            "Access Denied"
        )

    def test_custom_404_page(self):

        response = self.client.get(
            "/nonexistent-page"
        )

        self.assert_error_response(
            response,
            404,
            "Page Not Found"
        )

    def test_custom_500_page(self):

        response = self.client.get("/test-500")

        self.assert_error_response(
            response,
            500,
            "Internal Server Error"
        )

    def test_unhandled_exception_response(self):

        with self.assertLogs(
            self.app.logger.name,
            level="ERROR"
        ):

            response = self.client.get(
                "/test-exception"
            )

        self.assert_error_response(
            response,
            500,
            "Internal Server Error"
        )

    def test_404_template_failure_fallback(self):

        with patch(
            "app.shared.error_handlers.render_template",
            side_effect=RuntimeError(
                "PRIVATE_TEMPLATE_FAILURE"
            )
        ):

            response = self.client.get(
                "/nonexistent-page"
            )

        self.assertEqual(
            response.status_code,
            404
        )

        self.assertEqual(
            response.mimetype,
            "text/plain"
        )

        self.assertIn(
            b"Page Not Found",
            response.data
        )

        self.assertNotIn(
            b"PRIVATE_TEMPLATE_FAILURE",
            response.data
        )

        self.assertIn(
            "no-store",
            response.headers["Cache-Control"]
        )

    def test_500_template_failure_fallback(self):

        with patch(
            "app.shared.error_handlers.render_template",
            side_effect=RuntimeError(
                "PRIVATE_TEMPLATE_FAILURE"
            )
        ):

            response = self.client.get(
                "/test-500"
            )

        self.assertEqual(
            response.status_code,
            500
        )

        self.assertEqual(
            response.mimetype,
            "text/plain"
        )

        self.assertIn(
            b"Internal Server Error",
            response.data
        )

        self.assertNotIn(
            b"PRIVATE_TEMPLATE_FAILURE",
            response.data
        )

        self.assertNotIn(
            b"PRIVATE_TEST_INFORMATION",
            response.data
        )

        self.assertIn(
            "no-store",
            response.headers["Cache-Control"]
        )

    def test_error_page_navigation_links(self):

        response = self.client.get(
            "/nonexistent-page"
        )

        with self.app.test_request_context():

            home_url = url_for("main.home")
            upload_url = url_for("resume.upload")

        self.assertIn(
            f'href="{home_url}"'.encode("utf-8"),
            response.data
        )

        self.assertIn(
            f'href="{upload_url}"'.encode("utf-8"),
            response.data
        )

        self.assertIn(
            b"Upload Resume",
            response.data
        )

    def test_500_upload_action_not_displayed(self):

        response = self.client.get(
            "/test-500"
        )

        self.assertEqual(
            response.status_code,
            500
        )

        self.assertNotIn(
            b"error-secondary-button",
            response.data
        )

        self.assertIn(
            b"Return to Home",
            response.data
        )

    def test_error_stylesheet_available(self):

        response = self.client.get(
            "/static/css/errors.css"
        )

        try:

            self.assertEqual(
                response.status_code,
                200
            )

            self.assertEqual(
                response.mimetype,
                "text/css"
            )

            self.assertIn(
                b".error-card",
                response.data
            )

        finally:
            response.close()

    def test_method_not_allowed_preserved(self):

        response = self.client.post(
            "/test-400"
        )

        self.assertEqual(
            response.status_code,
            405
        )

        self.assertIn(
            "GET",
            response.headers["Allow"]
        )

        self.assertIn(
            "no-store",
            response.headers["Cache-Control"]
        )


if __name__ == "__main__":
    unittest.main()