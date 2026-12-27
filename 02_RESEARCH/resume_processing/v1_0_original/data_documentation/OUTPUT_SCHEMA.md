# Resume Processing: output schema (Maymona)

**Resume key.** Every table is keyed by the resume identifier, a **string** of digits (for example `"10001727"`), never a number (to keep leading digits safe). It is `ID` in the profile table and in the notebook outputs, and `resume_id` in the team-format file `resume_esco_skill_profiles`. Proposal: freeze the name **`resume_id`** for the integration, and treat `ID` in the profile table as the same field (a one-line rename in an adapter). The identifier is unique: 2,481 profiles, taken from the 2,484 source resumes after removing 1 empty and 2 duplicate resumes.

**Candidate Profile.** One profile per resume, produced by `nexora_resume.build_profile(...)` (49 fields: 43 in the notebook table `resume_profiles` and 6 builder-only). `usable_for_matching` is the flag for the matching stage (true for 2,476 of 2,481: text not empty and at least one accepted ESCO skill). Column `empty_or_null_share` is the share of the 2,481 profiles where the value is empty or null.

| position | column | type | empty_or_null_share | source | meaning |
|---|---|---|---|---|---|
| 1 | ID | string | 0.0 | notebooks + builder | Resume identifier (links CSV row and PDF file name) |
| 2 | Category | string | 0.0 | notebooks + builder | Profession label of the CV (descriptive only, never used for matching) |
| 3 | source_used | string | 0.0 | notebooks + builder | Which text was the main one: csv, or pdf_fallback |
| 4 | header_title | string | 0.0048 | notebooks + builder | First line of the CV (the CV's own job title) |
| 5 | summary_section | string | 0.1 | notebooks + builder | Text of the summary / profile section |
| 6 | skills_section | string | 0.0093 | notebooks + builder | Text of the skills / highlights section |
| 7 | experience_section | string | 0.0012 | notebooks + builder | Text of the experience section |
| 8 | education_section | string | 0.0093 | notebooks + builder | Text of the education section |
| 9 | education_level | string | 0.0 | notebooks + builder | Highest degree found: doctorate, master, bachelor, associate, diploma_or_school, unknown |
| 10 | education_level_num | integer | 0.0 | notebooks + builder | Same as a number 0 to 5 |
| 11 | normalized_resume | string | 0.0 | notebooks + builder | Lowercase clean text with contacts masked |
| 12 | model_resume | string | 0.0 | notebooks + builder | Lowercase text without punctuation, for TF-IDF |
| 13 | skills_extracted | array<string> | 0.0 | notebooks + builder | All skills found (explicit + spotted), normalized |
| 14 | n_skills_extracted | integer | 0.0 | notebooks + builder | Number of extracted skills |
| 15 | n_esco_skills | integer | 0.0 | notebooks + builder | Number of skills mapped to ESCO |
| 16 | esco_skill_uris | array<string> | 0.0 | notebooks + builder | ESCO skill URIs (same order as esco_skills) |
| 17 | esco_skills | array<string> | 0.0 | notebooks + builder | Official ESCO skill names |
| 18 | total_experience_years | number | 0.0105 | notebooks + builder | Total years of experience (overlaps merged) |
| 19 | experience_level | string | 0.0 | notebooks + builder | entry, junior, mid, senior, expert or unknown |
| 20 | n_jobs_total | integer | 0.0 | notebooks + builder | Number of jobs found |
| 21 | n_jobs_dated | integer | 0.0105 | notebooks + builder | Jobs with valid dates |
| 22 | has_current_job | boolean | 0.0105 | notebooks + builder | At least one job marked Current |
| 23 | latest_title | string | 0.0238 | notebooks + builder | Title of the most recent job |
| 24 | latest_title_norm | string | 0.0238 | notebooks + builder | Same, normalized |
| 25 | experience_status | string | 0.0 | notebooks + builder | ok, jobs_without_valid_dates or no_jobs_found |
| 26 | primary_onet_soc | string | 0.3362 | notebooks + builder | O*NET occupation code chosen for the CV |
| 27 | primary_onet_title | string | 0.3362 | notebooks + builder | Official title of that occupation |
| 28 | primary_job_zone | number (whole numbers 1-5) | 0.3543 | notebooks + builder | Job Zone 1 to 5 of that occupation (preparation needed) |
| 29 | occupation_source | string | 0.0 | notebooks + builder | latest_job, header_title, most_frequent_job or none |
| 30 | distinct_onet_socs | string | 0.337 | notebooks + builder | All occupation codes found in the jobs of the CV |
| 31 | share_jobs_mapped | number | 0.002 | notebooks + builder | Share of the CV's jobs that got an occupation |
| 32 | primary_onet_group | string | 0.2519 | notebooks + builder | Occupation family: first 2 digits of the O*NET code (11 Management ... 55 Military) |
| 33 | primary_onet_group_title | string | 0.2519 | notebooks + builder | Name of that occupation family |
| 34 | group_source | string | 0.0 | notebooks + builder | from_occupation, ambiguous_title_one_family or none |
| 35 | has_summary | boolean | 0.0 | notebooks + builder | Part filled: summary |
| 36 | has_skills | boolean | 0.0 | notebooks + builder | Part filled: skills |
| 37 | has_esco_skills | boolean | 0.0 | notebooks + builder | Part filled: ESCO skills |
| 38 | has_experience | boolean | 0.0 | notebooks + builder | Part filled: experience with valid dates |
| 39 | has_occupation | boolean | 0.0 | notebooks + builder | Part filled: O*NET occupation |
| 40 | has_education | boolean | 0.0 | notebooks + builder | Part filled: education level |
| 41 | profile_completeness | number | 0.0 | notebooks + builder | Share of the 6 parts that are filled (0 to 1) |
| 42 | profile_status | string | 0.0 | notebooks + builder | complete, partial or weak |
| 43 | usable_for_matching | boolean | 0.0 | notebooks + builder | True when the CV has a text and at least one ESCO skill |
| 44 | cleaned_text | string | 0.0 | builder only | Builder only: cleaned text (case kept, contacts masked) |
| 45 | candidate_title | string | 0.0 | builder only | Builder only: title of the candidate = latest job title, else header title (default rule; Recommendation V2 may choose another) |
| 46 | candidate_title_source | string | 0.0 | builder only | Builder only: latest_job, header_title or none |
| 47 | processing_notes | string | 0.0 | builder only | Builder only: no_text / no_sections_found / no_html_jobs_not_extracted (what was missing) |
| 48 | section_route | string | 0.0 | builder only | Builder only: html, pdf_fallback or none |
| 49 | contacts_masked | object | 0.0 | builder only | Builder only: number of masked email / url / phone |

## Related tables

### `resume_esco_skills` : one row per (resume, accepted ESCO skill); 32,099 rows; key: ID + conceptUri

| column | type |
|---|---|
| ID | string |
| conceptUri | string |
| canonical_skill | string |
| skillType | string |
| reuseLevel | string |
| matched_from | string |
| method | string |
| best_score | number |
| routes | string |
| sections | string |
| mentions | integer |
| esco_broader | string |
### `resume_esco_skill_profiles` : one row per (resume, accepted ESCO skill), team column format; 32,099 rows; key: resume_id + final_concept_uri

| column | type |
|---|---|
| resume_esco_skill_id | string |
| resume_id | string |
| final_concept_uri | string |
| final_esco_skill | string |
| skill_type | string |
| reuse_level | string |
| representative_resume_skill_text | string |
| accepted_skill_record_count | integer |
| accepted_candidate_count | integer |
| accepted_skill_occurrence_count | integer |
| structure_type_count | integer |
| extraction_strategy_count | integer |
| mapping_method_count | integer |
| mapping_confidence_count | integer |
### `resume_onet_titles` : one row per resume; 2,481 rows; key: ID

| column | type |
|---|---|
| ID | string |
| Category | string |
| header_title_norm | string |
| header_onet_soc | string |
| header_onet_title | string |
| latest_title_norm | string |
| latest_onet_soc | string |
| latest_onet_title | string |
| n_jobs | integer |
| n_jobs_mapped | integer |
| distinct_onet_socs | string |
| primary_onet_soc | string |
| primary_onet_title | string |
| primary_job_zone | number |
| primary_source | string |
| primary_onet_group | string |
| primary_onet_group_title | string |
| group_source | string |
| share_jobs_mapped | number |
### `resume_jobs_onet` : one row per job of a resume; 11,733 rows; key: ID + job_order

| column | type |
|---|---|
| ID | string |
| job_order | integer |
| title_raw | string |
| title_norm | string |
| date_status | string |
| end_year | number |
| start_year | number |
| is_current | boolean |
| onet_soc_code | string |
| official_occupation_title | string |
| match_status | string |
| match_score | number |
| mapping_accepted | boolean |
| job_zone | number |

## Example profile (one resume of the sample; long texts replaced by their length, lists shortened)

```json
{
  "ID": "23617240",
  "Category": "HEALTHCARE",
  "source_used": "csv",
  "header_title": "HEALTHCARE",
  "summary_section": "<text, 2,185 characters>",
  "skills_section": "<text, 475 characters>",
  "experience_section": "<text, 3,958 characters>",
  "education_section": "<text, 393 characters>",
  "education_level": "bachelor",
  "education_level_num": 3,
  "normalized_resume": "<text, 9,732 characters>",
  "model_resume": "<text, 9,484 characters>",
  "skills_extracted": [
    "abbott",
    "act",
    "acute care",
    "ada",
    "audits",
    "... (95 items)"
  ],
  "n_skills_extracted": 95,
  "n_esco_skills": 26,
  "esco_skill_uris": [
    "http://data.europa.eu/esco/skill/9b9244b4-6f62-4834-839b-19e9eba0a407",
    "http://data.europa.eu/esco/skill/045f71e6-0699-4169-8a54-9c6b96f3174d",
    "http://data.europa.eu/esco/skill/9e84a506-df06-4be3-874a-fa01293e3dd5",
    "http://data.europa.eu/esco/skill/7bb01a18-4637-4535-ba18-258f48f705b8",
    "http://data.europa.eu/esco/skill/b618584f-6bdf-4d8f-89a7-f28c2c95afc2",
    "... (26 items)"
  ],
  "esco_skills": [
    "acute care",
    "advise others",
    "business processes",
    "clean rooms",
    "comply with regulations",
    "... (26 items)"
  ],
  "total_experience_years": 1.0,
  "experience_level": "entry",
  "n_jobs_total": 1,
  "n_jobs_dated": 1,
  "has_current_job": false,
  "latest_title": "Healthcare",
  "latest_title_norm": "healthcare",
  "experience_status": "ok",
  "primary_onet_soc": null,
  "primary_onet_title": null,
  "primary_job_zone": null,
  "occupation_source": "none",
  "distinct_onet_socs": "",
  "share_jobs_mapped": 0.0,
  "primary_onet_group": null,
  "primary_onet_group_title": null,
  "group_source": "none",
  "has_summary": true,
  "has_skills": true,
  "has_esco_skills": true,
  "has_experience": true,
  "has_occupation": false,
  "has_education": true,
  "profile_completeness": 0.833,
  "profile_status": "partial",
  "usable_for_matching": true,
  "cleaned_text": "<text, 9,732 characters>",
  "candidate_title": "Healthcare",
  "candidate_title_source": "latest_job",
  "processing_notes": "",
  "section_route": "html",
  "contacts_masked": {
    "email": 0,
    "url": 0,
    "phone": 0
  }
}
```

Notes: lists (`skills_extracted`, `esco_skills`, `esco_skill_uris`) are real JSON arrays in the `.jsonl` / `.parquet` files and are joined with ` | ` in the `.csv` files; `esco_skills` and `esco_skill_uris` have the same order. Contacts (email, link, phone) are masked in all text columns.
