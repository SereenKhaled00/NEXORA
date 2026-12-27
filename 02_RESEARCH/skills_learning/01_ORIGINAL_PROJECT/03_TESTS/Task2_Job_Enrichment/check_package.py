"""Verify the Task 2 delivery package without rerunning the notebook."""
from pathlib import Path
import csv
import hashlib


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


PACKAGE_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_DIR = PACKAGE_ROOT / "02_FINAL_DATA" / "Task2_Job_Enrichment" / "Manifests"

for inventory in ("task2_input_inventory.csv", "task2_output_inventory.csv"):
    with (MANIFEST_DIR / inventory).open(encoding="utf-8-sig", newline="") as file:
        entries = list(csv.DictReader(file))
    for row in entries:
        candidate = PACKAGE_ROOT / row["relative_path"]
        assert candidate.is_file(), f"Missing: {candidate}"
        assert candidate.stat().st_size == int(row["bytes"]), f"Wrong size: {candidate}"
        assert sha256(candidate) == row["sha256"], f"Wrong SHA-256: {candidate}"
    print(f"{inventory}: {len(entries)}/{len(entries)} VERIFIED")

quality = PACKAGE_ROOT / "03_TESTS" / "Task2_Job_Enrichment" / "job_recommendation_enrichment_quality_report.csv"
with quality.open(encoding="utf-8-sig", newline="") as file:
    qa = list(csv.DictReader(file))
assert len(qa) == 14 and all(row["status"] == "PASS" for row in qa)
print("Job Enrichment QA: 14/14 PASS")
official = PACKAGE_ROOT / "03_TESTS" / "Task2_Job_Enrichment" / "Job_Skills" / "job_esco_skill_validation_qa_report.csv"
with official.open(encoding="utf-8-sig", newline="") as file:
    official_qa = list(csv.DictReader(file))
assert len(official_qa) == 17 and all(row["status"] == "PASS" for row in official_qa)
print("Official Job–ESCO Skill QA: 17/17 PASS")

sample = PACKAGE_ROOT / "03_TESTS" / "Task2_Job_Enrichment" / "Job_Skills" / "fixed_sample_validation_report.csv"
with sample.open(encoding="utf-8-sig", newline="") as file:
    sample_qa = list(csv.DictReader(file))
assert len(sample_qa) == 12 and all(row["status"] == "PASS" for row in sample_qa)
print("Fixed sample expected-output validation: 12/12 PASS")
print("Task 2 package check: PASS")
