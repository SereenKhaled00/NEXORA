# Comparison: Project 1 pipeline (Resume_Intelligence.zip, v1.0, 2026-08-08) vs the pipeline in this package

Numbers were computed from the old final outputs (`Output/*.parquet`) and the new `processed/` files.

| Item | Project 1 (old) | This package (new) | Note |
|---|---|---|---|
| Raw file | `Resume.csv`, 2,484 rows | `Resume_pdf.csv`, 2,484 rows | Same IDs; `Resume_str` identical in all 2,484 rows |
| Cleaned / final resumes | 2,481 | 2,481 | **Same 2,481 IDs** (0 different) |
| Profile fields | 92 (curated, mostly counts and statuses) | 43 in the notebook table, 49 in the builder output (includes the lists of skills and the text) | Different design |
| Accepted resume–ESCO pairs | 5,305 | 32,099 | |
| Resumes with ≥1 ESCO skill | 1,676 | 2,476 | |
| Distinct ESCO skills used | 346 | 1,597 | |
| Mean ESCO skills per resume | 2.1 | 12.9 | |
| Old pairs also in new | 5,153 of 5,305 (97.1%) | | 152 old-only pairs (e.g. "draft press releases" 42, "create training materials" 21) |
| Employment records (jobs) | 11,388 (2,448 resumes) | 11,733 (2,476 resumes with jobs) | 8,472 match on resume + title |
| Resumes with a primary O*NET occupation | 452 (18.2%) | 1,647 (66.4%) | |
| Same SOC when both have one | 434 resumes: 68.2% equal | | Different rule for choosing the primary occupation |
| Related-occupation options | 8,980 rows (`resume_related_occupation_options`) | not produced | New package does not include them |
| Final validation | 77 checks, 77 PASS | 40 checks (notebook 9): 37 PASS, 3 WARN | Not comparable one-to-one |

Reading: the **data and cleaning agree exactly**. The two pipelines differ in how strict the ESCO and O*NET mapping is. Project 1 accepted only a few, strictly controlled, mappings (with review stages); the new pipeline accepts more by rules. Neither precision has been measured by independent reviewers.
