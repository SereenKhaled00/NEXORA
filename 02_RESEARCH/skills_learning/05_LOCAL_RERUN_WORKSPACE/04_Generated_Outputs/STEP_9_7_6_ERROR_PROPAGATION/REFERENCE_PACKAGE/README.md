# NEXORA — Error Propagation sensitivity (Salma)
Internal team evidence only. Contains resume identifiers and derived skill evidence; do not publish externally.

## Scope
Primary-Annotated Reference (non-adjudicated), v1.2. 120 sample resumes, 90 judged for skills and 30 excluded. Reference disagreements are not confirmed system mistakes. C = fuzzy narrative spotting; D = exact/bridge narrative spotting. A and B retained; FN not injected. C-only is narrower than C+D. These scenarios remove only native accepted (resume_id, ESCO URI) links flagged as FP relative to the primary reference. They do not modify official outputs, re-run job retrieval, or change job ranks/scores. Not a causal estimate of actual errors or a full-population result.

## Method
Use saved accepted-job per-URI evidence from the manifested v1.2 operational release, reconcile sample system URI sets against original native profiles, and hold the 450 direct pairs fixed. Baseline recomputation matches original pair metrics and priority, course, explanation, coverage and trace keys/ranks. Known job requirements partition into matched, not_evidenced, requires_verification. Unknown job coverage stays undefined. For each removal scenario, reclassify affected matched requirements, recompute observed coverage and priorities with the original sorting logic, and call the unmodified course recommendation module from the original archive. The original 411 exclusion policy remains intact. Mean pair coverage averages the 439 evaluable pairs; micro coverage uses all 3203 observed requirement records. Course membership changes compare resume/course keys, not just net counts. C/D indicators are automated heuristics; implied skills may be valid. No independently adjudicated truth or semantic accuracy claim. No modification to official results.

## Run
Place the seven original files named in source_hashes.csv in a single input directory (original names retained). The operational-results archive is nested in Salma_AUD02_v1_2_Member_Closeout_Evidence.zip, and must be extracted unchanged if only the outer archive is available. Use a separate output directory:
```
python run_error_propagation.py --inputs PATH_TO_INPUTS --output PATH_TO_NEW_OUTPUTS
```
Execution environment used: Python 3.13.5, pandas 2.2.3, NumPy 2.3.5. Repeat on the agreed team environment for AUD-03; this package does not establish that cross-environment replay. Two same-environment executions produced 27/27 identical CSV hashes; 53/53 assertions passed. No full historical extraction or full operational pipeline rerun was performed in this diagnostic.

## Files
scenario_summary.csv is the primary result. Scenario-prefixed tables contain removal keys, changed matched rows, pair metrics, priorities, course outputs, coverage, explanations and traceability. qa.csv records checks. source_hashes.csv lists input archive/file digests; replay_hash_comparison.csv records same-environment byte identity. SHA256_MANIFEST.csv covers all delivered files other than itself. Do not share raw evaluation predictions or these internal IDs publicly.
