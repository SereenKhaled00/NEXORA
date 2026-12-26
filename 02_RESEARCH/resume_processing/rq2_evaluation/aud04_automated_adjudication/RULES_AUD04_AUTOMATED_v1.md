# AUD-04: rules for the automated adjudication of the 36 double-labelled resumes (v1)

**Status of this step.** Automated, rule-based and AI-assisted. **It is not human adjudication and not an independent human review.** The two label files were themselves prepared with AI assistance.
**Scope.** Only the fields on which the two label files differ (53 fields in 29 resumes). Three further fields, which both files mark as unjudgeable, stay excluded. The other fields of the 36 resumes and the 84 single-labelled resumes are not touched.
**Inputs.** The two label files, the source PDFs and the raw ESCO skills file (`skills_en.csv`).
**Not used.** System predictions, and the Nexora parser, vocabulary, bridge and blocklist.

## General rules
| Rule | Text |
|---|---|
| R0 | If both files mark a field as unjudgeable, it stays unjudgeable. |
| R1 | An item listed by both files is kept. |
| R2 | An item listed by one file is kept only if the source text supports it under the rules below. If nothing is kept, the field becomes AMBIGUOUS and is excluded. |
| R3 | No new item is added. The result can only contain items that at least one file lists. |

## Skills: granularity rules
| Rule | Text |
|---|---|
| K1 Explicit evidence | Keep the ESCO concept if one of its ESCO labels (preferred, alternative or hidden) is printed in the resume as a whole phrase. Only case, punctuation and singular/plural are normalised. No synonyms, fuzzy matching or inference. |
| K2 One phrase, one concept | If the only matching label belongs to several ESCO concepts, the item is ambiguous and is dropped. The ambiguity affects **that item only**, not the whole skills field. |
| K3 Transversal skills | A concept that ESCO classes as transversal is kept only when it is stated outside the employment and education sections. It is not kept when it is only implied by duties. |
| K4 Most specific concept | If a label occurs only inside a longer label of another supported concept, the broader item is dropped. |

A skill is therefore **correct** when K1-K4 keep it, **wrong** when no ESCO label of the concept is printed (K1), and **ambiguous** under K2.

## Titles, dates and employment records
| Rule | Text |
|---|---|
| E1 Employment header | An item is kept only if it is printed in an employment header: a date range in a work section, next to the template's employer placeholder "Company Name". Sentences and "City, ST" places are not titles. |
| E1b Repeated history | If the same employment dates are printed again under a second work heading, the employment is counted once (first occurrence). |
| E2 Abstention | If one file abstained on the field, the other file's answer is accepted only when **every** item is verified under E1. Otherwise the field stays AMBIGUOUS. |

## Professional summary
| Rule | Text |
|---|---|
| S1 | `true` when a summary-type heading (Summary, Profile, Overview, Career Focus, Objective, Summary of Qualifications) is followed by a paragraph of at least 8 words; otherwise `false`. |

## How the rules were developed
- K1-K4 come from the granularity rules documented before this step (`AUD04_SUBPOINTS_REPORT.md`, section 4).
- The rules were checked only on control data: fields on which both files already agree, and skills taken from other resumes. **No Precision, Recall or F1 was computed before the rules and the code were frozen** (`FREEZE_AUD04_v1.json`).
- The author of the rules already knew the earlier RQ2 error analysis, so the rules are not blind to it.

## Known limits
1. The rules test whether a label is printed, not whether the concept is right in context.
2. The Nexora parser also matches ESCO labels in text. The rules are therefore not fully independent of the system, and may favour it.
3. Skills that neither file lists stay out of the reference, so correct extra skills still count as false positives.
4. Fields that one file had excluded because of an ambiguous alias are now scored. A system label for such an alias counts as a false positive, which lowers precision.
