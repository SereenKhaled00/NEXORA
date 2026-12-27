# Technical Compatibility Review: External PDF Mode and the user-provided title (option B)

**Maymona, Resume Processing & Candidate Profile.** This answers "ملاحظات مهمه للويبسايت", part 2 (Sereen's questions 1–10 and the 13 requested items).

Scope rules followed:
- No research code was changed: parser v1.2, RQ2 and the Demo profiles are untouched.
- No research run was repeated.
- Option B is implemented only as a **prototype inside the Resume module**, behind a switch (`RESUME_USER_TITLE_ENABLED`, **off by default**). The shared contract is not changed until the team decides.

> **Status update (after the team decision).** Sereen adopted option B as a website design decision, and adopted `skills_status` (`extracted` / `no_accepted_esco` / `none_extracted`, no `partial`). Option B is now **on by default** in this module (`services.USER_TITLE_DEFAULT = True`; it can still be switched off with `RESUME_USER_TITLE_ENABLED = False`). `skills_status` is in the contract. Matching readiness (`usable_for_matching_final`) and `profile_revision` management belong to the Platform. Find Job Matches now also shows a clear reason when a profile has no accepted ESCO skill (original eligibility rule). 60 tests pass. The review text below is kept as submitted.

---

## 1. Final check of the cause
**Evidence run.** The approved engine was run in exactly the website's External mode (PDF text only, no HTML) on **all 2,481 resume PDFs of the dataset**. Each result was compared with the official v1.2 profile of the same resume. Files: `docs/pdf_only_evidence/PDF_ONLY_SUMMARY.json`, the per-resume file `PDF_ONLY_FIELD_AVAILABILITY.csv` (kept outside GitHub because it lists job titles per resume), and the script `pdf_only_field_availability.py`. This is website compatibility evidence, not an RQ2 result.

| Field (PDF-only mode, 2,481 PDFs) | Extracted | Agreement with the official v1.2 profile of the same resume |
|---|---|---|
| Professional / header title | **0%** | n/a |
| Latest job title | **0%** | n/a |
| Employment records and dates | **0%** | n/a |
| Summary | 90.0% | summary presence identical for 99.6% of resumes |
| Education level | 92.1% | identical level for 99.4% |
| Skills extracted | 99.96% | skill-set Jaccard median 0.98 |
| Accepted ESCO skills | 99.7% | ESCO-URI Jaccard median 1.00 (mean 0.989) |

**Answers to Sereen's questions:**

- **Is the title missing for all PDFs, or only for some cases?**
  For **all** of them, and this is structural, not dependent on the layout. In `engine/nexora_resume/sections.py` (`split_sections`), the header title is taken only from the first untitled HTML block. The PDF-fallback route only splits sections by known headings and never sets a header title. Jobs and dates are built only from the HTML job elements (`experience.build_jobs`). Without HTML there are no jobs, so there is no latest title.
- **How many external PDFs were tested?**
  - The 2,481 dataset PDFs in PDF-only mode (one Kaggle layout).
  - 4 synthetic test PDFs with different content (full CV, no summary, no skills, a layout with experience lines). The documented example is in `docs/external_example/`.
  - Test PDFs for the error cases: scanned, encrypted, damaged, empty.
  - **Not yet tested:** real CVs from people outside the dataset, in other layouts. Recommended before the defence, with consent and without uploading them anywhere.
- **Can the current header rules extract a title from any type of external PDF?**
  No: 0 of 2,481, by design (see above).
- **Is the problem in the parser or in the conversion to the Candidate Profile?**
  In the **parser's documented scope** (Section 3.7.1), not in the adapter. The adapter passes every title field the engine produces (`header_title`, `latest_title`). Both are empty from the engine itself.
- **Are fields extracted but not passed to the page?**
  No important field is lost. Engine-internal fields that are not shown are `section_route`, `profile_completeness`, `contacts_masked` and the raw `skills_section` text. They can be added to the contract if useful. None of them contains a title or jobs.
- **Any error in the adapter or field mapping?**
  One inconsistency was found and fixed during this review. In External mode, `usable_for_matching` had been combined with "has a title". It now keeps exactly the engine's definition: model text plus at least one accepted ESCO skill, the same as in the snapshot. Title readiness is reported separately as `title_ready`. No other mapping issue was found; 51 tests pass.
- **Are skills, education and summary consistent with the approved operational rules?**
  Yes. They are produced by the same engine functions as the official profiles, and the agreement figures above show it. Dataset PDFs share one layout, so real external PDFs may score lower; this is documented as a limitation.
- **Is ESCO in External mode the operational normalization, not the RQ3 diagnostic lookup?**
  Yes. It uses `esco_mapping.EscoMapper`, the six ordered operational steps of Section 3.7.2 (exact, blocklist, shared label, plural, bridge, fuzzy ≥92). The RQ3 lookup is not used anywhere in the website module. The test `test_external_esco_equals_engine_operational_mapping` proves that the page's accepted URIs equal the engine's own result. Normalization happens once, with one set of URIs.

**Conclusion:**
- This is a genuine, documented limitation of the parser's scope (HTML-dependent title and jobs).
- It is not a linking bug, so there is no simpler fix inside the adapter.
- Summary, skills, ESCO and education work for PDFs.

## 2. Separation between extracted and entered data (implemented in the prototype)
| Field | Meaning |
|---|---|
| `extracted_professional_title` | What the parser extracted. **Never overwritten**: null for uploaded PDFs |
| `user_provided_title` | Exactly what the user confirmed (validated), or null |
| `professional_title` | Effective title for matching = the extracted title if present, else the user-provided title |
| `title_source` | `latest_job` / `header_title` (extracted) or `user_provided` |
| `title_ready` | true when an effective title exists. This is **not** final matching eligibility |
| `profile_revision` | 1 at upload; +1 each time the user title changes |

The extraction warning `title_not_extracted` **stays** after a title is entered. A second notice, `title_user_provided`, is added. `extraction_status` describes the automatic extraction only, so it does **not** change when the user types a title.

## 3. Meaning of the requested title
- **Wording on the page (exactly as you proposed):** "Please enter your current or most recent professional job title." with the note "This title is provided by you and was not automatically extracted from your resume." We do not ask for a desired job title.
- **Methodological support.** In the dataset, the header title is the line the candidate wrote at the top of the resume, which is a self-stated title. It is already the approved fallback when no dated latest job exists (Section 3.6.1). A user-confirmed current or most recent title plays the same role for an upload. Using it does not change the meaning of Resume–Job Matching.
- **Fresh graduates and users without a job title:** we do not force them to invent one. My suggestion is a short line under the field: "If you do not have a professional job title yet, job recommendations are not available for this resume." The page then keeps the current no-title state. There is no supported alternative inside the current methodology; target-role recommendations would be a different method.
- **Career changers:** they enter their current or most recent title. Recommendations are then based on it, as for dataset resumes.
- **Several titles:** one title, the most recent; the user decides.

## 4. Field review
| Field | Exists in my module? | Produced by | Changes after the user title? | For uploaded PDFs | Missing value |
|---|---|---|---|---|---|
| `professional_title` | yes (contract) | adapter (rule 3.6.1, or the user) | **yes** | null → user title | null / "Not available" |
| `header_title` | yes | parser | no | always null | null |
| `latest_title` | yes | parser (v1.2 tie-break) | **no**: the user title is never copied here | always null | null |
| `latest_title_norm` | engine only, not in the contract | parser | no | null | — |
| `has_current_job` | yes, inside `experience_duration` | parser | no | null (`experience_duration` = null) | null |
| `occupation_source` / `primary_onet_soc` | yes, inside `primary_occupation` | parser (O*NET from jobs or header) | **no**: no O*NET mapping is created from a typed title | `primary_occupation` = null | null |
| `usable_for_matching` | yes | parser definition (model text + ESCO) | no | true if ≥1 accepted ESCO skill | boolean |
| `usable_for_matching_final` | **no**: this is Layan's operational field | Layan's pipeline | — | to be defined by Layan | — |
| `extraction_status` | yes | adapter (automatic extraction only) | no | "limited" | — |
| `warnings` | yes | adapter | title warnings only | listed | [] |
| `title_ready`, `profile_revision`, `user_provided_title`, `extracted_professional_title` | yes (prototype) | adapter | yes | — | null / false |

- **Missing values:** `null` in JSON; empty lists for list fields (`employment_history: []`); "Not available" on the page; never 0. The contract (`README_RESUME.md`) marks every nullable field, so the schema supports unknown values.
- **Not done, on purpose:**
  - The typed title is never turned into `latest_title`, a current job, employment history, dates or an O*NET mapping.
  - `usable_for_matching` is not set to true because of a title.
  - Final readiness for matching belongs to Layan's eligibility rules (see section 9).

## 5. Page addition (prototype, as proposed)
When there is no extracted title:
- the warning is shown;
- a text input appears, with the **Confirm Professional Title** button.

After confirming:
- the title appears with a **User-provided** label and "Title Source: Provided by you (not extracted)";
- "Extracted Title: Not available" stays visible, and the extraction warning stays;
- the field becomes **Edit your professional title**;
- "Find Job Matches" passes the title check.

The status label was renamed to "Automatic Extraction Status" so that it is clear a typed title does not change it.

**UX suggestion:** keep it on the Profile page, not on the upload page. The user first sees what was and was not extracted, then decides.

## 6. Input validation and security (backend, the same for direct requests)
**Rules** (`services.validate_title`):
- whitespace is trimmed and collapsed;
- 1–80 characters, with at least 2 letters;
- English letters only, because the job-matching vocabulary is English;
- allowed characters: letters, digits, spaces and `. , & / + # ( ) ' : -`. So **C++ Developer**, **R&D Engineer**, **C# .NET Developer** and **Sales Rep (B2B)** are accepted.

**Refused, each with a clear message:**
- empty input, whitespace only;
- longer than 80 characters;
- HTML or JavaScript (`<script>`);
- other special characters (`" ; = < >`);
- Arabic or other non-Latin text;
- digits only, a single letter.

**Other protections:**
- Jinja auto-escaping protects the page in addition to the validation.
- A direct POST for a Demo resume is refused ("title_not_allowed"), so Demo mode cannot be changed.
- A direct POST while the switch is off is refused ("title_disabled").
- All of this is tested (`tests/test_resume_title.py`: 20 tests).

## 7. Session management
- **Storage.** External profiles are stored server-side in `ProfileStore`: in memory, keyed by `resume_id`, max 1 hour, deleted on "Upload Another Resume" or a new upload. The PDF file is not saved. The session holds only `resume_id`, `input_mode`, `data_snapshot` and `profile_revision`; no resume text.
- **Changing the title** increments `profile_revision`, in both the profile and the session. The platform can compare the revision stored with any downstream result (recommendations, skill gaps, courses) and discard results computed for an older revision. Changing to the same title does not change the revision (tested).
- **New upload:** new `resume_id` and revision 1. The previous user title is not carried over (tested). The previous external profile is deleted.
- **Joining Sereen's Session Context:** replace `ProfileStore` by her server-side store with the same key, `resume_id`. Add `profile_revision` and `title_source` to the Session Context. Downstream modules store the revision they used.

## 8. Research results preserved
Unchanged:
- parser v1.2;
- Resume Extraction Evaluation and RQ2 results;
- Demo profiles (still read-only from the approved snapshot, SHA-256 checked);
- research data;
- date-processing rules.

The typed title is never written into any research file. It is never counted as automatic extraction: it has its own field and source, and `extraction_status` ignores it.

**Wording for the report:** "the upload pipeline extracts summary, skills (ESCO) and education from PDFs; professional title and employment history are not extracted from PDFs; for job matching the user may confirm a professional title, which is labelled user-provided and is not part of the extraction evaluation."

## 9. What I need from the team
- **Sereen:**
  - decision on option B and on the switch;
  - final contract names for `extracted_professional_title`, `user_provided_title`, `professional_title`, `title_source`, `title_ready` and `profile_revision`;
  - `profile_revision` in the Session Context, with invalidation of downstream results when it changes;
  - `base.html` blocks (`title`, `head`, `content`, `scripts`);
  - the unified data folder setting (`RESUME_DATA_DIR`).
- **Layan:**
  - Does her runtime take `resume_id` (an `ext_…` ID that is not among the 2,481), `professional_title` and `accepted_esco_uris` directly from my contract, without looking up the research files?
  - Does `title_source = "user_provided"` keep her title-selection and Controlled Alias rules unchanged?
  - What is her final readiness rule for an external resume (`usable_for_matching_final`)?
  - Is Career Exploration disabled when `primary_occupation` is null? An uploaded PDF never has one.
- **Salma:**
  - Does her runtime use my `accepted_esco_uris` as they are, with no second normalization?
  - How does she treat an external resume that has no entry in the verification register?

## 10. Additional tests
**Done (51/51 pass):** all of section 6, plus separation of extracted and entered data, revision changes, no carry-over, Demo protection, switch off, the ESCO single-normalization check, and the previous 31 tests.

**Still needed at integration** (they need Layan's and Salma's runtime):
1. Upload → title → `/jobs` returns real recommendations for an `ext_` resume_id.
2. A title change invalidates old recommendations, skill gaps and courses.
3. An external resume with a title but no accepted ESCO skills.
4. A title outside the TF-IDF vocabulary, i.e. zero recommendations, giving a clear empty state.
5. Skill gaps for an external resume without a verification register.
6. A two-session isolation test across all modules.

## 11. Is there a better option than B?
Within the current methodology: **no**.
- **Option C** (a new PDF title rule, e.g. "first line before the first heading") would probably work on Kaggle-style PDFs. It is a new extraction method that would need its own evaluation, and it would still fail for many real layouts.
- **Possible UX improvement for later, not now:** pre-fill the input with nothing; never pre-fill with a guessed line. Any suggestion from the PDF would make the source unclear.
- **Recommendation:** option B as implemented, with the switch turned on after Layan and Salma confirm the points in section 9.

---

## The 13 requested items: where they are
| # | Item | File |
|---|---|---|
| 1 | Current README | `app/resume/README_RESUME.md` |
| 2 | EXTERNAL_EXAMPLE | `docs/external_example/EXTERNAL_EXAMPLE.md` + `SYNTHETIC_EXTERNAL_RESUME.pdf` |
| 3 | Test results log | `app/resume/tests/TEST_REPORT.csv`, `TEST_RUN_INFO.txt` (51/51) |
| 4 | Current Candidate Profile schema | `README_RESUME.md` (contract table) + this review §2 and §4 |
| 5 | Code that prepares the profile | `app/resume/services.py`, `parser_adapter.py` |
| 6 | Code that passes data to recommendations | `app/resume/routes.py` (`find_jobs`, `api_profile` → `/resume/api/profile`), `services.contract_view` |
| 7 | Real JSON of an external resume before the title | `docs/external_example/EXTERNAL_PROFILE_BEFORE_TITLE.json` |
| 8 | Same resume after the title (real output of the prototype) | `docs/external_example/EXTERNAL_PROFILE_AFTER_USER_TITLE.json` |
| 9 | Fields that change and fields that stay | §4. Measured on the two JSON files: **changed** = professional_title, title_source, user_provided_title, title_ready, profile_revision, warnings; **unchanged** = all 20 other fields, including extracted_professional_title, latest_title, employment_history, experience_duration, extracted skills, ESCO, education, summary, extraction_status, usable_for_matching, primary_occupation |
| 10 | Possible parser or adapter problems | §1 (parser scope limitation; one adapter inconsistency fixed) |
| 11 | Additional tests | §10 |
| 12 | Better alternative than B | §11 |
| 13 | What I need from Layan, Salma and Sereen | §9 |
