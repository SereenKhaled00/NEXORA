# RQ4 – Optional Future Independent Annotation Protocol

**Current status:** NO INDEPENDENT HUMAN REVIEW IS INCLUDED IN THIS DELIVERY.

A future independent reviewer would be provided resume PDFs and job evidence and a **blind** annotation sheet (without model predictions). They would judge whether each job-required ESCO skill is *supported by evidence in the candidate's resume*, not whether they assume the candidate lacks it. Label **yes** for evidenced, **no** for not evidenced by available documents; mark `ambiguous`, `unreadable`, or `unknown` and provide notes when the evidence is insufficient. Each completed `reviewed` row must have `reviewer_role=independent` and a nonempty `reviewer_id`.

- The model developer must not write reviewer labels or treat saved model predictions as reference truth.
- `review_status` is initially `unreviewed`; all `gt_evidenced_by_resume` values are blank.
- Re-review and adjudication procedures and independent evidence references are required before any scientific P/R/F1 claims.
- Unknown, ambiguous, unreadable, unreviewed rows are **excluded** from binary denominators, with counts reported separately.
- Precision, Recall and F1 are computed at the **individual required-skill observation level** after independent judgments exist; they do not measure full job matching, ranking quality or latent candidate proficiency.
- No independent reviewers or ground truth are currently available; for this release, report real P/R/F1 as **Not Established**.
