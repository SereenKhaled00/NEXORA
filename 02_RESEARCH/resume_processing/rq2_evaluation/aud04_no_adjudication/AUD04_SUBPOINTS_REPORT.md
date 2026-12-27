# AUD-04: sub-points completed without adjudication

None of the items in this report creates a new annotation decision. **No human adjudication was performed** (see `AUD04_STATUS_AND_ALTERNATIVE.md`). All figures use the v1.2 predictions and the unchanged scoring code.

## 1. Obvious errors in the reference (AUD-04: "correct clear errors, such as `|` instead of a job title")
The automated scan looked for job titles made only of symbols. It found **10 malformed items in 2 resumes** (`REFERENCE_OBVIOUS_ERRORS.csv`):

| Resume | Field(s) | What happened |
|---|---|---|
| 26691587 | job_titles, employment_records | The source line reads "Company Name \| City , State Head Hostess 03/2018 - Current". The separator `\|` was entered as the title, four times. |
| 51363762 | job_titles, employment_records | The source line ends with "(2014)". The `)` was entered as a title, together with the record `)#2014#`. |

**Correction applied (protocol rule, no new label).** Annotation guideline §4 says that when a reserved separator appears in a source title, the field must be flagged AMBIGUOUS rather than recorded as a malformed item. Following that rule, the 4 affected fields were set to AMBIGUOUS, which excludes them. No title was written by the coordinator.

The original reference file is unchanged. The corrected copy is `PRIMARY_ANNOTATED_REFERENCE_120_FORMAT_CORRECTED.csv`.

Title-less records such as `#May 2015#Current` are **not** errors: the guidelines explicitly allow them.

Effect (v1.2 predictions, 120 resumes):

| Field | Judgeable | F1 before → after |
|---|---|---|
| job_titles | 118 → 116 | 0.934 → **0.941** |
| employment_records | 118 → 116 | 0.927 → **0.933** |
| all other fields | unchanged | unchanged |

Neither resume is one of the 36 double-annotated resumes, so the 36-resume figures do not change. The 120-resume bounds with the corrected reference are in `bounds_format_corrected/`: job_titles [0.931, 0.950] and employment_records [0.925, 0.943].

**Recommendation:** report the format-corrected reference as the main RQ2 result and state the correction in a footnote. Serene to confirm.

## 2. The 30 resumes excluded from skill evaluation (judgeability rules)
**Rule (Annotation Guidelines v2, field statuses).** `AMBIGUOUS` means "source exists but interpretation cannot be responsibly decided". Such a field is excluded from that field's metrics, and the count is reported. For skills specifically, the guidelines say not to accept fuzzy or ambiguous ESCO aliases: an alias that refers to several concepts must not be forced onto one label.

All 30 exclusions are `AMBIGUOUS`; none are `UNREADABLE`. The reasons recorded in the annotators' own notes (`SKILL_EXCLUSIONS_30.csv`) are:

| Reason recorded | Resumes | Primary annotator |
|---|---|---|
| ESCO alias ambiguity: a skill phrase maps to several ESCO concepts (e.g. "Project Management", "SQL") | 18 | Salma |
| Source interpretation unresolved | 10 | Layan |
| Skills section not located in the extracted PDF text (layout) | 2 | Layan |

**Caveat:** the split by annotator reflects different note styles as well as different sources. Skill judgeability was therefore applied less uniformly than the structural fields, and the report should say so.

## 3. Why skill precision is 0.254 (AUD-04: distinguish over-extraction, granularity and reference gaps)
The 879 false-positive skill labels were broken down using objective attributes of each prediction (`SKILL_FALSE_POSITIVES_v1_2.csv`, `SKILL_PRECISION_BREAKDOWN_v1_2.json`). These are **automated indicators, not a manual classification**.

| Indicator (assigned in order) | FP | Share | Most likely explanation |
|---|---|---|---|
| A. Shares a content word with a reference label of the same resume | 46 | 5% | Granularity difference (e.g. broader or narrower concept) |
| B. Listed in the resume's own skills section but not in the reference | 218 | 25% | Reference incompleteness, or a different ESCO mapping choice by the annotator |
| C. Spotted in experience or other text through a fuzzy match (≥92) | 127 | 14% | Over-extraction |
| D. Spotted in experience or other text through an exact or bridge match | 488 | 56% | Over-extraction by phrase spotting, or skills implied in narrative text that annotators did not record |

Other facts:
- 73% of the false positives (643) come **only** from phrase spotting in non-skills text.
- 36% (319) come from fuzzy matches.
- **Every one of the 299 true positives comes from an exact match.**
- The false positives are generic office and soft skills: "use spreadsheets software" 43, "use word processing software" 37, "manage budgets" 35, "communication" 25, "use microsoft office" 23.
- 73% are cross-sector or transversal ESCO concepts.
- The errors are spread out: the median is 9 false positives per resume, and the top 10 resumes hold 23% of them.

**Post-hoc diagnostic** (`SKILL_PRECISION_POSTHOC_DIAGNOSTIC.csv`). These were computed on the same 120 test resumes after seeing the errors, so they are **not** reported results and must not replace the system's figure. The protocol forbids retrospective changes based on test-set errors.

| Variant | P | R | F1 |
|---|---|---|---|
| reported system | 0.254 | 0.943 | 0.400 |
| skills-section (explicit) route only | 0.548 | 0.902 | 0.682 |
| exact ESCO match only | 0.348 | 0.943 | 0.509 |
| explicit route AND exact match | 0.856 | 0.902 | 0.879 |

**Interpretation for the report:**
- Low precision is driven mainly by **over-extraction from phrase spotting in narrative text and by fuzzy matching**, not by granularity (about 5%).
- Part of the "over-extraction" may also be reference incompleteness. In particular, the 218 labels the candidate listed in their own skills section suggest that the reference under-records skills, especially since annotators were told to skip ambiguous aliases. Without adjudication, the two cannot be separated with certainty.
- Precision would rise substantially if spotting and fuzzy matches were restricted. Because this was observed on the test set, it is reported as a direction for future work that needs validation on new data, not as an improvement.

**Downstream consequence (Defense Question 3).** False-positive candidate skills can inflate *Matched* skills and suppress *Not Evidenced* gaps in RQ4. This should be stated in 4.4.4 and 5.3.

## 4. Skill-granularity rules (AUD-04: "define clear rules for skill granularity")
These rules come from the existing guidelines (v2) together with the error analysis above. They are **proposed for any future annotation or adjudication round**. They were **not applied retroactively** to the current reference, because doing so would require new annotation decisions.

1. **Most specific supported concept.** Record the most specific ESCO concept that the resume text explicitly supports (e.g. "financial accounting" rather than "accounting" when the text says financial accounting). Do not add its broader parent as well.
2. **One phrase, one concept.** A single resume phrase yields at most one ESCO label. If its alias maps to several concepts, mark the field AMBIGUOUS and note the phrase; this is guideline s.1.
3. **Generic and transversal skills.** Generic office or soft skills (e.g. "use spreadsheets software", "communication") are recorded only when the candidate states them, in the skills section or as an explicit statement, and not when they are merely implied by duties.
4. **Narrative evidence.** A skill found only in experience text is recorded when the text names the skill or activity directly (e.g. "prepared payroll" → manage payroll), and not when it is inferred from the job title.
5. **No inference.** Do not infer skills from the job title, the dataset category or the employer.

These rules address the main disagreement sources observed: skills agreement 25% (9/36), 27 disputed skill fields, and 18 skill exclusions caused by ESCO alias ambiguity.

## Files
| File | Content |
|---|---|
| `REFERENCE_OBVIOUS_ERRORS.csv` | The 10 malformed reference items, with source context and the rule applied |
| `PRIMARY_ANNOTATED_REFERENCE_120_FORMAT_CORRECTED.csv` | The corrected reference copy |
| `results_v1_2_format_corrected/` | Strict RQ2 results against the corrected reference |
| `SKILL_EXCLUSIONS_30.csv` | The 30 skill exclusions with the annotators' notes |
| `SKILL_FALSE_POSITIVES_v1_2.csv`, `SKILL_PRECISION_BREAKDOWN_v1_2.json` | The precision breakdown |
| `SKILL_PRECISION_POSTHOC_DIAGNOSTIC.csv` | The post-hoc diagnostic table |
| `aud04_reference_checks.py`, `aud04_skill_precision_analysis.py` | Scripts that reproduce the files above |
