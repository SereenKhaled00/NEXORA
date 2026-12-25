# Data requirements

Use the original approved source snapshots. Obtain authorized access to the preserved ONET reference and LinkedIn source packages before running the notebooks. Do not substitute newer data releases when reproducing reported results.

## Component root

Place the original Excel inputs alongside the preprocessing notebooks: Abilities.xlsx, Education.xlsx, Emerging Tasks.xlsx, Job Titles.xlsx, Job Zones.xlsx, Knowledge.xlsx, Occupation Data.xlsx, Related Occupations.xlsx, Software Skills.xlsx, Task Statements.xlsx, Training and Experience.xlsx, Work Activities.xlsx, Work Context.xlsx and Work Styles.xlsx.

Run preprocessing to generate the canonical cleaned CSVs. Retain any required historical filename aliases. Run the root integration notebook to produce the occupational tables under `Integration/`.

## Integration directory

The matching notebooks require the generated occupational tables and title lookups, plus the preserved `final_job_dataset.csv` and `linkedin_onet_job_mapping.csv` inputs. The Unified notebook also references these frozen historical review files by name:

- `layan_only_manual_validation_90_restored.csv`
- `layan_suspicious_jobs_manual_review_84_final_20261114_144142_620649.csv`
- `linkedin_onet_validation_final_4717_20261114_144549_984388.csv`
- `GP2_manual_review_reconciled_162_20261119_175401_292063.csv`

Preserve filenames and directory structure. Run in an isolated working copy with sufficient disk space; notebooks generate large files and may overwrite working outputs.

## Approved reference packages

- `NEXORA_GP2_ONET_Final_Audit_Approved_Release_20261119.zip`
- `NEXORA_GP2_Final_Confirmed_Release_20261119(1).zip`
- `NEXORA_GP2_73_Mappings_Independent_Content_Audit(2).xlsx`
- `NEXORA_GP2_Final_QA_Approval_20261119_v2(1).md`

These are reference artifacts, not automatically public repository contents. Distribute restricted data separately through authorized channels. This guide does not grant permission to redistribute source data.
