# Module 05 — Weight and Smoothing Sensitivity

Extract into the existing project root, merge src without replacing any previous files, and execute the single code cell in 05_Sensitivity_Analysis.ipynb. Modules 01 and 04 must have completed. The runtime manifest, sample manifest, Module 01 direct output fingerprint, and Module 04 proxy label fingerprint are verified before running.

## Method (AUD-07)
Fixed comparative cohort of 40 resume IDs, corrected v1.2 profiles and 123,842 operational jobs. Alpha = 0, 0.3, 0.5, 0.7, 0.9, 1; k = 1, 3, 5. Score = alpha*T + (1-alpha)*M/(J+k), with zero skill signal if evidence is unavailable. All 18 settings share the original title retrieval, threshold, candidate cap, tie-breaking and diversity controls. We reuse Module 01 scoring and Module 04 proxy rubric. Alpha=0 is title-pool-restricted ESCO reranking, not unrestricted retrieval.

Metrics: proxy Precision@5 (grades >=2, denominator 5), exponential-gain nDCG@5 and MRR@5, and mean observed skill coverage per resume, averaged across resumes with observed coverage. Both unjudged=0 and unjudged=3 are reported. The nDCG ideal ranking is computed from the union of all 18 settings per resume, shared across configurations. Therefore nDCG values are not directly comparable to the six-variant pool of Module 04; P@5 and skill coverage are directly comparable for the same ranked lists. No independent human relevance is claimed.

## Development test
Executed on the actual 40 comparative IDs, corrected resume profiles and full job universe in the development environment. All 18 checks passed, including original configuration keys and scores against independently recomputed Module 04 Hybrid results, and shared proxy labels against recomputed Module 04 labels. The user's run additionally verifies persisted actual Module 01 and Module 04 outputs and their lineage. Development results are evidence, not a substitute for the local run.

## Outputs
evaluation/weight_sensitivity/v1_2/: grid_rankings.csv, retrieval_status.csv, proxy_labels.csv, per_resume_metrics.csv, sensitivity_summary.csv, report_sensitivity_table.csv, qa.csv, summary.json, run_manifest.csv. There are 1,440 per-resume metric rows and 36 summary rows (18 settings x 2 scenarios). The primary report table uses unjudged=0. The original configuration is unchanged; any later parameter change requires a separate documented approval and downstream regeneration. The same proxy pool is used for within-grid comparisons, not as independent validation or as a held-out tuning test. Official release approval remains pending.
