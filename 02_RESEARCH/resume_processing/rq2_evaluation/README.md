# RQ2 evaluation: read this first

**How the labels were made.** The RQ2 reference labels and the second labels were prepared with AI assistance. They were not independently verified by humans. The scores therefore measure agreement with AI-assisted reference labels, not accuracy against human ground truth.

**File names.** Some original file names, scripts and protocol documents contain the words "HUMAN ANNOTATION", "annotator" or "human reviewers". They were kept because the scripts and hashes use them. They describe the original plan or the original file name and are not evidence of human verification.

| Folder or file | Content |
|---|---|
| `protocol/` | Guidelines, protocol v2.1 and approvals |
| `scripts_v1_0/`, `results_v1_0/` | Evaluation of the original parser |
| `scripts_v1_2_and_aud04/`, `results_v1_2/` | Evaluation of the corrected parser (main results) |
| `aud04_no_adjudication/` | Earlier AUD-04 stage: agreed-only results and F1 bounds. Statements such as "not resolved" describe that stage |
| `aud04_automated_adjudication/` | **Current AUD-04 result:** automated, AI-assisted adjudication of the 36 double-labeled resumes. No human adjudication took place |
| `RQ2_NEW_AND_OLD_RESULTS.csv` | All results side by side |

The main skills result is F1 = 0.400. With the automated adjudication it is 0.407 on the 120 resumes and 0.511 on the 36.

## Status of the automated adjudication
The automated adjudication is an AI-assisted exploratory diagnostic. It is not independent human adjudication and does not replace the main result (F1 = 0.400).

- **Rule source.** The adjudication was automated and rule-based. The rules and code were developed with AI assistance, and the decisions were produced by deterministic code. No AI model or prompt was used to decide individual cases.
- **Two different pieces of work.** The earlier AI-assisted draft resolutions (`AUD04_AI_REVIEW_UPDATED` and `AUD04_SALMA_AI_ASSISTED_REVIEW`) are excluded from every metric. The values 0.511 and 0.407 come only from the rule-based procedure in `aud04_automated_adjudication/`.
- **Limitation.** No independent human adjudication of the 36 resumes was performed. The scores must not be described as gold-standard accuracy.

## Denominators for ESCO skills
Only resumes with a judgeable skills field are scored, so each result has its own n.

| Scope | Reference | n | TP / FP / FN | F1 |
|---|---|---|---|---|
| 120 resumes | Primary labels (**main result**) | 90 | 299 / 879 / 18 | **0.400** |
| 120 resumes | 36 automated-adjudicated + 84 single-labeled | 100 | 342 / 975 / 20 | 0.407 |
| 36 double-labeled | Primary labels | 24 | 114 / 199 / 4 | 0.529 |
| 36 double-labeled | Second labels | 25 | 90 / 199 / 4 | 0.470 |
| 36 double-labeled | Agreed-only | 8 | 26 / 51 / 0 | 0.505 |
| 36 double-labeled | Automated adjudication | 34 | 157 / 295 / 6 | 0.511 |

- The other fields are in `RQ2_NEW_AND_OLD_RESULTS.csv`.
- 34 = 36 resumes, minus one that both label sets mark as unjudgeable and one that the rules could not resolve.
- 100 = 90 - 24 + 34: the 24 judgeable double-labeled resumes are replaced by the 34 judgeable after adjudication.
- Agreed-only is a selected subset, not a neutral performance estimate.
- The F1 bounds are sensitivity ranges over the two label sets, not statistical confidence intervals.

## Why 9 exact agreements give n = 8
The two label sets agree exactly on the skills field of 9 of the 36 resumes. In one of them (12315079), both sets mark the field as AMBIGUOUS. This counts as agreement, but there is no answer to score, so 8 judgeable resumes remain.

## Three jointly unjudgeable fields and three unresolved fields
| | Jointly unjudgeable | Unresolved |
|---|---|---|
| Meaning | Both label sets **agree** that the field cannot be judged | The label sets **disagree**, and the rules could not settle it |
| Part of the 53 disagreements? | No, listed in addition to them | Yes, 53 = 50 resolved + 3 unresolved |
| Fields | Skills (12315079), education level (13557622), employment records (21297521) | Skills (13557622), job titles and employment records (18264694) |

All six fields are excluded from the adjudicated scores.
