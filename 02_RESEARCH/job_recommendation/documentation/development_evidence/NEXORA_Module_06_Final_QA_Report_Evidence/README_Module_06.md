# Module 06 — saved artifact QA and report evidence
Extract into the project root without replacing prior files. Run the notebook in the existing Python environment. The checks verify seven manifests and saved QA records plus cross-module consistency, then export candidate report CSVs to `handoff/report_evidence_candidate/`.

The Impact notebook may change byte hash after autosave; only the exact ordered cell-source fingerprint from its distributed version is accepted as an exception, and that exception is recorded in the QA detail. All other manifested paths must match bytes and size. Do not edit configuration status or files merely to pass.

Development test: 4/4 manifest helper cases passed (matching file, corrupted file, unchanged notebook sources despite byte difference, altered notebook source). Full integration has not been tested on the user's local output files.

This is not a clean-environment rerun or final release. Missing original ONET mapping, LinkedIn–ESCO extraction and career-index generation code must be recovered/documented; AUD-10 manual spot-check was not conducted and supervisor acceptance of automated alternative is pending. Team approval and downstream regeneration, team test logs and website integration remain required.
