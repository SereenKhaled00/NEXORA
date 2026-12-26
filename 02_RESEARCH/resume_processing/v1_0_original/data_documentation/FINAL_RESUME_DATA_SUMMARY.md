# Final Resume Data Summary (Task 1)

All numbers are recomputed by `03_TESTS/qa_data_validation.py` (see `03_TESTS/qa_results/final_resume_data_summary.json`).

## 1. Raw dataset
- File: `raw/Resume_pdf.csv` (sha256 in `input_versions_manifest.csv`), Kaggle Resume Dataset (Snehaan Bhawal), CC0.
- 2,484 rows, 4 columns: `ID`, `Resume_str` (plain text), `Resume_html`, `Category`.
- 2,484 unique IDs; 24 categories (22 to 120 resumes each: BPO 22, AUTOMOBILE 36, AGRICULTURE 63, … INFORMATION-TECHNOLOGY 120).
- 2,484 PDF files, exactly one per ID (`raw/pdf_data/<Category>/<ID>.pdf`); CSV text vs PDF text similarity: mean 99.99%.

## 2. From raw to final (the funnel)

| Step | Resumes | Detail |
|---|---|---|
| Raw | 2,484 | |
| Empty text | −1 | ID 12632728 (BUSINESS-DEVELOPMENT): no text in the CSV and none in the PDF |
| Exact duplicates | −2 | ID 28398216 (FINANCE) = copy of 19147603; ID 37473139 (AVIATION) = copy of 16850314. First copy kept. Logged in `final_outputs/duplicates_removed.csv` |
| **Final profiles** | **2,481** | one profile per resume, IDs unique |
| Usable for matching | 2,476 | model text not empty and at least one accepted ESCO skill (5 resumes have none) |

The exploratory analysis counted 4 rows with duplicated text: these are the 2 pairs above (2 kept, 2 removed).

## 3. Cleaning rules (notebook 2 / `nexora_resume/text_cleaning.py`)
1. Empty = no non-space character. Main source is the CSV text; the PDF text is used only if the CSV is empty.
2. Duplicate = same text after lowercasing and collapsing spaces; first occurrence kept.
3. Unicode NFKC; bullets and dashes unified; control and zero-width characters removed; spaces collapsed.
4. Emails, links and phones (10+ digits) replaced by `[EMAIL]`, `[URL]`, `[PHONE]` (36, 201 and 176 masked). No contact detail remains in the 20 text columns.
5. Three texts stored: cleaned, normalized (lowercase), model text (no punctuation; numbers and C++, C#, .NET, Node.js kept).
6. `Category` is kept as descriptive metadata only; it is never used for matching.

## 4. Why numbers differ between versions
- **Report (3.3) says 2,484** = raw source resumes. **Pipeline says 2,481** = after removing 1 empty and 2 duplicates. Both are correct; they count different stages.
- **2,476 vs 2,481:** 5 profiles have no accepted ESCO skill, so they are not marked usable.
- **ESCO resume skill file: 32,510 rows (old) vs 32,099 (final).** The old file was made before the blocklist of ambiguous short names. 411 resume–skill pairs were removed and none added; the largest are "blockchain consensus mechanisms" (92, from POS = point of sale), Visual Basic (91), computer programming (36), augmented reality (34) and cable-propelled transit (32). List: `03_TESTS/qa_results/esco_old_vs_new_removed_skills.csv`. Old files kept in `previous_versions/`.

- **Project 1 (GP1) pipeline vs this package.** The raw file and the cleaning are identical: same 2,484 rows (text identical), same 2,481 final IDs. What differs is the strictness of the mappings: GP1 accepted 5,305 resume–ESCO pairs (2.1 per resume, 1,676 resumes) and 452 primary occupations; this package accepts 32,099 pairs (12.9 per resume, 2,476 resumes) and 1,647 primary occupations. The team decision is to keep this package as the final version and to describe the difference in Chapter 3. Full table: `03_TESTS/qa_results/OLD_PROJECT1_vs_NEW_comparison.md`.

## 5. Final profile status
2,481 profiles: 1,367 complete, 1,114 partial, 0 weak (completeness = share of 6 parts filled).
