# STEP 12.5.2 — Skills UI audit
Presentation-only changes in skills.py, skills.html and salma.css. No changes to the research mapper, scoring, ranking, skill-gap or course algorithms.
- Original recommendation score shown without rounding or substitution; missing score is N/A (mock has no score).
- Accepted job requirement count from pair summary. Distribution uses the original classification counts, not filtered rows; unavailable evidence produces no chart.
- CSS segmented distribution chart is a standalone implementation; shared chart integration remains pending.
- Evidence references shown only if supplied; no resume quotation or candidate-specific reference invented. ESCO preferred label and URI are displayed.
- Learning link goes to resume-level recommendations; job-specific filtering is planned for STEP 12.5.3.
- Tested in isolated copy with STEP 12.5.1 applied: 10/10 new tests, 12/12 Skills tests, 18/18 Runtime tests passed including Flask routes. Local Windows environment regression remains required.
- Rebuild staged hashes and final handoff only after completing the full audit.
