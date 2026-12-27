# NEXORA GP2 — Official Task 4: RQ4 Skill-Gap Evaluation

**Status:** automated technical validation completed; **real-world semantic Precision, Recall and F1 not established**.

## Purpose and boundaries

This independent evaluation component checks the **Generic Skill Gap** module delivered in official Task 3. It **does not** retrain or modify the Task 3 module, select jobs, change frozen Recommendation V2 (Top-5, 70/30), or use the old Top-20 recommendations as ground truth. ESCO reference release: **v1.2.1 (English, accessed July 2026; CC BY 4.0)**. Job-skill and resume-skill URIs are observed extraction evidence, not validated statements of actual proficiency.

**No human annotation was performed for this package.** The required annotation template is shipped **unfilled** for future independent reviewers. Scientific performance on real resumes cannot be determined from the current evidence.

## Layout

| Location | Contents |
|---|---|
| `01_FINAL_CODE/Task4_RQ4_Evaluation/` | `01_RQ4_Automated_Evaluation.ipynb`, `rq4_evaluation.py`, `run_rq4_evaluation.py`, this README |
| `02_FINAL_DATA/Task4_RQ4_Evaluation/Input_References/` | 6 SHA-tracked, fixed sample and diagnostic files copied without editing from official Task 3 |
| `02_FINAL_DATA/Task4_RQ4_Evaluation/Annotation/` | **blank** `rq4_ground_truth_annotation_template.csv`, no system predictions included |
| `02_FINAL_DATA/Task4_RQ4_Evaluation/Outputs/` | oracle checks, expected-result comparison, synthetic FP/FN examples, missingness diagnostics, summary JSON |
| `02_FINAL_DATA/Task4_RQ4_Evaluation/Data_Dictionary/` | column semantics |
| `02_FINAL_DATA/Task4_RQ4_Evaluation/Manifests/` | input manifest and output manifest, plus refresh script |
| `03_TESTS/Task4_RQ4_Evaluation/` | `test_rq4_evaluation.py` (30 automated tests), `rq4_validation_report.csv` (18 checks) |
| `04_EXPERIMENTS/Task4_RQ4_Evaluation/` | annotation protocol, RQ4 scope and limitations, controlled error-analysis explanation |

## How to run

1. Unzip and merge **the top-level `FINAL_MEMBER_PACKAGE`** into the same folder as Task 3's official `generic_skill_gap.py`. Do not create nested `FINAL_MEMBER_PACKAGE/FINAL_MEMBER_PACKAGE`.
2. Open `01_FINAL_CODE/Task4_RQ4_Evaluation/01_RQ4_Automated_Evaluation.ipynb` **from its own directory**. Choose **Restart Kernel and Run All Cells**. All paths are resolved from the notebook's folder into the package; no Windows-specific paths are used.
3. Alternatively run `python 01_FINAL_CODE/Task4_RQ4_Evaluation/run_rq4_evaluation.py` from the package root (or any working directory).
4. To run independent code tests: `python -m unittest discover -s 03_TESTS/Task4_RQ4_Evaluation -p 'test_rq4_evaluation.py' -v` from the package root.
5. After saving/rerunning notebooks or editing outputs, refresh the manifest: `python 02_FINAL_DATA/Task4_RQ4_Evaluation/Manifests/refresh_rq4_manifest.py`, after finalizing all files; don't edit original snapshots.

## RQ4 evaluation design — what is actually established

### 1. Technical set-operation oracle (13 pairs)

For every observed resume skill set *R* and job skill set *J*, the independent reference implementation checks:

- **Matched:** `R ∩ J`
- **Not-Evidenced:** `J \ R` — *does not imply candidate does not have the skill*
- **Job coverage:** `100 × |R ∩ J| / |J|` when |J| > 0
- **Candidate coverage:** `100 × |R ∩ J| / |R|` when |R| > 0
- **Jaccard:** `|R ∩ J| / |R ∪ J|` when union nonempty

If either source has status **unknown**, set-based metrics and counts are **undefined** (missing), not forced to zero. For **partial** evidence, scores are provisional observed-set calculations, not confirmed absence. Zero denominators are undefined.

The 13 fixed cases include full overlap, no overlap, empty but *declared complete* evidence, unknown resume/job/both, partial evidence, and duplicated input skill URI. `rq4_technical_oracle_results.csv` and `rq4_expected_output_comparison.csv` test calculation consistency — **not semantic accuracy**.

### 2. Confusion-matrix and metric calculation demo (controlled 8 cases)

Positive class is **"the job skill is evidenced in the resume"**. For a skill-level prediction vs independently reviewed truth (when eventually available):

| | Independent GT: evidenced | Independent GT: not evidenced |
|---|---|---|
| Predicted evidenced | TP | FP |
| Predicted not evidenced | FN | TN |

`Precision = TP / (TP + FP)`, `Recall = TP / (TP + FN)`, `F1 = 2PR/(P+R)`, with undefined denominators reported as missing. This is **skill-level detection/evidence evaluation**, *not ranking quality*. The eight records in `rq4_synthetic_fault_injection.csv` include deliberately inverted predictions for one FP and one FN to test metric mechanics. Their illustrative metric value **0.75** MUST NOT be quoted as real system Precision/Recall/F1.

### 3. Real snapshot diagnostics (12 fixed pairs)

Twelve pairs are taken from Task 3's fixed real-data diagnostic sample. Ten have partial observed evidence and two have an unknown input side. We report missingness and status categories only; **no real ground-truth labels were provided**. Results are diagnostic, not a representative population estimate.

### 4. Human review template — deliberately unfilled

The blind template includes `resume_id`, `job_id`, `conceptUri`, `gt_evidenced_by_resume`, `review_status`, `reviewer_id`, `reviewer_role`, `source_evidence`, `review_notes`. The template has no predicted status column. Future reviewer labels, if obtained, must be independently justified using underlying resume PDFs and job evidence. `evaluate_real_annotations()` validates declared reviewer role and label format, **not the actual independence or correctness of annotations**. No review is claimed in this delivery.

## Expected results and limitations

- **13/13** set-oracle comparisons pass; **13/13** saved expected outputs agree.
- **18/18** technical validation rules pass; **30/30** automated unit tests pass.
- No independent ground truth; real semantic P/R/F1 remain **NOT ESTABLISHED**.
- ESCO aliases, URI validity, and exact string matching do not prove skill semantics.
- Job and resume snapshots can be incomplete; Not-Evidenced ≠ Not Possessed.
- No changes are made to Tasks 1–3, official Task 5 (Course Recommendations), or Recommendation V2.

## Source provenance

Task 3 official package provided six fixed snapshots in `Input_References/`: sample resume profiles, sample job profiles, sample pairs, saved expected output, and 12-pair real-data summary/details. Input SHA-256 checks are listed in `rq4_input_inventory.csv`; output hashes in `rq4_output_inventory.csv`. If the Task 3 implementation changes later, this RQ4 package must be revalidated against the changed version.
