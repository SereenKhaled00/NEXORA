# NEXORA — Module 01: Hybrid Recommendation Engine

## Installation and execution
Extract this archive into the existing project root, next to `00_Data_Preparation_and_Validation.ipynb`. Merge the `src` folder, preserving unrelated files. Do not overwrite data or configuration. Open `01_Hybrid_Recommendation_Engine.ipynb` from the project root using the same Python kernel as module 00. Run the three code cells in order. Stop at any error or failed assertion. Never bypass the historical reproduction gate.

## Reproducibility
The implementation preserves original title retrieval, fallback rules, TF-IDF parameters, deterministic sorting, title-diversity caps, smoothed skill scoring and evidence serialization. The historical operational archive is the baseline, not the frozen comparative experiment. Module 00's 14 registered runtime files must retain their recorded hashes. This package does not change any data source, parameter or release status. The included sample test compares the first 20 historical eligible resumes and all four historical zero-recommendation cases against the historical archive, using the complete 123,842-job retrieval index. All 37 comparison checks passed in the preparation environment (NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0); the full local check is mandatory, since the user's environment differs.

## Outputs
- `validation/engine_baseline/`: regenerated historical CSVs and comparison and structural QA.
- `validation/corrected_engine_structural_qa.csv`: corrected generation structural checks.
- `outputs/direct_recommendations/v1_2/`: direct recommendations, operational skill evidence, status, statistics, run manifest.

The corrected results remain pending team approval. No corrected result counts are prespecified. AUD-10 semantic audit and Salma's independent skill-gap evaluation remain outside this module. Historical versus corrected impact analysis is a downstream evaluation step.
