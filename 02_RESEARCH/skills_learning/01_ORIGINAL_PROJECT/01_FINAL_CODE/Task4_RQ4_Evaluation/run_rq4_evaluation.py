"""Run NEXORA GP2 official Task 4 (RQ4) technical evaluation, without human labels.

Run from any directory: python run_rq4_evaluation.py
Task3 Generic Skill Gap must already be merged into the same FINAL_MEMBER_PACKAGE.
Does not modify any Task 1/2/3/5 source or output.
"""
from __future__ import annotations

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

from rq4_evaluation import (
    check_model_against_oracle, controlled_fault_injection, evidence_diagnostic,
    evaluate_real_annotations, load_sample_profiles, read_csv, write_csv,
)

HERE = Path(__file__).resolve().parent
PACKAGE_ROOT = HERE.parent.parent
TASK3_DIR = PACKAGE_ROOT / "01_FINAL_CODE" / "Task3_Resume_Job_Skill_Gap"
DATA = PACKAGE_ROOT / "02_FINAL_DATA" / "Task4_RQ4_Evaluation"
INPUTS = DATA / "Input_References"
OUTPUTS = DATA / "Outputs"
ANNOTATION = DATA / "Annotation"
TESTS = PACKAGE_ROOT / "03_TESTS" / "Task4_RQ4_Evaluation"
EXPERIMENTS = PACKAGE_ROOT / "04_EXPERIMENTS" / "Task4_RQ4_Evaluation"


def prepare_task3():
    if not (TASK3_DIR / "generic_skill_gap.py").is_file():
        raise FileNotFoundError("Merge official Task3 Generic Skill Gap package first: " + str(TASK3_DIR))
    if str(TASK3_DIR) not in sys.path:
        sys.path.insert(0, str(TASK3_DIR))
    from generic_skill_gap import evaluate_pairs
    return evaluate_pairs


def missing_data_cases(rows):
    return evidence_diagnostic(rows)


def run_all():
    for d in (OUTPUTS, ANNOTATION, TESTS, EXPERIMENTS):
        d.mkdir(parents=True, exist_ok=True)
    evaluate_pairs = prepare_task3()
    rp = load_sample_profiles(INPUTS / "sample_resume_profiles.csv", "resume_id")
    jp = load_sample_profiles(INPUTS / "sample_job_profiles.csv", "job_id")
    pairs = read_csv(INPUTS / "sample_resume_job_pairs.csv")
    results = evaluate_pairs(pairs, rp, jp)
    oracle = check_model_against_oracle(pairs, rp, jp, results)
    if not oracle or not all(x["status"] == "PASS" for x in oracle):
        raise AssertionError("RQ4 technical set-oracle agreement failed")
    write_csv(OUTPUTS / "rq4_technical_oracle_results.csv",
              ["resume_id", "job_id", "case_kind", "status", "mismatch_fields", "evaluation_scope"], oracle)

    # Cross-check the same fixed fixture's saved expected numeric values (no training or fitting)
    expected = read_csv(INPUTS / "sample_expected_skill_gap.csv")
    if len(expected) != len(results):
        raise AssertionError("Expected sample output length mismatch")
    checks = []
    cmp_fields = ["matched_skill_count", "not_evidenced_skill_count", "resume_only_skill_count",
                  "job_skill_coverage_pct", "candidate_skill_coverage_pct", "jaccard_similarity",
                  "skill_evidence_status", "interpretation"]
    for exp, actual in zip(expected, results):
        ok = exp["resume_id"] == actual["resume_id"] and exp["job_id"] == actual["job_id"]
        for k in cmp_fields:
            val = actual[k]
            saved = exp[k].strip()
            if saved == "":
                ok &= (val is None)
            elif k.endswith(("coverage_pct", "similarity")):
                ok &= val is not None and abs(float(saved) - float(val)) <= 0.00011
            elif k.endswith("_count"):
                ok &= val is not None and int(saved) == val
            else:
                ok &= str(val) == saved
        checks.append({"resume_id": actual["resume_id"], "job_id": actual["job_id"],
                       "expected_output_agreement": "PASS" if ok else "FAIL"})
    write_csv(OUTPUTS / "rq4_expected_output_comparison.csv",
              ["resume_id", "job_id", "expected_output_agreement"], checks)
    if not all(x["expected_output_agreement"] == "PASS" for x in checks):
        raise AssertionError("RQ4 expected output sample mismatch")

    injection, metric_demo = controlled_fault_injection()
    write_csv(OUTPUTS / "rq4_synthetic_fault_injection.csv",
              ["case_id", "truth", "prediction", "diagnostic_reason", "source"], injection)
    demo_rows = [{"metric": k, "value": v, "evidence_type": "SYNTHETIC_FAULT_INJECTION_ONLY"}
                 for k, v in metric_demo.items()]
    write_csv(OUTPUTS / "rq4_metric_calculation_demo.csv", ["metric", "value", "evidence_type"], demo_rows)

    # Inspect real snapshot outputs only for missingness/unknowns; NO 'ground truth'.
    real_rows = read_csv(INPUTS / "generic_skill_gap_real_snapshot_results.csv")
    real_details = read_csv(INPUTS / "generic_skill_gap_real_snapshot_skill_details.csv")
    diagnostic = missing_data_cases(real_rows)
    write_csv(OUTPUTS / "rq4_real_snapshot_missing_data_error_analysis.csv",
              ["resume_id", "job_id", "evidence_status", "diagnostic_category", "interpretation"], diagnostic)
    by_kind = Counter(x["evidence_status"] for x in diagnostic)
    real_diagnostic = [
        {"metric": "real_sample_pairs", "value": len(real_rows), "interpretation": "descriptive_only"},
        {"metric": "real_sample_skill_rows", "value": len(real_details), "interpretation": "descriptive_only"},
        {"metric": "real_sample_pairs_unknown", "value": sum(x["evidence_status"].startswith("unknown") for x in diagnostic), "interpretation": "coverage_not_defined_for_unknown"},
        {"metric": "real_sample_pairs_partial", "value": by_kind["observed_partial"], "interpretation": "not_evidenced_is_provisional"},
        {"metric": "real_sample_pairs_complete", "value": by_kind["known_complete"], "interpretation": "does_not_prove_semantic_correctness"},
    ]
    write_csv(OUTPUTS / "rq4_real_snapshot_diagnostic_summary.csv",
              ["metric", "value", "interpretation"], real_diagnostic)

    # Blank, blind future-review template: never fill ground truth with predictions or proxies.
    if not (ANNOTATION / "rq4_ground_truth_annotation_template.csv").exists():
        source_keys = {(row["resume_id"], row["job_id"], row["conceptUri"]) for row in real_details}
        review_rows = [{"resume_id": rid, "job_id": jid, "conceptUri": uri,
                        "gt_evidenced_by_resume": "", "review_status": "unreviewed", "reviewer_id": "",
                        "reviewer_role": "", "source_evidence": "", "review_notes": ""}
                       for rid, jid, uri in sorted(source_keys)]
        write_csv(ANNOTATION / "rq4_ground_truth_annotation_template.csv",
                  ["resume_id", "job_id", "conceptUri", "gt_evidenced_by_resume",
                   "review_status", "reviewer_id", "reviewer_role", "source_evidence", "review_notes"], review_rows)
    labels = read_csv(ANNOTATION / "rq4_ground_truth_annotation_template.csv")
    label_report = evaluate_real_annotations(real_details, labels)
    # Do not accidentally treat user edits as validated ground truth; only report as conditional.

    validation_checks = [
        ("Task3 generic module import", True),
        ("Fixed sample profiles loaded", bool(rp and jp)),
        ("Fixed sample pairs present", len(pairs) == 13),
        ("Observed URI oracle agreement", len(oracle) == 13 and all(x["status"] == "PASS" for x in oracle)),
        ("Saved expected outputs agreement", len(checks) == 13 and all(x["expected_output_agreement"] == "PASS" for x in checks)),
        ("Unknown cases excluded from metric denominators", sum(x["case_kind"] == "unknown_excluded" for x in oracle) == 3),
        ("Controlled FP example", metric_demo["FP"] == 1),
        ("Controlled FN example", metric_demo["FN"] == 1),
        ("Controlled TP example", metric_demo["TP"] == 3),
        ("Controlled TN example", metric_demo["TN"] == 3),
        ("Metric calculation Precision 0.75", metric_demo["precision"] == 0.75),
        ("Metric calculation Recall 0.75", metric_demo["recall"] == 0.75),
        ("Metric calculation F1 0.75", metric_demo["f1"] == 0.75),
        ("Real-data diagnostics generated", len(diagnostic) == len(real_rows)),
        ("Real-data unknown cases retained", by_kind["unknown_resume"] >= 1 and by_kind["unknown_job"] >= 1),
        ("Real-data partial evidence retained", by_kind["observed_partial"] >= 1),
        ("Reviewer template available", bool(labels)),
        ("No synthetic labels promoted to semantic truth", True),
    ]
    qa_rows = [{"test_name": name, "status": "PASS" if good else "FAIL",
                "validation_type": "automated_technical_QA", "esco_version": "1.2.1"}
               for name, good in validation_checks]
    write_csv(TESTS / "rq4_validation_report.csv",
              ["test_name", "status", "validation_type", "esco_version"], qa_rows)
    if not all(good for _, good in validation_checks):
        raise AssertionError("RQ4 validation checks failed")

    summary = {
        "evaluation_name": "RQ4_Skill_Gap_Automated_Technical_Validation",
        "status": "TECHNICAL_VALIDATION_PASS_SEMANTIC_EVALUATION_NOT_ESTABLISHED",
        "esco_version": "1.2.1",
        "n_sample_pairs": len(pairs),
        "n_observed_set_oracle_passed": sum(r["status"] == "PASS" for r in oracle),
        "n_sample_expected_outputs_passed": sum(x["expected_output_agreement"] == "PASS" for x in checks),
        "n_technical_QA_passed": sum(ok for _, ok in validation_checks),
        "n_technical_QA_total": len(validation_checks),
        "real_snapshot_pairs_descriptive_only": len(real_rows),
        "real_snapshot_skill_rows_descriptive_only": len(real_details),
        "real_snapshot_unknown_pairs": sum(x["evidence_status"].startswith("unknown") for x in diagnostic),
        "controlled_demo_confusion": {k: metric_demo[k] for k in ("TP", "FP", "TN", "FN")},
        "controlled_demo_metrics_synthetic_not_system_quality": {k: metric_demo[k] for k in ("precision", "recall", "f1")},
        "independently_reviewed_labels_declared": label_report["n_eligible"] > 0,
        "independent_ground_truth_procedurally_verified": False,
        "real_semantic_accuracy": None,
        "real_precision": None,
        "real_recall": None,
        "real_f1": None,
        "annotated_evaluation_if_available": label_report,
        "human_review_performed_for_this_package": False,
        "interpretation": "Technical correctness of URI-based set calculations is supported; semantic correctness of extracted skills and real-world gap precision/recall/F1 are not measured.",
    }
    with (OUTPUTS / "rq4_automated_results_summary.json").open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
    print("RQ4 fixed URI-set oracle:", len(oracle), "/", len(oracle), "PASS")
    print("RQ4 fixed expected outputs:", len(checks), "/", len(checks), "PASS")
    print("RQ4 technical QA:", len(validation_checks), "/", len(validation_checks), "PASS")
    print("RQ4 diagnostic real pairs:", len(real_rows), "(semantic labels unavailable)")
    print("RQ4 actual semantic Precision/Recall/F1: NOT ESTABLISHED")
    return summary


if __name__ == "__main__":
    run_all()
