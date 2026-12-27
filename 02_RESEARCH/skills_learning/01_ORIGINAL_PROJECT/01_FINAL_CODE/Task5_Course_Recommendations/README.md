# Task 4 — ESCO-Based Course Recommendations (NEXORA GP2)

## Purpose and scope

This is **Notebook 09**, an explainable ESCO URI-based course recommendation component. It joins prioritized missing skills from the **legacy Skill-Based Top-20 resume-job path** with the separately approved ESCO–course mapping. It does **not** change or claim to evaluate the frozen Recommendation V2 Top-5 ranking. Using Top-5 V2 resume-job pairs in the final integrated product is a separate integration task.

## How to run

1. Extract the included `FINAL_MEMBER_PACKAGE` folder so the `01_FINAL_CODE`, `02_FINAL_DATA`, `03_TESTS`, and `04_EXPERIMENTS` folders share the same root.
2. In VS Code or Jupyter, open `01_FINAL_CODE/Task5_Course_Recommendations/09_Course_Recommendations.ipynb` and **use its containing directory as the working directory**.
3. Select a Python kernel with `pandas`, `numpy`, and `ipykernel` installed. Run **Restart Kernel and Run All Cells**.
4. Confirm the final message `Notebook 09 ESCO-Based Missing-Skill Course Recommendation completed successfully.` and all **16/16** rows of `final_course_recommendation_validation_report.csv` are `PASS`.
5. When run on a new machine, regenerating CSVs can alter serialized bytes and SHA-256 hashes even when the table values are equal. After confirming QA, run `python 03_TESTS/Task5_Course_Recommendations/check_package.py --refresh` **from the `FINAL_MEMBER_PACKAGE` root** to update output-only manifests, then run `python 03_TESTS/Task5_Course_Recommendations/check_package.py` to verify integrity. Never refresh input hashes automatically.

## Input snapshots

- `02_FINAL_DATA/Task5_Course_Recommendations/Input_References/resume_missing_skill_priorities.csv`: 90,909 prioritized missing ESCO skill records; **copied unchanged** from Task 3's saved `Final_Outputs` snapshot.
- `.../Input_References/esco_course_mapping_approved.csv`: 161 rows covering 159 distinct course IDs; the approved ESCO–course mapping snapshot. File stored unchanged from the supplied source. The `approved_for_recommendations` and reviewer fields are **source metadata** and do not establish independent expert review.
- `.../Input_References/frozen_course_quality_score_snapshot.csv`: a 5-row **historical score restoration** for missing `course_data_quality_score` values, keyed strictly by `course_id + course_url`. The five values were extracted from the original uploaded Task 4 output `resume_course_recommendations.csv` and checked for ID/URL agreement. They are not invented default values, **but neither is this independent verification against the raw course catalog**. The reconciliation audit is in `04_EXPERIMENTS`.

## Outputs

Under `02_FINAL_DATA/Task5_Course_Recommendations/Final_Outputs/`:

- `resume_skill_course_recommendations.csv`: skill-level course explanation records, **22,768** rows.
- `resume_course_recommendations.csv`: ranked final unique resume-course recommendation pairs, **22,759** rows (maximum 10 per resume).
- `resume_course_recommendation_summary.csv`: **2,433** resume summaries.
- `resume_course_coverage.csv`: **2,433** resume coverage summaries.
- `missing_skills_without_confirmed_courses.csv`: **59,714** missing-skill records not covered by confirmed course mappings.
- `resumes_without_course_recommendations.csv`: **10** resumes without final course recommendations.
- `selected_skills_not_in_final_course_list.csv`: **0** rows (header retained).

## Quality assurance and reproducibility

Under `03_TESTS/Task5_Course_Recommendations/`: pre-integration quality summary, mapping-consolidation summary, coverage summary, recommendation-output summary, 16-check final validation report, saved-output manifest, and `check_package.py`.

Under `04_EXPERIMENTS/Task5_Course_Recommendations/`: 5-score source reconciliation audit and a reproduction comparison covering **12 original data/reports** (all identical when read as CSV), plus the path/size manifest whose metadata changed as expected.

Actual end-to-end execution on packaged inputs succeeded in the current validation environment and reproduced 12/12 saved CSV content tables; 16/16 final validation checks passed. Final execution on the recipient computer should still be completed before submitting the entire combined member package.

## Scientific limitations

- ESCO URI equality and approved mapping metadata do not independently establish semantic course relevance, course content quality, successful learning, or benefits for actual learners.
- Five course-quality metadata values were restored from earlier frozen recommendation outputs. They are traceable historical values but **not independently reconstructed from raw source catalog metadata**.
- No independent human ground-truth review or real-world recommendation relevance evaluation is included in this component.
- Not all missing skills have approved course mappings, and the recommendation limits may omit some covered skills.
- The outputs are from the legacy **Skill-Based Top-20** path, not the main frozen **V2 Top-5** integration. Do not present them as V2 outcomes.

## Freeze notes

The original supplied Notebook, original ESCO–course mapping CSV, and Task 3 skills snapshot were not modified at source. This deliverable only patches portable paths, records historical score-restoration provenance, and saves reproduced outputs. Once the combined package is frozen for thesis submission, update manifests after any intentional changes and repeat QA. Chapters 3/4 and final integration are tracked separately.
