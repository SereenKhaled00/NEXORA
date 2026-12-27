# AUD-09 — Inter-Version Agreement Validation

## 1. Validation Objective

The objective of this validation is to independently recalculate inter-version agreement metrics using the three preserved evaluation workbooks and verify their consistency with the reported evaluation results.

## 2. Evaluation Inputs

- ESCO_Evaluation_200_Version_A.xlsx
- ESCO_Evaluation_200_Version_B.xlsx
- ESCO_Evaluation_200_Version_C.xlsx
- frozen_raw_sample_200.csv

All three evaluation workbooks contained 200 evaluation records. Their resume ID sequences matched the frozen sample sequence.

The sample contained 186 distinct resume identifiers and 14 additional occurrences of repeated resume identifiers.

## 3. Agreement Calculation Method

Agreement was calculated using four assessment fields:

- phrase_is_skill
- accepted_mapping_correct
- ambiguous_candidate_supported
- unmapped_reason

Values were normalized through case standardization and removal of leading and trailing whitespace. No semantic decisions or original assessment categories were modified.

Pairwise agreement required exact agreement across all four assessment fields for the corresponding record. Unanimous agreement required agreement across all three evaluation versions.

## 4. Pairwise Agreement Results

| Comparison | Agreed Records | Total Records | Agreement |
|---|---:|---:|---:|
| Version A vs Version B | 145 | 200 | 72.50% |
| Version A vs Version C | 146 | 200 | 73.00% |
| Version B vs Version C | 160 | 200 | 80.00% |

## 5. Field-Level Agreement

| Assessment Field | A vs B | A vs C | B vs C |
|---|---:|---:|---:|
| phrase_is_skill | 77.50% | 82.50% | 84.00% |
| accepted_mapping_correct | 99.00% | 99.00% | 99.00% |
| ambiguous_candidate_supported | 99.00% | 99.00% | 99.00% |
| unmapped_reason | 73.00% | 73.50% | 80.00% |

All field-level agreement percentages use the complete sample of 200 records, including non-applicable assessment values.

## 6. Three-Version Agreement

| Agreement Category | Records | Percentage |
|---|---:|---:|
| Unanimous agreement | 129 | 64.50% |
| Disputed occurrences | 71 | 35.50% |
| Total | 200 | 100.00% |

## 7. Validation Results

| Validation Check | Result |
|---|---|
| Frozen sample completeness | 200/200 PASS |
| Version A record completeness | 200/200 PASS |
| Version B record completeness | 200/200 PASS |
| Version C record completeness | 200/200 PASS |
| Resume ID sequence consistency | 3/3 PASS |
| Agreement metric validation | 5/5 PASS |
| Input file preservation | 4/4 PASS |
| Execution exit code | 0 |

**Final validation status: PASS**

## 8. Interpretation and Limitations

The recalculated agreement metrics match the reported evaluation results.

The original evaluation workbooks do not contain unique sample_id or phrase_id fields. Record alignment therefore relies on row order and matching resume ID sequences. This approach cannot independently exclude within-resume record permutations where resume identifiers are repeated.

Field-level agreement includes non-applicable values and should not be interpreted as semantic precision or agreement restricted to applicable mapping decisions.

Inter-version agreement measures consistency between evaluation versions rather than independent human inter-annotator reliability.

The validation confirms computational consistency without independently establishing semantic correctness.

## 9. Preservation Statement

All four input files retained their original SHA256 hashes throughout the validation procedure.

The final adjudicated evaluation workbook, operational normalization procedure, and downstream recommendation outputs were not modified by this validation.

The designated final evaluation artifact remains:

ESCO_Adjudicated_Evaluation_200_FINAL.xlsx