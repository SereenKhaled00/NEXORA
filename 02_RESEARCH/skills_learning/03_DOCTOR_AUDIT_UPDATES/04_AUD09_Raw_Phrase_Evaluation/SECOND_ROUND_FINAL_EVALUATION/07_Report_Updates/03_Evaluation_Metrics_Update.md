# AUD-09 — Evaluation Metrics Update

**Target section:** 3.11 — Evaluation Metrics

**Placement:** After the existing RQ3 evaluation metrics paragraph and before RQ4.

**Update type:** Supplementary addition. Retain all existing computational evaluation metrics.

---

## Supplementary Semantic Evaluation Metrics

The supplementary contextual evaluation reports AI-assisted semantic precision, ambiguous candidate support, mapping coverage, skill validity distributions, unmapped error categories, and inter-version agreement.

AI-assisted semantic precision is calculated as the proportion of accepted mappings with determinate judgments that are considered contextually correct. Uncertain judgments are reported separately. When uncertain accepted mappings occur, lower and upper precision bounds are calculated by treating all uncertain judgments as incorrect and correct, respectively.

Ambiguous candidate support is measured as the proportion of ambiguous expressions for which at least one proposed ESCO candidate is considered contextually supported. This metric does not establish unique mapping correctness.

Accepted mapping coverage is calculated by dividing the number of accepted mappings by the total number of sampled raw phrase occurrences. Any-candidate coverage includes both accepted and ambiguous mappings.

Skill validity distributions are calculated across the entire raw-phrase sample, whereas unmapped error-category percentages use the number of unmapped occurrences as their denominator.

Inter-version agreement is measured through exact agreement between evaluation versions on the designated assessment fields. It is not interpreted as independent human inter-annotator reliability.

These metrics distinguish mapping availability from estimated semantic correctness. Because the evaluation relies on AI-assisted judgments rather than independently verified human reference annotations, the resulting precision estimate does not establish independently validated semantic accuracy. Semantic recall and F1 are not reported because an exhaustive, independently validated reference of correct ESCO mappings is unavailable.