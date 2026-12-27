# AUD-09 — Results and Error Analysis

**Target section:** 4.5.1 — Skill Normalization Evaluation

**Placement:** After the raw-phrase evaluation and computational diagnostic results.

**Update type:** Supplementary addition.

---

## AI-Assisted Contextual Semantic Evaluation

The supplementary evaluation examined 200 raw skill-phrase occurrences from 186 resumes across 24 categories. Of these, 159 occurrences (79.50%) were judged to represent valid skills, 25 (12.50%) were classified as non-skills, and 16 (8.00%) remained uncertain.

The normalization results contained 171 unmapped occurrences, five ambiguous mappings, and 24 accepted mappings. These mapping statuses were retained in the contextual evaluation, which assessed their semantic suitability separately.

### Semantic Evaluation Results

| Metric | Count or basis | Result |
|---|---:|---:|
| Evaluated raw phrase occurrences | 200 | 100.00% |
| Valid skills | 159/200 | 79.50% |
| Non-skills | 25/200 | 12.50% |
| Uncertain skill validity | 16/200 | 8.00% |
| Correct accepted mappings | 20/24 | 83.33% |
| Incorrect accepted mappings | 4/24 | 16.67% |
| Uncertain accepted mappings | 0/24 | 0.00% |
| AI-assisted semantic precision | 20/24 | 83.33% |
| Lower precision bound | 20/24 | 83.33% |
| Upper precision bound | 20/24 | 83.33% |
| Ambiguous candidate support | 5/5 | 100.00% |
| Accepted mapping coverage | 24/200 | 12.00% |
| Any-candidate coverage | 29/200 | 14.50% |

The evaluation identified four incorrect mappings and judged 20 of the 24 accepted mappings to be contextually correct, resulting in an AI-assisted semantic precision estimate of 83.33%. The lower and upper precision bounds were identical because none of the accepted mappings received uncertain judgments. These bounds account for unresolved judgments rather than statistical sampling uncertainty.

At least one ESCO candidate was contextually supported for each of the five ambiguous expressions. However, this finding does not establish that every expression has a single correct mapping. The small number of ambiguous cases also limits the generalizability of this result.

Accepted mapping coverage was 12.00%, while any-candidate coverage was 14.50%. These results describe mapping availability within the raw-phrase sample rather than semantic correctness.

### Unmapped Error Analysis

The 171 unmapped occurrences were classified according to the predefined evaluation rubric.

| Error category | Count | Percentage of unmapped occurrences |
|---|---:|---:|
| Valid skill with no appropriate exact-alias mapping | 130 | 76.02% |
| Non-skill | 17 | 9.94% |
| Fragment or noise | 8 | 4.68% |
| Uncertain | 16 | 9.36% |
| Other | 0 | 0.00% |
| Total | 171 | 100.00% |

Most unmapped occurrences were judged to represent valid skills for which the normalization procedure did not produce an appropriate exact-alias mapping. Of the 171 unmapped occurrences, 130 (76.02%) fell into this category.

The findings suggest that limited lexical matching contributes to the low mapping coverage observed in the raw sample. However, they do not establish that these skills are absent from the full ESCO taxonomy. Other unmapped occurrences contained non-skill content, incomplete expressions, noise, or insufficient evidence for a determinate judgment.

### Examples of Incorrect Accepted Mappings

The contextual evaluation identified four accepted mappings that were considered semantically incorrect.

| Sample ID | Raw phrase | Accepted ESCO concept | Identified issue |
|---|---|---|---|
| AUD09_012 | networking | build networks | The resume context concerns ICT networking rather than interpersonal relationship building. |
| AUD09_038 | PeopleSoft | database management systems | The expression refers to enterprise application software rather than a database management system. |
| AUD09_158 | Design | think creatively | The source refers to Windows Server design rather than general creative thinking. |
| AUD09_166 | SAP | SAP Data Services | The context supports SAP ERP familiarity but does not establish experience with the specific SAP Data Services product. |

These examples illustrate how lexical similarity can produce mappings that differ from the intended meaning or level of specificity. They highlight the importance of contextual information and appropriate concept granularity when evaluating skill normalization results.

The identified errors were recorded for evaluation purposes without modifying the operational mapping decisions.

### Inter-Version Agreement and Adjudication

The three evaluation versions agreed on all four assessment fields for 129 of the 200 occurrences (64.50%). The remaining 71 occurrences (35.50%) contained at least one disagreement.

| Evaluation versions | Exact agreement across all four fields |
|---|---:|
| A and B | 72.50% |
| A and C | 73.00% |
| B and C | 80.00% |

The adjudicated evaluation retained 181 decisions from Version B, adopted three decisions from Version A and 12 from Version C, and introduced four adjudicated corrections.

These figures describe agreement between evaluation versions and do not establish independent human inter-annotator reliability.

### Evaluation Integrity and Interpretation

The evaluation contained 200 unique sample identifiers and 200 unique phrase identifiers. Cross-source validation confirmed that all 200 records matched the source sample and normalization results. Each of the five recorded supported candidate URIs belonged to its corresponding original candidate set.

Structural, rubric, logical consistency, and source traceability checks identified no unresolved errors within the tested conditions. Furthermore, the independently recalculated core metrics matched the values stored in the evaluation workbook summary.

The findings provide an AI-assisted estimate of contextual mapping correctness. Mapping coverage and semantic precision represent distinct evaluation dimensions and should not be interpreted as interchangeable measures.

The evaluation does not establish semantic recall and F1 because an exhaustive, independently validated reference of correct ESCO mappings is unavailable. The AI-assisted judgments do not replace independently verified human annotations.

The evaluation was conducted without modifying the operational normalization procedure, mapping decisions, or downstream recommendation outputs.