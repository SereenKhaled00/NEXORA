# Chapter 5 - Conclusion and Future Work

## Scope and Integration Instructions

Reference document: NEXORA_FinalProject.pdf.
Original Chapter 5.

This document provides targeted academic revisions
for the ESCO skill normalization, skill-gap analysis,
course recommendation, and downstream error-propagation
components.

The original chapter structure and unaffected research
findings must be preserved.

These revisions should be integrated with the separate
updates supplied by the resume-processing and
job-recommendation component owners.

The corrected operational results are used throughout
this contribution. Historical results are retained
only where explicitly identified as comparative or
experimental evidence.

Independent human semantic evaluation and final
team-wide integration approval remain outstanding.

## Revision 1 - Section 5.1 Conclusion: RQ3

Location: Original RQ3 conclusion, page 75.

Action: Replace the existing RQ3 conclusion paragraph.

In response to RQ3, exact-alias normalization achieved
unique mapping coverage of 92.72% across 2,664 previously
processed unique resume-derived skill expressions.

Internal ESCO reference validation achieved 98.38%
unique reference mapping and 100% overall reference
recovery.

A supplementary evaluation of 200 raw resume
skill-phrase occurrences achieved unique exact-alias
mapping coverage of 12.00%, with 14.50% returning
at least one candidate concept.

These results concern different evaluation populations
and analytical units, demonstrating the dependence of
normalization coverage on the evaluated input data.

The exploratory semantic and lexical retrieval
diagnostics further highlighted limitations in
resolving ambiguous and unmapped skill expressions
without independent contextual evidence.

Technical validation supported the structural
consistency of 878,640 accepted LinkedIn-ESCO
job-skill relationships.

Supplementary source-provenance and cross-component
verification strengthened the documentation of the
relationship-generation process and its integration
with downstream skill-gap analysis.

Collectively, the findings support the availability
and structural consistency of standardized ESCO skill
representations within the evaluated datasets.

However, mapping coverage, internal reference recovery,
and automated diagnostic agreement do not establish
independently verified semantic normalization accuracy.

## Revision 2 - Section 5.1 Conclusion: RQ4

Location: Original RQ4 conclusion, page 76.

Action: Replace the existing RQ4 conclusion paragraph.

In response to RQ4, the corrected operational skill-gap
analysis achieved evaluation coverage of 97.05%,
including 11,990 evaluable resume-job pairs out of
12,355 direct recommendations.

The remaining 365 pairs retained Unknown job-skill
evidence, with the corresponding overlap and
skill-gap measures left undefined.

The Matched, Not Evidenced, and Requires Verification
classifications supported explicit interpretation
of accepted, absent, and uncertain skill evidence.

All 13 synthetic reference cases passed, while
independent recomputation of all 11,990 evaluable
pairs and successful completion of 37 operational
QA checks and 87 component-level unit tests
supported computational consistency.

The designated operational outputs were reproduced
under the tested local conditions, with all 14
files matching their reference counterparts after
normalization of line-ending representation.

These findings support reproducible, evidence-based
identification of potential skill gaps.

Nevertheless, Not Evidenced requirements indicate
the absence of accepted resume evidence rather than
confirmed competency deficiencies, and Matched
requirements do not independently establish
professional proficiency.

## Revision 3 - Section 5.1 Conclusion: Course Recommendations

Location: Supplementary career-support paragraph, page 76.

Action: Replace only the course-recommendation sentences.

The corrected learning-resource recommendation
component generated 22,653 ranked course
recommendations across 2,464 resumes, supported
by 22,670 course-skill explanation records and
44,780 course-to-job traceability records.

Approved course mappings covered 36.70% of the
56,805 actionable resume-skill priorities.

The supplementary mapping verification preserved
the original 161 approved course-concept
relationships, while documenting the restricted
mapping coverage and source-metadata limitations.

The resulting outputs demonstrate the operational
feasibility of linking potential skill gaps with
traceable learning resources without independently
establishing course relevance, educational
effectiveness, or individual training requirements.

Integration note:
Retain the related-occupation contribution using
the separate corrected results supplied by its
component owner.

Do not retain obsolete exploratory opportunity
counts from the original report.

## Revision 4 - Section 5.1 Conclusion: Cross-Component Sensitivity

Location: After the corrected upstream operational
comparison discussion, page 76.

Action: Add the following paragraphs.

The corrected operational comparison demonstrated
that changes in upstream resume-processing outputs
could alter the composition of direct job
recommendations and downstream skill-gap and
course-recommendation records without requiring
changes to the original downstream algorithms.

A separate sensitivity experiment involving 90
judgeable resumes and 450 fixed recommendation
pairs further examined the effects of hypothetical
candidate-skill evidence perturbations.

Removing accepted relationships associated with
the narrower fuzzy narrative spotting indicator
reduced mean pair-level skill coverage by
1.33 percentage points.

The combined removal scenario reduced mean
pair-level coverage by 9.21 percentage points
and changed course recommendation membership
for 37 resumes.

These findings demonstrate conditional downstream
sensitivity to candidate-skill evidence even when
job recommendation membership, ranks, and scores
are held fixed.

They do not establish that the removed relationships
were semantically incorrect or provide a causal
estimate of actual extraction-error propagation.

Integration note:
The original employment-date-only experiment,
the corrected operational comparison, and the
fixed-pair skill-evidence sensitivity experiment
must be reported as separate analyses.

The component owners should reconcile the original
statement concerning the pre-correction operational
snapshot with the final adopted configuration.

## Revision 5 - Section 5.1 Overall Conclusion

Action: Incorporate the following discussion into
the existing overall conclusion without removing
the other research contributions.

The supplementary verification and reproduction
procedures strengthen the documentation of
interactions between standardized skill
representations, recommendation evidence,
skill-gap classifications, and career-support
outputs.

The research findings support computational
consistency, transparent evidence handling,
traceability, and technical feasibility under
the evaluated conditions.

However, operational coverage, automated QA,
and reproducibility do not independently
establish semantic correctness, recommendation
relevance, explanation fidelity, or successful
career-development outcomes.

Nexora should therefore remain an interpretable
career decision-support framework rather than
an autonomous recruitment, competency
assessment, or definitive training-needs
assessment system.

## Revision 6 - Section 5.2 Skill Normalization Limitations

Location: Original Skill Normalization Limitations,
page 77.

Action: Replace the existing subsection.

Despite unique exact-alias mapping coverage of
92.72% for previously processed expressions,
80 expressions remained ambiguous and 114
remained unmapped.

The use of previously mapped expressions
introduces potential selection bias and limits
generalization to raw or previously unseen
resume skill expressions.

The supplementary raw-phrase sample produced
only 24 accepted mappings among 200 occurrences,
while 171 occurrences remained unmapped.

The original and supplementary coverage estimates
concern different input populations and should
not be interpreted as directly comparable
semantic performance measures.

The exploratory description-based semantic
retrieval diagnostic exhibited abstentions,
limited agreement with original mapping
decisions, and potentially misleading
high-similarity associations.

No similarity threshold was calibrated using
independent human reference labels.

Furthermore, structural validation and the
supplementary LinkedIn-ESCO evidence recount
do not establish whether the accepted
relationships accurately represent the skills
required by the original job descriptions.

The 53 flagged relationship records constitute
diagnostic indicators rather than confirmed
semantic mapping errors.

Independent contextual evaluation of raw
skill expressions and job-skill relationships
remains outstanding.

Consequently, semantic Precision, Recall, and
F1 cannot be established from the available
automated diagnostic results.

## Revision 7 - Section 5.2 Skill-Gap Analysis Limitations

Location: Original Skill-Gap Analysis Limitations,
page 78.

Action: Replace the existing subsection.

Skill-gap analysis remains dependent on the
completeness and semantic correctness of
candidate and job-skill evidence.

Unknown job-skill evidence prevented overlap
calculations for 365 operational recommendation
pairs, representing 2.95% of the total.

In addition, 41 evaluable pairs contained
requirements classified as Requires Verification.

The operational verification register retained
411 unverified candidate-skill relationships,
which were excluded from accepted candidate
evidence without being classified as confirmed
incorrect mappings.

Technical validation, independent recomputation,
and synthetic experiments establish consistency
with the implemented evidence policies and
predefined computational expectations.

They do not independently establish the
semantic accuracy of actual skill-gap
classifications.

Not Evidenced requirements do not establish
actual competency deficiencies, while Matched
requirements do not independently establish
professional proficiency.

The separate historical real-data diagnostic
sample did not contain independently reviewed
skill-gap reference annotations.

Consequently, synthetic classification metrics
cannot be interpreted as real-world skill-gap
identification accuracy.

## Revision 8 - Section 5.2 Career Support Limitations

Location: Original Career Support Limitations,
page 78.

Action: Replace only the course-recommendation paragraph.

Approved course mappings were unavailable for
35,956 actionable resume-skill priorities,
representing 63.30% of the corrected operational
priority population.

Although the prepared catalog contained 5,411
courses, the adopted approved mapping register
was restricted to 161 course-concept
relationships.

The remaining candidate mappings had not
received the approval necessary for operational
recommendation use.

The selection process leading to the approved
mapping set was not independently established
as comprehensive or representative of all
learning needs.

Recorded approval metadata and catalog data
quality scores do not independently establish
semantic course relevance or educational
effectiveness.

The historical mapping verification also
identified five missing course data quality
scores, which were subsequently reconciled
against verified source records.

However, source-metadata verification does
not establish teaching quality, learning
achievement, individual course suitability,
or prerequisite satisfaction.

Course recommendation coverage therefore
reflects the availability of approved mappings
within the adopted register rather than the
complete availability of suitable learning
resources.

Integration note:
Retain the separate related-occupation
limitations paragraph.

## Revision 9 - Section 5.2 Error Propagation Limitations

Location: System Integration and Explainability
Limitations, page 78.

Action: Add the following paragraphs.

The fixed-pair error-propagation experiment
was restricted to the 90 resumes that were
judgeable for the ESCO skill field within
the available extraction evaluation sample.

The Primary-Annotated Reference was not
adjudicated, and differences between
extracted skills and reference labels may
reflect extraction errors, granularity
differences, or incomplete reference labels.

The removal scenarios used automated
diagnostic indicators rather than
independently confirmed semantic errors.

Consequently, the observed changes represent
conditional computational sensitivity and
cannot be generalized as actual extraction
error rates across the complete resume
population.

The experiment did not inject missing
reference skills or regenerate job
recommendation membership, ranking, and
scores following the evidence perturbations.

The findings therefore establish sensitivity
within a controlled downstream workflow
rather than a complete causal assessment
of error propagation throughout the system.

## Revision 10 - Section 5.2 Reproducibility Limitations

Location: System Integration and Explainability
Limitations, after the existing integration discussion.

Action: Append the following paragraphs.

The supplementary reproduction work used
verified source artifacts, preserved research
code, separately generated outputs, and a
documented local software environment.

Across 65 designated research output files,
15 were byte-identical and 49 differed
only in line-ending representation.

One configuration file contained documented
environment and numerical representation
differences.

No unresolved differences remained within
this defined comparison scope.

The historical course-mapping verification
retained its original result of 19 successful
checks out of 21, with subsequent source
verification of the five missing metadata
quality scores.

The error-propagation reproduction also
required a separate ZIP-path compatibility
wrapper, while preserving the original
runner and its source verification
requirements.

The final reproduction package was
independently checked for file integrity
and evidence consistency.

However, archive integrity and successful
local reproduction do not establish
successful execution on another computer,
independent semantic accuracy, or complete
end-to-end system effectiveness.

The historical relationship-generation
pipeline was documented and its archived
evidence was inspected, but it was not
regenerated end to end during the
supplementary verification.

## Revision 11 - Section 5.3 Skill Normalization Enhancement

Location: Original Skill Normalization Enhancement,
page 80.

Action: Replace the existing subsection.

Future work should prioritize independent
contextual annotation of raw resume skill
expressions and LinkedIn-ESCO job-skill
relationships.

A documented evaluation protocol should
define mapping correctness, contextual
relevance, ambiguity, skill granularity,
and disagreement-resolution procedures.

Evaluation should include previously unseen,
ambiguous, and unmapped expressions rather
than relying exclusively on previously
mapped skill populations.

Context-aware semantic representations and
concept-disambiguation methods should be
investigated alongside the original
exact-alias normalization procedures.

The supplementary automated retrieval
diagnostics provide exploratory evidence
for further development but should not
replace independently annotated semantic
evaluation without an appropriate
validated protocol.

Independent reference mappings should
support assessment using Precision,
Recall, F1, mapping coverage, and
ambiguity-resolution measures.

Uncertainty classifications should remain
explicit whenever the available evidence
does not support a reliable mapping.

## Revision 12 - Section 5.3 Skill-Gap Analysis Enhancement

Location: Original Skill-Gap Analysis Enhancement,
pages 80-81.

Action: Replace the existing subsection.

Future work should improve the availability
and completeness of job-skill evidence and
independently review unresolved
candidate-skill relationships.

Independently annotated resume-job pairs
should support semantic evaluation of
Matched, Not Evidenced, and Requires
Verification classifications.

The distinction between absent resume
evidence and actual competency deficiencies
should remain explicit.

Verified qualifications, candidate-confirmed
skills, and suitable proficiency assessments
could provide additional evidence where
required.

Further error-propagation studies should
use independently adjudicated extraction
reference labels and distinguish confirmed
errors from diagnostic indicators.

Both unsupported skill additions and
omitted relevant skills should be examined
through controlled perturbation scenarios.

Future studies may also regenerate job
recommendation retrieval and ranking to
evaluate interactions beyond the fixed-pair
downstream analysis.

Larger and more diverse evaluation samples
should be considered before estimating
population-level error-propagation behavior.

Existing independent computational checks,
evidence policies, and reproduction
procedures should remain in place.

## Revision 13 - Section 5.3 Career Support Enhancement

Location: Original Career Support Enhancement,
page 81.

Action: Replace the course-recommendation contribution only.

Future course recommendation development
should systematically expand the approved
ESCO-to-course mapping register.

Candidate mappings may be prioritized
according to the frequency of uncovered
actionable skill concepts, subject to
documented review and acceptance criteria.

The existing pending candidate records
provide a starting point for this review
but should not be introduced into
operational recommendations without
meeting the required approval conditions.

Independent expert assessment should
examine semantic course relevance, learning
objectives, prerequisite requirements,
and the suitability of course-skill
associations.

Course catalog information and quality
metadata should be maintained using
documented source versions and
verification procedures.

User-centered and, where feasible,
longitudinal evaluation should examine
the practical usefulness of recommended
resources, individual learning outcomes,
and career-development benefits.

Requires Verification requirements should
remain excluded from actionable
course-recommendation priorities.

Integration note:
Retain the separate related-occupation
future-work contribution.

## Revision 14 - Section 5.3 System Integration and Reproducibility

Location: System Integration, Explainability, and
User-Centered Evaluation, page 81.

Action: Append the following paragraphs.

Future reproducibility verification should
include execution in a clean environment on
another computer using the documented
dependencies, original source artifacts,
and reproduction instructions.

Cross-environment testing should distinguish
expected representation differences,
permitted numerical variation, and
substantive output inconsistencies.

Portability improvements should preserve
the identity and provenance of archived
research inputs and reference results.

Future integration testing should verify
the complete workflow from resume input
to displayed job recommendations, skill-gap
evidence, and course recommendations.

The displayed outputs should be reconciled
with validated analytical records and
traceability information.

Independent explanation evaluation should
examine whether users correctly understand
recommendation scores, unavailable evidence,
potential skill gaps, and the limitations
of approved learning-resource mappings.

## Final Integration Notes

1. Update the RQ3 and RQ4 conclusion paragraphs.
2. Use 97.05% corrected skill-gap evaluation coverage.
3. Use 22,653 ranked course recommendations.
4. Use 2,464 course-receiving resumes.
5. Use 36.70% approved course-mapping coverage.
6. Preserve the original 161 approved relationships.
7. Distinguish raw-phrase and processed-expression results.
8. Preserve the conditional interpretation of error propagation.
9. Do not describe C and D indicators as confirmed errors.
10. Preserve the historical 19/21 AUD-11 result.
11. Do not claim all 65 reproduced files were byte-identical.
12. Do not claim cross-machine execution was completed.
13. Do not claim independent human semantic evaluation
    was completed.
14. Reconcile the corrected operational version with
    the other component owners.
15. Do not overwrite their conclusion, limitations,
    or future-work contributions.
16. Retain unrelated privacy and fairness limitations
    unless updated by their responsible component owners.
17. Reconcile chapter and section references during
    final integration.

## Evidence Sources for the Final Editor

- NEXORA_FinalProject.pdf, original Chapter 5.
- FINAL_BEFORE_AFTER_RESULTS.csv.
- CHAPTER_3_ACADEMIC_REVISIONS.md.
- SECTION_4_5_ACADEMIC_REVISIONS.md.
- SECTION_4_6_ACADEMIC_REVISIONS.md.
- SECTION_4_7_1_ACADEMIC_REVISIONS.md.
- SECTION_4_9_ACADEMIC_REVISIONS.md.
- STEP_9_8_8_FINAL_COMPARISON_SUMMARY.json.
- AUD03_REPRODUCIBILITY_REPORT.md.
- AUD03_INDEPENDENT_FINAL_VALIDATION.json.

These filenames identify supporting research artifacts.
They are not proposed additions to the numbered bibliography.
