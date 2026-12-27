
import argparse
import csv
import hashlib
from pathlib import Path
from collections import Counter

from openpyxl import load_workbook


EXPECTED_HASH = (
    "1b0b940f5f0672392afd02f994315cee23"
    "fb7b1177fc96eae6324eb24d4c0e65"
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Export AUD-09 final evaluation metrics"
    )

    parser.add_argument(
        "--workbook",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    before = sha256(args.workbook)

    require(
        before == EXPECTED_HASH,
        "Final workbook SHA256 mismatch",
    )

    print("FINAL WORKBOOK HASH: PASS")

    wb = load_workbook(
        args.workbook,
        read_only=True,
        data_only=True,
    )

    try:
        ws = wb["Evaluation_Data"]

        rows = [
            row for row in ws.iter_rows(values_only=True)
            if any(value is not None for value in row)
        ]

        headers = list(rows[0])

        require(
            len(headers) == len(set(headers)),
            "Duplicate headers",
        )

        records = [
            dict(zip(headers, row))
            for row in rows[1:]
        ]

    finally:
        wb.close()

    require(len(records) == 200, "Invalid record count")

    for field in ("sample_id", "phrase_id"):
        values = [r[field] for r in records]

        require(
            all(values) and len(set(values)) == 200,
            f"Invalid identifiers: {field}",
        )

    print("RECORD COMPLETENESS: 200/200 PASS")
    print("IDENTIFIER INTEGRITY: PASS")

    expected = {
        "phrase_is_skill": {
            "YES": 159,
            "NO": 25,
            "UNCERTAIN": 16,
        },
        "accepted_mapping_correct": {
            "YES": 20,
            "NO": 4,
            "NA": 176,
        },
        "ambiguous_candidate_supported": {
            "YES": 5,
            "NA": 195,
        },
        "unmapped_reason": {
            "VALID_SKILL_NO_EXACT_ALIAS": 130,
            "NON_SKILL": 17,
            "FRAGMENT_OR_NOISE": 8,
            "UNCERTAIN": 16,
            "NA": 29,
        },
        "decision_source": {
            "B_Retained": 181,
            "A_Adopted": 3,
            "C_Adopted": 12,
            "Adjudicated_Correction": 4,
        },
    }

    counts = {}

    for field, expected_counts in expected.items():

        actual = Counter(
            r[field] for r in records
        )

        require(
            actual == Counter(expected_counts),
            f"Distribution mismatch: {field}",
        )

        counts[field] = actual

        print(f"DISTRIBUTION {field}: PASS")

    metrics = []

    def add(category, metric, numerator, denominator):
        require(
            denominator > 0,
            f"Invalid denominator: {metric}",
        )

        metrics.append({
            "category": category,
            "metric": metric,
            "numerator": numerator,
            "denominator": denominator,
            "percentage": (
                f"{numerator / denominator * 100:.2f}"
            ),
        })

    skill = counts["phrase_is_skill"]
    accepted = counts["accepted_mapping_correct"]
    ambiguous = counts["ambiguous_candidate_supported"]
    unmapped = counts["unmapped_reason"]

    accepted_total = 200 - accepted["NA"]
    ambiguous_total = 200 - ambiguous["NA"]
    unmapped_total = 200 - unmapped["NA"]

    require(
        (accepted_total, ambiguous_total, unmapped_total)
        == (24, 5, 171),
        "Mapping status distribution mismatch",
    )

    for record in records:

        applicable = sum(
            record[field] != "NA"
            for field in (
                "accepted_mapping_correct",
                "ambiguous_candidate_supported",
                "unmapped_reason",
            )
        )

        require(
            applicable == 1,
            "Invalid assessment applicability",
        )

    print("MAPPING STATUS DISTRIBUTION: PASS")
    print("ASSESSMENT APPLICABILITY: 200/200 PASS")

    add("Mapping", "Accepted coverage", accepted_total, 200)
    add("Mapping", "Ambiguous coverage", ambiguous_total, 200)
    add("Mapping", "Unmapped rate", unmapped_total, 200)

    add(
        "Mapping",
        "Any-candidate coverage",
        accepted_total + ambiguous_total,
        200,
    )

    for label in ("YES", "NO", "UNCERTAIN"):
        add(
            "Phrase validity",
            label,
            skill[label],
            200,
        )

    determinate = accepted["YES"] + accepted["NO"]

    add(
        "Accepted semantic assessment",
        "AI-assisted contextual precision",
        accepted["YES"],
        determinate,
    )

    add(
        "Accepted semantic assessment",
        "Incorrect accepted mappings",
        accepted["NO"],
        accepted_total,
    )

    add(
        "Accepted semantic assessment",
        "Uncertain accepted mappings",
        accepted["UNCERTAIN"],
        accepted_total,
    )

    add(
        "Accepted semantic assessment",
        "Unresolved-judgment lower bound",
        accepted["YES"],
        accepted_total,
    )

    add(
        "Accepted semantic assessment",
        "Unresolved-judgment upper bound",
        accepted["YES"] + accepted["UNCERTAIN"],
        accepted_total,
    )

    for label in ("YES", "NO", "UNCERTAIN"):
        add(
            "Ambiguous candidate support",
            label,
            ambiguous[label],
            ambiguous_total,
        )

    for label in (
        "VALID_SKILL_NO_EXACT_ALIAS",
        "NON_SKILL",
        "FRAGMENT_OR_NOISE",
        "UNCERTAIN",
        "OTHER",
    ):
        add(
            "Unmapped reason",
            label,
            unmapped[label],
            unmapped_total,
        )

    for label, count in counts["decision_source"].items():
        add(
            "Adjudication",
            label,
            count,
            200,
        )

    require(
        len(metrics) == 24,
        "Unexpected metric count",
    )

    require(
        sha256(args.workbook) == before,
        "Final workbook was modified",
    )

    print("\nFINAL WORKBOOK PRESERVED: PASS")

    columns = [
        "category",
        "metric",
        "numerator",
        "denominator",
        "percentage",
    ]

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Exclusive creation prevents accidental overwriting.
    with args.output.open(
        "x",
        encoding="utf-8-sig",
        newline="",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=columns,
        )

        writer.writeheader()
        writer.writerows(metrics)

    with args.output.open(
        encoding="utf-8-sig",
        newline="",
    ) as f:
        exported = list(csv.DictReader(f))

    expected_export = [
        {key: str(value) for key, value in row.items()}
        for row in metrics
    ]

    require(
        exported == expected_export,
        "Exported metrics content mismatch",
    )

    print("\nFINAL EVALUATION METRICS")

    for row in metrics:
        print(
            f"{row['category']} | "
            f"{row['metric']}: "
            f"{row['numerator']}/"
            f"{row['denominator']} "
            f"({row['percentage']}%)"
        )

    print("\nDISTRIBUTION VALIDATION: 5/5 PASS")
    print("METRICS EXPORT: 24/24 PASS")
    print("FINAL RESULTS EXPORT: PASS")


if __name__ == "__main__":
    main()
