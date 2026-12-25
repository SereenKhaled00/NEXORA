# NEXORA GP2 — Task 1: ESCO Skills Intelligence

**Handoff and reproducibility guide**  
**ESCO reference:** English v1.2.1  
**Package scope:** ESCO validation, deterministic skill-label mapping, automated QA, and RQ3 diagnostic evaluation  
**Status:** Implementation and automated checks packaged; academic chapters and independent semantic validation remain outside this Task 1 handoff.

## 1. Purpose and scope

This component uses the normalized ESCO skills/aliases snapshot to map skill mentions to ESCO concept URIs, explicitly detect ambiguous names, and document mapping coverage. It also performs reproducible RQ3 **automated diagnostic evaluation** on the packaged resume-skill snapshot. It does **not** claim independently validated real-world mapping accuracy, and it is not an end-to-end recommendation-system evaluation.

The frozen ESCO Core cleaning notebooks remain separate from this final member package. Do not edit the underlying ESCO reference snapshots when running the packaged notebooks.

## 2. Package layout

All paths below are relative to `FINAL_MEMBER_PACKAGE/`:

```text
01_FINAL_CODE/Task1_ESCO_Skills_Intelligence/
    01_ESCO_Version_and_Validation.ipynb
    02_Skill_Mapping.ipynb
    03_Skill_Mapping_QA.ipynb
    04_RQ3_Evaluation.ipynb
    esco_skill_mapper.py
    README.md
02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/
    Input_References/          # eight immutable reference CSV snapshots
    Final_Outputs/             # skill_mapping_sample.csv
    Data_Dictionary/           # skill_mapping_data_dictionary.csv
    Manifests/                 # task1_input_inventory.csv, task1_output_inventory.csv
03_TESTS/Task1_ESCO_Skills_Intelligence/
    skill_mapping_qa_report.csv
04_EXPERIMENTS/Task1_ESCO_Skills_Intelligence/
    rq3_sampling_candidates_internal.csv
    rq3_mapping_coverage_report.csv
    rq3_unmapped_error_analysis.csv
    rq3_automated_results_summary.csv
    rq3_known_limitations.csv
05_CHAPTER_3_UPDATES/          # intentionally empty at this handoff
06_CHAPTER_4/                  # intentionally empty at this handoff
```

The `01_FINAL_CODE` folder intentionally does not duplicate the evaluation CSVs; their canonical location is `04_EXPERIMENTS`.

## 3. Input references and lineage

The eight CSV snapshots are bundled under `02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/Input_References/`:

| Snapshot | Function |
| --- | --- |
| `clean_skills.csv` | ESCO skills and preferred labels keyed by concept URI |
| `skill_alias_lookup.csv` | ESCO preferred/alternative/hidden alias records used by the mapper |
| `unambiguous_skill_alias_lookup.csv` | Prepared nonambiguous ESCO aliases for validation |
| `ambiguous_skill_aliases.csv` | Prepared ambiguity reference for validation |
| `skill_bridge.csv` | Existing proposed normalization bridge for unmapped-skill diagnostics |
| `resume_esco_skill_profiles.csv` | Existing ESCO-linked resume skill mentions for RQ3 diagnostics |
| `final_job_dataset_edit.csv` | Packaged job-source snapshot for the RQ3 source inspection |
| `linkedin_esco_job_skill_relations_CONFIRMED.csv` | Packaged job-mapping snapshot for the RQ3 source inspection |

These are **snapshots of upstream results**, not new independently verified labels. The job datasets are included to make source inspection reproducible; the reported mapping coverage is for resume skill mentions, not a measured end-to-end job-matching accuracy score.

`Manifests/task1_input_inventory.csv` records the package-relative paths, byte sizes (MiB), and SHA-256 checksums of the bundled inputs. It verifies snapshot integrity, not semantic correctness or source authenticity.

## 4. How to run

1. Extract the entire `FINAL_MEMBER_PACKAGE` directory **without moving the notebooks away from its six sibling folders**.
2. Open the extracted `01_FINAL_CODE/Task1_ESCO_Skills_Intelligence/` directory in VS Code/Jupyter. Make this directory the Python kernel's **current working directory**. Several cells use `Path.cwd()` for relative paths, while the Python module uses `__file__`.
3. Use a Python environment with `pandas`, Jupyter/IPython (for `display`) and its notebook kernel installed. No internet connection or original project directory is required for the packaged CSV inputs.
4. Restart the kernel and run all cells of each notebook **in this order**:
   - `01_ESCO_Version_and_Validation.ipynb`
   - `02_Skill_Mapping.ipynb`
   - `03_Skill_Mapping_QA.ipynb`
   - `04_RQ3_Evaluation.ipynb`
5. Check for `Data loading: PASS`, the mapping QA pass statuses, `Final QA Report: PASS`, `Final Output Validation: PASS`, and `Output Inventory: PASS`. Inspect any unexpected result rather than assuming pass from file presence alone.

**Important for reproducibility:** These notebooks save CSVs and the fourth notebook regenerates the manifests when rerun. Saving a notebook can also change its raw file SHA-256 (execution counts/outputs). The shipped `task1_output_inventory.csv` describes the **delivered frozen files**; after any rerun, edit, or save, regenerate the output manifest as the **last** step before distributing a changed package. This checksum difference does not by itself imply changed analytical results.

### Reusable mapper API

From the Task 1 code directory:

```python
import esco_skill_mapper as esm
aliases = esm.load_skill_aliases()
lookup = esm.build_alias_lookup(aliases)
result = esm.map_skill("C++", lookup)
print(result)
```

The result includes `input_skill`, `normalized_skill`, `mapping_status`, `conceptUri`, `candidate_count` and `candidate_uris`. The status rules are:

| Status | Interpretation |
| --- | --- |
| `Accepted` | Exactly one ESCO URI; `conceptUri` is set |
| `Ambiguous` | More than one candidate URI; no selected `conceptUri` |
| `Unmapped` | Nonempty normalized label with no exact alias match |
| `Unknown` | Missing or empty label |

The mapper performs exact matching after the frozen normalization procedure. It does not infer semantic equivalence for unmatched terms.

## 5. Packaged QA and evaluation evidence

The packaged, previously generated checks report:

- ESCO Core reference: **13,939 skills**; alias lookup: **100,875 records**; safe alias records: **99,408**; ambiguous alias records: **1,467**.
- Skill-mapping QA report: **5/5 PASS** on the eight-case functional mapping sample. It verifies schema, lookup consistency, status safety and SQL whitespace behavior.
- RQ3 evaluated **2,664 unique** resume skill mentions: **2,470 Accepted (92.72%)**, **80 Ambiguous (3.00%)**, **114 Unmapped (4.28%)**, **0 Unknown**. These are coverage categories, **not** semantic accuracy statistics.
- ESCO preferred-label internal reference: **13,713/13,939 (98.38%)** uniquely mapped; **226/13,939 (1.62%)** ambiguous; **0** reference labels unmatched. This is an **in-sample, ESCO-derived consistency** check, not independent ground truth.
- Unmapped diagnostics: **23/114** names with a bridge-supported proposal and **91/114** with previous mapping only. Semantic correctness is **not verified**.
- Stratified 90-case diagnostic sample: **30 Accepted, 30 Ambiguous, 30 Unmapped**; it is **not representative** of the overall population.

The source files for those figures are `03_TESTS/.../skill_mapping_qa_report.csv` and `04_EXPERIMENTS/.../rq3_automated_results_summary.csv`, `rq3_mapping_coverage_report.csv`, and `rq3_unmapped_error_analysis.csv`.

## 6. Evaluation limitations and interpretation

There is **no independent human-reviewed or external gold-standard annotation** in the packaged evaluation. The resume dataset already contains ESCO mappings, and ESCO reference tests use derived labels. Agreement between a bridge suggestion and an existing mapped URI does not establish correctness. The diagnostic 90-case sample is nonrepresentative and source context is limited. Consequently, do **not** report real-world `Precision`, `Recall`, `F1`, or final semantic mapping accuracy from these figures. See `04_EXPERIMENTS/Task1_ESCO_Skills_Intelligence/rq3_known_limitations.csv` for the seven recorded limitations.

## 7. Delivery verification and future integration

`Manifests/task1_output_inventory.csv` lists **15 expected Task 1 deliverables**, their locations, sizes and SHA-256 hashes. It is a frozen inventory and does not include itself, avoiding a self-referential checksum. `task1_input_inventory.csv` separately covers eight input snapshots.

This handoff completes **Task 1 code and automated diagnostic evaluation**, subject to the stated scientific limitations. It does not imply that Job Enrichment, Skill Gap, Course Recommendations, Recommendation V2, end-to-end integration, or the final thesis are complete. `05_CHAPTER_3_UPDATES` and `06_CHAPTER_4` intentionally remain empty pending the later writing phase.
