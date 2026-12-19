# NEXORA | Job recommendations and career exploration

**Independent component validation · 19 December 2026**

Sereen evaluated Layan's website component in a separate Windows integration environment. All 88 distinct tests passed across ten runs. The shared website at Git revision `da12e1c` also passed its separate 186-test suite. These results support proceeding to Flask integration. They do not establish acceptance of the complete website.

## Scope and evidence

This report summarizes the Windows command output recorded during the validation session. The first three runs are documented in the session transcript. The supplied console export covers runs 4–10. The counts were cross-checked against the test methods in all 13 component test files. No personal resume records, private data files or local directory paths are included.

- Component archive: `NEXORA_LAYAN_FINAL_HANDOFF(1).zip`
- Verified archive SHA-256: `23a264fc70a7d8e648408d280c88c6da303558fa24da4c9d0b13a779e0871c14`
- Component reference data: corrected operational v1.2 included in the handoff.
- Platform baseline: `da12e1c` identifies the website revision used for separate platform checks. The component ran outside the repository.
- Environment: Windows, Python 3.12.4, Flask 3.1.3, NumPy 1.26.4, pandas 2.2.2, SciPy 1.13.1 and scikit-learn 1.4.2.

## Dependency compatibility

| Dependency | Handoff research lock | Tested integration environment |
|---|---|---|
| joblib | 1.4.2 | 1.6.0 |
| threadpoolctl | 2.2.0 | 3.8.0 |

The integration environment used the platform development requirements plus the resume component dependencies. Package checks and imports passed. Both version differences were present during all ten component runs. No downgrade was needed for these cases. Keep the original research lock for reproducibility. Final shared dependency approval remains open.

## Component test results

| Run | unittest discovery pattern | Executed | Newly counted | Seconds |
|---|---|---:|---:|---:|
| 1 | `test_ranking_adapter.py` | 5 | 5 | 19.930 |
| 2 | `test_job_career_integration.py` | 5 | 5 | 34.031 |
| 3 | `test_*presentation.py` | 11 | 11 | 1.695 |
| 4 | `test_jobs_routes.py` | 13 | 13 | 17.651 |
| 5 | `test_score*.py` | 11 | 11 | 27.502 |
| 6 | `test_job_details*.py` | 16 | 16 | 49.292 |
| 7 | `test_recommendation_service.py` | 7 | 7 | 24.543 |
| 8 | `test_career_service.py` | 9 | 9 | 53.114 |
| 9 | `test_runtime.py` | 7 | 7 | 25.415 |
| 10 | `test_job_display_integration.py` | 17 | 4 | 16.605 |
| **Total** | **All runs reported OK** | **101** | **88** | |

Run 10 repeated the 13 inherited route tests from run 4. Its four additional tests covered source metadata, unavailable skill evidence, escaping and empty values, and recorded reasons for zero recommendations.

## Reference checks

| Measure | Observed |
|---|---:|
| Resume profiles checked | 2,481 |
| Direct recommendations checked | 12,355 |
| Profiles receiving direct recommendations | 2,472 |
| Career opportunities checked | 2,105 |
| Profiles receiving career opportunities | 421 |
| Unavailable skill coverage cases preserved | 365 |
| Zero-recommendation cases checked by presentation tests | 4 |
| Job metadata rows examined per field | 123,842 |
| Maximum absolute score explanation difference | 0.0 |

The score explanation test compared all 12,355 stored recommendation scores. The job details checks preserved ranks, scores, original descriptions and skill evidence. They also verified accepted ONET mappings, career eligibility rules, absence of invented career scores, unique job pairs and separation of direct and exploratory results. These checks do not constitute a fresh ranking run for every profile.

## Reproducing the checks

1. Use an isolated environment with the tested versions. Verify the archive digest before extracting the component and its private references outside Git.
2. In the handoff's `01_WEBSITE_COMPONENT` directory, make `reference/corrected_source` resolve to the handoff's `04_REFERENCE_DATA_PRIVATE/reference/corrected_source`.
3. Use the integration interpreter and run the following Windows CMD command once per pattern in the table, replacing PATTERN with the exact pattern. Retain separate logs outside Git and check that each command returns normally with OK.

```cmd
"%USERPROFILE%\NEXORA_INTEGRATION_VENV\Scripts\python.exe" -B -m unittest discover -s tests -p "PATTERN" -v
```

## Remaining integration work

- Connect the component to the shared application, server-side sessions, profile revisions and navigation. Verify session isolation and stale-result rejection through the actual routes.
- Validate Maymona's resume component with its complete approved references and verify the external PDF-to-recommendations flow.
- Confirm Salma's Skill Gap and Learning interfaces and validate selected-job evidence through the complete workflow. A passing route link test does not verify downstream processing.
- Approve a common operational snapshot and shared dependencies, then run end-to-end tests and visual checks before release.
