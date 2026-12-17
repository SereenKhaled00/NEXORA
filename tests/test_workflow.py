import unittest

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from app.shared.session_store import SessionStore
from app.shared.workflow import (
    WorkflowService,
    WorkflowStateError
)

from contracts.validators import ContractValidationError


class WorkflowTests(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.store = SessionStore(
            Path(self.temp.name) / "sessions.sqlite3"
        )

        self.workflow = WorkflowService(self.store)

        self.session = self.store.create()
        self.session_id = self.session["session_id"]

    def begin_demo(self):
        return self.workflow.begin(
            self.session_id,
            "demo",
            "synthetic-snapshot",
            "synthetic-demo-01"
        )

    def begin_external(self):
        return self.workflow.begin(
            self.session_id,
            "external",
            "synthetic-snapshot"
        )

    def test_begin_demo(self):
        context = self.begin_demo()

        self.assertEqual(context["processing_status"], "processing")
        self.assertEqual(context["input_mode"], "demo")
        self.assertEqual(context["resume_id"], "synthetic-demo-01")
        self.assertEqual(
            context["data_snapshot"],
            "synthetic-snapshot"
        )
        self.assertEqual(
            context["created_at"],
            self.session["created_at"]
        )
        self.assertEqual(
            context["expires_at"],
            self.session["expires_at"]
        )
        self.assertEqual(
            self.store.get(self.session_id),
            context
        )

    def test_begin_external(self):
        context = self.begin_external()

        self.assertEqual(context["input_mode"], "external")
        self.assertIsNone(context["resume_id"])
        self.assertEqual(context["processing_status"], "processing")

    def test_demo_requires_resume_identifier(self):
        with self.assertRaises(WorkflowStateError):
            self.workflow.begin(
                self.session_id,
                "demo",
                "synthetic-snapshot"
            )

        self.assertEqual(
            self.store.get(self.session_id)["processing_status"],
            "idle"
        )

    def test_invalid_input_mode(self):
        with self.assertRaises(ContractValidationError):
            self.workflow.begin(
                self.session_id,
                "invalid",
                "synthetic-snapshot"
            )

    def test_missing_snapshot(self):
        with self.assertRaises(ContractValidationError):
            self.workflow.begin(
                self.session_id,
                "external",
                None
            )

    def test_repeated_begin_rejected(self):
        original = self.begin_demo()

        with self.assertRaises(WorkflowStateError):
            self.begin_external()

        self.assertEqual(
            self.store.get(self.session_id),
            original
        )

    def test_bind_external_resume(self):
        self.begin_external()

        context = self.workflow.bind_external_resume(
            self.session_id,
            "synthetic-external-01"
        )

        self.assertEqual(
            context["resume_id"],
            "synthetic-external-01"
        )

    def test_external_resume_replacement_rejected(self):
        self.begin_external()

        original = self.workflow.bind_external_resume(
            self.session_id,
            "synthetic-external-01"
        )

        with self.assertRaises(WorkflowStateError):
            self.workflow.bind_external_resume(
                self.session_id,
                "synthetic-external-02"
            )

        self.assertEqual(
            self.store.get(self.session_id),
            original
        )

    def test_demo_resume_binding_rejected(self):
        self.begin_demo()

        with self.assertRaises(WorkflowStateError):
            self.workflow.bind_external_resume(
                self.session_id,
                "synthetic-external-01"
            )

    def test_idle_resume_binding_rejected(self):
        with self.assertRaises(WorkflowStateError):
            self.workflow.bind_external_resume(
                self.session_id,
                "synthetic-external-01"
            )

    def test_completed_state(self):
        self.begin_demo()

        context = self.workflow.finish(
            self.session_id,
            "completed"
        )

        self.assertEqual(
            context["processing_status"],
            "completed"
        )

        self.assertEqual(
            self.store.get(self.session_id),
            context
        )

    def test_partial_state(self):
        self.begin_demo()

        context = self.workflow.finish(
            self.session_id,
            "partial"
        )

        self.assertEqual(
            context["processing_status"],
            "partial"
        )

    def test_failed_state_without_resume(self):
        self.begin_external()

        context = self.workflow.finish(
            self.session_id,
            "failed"
        )

        self.assertEqual(context["processing_status"], "failed")
        self.assertIsNone(context["resume_id"])

    def test_completion_requires_resume_identifier(self):
        self.begin_external()

        for outcome in ("completed", "partial"):
            with self.subTest(outcome=outcome):
                with self.assertRaises(ContractValidationError):
                    self.workflow.finish(
                        self.session_id,
                        outcome
                    )

        self.assertEqual(
            self.store.get(self.session_id)["processing_status"],
            "processing"
        )

    def test_invalid_outcome(self):
        self.begin_demo()

        with self.assertRaises(ContractValidationError):
            self.workflow.finish(
                self.session_id,
                "invalid"
            )

    def test_idle_finish_rejected(self):
        with self.assertRaises(WorkflowStateError):
            self.workflow.finish(
                self.session_id,
                "completed"
            )

    def test_expired_session_rejected(self):
        now = datetime.now(UTC)

        db = self.store.connect()

        try:
            db.execute("""
                UPDATE sessions
                SET created_at = ?,
                    updated_at = ?,
                    expires_at = ?
                WHERE session_id = ?
            """, (
                (now - timedelta(hours=3)).isoformat(),
                (now - timedelta(hours=2)).isoformat(),
                (now - timedelta(hours=1)).isoformat(),
                self.session_id
            ))

            db.commit()

        finally:
            db.close()

        with self.assertRaises(WorkflowStateError):
            self.begin_demo()

    def test_deleted_session_rejected(self):
        self.store.delete(self.session_id)

        with self.assertRaises(WorkflowStateError):
            self.begin_demo()

    def test_session_isolation(self):
        second = self.store.create()

        self.begin_demo()

        self.assertEqual(
            self.store.get(second["session_id"]),
            second
        )

    def test_concurrent_begin_only_one_succeeds(self):
        def attempt():
            try:
                self.begin_demo()
                return True

            except WorkflowStateError:
                return False

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(lambda _: attempt(), range(2))
            )

        self.assertEqual(results.count(True), 1)
        self.assertEqual(results.count(False), 1)


if __name__ == "__main__":
    unittest.main()