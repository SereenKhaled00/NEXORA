import json
import unittest

from pathlib import Path

from contracts.validators import validate_session_context


FIXTURE_DIR = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "contracts"
)


class FixtureTests(unittest.TestCase):

    def load_fixture(self, filename):
        path = FIXTURE_DIR / filename

        return json.loads(
            path.read_text(encoding="utf-8-sig")
        )

    def test_idle_session_fixture(self):
        context = self.load_fixture(
            "session_context.json"
        )

        self.assertEqual(
            validate_session_context(context),
            context
        )
        self.assertEqual(context["processing_status"], "idle")
        self.assertIsNone(context["resume_id"])
        self.assertIsNone(context["input_mode"])
        self.assertIsNone(context["data_snapshot"])

    def test_demo_session_fixture(self):
        context = self.load_fixture(
            "demo_session_context.json"
        )

        self.assertEqual(
            validate_session_context(context),
            context
        )
        self.assertEqual(context["input_mode"], "demo")
        self.assertEqual(
            context["processing_status"], "completed"
        )
        self.assertIsNotNone(context["resume_id"])
        self.assertIsNotNone(context["data_snapshot"])

    def test_external_session_fixture(self):
        context = self.load_fixture(
            "external_session_context.json"
        )

        self.assertEqual(
            validate_session_context(context),
            context
        )
        self.assertEqual(context["input_mode"], "external")
        self.assertEqual(
            context["processing_status"], "completed"
        )
        self.assertIsNotNone(context["resume_id"])
        self.assertIsNotNone(context["data_snapshot"])

    def test_fixture_identifiers_are_unique(self):
        contexts = [
            self.load_fixture("session_context.json"),
            self.load_fixture("demo_session_context.json"),
            self.load_fixture("external_session_context.json")
        ]

        identifiers = [
            context["session_id"]
            for context in contexts
        ]

        self.assertEqual(
            len(identifiers),
            len(set(identifiers))
        )

    def test_fixtures_use_synthetic_identifiers(self):
        filenames = [
            "session_context.json",
            "demo_session_context.json",
            "external_session_context.json"
        ]

        for filename in filenames:
            with self.subTest(filename=filename):
                context = self.load_fixture(filename)

                for field in (
                    "session_id",
                    "resume_id",
                    "data_snapshot"
                ):
                    value = context[field]

                    if value is not None:
                        self.assertTrue(
                            value.startswith("synthetic-")
                        )


if __name__ == "__main__":
    unittest.main()