# Section 4.9 - Integrated Discussion and Error Propagation

## Scope and Integration Instructions

Reference document: NEXORA_FinalProject.pdf.
Original pages: 70-74.

This document provides targeted revisions for the standardized
skill representation, skill-gap analysis, course recommendation,
and downstream error-propagation components.

Preserve revisions prepared separately by the resume-processing,
job-recommendation, and related-occupation component owners.

Do not replace Sections 4.9.1 or 4.9.2 using this document.

The corrected operational comparison and the fixed-pair
error-propagation sensitivity experiment are separate analyses
with different populations and experimental purposes.

Neither analysis establishes independently verified semantic
accuracy or causal estimates of extraction errors.

## Revision 1 - Section 4.9.3 Integrated Interpretation
of Resume and Skill Evidence

Action: Retain the resume-extraction discussion and update
the skill-normalization and skill-gap interpretation.

The exact-alias mapping coverage of 92.72% and the ESCO
skill-extraction F1 score of 0.400 measure different
aspects of the integrated workflow.

The former measures unique mapping availability for
previously processed resume-derived expressions, whereas
the latter measures extraction agreement against the
Primary-Annotated Reference.

The supplementary raw-phrase evaluation achieved unique
exact-alias mapping coverage of 12.00% across 200 sampled
raw phrase occurrences.

This result concerns a different evaluation population
and unit of analysis from the original 92.72% coverage.

Consequently, high mapping coverage for previously
processed expressions does not establish high semantic
extraction accuracy or equivalent coverage for raw
resume text.

The supplementary semantic and lexical retrieval
diagnostics further illustrate the limitations of
interpreting computational agreement and similarity
scores as evidence of contextual correctness.

The corrected skill-gap analysis achieved operational
evaluation coverage of 97.05%, covering 11,990 of the
12,355 direct recommendation pairs.

Not Evidenced requirements accounted for 80.50% of
the evaluated pair-level skill requirement records.

This proportion reflects the absence of accepted
resume evidence rather than independently verified
competency deficiencies.

Preserving Unknown and Requires Verification statuses
supports transparent downstream interpretation without
converting unavailable or unresolved evidence into
confirmed matches or actionable development needs.

## Revision 2 - Section 4.9.4 Interpretation
of Career Support Outputs

Action: Replace the opening course-recommendation
paragraph only.

Course recommendations connect Not Evidenced requirements
with approved learning resources while excluding
unresolved candidate-skill evidence.

The corrected component generated 22,653 ranked course
recommendations across 2,464 resumes.

However, approved course mappings covered only 36.70%
of actionable resume-skill priorities, demonstrating
the dependence of the component on the restricted
approved ESCO-to-course mapping register.

The supplementary verification preserved all 161
approved mapping relationships and documented the
limitations of the candidate approval process and
source metadata.

The explanation and job-level traceability records
support verification of the operational connections
between job requirements, standardized skill concepts,
and recommended learning resources.

These outputs do not independently establish confirmed
training needs or educational effectiveness.

Integration note:
Retain the HR Administrator example.

The related-occupation paragraph must be updated using
the separate verified revisions prepared by the
job-recommendation component owner.

## Revision 3 - Section 4.9.5 Comparison with Previous Studies

Action: Update the Corresponding Nexora Findings cell
for Kavas et al. [12] in original Table 4.26.

Replacement cell:

Exact-alias mapping coverage reached 92.72% across
2,664 previously processed unique resume-derived
skill expressions. A supplementary diagnostic of
200 raw phrase occurrences achieved 12.00% unique
mapping coverage. Standardized ESCO identifiers also
supported hybrid ranking, skill-gap analysis, and
traceable course recommendations.

Action: Update the corresponding Comparison Limitations
cell as follows.

Skill-selection F1 and exact-alias mapping coverage
measure different aspects of performance. The processed
and raw-phrase evaluations also use different input
populations and analytical units. Differences in
datasets, methods, and reference annotations prevent
direct quantitative comparison.

Retain the original study information and citation [12].

Do not modify the rows belonging to other component
owners without coordinating their separate revisions.

## Revision 4 - Section 4.9.6 Corrected Operational
Output Comparison

Action: Add the following discussion after the
upstream correction findings supplied by the
resume-processing and recommendation component owners.

Comparison with the supplied historical operational
baseline showed that adoption of the corrected
resume-processing outputs changed the composition
of the direct recommendation pairs.

Of the 12,355 pairs in each configuration, 12,122
were retained, while 233 historical pairs were
removed and 233 corrected pairs were added.

All retained pairs preserved their downstream
skill-gap computations. The 88,349 retained
pair-skill records preserved their evidence
classifications.

The updated pair composition reduced the number
of evaluable pairs from 12,000 to 11,990 and
increased the number of Unknown job-skill evidence
pairs from 355 to 365.

The number of actionable resume-skill priorities
decreased from 56,825 to 56,805.

Approved course-mapping coverage declined from
36.76% to 36.70%, and the number of ranked course
recommendations decreased from 22,669 to 22,653.

These changes occurred while the downstream
classification policies and approved course
mapping relationships were held fixed.

The findings demonstrate the sensitivity of
downstream outputs to upstream profile and
recommendation composition changes rather than
independently verified improvements or deterioration
in semantic recommendation quality.

Integration note:
The historical employment-date-only experiment and
the subsequent corrected operational comparison
must be distinguished.

Remove any obsolete statement that the official
operational analysis necessarily remains based on
the pre-correction outputs, subject to the final
team integration decision.

## Revision 5 - Section 4.9.6 Fixed-Pair Error
Propagation Sensitivity Experiment

Action: Add the following supplementary subheading
and discussion within Section 4.9.6.

Suggested subheading:
Sensitivity of Downstream Outputs to Candidate-Skill Evidence

A supplementary fixed-pair sensitivity experiment
examined the potential downstream effects of
removing selected accepted candidate-skill
relationships.

The experiment used the non-adjudicated
Primary-Annotated Reference from the resume
extraction evaluation.

Of the 120 resumes in that evaluation sample,
90 were judgeable for the ESCO skill field
and 30 were excluded.

The 90 included resumes were associated with
450 fixed operational direct recommendation pairs.

Of these pairs, 439 had evaluable job-skill
evidence and 11 retained Unknown evidence.

The evaluable pairs contained 3,203 job-skill
requirement records.

Three scenarios were considered:

- Baseline: original accepted candidate-skill evidence.
- C-only: removal of accepted relationships flagged
  relative to the primary reference and associated
  with fuzzy narrative spotting.
- C+D: combined removal of flagged relationships
  associated with fuzzy narrative spotting and
  exact or bridge-based narrative spotting.

These scenarios retained the relationships
associated with indicator groups A and B.

False-negative skill injection was not performed.

The C and D indicators identify hypothetical
perturbation sets derived from automated
extraction-error diagnostics. They are not
independently adjudicated semantic errors.

Job retrieval, recommendation membership,
original job ranks and scores, job-skill evidence,
and approved course mappings were held fixed.

The original exclusion policy for the 411
unverified candidate-skill relationships was
also retained.

The baseline recomputation reconciled with
the corresponding saved operational outputs
before applying either removal scenario.

## Revision 6 - Skill-Gap Sensitivity Results

Action: Insert the following table and discussion
after the experimental scope and scenario definitions.

Proposed table caption:
Downstream Skill-Gap Sensitivity under Fixed
Recommendation Pairs

| Evaluation Measure | Baseline | C-only | C+D |
|---|---:|---:|---:|
| Included resumes | 90 | 90 | 90 |
| Fixed recommendation pairs | 450 | 450 | 450 |
| Evaluable pairs | 439 | 439 | 439 |
| Unknown evidence pairs | 11 | 11 | 11 |
| Total requirement records | 3203 | 3203 | 3203 |
| Removed resume-skill links | 0 | 127 | 615 |
| Resumes with removed links | 0 | 63 | 89 |
| Removed links overlapping job requirements | 0 | 15 | 118 |
| Matched requirements | 580 | 544 | 339 |
| Not Evidenced requirements | 2620 | 2656 | 2861 |
| Requires Verification requirements | 3 | 3 | 3 |
| Matched to Not Evidenced transitions | 0 | 36 | 241 |
| Affected recommendation pairs | 0 | 35 | 180 |
| Affected resumes | 0 | 14 | 62 |
| Mean pair-level skill coverage (%) | 21.46 | 20.13 | 12.25 |
| Micro skill coverage (%) | 18.11 | 16.98 | 10.58 |

The C-only scenario removed 127 accepted
resume-skill relationships across 63 resumes.

Fifteen removed relationships overlapped with
requirements of the fixed recommended jobs.

Because a resume-skill relationship may be
relevant to multiple recommended jobs, these
removals produced 36 requirement-level
transitions from Matched to Not Evidenced.

The transitions affected 35 recommendation
pairs across 14 resumes.

The combined C+D scenario removed 615 accepted
resume-skill relationships across 89 resumes.

Of these relationships, 118 overlapped with
job requirements, producing 241 transitions
from Matched to Not Evidenced across 180
recommendation pairs and 62 resumes.

Relative to the baseline, the C-only scenario
reduced the number of Matched requirements
by 6.21%, while the C+D scenario reduced
that number by 41.55%.

Mean pair-level skill coverage decreased from
21.46% to 20.13% in the C-only scenario and
to 12.25% in the C+D scenario.

These corresponded to reductions of 1.33
and 9.21 percentage points, respectively,
calculated from the unrounded source values.

Micro skill coverage also decreased from
18.11% to 16.98% and 10.58%, respectively.

Mean pair-level coverage was calculated across
the 439 evaluable pairs, while micro coverage
used all 3,203 observed requirement records.

The number of Requires Verification records
remained unchanged at three, and the 11
Unknown pairs remained undefined.

These results demonstrate computational
sensitivity to the specified changes in
accepted candidate-skill evidence.

They do not establish that the removed
relationships were actually incorrect.

## Revision 7 - Course Recommendation Sensitivity Results

Action: Insert the following table and discussion
after the skill-gap sensitivity results.

Proposed table caption:
Sensitivity of Learning-Resource Recommendations
to Candidate-Skill Evidence

| Evaluation Measure | Baseline | C-only | C+D |
|---|---:|---:|---:|
| Actionable resume-skill priorities | 2072 | 2087 | 2190 |
| Newly introduced priorities | 0 | 15 | 118 |
| Priorities with approved mappings | 749 | 759 | 810 |
| Ranked course recommendations | 829 | 838 | 852 |
| Resumes receiving courses | 89 | 89 | 90 |
| Resume-course recommendations added | 0 | 23 | 114 |
| Resume-course recommendations removed | 0 | 14 | 91 |
| Resumes with changed course membership | 0 | 8 | 37 |
| Resumes with membership or rank changes | 0 | 8 | 37 |
| Course-skill explanations | 830 | 839 | 854 |
| Course-to-job traceability records | 1651 | 1720 | 1872 |

The evidence perturbations also affected the
downstream learning-resource recommendations.

The C-only scenario introduced 15 additional
actionable skill priorities and increased the
number of ranked course recommendations from
829 to 838.

However, this net increase of nine records
comprised 23 added and 14 removed
resume-course recommendations.

Course membership changed for eight resumes.

The combined C+D scenario introduced 118
additional actionable skill priorities and
increased the number of ranked course
recommendations to 852.

The net increase of 23 recommendations
comprised 114 added and 91 removed
resume-course recommendations.

Course membership changed for 37 resumes.

These membership changes demonstrate that
aggregate recommendation counts alone can
understate changes in individual learning-
resource outputs.

The original course-selection algorithm,
approved mappings, and recommendation limits
were retained across the scenarios.

Consequently, the observed changes reflect
the propagation of hypothetical candidate-skill
evidence perturbations through the fixed
downstream workflow.

They do not demonstrate that additional
course recommendations are educationally
more appropriate or that removed courses
were unsuitable.

## Revision 8 - Error Propagation Validation and Limitations

Action: Add the following discussion after the
sensitivity experiment results.

The supplementary sensitivity experiment passed
all 53 automated QA checks.

The checks examined source integrity, preservation
of fixed recommendation pairs, evidence
classification, baseline reconciliation, and
downstream recommendation consistency.

The 27 designated output files were reproduced
in the documented local research environment.

Their contents matched the archived reference
outputs after normalization of line-ending
representation.

A separate compatibility wrapper accommodated
differences in ZIP member-path separators
without modifying the original archived runner
or weakening its source-hash checks.

The original research inputs and reference
outputs were retained unchanged.

The sensitivity findings are conditional on
the 90-resume judgeable subset and the specified
removal scenarios.

The experiment does not provide a full-population
estimate of extraction error propagation.

The available primary reference was not
adjudicated, and flagged additional extracted
skills may include valid implied competencies
or skills omitted from the reference.

Consequently, the scenarios must not be
interpreted as verified correction of false
positive skill relationships.

The analysis also did not examine false-negative
skill injection or the consequences of
regenerating recommendation rankings following
the evidence perturbations.

The official operational outputs were not
modified by the sensitivity experiment.

These limitations distinguish controlled
computational sensitivity analysis from
independently established semantic error rates
and causal estimates.

## Revision 9 - Section 4.9.6 Uncertainty Handling

Action: Retain the HR Generalist example and update
the source-discrepancy discussion.

The HR Generalist example demonstrates the
importance of retaining unresolved candidate
skill evidence as Requires Verification.

The computer programming requirement remains
excluded from confirmed matches and actionable
course priorities.

Differences between the ranking-component
job-skill counts and the accepted-only
downstream reference affected 17 recommendation
pairs in the corrected operational outputs.

Original recommendation scores and ranks
were preserved, while downstream skill-gap
calculations used the validated skill sets.

The operational comparison and the separate
sensitivity experiment emphasize the value
of transparent evidence-selection policies
and cross-component traceability.

Conservative uncertainty handling reduces
unsupported interpretations but does not
eliminate semantic errors or independently
establish actual candidate competence.

## Revision 10 - Section 4.9.7 Overall Interpretation

Action: Incorporate the following paragraphs
into the existing overall interpretation.

The supplementary raw-phrase evaluation,
cross-component job-skill verification,
corrected operational regeneration, and
fixed-pair sensitivity experiment strengthen
the documentation of the interactions between
the integrated research components.

The results indicate that technically valid
standardized skill representations can remain
sensitive to upstream extraction decisions,
the evaluated input population, and the
availability of accepted reference evidence.

Changes in candidate-skill evidence may
affect downstream skill-gap classifications
and learning-resource recommendations even
when job recommendation membership and
ranking are held fixed.

The documented reproducibility and technical
validation procedures support computational
consistency and traceability under the
tested conditions.

Nevertheless, these findings do not establish
independently verified semantic accuracy,
educational effectiveness, explanation
fidelity, or practical career-development
outcomes.

Nexora should therefore retain its
interpretation as an evidence-based career
decision-support framework rather than
an autonomous recruitment, competency
assessment, or training-needs assessment
system.

Independent contextual annotation and
user-centered evaluation remain necessary
to establish the real-world validity and
usefulness of the integrated outputs.

## Final Integration Notes

1. Preserve revisions supplied by other team members.
2. Distinguish the corrected operational comparison
   from the fixed-pair sensitivity experiment.
3. Retain the 90-resume sensitivity scope.
4. Preserve the 450 fixed recommendation pairs.
5. Preserve the 439 evaluable pairs and 11 Unknown pairs.
6. Do not extrapolate the results to all 2,481 resumes.
7. Do not interpret C or D as confirmed semantic errors.
8. Do not claim that job recommendation ranks changed
   during the fixed-pair sensitivity experiment.
9. Do not claim that official outputs were modified.
10. Preserve the distinction between course additions,
    removals, and net recommendation-count changes.
11. Report 53/53 technical QA checks.
12. Describe the 27 reproduced outputs as identical
    after line-ending normalization.
13. Retain references to the existing limitations.
14. Reconcile supplementary table numbering during
    final report integration.

## Evidence Sources for the Final Editor

- Original Section 4.9, NEXORA_FinalProject.pdf.
- FINAL_BEFORE_AFTER_RESULTS.csv.
- verified_before_after_metrics.csv.
- report_update_draft.md.
- Salma_Error_Propagation_Evidence.zip.
- 21_RQ2_SKILLS_FOR_SALMA_ERROR_PROPAGATION.zip.
- scenario_summary.csv.
- STEP_9_7_6_COMPATIBLE_EXECUTION.txt.
- STEP_9_8_7_ERROR_PROPAGATION_COMPARISON.json.
- STEP_9_8_8_FINAL_COMPARISON_SUMMARY.json.
- AUD03_EVIDENCE_INDEX.csv.
- AUD03_INDEPENDENT_FINAL_VALIDATION.json.

These filenames identify supporting research artifacts.
They are not proposed additions to the numbered bibliography.
