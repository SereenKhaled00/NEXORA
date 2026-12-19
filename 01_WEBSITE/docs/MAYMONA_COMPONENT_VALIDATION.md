# NEXORA | Resume processing and Option B

**Independent component validation · 19 December 2026**

Maymona's resume component passed **60 of 60 distinct tests** in Sereen's isolated Windows integration environment. The run used the corrected v1.2 resume profiles and the supplied reference snapshot. This result supports proceeding to shared Flask integration.

## Run record

| Item | Evidence |
|---|---|
| Recorded run time | 2026-12-19T21:53:35 (local time, offset unspecified) |
| Interpreter and test runner | Python 3.12.4 and pytest 8.3.4 |
| Component owner | Maymona |
| Integration lead | Sereen |
| Shared repository checkpoint | `ccd294e` on main, unchanged during this test |
| pytest exit code | 0 |
| Test report | 60 distinct test IDs, all 60 marked PASS |
| Independent run summary | TEST_RUN_INFO.txt recorded Python 3.12.4 and 60 / 60 passed |

The checkpoint identifies the shared repository state. The test harness loaded the separate resume handoff in a minimal Flask application. It used a test layout and did not mount the component in the shared website.

## Inputs and integrity

| Input | Verification |
|---|---|
| Website handoff (24) | Archive SHA-256 matched the reviewed module |
| Reference snapshot (26) | Archive SHA-256 matched the reviewed snapshot. All 12 paths, sizes and file digests matched REFERENCE_SNAPSHOT_SHA256.csv |
| Processed profiles (20) | resume_profiles.csv matched the v1.2 digest pinned in the parser adapter |
| Other operational files (20) | The runner staged resume_jobs.csv, resume_esco_skills.csv and four frozen parameter files. Maymona confirmed their equivalence to her website inputs |

The recorded run did not independently compare the last six files with separate expected digests. It selected the corrected v1.2 folder and excluded historical v1.0 outputs.

### SHA-256 values used for this run

| Artifact | SHA-256 |
|---|---|
| 24_WEBSITE_RESUME_MODULE_OPTION_B_SKILLS_STATUS.zip | `7e0066f6a4c6dff23a9a5da2711b5fa586f70b73738e67ae6ef6dc2045cb9c21` |
| 26_REFERENCE_SNAPSHOT_FOR_SEREEN.zip | `dca99fa739ed36dcb5a05f43a52ece8109e93523f34e1a3ca7d033773141adbe` |
| 02_RESUME_PROFILES_v1_2/resume_profiles.csv | `6e8e1465897d170421a9323b4194b138b3c80b048bb51b4fa202444f067028a5` |

## Tested behavior

The module documentation groups the 60 cases into two suites. The fresh run confirmed the combined count.

| Suite | Cases | Coverage |
|---|---:|---|
| `test_resume.py` | 31 | Demo profile consistency, PDF handling, incomplete sections, employment dates, session isolation and replacing a resume |
| `test_resume_title.py` | 29 | Option B, title provenance and validation, profile revision, skill states, job request controls, education display and ESCO mapping |

The tests distinguish a missing title from missing accepted skill evidence. A user-supplied title can resolve a missing title without changing the automatic skill status. It cannot by itself enable job matching when accepted ESCO evidence is absent.

## Reproduction

1. Use the isolated Windows integration environment. The recorded run used Flask 3.1.3, NumPy 1.26.4, pandas 2.2.2, SciPy 1.13.1 and scikit-learn 1.4.2. Additional pins were beautifulsoup4 4.15.0, lxml 6.1.3, RapidFuzz 3.14.6, PyMuPDF 1.28.2, pyarrow 17.0.0 and pytest 8.3.4.
2. Outside Git, stage a fresh copy of the module from package 24. Exclude any existing TEST_REPORT.csv and TEST_RUN_INFO.txt from the handoff.
3. Under a separate data root, copy package 26's verified `02_FINAL_DATA/reference_snapshot` tree. Copy package 20's `01_CORRECTED_CODE/frozen_parameters` to `02_FINAL_DATA/frozen_parameters`. Copy only the three named v1.2 CSV files to `processed`.
4. From the module directory containing `app`, set NEXORA_RESUME_DATA_DIR and NEXORA_RESUME_DATA to the absolute data root. Disable pytest plugin autoload and clear inherited PYTHONPATH, PYTEST_ADDOPTS and PYTEST_PLUGINS. With the integration interpreter, run the following command.

```cmd
"%USERPROFILE%\NEXORA_INTEGRATION_VENV\Scripts\python.exe" -B -m pytest app/resume/tests -q --tb=short
```

5. Check exit code 0 and inspect the newly generated files in `app/resume/tests`. Require 60 unique test IDs, 60 PASS rows and a matching run summary. Keep raw logs, reports, private datasets and uploaded resumes outside Git.

## Integration boundary

The 186 platform tests, 88 distinct job and career tests and 60 resume tests were separate runs. They do not establish end-to-end acceptance.

Next, connect the resume component to the shared server-side session and layout. Validate a synthetic external PDF through title entry, readiness, the adapter and the live recommendation engine. Check that title changes, replacement uploads and session resets invalidate stale results. Confirm the common snapshot and Salma's Skill Gap and Learning interfaces before final acceptance.
