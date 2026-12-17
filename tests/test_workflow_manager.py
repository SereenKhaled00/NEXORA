import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from flask import session

from app import create_app

from app.shared.session_manager import (
    ensure_session,
    reset_session
)

from app.shared.workflow import WorkflowStateError

from app.shared.workflow_manager import (
    get_workflow_context,
    start_current_workflow,
    bind_current_external_resume,
    finish_current_workflow
)


class WorkflowManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "workflow-manager-test-only",
            "SESSION_DATABASE_NAME": str(
                Path(self.temp.name) / "sessions.sqlite3"
            )
        })

    def test_no_active_session(self):
        with self.app.test_request_context("/"):
            self.assertIsNone(get_workflow_context())

            with self.assertRaises(WorkflowStateError):
                start_current_workflow(
                    "external",
                    "synthetic-snapshot"
                )

    def test_demo_workflow(self):
        with self.app.test_request_context("/"):
            original = ensure_session()

            start_current_workflow(
                "demo",
                "synthetic-snapshot",
                "synthetic-demo-01"
            )

            result = finish_current_workflow("completed")

            self.assertEqual(
                result["session_id"],
                original["session_id"]
            )

            self.assertEqual(
                result["processing_status"],
                "completed"
            )

    def test_external_workflow(self):
        with self.app.test_request_context("/"):
            ensure_session()

            start_current_workflow(
                "external",
                "synthetic-snapshot"
            )

            bind_current_external_resume(
                "synthetic-external-01"
            )

            result = finish_current_workflow("partial")

            self.assertEqual(
                result["resume_id"],
                "synthetic-external-01"
            )

            self.assertEqual(
                result["input_mode"],
                "external"
            )

            self.assertEqual(
                result["processing_status"],
                "partial"
            )

    def test_current_session_isolation(self):
        with self.app.test_request_context("/"):
            first = ensure_session()

            start_current_workflow(
                "demo",
                "synthetic-snapshot",
                "synthetic-demo-01"
            )

            session.clear()

            second = ensure_session()

            self.assertNotEqual(
                first["session_id"],
                second["session_id"]
            )

            self.assertEqual(
                get_workflow_context()["processing_status"],
                "idle"
            )

            self.assertIsNone(
                get_workflow_context()["resume_id"]
            )

            stored_first = self.app.extensions[
                "session_store"
            ].get(first["session_id"])

            self.assertEqual(
                stored_first["processing_status"],
                "processing"
            )

    def test_reset_invalidates_workflow(self):
        with self.app.test_request_context("/"):
            original = ensure_session()

            start_current_workflow(
                "demo",
                "synthetic-snapshot",
                "synthetic-demo-01"
            )

            reset_session()

            stored_original = self.app.extensions[
                "session_store"
            ].get(original["session_id"])

            self.assertIsNone(stored_original)

            self.assertEqual(
                get_workflow_context()["processing_status"],
                "idle"
            )

            with self.assertRaises(WorkflowStateError):
                finish_current_workflow("completed")

    def test_cookie_does_not_contain_workflow_data(self):
        with self.app.test_request_context("/"):
            ensure_session()

            start_current_workflow(
                "demo",
                "synthetic-snapshot",
                "synthetic-demo-01"
            )

            self.assertEqual(
                set(session.keys()),
                {"session_id"}
            )


if __name__ == "__main__":
    unittest.main()