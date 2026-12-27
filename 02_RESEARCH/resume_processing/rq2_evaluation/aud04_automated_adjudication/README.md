# AUD-04: automated adjudication of the 36 double-labelled resumes

**What this is.** A rule-based, automated and AI-assisted decision on the fields where the two RQ2 label files differ. **No human adjudication took place.** It is an AI-assisted exploratory diagnostic and does not replace the main result (F1 = 0.400). The label files were also prepared with AI assistance, so every score below measures agreement with AI-assisted labels, not accuracy against human ground truth.

## Result
Strict matching, parser v1.2 predictions, scoring code unchanged.

**36 double-labelled resumes (F1; n = judgeable resumes)**

| Field | Primary labels | Second labels | Agreed-only | **Automated adjudication** | P / R after |
|---|---|---|---|---|---|
| ESCO skills | 0.529 (24) | 0.470 (25) | 0.505 (8) | **0.511 (34)** | 0.347 / 0.963 |
| Education level | 0.882 (35) | 0.882 (35) | 0.882 (35) | **0.882 (35)** | 0.909 / 0.857 |
| Job titles | 0.950 (35) | 0.945 (35) | 0.983 (27) | **0.968 (35)** | 0.955 / 0.980 |
| Dates | 0.980 (36) | 0.969 (36) | 0.998 (31) | **0.983 (36)** | 0.970 / 0.997 |
| Employment records | 0.941 (35) | 0.942 (34) | 0.970 (27) | **0.964 (34)** | 0.967 / 0.961 |
| Summary presence | 0.949 (36) | 0.984 (36) | 1.000 (32) | **1.000 (36)** | 1.000 / 1.000 |

**All 120 resumes (F1)**

| Field | Reported (primary labels) | 36 adjudicated + 84 single-labelled |
|---|---|---|
| ESCO skills | **0.400** (P 0.254, R 0.943, n = 90) | 0.407 (P 0.260, R 0.945, n = 100) |
| Education level | 0.927 | 0.927 |
| Job titles | 0.941 | 0.946 |
| Dates | 0.968 | 0.969 |
| Employment records | 0.933 | 0.940 |
| Summary presence | 0.972 | 0.986 |

**Reading.**
- Resolving the disagreements does not change the RQ2 conclusion. Skill extraction keeps high recall and low precision; the structural fields stay high.
- 0.400 stays the headline skills result. The adjudicated values are reported next to it.

## Decisions
- 53 disputed fields in 28 resumes: skills 27, job titles 9, employment records 8, dates 5, summary 4. 50 are resolved and 3 stay AMBIGUOUS (excluded).
- Skills: 118 items were listed by only one file. 116 are kept and 2 dropped.
- Most skill disagreements are abstentions: in 21 of the 27, one file marked the whole field AMBIGUOUS and the other listed skills. Where both files list skills (14 resumes), 8 are identical and the item-level overlap (Dice) is 0.895.

**Rule source.** The adjudication was automated and rule-based. The rules and code were developed with AI assistance, and the decisions were produced by deterministic code. No AI model or prompt was used to decide individual cases.

**Excluded material.** The earlier AI-assisted draft resolutions (`AUD04_AI_REVIEW_UPDATED` and `AUD04_SALMA_AI_ASSISTED_REVIEW`) were not used here or in any metric.

Denominators, the 9 / 8 agreement question and the difference between jointly unjudgeable and unresolved fields are explained in `../README.md`.

## Checks on the rules (no predictions used)
| Control | Supported by the rules |
|---|---|
| Skills listed by both files | 47 / 47 |
| Skills taken from other resumes (should mostly fail) | 11 / 360 |
| Agreed job titles | 109 / 118 |
| Agreed dates | 274 / 283 |
| Agreed employment records | 109 / 121 |
| Agreed summary presence | 32 / 32 |

The employment-header rule misses 3-10% of agreed items, mainly in resumes with another layout. It can therefore wrongly drop a valid item.

## Limits to state in the report
1. Automated and AI-assisted; no human adjudicator.
2. The skill rule checks that an ESCO label is printed, not that the concept is right in context. It kept 116 of 118 items, so in practice it mostly accepts what either file listed.
3. The parser also matches ESCO labels in text, so the rules are not fully independent of the system.
4. Skills that neither file lists still count as false positives.
5. The 84 single-labelled resumes are not adjudicated.
6. The rules were written with knowledge of the earlier RQ2 error analysis. They were frozen before any score was computed.

**Erratum.** The frozen rules file says the 53 disputed fields are in 29 resumes. The correct number is 28; the 29th resume has only a field that both files mark as unjudgeable. The rules file was not edited, so that the freeze stays valid.

## Files
| File | Content |
|---|---|
| `RULES_AUD04_AUTOMATED_v1.md` | The written rules |
| `FREEZE_AUD04_v1.json` | Hashes of rules, code and decisions, taken before scoring |
| `code/` | Resolver, scorer, checks, unchanged scoring helpers |
| `results/AUD04_FIELD_DECISIONS.csv` | One row per disputed field (**not in GitHub**) |
| `results/AUD04_ITEM_DECISIONS.csv` | One row per item, with rule and evidence (**not in GitHub**) |
| `results/AUD04_RULE_CONTROLS.csv` | The controls above |
| `results/REFERENCE_120_WITH_36_AUTOMATED_ADJUDICATED.csv` | The adjudicated reference (**not in GitHub**) |
| `scores/AUD04_RQ2_SCORES.csv` | All scores with TP/FP/FN |
| `scores/AUD04_CHECKS.csv` | Independent recount and integrity checks |

The usage line at the top of each script gives the command. Run order: `aud04_automated_adjudication.py`, `aud04_score.py`, `aud04_checks.py`.

**Confidentiality.** The three files marked "not in GitHub" contain labels or short text excerpts from resumes. They are in the team package `maymona edit 2`, folder `1_AUD04_ADJUDICATION`. The scripts need these files, the label files and the system predictions, so they cannot run from GitHub alone.
