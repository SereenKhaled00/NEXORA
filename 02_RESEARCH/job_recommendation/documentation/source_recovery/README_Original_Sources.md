# NEXORA — recovered original upstream sources

Status: SOURCE_RECOVERED / FRESH_REPRODUCTION_PENDING. Four original notebooks supplied by Layan are preserved byte-for-byte. Their saved execution outputs and code were inspected; they have not been independently rerun here. No operational input, output or scoring setting was changed. LinkedIn–ONET mapping generation belongs to Sereen and is outside this package.

## LinkedIn–ESCO lineage
1. `Linkedin_Esco_Mapping.ipynb`: reads 123,849 historical LinkedIn jobs, 100,875 alias rows, 13,939 reference concepts. Removes ambiguous normalized aliases, short/unsafe aliases, selected false-positive aliases, and legal boilerplate; uses FlashText on normalized descriptions; groups by job and ESCO concept. Saved output: 909,180 rows (119,790 jobs, 3,355 concepts).
2. `Mapping_edit_final_confirmed (1).ipynb`: four refinement stages: 909,180 → 880,027 → 879,978 → 878,865 → 878,724. The original rules include historically manually reviewed application-process keep/remove cases; these are pre-existing rule inputs, not new independent manual evaluation. Final 878,724 rows, 119,626 jobs, 3,353 concepts. Seven saved critical checks pass.
3. Ranking retains the original relation snapshot; skill-gap accepted evidence excludes 84 generic Digital Competence Area relationships. AUD-10 automated textual/reference validation is not semantic precision and supervisor acceptance of this alternative remains pending.

## Related-occupation lineage
1. `Career_Related_Occupation_Support_edit.ipynb`: historical index, 83,698 rows.
2. `Career_Support_Conservative.ipynb.ipynb`: accepts 12,288 mappings, joins ONET related occupations and job ESCO profiles, applies mapping-priority ordering and top ten per occupation pair. Saved output 78,867 rows; 3,444 jobs, 13,137 occupation pairs. Preserved 78,528 exact rows, removed 5,170 ambiguous-high-confidence rows, added 339 manual-validated rows, zero shared rank changes.
3. The original conservative export is named `nexora_related_occupation_job_opportunities_conservative.csv`. The operational archive uses `nexora_related_occupation_job_opportunities_edit.csv` for a 78,867-row table, not the historical 83,698-row version. Counts/status distribution match the conservative notebook. Exact provenance from regeneration is not yet proved.

## Archive cross-check
Three archives (LAYAN_fINAL_PACKEG.zip, NEXORA_V2_Conservative_Portable_Fixed.zip, NEXORA_Operational_V2_OPTION_B_FINAL_CORRECTED_HANDOFF.zip) contain byte-identical confirmed ESCO relations and operational career index.
- Confirmed ESCO SHA-256: `f2986b597543496a6f99009df77449f1d256eeec98d7bc287d3038695dda676d`
- Operational career index SHA-256: `98a81dc1f7ff856b38690aa5a8c42023498b88889cb8113b7c455067640f8402`

## Next verification
Locate the exact historical inputs using input_inventory.csv. Preserve the 123,849-job historical extraction universe separately from the 123,842-job operational universe. Original career notebook uses hard-coded paths and file dialogs; original extraction notebook includes an installation cell. Execute only in isolated staging with copies, not on production folders. Record dependencies (including FlashText version if available), compare regenerated outputs against archived reference by keys, values, row order and hashes. If exact input recovery fails, document the scope of reproducibility. Do not overwrite previous outputs.
