# Resume integration | Step 10

Use the integration environment (Python 3.12.4, Flask 3.1.3, pandas 2.2.2, NumPy 1.26.4, PyMuPDF 1.28.2, RapidFuzz 3.14.6, beautifulsoup4 4.15.0, lxml 6.1.3). From 01_WEBSITE run python -B run.py. Open http://127.0.0.1:5000/resume/upload on the local machine.

The default path file is NEXORA_INTEGRATION_LAB/NEXORA_PATHS_562a4a8.json under the current user's home. An operator may explicitly set NEXORA_PATHS_FILE. The platform validates the 19 resume resources against app/resume/resume_manifest.json on startup. These fingerprints refer to package 26 (12 references), corrected v1.2 (3 tables) and package 20 (4 frozen files). Restart after any change. The identifier covers the resume inputs only. Jobs data must be verified independently before enabling ranking.

The parser, engine and candidate services come from the approved package 24. The platform supplies routes, session ownership, revision checks, CSRF and layout hooks. Keep data outside Git. Use one server process. Profile replacement rotates the session. An expired or reset profile must be reloaded. An empty or invalid upload leaves the last successful profile intact. Job matching remains disconnected until Step 11.

Run python -B -m unittest discover -s tests. The seven data-dependent cases require NX10_TEST_ROOT (the resume data directory) and NX10_TEST_PDF (the approved synthetic PDF). The installer supplies both to a temporary test process. Use only the synthetic example for validation.
