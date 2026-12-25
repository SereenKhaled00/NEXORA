# NEXORA GP2 — Task 2 (Official): LinkedIn–ESCO Job Skills

## What this delivery contains

This Task 2 directory contains **two separate components**:

**A. Official Task 2 — LinkedIn–ESCO Job Skills Validation (NEW):**
- `02_LinkedIn_ESCO_Job_Skills_Validation.ipynb` — explanatory six-step runnable notebook.
- `job_skills_component.py` — reusable validation, accepted-ESCO relations, evidence-aware job profiles.
- `run_job_skills_validation.py` — command-line runner, report and manifest generation.
- `03_TESTS/Task2_Job_Enrichment/Job_Skills/test_job_skills_component.py` — eight fixed synthetic unit tests with explicit expected outcomes. A separate 12-check fixture-to-expected-outputs test is saved as `run_fixed_sample_validation.py`.
- `03_TESTS/.../Job_Skills/Sample_Fixtures/` — reproducible sample input and expected output CSVs.
- `02_FINAL_DATA/Task2_Job_Enrichment/Input_References/` — complete frozen snapshot inputs.
- `02_FINAL_DATA/Task2_Job_Enrichment/Final_Outputs/Job_Skills/` — accepted relations, excluded audit, per-job ESCO profiles.
- `02_FINAL_DATA/Task2_Job_Enrichment/Data_Dictionary/job_skills_data_dictionary.csv` — output field definitions.
- `03_TESTS/Task2_Job_Enrichment/Job_Skills/` — 17-check QA and source metrics.
- `04_EXPERIMENTS/Task2_Job_Enrichment/Job_Skills/` — summary, diagnostic sample, limitations.

**B. Legacy recommendation metadata enrichment (PRESERVED):**
- `Job_Recommendation_Enrichment.ipynb` — old 49,520-row Top-20 recommendation **metadata** enrichment.
- `02_FINAL_DATA/Task2_Job_Enrichment/Final_Outputs/resume_job_recommendations_enriched.csv` and summary, plus legacy QA reports under `03_TESTS/Task2_Job_Enrichment/`.
- Legacy QA was saved at 14/14 PASS, **not** new ESCO job relationship semantic validation; no frozen V2 Top-5 values are modified.

## Input snapshot and provenance

- English ESCO **v1.2.1** CSV reference (`clean_skills.csv`), downloaded July 2026, **CC BY 4.0**.
- `linkedin_esco_job_skill_relations_CONFIRMED.csv` — upstream fixed snapshot from the user's Task 3 Input_References, copied *byte-for-byte*.
- `final_job_dataset_edit.csv` — LinkedIn snapshot with **123,849** unique job IDs. The new validator reads only its `job_id` column; no description texts are needed.
- `resume_job_recommendations.csv` — old input kept solely for the separate legacy metadata enrichment.
- `task2_input_inventory.csv`: precise filenames, byte sizes, SHA-256 for all four packaged inputs.

## Verified official Task 2 findings

| Measure | Value |
|---|---:|
| LinkedIn jobs in frozen snapshot | 123,849 |
| Original job–ESCO relation rows | 878,724 |
| Jobs with raw ESCO relations | 119,626 |
| Distinct original ESCO concept URIs | 3,353 |
| Duplicate `(job_id, conceptUri)` pairs | 0 |
| Invalid ESCO URI formats | 0 |
| URIs absent from ESCO reference | 0 |
| Accepted **granular** Job–ESCO relationships | 878,640 |
| Excluded generic digital competence area rows | 84 |
| Jobs with accepted ESCO evidence | 119,626 |
| Jobs with no accepted ESCO evidence (`unknown`) | 4,223 |
| Source-reference QA | **17/17 PASS** |
| Fixed-case synthetic tests | **8/8 PASS** |
| Sample input vs pre-specified expected output | **12/12 PASS** |

The 84 excluded rows belong to **three valid ESCO URIs** labelled `digital competence area` in the upstream relation file; their ESCO Core `skillType` and `reuseLevel` metadata are empty. Their URIs are not missing or invalid; exclusion is an **explicit conservative policy** to prevent generic competence areas from being treated as accepted granular skills. Every excluded row is preserved in `job_esco_skill_excluded_relationships_audit.csv`.

The 4,223 LinkedIn jobs with no accepted rows are labelled `unknown`, **not** `no skills required`. The job-level JSON list `accepted_esco_skill_uris` is the standardized input for future generic Resume–Job Skill Gap calculations.

## How to run

Extract into the existing `FINAL_MEMBER_PACKAGE` so all `01_FINAL_CODE`, `02_FINAL_DATA`, `03_TESTS`, `04_EXPERIMENTS` folders share one root (never nest `FINAL_MEMBER_PACKAGE/FINAL_MEMBER_PACKAGE`). Use Python 3 with `pandas`, `numpy`, `nbformat` (for notebook editing only), Jupyter/VS Code.

**Notebook method:** Open `01_FINAL_CODE/Task2_Job_Enrichment/02_LinkedIn_ESCO_Job_Skills_Validation.ipynb`, choose `Restart Kernel and Run All Cells`.

**Command-line method:** From the code directory run:

```bash
python run_job_skills_validation.py
python test_job_skills_component.py
python ../../03_TESTS/Task2_Job_Enrichment/Job_Skills/run_fixed_sample_validation.py
```

Both methods read all inputs from the **package itself**, regenerate outputs and QA in the appropriate Task 2 subdirectories, and do not touch Task 1, Task 3 or any frozen V2 data.

`task2_output_inventory.csv` contains SHA-256 for the *as-delivered* code/output files. After notebook execution or saving, regenerate the inventory via `python run_job_skills_validation.py` and avoid subsequent edits before checking. `03_TESTS/Task2_Job_Enrichment/check_package.py` verifies the inventories and saved legacy QA.

## Scientific boundaries and known limitations

1. This component provides **Automated ESCO Reference Validation, structural QA, fixed synthetic tests and reproducibility**. No independent human-annotated ground truth or semantic Precision/Recall/F1 is claimed.
2. `CONFIRMED` in upstream source filename is not new semantic verification. Some upstream ESCO skill associations may still be wrong.
3. Missing accepted job evidence is **Unknown** rather than a claim that the job needs no skill.
4. The 84 generic category relationships are separately auditable; accepted URI list excludes them by policy.
5. Legacy Top-20 metadata enrichment is distinct from Job–ESCO Skills and frozen Recommendation V2 Title-Based Top-5. No 70/30 scoring or ranking change is made.
6. The snapshot's temporal freshness / current listing availability are not verified.

See `04_EXPERIMENTS/Task2_Job_Enrichment/Job_Skills/validation_limitations.md` and the generated data dictionary for implementation details.
