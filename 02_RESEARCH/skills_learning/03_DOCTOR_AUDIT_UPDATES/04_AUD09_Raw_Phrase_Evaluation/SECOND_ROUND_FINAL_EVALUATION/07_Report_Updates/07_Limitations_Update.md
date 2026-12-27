# AUD-09 — Limitations Update

**Target section:** 5.2 — Limitations

**Update type:** Supplementary addition.

---

## Limitations of Contextual Semantic Evaluation

The contextual semantic evaluation relies on AI-assisted judgments guided by a predefined evaluation rubric, resume context, and ESCO concept descriptions. Although the evaluation incorporates documented adjudication and consistency checks, these procedures do not eliminate potential model-related bias, contextual misinterpretation, or subjective differences in semantic judgments.

The evaluation covers 200 raw skill-phrase occurrences, including 24 accepted mappings and five ambiguous mappings. The relatively small number of accepted and ambiguous cases limits the generalizability of the corresponding semantic precision and candidate support estimates.

The reported precision bounds account for unresolved accepted mapping judgments rather than statistical sampling uncertainty. Consequently, identical lower and upper bounds do not imply the absence of uncertainty in the semantic precision estimate.

Agreement between evaluation versions reflects consistency across assessment decisions rather than independent human inter-annotator reliability. Independent human validation is required to establish stronger evidence of contextual semantic correctness.

The classification of unmapped expressions as valid skills without an appropriate exact-alias mapping does not establish their absence from the complete ESCO taxonomy. An exhaustive, independently validated reference of correct mappings is unavailable; therefore, semantic recall and F1 are not reported.

Structural validation, source traceability, and metric consistency checks establish technical integrity within the tested conditions but do not independently verify semantic judgments.

These limitations should be considered when interpreting the evaluation findings and their applicability to broader resume populations, occupational domains, and skill expressions.