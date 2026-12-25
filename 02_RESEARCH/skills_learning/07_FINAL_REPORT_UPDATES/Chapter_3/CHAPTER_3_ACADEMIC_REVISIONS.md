# Chapter 3 - Methodology: Proposed Academic Revisions

## Scope and Integration Instructions

Reference document: NEXORA_FinalProject.pdf.
Original Chapter 3 pages: 27-45.

This document contains targeted revisions for the ESCO skill
normalization, skill-gap analysis, learning-resource recommendation,
and downstream error-propagation components.

Retain the original section numbering, equations, figures, tables,
references, and unaffected methodological descriptions.

These revisions describe the completed computational work.
Independent human semantic validation remains outstanding.
The automated diagnostics must not be presented as approved
substitutes for human evaluation without supervisor authorization.

## Revision 1 - Section 3.4.4

Location: LinkedIn Job-Posting Data Preprocessing, pages 34-35.

Action: Append the following paragraph after the existing discussion
of accepted job-skill profiles and Unknown evidence.

The provenance of the LinkedIn-ESCO relationships was examined
through a supplementary cross-component verification procedure.
The archived generation records and source manifests were reviewed,
and the accepted relationships were independently reconciled with
the ESCO reference identifiers and the job-skill evidence used by
the downstream component. The recommendation-ranking snapshot and
the accepted-only skill-gap reference were maintained separately.
Differences between their job-skill counts were recorded without
modifying the original recommendation ranks or scores. This
procedure establishes technical consistency and traceability but
does not independently establish the semantic correctness or
completeness of the generated job-skill relationships.

Integration note:
Retain the original explanation of Digital Competence Area
exclusions and Unknown job-skill evidence.

The original relationship-generation pipeline was not regenerated
end to end during this supplementary verification.

## Revision 2 - Section 3.4.5

Location: Coursera Data Preprocessing, page 35.

Action: Replace the existing paragraph written in future tense.

The Coursera dataset was checked for duplicate course identifiers
and URLs, missing course names or skill information, and limited
textual content. Relevant fields were standardized to support
ESCO-course mapping. The prepared catalog retained source skill
information, cleaned learning outcomes, and matching text.
The course_id was used to link catalog records, mapping records,
and recommendation outputs. Courses with limited textual content
could be retained with the corresponding quality indicators.
A metadata quality score supported the ranking of eligible courses
as described in Section 3.7.5.

The approved mapping register was retained without expanding or
replacing its accepted course-concept relationships. Mapping
eligibility was determined by the documented matching status,
review status, recommendation-use flag, and identifier validity.
Missing historical quality-score values were investigated against
the preserved catalog sources and the verified operational
quality-score snapshot. Recorded approval metadata was treated
as evidence of source approval rather than independent validation
of course relevance or learning outcomes.

## Revision 3 - Section 3.5.2

Location: Resume-ESCO Mapping Validation, page 36.

Action: Retain the existing text.

The original paragraph correctly distinguishes structural validity
from semantic precision. No replacement is required.

## Revision 4 - Section 3.5.4

Location: Decision Traceability and Annotation Reliability, page 37.

Action: Append the following paragraph.

Supplementary automated diagnostics were conducted to examine
raw resume skill expressions and the consistency of LinkedIn-ESCO
relationships. These diagnostics retained the original mapping
decisions and recorded the evidence used for each computational
assessment. Agreement between automated methods was interpreted
as a diagnostic indicator rather than an independently annotated
semantic reference. Consequently, the automated results do not
establish the precision, recall, or semantic accuracy of skill
mappings on actual resume and job data.

## Revision 5 - Sections 3.7.2 and 3.7.5

Location: ESCO Skill Extraction and Normalization Model,
and Skill-Gap and Learning-Resource Recommendation Model,
pages 41-42.

Action: Retain the existing algorithmic descriptions.

No changes were made to the original skill-normalization rules,
evidence-classification policy, approved course-mapping policy,
or course-selection constraints during operational regeneration.

The maximum of five prioritized skills with approved mappings,
three course candidates per skill, and ten distinct courses per
resume remains unchanged.

## Revision 6 - Section 3.10: RQ3

Location: Experimental Design, page 43.

Action: Replace the existing RQ3 experimental-design paragraph
with the following paragraphs.

RQ3 - ESCO Skill Normalization: Evaluation comprised exact-alias
lookup of previously mapped resume-derived skill expressions,
internal ESCO reference validation, diagnostic analysis of
ambiguous and unmapped expressions, and technical validation of
LinkedIn-ESCO skill relationships.

A supplementary diagnostic examined a fixed sample of 200 raw
resume skill-phrase occurrences, selected using a fixed random
seed of 42. The original phrase sample, exact-alias mapping
outcomes, and candidate identifiers were preserved. The raw
sample was evaluated separately from the previously processed
skill-expression population to avoid treating their mapping
coverage estimates as directly comparable.

An exploratory semantic-retrieval diagnostic represented the
descriptions, definitions, and scope notes of the 13,939 ESCO
reference concepts using word-level TF-IDF with unigrams and
bigrams. The reference representation was reduced using
100-dimensional truncated singular value decomposition to
construct a latent semantic analysis representation. The model
was fitted without using the original alias decisions as
supervised labels. Cosine similarity was used to rank reference
concepts for each raw phrase. Queries without usable vocabulary
features were recorded as abstentions.

A separate character-level TF-IDF diagnostic compared raw
phrases with ESCO preferred labels using character n-grams of
lengths three to five. Agreement with the original mapping
decisions and sensitivity to exploratory similarity thresholds
were examined without replacing the operational mapping rules.

The supplementary procedures constituted computational
diagnostics rather than an independently annotated human
evaluation. Similarity scores were not interpreted as calibrated
probabilities or evidence of semantic correctness.

## Revision 7 - Section 3.10: RQ4

Location: Experimental Design, page 43.

Action: Replace the existing RQ4 experimental-design paragraph.

RQ4 - Skill-Gap Analysis: Synthetic resume-job pairs with
predefined skill sets and expected outputs covered full,
partial, and no overlap, empty skill sets, and Unknown job-skill
evidence. A separate synthetic fault-injection experiment
illustrated classification metrics under controlled errors.

Operational evaluation was conducted using the corrected
team-adopted resume-processing outputs and the corresponding
frozen direct-recommendation results. The analysis covered all
12,355 operational resume-job recommendation pairs, including
independent recomputation of the 11,990 evaluable pairs.
Unknown job-skill evidence was retained without assigning
artificial zero-overlap values.

The original recommendation identities, ranks, and scores were
preserved throughout the downstream analysis. Skill evidence
was classified using accepted candidate and job-skill concept
identifiers together with the unverified-skill register.
The historical real-data diagnostic sample remained separate
from the corrected operational evaluation.

## Revision 8 - Section 3.10: Error Propagation

Location: Immediately after the revised RQ4 experimental design.

Action: Add the following paragraphs.

Cross-Component Error Propagation: A supplementary sensitivity
experiment examined how potential upstream skill-extraction
errors could affect downstream skill-gap classifications and
learning-resource recommendations. The experiment used the
available judgeable subset of the resume-extraction evaluation
reference and retained the corresponding operational
recommendation pairs.

The experimental subset comprised 90 resumes and 450 fixed
resume-job recommendation pairs. Three scenarios were examined:
the unchanged baseline, removal of accepted resume-skill
relationships associated with the C indicator group, and
removal of relationships associated with the combined C and D
indicator groups.

These indicator groups were derived from the available
extraction-error diagnostics. They were treated as hypothetical
perturbation sets rather than independently adjudicated
extraction errors.

The recommendation pairs and their ranks, job-skill reference,
evidence-classification policies, and approved course mappings
were held fixed. Downstream skill-gap classifications,
actionable skill priorities, and course recommendations were
recomputed for each scenario.

The experiment was designed to assess conditional downstream
sensitivity to candidate-skill evidence. It did not establish
causal error rates, full-population semantic performance, or
changes in recommendation-ranking quality. False-negative skill
injection was outside the scope of this experiment.

## Revision 9 - Section 3.11: RQ3

Location: Evaluation Metrics, page 44.

Action: Append the following paragraph to the original RQ3 text.

The supplementary raw-phrase diagnostics additionally reported
mapping-status coverage, semantic-retrieval abstention rates,
original-candidate agreement at ranks one and five, and
sensitivity to exploratory cosine-similarity thresholds of
0.20, 0.40, 0.60, and 0.80. Agreement was reported with explicit
denominators for the relevant phrase groups and scored
subsets. These measures describe retrieval behavior and
consistency with the original mapping outcomes rather than
independently established semantic accuracy.

## Revision 10 - Section 3.11: RQ4 and Error Propagation

Location: Evaluation Metrics, page 44.

Action: Append the following paragraph after the original RQ4
evaluation-metrics description.

The downstream sensitivity experiment reported changes in
Matched and Not Evidenced requirements, affected recommendation
pairs and resumes, mean pair-level skill coverage, micro-averaged
skill coverage, actionable skill priorities, and approved
course-mapping coverage. Course membership and ranking changes
were examined separately to distinguish changes in recommended
resources from changes in their ordering. Comparisons were
conducted over the same fixed recommendation pairs and
job-skill requirements across scenarios.

These measures quantify computational sensitivity under the
specified perturbations and are not estimates of independently
verified semantic error propagation.

## Revision 11 - Section 3.13

Location: Explanation Traceability and Fidelity Evaluation,
page 45.

Action: Insert the following paragraph immediately before the
existing final sentence concerning formal evaluation.

Ranked resume-course recommendations and course-skill
explanation records were stored at different levels of
granularity. A course was retained as a single ranked
recommendation for a resume, while a separate explanation
record was generated for each associated prioritized skill.
Consequently, one ranked course recommendation could have
multiple course-skill explanation records.

Technical validation examined the uniqueness of recommendation
and explanation identifiers, the consistency of associated
course ranks, the use of approved mappings, and traceability
to the originating Not Evidenced job-skill requirements.
These checks established structural traceability rather than
user-perceived explanation quality or independently measured
semantic fidelity.

Integration note:
Retain the existing final sentence regarding the need for
a separate explanation-fidelity and user-understanding study.

## Revision 12 - Section 3.14

Location: Reproducibility, page 45.

Action: Append the following paragraphs without removing the
existing resume-component reproducibility description.

The skill-normalization, skill-gap, and course-recommendation
components were reproduced in a separately prepared research
environment using Python 3.12.4, NumPy 1.26.4, pandas 2.2.2,
SciPy 1.13.1, and scikit-learn 1.4.2.

Reproduction procedures used verified copies of the original
research code and source data, with regenerated outputs stored
separately from their reference counterparts. Input identity
and preservation were checked using SHA-256 hashes.
Independent operational checks and component-level unit tests
were conducted to verify the computational outputs.

Output comparison distinguished byte-identical files from
files differing only in line-ending representation. Any
remaining differences were investigated and documented
explicitly rather than treated as exact reproduction.

The archived error-propagation runner required a separate
compatibility wrapper to accommodate differences in ZIP
member-path separators. The original runner and input archives
were preserved, and the original source-hash verification
requirements remained in effect.

The reproduction evidence package retained documented
dependencies, verified input sources, research scripts,
reference and regenerated outputs, execution logs,
comparison records, and SHA-256 manifests.

Archive integrity was independently verified after packaging.
The resulting evidence establishes reproducibility under the
tested local conditions, subject to the documented limitations.
It does not establish independent semantic accuracy or
successful execution on another computer.

## Final Integration Notes

1. Preserve the original production algorithms and policies.
2. Retain the separate historical experimental configurations.
3. Do not present automated diagnostics as human annotations.
4. Do not describe all reproduced files as byte-identical.
5. Do not claim that cross-machine execution was tested.
6. Preserve the distinction between historical and corrected
   operational results.
7. Do not introduce unverified reference numbers.
8. Reconcile terminology and numbering during final integration.
9. Supervisor approval of the provisional automated alternative
   remains outstanding.
10. This file is a proposed academic revision document and
    does not modify the original thesis.
