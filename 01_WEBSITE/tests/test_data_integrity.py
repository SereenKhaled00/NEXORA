import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from app.shared.data_integrity import (
    DataIntegrityError,
    calculate_sha256,
    resolve_safe_path,
    load_manifest,
    verify_manifest
)


class DataIntegrityTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.data_root = self.root / "data"
        self.data_root.mkdir()

        self.file_path = self.data_root / "test.csv"
        self.file_path.write_bytes(b"synthetic-data")

        self.manifest_path = self.root / "manifest.json"

        self.manifest = {
            "data_snapshot": "synthetic-test-snapshot",
            "files": [
                {
                    "path": "test.csv",
                    "sha256": calculate_sha256(
                        self.file_path
                    )
                }
            ]
        }

        self.write_manifest(self.manifest)

    def write_manifest(self, manifest):
        self.manifest_path.write_text(
            json.dumps(manifest),
            encoding="utf-8"
        )

    def test_sha256_known_value(self):
        self.file_path.write_bytes(b"abc")

        self.assertEqual(
            calculate_sha256(self.file_path),
            "ba7816bf8f01cfea414140de5dae2223"
            "b00361a396177a9cb410ff61f20015ad"
        )

    def test_safe_relative_path(self):
        result = resolve_safe_path(
            self.data_root,
            "jobs/recommendations.csv"
        )

        self.assertEqual(
            result,
            self.data_root.resolve()
            / "jobs"
            / "recommendations.csv"
        )

    def test_unsafe_paths_rejected(self):
        paths = [
            "../secret.txt",
            "/outside.txt",
            "C:/secret.txt",
            "jobs/../../secret.txt",
            "CON.txt",
            "jobs//file.csv",
            "jobs\\file.csv",
            "jobs/./file.csv",
            "jobs/file.csv.",
            "jobs/file.csv ",
            "",
            None
        ]

        for path in paths:
            with self.subTest(path=path):
                with self.assertRaises(DataIntegrityError):
                    resolve_safe_path(
                        self.data_root,
                        path
                    )

    def test_valid_manifest_loading(self):
        self.assertEqual(
            load_manifest(self.manifest_path),
            self.manifest
        )

    def test_invalid_json_rejected(self):
        self.manifest_path.write_text(
            "{invalid-json",
            encoding="utf-8"
        )

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_missing_manifest_rejected(self):
        self.manifest_path.unlink()

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_missing_snapshot_rejected(self):
        del self.manifest["data_snapshot"]

        self.write_manifest(self.manifest)

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_empty_file_list_rejected(self):
        self.manifest["files"] = []

        self.write_manifest(self.manifest)

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_invalid_hash_rejected(self):
        self.manifest["files"][0]["sha256"] = (
            "invalid-hash"
        )

        self.write_manifest(self.manifest)

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_duplicate_paths_rejected(self):
        duplicate = self.manifest["files"][0].copy()

        self.manifest["files"].append(duplicate)

        self.write_manifest(self.manifest)

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_case_insensitive_duplicates_rejected(self):
        duplicate = self.manifest["files"][0].copy()
        duplicate["path"] = "TEST.CSV"

        self.manifest["files"].append(duplicate)

        self.write_manifest(self.manifest)

        with self.assertRaises(DataIntegrityError):
            load_manifest(self.manifest_path)

    def test_complete_integrity_verification(self):
        result = verify_manifest(
            self.data_root,
            self.manifest_path
        )

        self.assertTrue(result["passed"])
        self.assertEqual(result["total_files"], 1)
        self.assertEqual(result["verified_files"], 1)
        self.assertEqual(result["failed_files"], 0)
        self.assertEqual(
            result["results"][0]["status"],
            "verified"
        )

    def test_modified_file_detection(self):
        self.file_path.write_bytes(b"modified-data")

        result = verify_manifest(
            self.data_root,
            self.manifest_path
        )

        self.assertFalse(result["passed"])
        self.assertEqual(result["failed_files"], 1)
        self.assertEqual(
            result["results"][0]["status"],
            "hash_mismatch"
        )

    def test_missing_file_detection(self):
        self.file_path.unlink()

        result = verify_manifest(
            self.data_root,
            self.manifest_path
        )

        self.assertFalse(result["passed"])
        self.assertEqual(result["failed_files"], 1)
        self.assertEqual(
            result["results"][0]["status"],
            "missing"
        )

    def test_directory_instead_of_file(self):
        self.file_path.unlink()
        self.file_path.mkdir()

        result = verify_manifest(
            self.data_root,
            self.manifest_path
        )

        self.assertFalse(result["passed"])
        self.assertEqual(
            result["results"][0]["status"],
            "invalid_file"
        )

    def test_file_read_error(self):
        with patch(
            "app.shared.data_integrity.calculate_sha256",
            side_effect=OSError("Synthetic read error")
        ):
            result = verify_manifest(
                self.data_root,
                self.manifest_path
            )

        self.assertFalse(result["passed"])
        self.assertEqual(
            result["results"][0]["status"],
            "read_error"
        )

    def test_missing_data_directory(self):
        with self.assertRaises(DataIntegrityError):
            verify_manifest(
                self.root / "missing-directory",
                self.manifest_path
            )

    def test_unsafe_manifest_path_rejected(self):
        self.manifest["files"][0]["path"] = (
            "../outside.csv"
        )

        self.write_manifest(self.manifest)

        with self.assertRaises(DataIntegrityError):
            verify_manifest(
                self.data_root,
                self.manifest_path
            )

    def test_mixed_verification_results(self):
        self.manifest["files"].append({
            "path": "missing.csv",
            "sha256": "a" * 64
        })

        self.write_manifest(self.manifest)

        result = verify_manifest(
            self.data_root,
            self.manifest_path
        )

        self.assertFalse(result["passed"])
        self.assertEqual(result["total_files"], 2)
        self.assertEqual(result["verified_files"], 1)
        self.assertEqual(result["failed_files"], 1)

    def test_verification_preserves_file_content(self):
        original_content = self.file_path.read_bytes()
        original_manifest = self.manifest_path.read_bytes()

        verify_manifest(
            self.data_root,
            self.manifest_path
        )

        self.assertEqual(
            self.file_path.read_bytes(),
            original_content
        )

        self.assertEqual(
            self.manifest_path.read_bytes(),
            original_manifest
        )


if __name__ == "__main__":
    unittest.main()