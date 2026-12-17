import re
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from flask import render_template, render_template_string

from app import create_app


class ExtendedComponentTests(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "extended-component-test-key",
            "SESSION_DATABASE_NAME": str(
                Path(self.temp.name) / "sessions.sqlite3"
            )
        })

    def render(self, source):
        with self.app.test_request_context("/"):
            return render_template_string(
                '{% import "components/extended.html" as ui %}'
                + source
            )

    def test_warning_message(self):
        html = self.render(
            '{{ ui.warning_message("Test warning") }}'
        )
        self.assertIn("Test warning", html)
        self.assertIn('role="status"', html)

    def test_input_mode_indicators(self):
        cases = {
            "demo": "Demo Mode",
            "external": "External Resume Mode",
            "invalid": "No input mode selected"
        }

        for mode, expected in cases.items():
            with self.subTest(mode=mode):
                html = self.render(
                    "{{ ui.mode_indicator('" + mode + "') }}"
                )
                self.assertIn(expected, html)

    def test_missing_input_mode(self):
        html = self.render('{{ ui.mode_indicator() }}')
        self.assertIn("No input mode selected", html)

    def test_metric_preserves_zero(self):
        html = self.render(
            '{{ ui.metric_card("Count", 0) }}'
        )

        self.assertRegex(html, r">\s*0\s*</p>")
        self.assertNotIn("Not available", html)

    def test_metric_missing_value(self):
        html = self.render(
            '{{ ui.metric_card("Count") }}'
        )
        self.assertIn("Not available", html)

    def test_table_preserves_zero_and_null(self):
        html = self.render(
            '{{ ui.data_table(["Value"], [[0], [none]]) }}'
        )

        self.assertRegex(html, r"<td>\s*0\s*</td>")
        self.assertIn("Not available", html)
        self.assertIn('scope="col"', html)
        self.assertIn("<caption>", html)

    def test_empty_table(self):
        html = self.render(
            '{{ ui.data_table(["Name", "Value"], []) }}'
        )
        self.assertIn("No records available.", html)
        self.assertIn('colspan="2"', html)

    def test_html_escaping(self):
        html = self.render(
            '{{ ui.warning_message("<script>unsafe</script>") }}'
        )

        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_accessible_help(self):
        html = self.render(
            '{{ ui.help_disclosure("Help", "Explanation") }}'
        )

        self.assertIn("<details", html)
        self.assertIn("<summary>", html)
        self.assertIn("Explanation", html)

    def test_chart_container(self):
        html = self.render(
            '{% call ui.chart_container("Chart") %}'
            '<p>Chart content</p>'
            '{% endcall %}'
        )

        self.assertIn("Chart content", html)
        self.assertIn("nx-chart-container", html)

    def test_modal_markup(self):
        html = self.render(
            '{% call ui.modal("test-dialog", "Details") %}'
            '<p>Example</p>'
            '{% endcall %}'
        )

        self.assertIn("<dialog", html)
        self.assertIn('id="test-dialog"', html)
        self.assertIn('aria-labelledby="test-dialog-title"', html)
        self.assertIn('data-nx-open-dialog="test-dialog"', html)
        self.assertIn('method="dialog"', html)

    def test_preview_renders(self):
        with self.app.test_request_context("/"):
            html = render_template(
                "components/extended_preview.html"
            )

        self.assertIn("Extended UI Components", html)
        self.assertIn("Synthetic records", html)
        self.assertIn("/static/css/extended.css", html)
        self.assertIn("/static/js/components.js", html)

    def test_static_assets(self):
        client = self.app.test_client()

        for path in (
            "/static/css/extended.css",
            "/static/js/components.js"
        ):
            with self.subTest(path=path):
                response = client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()

    def test_preview_not_public(self):
        client = self.app.test_client()

        response = client.get(
            "/components/extended_preview.html"
        )

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()