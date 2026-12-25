# NEXORA GP2 — Task 3 (Official): Generic ESCO-Based Skill-Gap Model

**Status:** Automated technical tests and a fixed real-data sample have passed. This is an **additive, independent** component. The frozen legacy `08_Resume_Job_Skill_Gap_Analysis.ipynb` and its Top-20 outputs are not modified or replaced.

## Purpose and contract

Given **any supplied** `(resume_id, job_id)` pair and Accepted ESCO skill URIs on the resume and job sides, the model calculates:

- **Matched Skills** = observed Resume ESCO URIs ∩ observed Job ESCO URIs.
- **Not-Evidenced Skills** = observed Job ESCO URIs − observed Resume ESCO URIs.
- **Resume-Only Skills** = observed Resume ESCO URIs − observed Job ESCO URIs (diagnostic).
- **Job-Skill Coverage (%)** = `100 × |Matched| / |Job ESCO skills|` when the job denominator is positive.
- **Candidate-Skill Coverage (%)** = `100 × |Matched| / |Resume ESCO skills|` when the resume denominator is positive.
- **Jaccard Similarity ([0,1])** = `|Matched| / |Resume ∪ Job ESCO skills|` when the union is nonempty.
- **Skill Evidence Status:** `known_complete`, `observed_partial`, `unknown_resume`, `unknown_job`, `unknown_both`.

**Crucial scientific interpretation:** “Not-Evidenced” means the supplied resume *did not provide confirmed evidence* of that ESCO skill. It **does not mean the person does not possess the skill**. The percentages measure overlap of available URI sets and are *not* recommendation-quality Precision/Recall/F1. No human-reviewed semantic ground truth was created in this Task 3.

## Handling unknown and partial evidence

Each supplied profile declares `evidence_status=complete|partial|unknown`:

- `complete`: the caller explicitly warrants the supplied accepted skill set is complete for that comparison.
- `partial`: the URI set comprises observed extracted evidence only; matching/coverage measures are **provisional**, since extraction may miss skills.
- `unknown`: no reliable skill profile was provided; its URI set is `None`, and the comparison's skills/coverage/Jaccard are **undefined** (`None`), not zero.

For the actual resume and job skill snapshots, all profiles with observed URIs are labeled `partial`; an ID absent from a snapshot is `unknown`. An empty *explicitly complete* list is distinct from unknown evidence. Zero denominators yield `None` for that specific coverage; an empty union yields undefined Jaccard.

Accepted URI validation uses ESCO Core **v1.2.1 (English CSV, downloaded July 2026, CC BY 4.0)**. Only recognized skill `conceptUri` values are counted. Job relationships classified `digital competence area` are excluded from the skill profile and counted in QA; the original input stays unchanged.

## File organization (relative to merged `FINAL_MEMBER_PACKAGE/`)

| Location | File(s) | Purpose |
|---|---|---|
| `01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/` | `generic_skill_gap.py` | Pure, generic set-based scoring and source adapters (stdlib only) |
| same | `run_generic_skill_gap.py` | Portable runner; modes `sample`, `snapshot`, or `both` |
| same | `02_Generic_Skill_Gap_Model.ipynb` | Step-by-step runnable notebook with saved tests and real-data sample |
| same | `README_Generic_Component.md`, `EXPLANATION_AR.md` | English methodology and Arabic teaching guide |
| `02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Generic_Sample_Inputs/` | 4 CSV files | Synthetic fixed resume/job accepted URI profiles; 13 sample pairs; 12 frozen real-data test pairs |
| `.../Generic_Expected_Outputs/` | `sample_expected_skill_gap.csv` | Manually specified expected results for 13 cases |
| `.../Generic_Outputs/` | 4 CSV files | Sample and real-source summary/detail results (new outputs; no changes to legacy files) |
| `.../Data_Dictionary/` | `generic_skill_gap_data_dictionary.csv` | Machine-readable meaning of component outputs |
| `03_TESTS/Task3_Resume_Job_Skill_Gap/` | `test_generic_skill_gap.py` | 26 independent test methods |
| same | `validate_generic_skill_gap.py` and 3 CSV reports | 16 QA checks, input audit, legacy sample comparisons |
| `04_EXPERIMENTS/Task3_Resume_Job_Skill_Gap/` | `generic_skill_gap_scope.md` | Evaluation scope and limits |
| `02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Manifests/` | `refresh_generic_manifest.py`, `task3_generic_component_manifest.csv` | SHA-256 checks of *additive* component files |

The existing `Input_References/{clean_skills.csv, resume_esco_skill_profiles.csv, linkedin_esco_job_skill_relations_CONFIRMED.csv}` are reused **read-only** from the previous Task 3 package. This additive ZIP intentionally does not duplicate these large existing snapshots. **Merge this ZIP into the existing `FINAL_MEMBER_PACKAGE/`**, do not nest it.

## How to run

Open `01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/02_Generic_Skill_Gap_Model.ipynb` with Jupyter/VS Code, from inside the merged package, then **Restart Kernel and Run All**.

Or run from any working directory (Python 3.10+; no extra library required for the CLI):

```bash
python FINAL_MEMBER_PACKAGE/01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/run_generic_skill_gap.py --mode both
python FINAL_MEMBER_PACKAGE/03_TESTS/Task3_Resume_Job_Skill_Gap/validate_generic_skill_gap.py
python FINAL_MEMBER_PACKAGE/02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Manifests/refresh_generic_manifest.py --verify
```

For a no-large-data check, run `--mode sample` (the fixed sample is self-contained); the full snapshot mode expects the three original Task 3 input CSVs described above. The script evaluates **a fixed 12-pair sample from the snapshots**, not all possible pair combinations; for arbitrary input pairs, use the module's `calculate_skill_gap(...)` or `evaluate_pairs(...)` functions. In particular, the component itself **never generates, filters, or reranks candidates**.

The notebook requires Jupyter; its other computations use Python standard library. If using Python environments without Jupyter, the two CLI commands above provide the computational and QA checks.

## Independently checked outcomes

- **26/26 unit tests:** set logic, all requested metrics, unknown/partial evidence, duplicates, invalid ESCO URIs, empty denominators, ordering.
- **13/13 fixed manually specified expected-output cases:** including empty, disjoint, overlap, missing and partial evidence.
- **12/12 fixed real-source pairs:** 10 observed pairs and 2 intentionally unknown profiles.
- **16/16 automated QA checks:** input integrity and saved legacy comparisons; 10/10 matched counts and job-coverage values reproduce the saved legacy overlap measurements (to the legacy 2-decimal rounding).
- Source audit: **32,099** resume ESCO skill links, **878,724** job–ESCO relationship rows; 2,476 observed resume profiles, 119,626 observed job profiles, 13,939 ESCO skills in reference, 84 general digital competence relationships excluded. No duplicate or invalid URI link rows were observed in these fixed snapshots.
- Original source CSVs were SHA-256 identical before and after executing the new model.

**Limits:** Those tests verify code correctness for fixed expected cases and reference-set consistency. They do **not** establish independent semantic precision/recall/F1; that belongs to separately scoped Task 4/RQ4. The provenance of skill evidence and any inaccurate upstream ESCO mappings remain limitations.

## Reproducibility & integration

The legacy Top-20 notebook and files remain frozen. This generic Task 3 code accepts arbitrary *preselected* pairs, so it can later be applied to Recommendation V2 Top-5 **without changing V2 job selection, ordering or 70/30 scoring**. Any future change in accepted skill sources must be documented and analyzed separately; gaps and course suggestions can change even if the job ranking is frozen.

After locally saving/rerunning notebooks, execute `refresh_generic_manifest.py` to update hashes of newly delivered Task 3 files **only**. Never overwrite old manifests or original component outputs from this add-on.
