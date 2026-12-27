# Known issues of the resume component (honest list)

| # | Issue | Effect | Status |
|---|---|---|---|
| 1 | Accuracy of skills, ESCO and O*NET mappings is not measured | Only consistency is shown | RQ2 is measured against the Primary-Annotated Reference on 120 resumes; human verification of the labels is declared, not established by the files. Mapping precision (100 / 120 / 190 review rows) is not measured: no further manual review by team decision |
| 2 | New uploaded resumes: jobs and dates need the HTML elements of the dataset | Plain text gives sections only (via 53 known headings), no jobs | Constraint, documented in Chapter 3 (3.7.1). Not validated |
| 3 | Education: only a level (6 labels) | No institution, field of study, or graduation date | Limitation |
| 4 | Company names are anonymized in the dataset (11,731 of 11,733 jobs) | Company is not usable | Dataset property |
| 5 | "Current" jobs end at 2017 | Experience of current jobs is relative, not exact | Dataset has no collection date |
| 6 | Heading not in the rules (for example "What I Know") goes to "other" | Its skills are not read from the skills section (they can still be spotted in other sections) | 42 sections in the corpus; add a rule only with evidence |
| 7 | 17.1% of accepted O*NET title uses share no word with the official title | Some are wrong (e.g. "engineering officer") | Listed for review (`official_overlap = 0`) |
| 8 | Coverage thresholds in notebook 9 were set after looking at the data (ESCO 20%, occupation 60%, category fit 70%) | They describe coverage, they are not achieved targets | Stated in the checks and in Chapter 4 |
| 9 | The team lookup of O*NET (Serene) does not reduce plurals | Used only as a helper where nothing else decided | Sent to Serene |
| 10 | Environment differs from the other components (Python 3.12.4 and pandas 3.0.2 here, Python 3.12.7 and pandas 2.2.2 in the report) | Reproducibility paragraph must state both | Coordinate with Serene |
