# Final Academic Consistency and Reference Review

## 1. Scope

Project: Nexora
Member contribution: ESCO skill normalization,
skill-gap analysis, and course recommendations.

Original report reference: NEXORA_FinalProject.pdf.

The academic revision set contains six revision
documents and one verified before-after results table.

The original report has not been overwritten.

The revision documents contain 60 review items,
including replacement passages, supplementary
discussion, table updates, and retention instructions.

These items do not represent 60 new thesis sections.

## 2. Existing References to Retain

The original bibliography contains 35 references.

The following references are relevant to this
member contribution and should not be duplicated:

[4] European Commission - ESCO.
[12] Kavas et al. - standardized ESCO skill representations.
[26] Zhu et al. - skill-mediated course and job integration.
[29] Coursera course metadata dataset.
[30] McKinney - pandas.
[31] Harris et al. - NumPy.
[32] Pedregosa et al. - scikit-learn.
[33] Virtanen et al. - SciPy.
[34] Bachmann - RapidFuzz.

The existing study comparisons must retain their
original evaluation scope and limitations.

The original study and software references are
retained from the main report. This review does
not constitute a new external verification of
every original bibliography entry.

## 3. Proposed Additional Methodological Reference

Reference identifier for integration: REF-LSA.

Deerwester, S., Dumais, S. T., Furnas, G. W.,
Landauer, T. K., & Harshman, R.
"Indexing by Latent Semantic Analysis."
Journal of the American Society for Information
Science, vol. 41, no. 6, pp. 391-407, 1990.

DOI:
https://doi.org/10.1002/%28SICI%291097-4571%28199009%2941%3A6%3C391%3A%3AAID-ASI1%3E3.0.CO%3B2-9

The publication details were checked against
the original publisher's bibliographic record.

Add this reference when introducing latent
semantic analysis in Section 3.10.

Suggested methodological sentence:

The TF-IDF representation was reduced using
100-dimensional truncated singular value
decomposition to construct a latent semantic
analysis representation.

Attach the final numbered citation for REF-LSA
to this sentence and retain the existing
scikit-learn reference [32] where appropriate.

Implementation documentation:

https://scikit-learn.org/1.4/modules/generated/sklearn.decomposition.TruncatedSVD.html

This documentation corresponds to the tested
scikit-learn 1.4.2 environment.

The implementation documentation may be
included as an additional software reference
if required by the final editor.

Do not assign a permanent bibliography number
until references from all members have been
consolidated.

The internal research artifacts, execution
logs, and SHA-256 manifests are supporting
evidence rather than new external publications.

## 4. Canonical Research Results

### RQ3

Previously processed unique expressions: 2664.
Accepted expressions: 2470.
Accepted coverage: 92.72%.
Ambiguous expressions: 80.
Unmapped expressions: 114.
Unknown expressions: 0.

Internal ESCO reference concepts: 13939.
Unique reference mappings: 13713.
Ambiguous reference mappings: 226.
Overall reference recovery: 100%.

Supplementary raw phrase occurrences: 200.
Accepted: 24 (12.00%).
Ambiguous: 5 (2.50%).
Unmapped: 171 (85.50%).
Unknown: 0.
Any candidate coverage: 14.50%.

LSA scored occurrences: 175.
LSA abstentions: 25.
Automated diagnostic QA: 37/37.

These populations and analytical units are
distinct and must not be merged.

### LinkedIn-ESCO

Original relationships: 878724.
Accepted relationships: 878640.
Excluded generic relationships: 84.
Distinct accepted concepts: 3350.

Historical validation jobs: 123849.
Corrected operational jobs: 123842.
Historical-only Unknown jobs: 7.

Corrected distinct recommended jobs: 5579.
Direct recommendation pairs: 12355.

Supplementary integration QA: 33/33.
Flagged diagnostic relationships: 53.

The ranking and downstream skill-gap evidence
snapshots remain distinct.

### RQ4

Evaluable pairs: 11990.
Unknown pairs: 365.
Evaluation coverage: 97.05%.

Total requirement records: 89825.
Matched: 17476 (19.46%).
Not Evidenced: 72308 (80.50%).
Requires Verification: 41 (0.05%).

Percentages are rounded independently.

Independent operational QA: 37/37.
Component-level unit tests: 87/87.
Synthetic reference cases: 13/13.
RQ4 technical QA: 18/18.
RQ4-specific unit tests: 30/30.

Synthetic Precision, Recall and F1: 0.75 each.

The 30 RQ4-specific tests are included in
the total of 87 component-level unit tests.

### Course Recommendations

Actionable priorities: 56805.
Covered priorities: 20849.
Uncovered priorities: 35956.
Approved mapping coverage: 36.70%.
Uncovered priority proportion: 63.30%.

Approved course-concept relationships: 161.
Approved distinct courses: 159.
Covered ESCO concepts in mapping register: 99.

Ranked resume-course recommendations: 22653.
Resumes receiving courses: 2464.
Average courses per receiving resume: 9.19.

Course-skill explanations: 22670.
Course-to-job traceability records: 44780.

One-skill recommendations: 22636.
Two-skill recommendations: 17.
Recommendations with more than two skills: 0.

Course recommendation and explanation counts
refer to different analytical units.

### Error Propagation

Included resumes: 90.
Fixed direct recommendation pairs: 450.
Evaluable pairs: 439.
Unknown pairs: 11.
Fixed requirement records: 3203.

Mean pair-level coverage:
Baseline: 21.46%.
C-only: 20.13%.
C+D: 12.25%.

Coverage reductions:
C-only: 1.33 percentage points.
C+D: 9.21 percentage points.

Course membership changed for eight resumes
under C-only and 37 resumes under C+D.

These results describe conditional sensitivity,
not confirmed semantic extraction errors.

## 5. Table Integration Register

Original table numbers refer to the
pre-integration report.

Section 4.5:
Retain original Tables 4.11-4.15.
Add three supplementary tables.

Section 4.6:
Update original Tables 4.16, 4.17, and 4.21.
Retain original Tables 4.18, 4.19, and 4.20.

Section 4.7.1:
Update original Tables 4.22 and 4.23.
Retain original Table 4.24.
Add two supplementary mapping tables.
The explanation reconciliation table is optional.

Section 4.9:
Update the relevant cells for Kavas et al.
in original Table 4.26.
Add two sensitivity experiment tables.

Update table numbering, captions, internal
references, and the List of Tables after merging
the contributions of all members.

Seven supplementary tables are proposed,
with one additional optional table.

Do not duplicate retained original tables.

## 6. Additional Cross-Component Integration Corrections

Section 4.2.3, original page 48:

Replace the historical count of 5577 distinct
recommended jobs with the corrected count of 5579.

Suggested replacement sentence:

All 5,579 distinct job identifiers appearing in
the corrected direct recommendations were present
in the validated job-skill dataset, confirming
complete identifier coverage for these
recommendations.

Retain the separate historical validation
population of 123,849 jobs and the corrected
operational population of 123,842 jobs.

Section 4.2.4, original page 49:

Reconcile statements concerning the original
pre-correction operational profiles with the
team-adopted corrected configuration.

Retain historical QA results only when their
scope is explicitly identified.

Do not substitute the AUD-10 integration checks
for the full-system data-lineage checks.

The final editor must verify the current
team-wide integration evidence.

Review all remaining references to:
- The adopted pre-correction operational snapshot.
- Historical operational counts.
- Career-transition outputs remaining fixed.
- Regeneration described solely as future work.
- Historical QA counts presented as current results.

Historical comparison passages must not be changed
through unrestricted search-and-replace.

## 7. Terminology and Presentation

Use ONET consistently in the report narrative.

Use the project name Nexora consistently with
the existing academic report.

Retain the original official reference names,
skill labels, and source identifiers.

Use the following evidence categories consistently:

Matched
Not Evidenced
Requires Verification
Unknown

Use evidence availability and mapping coverage
rather than semantic accuracy when discussing
technical normalization and operational coverage.

Use percentage points for differences between
percentage values.

Use course data quality score rather than
educational quality score.

Distinguish recommendation records,
explanation records, and traceability records.

Avoid unnecessary internal release labels in
the main academic narrative. Preserve exact
version identifiers in evidence documentation.

## 8. Reproducibility and Audit Limitations

The defined reproduction comparison covered
65 designated research output files:

15 byte-identical.
49 differing only in line-ending representation.
1 with documented configuration differences.
64 identical after line-ending normalization.
0 unresolved comparison differences.

Do not describe all 65 files as byte-identical.

The local operational replay reproduced
14/14 designated outputs after normalization
of line-ending representation.

The historical course-mapping strict verification
retained its original 19/21 result.

Five previously missing quality-score values
were subsequently reconciled with verified
source records.

The error-propagation reproduction used a
separate ZIP-member-path compatibility wrapper.

No original research artifacts were modified
to obtain reproduction agreement.

Section 3.14 should describe reproduction of
the designated skill-normalization diagnostic
outputs, rather than implying that every
historical skill-extraction and normalization
pipeline was regenerated end to end.

The historical LinkedIn-ESCO generation pipeline
was inspected at the source and saved-output
level, not completely regenerated.

The final reproduction archive passed
independent file-integrity validation.

Cross-machine execution and independent
semantic accuracy remain unestablished.

## 9. Audit Closeout Status

AUD-02:
Member operational regeneration and technical
validation completed.

AUD-03:
Local reproduction and evidence packaging
completed with documented limitations.

AUD-09:
Raw phrase computational evaluation and
exploratory semantic diagnostics completed.
Independent human semantic evaluation and
supervisor acceptance remain outstanding.

AUD-10:
Generation provenance, archived diagnostic
recount and cross-component verification
completed.
Independent semantic spot-check remains
outstanding.

AUD-11:
Approved mapping verification, coverage
documentation and quality-score source
reconciliation completed with the documented
historical strict-check limitations.

Course explanation record verification:
Completed within the historical and corrected
output scopes.

Error propagation:
Fixed-pair conditional sensitivity analysis
completed. No causal or independently
adjudicated semantic error claim.

Final report integration and supervisor
approval remain separate from this
member-component closeout.

## 10. Final Editor Checklist

- Integrate the six academic revision documents.
- Use the verified before-after metrics table.
- Reconcile revisions from all team members.
- Assign final supplementary table numbers.
- Update all internal table references.
- Update the List of Tables and Table of Contents.
- Consolidate new references and citation numbers.
- Preserve historical experimental scopes.
- Review final operational version statements.
- Confirm the scope of all QA claims.
- Preserve the remaining semantic limitations.
- Review the integrated Word and PDF documents.
- Verify the final report after formatting and pagination.
- Obtain the required team and supervisor approvals.

This review provides academic consistency and
integration instructions.

It does not establish that the final merged
Word or PDF report has already been validated.
