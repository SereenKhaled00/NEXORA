# STEP 12.5.5-A.4 — Frozen operational provider

This additive patch reads the local, previously verified `Runtime_Data/Operational_v1_2` snapshot produced by `Source_Code/prepare_operational_runtime.py`. It pins the SHA-256 digests of all nine staged CSVs, checks the manifest, counts and candidate/pair lineage before serving results. No CSV is modified, no raw resume text is copied, and no research algorithm is run. The seven research result tables are read as frozen outputs. The two derived indexes retain source IDs, ranks and score strings.

## Local use

From the website component root:

```powershell
.\.venv\Scripts\python.exe .\Tests\test_operational_provider.py
```

Expected: 12 tests, OK. This suite checks all 2,481 candidate IDs, exact source score strings, all eight retrieved result tables (numeric fields compared with absolute tolerance 1e-9), no-recommendation states, 365 unknown-job-evidence pairs, isolation and integrity failure. It requires the real local runtime snapshot; do not publish that snapshot or candidate IDs in shared tests or logs. This local test includes two research IDs for parity checks; replace these with synthetic fixtures before public/shared source publication, unless explicitly approved for private use.

## Contract

`OperationalProvider().get_candidate(resume_id)` accepts an exact string ID; returns recommendations, pair summaries, skill details, a frozen learning result, runtime status and data snapshot. Blank/invalid IDs or unknown IDs fail closed. Missing numeric evidence stays None, not zero. Original score text is preserved without recalculation. `bind(resume_id)` creates a provider for a fixed candidate during independent local testing. It does not authorize a user or create a session. Shared integration must use a server-authorized candidate ID per request and never trust arbitrary URL-provided IDs. Do not expose candidate lists or this local dataset publicly. Keep the existing demo/external routes unchanged at this step. STEP A.5 will connect the presentation layer, including direct use of frozen course rows instead of regenerating them.

Validation environment: Python standard library; no new dependencies. Existing research and web components are not changed. Tests passed against the staged source snapshot in the isolated review environment; local Windows execution remains required.
