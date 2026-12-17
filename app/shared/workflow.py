from contextlib import closing
from datetime import UTC, datetime

from contracts.validators import (
    INPUT_MODES,
    validate_allowed_value,
    validate_identifier,
    validate_session_context
)


FINAL_STATES = ("completed", "partial", "failed")


class WorkflowStateError(ValueError):
    pass


class WorkflowService:
    """Manage server-side processing state for an existing session."""

    def __init__(self, session_store):
        self.session_store = session_store

    def _mutate(self, session_id, operation):
        validate_identifier(session_id, "session_id")

        with closing(self.session_store.connect()) as db:
            with db:
                db.execute("BEGIN IMMEDIATE")

                row = db.execute(
                    "SELECT * FROM sessions WHERE session_id = ?",
                    (session_id,)
                ).fetchone()

                if row is None:
                    raise WorkflowStateError(
                        "Session is unavailable."
                    )

                context = dict(row)

                validate_session_context(context)

                now = datetime.now(UTC)

                expires = datetime.fromisoformat(
                    context["expires_at"]
                )

                if now >= expires:
                    raise WorkflowStateError(
                        "Session has expired."
                    )

                operation(context)

                updated = datetime.now(UTC)

                if updated >= expires:
                    raise WorkflowStateError(
                        "Session has expired."
                    )

                context["updated_at"] = updated.isoformat()

                validate_session_context(context)

                db.execute("""
                    UPDATE sessions
                    SET resume_id = ?,
                        input_mode = ?,
                        data_snapshot = ?,
                        processing_status = ?,
                        updated_at = ?
                    WHERE session_id = ?
                """, (
                    context["resume_id"],
                    context["input_mode"],
                    context["data_snapshot"],
                    context["processing_status"],
                    context["updated_at"],
                    session_id
                ))

                return context

    def begin(
        self,
        session_id,
        input_mode,
        data_snapshot,
        resume_id=None
    ):
        validate_allowed_value(
            input_mode,
            INPUT_MODES,
            "input_mode"
        )

        validate_identifier(
            data_snapshot,
            "data_snapshot"
        )

        validate_identifier(
            resume_id,
            "resume_id",
            nullable=True
        )

        if input_mode == "demo" and resume_id is None:
            raise WorkflowStateError(
                "Demo mode requires a resume identifier."
            )

        def operation(context):
            if context["processing_status"] != "idle":
                raise WorkflowStateError(
                    "Processing cannot start in the current state."
                )

            if (
                context["resume_id"] is not None
                or context["input_mode"] is not None
                or context["data_snapshot"] is not None
            ):
                raise WorkflowStateError(
                    "A new session is required."
                )

            context["resume_id"] = resume_id
            context["input_mode"] = input_mode
            context["data_snapshot"] = data_snapshot
            context["processing_status"] = "processing"

        return self._mutate(session_id, operation)

    def bind_external_resume(self, session_id, resume_id):
        validate_identifier(resume_id, "resume_id")

        def operation(context):
            if context["processing_status"] != "processing":
                raise WorkflowStateError(
                    "The session is not processing."
                )

            if context["input_mode"] != "external":
                raise WorkflowStateError(
                    "Resume binding requires external mode."
                )

            existing = context["resume_id"]

            if existing is not None and existing != resume_id:
                raise WorkflowStateError(
                    "The resume identifier cannot be replaced."
                )

            context["resume_id"] = resume_id

        return self._mutate(session_id, operation)

    def finish(self, session_id, outcome):
        validate_allowed_value(
            outcome,
            FINAL_STATES,
            "processing_status"
        )

        def operation(context):
            if context["processing_status"] != "processing":
                raise WorkflowStateError(
                    "The session is not processing."
                )

            validate_allowed_value(
                context["input_mode"],
                INPUT_MODES,
                "input_mode"
            )

            validate_identifier(
                context["data_snapshot"],
                "data_snapshot"
            )

            if outcome in ("completed", "partial"):
                validate_identifier(
                    context["resume_id"],
                    "resume_id"
                )

            context["processing_status"] = outcome

        return self._mutate(session_id, operation)