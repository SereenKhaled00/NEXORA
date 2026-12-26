"""Error analysis of the RQ2 results by field and by resume type (category), plus a reference-sensitivity check.

Inputs : results/provisional_primary_reviewer/RQ2_RESULTS_STRICT_v2.json and FIELD_ERRORS_BY_RESUME.csv,
         the reviewer files and the frozen predictions.
Outputs: results/provisional_primary_reviewer/
           TABLE_FIELD_METRICS.csv, TABLE_FIELD_BY_CATEGORY.csv, TOP_SKILL_ERRORS.csv, REFERENCE_SENSITIVITY_36.csv
Run from this folder:  python summarize_rq2_results.py
"""
import csv
import json
from collections import Counter
from pathlib import Path

from rq2_shared_v2 import FIELDS, UNJUDGEABLE, compare_items, scores

T = Path(__file__).resolve().parent.parent
OUT = T / "results" / "primary_annotated_reference"
res = json.loads((OUT / "RQ2_RESULTS_STRICT_v2.json").read_text(encoding="utf-8"))


def load(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with open(OUT / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


r3 = lambda x: "" if x is None else round(x, 3)
# 1. field metrics
rows = []
for f, m in res["field_metrics"].items():
    rows.append({"field": f, "judgeable_resumes": m["n_judgeable"], "excluded_resumes": m["n_excluded"],
                 "excluded_by_reason": json.dumps(m["excluded_by_reason"]), "tp": m["tp"], "fp": m["fp"], "fn": m["fn"],
                 "precision": r3(m["precision"]), "recall": r3(m["recall"]), "f1": r3(m["f1"])})
write("TABLE_FIELD_METRICS.csv", rows)

# 2. by category (resume type)
rows = []
for f, m in res["field_metrics"].items():
    for cat, c in sorted(m["category_counts"].items()):
        s = scores(c.get("tp", 0), c.get("fp", 0), c.get("fn", 0))
        rows.append({"field": f, "category": cat, "tp": c.get("tp", 0), "fp": c.get("fp", 0), "fn": c.get("fn", 0),
                     "precision": r3(s["precision"]), "recall": r3(s["recall"]), "f1": r3(s["f1"])})
write("TABLE_FIELD_BY_CATEGORY.csv", rows)

# 3. most frequent skill errors
err = [e for e in load(OUT / "FIELD_ERRORS_BY_RESUME.csv") if e["field"] == "skills"]
fp, fn = Counter(), Counter()
for e in err:
    fp.update(json.loads(e["false_positive_items"]))
    fn.update(json.loads(e["false_negative_items"]))
rows = [{"type": "extra (system only)", "skill": k, "count": v} for k, v in fp.most_common(25)] + \
       [{"type": "missing (annotator only)", "skill": k, "count": v} for k, v in fn.most_common(25)]
write("TOP_SKILL_ERRORS.csv", rows)

# 4. sensitivity: on the 36 double-reviewed resumes, metrics with reviewer 1 vs reviewer 2 as reference
R = T / "reviewer_annotations"
first = {r["resume_id"]: r for r in load(R / "Layan_FIRST_REVIEW_60.csv") + load(R / "Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_FIRST_REVIEW_60.csv")}
second = {r["resume_id"]: r for r in load(R / "Layan_SECOND_REVIEW_18.csv") + load(R / "Salma_FINAL_INDEPENDENT_HUMAN_ANNOTATION_SECOND_REVIEW_18.csv")}
pred = {r["resume_id"]: r for r in load(T / "frozen_predictions" / "FROZEN_SYSTEM_PREDICTIONS_DO_NOT_SHARE.csv")}
rows = []
for label, ref in [("primary reviewer", first), ("second reviewer", second)]:
    for f in FIELDS:
        tp = fpn = fnn = n = 0
        for rid in second:
            g = ref[rid]
            if g["status_" + f] in UNJUDGEABLE:
                continue
            a, b, c, _, _, _ = compare_items(pred[rid].get("pred_" + f, ""), g["gt_" + f], f)
            tp, fpn, fnn, n = tp + a, fpn + b, fnn + c, n + 1
        s = scores(tp, fpn, fnn)
        rows.append({"reference": label, "field": f, "resumes": n, "precision": r3(s["precision"]), "recall": r3(s["recall"]), "f1": r3(s["f1"])})
# 5. agreed-only subset: on the 36 double-reviewed resumes, only the fields where both annotators gave the same status and value
from reviewer_qa_and_disagreements_v2 import canonical_value  # noqa: E402
for f in FIELDS:
    tp = fpn = fnn = n = 0
    for rid in second:
        g1, g2 = first[rid], second[rid]
        s1, s2 = g1["status_" + f], g2["status_" + f]
        if s1 in UNJUDGEABLE or s1 != s2 or canonical_value(g1, f) != canonical_value(g2, f):
            continue
        a, b, c, _, _, _ = compare_items(pred[rid].get("pred_" + f, ""), g1["gt_" + f], f)
        tp, fpn, fnn, n = tp + a, fpn + b, fnn + c, n + 1
    s = scores(tp, fpn, fnn)
    rows.append({"reference": "agreed-only (both annotators agree)", "field": f, "resumes": n, "precision": r3(s["precision"]), "recall": r3(s["recall"]), "f1": r3(s["f1"])})
write("REFERENCE_SENSITIVITY_36.csv", rows)
for r in rows:
    print(r)
