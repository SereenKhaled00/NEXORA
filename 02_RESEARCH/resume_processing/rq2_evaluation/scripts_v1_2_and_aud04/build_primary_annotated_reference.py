"""Build the RQ2 Primary-Annotated Reference (Protocol v2.1 amendment). It is NOT an adjudicated ground truth.

* Each of the 120 resumes takes the labels of its PRIMARY annotator (Layan or Salma), unchanged.
* The 36 second reviews are not used here: they are used only for agreement and sensitivity analysis.
* adjudication_status = primary_annotated (no adjudication was done), adjudicator_id = primary_annotator (<name>),
  adjudication_notes = the annotator's review_notes. See protocol/PROTOCOL_v2_1_AMENDMENT.md.

Run from this folder:  python build_primary_annotated_reference.py
"""
import csv
from pathlib import Path

T = Path(__file__).resolve().parent.parent
R = T / "reviewer_annotations"
FIELDS = ("skills", "education_level", "job_titles", "dates", "employment_records", "summary_present")


def load(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


primary = load(R / "Layan_FIRST_REVIEW_60.csv") + load(R / "Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_FIRST_REVIEW_60.csv")
template = load(T / "ground_truth" / "FINAL_GROUND_TRUTH_TEMPLATE_120.csv")
by_id = {r["resume_id"]: r for r in primary}
assert len(by_id) == 120 and set(by_id) == {r["resume_id"] for r in template}
cols = list(template[0].keys())
rows = []
for t in template:
    p = by_id[t["resume_id"]]
    row = {"resume_id": t["resume_id"]}
    for f in FIELDS:
        row["gt_" + f], row["status_" + f] = p["gt_" + f], p["status_" + f]
    row.update({"adjudication_status": "primary_annotated", "adjudicator_id": f"primary_annotator ({p['reviewer_id']})",
                "adjudication_notes": p.get("review_notes", "")})
    rows.append(row)
out = T / "ground_truth" / "PRIMARY_ANNOTATED_REFERENCE_120.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
print("written", out.name, len(rows), "rows | by annotator:", {r: sum(p["reviewer_id"] == r for p in primary) for r in ("Layan", "Salma")})
