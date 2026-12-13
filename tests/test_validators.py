import unittest

from datetime import timedelta

from contracts.validators import (
    ContractValidationError,
    INPUT_MODES,
    PROCESSING_STATES,
    validate_identifier,
    validate_allowed_value,
    validate_utc_timestamp,
    validate_session_context
)


class ValidatorTests(unittest.TestCase):

    def setUp(self):
        self.context = {
            "session_id": "synthetic-session-001",
            "resume_id": None,
            "input_mode": None,
            "data_snapshot": None,
            "processing_status": "idle",
            "created_at": "2026-12-13T12:00:00+00:00",
            "updated_at": "2026-12-13T12:00:00+00:00",
            "expires_at": "2026-12-13T14:00:00+00:00"
        }

    def test_valid_identifier(self):
        self.assertEqual(
            validate_identifier("001234", "resume_id"),
            "001234"
        )

    def test_nullable_identifier(self):
        self.assertIsNone(
            validate_identifier(
                None, "resume_id", nullable=True
            )
        )

    def test_invalid_identifiers(self):
        for value in [123, None, "", " ", True]:
            with self.subTest(value=value):
                with self.assertRaises(ContractValidationError):
                    validate_identifier(value, "resume_id")

    def test_valid_input_modes(self):
        for value in INPUT_MODES:
            self.assertEqual(
                validate_allowed_value(
                    value, INPUT_MODES, "input_mode"
                ),
                value
            )

    def test_invalid_input_modes(self):
        for value in ["invalid", 123, "", None]:
            with self.subTest(value=value):
                with self.assertRaises(ContractValidationError):
                    validate_allowed_value(
                        value, INPUT_MODES, "input_mode"
                    )

    def test_valid_processing_states(self):
        for value in PROCESSING_STATES:
            self.assertEqual(
                validate_allowed_value(
                    value,
                    PROCESSING_STATES,
                    "processing_status"
                ),
                value
            )

    def test_invalid_processing_states(self):
        for value in ["unknown", None, 0, ""]:
            with self.subTest(value=value):
                with self.assertRaises(ContractValidationError):
                    validate_allowed_value(
                        value,
                        PROCESSING_STATES,
                        "processing_status"
                    )

    def test_valid_utc_timestamp(self):
        timestamp = validate_utc_timestamp(
            self.context["created_at"], "created_at"
        )

        self.assertEqual(
            timestamp.utcoffset(), timedelta(0)
        )

    def test_invalid_timestamps(self):
        values = [
            None,
            "invalid",
            "2026-12-13T12:00:00",
            "2026-12-13T12:00:00+03:00"
        ]

        for value in values:
            with self.subTest(value=value):
                with self.assertRaises(ContractValidationError):
                    validate_utc_timestamp(
                        value, "created_at"
                    )

    def test_valid_idle_session(self):
        self.assertEqual(
            validate_session_context(self.context),
            self.context
        )

    def test_valid_demo_session(self):
        self.context.update({
            "resume_id": "000123",
            "input_mode": "demo",
            "data_snapshot": "synthetic-snapshot",
            "processing_status": "completed"
        })

        self.assertEqual(
            validate_session_context(self.context),
            self.context
        )

    def test_valid_external_session(self):
        self.context.update({
            "resume_id": "synthetic-external-001",
            "input_mode": "external",
            "data_snapshot": "synthetic-snapshot",
            "processing_status": "processing"
        })

        self.assertEqual(
            validate_session_context(self.context),
            self.context
        )

    def test_missing_required_fields(self):
        for field in self.context:
            with self.subTest(field=field):
                invalid = self.context.copy()
                del invalid[field]

                with self.assertRaises(ContractValidationError):
                    validate_session_context(invalid)

    def test_invalid_context_type(self):
        for value in [None, [], "", 123]:
            with self.subTest(value=value):
                with self.assertRaises(ContractValidationError):
                    validate_session_context(value)

    def test_invalid_timestamp_order(self):
        self.context["updated_at"] = (
            "2026-12-13T11:00:00+00:00"
        )

        with self.assertRaises(ContractValidationError):
            validate_session_context(self.context)

    def test_invalid_expiration_order(self):
        self.context["expires_at"] = (
            self.context["created_at"]
        )

        with self.assertRaises(ContractValidationError):
            validate_session_context(self.context)

    def test_context_preserves_original_values(self):
        original = self.context.copy()

        validate_session_context(self.context)

        self.assertEqual(self.context, original)


if __name__ == "__main__":
    unittest.main()