# AUD-09 — Evaluation Provenance and Reproducibility

## 1. Purpose

This document distinguishes the computational semantic diagnostic from the rubric-guided AI-assisted contextual semantic evaluation and identifies the available reproducibility evidence.

## 2. Computational Semantic Diagnostic

The provisional automated diagnostic uses an unsupervised description-only Latent Semantic Analysis (LSA) approach.

The inspected configuration records the following settings:

| Parameter | Recorded Value |
|---|---|
| Python | 3.13.5 |
| pandas | 2.2.3 |
| NumPy | 2.3.5 |
| scikit-learn | 1.8.0 |
| Reference concepts | 13,939 |
| Vocabulary size | 27,847 |
| Word TF-IDF n-grams | 1–2 |
| Minimum document frequency | 2 |
| Sublinear term frequency | Enabled |
| Stopwords | English |
| SVD dimensions | 100 |
| SVD iterations | 7 |
| Random state | 42 |
| Similarity measure | Cosine similarity |
| LSA explained variance | 0.11108526735355881 |
| Lexical baseline | Preferred-label character TF-IDF, 3–5 grams |
| Exploratory thresholds | 0.2, 0.4, 0.6, 0.8 |

The diagnostic configuration SHA-256 is:

`7ED0CB09C84CF702B4E1DC8058ABF83C112A8DCB758C3118D1EC45CF1123A349`

The original computational evidence archive SHA-256 is:

`27D8F59AAD3FDE00572DDA2B95CFBD29CA6962861B2162B08C6E55F518A9C906`

The original diagnostic README reports 37 successful automated checks and byte-identical reproduction of ten generated result and configuration files across two executions.

These results represent documented computational reproducibility rather than independently established semantic accuracy.

## 3. AI-Assisted Contextual Semantic Evaluation

The final contextual evaluation is distinct from the provisional LSA diagnostic.

Three evaluation versions were preserved, and Version B was selected as the baseline for the final adjudicated evaluation.

Version B is documented as AI-assisted. Independent human reviewer identities and reviewer independence have not been established.

The available evidence includes:

- Frozen raw phrase sample.
- Original normalization results.
- ESCO candidate reference details.
- Original semantic evaluation rubric.
- Three evaluation workbooks.
- Final adjudicated evaluation workbook.
- Decision-source and change documentation.
- Computational validation scripts and execution logs.

## 4. Unverified Generation Details

The following details have not been verified in the inspected evidence:

- Exact original AI prompts for all evaluation versions.
- Exact AI model identifiers and model versions.
- Generation temperature and other inference settings.
- Complete original generation-session records.
- Independent reviewer identities and reviewer independence.

No missing generation settings have been reconstructed or invented.

The LSA configuration must not be attributed to the AI-assisted evaluation models.

## 5. Reproducibility Scope

The preserved evidence supports computational verification of:

- Sample membership and record identity.
- Original mapping-status consistency.
- ESCO candidate reference traceability.
- Rubric applicability and logical consistency.
- Inter-version agreement metrics.
- Final evaluation metric calculations.
- Input file integrity and preservation.

Exact regeneration of the original AI-assisted semantic judgments is not claimed.

Computational reproducibility must not be interpreted as independent semantic validation.

## 6. Academic Interpretation

The final evaluation provides supplementary AI-assisted contextual semantic evidence.

It does not establish independently annotated human ground truth or independent human inter-annotator reliability.

Academic acceptance of this evaluation approach as an alternative to independent human assessment remains subject to supervisor approval.

## 7. Operational Preservation

The evaluation does not modify the original normalization algorithms, accepted operational mappings, skill-gap calculations, course recommendation outputs, or website implementation.

The final adjudicated evaluation is preserved as a separate academic assessment artifact.