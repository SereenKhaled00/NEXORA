# Task 3 Generic Skill-Gap — Evaluation scope

The attached technical evaluation tests the correctness and determinism of URI-set calculations and validates real-source integrity for the frozen Task 3 inputs. It includes manually specified outcomes for synthetic URI-set examples and cross-checks with prior saved legacy overlap figures for 10 selected pairs.

**No new annotation ground truth was produced.** No independent reviewer evaluated resume/job semantic relevance. Accordingly no scientific semantic Precision, Recall or F1 are asserted or estimated, and automated unit-test success is not described as human-validated performance. RQ4 evaluation design and independent annotation requirements are **Task 4**, not part of this Task 3 delivery.

The data-derived `observed_partial` status is essential: failure to see a resume skill does not show that the candidate lacks it. `Not-Evidenced` skills indicate only lack of evidence among supplied accepted ESCO skill URIs. Unknown-side evidence yields undefined overlap metrics.

General digital competence rows (`skillType = 'digital competence area'`) are excluded from job ESCO skills; this is an explicit deterministic filter and the 84 exclusions are recorded in the input snapshot audit. The raw upstream files are unchanged.
