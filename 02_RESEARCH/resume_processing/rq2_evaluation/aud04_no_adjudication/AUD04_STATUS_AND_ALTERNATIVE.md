# AUD-04: status and the alternative analysis (no adjudication)

> **Earlier stage, kept for the record.** This document was written before the automated, rule-based adjudication of 25 December 2026. The current status is in `../README.md`, and the current result is in `../aud04_automated_adjudication/`.
> - Statements below that the disagreements were "not resolved", or that adjudicated F1 values are "not reported", describe this earlier stage only. The proposed report texts in section 4 are also from this stage.
> - Still valid: no human adjudication was performed, the two AI-assisted drafts are not used in any number, and the main skills result is F1 = 0.400.
> - Correction: the 53 disagreements are in 28 resumes, not 29.
> - The 120-resume values for job titles and employment records in section 3 were computed before two reference-format corrections. The current values are 0.941 and 0.933.

## 1. Status, stated plainly
- **No human adjudication was performed.** The disagreements on the 36 double-annotated resumes were not resolved by the annotators, by the coordinator or by the team lead.
- **The RQ2 reference stays the "Primary-Annotated Reference (non-adjudicated)"** (Protocol v2.1).
  - It includes source-based drafts.
  - The annotators' review of it was a declaration only.
  - It must not be called "verified", "adjudicated" or "human ground truth".
- **Two AI-assisted drafts were received** (`AUD04_AI_REVIEW_UPDATED`, `AUD04_SALMA_AI_ASSISTED_REVIEW`).
  - Their own READMEs state that they are AI-generated auxiliary material, not human adjudication, and not usable for RQ2 scoring under the protocol.
  - They are archived internally and **are not used in any reported number**.
- **AUD-04 status in the response to the audit: Partially addressed.** Adjudication was replaced by the consensus and bounds analysis below, and the limitation is disclosed.

## 2. What was done instead
This analysis needs no new annotation decision. The two existing annotations of the 36 resumes are used as they are, and the scoring code (`rq2_shared_v2.py`) is unchanged. The system predictions are from the official corrected parser v1.2.

- **Primary reference:** the reported figure.
- **Second annotator:** on the 36 resumes, the second annotator's answers replace the primary ones.
- **Agreed-only (consensus):** only the fields where both annotators independently gave the same status and the same normalized value.
- **Lower and upper bound:** the minimum and maximum F1 over **all** combinations of taking either annotator's answer for each disputed field.
  - Any adjudication that selects one of the two existing answers must fall inside this interval.
  - The bounds are exact (Dinkelbach's method). They were checked by brute force for every field with ≤16 disputed fields, and by 50,000 random combinations for skills.

Disputed fields:
- 53 field-level disagreements across 29 resumes: skills 27, job_titles 9, employment_records 8, dates 5, summary_present 4.
- 3 further queue entries had both annotators giving the same unjudgeable status. These are excluded under both annotations and do not affect the bounds.
- The other 7 of the 36 resumes had full agreement.

## 3. Results (v1.2 predictions, strict matching)
**36 double-annotated resumes**
| Field | Disputed | Primary | Second annotator | Agreed-only | Bounds [min, max] |
|---|---|---|---|---|---|
| skills | 27 | 0.529 | 0.470 | 0.505 | [0.363, 0.618] |
| education_level | 0 | 0.882 | 0.882 | 0.882 | [0.882, 0.882] |
| job_titles | 9 | 0.950 | 0.945 | 0.983 | [0.914, 0.984] |
| dates | 5 | 0.980 | 0.969 | 0.998 | [0.957, 0.991] |
| employment_records | 8 | 0.941 | 0.942 | 0.970 | [0.910, 0.974] |
| summary_present | 4 | 0.949 | 0.984 | 1.000 | [0.931, 1.000] |

**All 120 resumes** (the 84 single-annotated resumes are fixed; only the 53 disputed fields vary)
| Field | Reported (primary) | Second annotator on the 36 | Bounds [min, max] |
|---|---|---|---|
| skills | 0.400 | 0.380 | [0.351, 0.425] |
| education_level | 0.927 | 0.927 | [0.927, 0.927] |
| job_titles | 0.934 | 0.933 | [0.924, 0.943] |
| dates | 0.968 | 0.965 | [0.962, 0.972] |
| employment_records | 0.927 | 0.927 | [0.918, 0.935] |
| summary_present | 0.972 | 0.981 | [0.967, 0.986] |

**Reading.**
- For the structural fields (titles, dates, records, education, summary), the reported value moves by at most about 0.01–0.02 F1 over the 120 resumes, whichever annotator's answers are taken.
- **Skills** is the only field whose figure is materially uncertain: the interval is 0.351–0.425 over the 120 resumes, and 0.363–0.618 over the 36. Its conclusion does not change: over the 120 resumes, skills F1 stays at or below 0.425 under every combination.

## 4. Text for the report
**Table 4.10 note:**
> F1 is computed against the Primary-Annotated Reference (Protocol v2.1), which was not adjudicated. On the 36 double-annotated resumes, the two annotations disagreed on 53 fields; these disagreements were not resolved. The interval [min, max] gives the lowest and highest F1 attainable by taking either annotator's answer for each disputed field (Table 4.x).

**Section 4.4 (paragraph):**
> The supervisor's audit requested adjudication of the 36 double-annotated resumes (AUD-04). Joint human adjudication was not carried out. Instead of an adjudicated reference, we report (i) the agreed-only consensus subset, where both annotators independently gave the same answer, and (ii) exact lower and upper bounds over all combinations of the two annotators' answers on the 53 disputed fields. Over the 120 resumes, the structural fields vary by at most 0.02 F1 across these bounds (dates 0.962–0.972; employment records 0.918–0.935; job titles 0.924–0.943), while skills varies between 0.351 and 0.425. The skills result is therefore the field most sensitive to reference uncertainty, but its low-precision/high-recall pattern holds throughout. AI-assisted draft resolutions prepared during the project were not used for any reported figure.

**Section 5.3 (limitation):**
> The RQ2 reference is primary-annotated and non-adjudicated. Disagreements on the 36 double-annotated resumes were bounded analytically but not resolved by human adjudication; adjudicated F1 values are therefore not reported. A full blind joint adjudication is left as future work.

**Response to AUD-04 (Partially addressed):**
> Human joint adjudication of the 36 double-annotated resumes was not performed. As a transparent alternative, Section 4.4 and Table 4.x report agreed-only (consensus) F1 and exact reference-uncertainty bounds over the 53 disputed fields. The limitation is stated in Section 5.3.

## 5. Files
- `RQ2_CONSENSUS_AND_BOUNDS.csv`: all figures above, with TP/FP/FN.
- `RQ2_DISPUTED_FIELD_OPTIONS.csv`: TP/FP/FN of each disputed field under each annotator's answer.
- `rq2_consensus_bounds.py`: the script that reproduces everything above.
