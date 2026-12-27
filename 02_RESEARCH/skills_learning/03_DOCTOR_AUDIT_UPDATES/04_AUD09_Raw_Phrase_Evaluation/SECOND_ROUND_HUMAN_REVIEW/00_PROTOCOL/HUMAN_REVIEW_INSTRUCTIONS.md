# AUD-09 human review instructions

This is a new raw-phrase occurrence sample, independent of mapping success. Do not replace or remove sampled records.

Use your own copy of human_review_A_template.csv or human_review_B_template.csv. Review the 200 rows against the raw phrase and source_line, and the ESCO definitions/descriptions in candidate_reference_details.csv. Do not consult the other reviewer's decisions before completing your own. The mapping output is intentionally shown for semantic verification; this is not a blinded independent skill extraction experiment.

- reviewer_id: your initials/identifier.
- phrase_is_skill: YES / NO / UNCERTAIN. Assess whether the phrase in context expresses a skill or relevant knowledge, not merely whether it occurs in ESCO.
- accepted_mapping_correct: YES / NO / UNCERTAIN for Accepted rows only; NA otherwise. YES means the unique predicted ESCO concept is semantically appropriate in context, including the intended sense and granularity. NO includes an inappropriate concept or a non-skill phrase; use UNCERTAIN when evidence is insufficient.
- ambiguous_candidate_supported: YES / NO / UNCERTAIN for Ambiguous rows only; NA otherwise. YES if at least one candidate is semantically supported, list its URI in supported_candidate_uri (semicolon-separated if multiple). Do not treat ambiguity as a unique accepted match.
- unmapped_reason: for Unmapped rows only: NON_SKILL / VALID_SKILL_NO_EXACT_ALIAS / FRAGMENT_OR_NOISE / UNCERTAIN / OTHER; NA otherwise. Lack of exact alias is not proof that ESCO has no corresponding concept.
- notes: explain decisions, especially uncertain cases, wrong sense/granularity, and non-skill fragments.

After independent review, reconcile disagreements and record the final decisions in adjudicated_review_template.csv (save as adjudicated_review_completed.csv). Preserve reviewer files. Report the actual reviewer identities, dates, disagreement handling, and counts; never report AI assessment as human annotation.

Accepted mapping coverage = 24/200 = 12.00%; any-candidate coverage = 29/200 = 14.50%. Semantic precision for accepted mappings requires human adjudication: report correct / 24 when all 24 have a definitive decision; if unresolved decisions remain, report correct / (correct + incorrect), the reviewed denominator, unresolved count, and bounds correct/24 to (correct+uncertain)/24. Ambiguous candidate support is separate (denominator 5). No semantic precision is available before review. Analyze unmapped reasons after review. Do not interpret coverage as accuracy or replace the earlier 92.72% result.

Files contain project resume-derived text. Keep within the authorized team.
