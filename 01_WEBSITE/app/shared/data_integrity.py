import hashlib
import hmac
import json
import re

from pathlib import Path, PureWindowsPath


class DataIntegrityError(ValueError):
    pass


def calculate_sha256(file_path):
    digest = hashlib.sha256()

    with Path(file_path).open("rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


def resolve_safe_path(data_root, relative_path):

    if not isinstance(relative_path, str):
        raise DataIntegrityError("File path must be a string")

    if not relative_path or "\\" in relative_path:
        raise DataIntegrityError("Invalid relative file path")

    parts = relative_path.split("/")

    for part in parts:
        if (
            part in ("", ".", "..")
            or part.endswith((" ", "."))
            or PureWindowsPath(part).is_reserved()
            or any(
                char in '<>:"|?*'
                or ord(char) < 32
                for char in part
            )
        ):
            raise DataIntegrityError("Unsafe relative file path")

    root = Path(data_root).resolve()
    target = root.joinpath(*parts).resolve()

    if not target.is_relative_to(root):
        raise DataIntegrityError(
            "File path escapes the data directory"
        )

    return target


def load_manifest(manifest_path):

    try:
        manifest = json.loads(
            Path(manifest_path).read_text(
                encoding="utf-8-sig"
            )
        )

    except (OSError, ValueError) as exc:
        raise DataIntegrityError(
            "Unable to read data manifest"
        ) from exc

    if not isinstance(manifest, dict):
        raise DataIntegrityError(
            "Manifest must be a dictionary"
        )

    snapshot = manifest.get("data_snapshot")

    if not isinstance(snapshot, str) or not snapshot.strip():
        raise DataIntegrityError(
            "Manifest requires a data snapshot identifier"
        )

    files = manifest.get("files")

    if not isinstance(files, list) or not files:
        raise DataIntegrityError(
            "Manifest must contain a non-empty file list"
        )

    seen_paths = set()

    for entry in files:

        if not isinstance(entry, dict):
            raise DataIntegrityError(
                "Invalid manifest entry"
            )

        relative_path = entry.get("path")
        expected_hash = entry.get("sha256")

        if (
            not isinstance(relative_path, str)
            or not relative_path.strip()
        ):
            raise DataIntegrityError(
                "Manifest entry requires a file path"
            )

        if (
            not isinstance(expected_hash, str)
            or re.fullmatch(
                r"[a-fA-F0-9]{64}",
                expected_hash
            ) is None
        ):
            raise DataIntegrityError(
                "Invalid SHA-256 fingerprint"
            )

        normalized_path = relative_path.casefold()

        if normalized_path in seen_paths:
            raise DataIntegrityError(
                "Duplicate manifest file path"
            )

        seen_paths.add(normalized_path)

    return manifest


def verify_manifest(data_root, manifest_path):

    root = Path(data_root).resolve()

    if not root.is_dir():
        raise DataIntegrityError(
            "Data directory does not exist"
        )

    manifest = load_manifest(manifest_path)

    results = []

    for entry in manifest["files"]:

        relative_path = entry["path"]
        expected_hash = entry["sha256"].lower()

        target = resolve_safe_path(
            root,
            relative_path
        )

        actual_hash = None

        try:

            if not target.exists():
                status = "missing"

            elif not target.is_file():
                status = "invalid_file"

            else:
                actual_hash = calculate_sha256(target)

                if hmac.compare_digest(
                    actual_hash,
                    expected_hash
                ):
                    status = "verified"

                else:
                    status = "hash_mismatch"

        except OSError:
            status = "read_error"

        results.append({
            "path": relative_path,
            "expected_sha256": expected_hash,
            "actual_sha256": actual_hash,
            "status": status
        })

    verified = sum(
        result["status"] == "verified"
        for result in results
    )

    return {
        "data_snapshot": manifest["data_snapshot"],
        "total_files": len(results),
        "verified_files": verified,
        "failed_files": len(results) - verified,
        "passed": verified == len(results),
        "results": results
    }