# Section 4.5 - ESCO Skill Normalization (RQ3)

## Scope and Integration Instructions

Reference document: NEXORA_FinalProject.pdf.
Original pages: 59-62.

This revision preserves the original exact-alias mapping results,
internal reference consistency results, unmapped-expression
diagnostics, and accepted LinkedIn-ESCO relationships.

The supplementary results address the raw skill-phrase diagnostic
and cross-component LinkedIn-ESCO verification.

The automated diagnostics do not constitute completed independent
human semantic evaluations. Supervisor approval of the provisional
automated alternatives remains outstanding.

Retain existing Tables 4.11-4.15 and their verified values.
Assign final numbers to the supplementary tables during integration.

## Revision 1 - Section 4.5 Introduction

Action: Append the following paragraph to the existing introduction.

Supplementary evaluations were conducted to examine raw resume
skill expressions before restriction to the previously mapped
skill-expression population and to strengthen the provenance
and cross-component verification of LinkedIn-ESCO relationships.

These evaluations were performed separately from the original
normalization assessment. They retained the existing operational
mapping decisions and did not introduce additional accepted skill
relationships.

## Revision 2 - Section 4.5.1 Original Results

Action: Retain the existing subsection and Table 4.11.

The following original values remain unchanged:

| Mapping Status | Count | Percentage (%) |
|---|---:|---:|
| Accepted | 2470 | 92.72 |
| Ambiguous | 80 | 3.00 |
| Unmapped | 114 | 4.28 |
| Unknown | 0 | 0.00 |
| Total | 2664 | 100.00 |

Retain the original examples and the explanation of selection
bias associated with evaluating previously mapped expressions.

## Revision 3 - Section 4.5.1 Raw Skill Phrase Evaluation

Action: Add the following supplementary discussion after the
existing subsection and before Section 4.5.2.

Suggested subheading:
Supplementary Raw Skill Phrase Evaluation

To investigate normalization coverage beyond previously mapped
skill expressions, a supplementary evaluation examined a frozen
sample of 200 raw resume skill-phrase occurrences. The sample was
selected using a fixed random seed of 42 and represented 186
resumes across the 24 resume categories.

The exact-alias lookup was applied without introducing new
mapping rules or changing the original operational decisions.

Proposed table caption:
Distribution of Exact-Alias Mapping Results for Raw Skill Phrases

| Mapping Status | Count | Percentage (%) |
|---|---:|---:|
| Accepted | 24 | 12.00 |
| Ambiguous | 5 | 2.50 |
| Unmapped | 171 | 85.50 |
| Unknown | 0 | 0.00 |
| Total | 200 | 100.00 |

Unique exact-alias mapping coverage was 12.00%, while 14.50% of
the sampled occurrences returned at least one candidate concept,
including ambiguous outcomes. The remaining 85.50% returned no
exact-alias mapping.

The raw-phrase results differ substantially from the 92.72%
coverage observed for the previously processed population of
2,664 unique normalized skill expressions. However, these
percentages concern different evaluation populations and units
of analysis: raw phrase occurrences and unique previously
mapped expressions.

The difference illustrates the sensitivity of exact-alias
coverage to the evaluated input population. It should not be
interpreted as a measured decline in normalization accuracy or
as evidence that the corrected operational system performs
worse than the historical configuration.

No additional operational skill mappings were accepted as a
result of this supplementary evaluation.

## Revision 4 - Section 4.5.1 Automated Semantic Diagnostic

Action: Insert after the raw-phrase evaluation discussion.

Suggested subheading:
Exploratory Semantic and Lexical Retrieval Diagnostics

An exploratory latent semantic analysis diagnostic was used to
examine whether a description-based representation of ESCO
concepts recovered the original exact-alias candidates.

The representation used word-level TF-IDF and truncated singular
value decomposition, as described in Section 3.10. A separate
character-level TF-IDF diagnostic compared raw phrases with
ESCO preferred labels.

The latent semantic representation produced usable scores for
175 of the 200 sampled occurrences (87.50%). The remaining 25
occurrences (12.50%) were recorded as abstentions because no
usable vocabulary features were available.

Proposed table caption:
Exploratory Raw Skill Phrase Retrieval Results

| Diagnostic Metric | Result |
|---|---:|
| Total raw phrase occurrences | 200 |
| Occurrences with usable LSA scores | 175 |
| LSA abstentions | 25 |
| Accepted occurrences | 24 |
| Accepted occurrences with usable scores | 21 |
| Original accepted URI at rank 1 | 1/24 |
| Original accepted URI within Top-5 | 6/24 |
| Lexical baseline agreement at rank 1 | 11/24 |
| Ambiguous occurrences with usable scores | 4/5 |
| Ambiguous occurrences with an original candidate within Top-5 | 1/5 |
| Unmapped occurrences with usable scores | 150/171 |
| Recorded reference candidate consistency | 34/34 |

Among the 24 Accepted occurrences, the original accepted URI
was recovered at rank one for one occurrence and within the
first five results for six occurrences. Restricting the
denominator to the 21 scored Accepted occurrences yielded
corresponding agreement proportions of 4.76% and 28.57%.

The separate lexical diagnostic recovered the original accepted
URI at rank one for 11 of the 24 Accepted occurrences.

Of the five Ambiguous occurrences, four received usable LSA
scores, and one occurrence returned an original candidate
within its first five retrieval results.

These observations indicate limited agreement between the
description-based diagnostic and the existing exact-alias
decisions. They do not identify which mapping method is
semantically correct.

The diagnostic also produced high similarity scores for
potentially misleading associations. For example, the phrase
"Quality Assurance" retrieved the ESCO concept "control grape
quality" with a cosine similarity of approximately 0.9750.

This example demonstrates that a high similarity score cannot
be interpreted directly as semantic correctness or a calibrated
mapping probability.

Exploratory threshold analyses were conducted at cosine
similarities of 0.20, 0.40, 0.60, and 0.80. These thresholds
were not calibrated against independent human reference labels
and were not adopted as operational acceptance thresholds.

All 37 automated QA checks passed. The original sample,
candidate identifiers, and exact-alias mapping decisions were
preserved.

The local reproduction yielded nine byte-identical result files
and one configuration file with documented environment and
numerical representation differences.

The supplementary diagnostic provides computational evidence
of retrieval behavior, ambiguity, and input sensitivity.
Independent contextual annotation remains necessary to
establish semantic Precision, Recall, and F1.

## Revision 5 - Sections 4.5.2 and 4.5.3

Action: Retain the existing subsections and Tables 4.12 and 4.13.

The following results remain unchanged:

- Total ESCO reference concepts: 13939.
- Unique reference mappings: 13713 (98.38%).
- Ambiguous reference mappings: 226 (1.62%).
- Reference not found: 0.
- Overall reference recovery: 100.00%.
- Bridge-supported unmapped expressions: 23.
- Expressions supported only by previous mappings: 91.
- Total original unmapped expressions: 114.

The original internal reference evaluation remains distinct
from the supplementary raw-phrase diagnostic.

Do not combine the 114 previously processed unmapped
expressions with the 171 unmapped raw phrase occurrences.

## Revision 6 - Section 4.5.4 Original Job-Skill Results

Action: Retain Tables 4.14 and 4.15 and the original
17-check QA results.

The original validation population and relationship counts
remain unchanged.

| Validation Metric | Count |
|---|---:|
| Original job-skill relationships | 878724 |
| Accepted job-skill relationships | 878640 |
| Excluded Digital Competence Area relationships | 84 |
| Duplicate job-skill relationships | 0 |
| ESCO URIs missing from the reference | 0 |
| Unknown job identifiers | 0 |
| Distinct accepted ESCO concepts | 3350 |

The historical profile population contains 123849 jobs,
including 119626 with accepted skill evidence and 4223
with Unknown skill evidence.

These values belong to the historical validation universe.
The corrected operational job universe contains 123842 jobs.

The seven historical-only records have Unknown skill evidence.
The corresponding scope difference does not justify altering
the historical validation table.

The recommendation-ranking snapshot retains its own original
job-skill evidence. The accepted-only job-skill reference is
used by the downstream skill-gap component.

## Revision 7 - Section 4.5.4 Supplementary Verification

Action: Append after the existing final paragraph of
Section 4.5.4.

Suggested subheading:
Supplementary LinkedIn-ESCO Provenance and Integration Verification

The provenance of the LinkedIn-ESCO relationships was examined
through inspection of the recovered original extraction and
refinement notebooks, their saved execution outputs, and the
associated source manifests.

The historical generation stages were documented from the
preserved notebooks rather than presented as newly executed
historical extraction experiments.

An independent cross-component verification reconciled the
archived job-skill evidence with the accepted-only ESCO
reference and the corrected operational recommendation
outputs.

Eleven archived diagnostic metrics were independently
recounted from the stored evidence for all 878724 original
job-skill relationships.

The verification confirmed the recorded identifiers of 53
flagged diagnostic relationships. These flags were retained
as indicators requiring further contextual investigation and
were not interpreted as confirmed semantic errors.

Proposed table caption:
Supplementary LinkedIn-ESCO Technical Verification Results

| Verification Metric | Result |
|---|---:|
| Selected upstream manifest entries verified | 33/33 |
| Archived diagnostic metrics reconciled | 11/11 |
| Flagged relationship identifiers reconciled | 53 |
| Original relationships | 878724 |
| Accepted relationships | 878640 |
| Excluded generic relationships | 84 |
| Historical job profiles | 123849 |
| Operational job universe | 123842 |
| Historical-only Unknown jobs | 7 |
| Direct recommendation pairs reconciled | 12355 |
| Archived upstream QA checks | 12/12 |
| Independent integration QA checks | 33/33 |

The accepted relationship sets reconciled with the downstream
job-skill profiles without requiring changes to the original
recommendation scores, ranks, or mapping policies.

The corrected direct-recommendation outputs contained 12355
resume-job pairs across 5579 distinct jobs. Their identifiers,
ranks, and score fields agreed with the regenerated skill-gap
records.

The additional 33 independent integration checks passed.
These checks are distinct from the original 17 job-skill
validation checks and the archived 12 upstream QA checks.

The four designated supplementary verification outputs
were reproduced locally with identical content after
normalization of line-ending representation.

The procedure establishes technical provenance and
cross-component consistency. It does not establish
independent semantic correctness, and the diagnostic recount
does not constitute a fresh scan of all job descriptions.

The requested independent semantic spot-check has not been
completed. Consequently, semantic precision remains
unavailable, and supervisor acceptance of the automated
alternative remains outstanding.

## Revision 8 - Section 4.5.5 Discussion and Answer to RQ3

Action: Replace the existing discussion with the following
revised text. Retain the existing citation [12].

ESCO-based normalization achieved unique exact-alias mapping
coverage of 92.72% across 2664 previously processed
resume-derived skill expressions, with 98.38% unique reference
mapping and 100% internal reference recovery.

The supplementary raw-phrase evaluation achieved unique
exact-alias mapping coverage of 12.00% across 200 sampled
raw phrase occurrences. Including ambiguous outcomes, 14.50%
of these occurrences returned at least one candidate concept.

These results concern different input populations and
demonstrate the importance of distinguishing normalization
coverage for previously processed skill expressions from
coverage for raw resume text.

Ambiguous and unmapped expressions highlight the limitations
of exact-alias matching. Although the Skill Bridge, previous
mappings, and exploratory semantic retrieval provide
complementary diagnostic evidence, they do not independently
resolve the contextual meaning of the evaluated expressions.

The exploratory description-based retrieval diagnostic
showed limited agreement with the original exact-alias
decisions. Its abstentions and potentially misleading
high-similarity associations further demonstrate that
similarity scores alone are insufficient to establish
semantic correctness.

Validation of 878640 accepted LinkedIn-ESCO relationships,
together with the supplementary provenance and integration
checks, supports the structural consistency of the skill
representations used in downstream analysis.

However, identifier validity, reference consistency, and
agreement between computational procedures do not establish
that the relationships accurately represent the skills
required by the original job descriptions.

These findings align with the use of standardized ESCO
representations by Kavas et al. [12], whose enhanced
skill-selection model achieved an F1 score of 0.48 compared
with 0.43 for the baseline. Direct quantitative comparison
remains inappropriate because the evaluation tasks,
datasets, and metrics differ.

In response to RQ3, ESCO supports standardized and
structurally consistent skill representations within the
evaluated datasets. Nevertheless, normalization coverage
depends on the evaluated input population, and the
supplementary raw-phrase results reveal limitations of
exact-alias lookup beyond previously processed expressions.

Independent contextual annotation is required to establish
semantic Precision, Recall, and F1 for resume-derived and
job-related skills. The automated diagnostics therefore
provide supplementary computational evidence rather than
a completed independent semantic evaluation.

## Final Integration Notes

1. Preserve Tables 4.11-4.15.
2. Preserve the original 92.72% mapping coverage.
3. Distinguish unique normalized expressions from raw
   phrase occurrences.
4. Do not describe 12.00% as semantic accuracy.
5. Do not describe LSA agreement as Precision or Recall.
6. Retain the original accepted mapping decisions.
7. Keep the historical and operational job populations
   separate.
8. Do not describe the 53 flagged relationships as
   confirmed mapping errors.
9. Do not claim completion of the human semantic
   spot-check.
10. Do not describe saved notebook outputs as a new
    historical extraction run.
11. Assign supplementary table numbers during integration.
12. Retain citation [12]; reconcile any new methodological
    citations during the final reference review.

## Evidence Sources for the Final Editor

- Original Section 4.5, NEXORA_FinalProject.pdf.
- Salma_AUD09_Raw_Phrase_Computational_Evidence.zip.
- Salma_AUD09_Automated_Semantic_Diagnostic_PROVISIONAL.zip.
- Salma_AUD10_Cross_Component_Evidence.zip.
- STEP_9_8_5_AUD09_COMPARISON.json.
- STEP_9_8_6_AUD10_COMPARISON.json.
- STEP_9_8_6_1_AUD10_CLOSEOUT.json.
- STEP_9_8_8_FINAL_COMPARISON_SUMMARY.json.
- AUD03_INDEPENDENT_FINAL_VALIDATION.json.

These filenames identify supporting research artifacts.
They are not proposed additions to the numbered bibliography.
