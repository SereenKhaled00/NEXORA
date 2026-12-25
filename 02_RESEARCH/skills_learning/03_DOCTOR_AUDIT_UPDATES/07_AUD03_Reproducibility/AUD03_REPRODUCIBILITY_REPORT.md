# NEXORA - AUD-03 Reproducibility Report

## 1. Scope

This report documents the local reproducibility verification
of Salma's NEXORA research components, including the corrected
v1.2 operational skill-gap and course recommendation pipeline,
the RQ4 automated evaluation framework, AUD-11 course mapping,
AUD-09 automated semantic diagnostics, AUD-10 cross-component
verification, and the error propagation sensitivity analysis.

The historical course explanation verification is also retained
as separate supporting evidence.

The verification does not establish full upstream extraction
reproducibility or independently validated semantic accuracy.

## 2. Execution Environment

Operating system: Windows
Python: 3.12.4
NumPy: 1.26.4
Pandas: 2.2.2
SciPy: 1.13.1
Scikit-learn: 1.4.2

Execution used an isolated Python virtual environment within
05_LOCAL_RERUN_WORKSPACE.

The original source archives and research code were preserved.
New outputs were generated in separate execution directories.
Historical reference outputs were retained for comparison.

## 3. Source Integrity

Source verification was performed using SHA-256 hashes.

The original AUD-09 computational evidence archive and the
original Task5 course recommendation archive were recovered
and verified against their expected SHA-256 hashes.

All seven exact input sources required by the error propagation
experiment were available and verified.

No missing source archive was reconstructed as a substitute.

## 4. Operational Reproducibility

The corrected v1.2 operational pipeline completed with exit code 0.

Operational results:

- Direct recommendation pairs: 12,355
- Resumes receiving direct recommendations: 2,472
- Evaluable pairs: 11,990
- Unknown job-skill evidence pairs: 365
- Native resume-ESCO links: 32,099
- Excluded unverified links: 411
- Actionable skill priorities: 56,805
- Course recommendations: 22,653
- Resumes receiving courses: 2,464
- Course-to-job traces: 44,780

All 14 operational outputs matched the reference outputs
after CRLF-to-LF line-ending normalization.

No original or regenerated output file was modified during
the normalization-based comparison.

## 5. Independent QA and Unit Tests

Independent operational QA: 37/37 PASS.

Unit tests:

- Job skills component: 8/8 PASS
- Generic skill-gap component: 29/29 PASS
- RQ4 evaluation component: 30/30 PASS
- Course recommendation component: 20/20 PASS

Total unit tests: 87/87 PASS.

Combined operational QA and unit tests: 124/124 PASS.

## 6. Historical Course Explanation Verification

The historical operational Option B evidence was verified
separately from the corrected v1.2 operational results.

- Historical recommendations: 22,669
- Historical course-skill explanations: 22,687
- Recommendations explaining two skills: 18
- Original SHA-256 comparisons: 3/3 PASS
- Duplicate or orphan explanation keys: 0

All 11 extracted evidence files remained unchanged.

## 7. RQ4 Automated Evaluation Framework

- Technical URI-set oracle: 13/13 PASS
- Expected output agreement: 13/13 PASS
- Automated technical QA: 18/18 PASS
- Compared output files: 7
- Byte-identical files: 6
- Line-ending-only differences: 1
- Remaining content differences: 0

The historical real-data diagnostic snapshot contains 12
resume-job pairs and 76 skill records, including two unknown
evidence pairs.

The synthetic precision, recall and F1 values of 0.75 validate
metric calculation only. They are not measurements of the
system's real-world semantic performance.

Independent semantic ground truth was not established.

## 8. AUD-11 Course Mapping Verification

All three regenerated evidence outputs matched their
references after line-ending normalization.

The 161 approved course-concept mapping pairs remained
unchanged.

The historical strict verification reproduced 19/21 passing
checks and two known failed checks:

1. Mapping versions equal except quality-score string formatting.
2. Approved quality scores equal catalog values.

Both failures concern the same five missing quality scores in
the historical Task5 mapping file.

The five values were independently checked against the
original approved mapping, historical catalog and verified
course catalog. All five values matched across these sources.

The historical mapping was not modified, and the two original
strict failures remain documented.

No claim of 21/21 strict source validation is made.

## 9. AUD-09 Automated Semantic Diagnostic

- Frozen raw skill phrases: 200
- Accepted: 24
- Ambiguous: 5
- Unmapped: 171
- Unknown: 0
- LSA-scored phrases: 175
- Abstentions: 25
- Automated QA: 37/37 PASS

Nine computational CSV outputs were byte-identical.

The configuration JSON differed in the recorded Python,
NumPy, Pandas and Scikit-learn versions, and in the final
floating-point digits of the LSA explained variance.

Reference explained variance: 0.11108526735355881
Local explained variance: 0.1110852673535588

The numerical difference was within the documented
comparison tolerance.

The diagnostic remains provisional and exploratory.
It does not replace the requested independent human
semantic evaluation or imply supervisor approval.

## 10. AUD-10 Cross-Component Verification

- Original job-ESCO relationships: 878,724
- Excluded generic relationships: 84
- Accepted relationships: 878,640
- Distinct accepted concepts: 3,350
- Historical job profiles: 123,849
- Operational jobs: 123,842
- Historical-only jobs: 7
- Integration QA: 33/33 PASS
- Selected Layan manifest entries: 33/33 verified
- Archived diagnostic metrics recounted: 11/11
- Archived Layan QA: 12/12
- Flagged relationships: 53
- Direct recommendation pairs: 12,355

All four regenerated integration outputs matched the
reference after line-ending normalization.

The experiment verifies archived evidence and cross-component
consistency. It does not constitute a fresh full-population
text extraction or human semantic review.

## 11. Error Propagation Analysis

All seven exact original input sources were verified.

The initial execution encountered a ZIP member path-separator
compatibility issue. The read-only diagnostic verified all
24 internal source hashes, including 23 entries requiring
path normalization.

A separate compatibility wrapper applied a single in-memory
replacement to the ZIP member reading expression. The
original runner, source archives and computational algorithms
were preserved. All original hash assertions remained active.

The compatible execution completed with exit code 0.

- QA checks: 53/53 PASS
- Compared outputs: 27
- Normalized identical outputs: 27
- Content differences: 0

All three scenarios retained 450 direct recommendation pairs,
439 evaluable pairs and 11 unknown pairs.

| Metric | Baseline | C-only | C+D |
|---|---:|---:|---:|
| Removed skill links | 0 | 127 | 615 |
| Matched requirements | 580 | 544 | 339 |
| Not evidenced | 2620 | 2656 | 2861 |
| Requires verification | 3 | 3 | 3 |
| Mean pair coverage (%) | 21.46 | 20.13 | 12.25 |
| Actionable priorities | 2072 | 2087 | 2190 |
| Course recommendations | 829 | 838 | 852 |
| Course explanations | 830 | 839 | 854 |
| Course-to-job traces | 1651 | 1720 | 1872 |

The experiment uses a non-adjudicated primary annotation
reference and automated sensitivity indicators.

These scenarios are not confirmed system errors, causal
estimates or full-population accuracy measurements.
Official operational outputs were not changed.

## 12. Final Output Comparison

| Component | Compared | Byte-identical | Line-ending-only | Explained |
|---|---:|---:|---:|---:|
| Operational v1.2 | 14 | 0 | 14 | 0 |
| RQ4 framework | 7 | 6 | 1 | 0 |
| AUD-11 | 3 | 0 | 3 | 0 |
| AUD-09 | 10 | 9 | 0 | 1 |
| AUD-10 | 4 | 0 | 4 | 0 |
| Error propagation | 27 | 0 | 27 | 0 |
| Total | 65 | 15 | 49 | 1 |

Normalized identical outputs: 64/65.
Explained configuration differences: 1.
Unresolved content differences: 0.

Line-ending normalization was performed in memory for
comparison purposes only. Raw file hashes were retained.

The historical course explanation verification is separate
and is not included in the 65-output comparison total.

## 13. Evidence Locations

Relative to the local project root:

- 05_LOCAL_RERUN_WORKSPACE/01_Runtime_Environment/
- 05_LOCAL_RERUN_WORKSPACE/02_Runnable_Code/
- 05_LOCAL_RERUN_WORKSPACE/03_Runtime_Inputs/
- 05_LOCAL_RERUN_WORKSPACE/04_Generated_Outputs/
- 05_LOCAL_RERUN_WORKSPACE/05_Test_Logs/
- 05_LOCAL_RERUN_WORKSPACE/06_Hash_Comparison/

Final comparison records:

- STEP_9_8_8_FINAL_COMPARISON_SUMMARY.csv
- STEP_9_8_8_FINAL_COMPARISON_SUMMARY.json

The original failed error propagation execution and its
successful compatible execution are retained separately.

## 14. Limitations and Approval Status

This report supports computational reproducibility and
technical consistency within the verified component scope.

Independent human semantic accuracy has not been established
by these experiments.

The two historical AUD-11 strict validation failures are
retained. AUD-09 configuration differences and the error
propagation compatibility intervention are documented.

Supervisor acceptance of provisional automated semantic
diagnostics remains outstanding.

Final team integration approval is separate from this
component-level verification.

## 15. Conclusion

The local execution and output comparison support
reproducibility of the verified computational results,
subject to the explicitly documented limitations.

Final comparison status:

PASS WITH DOCUMENTED LIMITATIONS

Final delivery package validation remains pending.

