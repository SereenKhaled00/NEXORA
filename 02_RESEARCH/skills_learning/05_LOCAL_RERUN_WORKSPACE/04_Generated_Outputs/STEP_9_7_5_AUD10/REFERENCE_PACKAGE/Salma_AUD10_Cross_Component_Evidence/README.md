# AUD-10 cross-component verification — Salma
Scope: original generation provenance, archived automated diagnostic recount, and exact integration with Salma's existing AUD-02 v1.2 inputs and outputs. No original data or mappings modified. No report prose prepared.

## Evidence
- Layan's original extraction and refinement notebooks inspected; stage counts are saved notebook outputs, not newly regenerated historical extraction.
- Selected 33 Layan manifest entries verified; this is not a full 199-entry delivery audit.
- The independent integration script passed 33/33 checks, including recount of 11 diagnostic metrics from 878,724 stored evidence rows, the 53 flagged keys, exact exclusion-set reconciliation, and accepted URI lists for all 123,849 Salma profiles. This recount is not a fresh text scan or a human semantic review.
- Layan's archived 12/12 QA is distinct from the new 33 integration checks.
- All 12,355 direct pair/rank and score fields agree with Salma's regenerated gap records.
- Seven historical-only jobs are Unknown and outside the runtime job universe.
- The historical summary.json field original_extraction_code=NOT_RECOVERED is an earlier status; notebooks are now present, but full historical regeneration remains unperformed.
- Manual semantic evaluation was not conducted; semantic precision is unavailable. Supervisor acceptance of automated-only AUD-10 remains pending. No flagged relation is automatically rejected.
- Preserve the four Layan handoff files separately. This package does not duplicate the large sources; the script reads the exact original archives and CSVs.

## Reproduction
Python 3.13.5, pandas 2.2.3. Run from the directory containing the script; change paths to your local copies. Example execution command from the verification environment:
```
python verify_aud10_integration.py --layan '/mnt/data/NEXORA_LAYAN_FINAL_DELIVERY_CANDIDATE_20261212_003309_770970(1).zip' --salma /mnt/data/Salma_AUD02_v1_2_Operational_Results_PRELIMINARY.zip --jobs '/mnt/data/job_esco_skill_profiles(2).csv' --concepts '/mnt/data/clean_skills(1).csv' --aliases /mnt/data/skill_alias_lookup.csv --maymona '/mnt/data/16_v1_2_FOR_TEAM(2).zip' --out /mnt/data/Salma_AUD10_Cross_Component_Evidence
```
`historical_generation_accounting.csv` records the notebook inspection; cell numbers are zero-based. `integration_checks.csv` and the log document the actual new run. `diagnostic_recount.csv` contains the full-population aggregate recount. `historical_only_jobs.csv` contains the seven scope differences.

## Status
Generation documentation verified at source-code/saved-output level; automated validation and integration verified; semantic spot-check and supervisor acceptance remain outstanding. Academic report edits deferred per team member's instruction.
