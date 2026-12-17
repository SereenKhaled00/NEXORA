import re
import secrets
import tempfile
import unittest

from pathlib import Path
from contextlib import closing

from app import create_app


class SessionTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "SESSION_DATABASE_NAME": str(
                Path(self.temp_dir.name) / "test_sessions.sqlite3"
            )
        })

        self.client = self.app.test_client()
        self.store = self.app.extensions["session_store"]

    def get_session_id(self, client):
        with client.session_transaction() as session:
            return session["session_id"]

    def get_csrf_token(self, response):
        match = re.search(
            rb'[0-9a-f]{64}',
            response.data
        )
        self.assertIsNotNone(match)
        return match.group().decode()

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_session_creation(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

        session_id = self.get_session_id(self.client)
        context = self.store.get(session_id)

        self.assertIsNotNone(context)
        self.assertEqual(context["processing_status"], "idle")
        self.assertIsNone(context["resume_id"])

    def test_session_persistence(self):
        self.client.get("/")
        first = self.get_session_id(self.client)

        self.client.get("/")
        second = self.get_session_id(self.client)

        self.assertEqual(first, second)

    def test_session_isolation(self):
        other = self.app.test_client()

        self.client.get("/")
        other.get("/")

        first = self.get_session_id(self.client)
        second = self.get_session_id(other)

        self.assertNotEqual(first, second)

    def test_missing_csrf_token(self):
        self.client.get("/")

        response = self.client.post("/session/reset")

        self.assertEqual(response.status_code, 403)

    def test_invalid_csrf_token(self):
        self.client.get("/")

        response = self.client.post(
            "/session/reset",
            data={"csrf_token": "invalid"}
        )

        self.assertEqual(response.status_code, 403)

    def test_session_reset(self):
        response = self.client.get("/")
        old_id = self.get_session_id(self.client)
        token = self.get_csrf_token(response)

        response = self.client.post(
            "/session/reset",
            data={"csrf_token": token}
        )

        self.assertEqual(response.status_code, 303)

        new_id = self.get_session_id(self.client)

        self.assertNotEqual(old_id, new_id)
        self.assertIsNone(self.store.get(old_id))
        self.assertIsNotNone(self.store.get(new_id))

    def test_reset_preserves_other_session(self):
        other = self.app.test_client()

        response = self.client.get("/")
        other.get("/")

        other_id = self.get_session_id(other)
        token = self.get_csrf_token(response)

        result = self.client.post(
            "/session/reset",
            data={"csrf_token": token}
        )

        self.assertEqual(result.status_code, 303)
        self.assertIsNotNone(self.store.get(other_id))
        self.assertEqual(
            self.get_session_id(other),
            other_id
        )

    def test_cross_session_csrf_protection(self):
        other = self.app.test_client()

        response = self.client.get("/")
        other.get("/")

        other_id = self.get_session_id(other)
        token = self.get_csrf_token(response)

        response = other.post(
            "/session/reset",
            data={"csrf_token": token}
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            self.get_session_id(other),
            other_id
        )

    def test_session_expiration(self):
        self.client.get("/")
        old_id = self.get_session_id(self.client)

        with closing(self.store.connect()) as db:
            db.execute(
                "UPDATE sessions SET expires_at = ? "
                "WHERE session_id = ?",
                ("2000-01-01T00:00:00+00:00", old_id)
            )
            db.commit()

        self.assertIsNone(self.store.get(old_id))

        self.client.get("/")
        new_id = self.get_session_id(self.client)

        self.assertNotEqual(old_id, new_id)

    def test_protected_routes(self):
        paths = [
            "/resume/profile",
            "/jobs",
            "/skills",
            "/learning",
            "/careers"
        ]

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)

                self.assertEqual(response.status_code, 303)
                self.assertEqual(
                    response.location,
                    "/resume/upload"
                )

    def test_public_routes(self):
        paths = [
            "/",
            "/health",
            "/resume/upload"
        ]

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_reset_rejects_get(self):
        response = self.client.get("/session/reset")

        self.assertEqual(response.status_code, 405)


if __name__ == "__main__":
    unittest.main()