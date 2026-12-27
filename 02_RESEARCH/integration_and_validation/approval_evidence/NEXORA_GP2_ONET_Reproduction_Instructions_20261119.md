# NEXORA GP2 — O*NET Final Audit / Approved Reference Release

**Date:** 19 November 2026  
**Scope:** O*NET (reported project source release 30.3), cleaned source snapshots, 12 relational tables, related title lookups, and reproducible integration workflow.  
**Release decision:** **APPROVED for GP2 reference-data use**. Independent reconstruction from the 14 cleaned inputs passed: 52/52 code cells and 13/13 CSV outputs matched the approved reference data by parsed rows and columns. This is an occupation-data integrity approval, not a claim about job-recommendation accuracy or manual verification of every job title.

## Folder layout

- `00_Original_Workbooks/` — all 14 uploaded O*NET Excel source workbooks (archived unchanged under canonical names).
- `01_Runnable_Workspace/` — 14 canonical cleaned CSV inputs + `Integration_PORTABLE.ipynb`.
- `02_Approved_Reference_Tables/` — 12 canonical integrated tables, integration summary, and three auxiliary normalized-title lookup files.
- `03_Evidence_And_Docs/` — final audit, manifest, independent replay evidence, validation script, and Abilities QA.
- `04_Original_Notebook_And_Abilities/` — immutable original `Integration(4)` copy, Abilities source checkpoint, and Abilities reproducible notebook plus input material.
- `05_Historical_Cleaning_Notebooks/` — standalone source-cleaning notebooks, not independently rerun here (other than Abilities).

## Reproduce the integrated O*NET tables

1. **Extract ZIP** to a writable folder. Keep folder layout unchanged.
2. Use a Python/Jupyter environment (independent test used **Python 3.13.5, pandas 2.2.3, NumPy 2.3.5**, scikit-learn 1.8.0). A Jupyter Python 3 kernel is required.
3. Open **`01_Runnable_Workspace/Integration_PORTABLE.ipynb`** from within its folder. Ensure the notebook working directory is `01_Runnable_Workspace` (its first cell prints the input folder and checks `clean_occupation_data.csv`).
4. Click **Run All**. This creates `01_Runnable_Workspace/Integration/` with 12 tables + `onet_integration_summary.csv`. Never run output into the archived `02_Approved_Reference_Tables` folder.
5. From the bundle root, run:

   ```bash
   python 03_Evidence_And_Docs/verify_generated_against_approved.py
   ```

   It compares the resulting 13 CSVs against the approved reference values **row by row**, including headers and ordering. The independent audit produced **13/13 PASS**.

## What was changed (only in the runnable copy)

The original `Integration(4).ipynb` is archived byte-for-byte. The portable copy changes ONLY four late-stage documentation cells (original 0-based indexes **98, 99, 100, 102**): iteration over `globals()` is made safe with `list(globals().items())`, and three hardcoded Windows paths are replaced with the existing `BASE_PATH`/`OUTPUT_PATH`. **All integration and validation logic remains unchanged.** The first test hit the harmless documentation-cell dictionary-resize issue; after this fix a clean full rerun passed.

## CSV comparison note

The independently rebuilt CSVs are *row-and-value identical* to the approved snapshots. The file-byte SHA-256 hashes differ because CSV serialization can differ between saved executions; the canonical manifest hashes intentionally describe **the approved uploaded snapshot files**, not the newly generated rerun files.

## Abilities provenance

The old `Abilities Data-checkpoint(1).ipynb` has cleaning code embedded in Markdown and cannot replay directly. `Abilities_Cleaning_Reproducible.ipynb` is an independent execution copy, verified against **92,976 × 15** source-to-cleaned values. Run it from `04_Original_Notebook_And_Abilities/Abilities_Reproducible_Inputs/` if desired; it writes a separate `reproduced_abilities/` output and never overwrites the approved cleaned data.

## Approval and limitations

- The user/data owner confirmed a successful recent original-notebook review; the fresh independent rerun and 13/13 file-value comparison provide additional execution evidence.
- Original source workbooks are archived. The other 13 standalone *raw-to-clean* notebooks were not rerun during this final-audit packaging step; **the integration run starts from the 14 approved cleaned CSVs**.
- 93 of 1,016 occupations have no Job Zone (optional source coverage), not a broken reference.
- The O*NET 30.3 project release label follows earlier project documentation; this handoff does not independently authenticate the official release with the upstream vendor.
- The additional title lookups are structurally validated snapshots, not produced by `Integration_PORTABLE.ipynb` itself.
- Do not use any related-occupation or mapping similarity score as a candidate-to-job suitability estimate.
- When source data or cleaning code changes, create a **new** release/manifest, not a silent overwrite.

**Core deliverables:** `ONET_Final_Audit_Report_20261119.md` + `ONET_Approved_Canonical_File_Manifest_20261119.csv` + `02_Approved_Reference_Tables/` + this README.
