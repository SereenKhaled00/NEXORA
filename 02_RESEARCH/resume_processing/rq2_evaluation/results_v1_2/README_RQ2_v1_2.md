# RQ2 re-evaluation on the corrected parser v1.2 (AUD-02 / CB-02)

> **Earlier stage, kept for the record.** This document was written on 11 December 2026. The current status is in `../README.md`.
> - Parser v1.2 is no longer "proposed". It is the version adopted by the team.
> - AUD-04 is no longer "pending" as described below. An automated, rule-based adjudication was done on 25 December 2026. No human adjudication was performed, and the main skills result stays F1 = 0.400.
> - The values for job titles and employment records below were computed before two reference-format corrections. The current values are 0.941 and 0.933.

Date: 2026-12-11. Status: proposed; it becomes final once the team lead confirms v1.2 as the official snapshot.

## What was done
- **Same evaluation.** The 120 sampled resumes, the Primary-Annotated Reference (`PRIMARY_ANNOTATED_REFERENCE_120.csv`) and the scoring code (`rq2_evaluate_v2_1.py`, `rq2_shared_v2.py`) are the same as the original RQ2 run. Nothing in the reference or the matching policy was changed.
- **Only the predictions changed.** They are now projected from the v1.2 processed tables instead of v1.0.
- **Projection check.** `rq2_project_predictions.py` rebuilds the prediction file from the processed tables. Run on the v1.0 tables, it reproduces the original frozen file byte for byte (sha256 `4655ad92…489da`). The same script was then run on the v1.2 tables (sha256 `c49ac83b…7cc37`; see `FREEZE_v1_2.json`).
- **Baseline kept.** The original v1.0 freeze manifest and frozen predictions are unchanged and kept as the historical baseline. Re-running the v1.0 evaluation reproduces the published v1.0 numbers and sensitivity table exactly.
- **v1.1 and v1.2 give the same predictions for these 120 resumes.**
  - v1.2's tie-breaking changes `latest_title`, which is not an RQ2 field.
  - The two recovered end dates (31111279, 25729119) belong to resumes outside the sample.

## Results (strict matching, Primary-Annotated Reference, 120 resumes)
| Field | Judgeable | v1.0 P / R / F1 | v1.2 P / R / F1 | v1.2 TP / FP / FN |
|---|---|---|---|---|
| skills | 90 | 0.254 / 0.943 / 0.400 | 0.254 / 0.943 / 0.400 (unchanged) | 299 / 879 / 18 |
| education_level | 112 | 0.944 / 0.910 / 0.927 | unchanged | 101 / 6 / 10 |
| job_titles | 118 | 0.906 / 0.964 / 0.934 | unchanged | 532 / 55 / 20 |
| **dates** | 120 | 0.895 / 0.937 / 0.916 | **0.947 / 0.991 / 0.968** | 1103 / 62 / 10 |
| **employment_records** | 118 | 0.801 / 0.844 / 0.822 | **0.903 / 0.952 / 0.927** | 530 / 57 / 27 |
| summary_present | 120 | 0.945 / 1.000 / 0.972 | unchanged | 104 / 6 / 0 |

**Why it changed.** 11 of the 120 resumes changed. In each one, v1.0 stored the separator element "to" as the end date. v1.2 drops separator elements and takes the real end date.

Effect in those 11 resumes:
- dates: +60 TP, −60 FP, −60 FN.
- employment_records: +60 TP, −60 FP, −60 FN.

See `RQ2_RESUME_LEVEL_CHANGES_v1_0_vs_v1_2_DO_NOT_SHARE.csv`.

**Remaining errors.** After v1.2, 17 resumes still have date errors (62 FP, 10 FN). They are listed in `results_v1_2/FIELD_ERRORS_BY_RESUME.csv`. They have not been categorised one by one.

## Sensitivity on the 36 double-annotated resumes (F1, v1.0 → v1.2)
| Reference | dates | employment_records |
|---|---|---|
| primary reviewer | 0.938 → 0.980 | 0.854 → 0.941 |
| second reviewer | 0.927 → 0.969 | 0.851 → 0.942 |
| agreed-only | 0.949 → 0.998 | 0.852 → 0.970 |

The other fields are unchanged. The full table is in `results_v1_2/REFERENCE_SENSITIVITY_36.csv`.

## Wording rules (unchanged)
- The reference is the "Primary-Annotated Reference". It is not verified human ground truth: it includes source-based drafts, review was a declaration only, and there was no adjudication.
- AUD-04 adjudication of the 36 double-annotated resumes is still pending. Once it is done, these numbers must be recomputed against the adjudicated reference.

## Files
- `SYSTEM_PREDICTIONS_v1_2_DO_NOT_SHARE.csv` and `FREEZE_v1_2.json`: the v1.2 predictions and their freeze manifest.
- `results_v1_2/`:
  - `RQ2_RESULTS_STRICT_v2.json`, `TABLE_FIELD_METRICS.csv`, `TABLE_FIELD_BY_CATEGORY.csv`.
  - `FIELD_ERRORS_BY_RESUME.csv`, `TOP_SKILL_ERRORS.csv`, `REFERENCE_SENSITIVITY_36.csv`.
- `results_v1_0_recheck/`: the same outputs for v1.0, as a reproduction check.
- `RQ2_v1_0_vs_v1_2_FIELD_METRICS.csv`: side-by-side metrics and ΔF1.
- `RQ2_RESUME_LEVEL_CHANGES_v1_0_vs_v1_2_DO_NOT_SHARE.csv`: per-resume changes.
- `code/`: `rq2_project_predictions.py`, `rq2_compare_versions.py`.

## Reproduce
Run from `02_RQ2_FINAL_CHECK/02_SCRIPTS`:
```
python rq2_project_predictions.py --processed <v1.2 processed dir> --frozen <v1.0 frozen predictions> --out SYSTEM_PREDICTIONS_v1_2_DO_NOT_SHARE.csv
python rq2_evaluate_v2_1.py --ground-truth PRIMARY_ANNOTATED_REFERENCE_120.csv --predictions SYSTEM_PREDICTIONS_v1_2_DO_NOT_SHARE.csv --freeze FREEZE_v1_2.json --outdir results_v1_2
```
