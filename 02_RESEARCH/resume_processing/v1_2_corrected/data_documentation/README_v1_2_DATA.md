# Resume Processing v1.2: corrected version for the team (AUD-02, AUD-08, AUD-09)

Prepared by Maymona, 11 December 2026. **Status: official operational version, confirmed by Sereen.** It replaces v1.0 as the operational input. v1.0 and v1.1 are kept unchanged as historical baselines.

## What to use

| Who | File (in `DATA_v1_2/`) | Changed vs v1.0? |
|---|---|---|
| Layan (direct recommendations, related occupations) | `resume_profiles.csv` | Yes: 345 of 2,481 resumes |
| Layan (O*NET inputs) | `resume_onet_titles.csv`, `resume_jobs_onet.csv` | Yes |
| Salma (skill gap, courses) | `resume_esco_skill_profiles.csv`, `resume_esco_skills.csv` | **No, byte-identical** to v1.0 |
| Salma (AUD-09) | `AUD-09_RAW_SKILLS_FOR_SALMA/` | New |
| Everyone (details) | `resume_experience.csv`, `resume_jobs.csv` | Yes |

SHA-256 of the main files:
- `resume_profiles.csv`: `6e8e1465897d170421a9323b4194b138b3c80b048bb51b4fa202444f067028a5` (v1.0 was `d6d70782...`)
- `resume_esco_skill_profiles.csv`: `e1f1177fe2788f25b6255125702186326af5e3b5880fe3b31e01845e1356f707` (same as v1.0)

All files and their hashes: `SHA256_MANIFEST.csv`.

## What changed from v1.0 (all rules)

| # | Problem (audit) | v1.2 rule | Effect |
|---|---|---|---|
| 1 | "to" stored as the end date (1,535 jobs, 317 resumes) | Date elements that are only a separator (`to`, `-`) are dropped before reading start and end | 0 separator ends remain |
| 2 | Hyphen end dates (15906625, 8 jobs, p. 58) | Same rule (`-` is a separator) | 15906625: 4.0 -> 12.0 years |
| 3 | Missing end date (31111279, p. 58) | If the HTML has a start but no end, the end is taken from the PDF text of the same resume **only if** no other job in the resume has the same start and exactly one "start to/- end" range starts with it. Otherwise the 12-month default stays | 2 jobs recovered (31111279: 06/2008; 25729119: December 2000). 250 jobs still have no end date (ambiguous: mostly a job listed twice in the same resume): 243 keep the default and 7 have no valid start date, so they are excluded |
| 4 | Tie-breaking of concurrent jobs (16332348, p. 58) | Latest job = latest end; on equal end the later start; on a full tie the first job in the resume | 16332348 -> Support Analyst. Changes the latest title of 29 resumes vs v1.1 (16332348 + 28 others with equal end dates; all listed) |
| 5 | Reversed dates (8 jobs) | Kept excluded (`end_before_start`, 26 jobs in total); no guessing of the intended order | 31162167 still has no dated job (header-title fallback) |
| 6 | Reference date December 2017 (AUD-08) | Now a parameter: `frozen_params.json` (2017-12, default for this historical dataset) or env `NEXORA_REFERENCE_DATE=YYYY-MM` / `load_params("YYYY-MM")` (e.g. the upload date for live resumes) | Default unchanged, so no other value changes |

Nothing else changed: same sections, skills, ESCO mapping, O*NET lookup, thresholds and acceptance rules.

## Field changes (resumes out of 2,481)

| Field | v1.0 -> v1.2 | v1.1 -> v1.2 | (v1.0 -> v1.1, reported in 4.4.5) |
|---|---|---|---|
| total_experience_years | 318 | 3 | 316 |
| experience_level | 282 | 1 | 281 |
| has_current_job | 210 | 1 | 209 |
| latest_title | 53 | 29 | 27 |
| primary_onet_soc | 3 | 3 | 2 |
| occupation_source | 24 | 14 | 10 |
| ESCO skills | 0 | 0 | 0 |

Primary O*NET changes v1.0 -> v1.2: 15479281 (11-2032.00 -> 27-2012.00), 20082776 (13-2011.00 -> 13-1023.00), 28298773 (13-2011.00 -> 11-3031.01). 16332348 is back to its v1.0 occupation.

Per-resume details: `COMPARISON/ALL_CHANGED_RESUMES_v1_0_vs_v1_2.csv` (345 rows), `COMPARISON/RESUMES_CHANGED_v1_1_vs_v1_2.csv` (32 rows), `COMPARISON/CHANGED_COLUMNS_COUNTS.csv`, `COMPARISON/FILE_HASHES_v1_0_v1_1_v1_2.csv`.

**Important for Layan:** the earlier Top-5 impact (25 resumes) was measured on v1.1. v1.2 changes the latest title of 29 resumes compared with v1.1, so the impact must be measured again on v1.2. Do not reuse the v1.1 numbers.

## Reference date evidence (AUD-08)

- 20,835 explicit year values (start and end of all jobs). Quantiles: p50 2010, p75 2014, p90 2015, p95 2016, **p97 2017**, p99 2019; max 2021. 414 values are after 2017.
- p97 = `quantile(0.97)` with linear interpolation on all explicit start and end years, truncated to a whole year; month = December.
- 184 jobs (87 resumes) start after December 2017; 76 of them are "Current". Rule: a Current job ends at the reference date but never before its start, so such a job counts as 1 month. Non-current jobs after 2017 keep their stated dates.
- Year counts: `QA/reference_date_year_distribution.csv`; numbers: `QA/experience_report.json`.

## QA

- Notebooks 5-9 re-run on v1.2: notebook 9: 37 PASS, 0 FAIL, 3 WARN (same as v1.0/v1.1); 0 contact leaks; 2,481 profiles, 2,476 usable.
- Acceptance tests `CODE_v1_2/test_v1_2.py`: 18/18 PASS (`QA/v1_2_acceptance_tests.csv`).
- Independent builder (`nexora_resume` 1.2.0) vs notebooks: 500 resumes (all 345 changed + 155 random), 17 columns, **0 mismatches** (`QA/BUILDER_vs_NOTEBOOK_REGRESSION.json`).
- Edge cases: `QA/EDGE_CASES_v1_2.csv`.

## Reproduce

Python 3.12.4, pandas 3.0.2, numpy 2.4.4, beautifulsoup4 4.15.0, lxml 6.1.3, rapidfuzz 3.14.6, pyarrow 26.0.1, nbconvert 7.17.2, PyMuPDF 1.28.2. All 9 notebooks are in `CODE_v1_2/notebooks/`. Notebooks 1-4 are unchanged (their outputs are byte-identical to v1.0: sections, skills lists, ESCO skills); notebooks 5-9 were re-run for v1.2. Run them in order inside the project folder (needs `raw/` and `02_FINAL_DATA/`), then `python -I code/test_v1_2.py`.

## Not in this package

- RQ2 re-evaluation on v1.2 and the 36-resume automated adjudication (AUD-04): done, see `rq2_evaluation/`.
- NER name masking (AUD-12): optional, not started until the team agrees.
