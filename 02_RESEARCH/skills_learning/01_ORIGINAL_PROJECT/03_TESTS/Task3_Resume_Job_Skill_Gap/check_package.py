"""Task 3 package integrity and saved validation (no notebook rerun)."""
from pathlib import Path
import hashlib, csv

ROOT = Path(__file__).resolve().parents[2]
MAN = ROOT / "02_FINAL_DATA" / "Task3_Resume_Job_Skill_Gap" / "Manifests"

def sha256(p):
    digest = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(b)
    return digest.hexdigest()

for name in ("task3_input_inventory.csv", "task3_output_inventory.csv"):
    with (MAN / name).open(newline="", encoding="utf-8-sig") as f:
        entries = list(csv.DictReader(f))
    for item in entries:
        file = ROOT / item["relative_path"]
        assert file.is_file(), f"Missing: {file}"
        assert file.stat().st_size == int(item["bytes"]), f"Size mismatch: {file}"
        assert sha256(file) == item["sha256"], f"SHA-256 mismatch: {file}"
    print(f"{name}: {len(entries)}/{len(entries)} PASS")

quality = ROOT / "03_TESTS" / "Task3_Resume_Job_Skill_Gap"
with (quality / "final_integration_validation_report.csv").open(newline="", encoding="utf-8-sig") as f:
    records = list(csv.DictReader(f))
assert len(records)==14 and all(r["status"]=="PASS" for r in records)
print("Saved final QA: 14/14 PASS")
print("Task 3 as-delivered package integrity: PASS")
print("Note: Does not establish a full notebook rerun.")
