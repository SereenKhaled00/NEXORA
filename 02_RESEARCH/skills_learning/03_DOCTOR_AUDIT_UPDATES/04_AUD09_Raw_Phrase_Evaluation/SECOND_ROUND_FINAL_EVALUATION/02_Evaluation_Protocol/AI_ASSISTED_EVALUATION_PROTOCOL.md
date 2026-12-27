# AUD-09 — Rubric-Guided AI-Assisted Contextual Semantic Evaluation

## 1. Evaluation Objective

The evaluation assesses the contextual semantic suitability of ESCO normalization decisions using a frozen random sample of 200 raw phrase occurrences.

The assessment is supplementary to the operational normalization procedure and does not modify its mapping decisions or downstream outputs.

## 2. Evaluation Approach

A rubric-guided AI-assisted contextual semantic evaluation approach was adopted.

The assessment considers phrase validity, contextual meaning, semantic compatibility, mapping granularity, and the available ESCO candidate reference information.

The approach is informed by the broader literature on AI-assisted evaluation but does not claim to implement the G-Eval algorithm or reproduce an established automated evaluation framework.

## 3. Assessment Evidence

The evaluation evidence includes:

- Frozen raw phrase sample.
- Original normalization results.
- Available source context.
- ESCO candidate identifiers and preferred labels.
- Available candidate definitions, descriptions, and scope notes.
- Semantic evaluation rubric.
- Three preserved evaluation versions.
- Final adjudicated evaluation workbook.

## 4. Assessment Criteria

| Assessment Field | Permitted Values |
|---|---|
| phrase_is_skill | YES, NO, UNCERTAIN |
| accepted_mapping_correct | YES, NO, UNCERTAIN, NA |
| ambiguous_candidate_supported | YES, NO, UNCERTAIN, NA |
| unmapped_reason | NON_SKILL, VALID_SKILL_NO_EXACT_ALIAS, FRAGMENT_OR_NOISE, UNCERTAIN, OTHER, NA |

Accepted mappings are assessed according to contextual semantic compatibility rather than lexical similarity alone.

Ambiguous mappings are assessed according to whether at least one available candidate is contextually supported.

Supported candidate identifiers must correspond to the original candidate reference evidence.

Unmapped reasons describe the observed normalization outcome and do not establish the absence of a suitable concept from the complete ESCO taxonomy.

## 5. Evaluation Versions and Adjudication

Three evaluation versions, designated A, B, and C, were preserved for comparison.

Version B was selected as the baseline for the final adjudicated evaluation.

Agreement and disagreement were assessed across four judgment fields.

Of the 200 evaluated occurrences, 129 demonstrated unanimous agreement and 71 contained at least one disagreement.

The final adjudicated decisions were distributed as follows:

| Decision Source | Records |
|---|---:|
| B_Retained | 181 |
| A_Adopted | 3 |
| C_Adopted | 12 |
| Adjudicated_Correction | 4 |
| Total | 200 |

The final adjudicated workbook includes decision-source information and change documentation.

## 6. Logical Consistency and Quality Assurance

The final evaluation was subjected to checks covering:

- Record completeness and identifier uniqueness.
- Permitted assessment values.
- Mapping-status applicability.
- Logical consistency between assessment fields.
- Supported candidate URI validity.
- Original sample and normalization traceability.
- Agreement metric reproducibility.
- Input file preservation.

These checks establish structural, logical, and computational consistency. They do not independently establish semantic correctness.

## 7. Evaluation Provenance

Version B is documented as AI-assisted.

The available evidence does not establish independent human reviewer identities or reviewer independence for the three evaluation versions.

Complete model identifiers, generation settings, and exact prompts are not verified in the current evidence inventory. Consequently, exact reproduction of the original AI-generated judgments is not claimed.

Computational reproduction of the reported agreement metrics is distinguished from reproduction of the original semantic judgments.

## 8. Relationship to the Planned Human Review

HUMAN_REVIEW_INSTRUCTIONS.md is retained as documentation of the originally planned independent human review protocol.

Its inclusion does not establish that independent human annotation was performed.

The reported results are AI-assisted contextual semantic assessment results rather than independently established human ground-truth labels.

Inter-version agreement must not be interpreted as independent human inter-annotator reliability.

## 9. Academic Limitations

The evaluation may be affected by AI judgment bias, contextual ambiguity, incomplete evidence, and inconsistent interpretation of semantic granularity.

The limited number of accepted and ambiguous mappings restricts the generalizability of the reported estimates.

The assessment does not establish exhaustive semantic recall or F1 performance across the complete ESCO taxonomy.

Independent human contextual validation remains necessary for stronger semantic accuracy claims.

Acceptance of AI-assisted assessment as an alternative to independent human evaluation remains subject to academic supervisor approval.

## 10. Final Evaluation Artifact

The designated final evaluation artifact is:

ESCO_Adjudicated_Evaluation_200_FINAL.xlsx

The original evaluation versions, frozen sample, normalization decisions, operational algorithms, and downstream recommendation outputs remain preserved.
