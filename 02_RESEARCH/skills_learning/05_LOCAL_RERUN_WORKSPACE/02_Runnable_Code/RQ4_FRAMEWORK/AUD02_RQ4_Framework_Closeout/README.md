# NEXORA — AUD-02 RQ4 Automated Evaluation Framework closeout

## Scope
Rerun of the original Task 4 framework using the unchanged original synthetic fixtures and historical 12-pair real-data diagnostic snapshot. This is not a new semantic evaluation or a rerun of the full v1.2 operational population. The separate v1.2 operational results and independent 37-check QA belong to the previously delivered preliminary operational evidence package.

## Sources and run
All 11 source files (original code, test file and inputs) match size and SHA-256 in the supplied original root manifest, including the three newly uploaded CSVs. Source hashes were checked again after execution; all were unchanged. No input or ground-truth labels were generated or modified.

From the extracted package root, run:
```
python -B 01_FINAL_CODE/Task4_RQ4_Evaluation/run_rq4_evaluation.py
python -B -m unittest discover -s 03_TESTS/Task4_RQ4_Evaluation -p test_rq4_evaluation.py -v
```
Python version used: 3.13.5. The first framework run exited successfully but emitted an unrelated spreadsheet-runtime startup warning. Both commands were then rerun with `-S -B` (the framework and tests use only standard-library dependencies), with clean successful exit codes. Both execution logs are retained.

## Results
13/13 URI-set oracle cases, 13/13 expected-output agreements, 18/18 technical QA, 30/30 Task 4 unit tests. Historical diagnostic snapshot: 12 pairs, 76 skill rows, 2 unknown and 10 partial pairs, 0 complete. The 76 annotation entries remain unreviewed; no independent semantic evaluation is established. Synthetic fault-injection precision, recall and F1 each equal 0.75 (TP=3, TN=3, FP=1, FN=1), not real-world accuracy.

## Remaining scope
Full v1.2 before/after pair-level comparison and updated report examples require the original previous operational output files, not reconstructed substitutes. No team-wide integration approval is implied.
