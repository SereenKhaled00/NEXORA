"""RQ4 evaluation infrastructure, NOT a claim of real-world semantic accuracy.

Positive class: a job-required ESCO concept URI is evidenced in a resume.
Negative: job-required skill URI not evidenced in the observed resume skill set.
Unknown or ambiguous evidence is excluded from labeled evaluation, not coerced to negative.

This component tests deterministic set operations and metric calculations with controlled
fixtures; real semantic P/R/F1 is undefined until independently annotated labels exist.
"""
from __future__ import annotations

from collections import Counter
import csv
import json
from pathlib import Path

ALLOWED_REVIEW = {"reviewed", "unreviewed", "ambiguous", "unreadable", "unknown"}
TRUE_TOKENS = {"1", "yes", "true"}
FALSE_TOKENS = {"0", "no", "false"}


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, fields, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def observed_skill_truth(resume_uris, job_uris):
    """Independent set oracle for the *observed* skills; not semantic ground truth."""
    if resume_uris is None or job_uris is None:
        return None
    r, j = set(resume_uris), set(job_uris)
    matched = r.intersection(j)
    missing_evidence = j.difference(r)
    union = r.union(j)
    return {
        "matched_skill_uris": sorted(matched),
        "not_evidenced_skill_uris": sorted(missing_evidence),
        "matched_skill_count": len(matched),
        "not_evidenced_skill_count": len(missing_evidence),
        "resume_only_skill_count": len(r.difference(j)),
        "job_skill_coverage_pct": (round(100 * len(matched) / len(j), 4) if j else None),
        "candidate_skill_coverage_pct": (round(100 * len(matched) / len(r), 4) if r else None),
        "jaccard_similarity": (round(len(matched) / len(union), 6) if union else None),
    }


def check_model_against_oracle(pairs, resume_profiles, job_profiles, model_results):
    """Compare Task 3 outputs with an independently written deterministic set oracle."""
    if len(pairs) != len(model_results):
        raise AssertionError("Pair/result row count mismatch")
    checks = []
    keys = ["matched_skill_count", "not_evidenced_skill_count", "resume_only_skill_count",
            "job_skill_coverage_pct", "candidate_skill_coverage_pct", "jaccard_similarity",
            "matched_skill_uris", "not_evidenced_skill_uris"]
    for pair, result in zip(pairs, model_results):
        rid, jid = pair["resume_id"], pair["job_id"]
        if str(result["resume_id"]) != str(rid) or str(result["job_id"]) != str(jid):
            raise AssertionError("Pair order or identity was changed")
        r = resume_profiles.get(rid)
        j = job_profiles.get(jid)
        if r is None or j is None or r.get("evidence_status") == "unknown" or j.get("evidence_status") == "unknown":
            oracle = None
        else:
            oracle = observed_skill_truth(r["uris"], j["uris"])
        mismatches = []
        if oracle is None:
            if result["interpretation"] != "unknown":
                mismatches.append("unknown interpretation")
            for key in keys:
                if result[key] is not None:
                    mismatches.append(f"{key}: expected null")
        else:
            for key in keys:
                left, right = result[key], oracle[key]
                if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                    if abs(left - right) > 0.00011:
                        mismatches.append(key)
                elif left != right:
                    mismatches.append(key)
            expected_kind = "known_complete" if r["evidence_status"] == j["evidence_status"] == "complete" else "observed_partial"
            if result["skill_evidence_status"] != expected_kind:
                mismatches.append("skill_evidence_status")
        checks.append({"resume_id": rid, "job_id": jid,
                       "case_kind": "unknown_excluded" if oracle is None else "observable_uri_set",
                       "status": "PASS" if not mismatches else "FAIL",
                       "mismatch_fields": "; ".join(mismatches),
                       "evaluation_scope": "technical_set_consistency_not_semantic_truth"})
    return checks


def binary_confusion(records):
    """Only binary labeled records. Unknown/ambiguous MUST be excluded upstream.

    1 means 'skill evidenced in resume' and is the positive class.
    Returns None for zero-denominator metrics; never substitutes 0 or 100%.
    """
    confusion = Counter({"TP": 0, "FP": 0, "TN": 0, "FN": 0})
    for row in records:
        gt, pred = row["truth"], row["prediction"]
        if gt not in (0, 1) or pred not in (0, 1):
            raise ValueError("Binary confusion needs explicit integer 0/1 labels")
        if gt == 1 and pred == 1:
            confusion["TP"] += 1
        elif gt == 0 and pred == 1:
            confusion["FP"] += 1
        elif gt == 1 and pred == 0:
            confusion["FN"] += 1
        else:
            confusion["TN"] += 1
    tp, fp, fn = confusion["TP"], confusion["FP"], confusion["FN"]
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0) if precision is not None and recall is not None else None
    return {**confusion, "n_labeled": sum(confusion.values()),
            "precision": precision, "recall": recall, "f1": f1}


def controlled_fault_injection():
    """Synthetic diagnostic experiment, with INTENTIONALLY modified predictions.

    This is NOT generated from real RQ4 annotations or actual model semantic errors.
    """
    scenarios = [
        ("CF01", 1, 1, "correct_detected_skill"),
        ("CF02", 1, 1, "correct_detected_skill"),
        ("CF03", 1, 0, "injected_false_negative"),
        ("CF04", 0, 0, "correct_not_evidenced"),
        ("CF05", 0, 1, "injected_false_positive"),
        ("CF06", 0, 0, "correct_not_evidenced"),
        ("CF07", 1, 1, "correct_detected_skill"),
        ("CF08", 0, 0, "correct_not_evidenced"),
    ]
    rows = [{"case_id": k, "truth": t, "prediction": p,
             "diagnostic_reason": reason, "source": "synthetic_injected_error_demo"}
            for k, t, p, reason in scenarios]
    metrics = binary_confusion(rows)
    assert (metrics["TP"], metrics["FP"], metrics["FN"], metrics["TN"]) == (3, 1, 1, 3)
    assert (metrics["precision"], metrics["recall"], metrics["f1"]) == (0.75, 0.75, 0.75)
    return rows, metrics


def evaluate_real_annotations(prediction_rows, annotation_rows):
    """Optional, never run without actual INDEPENDENT reviewer labels.

    Reviewer role is a declared field and cannot be authenticated by software.
    Matches by resume_id, job_id, conceptUri. Counts only reviewed yes/no labels.
    Annotated unknown/ambiguous/unreadable are EXCLUDED and reported separately.
    """
    predictions = {}
    for p in prediction_rows:
        key = (str(p["resume_id"]), str(p["job_id"]), str(p["conceptUri"]))
        if key in predictions:
            raise ValueError(f"Duplicate prediction key: {key}")
        status = str(p["skill_status"]).strip()
        if status not in {"matched", "not_evidenced"}:
            raise ValueError(f"Unexpected predicted skill status: {status}")
        predictions[key] = 1 if status == "matched" else 0
    seen = set()
    eligible = []
    exclusions = Counter()
    for a in annotation_rows:
        key = (str(a["resume_id"]), str(a["job_id"]), str(a["conceptUri"]))
        if key in seen:
            raise ValueError(f"Duplicate annotation key: {key}")
        seen.add(key)
        if key not in predictions:
            raise ValueError(f"Annotated pair-skill not present in prediction snapshot: {key}")
        state = str(a.get("review_status", "")).strip().lower()
        if state not in ALLOWED_REVIEW:
            raise ValueError(f"Invalid review status: {state}")
        if state != "reviewed":
            exclusions[state] += 1
            continue
        if str(a.get("reviewer_role", "")).strip().lower() != "independent" or not str(a.get("reviewer_id", "")).strip():
            raise ValueError("Reviewed labels require an independent reviewer role and nonempty reviewer_id")
        value = str(a.get("gt_evidenced_by_resume", "")).strip().lower()
        if value in TRUE_TOKENS:
            gt = 1
        elif value in FALSE_TOKENS:
            gt = 0
        else:
            raise ValueError(f"Reviewed annotation missing valid yes/no label: {key}")
        eligible.append({"truth": gt, "prediction": predictions[key]})
    if not eligible:
        return {"status": "NOT_ASSESSED_NO_INDEPENDENT_LABELS", "n_eligible": 0,
                "excluded_by_status": dict(sorted(exclusions.items())),
                "TP": None, "FP": None, "FN": None, "TN": None,
                "precision": None, "recall": None, "f1": None}
    scores = binary_confusion(eligible)
    return {"status": "CONDITIONAL_REVIEWER_DECLARED_NOT_INDEPENDENTLY_VERIFIED",
            "n_eligible": len(eligible), "excluded_by_status": dict(sorted(exclusions.items())), **scores}


def evidence_diagnostic(rows):
    output = []
    for row in rows:
        kind = str(row.get("skill_evidence_status", ""))
        if kind.startswith("unknown"):
            issue = "missing_source_evidence"
            implication = "gap_and_coverage_undefined"
        elif kind == "observed_partial":
            issue = "partial_snapshot_cannot_prove_absence"
            implication = "not_evidenced_only_provisional"
        else:
            issue = "no_structural_missingness_detected"
            implication = "semantic_correctness_not_verified"
        output.append({"resume_id": row["resume_id"], "job_id": row["job_id"],
                       "evidence_status": kind, "diagnostic_category": issue,
                       "interpretation": implication})
    return output


def load_sample_profiles(path, identity):
    out = {}
    for row in read_csv(path):
        key = row[identity]
        if key in out:
            raise ValueError(f"Duplicate {identity}: {key}")
        value = json.loads(row["esco_skill_uris_json"])
        out[key] = {"uris": value, "evidence_status": row["evidence_status"]}
    return out
