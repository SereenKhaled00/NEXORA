import hashlib
import json
import subprocess
import sys
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CLI_PATH = PROJECT_ROOT / "verify_data.py"

TEMPLATE_PATH = (
    PROJECT_ROOT
    / "docs"
    / "templates"
    / "data_manifest.template.json"
)


class VerifyDataCommandTests(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)

        self.data_root = self.root / "data"
        self.data_root.mkdir()

        self.content = b"synthetic test content"

        self.sample = self.data_root / "sample.txt"
        self.sample.write_bytes(self.content)

        self.manifest_path = self.root / "manifest.json"

        self.digest = hashlib.sha256(
            self.content
        ).hexdigest()

        self.manifest = {
            "data_snapshot": "synthetic_test",
            "files": [
                {
                    "path": "sample.txt",
                    "sha256": self.digest
                }
            ]
        }

        self.write_manifest()

    def write_manifest(self):
        self.manifest_path.write_text(
            json.dumps(self.manifest),
            encoding="utf-8"
        )

    def run_command(self, manifest_path=None):
        return subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--data-root",
                str(self.data_root),
                "--manifest",
                str(manifest_path or self.manifest_path)
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False
        )

    def test_valid_data_passes(self):
        result = self.run_command()

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            "Data Integrity Validation: PASS",
            result.stdout
        )
        self.assertIn("Verified files: 1", result.stdout)

        self.assertEqual(
            self.sample.read_bytes(),
            self.content
        )

    def test_modified_file_fails(self):
        self.sample.write_bytes(b"modified content")

        result = self.run_command()

        self.assertEqual(result.returncode, 1)
        self.assertIn("hash_mismatch", result.stdout)

    def test_missing_file_fails(self):
        self.sample.unlink()

        result = self.run_command()

        self.assertEqual(result.returncode, 1)
        self.assertIn("missing", result.stdout)

    def test_invalid_manifest_fails(self):
        self.manifest_path.write_text(
            "invalid json",
            encoding="utf-8"
        )

        result = self.run_command()

        self.assertEqual(result.returncode, 1)
        self.assertIn(
            "Data Integrity Validation: FAIL",
            result.stderr
        )

    def test_unsafe_path_rejected(self):
        self.manifest["files"][0]["path"] = (
            "../outside.txt"
        )

        self.write_manifest()

        result = self.run_command()

        self.assertEqual(result.returncode, 1)
        self.assertIn(
            "Data Integrity Validation: FAIL",
            result.stderr
        )

    def test_unfilled_template_rejected(self):
        self.assertTrue(TEMPLATE_PATH.is_file())

        result = self.run_command(TEMPLATE_PATH)

        self.assertEqual(result.returncode, 1)
        self.assertIn(
            "Data Integrity Validation: FAIL",
            result.stderr
        )

    def test_file_contents_not_printed(self):
        result = self.run_command()

        combined = result.stdout + result.stderr

        self.assertEqual(result.returncode, 0)
        self.assertNotIn(
            self.content.decode("utf-8"),
            combined
        )


if __name__ == "__main__":
    unittest.main()