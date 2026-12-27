# Resume Processing — research code (Maymona)

This folder holds the approved research code for resume processing, professional information extraction, employment history, the employment-date correction, RQ2 evaluation, QA and reproducibility.
- **Code and documentation only.** Resume data, annotation labels and frozen predictions are not in GitHub (see "Not in this repository").
- **The original v1.0 code is kept unchanged.** The corrections are in a separate folder and documented.
- **Notebook outputs:** two outputs that showed resume text were removed from the GitHub copy, in both v1.0 and v1.2 (notebook 2, cell 36, and notebook 5, cell 17, counted from 0). The code in the notebooks was not changed.
- **Old numbers in three notebook texts:** in the v1.2 notebooks 5, 7 and 8, the text "Result of the last run" was written for v1.0, and some of its numbers are old. The cell outputs and the files in `v1_2_corrected/qa_reports/` and `v1_2_corrected/validation/` hold the v1.2 values.

| Folder | Content |
|---|---|
| `v1_0_original/` | **Approved original baseline (v1.0). The code is unchanged.** `code/` contains `nexora_resume/` (standalone builder), the 9 notebooks, `tools/`, `run_profile_builder.py`, build and manifest scripts and `requirements.txt`. `tests/` contains the regression test vs the notebooks, 37 edge cases, QA scripts and their results. `data_documentation/` contains the data dictionary, output schema and input manifest. `README_v1_0_PACKAGE.md` is the original package README |
| `v1_2_corrected/` | **Adopted corrected version (v1.2).** `code/` contains `nexora_resume/` 1.2.0, the 9 notebooks re-run, `test_v1_2.py`, `frozen_parameters/` and `REFERENCE_SNAPSHOT_FILES_SHA256.csv`. It also holds `validation/` (hyphen, tie-break, missing and reversed date checks, acceptance tests, builder vs notebook regression), `date_fix_impact/`, `reference_date_aud08/`, `qa_reports/` and `data_documentation/README_v1_2_DATA.md` |
| `corrections/` | `CODE_DIFF_nexora_resume_v1_0_to_v1_2.diff`: exact code differences v1.0 → v1.2 (4 files: `__init__`, `config`, `experience`, `profile_builder`) |
| `rq2_evaluation/` | `protocol/` (Annotation Guidelines v2, Protocol v2.1 amendment, approvals, freeze verification), `scripts_v1_0/`, `scripts_v1_2_and_aud04/` and aggregate results (`results_v1_0/`, `results_v1_2/`). `aud04_no_adjudication/` holds the earlier consensus, bounds, reference-error and skill-precision reports. `aud04_automated_adjudication/` holds the current AUD-04 result. Start with `rq2_evaluation/README.md` |
| `reproducibility/` | Team-environment re-run: all official outputs byte-identical, plus environment freeze and requirements |

## Versions and corrections (documented separately, nothing overwritten)
| Version | Status | What changed | `resume_profiles.csv` SHA-256 (prefix) |
|---|---|---|---|
| v1.0 | Original approved baseline (kept for historical comparison) | — | `d6d70782b8f79758…` |
| v1.1 | Earlier separator-only correction experiment (historical) | Dropped the standalone separator "to" | `6eb9f596b83744fa…` |
| **v1.2** | **Adopted operationally (team decision)** | See the list below | `6e8e1465897d1704…` (full: `6e8e1465897d170421a9323b4194b138b3c80b048bb51b4fa202444f067028a5`) |

**Changes in v1.2:**
- Standalone separators (`to`, `-`, `–`, `—`, `until`, `through`) are dropped; there are 0 separator end-date artifacts, down from 1,535.
- A missing end date is recovered from the PDF text only when the match is unique (2 cases); 250 jobs still have no end date: 243 use the 12-month default and 7 are excluded because they have no valid start date.
- Reversed ranges are excluded (26).
- Concurrent jobs are tie-broken by end date desc, then start date desc, then job order asc.
- The reference date is configurable (default 2017-12; `NEXORA_REFERENCE_DATE` or `load_params(reference_date=...)`).

**Effects:**
- ESCO skill outputs are identical across all versions, and 345 profiles changed.
- RQ2: dates F1 0.916 → 0.968, employment records 0.822 → 0.927 on the original reference (0.933 after two reference-format corrections).
- Per-file hashes are in `v1_2_corrected/date_fix_impact/FILE_HASHES_v1_0_v1_1_v1_2.csv`.

## RQ2 reference status (must be reported this way)
The reference is the **Primary-Annotated Reference (non-adjudicated)**.
- The labels were prepared with AI assistance and were not independently verified by humans.
- **No human adjudication was performed.** The 36 double-labeled resumes were adjudicated by automated, AI-assisted rules (`rq2_evaluation/aud04_automated_adjudication/`). These results are reported next to the main results and do not replace them.
- The earlier AI-assisted draft resolutions are not used in any metric.
- Uncertainty is reported with agreed-only analysis and exact F1 bounds (`rq2_evaluation/aud04_no_adjudication/`).

## Reproduce
- Environment: Python 3.12.4, numpy 1.26.4, pandas 2.2.2, scipy 1.13.1, scikit-learn 1.4.2, pyarrow 17.0.0 and matplotlib 3.9.4 (`reproducibility/requirements_resume_processing.txt`).
- Notebooks 1–9 run in order in the original project layout (`raw/`, `reference/`, `processed/`, `notebooks/`). See `v1_0_original/README_v1_0_PACKAGE.md`.
- The builder (`nexora_resume.build_profile`) needs only `02_FINAL_DATA/frozen_parameters` and `02_FINAL_DATA/reference_snapshot`.
- Data files and SHA-256: `01_WEBSITE/member_handoffs/resume/HANDOFF_README.md` §4 and `v1_2_corrected/code/REFERENCE_SNAPSHOT_FILES_SHA256.csv`.

## Not in this repository (transfer outside GitHub, coordinated with Sereen)
- **Raw resumes:** `Resume_pdf.csv` (SHA-256 `816a7cd985a9a41e3ce8d1e83cb7e1beb1e854a89c1cf1fd0d75494faaa0559d`) and the 2,484 PDFs.
- **Processed outputs v1.0 and v1.2:** `resume_profiles.csv`, `resume_jobs.csv`, `resume_esco_skills.csv` and the others. These contain resume text.
- **ESCO / O*NET reference snapshot files:** about 40 MB.
- **RQ2 sample and labels:** annotator label files, the assignment file, frozen system predictions (`*_DO_NOT_SHARE`), per-resume error files and the coordinator disagreement file.
- **Other material:** AI-assisted preliminary review files, and the raw skill phrase files (AUD-09).

## Notes
- `v1_0_original/code/make_native_source_signoff.py` contains one machine-specific input path. It is kept unchanged because it is part of the original v1.0.
- Notebook outputs show the local project path of the machine where they were run.
