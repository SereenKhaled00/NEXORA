# Technical Validation Limitations — Official Task 2

1. A valid ESCO concept URI does **not** prove that the upstream job description semantically requires that skill. No independent human reviewer assessed the job-to-skill associations.
2. LinkedIn-derived relationship labels and matched aliases inherit upstream extraction errors. The filename suffix `CONFIRMED` is an upstream label, not a newly established semantic ground truth.
3. Exactly 84 records for three valid ESCO URIs were coded in the source as `digital competence area` with `reuseLevel=not specified`; ESCO Core metadata has blank `skillType`/`reuseLevel` for those three concepts. This release conservatively excludes these *generic* rows from accepted detailed skills and preserves an audit file. They are not invalid URIs.
4. Jobs with no accepted relationship evidence are `unknown` and are **not** proven to have zero required skills.
5. The snapshot does not establish current vacancy availability or freshness. The pipeline never modifies Recommendation V2 scores, the Top-5 ordering, or the old Top-20 metadata enrichment.
6. QA tests verify technical behavior and reference consistency, not semantic Precision, Recall or F1. The fixed synthetic expected outputs validate logic, not real-world predictive accuracy.
