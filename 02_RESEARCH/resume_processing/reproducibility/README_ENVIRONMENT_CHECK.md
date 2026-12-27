# Resume Processing v1.2 on the team environment: reproducibility check (15 Dec 2026)

**Result:** all official Resume Processing outputs are **byte-identical** when the full pipeline is re-run with the team versions. The website can use this code with the team environment without changing any result.

## Setup
- **Original run.** v1.2 was produced with Python 3.12.4, pandas 3.0.2 and numpy 2.4.4 (`ORIGINAL_ENV_pandas3_numpy2_freeze.txt`).
- **New environment.** A separate `.venv` was made with the team versions: Python 3.12.4, numpy 1.26.4, pandas 2.2.2, scipy 1.13.1, scikit-learn 1.4.2, Flask 3.1.3 and Maymona's extra libraries. `pip check` reports no broken requirements (`TEAM_VENV_FREEZE_AND_CHECK.txt`).
- **Re-run.** All 9 notebooks were run from scratch in a copy of the project. All 9 finished without errors, in about 5 minutes (`REPRO_RUN_LOG.txt`).

## Results
| Check | Result |
|---|---|
| Official CSV outputs (`resume_profiles`, `resume_jobs`, `resume_experience`, `resume_esco_skills`, `resume_esco_skill_profiles`, `resume_jobs_onet`, `resume_onet_titles`, sections, skills lists, `resume_profiles.jsonl`, …) | **byte-identical** (34 files byte-identical in total, together with the QA reports below) |
| Parquet copies of the profile, job, experience, O*NET and ESCO tables | identical values; only the stored dtypes differ |
| QA reports (`final_validation_report`, `experience_report`, `profile_integration_report`, `onet_mapping_report`, reference-date distribution, acceptance tests) | byte-identical |
| v1.2 acceptance tests | 18/18 PASS |
| Independent builder vs notebooks (500 resumes, 17 columns), as used by the website | 0 mismatches |

**Remaining differences, none of which affect any output:**
- **Same rows, different order:** the internal ESCO and O*NET lookup tables, `unmapped_headings`, `esco_category_lift` and `onet_team_lookup_disagreements`. pandas 2 and 3 sort tied values differently.
- **Diagnostic "top N" lists and review samples with ties:** for example `esco_unmapped_top`, where 993 of the 1,000 entries are the same, and the category top-title lists. The tied entries at the cut-off are chosen differently.
- **Formatting only:** `data_dictionary` (dtype names `str` → `object`), one validation detail string (`np.float64(2.0)` → `2.0`), and the PNG plots.

Full list: `REPRO_COMPARISON.csv`, produced by `compare_repro_outputs.py`.

## Version issues found (for the unified `requirements.txt`)
1. **pyarrow 26** (the latest) requires numpy ≥ 2, so it cannot run with numpy 1.26.4. Use **pyarrow 17.0.0**.
2. **matplotlib 3.10 and later** pull in numpy 2 and silently upgrade it. Use **matplotlib 3.9.4**. It is only needed for notebook 1's plots.
3. All other extra libraries work with the team base at the same versions as before: beautifulsoup4 4.15.0, lxml 6.1.3, rapidfuzz 3.14.6, pymupdf 1.28.2, tqdm 4.67.3, openpyxl 3.1.5.

The proposed list for this part is `requirements_resume_processing.txt`.
