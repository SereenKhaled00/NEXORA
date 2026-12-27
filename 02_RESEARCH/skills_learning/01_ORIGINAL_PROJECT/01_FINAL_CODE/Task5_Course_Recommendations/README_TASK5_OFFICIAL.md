# NEXORA GP2 — Official Task 5: Course Recommendations Closeout

## Where the new code lives

The course component was previously packaged under `Task4_Course_Recommendations` **before** the team's seven-task numbering was clarified. Under Sereen's **official seven-task plan, this is Task 5**. The folder has now been renamed to `Task5_Course_Recommendations`. Notebook 09 paths and the inventories must be updated together for a reproducible run.

The original `09_Course_Recommendations.ipynb` and its seven result tables are **preserved**. Added independently:

- `course_recommendation_component.py` — independent `recommend_courses_for_missing_skills` interface accepting arbitrary `resume_id + conceptUri` pairs and optional `skill_priority_rank`, using source-approved course mappings only.
- `run_task5_closeout.py` — validates source snapshots and already-generated legacy results, and performs a controlled-sample end-to-end test without rewriting the original outputs.
- `02_Task5_Course_Recommendations_Validation.ipynb` — demonstration, sample evaluation and QA inspection.
- `03_TESTS/.../Task5_Official_Closeout/test_course_recommendation_component.py` — 20 independent unit/behavior tests (including fixed expected course IDs/order).
- `02_FINAL_DATA/.../Sample_Inputs` and `Expected_Outputs` — fixed, repeatable test inputs and expected result snapshots.
- `03_TESTS/.../Task5_Official_Closeout/task5_closeout_validation_report.csv` — 20 data and behavior checks.
- `04_EXPERIMENTS/.../Task5_Official_Closeout/` — sample actual results, excluded-suggestion audit, closure summary.
- `02_FINAL_DATA/.../Manifests/task5_closeout_manifest.csv` — SHA-256 of added files, separate from legacy manifests.

## Reproduce

Use Python with `pandas`, `numpy`, `nbformat` and Jupyter for the notebooks. From any working directory:

```bash
python FINAL_MEMBER_PACKAGE/01_FINAL_CODE/Task5_Course_Recommendations/run_task5_closeout.py
python FINAL_MEMBER_PACKAGE/03_TESTS/Task5_Course_Recommendations/Task5_Official_Closeout/test_course_recommendation_component.py
```

To reproduce the original production snapshot, run `09_Course_Recommendations.ipynb` from its containing folder in `01_FINAL_CODE/Task5_Course_Recommendations`. The new sample notebook has no dependency on first running Notebook 09 as long as the saved frozen files are present.

**Expected:** original saved production snapshot 22,759 final unique resume-course recommendations; final legacy QA 16/16 PASS; new controlled sample 15 course recommendations from five synthetic resume IDs; new closeout QA 20/20 PASS and unit tests 20/20 PASS. These are *separate* validation scopes; do not add them together or claim semantic accuracy.

## Method and evidence handling

- Source mapping snapshot: `esco_course_mapping_approved.csv`, 161 approved course–ESCO URI mapping records, 159 distinct courses, 99 distinct ESCO URIs.
- A confirmed mapping requires `approved_for_recommendations=True`, `match_status=matched`, `human_review_status=approved`, a syntactically valid ESCO skill URI, and a nonempty course identifier and HTTPS URL. The approval and review fields are **metadata in the source**; no independent expert ground truth has been verified by this component.
- Unapproved/mismatched/synthetic suggestion rows are excluded from recommendations and recorded in an audit. The suggestion row in the sample is deliberately fabricated for **testing the rejection rule only**, and must not be presented as a real Coursera item.
- Five source-approved course rows have missing `course_data_quality_score`. These are filled strictly from the separately frozen five-row historical score snapshot using **both course_id and course_url**. The original mapping is unchanged. This restores previous outputs but is **not independent quality validation of the actual courses**.
- An absent/invalid skill URI becomes `UnknownSkillEvidence` — not a proven skill deficit. A syntactically valid ESCO URI with no source-approved course becomes `NoConfirmedCourse`. This test does not independently validate ESCO URI *membership* in ESCO Core; input conformance depends on upstream Task 1/3.
- Independent sample ranking is deterministic: skill priority rank ascending; within a skill, mapping method priority (preferred > alternative > hidden > other), matching score descending, course quality score descending, course ID ascending; select up to 5 covered skills, up to 3 courses per skill, and a maximum of 10 unique courses per resume, prioritizing first-course coverage. This is the **sample-ready generic interface**, not a bit-for-bit reimplementation of the frozen Notebook 09 aggregation logic.
- The 22,759 production outputs remain from the earlier legacy Skill-Based Top-20 path. Nothing here ranks V2 Top-5 jobs or modifies their scores, and the new 15-course sample is **not** a new real-world evaluation population.
- No independent human-reviewed semantic ground truth is available. No production semantic Precision/Recall/F1 or course-benefit claim is established by the technical QA tests.

## Scientific and engineering limitations

Course relevance is inferred from ESCO URI mappings, which can be semantically wrong even when they are tagged approved; `ambiguous_alias_candidate` mappings remain in the approved file and require a caveat. No course content has been independently inspected; raw course-catalog score provenance is incomplete for the five recovered quality values; unknown skill evidence and no-course coverage require honest UI statuses. The new generic interface is deliberately separate from Notebook 09, so the frozen outputs and original report remain unchanged.

After any local rerun/save that modifies file bytes, regenerate the **add-on manifest** by executing `refresh_task5_closeout_manifest.py` in the same code folder. This updates only add-on hashes. The original Task 4 (official Task 5) manifests must still be refreshed using the legacy package tool after rerunning Notebook 09.
