
import csv
import hashlib
import re
from pathlib import Path
from collections import Counter, defaultdict

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent.parent

SAMPLING = ROOT / "01_Sampling_Evidence"

PATHS = {
    "final": (
        ROOT / "04_Final_Adjudicated_Evaluation"
        / "ESCO_Adjudicated_Evaluation_200_FINAL.xlsx"
    ),
    "sample": SAMPLING / "frozen_raw_sample_200.csv",
    "normalization": SAMPLING / "normalization_results_200.csv",
    "candidates": SAMPLING / "candidate_reference_details.csv",
}

EXPECTED_HASHES = {
    "final": "1b0b940f5f0672392afd02f994315cee23fb7b1177fc96eae6324eb24d4c0e65",
    "sample": "f1fafcdd9c2adbc699a4fbf78b9dc2594cabf07907676694e3a07a43be157c4d",
    "normalization": "badba3470542125c4ba8599bf1beed1daab50e50215c6c990616f6f9d3715a74",
    "candidates": "c90575e811e2c922d1ecdcc8e9b32b273b0fcc762274d15cf28541acd3a36623",
}

URI_PATTERN = re.compile(
    r"https?://data\.europa\.eu/esco/skill/"
    r"[0-9a-fA-F-]{36}"
)

JUDGMENTS = {"YES", "NO", "UNCERTAIN"}

UNMAPPED_REASONS = {
    "NON_SKILL",
    "VALID_SKILL_NO_EXACT_ALIAS",
    "FRAGMENT_OR_NOISE",
    "UNCERTAIN",
    "OTHER",
}

DECISION_SOURCES = {
    "B_Retained",
    "A_Adopted",
    "C_Adopted",
    "Adjudicated_Correction",
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(csv.DictReader(f))


def index_records(records, field):
    values = [r[field] for r in records]

    require(
        all(values) and len(set(values)) == len(records),
        f"Invalid unique identifiers: {field}",
    )

    return {r[field]: r for r in records}


def main():

    before = {
        key: sha256(path)
        for key, path in PATHS.items()
    }

    require(
        before == EXPECTED_HASHES,
        "Input hash mismatch",
    )

    print("INPUT HASH INTEGRITY: 4/4 PASS")

    sample = read_csv(PATHS["sample"])
    normalization = read_csv(PATHS["normalization"])
    candidates = read_csv(PATHS["candidates"])

    require(len(sample) == 200, "Invalid sample size")
    require(len(normalization) == 200, "Invalid normalization size")
    require(len(candidates) == 34, "Invalid candidate count")

    sample_index = index_records(sample, "sample_id")
    norm_index = index_records(normalization, "sample_id")

    index_records(sample, "phrase_id")
    index_records(normalization, "phrase_id")

    candidate_index = defaultdict(set)

    for row in candidates:
        sid = row["sample_id"]
        uri = row["candidate_uri"]

        require(sid in sample_index, "Unknown candidate sample ID")
        require(URI_PATTERN.fullmatch(uri), "Invalid reference URI")

        require(
            uri not in candidate_index[sid],
            "Duplicate candidate reference",
        )

        candidate_index[sid].add(uri)

    wb = load_workbook(
        PATHS["final"],
        read_only=True,
        data_only=True,
    )

    try:
        expected_sheets = {
            "Evaluation_Data",
            "Summary",
            "Change_Log",
            "QA_Checks",
            "Correction_Log",
        }

        require(
            set(wb.sheetnames) == expected_sheets,
            "Unexpected workbook sheets",
        )

        rows = [
            row
            for row in wb["Evaluation_Data"].iter_rows(
                values_only=True
            )
            if any(value is not None for value in row)
        ]

        headers = list(rows[0])

        require(
            len(headers) == len(set(headers)),
            "Duplicate workbook headers",
        )

        records = [
            dict(zip(headers, row))
            for row in rows[1:]
        ]

    finally:
        wb.close()

    require(len(records) == 200, "Invalid evaluation size")

    final_index = index_records(records, "sample_id")
    index_records(records, "phrase_id")

    require(
        set(final_index) == set(sample_index) == set(norm_index),
        "Sample membership mismatch",
    )

    print("WORKBOOK SHEETS: 5/5 PASS")
    print("SAMPLE MEMBERSHIP: 200/200 PASS")
    print("IDENTIFIER UNIQUENESS: PASS")

    statuses = Counter()
    supported_uris = 0
    supported_records = 0

    for sid, record in final_index.items():

        raw = sample_index[sid]
        norm = norm_index[sid]

        for field in ("phrase_id", "ID"):
            require(
                str(record[field]) == str(raw[field]),
                f"Final identity mismatch: {sid} {field}",
            )

        for field in (
            "phrase_id",
            "ID",
            "category_metadata",
            "line_no",
            "raw_phrase",
            "n_words",
        ):
            require(
                raw[field] == norm[field],
                f"Source mismatch: {sid} {field}",
            )

        status = norm["mapping_status"].strip().upper()
        statuses[status] += 1

        skill = record["phrase_is_skill"]
        accepted = record["accepted_mapping_correct"]
        ambiguous = record["ambiguous_candidate_supported"]
        reason = record["unmapped_reason"]
        uri = record["supported_candidate_uri"]

        require(skill in JUDGMENTS, f"Invalid skill judgment: {sid}")

        require(
            record["decision_source"] in DECISION_SOURCES,
            f"Invalid decision source: {sid}",
        )

        require(
            str(record["notes"] or "").strip(),
            f"Missing assessment notes: {sid}",
        )

        expected_candidates = set(
            URI_PATTERN.findall(norm["candidate_uris"] or "")
        )

        require(
            expected_candidates == candidate_index[sid],
            f"Candidate reference mismatch: {sid}",
        )

        require(
            len(expected_candidates) == int(norm["candidate_count"]),
            f"Candidate count mismatch: {sid}",
        )

        if status == "ACCEPTED":

            require(
                accepted in JUDGMENTS
                and ambiguous == "NA"
                and reason == "NA",
                f"Accepted applicability error: {sid}",
            )

        elif status == "AMBIGUOUS":

            require(
                ambiguous in JUDGMENTS
                and accepted == "NA"
                and reason == "NA",
                f"Ambiguous applicability error: {sid}",
            )

        elif status == "UNMAPPED":

            require(
                reason in UNMAPPED_REASONS
                and accepted == "NA"
                and ambiguous == "NA",
                f"Unmapped applicability error: {sid}",
            )

        else:
            raise RuntimeError(f"Unknown mapping status: {sid}")

        require(
            not (
                skill == "NO"
                and (accepted == "YES" or ambiguous == "YES")
            ),
            f"Contradictory semantic judgments: {sid}",
        )

        if ambiguous == "YES":

            uris = [
                value.strip()
                for value in str(uri).split(";")
            ]

            require(
                all(URI_PATTERN.fullmatch(u) for u in uris),
                f"Invalid supported URI: {sid}",
            )

            require(
                len(uris) == len(set(uris)),
                f"Duplicate supported URI: {sid}",
            )

            require(
                set(uris).issubset(expected_candidates),
                f"Unsupported candidate reference: {sid}",
            )

            supported_records += 1
            supported_uris += len(uris)

        else:

            require(
                uri == "NA",
                f"Unexpected supported URI: {sid}",
            )

    require(
        statuses == Counter({
            "ACCEPTED": 24,
            "AMBIGUOUS": 5,
            "UNMAPPED": 171,
        }),
        "Original mapping status distribution mismatch",
    )

    require(
        supported_records == 5 and supported_uris == 5,
        "Supported candidate distribution mismatch",
    )

    print("FINAL RECORD IDENTITY: 200/200 PASS")
    print("RAW SAMPLE TRACEABILITY: 200/200 PASS")
    print("ORIGINAL MAPPING STATUS: 200/200 PASS")
    print("CANDIDATE REFERENCE TRACEABILITY: 200/200 PASS")
    print("RUBRIC AND LOGICAL CONSISTENCY: 200/200 PASS")
    print("SUPPORTED AMBIGUOUS RECORDS: 5/5 PASS")
    print("SUPPORTED CANDIDATE URIS: 5/5 PASS")

    after = {
        key: sha256(path)
        for key, path in PATHS.items()
    }

    require(before == after, "Input files modified")

    print("INPUT FILES PRESERVED: 4/4 PASS")
    print("VALIDATION ERRORS: 0")
    print("FINAL EVALUATION QA: PASS")


if __name__ == "__main__":
    main()
