
import argparse
import csv
import hashlib
from pathlib import Path
from collections import Counter
from itertools import combinations

from openpyxl import load_workbook


FIELDS = (
    "phrase_is_skill",
    "accepted_mapping_correct",
    "ambiguous_candidate_supported",
    "unmapped_reason",
)

EXPECTED_AGREEMENT = {
    ("A", "B"): 145,
    ("A", "C"): 146,
    ("B", "C"): 160,
}

EXPECTED_FIELD_AGREEMENT = {
    ("A", "B"): (155, 198, 198, 146),
    ("A", "C"): (165, 198, 198, 147),
    ("B", "C"): (168, 198, 198, 160),
}

EXPECTED_HASHES = {
    "A": "bdaa7086c76d734043cdb2c3afeb97501308ebda8f7099b51a733bb85a701c6d",
    "B": "4111ca2e2828616995006b7ef787b1a21d3098c61890ba3db285e5ed0e61eb47",
    "C": "9418a67c1354520287e13767e74a777babc59203d2f28f6838f25f0058a5bbed",
    "sample": "f1fafcdd9c2adbc699a4fbf78b9dc2594cabf07907676694e3a07a43be157c4d",
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(value):
    if value is None:
        return ""
    return str(value).strip().upper()


def read_evaluation(path):
    wb = load_workbook(
        path,
        read_only=True,
        data_only=True,
    )

    try:
        ws = wb["Evaluation_Data"]

        rows = [
            row
            for row in ws.iter_rows(values_only=True)
            if any(value is not None for value in row)
        ]

        headers = list(rows[0])

        require(
            len(headers) == len(set(headers)),
            "Duplicate headers detected",
        )

        require(
            all(field in headers for field in ("ID", *FIELDS)),
            "Required columns missing",
        )

        return [
            dict(zip(headers, row))
            for row in rows[1:]
        ]

    finally:
        wb.close()


def main():
    parser = argparse.ArgumentParser(
        description="AUD-09 inter-version agreement validation"
    )

    parser.add_argument(
        "--versions-dir",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--sample",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    paths = {
        version: args.versions_dir
        / f"ESCO_Evaluation_200_Version_{version}.xlsx"
        for version in ("A", "B", "C")
    }

    paths["sample"] = args.sample

    before = {
        key: sha256(path)
        for key, path in paths.items()
    }

    require(
        before == EXPECTED_HASHES,
        "Input SHA256 mismatch",
    )

    print("INPUT HASH INTEGRITY: 4/4 PASS")

    with args.sample.open(
        encoding="utf-8-sig",
        newline="",
    ) as f:
        sample = list(csv.DictReader(f))

    require(len(sample) == 200, "Invalid sample size")

    for field in ("sample_id", "phrase_id"):
        values = [r[field].strip() for r in sample]

        require(
            all(values) and len(set(values)) == 200,
            f"Invalid {field} values",
        )

    expected_ids = [
        normalize(r["ID"]) for r in sample
    ]

    print("SOURCE SAMPLE: 200/200 PASS")

    versions = {}

    for version in ("A", "B", "C"):
        records = read_evaluation(paths[version])

        require(
            len(records) == 200,
            f"Invalid record count: {version}",
        )

        actual_ids = [
            normalize(r["ID"]) for r in records
        ]

        require(
            actual_ids == expected_ids,
            f"ID sequence mismatch: {version}",
        )

        versions[version] = [
            tuple(normalize(r[f]) for f in FIELDS)
            for r in records
        ]

        print(f"VERSION {version}: 200/200 RECORDS PASS")
        print(f"VERSION {version}: ID SEQUENCE PASS")

    repeated_ids = sum(
        count - 1
        for count in Counter(expected_ids).values()
        if count > 1
    )

    print(f"REPEATED RESUME ID OCCURRENCES: {repeated_ids}")

    overall_checks = []
    field_checks = []

    print("\nPAIRWISE INTER-VERSION AGREEMENT")

    for a, b in combinations(("A", "B", "C"), 2):
        left = versions[a]
        right = versions[b]

        agreed = sum(
            x == y for x, y in zip(left, right)
        )

        passed = agreed == EXPECTED_AGREEMENT[(a, b)]
        overall_checks.append(passed)

        print(
            f"{a} vs {b}: "
            f"{agreed}/200 ({agreed / 2:.2f}%) "
            f"{'PASS' if passed else 'FAIL'}"
        )

        for i, field in enumerate(FIELDS):
            count = sum(
                x[i] == y[i]
                for x, y in zip(left, right)
            )

            passed = (
                count == EXPECTED_FIELD_AGREEMENT[(a, b)][i]
            )

            field_checks.append(passed)

            print(
                f"  {field}: "
                f"{count}/200 ({count / 2:.2f}%) "
                f"{'PASS' if passed else 'FAIL'}"
            )

    unanimous = sum(
        a == b == c
        for a, b, c in zip(
            versions["A"],
            versions["B"],
            versions["C"],
        )
    )

    disputed = 200 - unanimous

    overall_checks.extend([
        unanimous == 129,
        disputed == 71,
    ])

    print("\nTHREE-VERSION AGREEMENT")
    print(f"UNANIMOUS: {unanimous}/200 ({unanimous / 2:.2f}%)")
    print(f"DISPUTED: {disputed}/200 ({disputed / 2:.2f}%)")

    after = {
        key: sha256(path)
        for key, path in paths.items()
    }

    require(
        before == after,
        "Input files modified",
    )

    print("\nINPUT FILES PRESERVED: 4/4 PASS")

    print(
        f"AGREEMENT METRIC VALIDATION: "
        f"{sum(overall_checks)}/5"
    )

    print(
        f"FIELD-LEVEL METRIC VALIDATION: "
        f"{sum(field_checks)}/12"
    )

    require(
        all(overall_checks) and all(field_checks),
        "Agreement metric validation failed",
    )

    print("INTER-VERSION AGREEMENT RECALCULATION: PASS")


if __name__ == "__main__":
    main()
