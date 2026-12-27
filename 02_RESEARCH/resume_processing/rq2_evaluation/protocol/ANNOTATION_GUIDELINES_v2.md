# NEXORA GP2 — RQ2 Human Annotation Guidelines v2

> **Note, added later.** This is the original annotation plan. The submitted labels were prepared with AI assistance and were not independently verified by humans, so the words "human" and "independent" below describe the plan, not the outcome. See `../README.md`.

**Protocol revision:** 2026-11-20-RQ2-v2. **Scope:** Frozen extraction outputs on 120 sampled resumes; 36 receive an independent second review. These sheets contain **no system predictions**. This revision clarifies how to **evaluate** existing outputs; it does **not** change the extraction code or its frozen predictions.

## What to submit

Use the two supplied CSVs: `*_FIRST_REVIEW_60.csv` and `*_SECOND_REVIEW_18.csv`. Inspect `pdf/<resume_id>.pdf` for each row. Review from the original PDF only; do not seek system outputs, dataset category labels, or the other reviewer's answers. Each reviewer submits **both completed CSVs** confidentially to Maymona. The first and second review cases are different for each reviewer. Do not rename or edit `resume_id`, `pdf_reference`, or `reviewer_id`.

## Field status rules (mandatory for each field)

Each ground-truth field `gt_X` has a corresponding `status_X`.

| `status_X` | Meaning | What to put in `gt_X` | Scoring |
|---|---|---|---|
| `NOT_REVIEWED` | Not examined yet | **Blank** | Incomplete; cannot finalize |
| `PRESENT` | Reviewed; source contains readable, definite reference value(s) | Value(s) according to the field's format | Included |
| `ABSENT` | Reviewed carefully; no such information in the source | `__NONE__` for skills/education/job_titles/dates/employment_records; `false` for summary_present | Included; an empty prediction is **not** a true-positive extraction |
| `AMBIGUOUS` | Source exists but interpretation cannot be responsibly decided | Blank; explain in `review_notes` | Excluded from that field's metrics; report count |
| `UNREADABLE` | PDF content cannot be read reliably for this field | Blank; explain in `review_notes` | Excluded from that field's metrics; report count |
| `UNKNOWN_EDUCATION` | **Education field only**: education is mentioned but attained level cannot be established | `unknown`; explain why | Excluded from **education** P/R/F1; report count |

Never use an empty cell to mean absent. If a particular field is `AMBIGUOUS` or `UNREADABLE`, other judgeable fields **must still be annotated**. Set overall `annotation_status=completed` when every field has been examined (none are `NOT_REVIEWED`), and notes are present for any `AMBIGUOUS`, `UNREADABLE`, or `UNKNOWN_EDUCATION`. Otherwise keep `pending`. An unclear education level is not the same as missing education. When an entire PDF is unreadable, mark all six fields `UNREADABLE` with a note rather than inventing answers.

## 1 — ESCO-standardized skills (`gt_skills`)

**What is evaluated:** accepted ESCO-normalized/canonical skill labels in the *frozen* `resume_esco_skills.csv` projection, **not** raw extracted mentions and **not** an independent raw-skill extraction F1. The model's `pred_skills` was built from `canonical_skill` after accepted ESCO linking. Across the 120 frozen predictions, **all 464 distinct canonical labels** were found in the supplied ESCO preferred-label reference.

- Enter distinct (deduplicated) **ESCO preferred labels** exactly as in `ESCO_PREFERRED_LABELS_REFERENCE.csv`, joined with ` | `. Include knowledge and skill/competence concepts if supported by the CV and present in the taxonomy. Do not simply copy keyword strings from the PDF.
- For a clear synonym or abbreviation in the source, use `ESCO_ALIAS_REFERENCE.csv` to identify the **unambiguous** ESCO canonical label, then record its *preferred label* (not the alias) and optionally note the original wording. Do not automatically accept fuzzy/ambiguous aliases. If an alias refers to multiple concepts, use the source context and the ESCO descriptions; if unresolved, set `status_skills=AMBIGUOUS`, note the uncertain mention, and do not guess.
- No automatic synonym equivalence is applied at **scoring** time. Both GT and system output are compared by exact canonical preferred-label text after Unicode NFKC, case folding and whitespace collapsing. No fuzzy/embedding/semantic matching, no stem/plural fixes. Because each GT item is already a canonical label, equivalence is resolved during independent annotation, not silently during scoring.
- If an unambiguous resume skill has no defensible mapping to ESCO, note the phrase in `review_notes` as `unmapped skill: ...`. Do not fabricate an ESCO label. If there are no supported standardized ESCO concepts, mark `ABSENT` / `__NONE__`. The resulting metric is **ESCO-standardized skill identification**, not coverage of all raw skills mentioned in the resume.
- The original source and ESCO reference are independent of the system's predictions. The reference sheet contains many concepts, not a shortlist of predicted labels.

## 2 — Education (`gt_education_level`)

Allowed `PRESENT` values: `doctorate`, `master`, `bachelor`, `associate`, `diploma_or_school`. Use the highest **clearly evidenced attained/completed** qualification; do not infer degrees from job titles or the dataset's Category. If the PDF contains no education information, `status_education_level=ABSENT`, `gt_education_level=__NONE__`. If education is mentioned but an attained level is not ascertainable, `status_education_level=UNKNOWN_EDUCATION`, `gt_education_level=unknown`, with a note. If the education text cannot be reliably read, use `UNREADABLE`, not `unknown`.

In scoring, the frozen prediction `unknown` is treated as **no asserted degree**. A system and GT that both lack evidence produce no education true-positive. Unknown-education and unreadable/ambiguous cases are explicitly excluded with counts, not scored as correct.

## 3 — Work-history job titles (`gt_job_titles`)

Enter each job title **as written** in the professional experience section, in source order, separated by ` | `. Preserve repeated titles if they correspond to separate jobs. Do not include the applicant's headline title, education entries, or project names unless unambiguously described as work history. Strict normalized text comparison; no synonym/occupation-title equivalence. If no work job titles: `ABSENT` / `__NONE__`.

## 4 — Employment dates (`gt_dates`)

**Primary evaluation policy: STRICT TEXT matching, *not* calendar/date equivalence.** Enter only explicit employment start and end expressions **as written** in the PDF, in work-record/source order, separated by ` | `. Split date ranges into their identifiable start/end components. The system predictions contain raw `start_text` / `end_text` strings. The comparison normalizes Unicode, case and whitespace **only**.

- Partial source date like `2018` or `Jun 2018` remains exactly that precision; do not invent month/day.
- Missing start/end date is **omitted** from `gt_dates` (but the employment record below retains a blank component). If **all** work dates are absent, mark `ABSENT` / `__NONE__`.
- `Present`, `Current`, `Now`, etc. remain as written; `Present` and `Current` are **not considered equivalent** in the primary score. Case variations like `PRESENT` and `present` do match.
- `06/2011`, `Jun 2011`, and `June 2011` are **not equivalent** in this primary score, even if referring to the same month. A future optional date-equivalence analysis must be separately specified and reported as a different metric; it is **not** used here.
- If the PDF has an inseparable/ambiguous range that cannot be attributed to an employment record, choose `AMBIGUOUS`, document it, do not force a date guess.

## 5 — Linked employment records (`gt_employment_records`)

Enter one token per separate employment experience as `Job Title#Start Text#End Text`, with tokens separated by ` | `. **The complete triplet** must match (title + start + end). The order of records does not affect scoring, but **duplicate records count**. Example with a missing start date: `Nurse##Present`; with no end: `Analyst#2018#`; only a date record with no title, if clearly professional experience: `#2018#2020`. Do not infer a missing component. If there is no professional-employment record: `ABSENT` / `__NONE__`.

The `#` and ` | ` characters are reserved separators in these CSV annotations; if they appear literally in a source title or date, describe in `review_notes` and flag the affected field `AMBIGUOUS` rather than creating a malformed record. No employer/organization, job-duty text, or work-duration verification is part of **this** triplet metric. A partly correct record (e.g., title correct, end date wrong) does not earn partial triplet credit; titles and dates are scored separately as other fields.

## 6 — Professional summary existence (`gt_summary_present`)

This evaluates **presence of an identifiable professional summary/summary-of-qualifications paragraph/section**, **not** the quality or content of the generated summary. `PRESENT` -> `true`; `ABSENT` -> `false`. If headings or layout make existence genuinely undecidable, use `AMBIGUOUS` (blank GT with note). Precision/recall/F1 are **positive-class detection** (`true`), not positive/negative label-set matching: `false` vs `false` is a **true negative**, not a true positive.

## Review, agreement, and exclusions

- Two independent reviewers: Layan evaluates 60 as primary and 18 other-person cases as secondary; Salma does the inverse. Overlapping cases: 36 (30% of 120); neither reviewer may see the other's answers until both submissions are locked.
- The coordinator checks every sheet, documents all field status/value disagreements on the 36 overlaps, and sends conflicts (including ambiguous/unknown statuses) to Sereen for **adjudication from the source**, still without system predictions. The 84 single-reviewed cases use the primary annotation unless flagged uncertain; Sereen may adjudicate flagged cases.
- Maymona builds one final 120-row ground truth. Only then does she unlock the coordinator-only `FROZEN_SYSTEM_PREDICTIONS_DO_NOT_SHARE.csv` for scoring. No optimization on these test labels.
- `AMBIGUOUS`, `UNREADABLE`, `UNKNOWN_EDUCATION` are **abstentions/exclusions at field level**, never false negatives or auto-successes. Report excluded counts per field. A field with `ABSENT` source evidence remains in evaluation and may generate system false positives.
- Report item-level micro TP/FP/FN and precision/recall/F1 by field. For summary presence use binary TP/FP/FN/TN. For education evaluate observed categories, counting a wrong category as one FP and one FN. If a denominator is zero, report **N/A** rather than zero or invented accuracy.
- Report reviewer field agreement separately; exact agreement rates are not extraction accuracy, and Cohen's kappa (where meaningful for categorical fields) should be calculated independently from the extraction F1.
- Report that strict text matching can penalize equivalent date formats and variants of job titles. This was fixed **before** reading model predictions as reference labels or reviewing target examples. Do not retrospectively change this protocol using test-set errors.

## Submission checklist

1. For every row, inspect the PDF; assign six field statuses and values according to this policy.
2. Fill `review_notes` when ambiguous/unreadable/unknown, and for unlinked aliases or source-format concerns.
3. Set `annotation_status=completed` only after six statuses are decided.
4. Submit the two CSV files securely to Maymona. Keep PDF and annotations in the restricted project workspace; do not post to public storage.
