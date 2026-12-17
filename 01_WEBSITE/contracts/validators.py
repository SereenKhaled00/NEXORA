from datetime import datetime, timedelta


INPUT_MODES = ("demo", "external")

PROCESSING_STATES = (
    "idle",
    "processing",
    "completed",
    "partial",
    "failed"
)

SESSION_REQUIRED_FIELDS = (
    "session_id",
    "resume_id",
    "input_mode",
    "data_snapshot",
    "processing_status",
    "created_at",
    "updated_at",
    "expires_at"
)


class ContractValidationError(ValueError):
    pass


def validate_identifier(value, field_name, nullable=False):
    if value is None and nullable:
        return value

    if not isinstance(value, str) or not value.strip():
        raise ContractValidationError(
            f"{field_name} must be a non-empty string"
        )

    return value


def validate_allowed_value(
    value, allowed_values, field_name, nullable=False
):
    if value is None and nullable:
        return value

    if not isinstance(value, str) or value not in allowed_values:
        raise ContractValidationError(
            f"{field_name} contains an invalid value"
        )

    return value


def validate_utc_timestamp(value, field_name):
    if not isinstance(value, str):
        raise ContractValidationError(
            f"{field_name} must be an ISO 8601 string"
        )

    try:
        timestamp = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ContractValidationError(
            f"{field_name} contains an invalid timestamp"
        ) from exc

    if timestamp.utcoffset() != timedelta(0):
        raise ContractValidationError(
            f"{field_name} must use UTC timezone"
        )

    return timestamp


def validate_session_context(context):
    if not isinstance(context, dict):
        raise ContractValidationError(
            "Session context must be a dictionary"
        )

    for field in SESSION_REQUIRED_FIELDS:
        if field not in context:
            raise ContractValidationError(
                f"Missing required field: {field}"
            )

    validate_identifier(
        context["session_id"], "session_id"
    )

    validate_identifier(
        context["resume_id"], "resume_id", nullable=True
    )

    validate_identifier(
        context["data_snapshot"],
        "data_snapshot",
        nullable=True
    )

    validate_allowed_value(
        context["input_mode"],
        INPUT_MODES,
        "input_mode",
        nullable=True
    )

    validate_allowed_value(
        context["processing_status"],
        PROCESSING_STATES,
        "processing_status"
    )

    created = validate_utc_timestamp(
        context["created_at"], "created_at"
    )

    updated = validate_utc_timestamp(
        context["updated_at"], "updated_at"
    )

    expires = validate_utc_timestamp(
        context["expires_at"], "expires_at"
    )

    if not created <= updated < expires:
        raise ContractValidationError(
            "Invalid session timestamp order"
        )

    return context