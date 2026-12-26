# NEXORA — Layan delivery candidate

## Status and scope
This is the corrected recommendation/career/evaluation component candidate, not the complete team release or an approved final submission. Saved local outputs were verified before assembly. Independent clean-environment execution and comparison have not been performed by the packaging operation. The 44 saved cross-module checks are not a new rerun and are not equivalent to the team's 87 unit tests. The official corrected release remains pending team approval. AUD-10 uses automated textual/reference checks, not human semantic accuracy; supervisor acceptance of the substitute remains pending. Original upstream ESCO and career notebooks are recovered and archived; their historical inputs and fresh reproduction remain incomplete. Sereen owns ONET mapping; Salma owns the skill-gap and course pipelines; team web application and tests are separate.

## Structure
- `00_Data_Preparation_and_Validation.ipynb`: local preparation notebook, archived as executed.
- `01_...` to `06_...` and `AUD10_...`: released downstream notebooks, code in `src/`.
- `data/`, `config/`: exact runtime inputs and supporting references, including historical source archives. Do not republish raw data.
- `outputs/`, `evaluation/`, `validation/`: saved verified candidate results and QA, separated from historical original snapshots.
- `handoff/report_evidence_candidate/`: report-ready evidence; earlier hashed summaries retain their original status wording.
- `original_sources/`: preserved historical notebooks; do not run them directly on this directory. See `documentation/source_recovery/README_Original_Sources.md` and `historical_input_status.csv`. Matching row counts are candidates, not proof of original file identity.
- `AUDIT_RESPONSE_MATRIX.csv`, `RELEASE_STATUS.json`: current open requirements; do not alter prior hashed run records.
- `SHA256_MANIFEST.csv`: delivery-time inventory (excludes itself). `expected_outputs.json`: 45 exact saved CSV comparisons for independent downstream run. `release_tools/`: isolated runner and recorded dependencies.

## Independent downstream verification on a new copy of this package (Windows cmd)
Extract the candidate ZIP into an empty directory, keep its layout unchanged. Open Command Prompt in the extracted root. Use Python 3.12.4. The following commands are examples; replace the Python path only if required. Destination must be a fresh sibling directory.

```
python release_tools\run_pipeline.py --prepare . ..\NEXORA_DELIVERY_REPRO_TEST
cd /d ..\NEXORA_DELIVERY_REPRO_TEST
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe run_pipeline.py --run
```

The runner checks the exact saved snapshot, starts each stage separately, and compares 45 regenerated CSV/CSV.gz files with normalized text hashes. Inspect `logs/reproduction_status.json`, `logs/reproduction_comparison.csv`, individual logs and environment record. A difference requires investigation; do not mark it PASS without evidence. Keep the original delivery unchanged. The saved Stage 00 QA is checked but not rerun. Historical upstream notebooks are not executed by this runner. The dependency list pins six observed downstream dependencies, not every upstream or web-app dependency. Internet or compatible offline wheels are required for installation. Do not include virtual environments or transient work directories in the submission.

## Important limitations
Exact historical source inputs were not fully recovered from the available packages. The operational job universe (123842) differs from the historical extraction universe (123849). No silent substitution is made. Existing confirmed relationships and career-index snapshots are valid runtime inputs but not proof of upstream regeneration. Historical source records and audit status are preserved. No manual semantic evaluation was conducted and semantic precision is undefined. No scoring weights or ranking inputs were modified during assembly. Keep this package private to authorized academic recipients.
