# NEXORA GP2 — RQ4 Automated Evaluation Update (Operational Option B)

**Policy:** Team-approved Option B uses exactly 32,099 native candidate–ESCO skill links; 411 historical additions remain `excluded_unverified`.  
**Scope:** Salma's Task 3/Task 4 component checks on Layan's *corrected operational* Top-5. These are not human-labeled semantic evaluations or an End-to-End Integration signoff.

## Unchanged independent synthetic evaluation

- Original fixed synthetic Skill-Gap oracle: **13/13 PASS**.
- Original automated RQ4 technical checks: **18/18 PASS**.
- Original controlled synthetic confusion case: **TP=3, FP=1, FN=1, TN=3**.
- Synthetic-demo Precision, Recall, F1 are each **0.75**. These values **do not measure** semantic extraction accuracy on actual resume data and are carried forward as previously verified experimental evidence; no new synthetic truth was invented.
- Task 4 unit tests re-run after operational update: **30/30 PASS**.

## New operational real-data consistency evidence

- **12,355** original recommendation pairs, including **12,000** evaluable and **355** unknown-job-evidence cases. Unknown scores/coverage are `null`, **not zero**.
- New independent URI-set oracle checked all 12,000 evaluable pairs without calling the production Skill-Gap scorer; scores, F1, coverage, Jaccard, per-skill statuses, and non-evidenced partitions matched.
- **41** operational pairs contain a job requirement that is one of the 411 excluded candidate observations; these are separately labeled `requires_verification`, not treated as a known candidate skill or actionable course priority.
- **17** operational recommendation pairs (7 distinct jobs) have job-skill counts differing from Task 2's *accepted-only* ESCO profiles; source model ranks/scores are unchanged, and Task 3 uses official Task 2 accepted job skill URIs.
- Independent end-to-end output consistency validator: **31/31 PASS**. Four task unit suites: **87/87 PASS**. Deterministic downstream rerun: **14/14 files byte-identical**.

## Error / uncertainty categories

- **evaluated_observed_partial_pairs**: 12,000
- **unknown_job_skill_evidence_pairs**: 355
- **pairs_with_excluded_unverified_requirement**: 41
- **source_job_count_discrepancy_pairs**: 17
- **actionable_not_evidenced_pair_skill_records**: 72,385
- **matched_pair_skill_records**: 17,493
- **requires_verification_pair_skill_records**: 41

These are **technical categories**, not externally labeled false positives or false negatives. TP/FP/FN cannot be legitimately measured on real-world semantic skill presence without independent labels.

## Explicit limits

1. ESCO URI overlap does not establish that extracted skills semantically match a person's actual abilities.
2. `not_evidenced` means no accepted observed resume evidence; it does not prove inability or a confirmed missing competency.
3. Approved ESCO–Course mapping metadata are not independently verified course-quality or instructional relevance ground truth.
4. Operational V2 ranking relevance was not evaluated here; Layan's model was left unchanged.
5. Old RQ4 human-annotation templates remain unfilled. This report does not assert new human annotation, semantic Precision/Recall/F1, or independently established Real-World Accuracy.
6. Formal team End-to-End Integration remains outside Salma's Task 1–5 component validation.
