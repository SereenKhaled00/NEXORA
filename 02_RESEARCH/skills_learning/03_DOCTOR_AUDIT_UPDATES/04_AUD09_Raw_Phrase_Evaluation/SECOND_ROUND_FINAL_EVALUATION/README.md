# NEXORA — AUD-09 Second-Round Academic Audit Handoff

**Component:** Skills Normalization, Skill-Gap Analysis and Learning Recommendations  
**Prepared by:** Salma  
**Scope:** AUD-09 Raw Phrase Contextual Semantic Evaluation  
**Evaluation approach:** Rubric-Guided AI-Assisted Contextual Semantic Evaluation

## 1. Purpose

This package provides the supplementary evaluation evidence, academic documentation, computational validation scripts, and report updates prepared in response to AUD-09.

The evaluation is conducted separately from the operational NEXORA system. No changes are introduced to the original normalization algorithms, operational mappings, skill-gap calculations, course recommendations, or website implementation.

## 2. Final Adopted Evaluation

The sole adopted evaluation workbook is:

`04_Final_Adjudicated_Evaluation/ESCO_Adjudicated_Evaluation_200_FINAL.xlsx`

SHA-256:

`1B0B940F5F0672392AFD02F994315CEE23FB7B1177FC96EAE6324EB24D4C0E65`

Versions A, B, and C are retained exclusively as supporting evaluation and adjudication evidence. Version B serves as the adjudication baseline.

## 3. Final Evaluation Results

| Metric | Result |
|---|---:|
| Raw phrase sample | 200 |
| Represented resumes | 186 |
| Represented categories | 24 |
| Accepted mappings | 24 |
| Ambiguous mappings | 5 |
| Unmapped phrases | 171 |
| Contextually correct accepted mappings | 20 |
| Contextually incorrect accepted mappings | 4 |
| AI-assisted accepted-mapping precision | 83.33% |
| Accepted mapping coverage | 12.00% |
| Any-candidate coverage | 14.50% |
| Supported ambiguous cases | 5/5 |
| Valid skills without an exact alias among unmapped phrases | 130/171 |
| Exact three-version agreement | 129/200 |
| Disputed evaluation records | 71/200 |

Mapping coverage and contextual semantic correctness are distinct measures.

The reported precision represents rubric-guided AI-assisted judgments, not independently established human semantic accuracy.

## 4. Package Organization

| Directory | Contents |
|---|---|
| 01_Sampling_Evidence | Frozen sample, original normalization outputs, ESCO candidate references, sampling methodology and computational evidence archive |
| 02_Evaluation_Protocol | Evaluation rubric, original input, planned human-review instructions, AI-assisted protocol and provenance documentation |
| 03_Evaluation_Versions | Preserved evaluation versions A, B and C |
| 04_Final_Adjudicated_Evaluation | Sole adopted final evaluation workbook |
| 05_Results_and_Analysis | Final evaluation metrics |
| 06_Final_QA | Computational validation scripts, execution logs and agreement documentation |
| 07_Report_Updates | Eight academic report update documents |

The original evaluation input is preserved as `02_Evaluation_Protocol/ORIGINAL_EVALUATION_INPUT_200.csv`.

Its SHA-256 matches the source hash recorded in the final workbook:

`883C0C43C54DDC952DBB68E9DC10D88C45B92C3B7F297B415F64E568DC18E94B`

The reviewer and judgment fields are unfilled. This file is an original evaluation input template and must not be interpreted as completed human annotation.

## 5. Report Integration Instructions

The following documents provide the proposed academic additions:

| Document | Target |
|---|---|
| 01_Abstract_Update.md | Abstract |
| 02_Experimental_Design_Update.md | Section 3.10 |
| 03_Evaluation_Metrics_Update.md | Section 3.11 |
| 04_Results_and_Error_Analysis.md | Section 4.5.1 |
| 05_RQ3_Discussion_Update.md | Section 4.5.5 |
| 06_Conclusion_Update.md | Section 5.1 |
| 07_Limitations_Update.md | Section 5.2 |
| 08_Academic_References.md | Methodological justification and References |

Integrate the proposed additions while preserving the established report structure and terminology. Adjust final table and reference numbering according to the consolidated report.

## 6. Computational Verification

The final evaluation was checked for:

- File integrity and source preservation.
- Sample membership and unique identifiers.
- Original mapping-status consistency.
- ESCO candidate reference traceability.
- Rubric applicability and logical consistency.
- Supported candidate URI validity.
- Final metric calculations.
- Inter-version agreement calculations.

The computational validation environment used Python 3.14.6 and openpyxl 3.1.5.

From the extracted package root, run:

```powershell
python -B "06_Final_QA\validate_final_evaluation.py"

python -B "06_Final_QA\validate_inter_version_agreement.py" --versions-dir "03_Evaluation_Versions" --sample "01_Sampling_Evidence\frozen_raw_sample_200.csv"
```

To reproduce the metrics without overwriting the delivered results:

```powershell
$Output = Join-Path ([System.IO.Path]::GetTempPath()) ("AUD09_metrics_" + [guid]::NewGuid().ToString() + ".csv")

python -B "06_Final_QA\export_final_evaluation_metrics.py" --workbook "04_Final_Adjudicated_Evaluation\ESCO_Adjudicated_Evaluation_200_FINAL.xlsx" --output "$Output"

Get-FileHash -LiteralPath $Output -Algorithm SHA256
```

The reproduced metrics file is expected to match the delivered metrics SHA-256:

`663E598460D43F4B81CB9D5D1D1435B0F7CA7484FA8032BCFCBB3AA1E592C04F`

Computational verification does not establish independent semantic validity.

## 7. Academic Limitations

The evaluation provides supplementary AI-assisted contextual semantic evidence.

Independent human reviewer identities, reviewer independence, exact original AI prompts, model identifiers and generation settings have not been fully verified.

Exact regeneration of the original AI-assisted judgments is not claimed.

Inter-version agreement must not be presented as independent human inter-annotator reliability.

Recall and F1 are not reported because an exhaustive independently established semantic reference is unavailable.

Academic acceptance of the AI-assisted evaluation approach remains subject to supervisor approval.

## 8. Data Confidentiality

This package contains resume-derived text and associated evaluation evidence.

It is intended for authorized project team members and academic reviewers only.

Resume-derived records, private evaluation workbooks and computational data archives must not be uploaded to a public GitHub repository.

Only appropriately reviewed non-private documentation and source code may be included in the GitHub submission.

## 9. Delivery Status

This package constitutes a separate second-round academic audit supplement.

The original research delivery and operational website implementation remain unchanged.

The final adopted workbook, supporting evidence, report updates and computational verification materials are provided for academic integration and review.