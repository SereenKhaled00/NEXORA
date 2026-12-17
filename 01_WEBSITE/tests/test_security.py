import re
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from app import create_app

from app.shared.temporary_files import (
    TemporaryFileManager,
    TemporaryFileError
)


class SecurityHeaderTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "synthetic-security-test-key",
            "SESSION_DATABASE_NAME": str(
                Path(self.temp_dir.name) / "test.sqlite3"
            ),
            "SESSION_TTL_SECONDS": 7200
        })

        self.client = self.app.test_client()

    def assert_security_headers(self, response):

        self.assertEqual(
            response.headers["X-Content-Type-Options"],
            "nosniff"
        )

        self.assertEqual(
            response.headers["X-Frame-Options"],
            "DENY"
        )

        self.assertEqual(
            response.headers["Referrer-Policy"],
            "no-referrer"
        )

        self.assertEqual(
            response.headers["Permissions-Policy"],
            "camera=(), microphone=(), geolocation=()"
        )

    def assert_no_cache(self, response):

        self.assertIn(
            "no-store",
            response.headers["Cache-Control"]
        )

        self.assertEqual(
            response.headers["Pragma"],
            "no-cache"
        )

        self.assertEqual(
            response.headers["Expires"],
            "0"
        )

    def test_home_security_headers(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assert_security_headers(response)
        self.assert_no_cache(response)

    def test_health_security_headers(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assert_security_headers(response)
        self.assert_no_cache(response)

    def test_redirect_security_headers(self):
        response = self.client.get("/jobs")

        self.assertEqual(response.status_code, 303)
        self.assert_security_headers(response)
        self.assert_no_cache(response)

    def test_not_found_security_headers(self):
        response = self.client.get("/nonexistent-page")

        self.assertEqual(response.status_code, 404)
        self.assert_security_headers(response)
        self.assert_no_cache(response)

    def test_forbidden_response_security_headers(self):
        self.client.get("/")

        response = self.client.post(
            "/session/reset",
            data={}
        )

        self.assertEqual(response.status_code, 403)
        self.assert_security_headers(response)
        self.assert_no_cache(response)

    def test_static_file_cache_policy(self):
        response = self.client.get(
            "/static/css/main.css"
        )

        try:
            self.assertEqual(response.status_code, 200)
            self.assert_security_headers(response)

            self.assertNotIn(
                "no-store",
                response.headers.get("Cache-Control", "")
            )

        finally:
            response.close()

    def test_missing_static_file_protection(self):
        response = self.client.get(
            "/static/nonexistent-file.css"
        )

        self.assertEqual(response.status_code, 404)
        self.assert_security_headers(response)
        self.assert_no_cache(response)

    def test_session_cookie_protection(self):
        response = self.client.get("/")

        cookies = response.headers.getlist(
            "Set-Cookie"
        )

        cookie = next(
            (
                value for value in cookies
                if value.startswith("nexora_session=")
            ),
            None
        )

        self.assertIsNotNone(cookie)
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Lax", cookie)


class TemporaryFileTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)

        self.manager = TemporaryFileManager(
            self.root
        )

    def test_session_directory_isolation(self):

        first = self.manager.session_directory(
            "synthetic-A",
            create=True
        )

        second = self.manager.session_directory(
            "synthetic-B",
            create=True
        )

        self.assertNotEqual(first, second)
        self.assertTrue(first.is_dir())
        self.assertTrue(second.is_dir())

        self.assertEqual(
            first.parent,
            self.manager.root
        )

        self.assertEqual(
            second.parent,
            self.manager.root
        )

    def test_random_temporary_filenames(self):

        first = self.manager.new_file_path(
            "synthetic-A", ".PDF"
        )

        second = self.manager.new_file_path(
            "synthetic-A", ".pdf"
        )

        self.assertNotEqual(first, second)
        self.assertEqual(first.parent, second.parent)

        self.assertIsNotNone(
            re.fullmatch(
                r"[a-f0-9]{32}\.pdf",
                first.name
            )
        )

        self.assertFalse(first.exists())
        self.assertFalse(second.exists())

    def test_filename_without_suffix(self):

        target = self.manager.new_file_path(
            "synthetic-A"
        )

        self.assertIsNotNone(
            re.fullmatch(
                r"[a-f0-9]{32}",
                target.name
            )
        )

    def test_invalid_session_identifiers(self):

        values = [
            None,
            "",
            "../outside",
            "C:/data",
            "session/a",
            "session\\a",
            ".",
            "..",
            123,
            "a" * 129
        ]

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(
                    TemporaryFileError
                ):
                    self.manager.session_directory(
                        value
                    )

    def test_invalid_temporary_filenames(self):

        values = [
            None,
            "",
            "../file.pdf",
            "resume.pdf",
            "C:/file.pdf",
            "folder/file.pdf",
            "folder\\file.pdf"
        ]

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(
                    TemporaryFileError
                ):
                    self.manager.resolve_file(
                        "synthetic-A",
                        value
                    )

    def test_invalid_file_suffixes(self):

        values = [
            None,
            "pdf",
            "../pdf",
            ".pdf.exe",
            ".invalid-extension",
            ".p df"
        ]

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(
                    TemporaryFileError
                ):
                    self.manager.new_file_path(
                        "synthetic-A",
                        value
                    )

    def test_existing_file_resolution(self):

        target = self.manager.new_file_path(
            "synthetic-A",
            ".pdf"
        )

        target.write_bytes(b"synthetic-resume")

        resolved = self.manager.resolve_file(
            "synthetic-A",
            target.name
        )

        self.assertEqual(resolved, target)

        self.assertEqual(
            resolved.read_bytes(),
            b"synthetic-resume"
        )

    def test_directory_as_file_rejected(self):

        target = self.manager.new_file_path(
            "synthetic-A",
            ".pdf"
        )

        target.mkdir()

        with self.assertRaises(
            TemporaryFileError
        ):
            self.manager.resolve_file(
                "synthetic-A",
                target.name
            )

    def test_cleanup_preserves_other_files(self):

        first = self.manager.new_file_path(
            "synthetic-A",
            ".pdf"
        )

        second = self.manager.new_file_path(
            "synthetic-B",
            ".pdf"
        )

        first.write_bytes(b"synthetic-A")
        second.write_bytes(b"synthetic-B")

        reference = self.root / "research.csv"
        reference.write_bytes(b"synthetic-reference")

        self.assertTrue(
            self.manager.cleanup_session(
                "synthetic-A"
            )
        )

        self.assertFalse(first.parent.exists())

        self.assertEqual(
            second.read_bytes(),
            b"synthetic-B"
        )

        self.assertEqual(
            reference.read_bytes(),
            b"synthetic-reference"
        )

    def test_missing_session_cleanup(self):

        self.assertFalse(
            self.manager.cleanup_session(
                "synthetic-missing"
            )
        )

    def test_linked_storage_paths_rejected(self):

        target = self.root / "synthetic-link"

        with patch.object(
            Path,
            "is_symlink",
            return_value=True
        ):
            with self.assertRaises(
                TemporaryFileError
            ):
                self.manager.reject_link(target)

        with patch.object(
            Path,
            "is_symlink",
            return_value=False
        ):
            with patch.object(
                Path,
                "is_junction",
                return_value=True
            ):
                with self.assertRaises(
                    TemporaryFileError
                ):
                    self.manager.reject_link(target)


if __name__ == "__main__":
    unittest.main()