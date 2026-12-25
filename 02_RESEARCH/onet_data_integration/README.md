# NEXORA — ONET Data Processing and Integration

This research component prepares occupational reference data and integrates LinkedIn job postings with ONET occupational information. It includes preprocessing, occupational table integration, title normalization, matching and manual-review reconciliation.

## Execution order

1. Run the 14 preprocessing notebooks in the repository component root, using the corresponding source Excel files.
2. Run `Integration.ipynb` from the component root.
3. From the `Integration/` directory, run `Job_Title_Normalization.ipynb`, followed by `LinkedIn_ONET_Integration.ipynb` and `LinkedIn_ONET_Unified_Integration.ipynb`.

Use a fresh kernel for each notebook. See [data requirements](DATA_REQUIREMENTS.md) before execution and [validation evidence](VALIDATION_REPORT.md) for the scope of verification. The tested research environment used Python 3.12.7. Install the listed dependencies in a separate research environment, not the website environment.

The approved conservative occupational mapping is a preserved reference release: 12,288 accepted mappings across 123,842 jobs. The Unified notebook includes historical review reconciliation and preparation of 73 cases for approval; the approved reference contains 65 accepted manual cases and eight HOLD cases. Verification of the approved release is distinct from regenerating it end to end.

The notebooks retain saved execution outputs. Access to source data and any embedded source excerpts must be authorized before repository distribution.
