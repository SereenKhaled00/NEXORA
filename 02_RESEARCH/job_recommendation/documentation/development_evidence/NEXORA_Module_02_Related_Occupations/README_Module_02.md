# Module 02 — Related-Occupation Exploration

Extract into the project root alongside Modules 00 and 01. Keep previous files intact. Run `02_Related_Occupation_Exploration.ipynb` from the root using the original Python kernel.

## Provenance and method
- Original operational archive: `02_Inputs/nexora_related_occupation_job_opportunities_edit.csv` (78,867 rows); unchanged occupation-level index.
- ONET reference: `data/reference/related_occupations_master.csv` (18,460 relationships), included from the original team library.
- Resume-level selection reconstructed from historical outputs and tested on the entire historical corpus: 1,775 rows, 355 resumes; 16/16 exact comparisons and 13/13 structural checks. Source reconciliation: 10/10.
- Eligible profiles must have usable-for-matching status, a current job, an occupation source of `latest_job`, and a nonempty primary ONET code. Restrict to Primary-Short then Primary-Long, ascending numeric relatedness index and opportunity rank, job ID as deterministic tie-break. Exclude direct pairs before selection; cap two per related occupation and normalized title, and five total. These rules reproduce the historical output, but the original generator was not recovered, so equivalence on unseen cases is not established.
- The archived occupation-level index is independently checked for correct ONET relations, accepted job mappings, title consistency and duplicate keys. Its upstream construction and ranking logic are not reproduced; this is a remaining AUD-03 provenance gap. The fixed index does not depend on resume processing.
- Corrected generation reads the manifest-verified v1.2 runtime profiles and actual Module 01 direct recommendations. It does not reuse historical resume-level transitions. Corrected counts are not prespecified. Eligibility remains unverified for every output.

## Outputs
`outputs/related_occupations/v1_2/`: career_opportunities.csv, career_status.csv, career_impact_per_resume.csv, structural_qa.csv, output_statistics.json, run_manifest.csv. Historical reproduction evidence under `validation/career_baseline/`, source checks under `validation/career_source_qa.csv`.

Formal adoption remains pending until the team approves the corrected release.
