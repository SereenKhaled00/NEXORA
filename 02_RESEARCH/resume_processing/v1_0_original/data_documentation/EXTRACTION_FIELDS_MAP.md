# What is extracted, how, and where it is stored (Task 2)

Every extracted value is stored under the `ID` of its resume. All rules are in `01_FINAL_CODE/nexora_resume/`; the notebooks apply the same rules to the whole dataset.

| Field | Source in the resume | Rule (module) | Stored as (profile column) | Coverage (2,481 resumes) |
|---|---|---|---|---|
| Cleaned text | CSV text (PDF text only if the CSV is empty) | NFKC, unify bullets/dashes, remove control characters, mask email/link/phone (`text_cleaning`) | `normalized_resume`, `model_resume` | 100% |
| Header / candidate title | first untitled HTML block, first line | `sections` | `header_title` | non-empty in 2,469 (header blocks) |
| Professional summary | section whose heading matches the summary rules | heading rules, 11 canonical sections (`sections`) | `summary_section` | 90.0% |
| Skills | skills section (explicit) + longest-match scan of summary, skills, experience, accomplishments (spotted) | `skills` with frozen vocabulary of 100,616 terms | `skills_extracted`, `n_skills_extracted` | 100% (mean 64.4 per resume) |
| Education | education section text; highest level by keywords | `sections`, `profile_builder.education_level` | `education_section`, `education_level`, `education_level_num` | section 99.1%, level known 92.3% |
| Work experience (jobs) | HTML job blocks (title, company, dates, description) | `experience.parse_jobs` | table `resume_jobs` (one row per job); counts in profile (`n_jobs_total`, `n_jobs_dated`) | 11,733 jobs; 2,476 resumes with jobs |
| Job titles | `.jobtitle` element, normalized | `experience.norm_title` | `resume_jobs.title_raw`, `title_norm`; `latest_title`, `latest_title_norm` | 11,455 of 11,733 titles ok (165 empty, 113 longer than 8 words) |
| Dates / employment information | `.jobdates` elements | `parse_date` (month-year, MM/YYYY, year, "Current"); reference year 2017 for current jobs; status per job | `resume_jobs.start_year/end_year/is_current/date_status`; `total_experience_years` (overlaps merged), `experience_level`, `has_current_job`, `experience_status` | 11,421 jobs (97.3%) with valid dates; 2,455 resumes with valid experience |
| Company | `.companyname` | kept, but anonymized in the data ("Company Name") | `resume_jobs.company` | not usable: 11,731 of 11,733 masked |
| ESCO skills | extracted skills | 6 mapping stages (`esco_mapping`) | `esco_skills`, `esco_skill_uris`, `n_esco_skills` | 2,476 resumes |
| O*NET occupation | job titles | 6 mapping stages (`onet_mapping`) | `primary_onet_soc`, `primary_onet_title`, `primary_job_zone`, `occupation_source` | 1,647 resumes |

## Not extracted (stated as limits)
- Education institution, field of study, graduation date.
- Company names (anonymized in the dataset).
- Jobs and dates from a resume that has no HTML job elements (e.g. a new uploaded PDF): only sections can be found, through the 53 known headings. Not validated.

## How the link to the right resume is kept
All tables are keyed by `ID` (text, never converted to a number). The builder returns the same `ID` it received, and the regression test compares 2,481 profiles by ID.
