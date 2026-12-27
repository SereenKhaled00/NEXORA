# AUD-09 — Raw Phrase Sampling Methodology

## 1. Sampling Objective

The sampling procedure was designed to support contextual semantic evaluation of ESCO skill normalization using raw skill-phrase occurrences before normalization-specific filtering and deduplication.

## 2. Sampling Frame

| Population characteristic | Count |
|---|---:|
| Total resume records | 2,481 |
| Resumes containing extracted skill phrases | 2,458 |
| Raw skill-phrase occurrences | 93,612 |
| Distinct case-normalized phrases | 22,339 |
| Raw occurrences exceeding six words | 2,425 |

The sampling unit was an individual raw phrase occurrence rather than a unique normalized skill expression or an individual resume.

Repeated phrase occurrences were retained within the sampling frame.

## 3. Sampling Procedure

The raw phrase records were sorted lexicographically by phrase_id to establish a deterministic input order.

A simple random sample of 200 occurrences was selected without replacement using Python's random.Random(42).sample procedure.

The sampling procedure did not apply normalization-specific filtering, deduplication, mapping-status selection, or manual phrase selection.

The selected sample was frozen and retained for contextual semantic evaluation.

## 4. Sample Characteristics

| Sample characteristic | Count |
|---|---:|
| Raw phrase occurrences | 200 |
| Unique sample identifiers | 200 |
| Unique phrase identifiers | 200 |
| Distinct resumes | 186 |
| Resume categories represented | 24 |
| Distinct case-normalized phrases | 179 |
| Occurrences exceeding six words | 7 |

## 5. Original Normalization Outcomes

| Mapping status | Occurrences | Percentage |
|---|---:|---:|
| Accepted | 24 | 12.00% |
| Ambiguous | 5 | 2.50% |
| Unmapped | 171 | 85.50% |
| Total | 200 | 100.00% |

These mapping statuses describe the original normalization outcomes and were not modified during contextual semantic evaluation.

## 6. Sampling Distribution Diagnostics

The sample included occurrences from 24 resume categories.

The maximum observed absolute difference between sample and population category proportions was 2.54 percentage points.

Occurrences exceeding six words represented 3.50% of the sample and approximately 2.59% of the sampling frame.

These diagnostics provide descriptive information about sample composition. They do not independently establish statistical representativeness across all occupational domains, resume categories, or skill expressions.

## 7. Reproducibility and Traceability

The sampling procedure uses a fixed random seed and deterministic input ordering.

The computational reproduction check confirmed identical sample membership and ordering. All six regenerated computational evidence outputs were byte-identical to their corresponding reference outputs.

The preserved sampling evidence consists of:

- frozen_raw_sample_200.csv
- normalization_results_200.csv
- candidate_reference_details.csv

Source traceability checks confirmed that all 200 evaluated records corresponded to the frozen sample and original normalization results.

## 8. Sampling Limitations

The evaluation sample represents raw phrase occurrences rather than unique skills or independent resume-level observations.

Multiple occurrences may originate from the same resume or contain equivalent skill expressions.

Although random sampling reduces deliberate selection bias, the sample size and the limited number of accepted and ambiguous mappings restrict the generalizability of semantic evaluation estimates.

The sampling procedure does not eliminate limitations associated with AI-assisted semantic judgments.

## 9. Data Preservation

The sampling evidence was preserved without modifying the original raw phrase records, operational normalization procedure, accepted mapping decisions, or downstream recommendation outputs.

The evaluation evidence is intended for authorized academic review and should be handled in accordance with applicable resume-data privacy requirements.