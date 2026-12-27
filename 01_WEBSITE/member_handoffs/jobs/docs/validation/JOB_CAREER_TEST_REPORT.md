# NEXORA Job and Career Component Test Report

## Scope

Independent local component validation using the
corrected operational v1.2 reference snapshot.

This report summarizes actual recorded test executions
and a new stored-demo record-level comparison.

It does not claim completed integrated PDF processing
or shared application acceptance.

## Recorded Test Executions

| Log | Tests reported OK | Seconds |
|---|---:|---:|
| job_details_full_regression_validation.txt | 60 | 3128.561 |
| career_presentation_validation.txt | 5 | 0.304 |
| jobs_routes_validation.txt | 13 | 29.550 |
| job_presentation_validation.txt | 6 | 1.402 |
| job_display_integration_validation.txt | 17 | 25.830 |
| responsive_preview_validation.txt | 17 | 37.216 |

The distinct successful test count is 88 across separate
executions. Repeated and inherited tests are not counted
again.

The 60-test backend suite reported OK but required manual
process termination afterward. A normal exit code was not
established for that execution.

## Final Component Validation

- Structural and reference validation: 45/45 PASS.
- Reference integrity: 199/199 files.
- Python syntax: 23 files.
- Required component files: 22/22.
- Final validation exit code: 0.

The 45 checks are separate from the 88 distinct tests.

## Record-Level Demo Validation

The current stored demo was compared with its verified
reference records across all original output fields.

- Direct recommendation records: 5.
- Skill evidence records: 5.
- Career opportunity records: 5.
- Direct and career status records: verified.
- Score explanations: verified.
- Direct-career overlap: zero.
- Repeated demo results: identical.

## Measured Local Demo Performance

Initial runtime initialization and stored-demo retrieval:
30.553 seconds.

Repeated retrieval with the same runtime:
0.014 seconds.

These are local measurements, not integrated website
latency or external PDF processing measurements.

No research ranking rerun was performed.

## External Profile Evidence

- backend_integration_validation.txt: test_external_matches_reference (test_career_service.TestCareerService.test_external_matches_reference) ... ok
- backend_integration_validation.txt: test_external_no_current_job (test_career_service.TestCareerService.test_external_no_current_job) ... ok
- backend_integration_validation.txt: test_external_without_direct_pairs (test_career_service.TestCareerService.test_external_without_direct_pairs) ... ok
- backend_integration_validation.txt: test_external_empty_direct (test_job_career_integration.TestJobCareerIntegration.test_external_empty_direct) ... ok
- backend_integration_validation.txt: test_external_ranked_once (test_job_career_integration.TestJobCareerIntegration.test_external_ranked_once) ... ok
- backend_integration_validation.txt: test_ineligible_external (test_job_career_integration.TestJobCareerIntegration.test_ineligible_external) ... ok
- backend_integration_validation.txt: test_external_matches_demo (test_recommendation_service.TestRecommendationService.test_external_matches_demo) ... ok
- backend_integration_validation.txt: test_invalid_external_skill_list (test_recommendation_service.TestRecommendationService.test_invalid_external_skill_list) ... ok
- backend_integration_validation.txt: test_new_external_identifier (test_runtime.TestRuntimeIntegration.test_new_external_identifier) ... ok
- career_service_validation.txt: test_external_matches_reference (test_career_service.TestCareerService.test_external_matches_reference) ... ok
- career_service_validation.txt: test_external_no_current_job (test_career_service.TestCareerService.test_external_no_current_job) ... ok
- career_service_validation.txt: test_external_without_direct_pairs (test_career_service.TestCareerService.test_external_without_direct_pairs) ... ok
- job_details_full_regression_validation.txt: test_external_matches_reference (test_career_service.TestCareerService.test_external_matches_reference) ... ok
- job_details_full_regression_validation.txt: test_external_no_current_job (test_career_service.TestCareerService.test_external_no_current_job) ... ok
- job_details_full_regression_validation.txt: test_external_without_direct_pairs (test_career_service.TestCareerService.test_external_without_direct_pairs) ... ok
- job_details_full_regression_validation.txt: test_external_empty_direct (test_job_career_integration.TestJobCareerIntegration.test_external_empty_direct) ... ok
- job_details_full_regression_validation.txt: test_external_ranked_once (test_job_career_integration.TestJobCareerIntegration.test_external_ranked_once) ... ok
- job_details_full_regression_validation.txt: test_ineligible_external (test_job_career_integration.TestJobCareerIntegration.test_ineligible_external) ... ok
- job_details_full_regression_validation.txt: test_external_matches_demo (test_recommendation_service.TestRecommendationService.test_external_matches_demo) ... ok
- job_details_full_regression_validation.txt: test_invalid_external_skill_list (test_recommendation_service.TestRecommendationService.test_invalid_external_skill_list) ... ok
- job_details_full_regression_validation.txt: test_new_external_identifier (test_runtime.TestRuntimeIntegration.test_new_external_identifier) ... ok
- job_details_full_regression_validation.txt: test_02_external_score_breakdowns (test_score_service.TestScoreService.test_02_external_score_breakdowns) ... ok
- recommendation_service_validation.txt: test_external_matches_demo (test_recommendation_service.TestRecommendationService.test_external_matches_demo) ... ok
- recommendation_service_validation.txt: test_invalid_external_skill_list (test_recommendation_service.TestRecommendationService.test_invalid_external_skill_list) ... ok
- runtime_validation.txt: test_new_external_identifier (test_runtime.TestRuntimeIntegration.test_new_external_identifier) ... ok
- score_output_validation.txt: test_02_external_score_breakdowns (test_score_service.TestScoreService.test_02_external_score_breakdowns) ... ok
- score_service_integration_validation.txt: test_external_matches_reference (test_career_service.TestCareerService.test_external_matches_reference) ... ok
- score_service_integration_validation.txt: test_external_no_current_job (test_career_service.TestCareerService.test_external_no_current_job) ... ok
- score_service_integration_validation.txt: test_external_without_direct_pairs (test_career_service.TestCareerService.test_external_without_direct_pairs) ... ok
- score_service_integration_validation.txt: test_external_empty_direct (test_job_career_integration.TestJobCareerIntegration.test_external_empty_direct) ... ok
- score_service_integration_validation.txt: test_external_ranked_once (test_job_career_integration.TestJobCareerIntegration.test_external_ranked_once) ... ok
- score_service_integration_validation.txt: test_ineligible_external (test_job_career_integration.TestJobCareerIntegration.test_ineligible_external) ... ok
- score_service_integration_validation.txt: test_external_matches_demo (test_recommendation_service.TestRecommendationService.test_external_matches_demo) ... ok
- score_service_integration_validation.txt: test_invalid_external_skill_list (test_recommendation_service.TestRecommendationService.test_invalid_external_skill_list) ... ok
- score_service_integration_validation.txt: test_new_external_identifier (test_runtime.TestRuntimeIntegration.test_new_external_identifier) ... ok

Recorded external-profile tests, where available,
must not be interpreted as proof of the complete
uploaded-PDF journey.

The actual PDF processing and downstream integration
remain shared acceptance tasks.

## Limitations

- Shared session security requires integration testing.
- Actual downstream Skill-Gap navigation remains pending.
- Shared layout requires visual acceptance after merging.
- Actual external PDF processing requires upstream integration.
- Local demo results must never substitute for external results.

## Evidence

The separate private demo example contains actual
record-level identifiers and scores.

Review test logs for sensitive content before committing
them to the shared repository.

Final independent component validation: PASS.
