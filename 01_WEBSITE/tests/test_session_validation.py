import tempfile
import unittest

from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from app.shared.session_store import SessionStore
from contracts.validators import (
    ContractValidationError,
    validate_session_context
)


class SessionValidationTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.store = SessionStore(
            Path(self.temp_dir.name) / "test.sqlite3"
        )

    def test_created_session_is_valid(self):
        context = self.store.create()

        self.assertEqual(
            validate_session_context(context),
            context
        )

    def test_valid_session_can_be_retrieved(self):
        context = self.store.create()

        self.assertEqual(
            self.store.get(context["session_id"]),
            context
        )

    def test_invalid_processing_status_rejected(self):
        context = self.store.create()

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET processing_status = ? "
                "WHERE session_id = ?",
                ("invalid", context["session_id"])
            )
            db.commit()

        self.assertIsNone(
            self.store.get(context["session_id"])
        )

    def test_invalid_input_mode_rejected(self):
        context = self.store.create()

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET input_mode = ? "
                "WHERE session_id = ?",
                ("invalid", context["session_id"])
            )
            db.commit()

        self.assertIsNone(
            self.store.get(context["session_id"])
        )

    def test_invalid_timestamp_rejected(self):
        context = self.store.create()

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET created_at = ? "
                "WHERE session_id = ?",
                ("invalid", context["session_id"])
            )
            db.commit()

        self.assertIsNone(
            self.store.get(context["session_id"])
        )

    def test_invalid_identifier_rejected(self):
        context = self.store.create()

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET resume_id = ? "
                "WHERE session_id = ?",
                (" ", context["session_id"])
            )
            db.commit()

        self.assertIsNone(
            self.store.get(context["session_id"])
        )

    def test_invalid_timestamp_order_rejected(self):
        context = self.store.create()

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET updated_at = ? "
                "WHERE session_id = ?",
                (
                    context["expires_at"],
                    context["session_id"]
                )
            )
            db.commit()

        self.assertIsNone(
            self.store.get(context["session_id"])
        )

    def test_invalid_session_does_not_affect_valid_session(self):
        first = self.store.create()
        second = self.store.create()

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET input_mode = ? "
                "WHERE session_id = ?",
                ("invalid", first["session_id"])
            )
            db.commit()

        self.assertIsNone(
            self.store.get(first["session_id"])
        )

        self.assertEqual(
            self.store.get(second["session_id"]),
            second
        )

    def test_validation_failure_prevents_insertion(self):
        with patch(
            "app.shared.session_store.validate_session_context",
            side_effect=ContractValidationError(
                "Synthetic validation failure"
            )
        ):
            with self.assertRaises(ContractValidationError):
                self.store.create()

        with closing(self.store.connect()) as db:
            count = db.execute(
                "SELECT COUNT(*) FROM sessions"
            ).fetchone()[0]

        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()