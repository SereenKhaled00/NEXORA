# Documented example: an external resume (task split §6 and §10, Defense Question 5)

- **Input:** `SYNTHETIC_EXTERNAL_RESUME.pdf`. This is a **synthetic test resume written for this test; it is not a real person**. One page, a text PDF, with the usual headings (Summary, Experience, Skills, Education).
- **Run:** through the real upload route (`/resume/upload`), with the approved engine v1.2 and Python 3.12.4 / numpy 1.26.4 / pandas 2.2.2.
- **Output:** `EXTERNAL_PROFILE_BEFORE_TITLE.json`, `EXTERNAL_PROFILE_AFTER_USER_TITLE.json` (option B, adopted) and `EXTERNAL_PROFILE_PAGE.html`.
- **skills_status:** `extracted` before and after the title (the title does not change skill evidence).

| Field | In the PDF | Extracted | Works? |
|---|---|---|---|
| Summary | 2 lines under "Summary" | Both lines, exactly | ✅ |
| Education level | "Bachelor of Science in Statistics, 2018" | bachelor (and the text) | ✅ |
| Extracted skills | 8 listed skills and narrative text | 12 expressions: all 8 listed skills (sql, python, microsoft excel, power bi, data analysis, data quality, project management, communication) plus 4 phrases from the narrative text ("experienced", "focus", "and excel", "data analyst") | ✅ with known over-extraction |
| ESCO skills (accepted) | — | 7 concepts: Python (computer programming), SQL, communication, data visualisation software, project management, statistics, use spreadsheets software | ✅ |
| Not accepted | — | 5 expressions marked Unmapped (e.g. "data quality", "experienced"); none forced into a concept | ✅ |
| Professional title | "Operations Data Analyst" (second line) | **Not available.** The approved header-title rule reads the HTML header only | ❌ (limitation) |
| Employment history / dates | 2 jobs with "MM/YYYY - Current/MM/YYYY" | **Not available**, with a warning. Job and date extraction depends on the dataset HTML; nothing is guessed | ❌ (limitation, by design) |
| Experience duration | — | Not available | ❌ (follows from the row above) |
| Status | — | `limited`: no title, so not usable for job matching; Find Job Matches shows a warning | ✅ correct behaviour |

**Conclusion for Defense Question 5:**
- For a new PDF, the system reliably extracts the summary, skills (with ESCO normalization) and education.
- It does **not** extract employment history, dates or the professional title. It says so explicitly instead of inventing values.
- With option B (adopted), the user enters their current or most recent title. It is labelled "User-provided", the extraction warning stays, and `extraction_status` stays `limited`. Employment history and dates stay "Not available"; extracting them from PDFs would need a new method, evaluated separately.
