import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from flask import render_template, render_template_string

from app import create_app


class SharedUIComponentsTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.temp_directory = TemporaryDirectory()

        cls.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "ui-component-testing-only",
            "SESSION_DATABASE_NAME": str(
                Path(cls.temp_directory.name) / "sessions.sqlite3"
            )
        })

    @classmethod
    def tearDownClass(cls):
        cls.temp_directory.cleanup()

    def render_component(self, expression, **context):
        template = (
            "{% import 'components/ui.html' as ui %}"
            "{{ " + expression + " }}"
        )

        with self.app.test_request_context("/"):
            return render_template_string(template, **context)

    def test_page_header(self):
        html = self.render_component(
            "ui.page_header('Example title', 'Example description')"
        )

        self.assertIn("nx-page-title", html)
        self.assertIn("Example title", html)
        self.assertIn("Example description", html)

    def test_status_badge_variants(self):
        for variant in ("success", "warning", "error", "neutral"):
            with self.subTest(variant=variant):
                html = self.render_component(
                    "ui.status_badge('Example', variant)",
                    variant=variant
                )

                self.assertIn(f"status-{variant}", html)

    def test_invalid_status_variant(self):
        html = self.render_component(
            "ui.status_badge('Example', 'invalid')"
        )

        self.assertIn("status-neutral", html)
        self.assertNotIn("status-invalid", html)

    def test_information_card_available_value(self):
        html = self.render_component(
            "ui.information_card('Example', 25)"
        )

        self.assertIn("25", html)
        self.assertNotIn("Not available", html)

    def test_information_card_zero(self):
        html = self.render_component(
            "ui.information_card('Example', 0)"
        )

        self.assertIn("0", html)
        self.assertNotIn("Not available", html)

    def test_information_card_missing_value(self):
        html = self.render_component(
            "ui.information_card('Example', none)"
        )

        self.assertIn("Not available", html)

    def test_empty_state(self):
        html = self.render_component("ui.empty_state()")

        self.assertIn("nx-state-empty", html)
        self.assertIn("No results found", html)

    def test_unavailable_state(self):
        html = self.render_component("ui.unavailable_state()")

        self.assertIn("nx-state-unavailable", html)
        self.assertIn("Information unavailable", html)

    def test_loading_state_accessibility(self):
        html = self.render_component("ui.loading_state()")

        self.assertIn("nx-loading-spinner", html)
        self.assertIn('role="status"', html)
        self.assertIn('aria-live="polite"', html)

    def test_error_state(self):
        html = self.render_component("ui.error_state()")

        self.assertIn("nx-state-error", html)
        self.assertIn(
            "Unable to complete the request",
            html
        )

    def test_data_value_zero(self):
        html = self.render_component("ui.data_value(0)")

        self.assertEqual(html.strip(), "0")

    def test_data_value_missing(self):
        html = self.render_component("ui.data_value(none)")

        self.assertIn("Not available", html)

    def test_html_escaping(self):
        html = self.render_component(
            "ui.page_header(value)",
            value="<script>alert(1)</script>"
        )

        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_preview_template_rendering(self):
        with self.app.test_request_context("/"):
            html = render_template("components/preview.html")

        self.assertIn("Shared UI Components", html)
        self.assertIn("synthetic examples", html)
        self.assertIn("components.css", html)
        self.assertIn("main.css", html)

    def test_stylesheet_availability(self):
        with self.app.test_client() as client:
            response = client.get(
                "/static/css/components.css"
            )
            self.addCleanup(response.close)

            self.assertEqual(response.status_code, 200)
            self.assertIn("text/css", response.content_type)

            css = response.get_data(as_text=True)

            self.assertIn(".nx-state", css)
            self.assertIn("prefers-reduced-motion", css)

    def test_skip_link_markup(self):
        with self.app.test_request_context("/"):
            html = render_template("components/preview.html")

        self.assertIn('href="#main-content"', html)
        self.assertIn('id="main-content"', html)
        self.assertIn('tabindex="-1"', html)

    def test_skip_link_styles(self):
        with self.app.test_client() as client:
            response = client.get("/static/css/main.css")
            self.addCleanup(response.close)

            self.assertEqual(response.status_code, 200)

            css = response.get_data(as_text=True)

            self.assertIn(".skip-link:focus", css)

    def test_no_public_components_preview_route(self):
        with self.app.test_client() as client:
            response = client.get("/dev/components")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()