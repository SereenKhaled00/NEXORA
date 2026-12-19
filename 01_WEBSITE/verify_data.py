import argparse
import sys

from app.shared.data_integrity import (
    DataIntegrityError,
    verify_manifest
)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="NEXORA operational data integrity validation"
    )

    parser.add_argument(
        "--data-root",
        required=True,
        help="Directory containing operational data"
    )

    parser.add_argument(
        "--manifest",
        required=True,
        help="Path to the approved data manifest"
    )

    args = parser.parse_args(argv)

    try:
        report = verify_manifest(
            data_root=args.data_root,
            manifest_path=args.manifest
        )

    except (DataIntegrityError, OSError):
        print(
            "Data Integrity Validation: FAIL - "
            "Invalid or unavailable manifest/data directory.",
            file=sys.stderr
        )
        return 1

    print("NEXORA DATA INTEGRITY REPORT")
    print("----------------------------")
    print(f"Data snapshot: {report['data_snapshot']}")
    print(f"Total files: {report['total_files']}")
    print(f"Verified files: {report['verified_files']}")
    print(f"Failed files: {report['failed_files']}")

    for index, result in enumerate(
        report["results"],
        start=1
    ):
        if result["status"] != "verified":
            print(
                f"File {index}: {result['status']}"
            )

    print(
        "Data Integrity Validation:",
        "PASS" if report["passed"] else "FAIL"
    )

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())