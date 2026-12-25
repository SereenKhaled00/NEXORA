# NEXORA - AUD-03 Reproduction Guide

## 1. Purpose

This guide documents the verified reproduction procedure
for Salma's NEXORA research components.

All executions must take place in isolated working copies.
Original archives, historical results, source data and
existing execution evidence must remain unchanged.

The website component is outside the scope of this guide.

## 2. Execution Environment

Validated local environment:

- Operating system: Windows
- Python: 3.12.4 (64-bit)
- NumPy: 1.26.4
- Pandas: 2.2.2
- SciPy: 1.13.1
- Scikit-learn: 1.4.2

Create a fresh virtual environment using Python 3.12.4.

Commands:

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe --version
    .\.venv\Scripts\python.exe -m pip install -r requirements_team_research_frozen.txt
    .\.venv\Scripts\python.exe -m pip check

Confirm the exact Python patch version before execution.

The retained environment evidence is located under:

05_LOCAL_RERUN_WORKSPACE/01_Runtime_Environment/

Use the retained frozen requirements file.

All subsequent python commands refer to the interpreter
inside the validated virtual environment.

The original historical execution environments differed
from the current local environment.

## 3. Source Preparation

Use the exact original archives and CSV files.

Verify SHA-256 hashes and file sizes before execution.

Preserve all required relative paths.

Required preparation evidence:

- STEP_9_1_5_SOURCE_HASH_VERIFICATION.csv
- STEP_9_2_3_STAGED_INPUT_VERIFICATION.csv
- STEP_9_2_4_REFERENCE_OUTPUT_VERIFICATION.csv
- STEP_9_2_5_RESEARCH_CODE_INTEGRITY.csv
- STEP_9_4_FINAL_STAGED_INTEGRITY.csv
- STEP_9_7_6_EXACT_SOURCE_VERIFICATION.csv

Do not reconstruct missing historical files or substitute
unverified source data.

The following commands describe future reproduction.
They must not be executed against existing validated
output directories.

## 4. Operational v1.2 Regeneration

Prepare a separate directory named FINAL_MEMBER_PACKAGE.

Use the verified operational v1.2 code and staged inputs,
preserving their relative paths.

Execute from the fresh package root:

    python -B 01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/run_operational_v1_2.py

    python -B 03_TESTS/Submission_Audit/validate_operational_v1_2.py

Expected results:

- Execution exit code: 0
- Direct recommendation pairs: 12,355
- Evaluable pairs: 11,990
- Unknown pairs: 365
- Actionable priorities: 56,805
- Course recommendations: 22,653
- Independent operational QA: 37/37 PASS

The runner writes Task3 and Task5 Operational_v1_2_Outputs
directories.

Compare all 14 outputs against preserved reference files.

Verified local result: 14/14 normalized identical.

## 5. Unit Tests

Execute from the fresh FINAL_MEMBER_PACKAGE root:

    python -B -m unittest discover -s 03_TESTS/Task2_Job_Enrichment/Job_Skills -p test_job_skills_component.py -v

    python -B -m unittest discover -s 03_TESTS/Task3_Resume_Job_Skill_Gap -p test_generic_skill_gap.py -v

    python -B -m unittest discover -s 03_TESTS/Task4_RQ4_Evaluation -p test_rq4_evaluation.py -v

    python -B -m unittest discover -s 03_TESTS/Task5_Course_Recommendations/Task5_Official_Closeout -p test_course_recommendation_component.py -v

Expected results:

- Task2: 8/8 PASS
- Task3: 29/29 PASS
- Task4: 30/30 PASS
- Task5: 20/20 PASS
- Total: 87/87 PASS

## 6. RQ4 Evaluation Framework

Use a fresh copy of the verified RQ4_FRAMEWORK package.

Preserve the original fixtures and historical real-data
diagnostic inputs.

Execute from the copied package root:

    python -B 01_FINAL_CODE/Task4_RQ4_Evaluation/run_rq4_evaluation.py

Expected results:

- Technical oracle: 13/13 PASS
- Expected output agreement: 13/13 PASS
- Technical QA: 18/18 PASS
- Compared outputs: 7/7 normalized identical

Synthetic precision, recall and F1 values validate metric
calculation only, not real-world semantic accuracy.

## 7. Historical Course Explanation Verification

Extract the original archive:

Salma_Task1_Course_Explanation_Evidence.zip

Execute from its extracted evidence directory:

    python -B verify_course_explanations.py

Expected exit code: 0.

Expected historical results:

- Recommendations: 22,669
- Explanations: 22,687
- Two-skill recommendations: 18

This historical Option B verification is separate from
the corrected operational v1.2 results.

## 8. AUD-11 Course Mapping Verification

Extract the original archive into a fresh directory:

Salma_Task2_AUD11_Course_Mapping_Evidence.zip

Preserve the three reference evidence outputs.

Execute:

    python -B verify_aud11.py

Expected strict verification: 19/21 PASS.

Expected exit code: 1.

The two documented strict failures concern five missing
quality scores in the historical Task5 mapping.

Confirm the exact failed checks against the reproducibility
report.

Verify the five missing values separately against the
original approved mapping, historical course catalog and
course_catalog_prepared_VERIFIED_SOURCE.csv.

Expected independent quality-score matches: 5/5.

Approved course-concept mappings: 161.

Do not modify the original mapping or suppress its failures.

## 9. AUD-09 Automated Semantic Diagnostic

Required original archives:

- Salma_AUD09_Automated_Semantic_Diagnostic_PROVISIONAL.zip
- Salma_AUD09_Raw_Phrase_Computational_Evidence.zip

Extract the diagnostic package into a fresh directory.

Execute:

    python -B run_aud09_automated_diagnostic.py PATH_TO_ORIGINAL_SOURCE_ZIP PATH_TO_NEW_OUTPUT_DIRECTORY

Replace placeholders with actual local paths.

Expected results:

- Raw phrases: 200
- Accepted: 24
- Ambiguous: 5
- Unmapped: 171
- Scored: 175
- Abstained: 25
- Automated QA: 37/37 PASS

Nine computational CSV outputs were byte-identical.

The configuration JSON records the documented environment
and floating-point differences.

Independent human semantic evaluation remains outstanding.

## 10. AUD-10 Cross-Component Verification

Extract the original archive:

Salma_AUD10_Cross_Component_Evidence.zip

Execute using the exact verified original input sources:

    python -B verify_aud10_integration.py --layan LAYAN_ARCHIVE --salma SALMA_OPERATIONAL_ARCHIVE --jobs JOB_PROFILES_CSV --concepts CLEAN_SKILLS_CSV --aliases SKILL_ALIAS_LOOKUP_CSV --maymona MAYMONA_ARCHIVE --out NEW_OUTPUT_DIRECTORY

Replace all path placeholders with actual local paths.
Quote paths containing spaces.

Expected results:

- Integration QA: 33/33 PASS
- Selected Layan manifest entries: 33/33 verified
- Accepted job-ESCO links: 878,640
- Historical-only jobs: 7
- Normalized output matches: 4/4

This procedure recounts archived diagnostic evidence and
verifies cross-component consistency.

It does not reproduce the complete historical job-skill
extraction process or human semantic validation.

## 11. Error Propagation Sensitivity Analysis

Prepare a fresh input directory containing the seven exact
original sources listed in the source verification manifest.

Preserve their expected filenames.

Extract the original archive:

Salma_Error_Propagation_Evidence.zip

Preserve the original runner.

The initial local execution encountered a ZIP manifest
path-separator incompatibility.

The verified compatibility wrapper is retained at:

05_LOCAL_RERUN_WORKSPACE/04_Generated_Outputs/STEP_9_7_6_ERROR_PROPAGATION/compatibility_runner.py

Execute using the retained wrapper, original runner,
verified inputs and a fresh output directory:

    python -B compatibility_runner.py PATH_TO_ORIGINAL_RUNNER --inputs VERIFIED_INPUT_DIRECTORY --output NEW_OUTPUT_DIRECTORY

The wrapper applies a single in-memory replacement of the
ZIP manifest member-reading expression.

The original runner and computational logic remain intact.

All original SHA-256 assertions remain active.

Expected results:

- Exit code: 0
- Normalized ZIP paths: 23
- QA: 53/53 PASS
- Generated outputs: 27
- Normalized output matches: 27/27

Retain the initial failed execution log separately.

The sensitivity analysis must not modify official
operational results.

## 12. Output Comparison Procedure

Calculate raw SHA-256 hashes for reference and regenerated
outputs.

When raw hashes differ, compare the original bytes after
CRLF-to-LF normalization in memory.

Do not rewrite either file.

Record:

- Raw SHA-256
- Normalized SHA-256
- Byte-identical status
- Line-ending-only status
- Other content differences
- Explanation of remaining differences

The AUD-09 numerical tolerance was applied only to the
LSA explained-variance configuration value:

- Relative tolerance: 1e-14
- Absolute tolerance: 1e-15

No general numerical tolerance was used to conceal
differences in computational CSV outputs.

## 13. Verified Reproduction Outcome

- Compared outputs: 65
- Byte-identical: 15
- Line-ending-only differences: 49
- Normalized identical: 64
- Explained configuration differences: 1
- Unresolved content differences: 0

Final comparison status:

PASS WITH DOCUMENTED LIMITATIONS

The two historical AUD-11 strict failures remain recorded.

The historical course explanation verification is separate
from the 65-output comparison total.

## 14. Data Protection

Research datasets and evaluation evidence are intended
for authorized academic team members.

Do not publish resume identifiers, individual evaluation
records or underlying personal data publicly.

## 15. Scope of Approval

Computational reproducibility and technical consistency
are supported within the verified component scope.

Independent real-world semantic accuracy is not established.

Supervisor acceptance of provisional automated diagnostics
and final team integration approval remain separate.

This guide documents the verified local procedure.
It does not independently establish portability to
another machine.

