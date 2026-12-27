"""Run independent Task 3 generic Skill Gap on fixed examples and optional real snapshots.

Usage from anywhere:
    python run_generic_skill_gap.py --mode sample
    python run_generic_skill_gap.py --mode both
This script never writes to original upstream snapshot inputs or legacy Top-20 outputs.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from generic_skill_gap import (
    calculate_skill_gap, evaluate_pairs, export_summary, export_skill_details,
    load_esco_reference, load_snapshot_profiles,
)

HERE = Path(__file__).resolve().parent
PACKAGE_ROOT = HERE.parent.parent
DATA = PACKAGE_ROOT / "02_FINAL_DATA" / "Task3_Resume_Job_Skill_Gap"
TESTS = PACKAGE_ROOT / "03_TESTS" / "Task3_Resume_Job_Skill_Gap"
FIX = DATA / "Generic_Sample_Inputs"
EXPECTED = DATA / "Generic_Expected_Outputs"
OUT = DATA / "Generic_Outputs"
INPUTS = DATA / "Input_References"


def load_sample_profiles(path, key):
    profiles = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            uid = str(row[key]).strip()
            if uid in profiles:
                raise ValueError(f"Duplicate profile ID: {uid}")
            status = row["evidence_status"].strip()
            uris = json.loads(row["esco_skill_uris_json"])
            profiles[uid] = {"uris": uris, "evidence_status": status}
    return profiles


def read_pairs(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return [{"resume_id": row["resume_id"], "job_id": row["job_id"]} for row in csv.DictReader(fh)]


def assert_expected_results(results, expected_path):
    with expected_path.open(encoding="utf-8-sig", newline="") as fh:
        expected = list(csv.DictReader(fh))
    if len(results) != len(expected):
        raise AssertionError(f"Sample row count changed: {len(results)} != {len(expected)}")
    keys = ["resume_id", "job_id", "resume_skill_count", "job_skill_count",
            "matched_skill_count", "not_evidenced_skill_count", "resume_only_skill_count",
            "job_skill_coverage_pct", "candidate_skill_coverage_pct",
            "jaccard_similarity", "skill_evidence_status", "interpretation"]
    for ix, (row, control) in enumerate(zip(results, expected), start=1):
        for key in keys:
            observed = row[key]
            expected_val = control[key]
            if expected_val == "":
                if observed is not None:
                    raise AssertionError(f"Sample case {ix} {key}: expected undefined, got {observed}")
            elif key.endswith(("coverage_pct", "similarity")):
                if observed is None or abs(float(observed) - float(expected_val)) > 0.00011:
                    raise AssertionError(f"Sample case {ix} {key}: {observed} != {expected_val}")
            elif key.endswith("_count"):
                if observed is None or observed != int(expected_val):
                    raise AssertionError(f"Sample case {ix} {key}: {observed} != {expected_val}")
            elif str(observed) != expected_val:
                raise AssertionError(f"Sample case {ix} {key}: {observed} != {expected_val}")
    return len(expected)


def run_sample():
    resumes = load_sample_profiles(FIX / "sample_resume_profiles.csv", "resume_id")
    jobs = load_sample_profiles(FIX / "sample_job_profiles.csv", "job_id")
    pairs = read_pairs(FIX / "sample_resume_job_pairs.csv")
    reference_path = INPUTS / "clean_skills.csv"
    reference = load_esco_reference(reference_path) if reference_path.is_file() else None
    results = evaluate_pairs(pairs, resumes, jobs, valid_uris=reference)
    checked = assert_expected_results(results, EXPECTED / "sample_expected_skill_gap.csv")
    export_summary(results, OUT / "generic_skill_gap_sample_results.csv")
    export_skill_details(results, OUT / "generic_skill_gap_sample_skill_details.csv")
    print(f"GENERIC SAMPLE: {checked}/{checked} expected-output rows PASS")
    return results


def run_snapshot():
    inputs = [INPUTS / x for x in ["clean_skills.csv", "resume_esco_skill_profiles.csv", "linkedin_esco_job_skill_relations_CONFIRMED.csv"]]
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(f"Merge Task 3 original Input_References before snapshot run: {path}")
    valid = load_esco_reference(inputs[0])
    rp, jp, audit = load_snapshot_profiles(inputs[1], inputs[2], valid)
    pairs = read_pairs(FIX / "real_snapshot_pairs_sample.csv")
    results = evaluate_pairs(pairs, rp, jp, valid_uris=valid)
    export_summary(results, OUT / "generic_skill_gap_real_snapshot_results.csv")
    export_skill_details(results, OUT / "generic_skill_gap_real_snapshot_skill_details.csv")
    TESTS.mkdir(parents=True, exist_ok=True)
    with (TESTS / "generic_skill_gap_input_snapshot_audit.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["metric", "value"])
        writer.writerows(sorted(audit.items()))
        writer.writerow(["tested_sample_pairs", len(results)])
        writer.writerow(["unknown_sample_pairs", sum(r["interpretation"] == "unknown" for r in results)])
    print(f"REAL SNAPSHOT: {len(results)} fixed Resume–Job pairs processed")
    print(f"ESCO reference skills: {len(valid)}")
    print(f"Resume profiles observed: {len(rp)}, job profiles observed: {len(jp)}")
    print(f"General digital competence relationships excluded: {audit.get('job_general_digital_area_excluded', 0)}")
    return results, audit


def main(mode="both"):
    if mode in ("sample", "both"):
        run_sample()
    if mode in ("snapshot", "both"):
        run_snapshot()
    print("Generic Skill-Gap model completed successfully.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["sample", "snapshot", "both"], default="both")
    args = ap.parse_args()
    main(args.mode)
