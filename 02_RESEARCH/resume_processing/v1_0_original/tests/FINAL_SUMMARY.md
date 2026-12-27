> Copy of quality/FINAL_SUMMARY.md written by notebook 9. The three "sample reviewed by hand" lines are warnings: those manual reviews were not done. The quality/ folder is in the full project, not in this package.

# Resume data: final validation summary

- Profiles: 2481 (one per CV). Usable for matching: 2476.
- Checks: 37 passed, 0 failed, 3 warnings.
- Privacy: 0 email, link or phone leaks in 20 text columns.
- Ready for the matching stage: yes.

## Limits to state honestly
- skills: sample reviewed by hand
- esco: sample reviewed by hand
- onet: sample reviewed by hand

## Known coverage limits (targets set after looking at the data)
- ESCO covers 24% of skill mentions (ESCO has no names for generic words such as sales or research), but 95% of CVs have 5 or more ESCO skills.
- 66% of CVs have a specific O*NET occupation and 75% have at least an occupation family.
- The occupation fits the CV category in 73% of CVs that have one (categories such as ADVOCATE and AGRICULTURE are mixed).

## Where to look
- quality/final_validation_checks.csv: every check with its result.
- quality/data_dictionary.csv: meaning of each profile column.
- quality/*_review_sample.csv: fill is_correct to measure precision.