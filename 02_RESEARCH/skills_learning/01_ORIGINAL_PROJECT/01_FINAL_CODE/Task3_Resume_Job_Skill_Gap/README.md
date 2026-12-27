# Task 3 — ESCO-Based Resume–Job Skill Gap Analysis (NEXORA GP2)

## Component and evidence status

- **Frozen legacy outputs present and independently structurally checked: PASS (11/11 independent snapshot checks).**
- **Saved original final integration QA: 14/14 PASS.** Input integrity report: 17 PASS, 2 metadata WARNINGS; no critical failure.
- **Notebook ported to use package-local inputs without user-specific Windows paths.**
- **Full notebook rerun: NOT YET CONFIRMED.** An attempted Jupyter execution in the review environment ended with a `DeadKernelError` without a cell-specific Python traceback. This is an execution-validation gap, not an observed failed domain QA test. A local full Run All is required for final reproducibility acceptance.

## Methodology and component boundary

This notebook generates **legacy ESCO skill-based Top-20** job recommendations, using shared `conceptUri` skills as the candidate-generation criterion. It computes matched and missing job-required skills for each retained resume–job pair; ranking uses the F1-type skill overlap score. Its `f1_skill_score` is an **overlap score**, not externally validated Precision/Recall/F1 about recommendation correctness. It does not rerank or update the separately frozen **Recommendation V2 Title-Based Hybrid Top-5 (70/30)**.

For later integration with Recommendation V2, use the V2-selected `(resume_id, job_id)` pairs as the controlling input to the missing-skill and course components; the Top-20 pairs in this standalone experiment are **not** a substitute. Recomputing skill gaps for those V2 pairs will need its own audit and can result in a new output distinct from the frozen legacy results.

## Contents relative to `FINAL_MEMBER_PACKAGE/`

- `01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/08_Resume_Job_Skill_Gap_Analysis.ipynb`: main 15-step notebook; computation and validations preserved, initial paths made portable.
- `01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/README.md`: this file.
- `02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Input_References/`: 3 unmodified upstream input CSV snapshots:
  - `resume_esco_skill_profiles.csv` (from `04_Resume_Job_Skill_Gap(6).zip`; byte-identical to Task 1 packaged input),
  - `linkedin_esco_job_skill_relations_CONFIRMED.csv` (same source; byte-identical to Task 1 packaged input),
  - `clean_skills.csv` (ESCO Core v1.2.1 from `FINAL_MEMBER_PACKAGE_VERIFIED.zip`, Task 1 reference).
- `02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Final_Outputs/`: 9 frozen data outputs, including `resume_job_matched_skills.csv`, `resume_job_missing_skills.csv`, `resume_job_match_scores.csv`, `resume_job_recommendations.csv`, `resume_missing_skill_priorities.csv`, `resume_skill_gap_summary.csv`, and unmatched-entity tables.
- `02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Manifests/`: SHA-256 inventories of 3 inputs and code/outputs/reports (paths relative to the package).
- `03_TESTS/Task3_Resume_Job_Skill_Gap/`: 10 original QA reports plus one rewritten portable output manifest, plus `check_package.py`.
- `04_EXPERIMENTS/Task3_Resume_Job_Skill_Gap/`: saved snapshot structural revalidation results (not a claim of full notebook rerun).

## How to execute

1. Extract this add-on ZIP beside existing Task 1 and Task 2 by **merging**, not nesting, its `FINAL_MEMBER_PACKAGE` folder into the existing package folder.
2. In VS Code/Jupyter, open `01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/08_Resume_Job_Skill_Gap_Analysis.ipynb`, using Python with `numpy`, `pandas` and Jupyter.
3. Choose **Restart Kernel and Run All Cells**. The initial cell resolves package paths from the current working directory as long as Jupyter starts in the package or notebook subtree.
4. The notebook regenerates files in `02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Final_Outputs` and `03_TESTS/Task3_Resume_Job_Skill_Gap`. Inputs are not written to or modified. It can be resource-intensive because of ~119,626 LinkedIn job profiles.
5. Confirm `Notebook 07 Resume–Job Skill Gap Analysis completed successfully.` and every row of the regenerated `final_integration_validation_report.csv` is `PASS` (14 checks); verify major result counts against values below.
6. **After Run All, regenerate SHA-256 inventory** before final delivery, because notebook execution may update saved outputs, QA reports, or its `.ipynb` file. The inventory checker verifies the as-delivered snapshot; it is expected to flag any later modifications until hashes are updated.

## Validated saved snapshot metrics

- Resume profiles: 2,476; jobs: 119,626; job profiles eligible for matching: 119,224; ineligible: 402.
- 49,520 recommendation rows (20 per resume), covering 23,860 distinct jobs.
- 208,474 matched-skill detail rows and 169,821 missing-skill detail rows.
- Resume ESCO concepts: 1,597; job ESCO concepts: 3,353; shared ESCO concepts: 1,495.
- Saved pre-integration checks: 17 PASS + 2 WARNING (84 job records differ on `skillType`, 84 on `reuseLevel`, attributable to 3 digital-competence concept metadata discrepancies; `job_metadata_mismatch_audit.csv`).
- Saved final integration validation checks: 14/14 PASS.
- Independent audit of saved source CSVs: 11/11 structural checks PASS, described in `snapshot_structural_validation.csv`.

## Limitations

1. This is **internal structural consistency**, reproducibility and reference-integrity QA; no independent human-annotated ground truth exists, and semantic quality Precision/Recall/F1 have **not** been established.
2. Candidate selection requires at least one shared ESCO URI. Jobs with no skill overlap are not assessed by this legacy candidate-retrieval approach.
3. Skill labels and ESCO associations inherit any upstream parsing and mapping uncertainty.
4. The frozen job snapshot may contain stale vacancies and incomplete job metadata.
5. The two recorded metadata warnings are preserved as known reference limitations; they are not silently corrected.
6. The outputs correspond to legacy Top-20, **not** the separate frozen Recommendation V2 Top-5.
7. Full rerun was not completed in the review container due to kernel termination; local validation is necessary before asserting end-to-end reproducibility.

## Input provenance

Original skill-gap artifact: `04_Resume_Job_Skill_Gap(6).zip`; ESCO Core reference: `FINAL_MEMBER_PACKAGE_VERIFIED.zip` (English ESCO 1.2.1, downloaded July 2026, CC BY 4.0). Byte hashes and relative paths are recorded in manifests.
