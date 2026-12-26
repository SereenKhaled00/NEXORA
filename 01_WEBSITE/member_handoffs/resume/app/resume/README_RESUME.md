# Resume Processing & Candidate Profile module (Maymona)

This is the Flask Blueprint `app/resume` for the NEXORA website. It provides:
- `/resume/upload`: the Resume Upload page.
- `/resume/profile`: the Candidate Profile page.
- The services behind both pages.

It follows the website task split (Maymona, sections 1–11) and uses the **approved Resume Processing engine v1.2** without changing any rule.

- Branch: `feature/resume-profile`
- Folder: `/app/resume`

## Files
| File | Role |
|---|---|
| `__init__.py` | Blueprint `resume_bp` (prefix `/resume`) and `init_resume(app)` |
| `routes.py` | Page routes and the actions behind every button; JSON contract at `/resume/api/profile` |
| `services.py` | Demo mode, External PDF mode, upload validation, warnings, Candidate Profile contract, temporary profile store |
| `parser_adapter.py` | Bridge to the engine: data paths, PDF text (PyMuPDF), engine call, Demo snapshot loader and snapshot hash check |
| `engine/nexora_resume/` | The approved v1.2 engine (copied from the audit package), with two additive changes (below) |
| `templates/resume/upload.html`, `profile.html` | The two pages; they extend the shared `base.html` |
| `static/resume/resume.css`, `resume.js` | Page styles (identity variables) and the upload interactions |
| `tests/test_resume.py`, `tests/test_resume_title.py`, `tests/conftest.py` | 60 tests; they write `TEST_REPORT.csv` (Test Case / Expected / Actual / Status) |

**Engine changes:** only two, both additive, and no extraction rule changed (`__version__ = "1.2.0+web.1"`):
1. The data folder can be given with `NEXORA_RESUME_DATA`, so there is no machine-specific path.
2. `build_profile(..., reference_date=None)` accepts the reference date per resume. The default is still 2017-12.

## Architecture and data flow
```
Upload page ──(PDF)──► routes.upload_post ─► services.external_profile
                                              ├─ validate_upload (no file / not PDF / empty / >10 MB)
                                              ├─ parser_adapter.extract_pdf_text (corrupt / encrypted / no pages / scanned)
                                              ├─ parser_adapter.build_external_profile → engine.build_profile (v1.2)
                                              ├─ operational resume–ESCO mapping decisions (Section 3.7.2)
                                              └─ warnings + Candidate Profile contract → ProfileStore (server memory)
Upload page ──(demo id)─► routes.demo_select ─► services.demo_profile ─► approved v1.2 snapshot (no re-extraction)
session: resume_id, input_mode, data_snapshot, profile_revision  (no resume text in cookies or logs)
Profile page ◄── routes.profile ◄── current_profile()   ·   JSON: /resume/api/profile (for Job Matching / Skills)
Profile page ──(title form, External only)─► routes.confirm_title ─► services.set_user_title (option B)
Find Job Matches ─► /jobs (Layan's blueprint, when registered), or a clear warning if there is no professional title or no accepted ESCO skill
```

## Candidate Profile contract (`candidate_profile/0.2`; final names are fixed by Sereen in the Shared Contract)
These are the 12 fields from the task split, plus `skills_status` and the option-B title fields (both adopted by the team), plus fields needed by Layan and Salma. The Shared Adapter (Sereen) converts names and types for each module, e.g. `accepted_esco_uris` → `esco_skill_uris` (JSON string) for Layan's engine; this module's output is not changed for that.

| Field | Type | Notes |
|---|---|---|
| `resume_id` | str | Original ID (Demo) or `ext_<12 hex>` (External). Always a string |
| `input_mode` | `"demo"` \| `"external"` | |
| `professional_title` | str \| null | **Effective matching title.** Rule of Section 3.6.1 (latest dated job title, otherwise the header title); for an uploaded PDF without an extracted title, the user-provided title |
| `title_source` | `"latest_job"` \| `"header_title"` \| `"user_provided"` \| null | |
| `extracted_professional_title` | str \| null | Automatic extraction only; never overwritten by user input |
| `user_provided_title` | str \| null | Entered by the user (External only); not extraction, not in RQ2, not evidence of skills, jobs, dates, current employment or ONET |
| `title_ready` | bool | An effective title exists. **Not** matching readiness: `usable_for_matching_final` is decided by the Platform (Sereen) |
| `profile_revision` | int | Starts at 1; +1 when the user title changes, so results of older revisions are discarded (managed by the Platform) |
| `latest_title` | str \| null | v1.2 tie-break rule |
| `extracted_skills` | list[str] | Before normalization |
| `education_level` | str \| null | doctorate, master, bachelor, associate or diploma_or_school |
| `employment_history` | list of {order, title, start_date, end_date, is_current, duration_months, date_status, end_date_source} | Empty for External |
| `experience_duration` | {total_years, experience_level, n_jobs_total, n_jobs_dated, has_current_job} \| null | |
| `summary` | str \| null | Never generated |
| `extraction_status` | `"complete"` \| `"partial"` \| `"limited"` | Automatic extraction only (a user title does not change it). limited = no extracted title or no accepted ESCO skill |
| `skills_status` | `"extracted"` \| `"no_accepted_esco"` \| `"none_extracted"` | extracted = ≥1 accepted ESCO skill; no_accepted_esco = skills found but none accepted; none_extracted = no skills found. No `partial` value (the parser cannot detect it). A failed extraction gives no profile (upload error) |
| `warnings` | list of {code, field, message} | |
| + `esco_skills`, `accepted_esco_uris`, `unresolved_skills` | | For Salma and Layan. Only accepted URIs go to matching |
| + `primary_occupation`, `usable_for_matching` (engine definition: model text + ≥1 accepted ESCO skill; independent of the title), `data_snapshot`, `reference_date`, `education_text`, `header_title`, `contract_version` | | |

Missing values are `null` in the contract and "Not available" on the page. They are never 0.

## Run (development, until Sereen's Starter Project is merged)
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements_resume.txt
.venv\Scripts\python dev_harness/run_dev.py --data <folder containing 02_FINAL_DATA/ and processed/> --port 5050
```
- `dev_harness/` is **temporary**: a bare app and a stand-in `base.html` with the agreed identity. It is not a separate project and is deleted at integration.
- Data are not in the repository. The folder must contain `02_FINAL_DATA/frozen_parameters`, `02_FINAL_DATA/reference_snapshot` and `processed/resume_profiles.csv`, `resume_jobs.csv`, `resume_esco_skills.csv` (official v1.2).
- The page shows the snapshot label "v1.2" only when the SHA-256 of `resume_profiles.csv` matches the approved file (`6e8e1465…028a5`).

## Integration into Sereen's application
```python
from app.resume import resume_bp, init_resume
app.config["RESUME_DATA_DIR"] = "<unified data folder>"   # + optional RESUME_SNAPSHOT_DIR, RESUME_RETENTION_SECONDS
init_resume(app)
app.register_blueprint(resume_bp)
```
- The templates expect `base.html` with the blocks `title`, `head`, `content` and `scripts`.
- The colours are read from `--nx-navy`, `--nx-gold`, `--nx-emerald`, `--nx-bg` and `--nx-card`, with the agreed values as fallbacks.
- Session keys used: `resume_id`, `input_mode`, `data_snapshot` and `profile_revision` (adopted; managed by the Platform).
- Option B is on by default (`services.USER_TITLE_DEFAULT = True`); `app.config["RESUME_USER_TITLE_ENABLED"] = False` turns it off.
- This module never sets `usable_for_matching_final`. Its Find Job Matches button only applies the original rule kept by the team (an effective title and `usable_for_matching`); the Platform makes the final readiness decision.
- **To set in the shared app (Sereen):** `MAX_CONTENT_LENGTH` (e.g. 10 MB + margin) so oversized uploads are refused before they are read into memory, and CSRF protection for the POST forms (upload, demo, title, reset, find-jobs). Neither is set by this module, because both are application-wide settings.
- `ProfileStore` is temporary. It is replaced by her server-side session store.

## Tests
```
set NEXORA_RESUME_DATA_DIR=<data folder>
python -m pytest app/resume/tests -q
```
Result: **60 passed** (31 module tests + 29 tests for option B, skills_status, Find Job Matches checks and the education display) with Python 3.12.4, numpy 1.26.4, pandas 2.2.2 and pytest 8.3.4. The report is in `tests/TEST_REPORT.csv`.

Cases covered (task split §8 plus the §3 error cases):
- **Demo:** all 8 Demo resumes match the snapshot.
- **External:** a valid text PDF; invalid files (not a PDF, renamed text, empty, larger than 10 MB, damaged, encrypted, scanned, no file chosen).
- **Missing fields:** no summary, no professional title (job matching blocked), no extractable skills or ESCO skills.
- **Work experience:** many jobs; recovered, reversed and hyphen dates; the v1.2 date fix and tie-break.
- **Isolation:** no carry-over between resumes, isolated sessions, Upload Another Resume.
- **Readiness:** contract readiness for the other modules, protected profile page, unknown demo ID.
- **Option B:** on by default, can be switched off, validation (empty, spaces, too long, HTML/JS, non-English, symbols; C++ Developer and R&D Engineer accepted), revision change, Demo protection, no carry-over to a new resume.
- **skills_status:** all three values for uploaded PDFs, Demo values follow the snapshot, unchanged by the title.
- **Find Job Matches:** blocked with a clear reason when there is no title or no accepted ESCO skill (e.g. Demo 25953797, one of the 5 resumes without recommendations in the research outputs); a user title does not unblock a profile without ESCO skills.

## Limitations (documented, not hidden)
1. **Employment history from PDFs.** It is not extracted from uploaded PDFs. The validated job and date extraction depends on the structured HTML of the Kaggle dataset (Sections 3.7.1 and 4.4). External profiles therefore show employment history, dates and experience as "Not available", with a warning. Nothing is guessed.
2. **Professional title from PDFs.** It is not extracted either, because the approved header-title rule reads the HTML header block (0% over the 2,481 dataset PDFs). With option B the user enters their current or most recent title; it is labelled "User-provided" and the extraction warning stays.
3. **Scanned PDFs.** These are rejected; OCR is not part of the approved pipeline.
4. **Fields that work for PDFs.** Summary, skills, ESCO normalization and education level do work for PDFs, through the approved PDF-fallback section rules. Quality depends on the PDF using the usual section headings (`docs/external_example`).
5. **Over-extraction.** Skill extraction has the over-extraction documented in RQ2 (precision 0.254). Generic phrases such as "experienced" can appear among the extracted skills; only accepted ESCO links are passed on.
6. **Education text display.** On the page, separator-only lines (":", ",", "-") are joined to the neighbouring lines for readability; `education_text` in the contract stays exactly as extracted.
7. **Profile storage.** External profiles are kept in server memory for at most 1 hour (or until "Upload Another Resume"). The PDF file itself is not saved. For files above 500 KB, the web framework may use a temporary file while receiving the upload.

## Team decisions (adopted by Sereen after the compatibility review)
1. **Option B adopted** as a website design decision: user-provided title, `title_source = "user_provided"`, extracted / user-provided / effective title kept separate. Parser v1.2 unchanged; no job title, history, dates, current employment or ONET is invented; manual input is not extraction and not in RQ2. Final technical approval after the integration tests.
2. **`skills_status`** adopted with three values (no `partial`). Failed or partial extraction stays documented in `extraction_status` and the warnings. One shared list of accepted ESCO URIs for Maymona, Layan and Salma (no second normalization).
3. **Matching readiness** (`usable_for_matching_final`) is decided by the Platform, keeping the original eligibility rules plus a valid title; never set to True just because a title was entered.
4. **`profile_revision`** added to the Session Context and managed by the Platform; results of an older revision are not accepted.
5. **Career Exploration** conditions unchanged; a user title is not evidence of a current job or an ONET mapping.

## Open points
1. **Shared Contract** final names, types and missing-value format: Sereen (Shared Adapter).
2. **ESCO normalization.** The External mode uses the operational resume–ESCO mapping (the same one that built the Demo profiles); Salma uses `accepted_esco_uris` as they are.
3. **Reference date for uploads.** The upload month is passed to the engine (documented AUD-08 decision). It has no effect today, because no jobs are extracted from PDFs.
4. **Integration tests** (Sereen): Demo regression, External PDF end-to-end, no stale results after a title change.