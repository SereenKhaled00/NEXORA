# NEXORA - Shared Integration Policy

## 1. Purpose

Define how the website passes candidate profiles to recommendations, skill-gap analysis and learning. Preserve the approved algorithms, evidence, configurations, scores, ranks and research outputs.

## 2. Decision status

Sereen owns the shared platform policy. Option B is selected. This revision proposes platform checks based on Maymona's candidate_profile/0.2 export and Layan's jobs runtime. The team has yet to approve the operational snapshot and complete integration testing. Section 11 lists open decisions.

## 3. Option B

Use the extracted title first. If absent, let the user supply a title through the resume component's validator. Keep the extracted and user-provided values separate. Preserve the effective title and its source. Never infer employment history, dates, occupation codes, experience or skills from a supplied title.

When the effective profile changes, invalidate results for the previous revision, including the selected job and downstream evidence. Reject results returned late for a superseded revision.

## 4. Input modes

- Demo uses approved profiles and associated results from one verified snapshot. Preserve recommendation ranks, scores and linked learning outputs.
- External processes the submitted resume under its own identifier and executes the approved components. Never substitute demo results or results from another resume.
- Bind all results server-side to the active session, mode, resume, snapshot and applicable profile revision. Reject expired or reset sessions. Keep sensitive profile data out of cookies, logs and Git.

## 5. External candidate profile

The following fields describe the reviewed resume export. Preserve additional upstream evidence and warnings.

| Field | Representation | Meaning |
|---|---|---|
| resume_id | Nonblank string | Preserve the generated external identifier exactly |
| input_mode | String | external |
| professional_title | String or null | Effective title |
| title_source | String or null | latest_job, header_title, user_provided or null when absent |
| extracted_professional_title | String or null | Original automatic title |
| user_provided_title | String or null | Validated Option B input |
| title_ready | Boolean | Effective title is available |
| profile_revision | Positive integer | Version of the current profile |
| accepted_esco_uris | List of strings | Accepted identifiers from the resume component |
| extracted_skills | List | Extracted mentions used to distinguish empty states |
| skills_status | String | See section 6 |
| extraction_status | String | Automatic extraction outcome |
| usable_for_matching | Boolean | Upstream eligibility based on model text and accepted skills |
| data_snapshot | Object | Resume processing metadata including engine version and source file information |

Keep the upstream metadata separately as server-side resume metadata. The session's data_snapshot is a string identifier from the approved operational manifest, or null while unbound. Never substitute a filename, engine version or serialized metadata object. Block execution until the active snapshot matches the verified runtime data.

## 6. Skills and extraction

| skills_status | Accepted URIs | Extracted mentions |
|---|---|---|
| extracted | At least one | Preserve source evidence |
| no_accepted_esco | Empty list | At least one |
| none_extracted | Empty list | Empty list |

Missing evidence, null lists and processing failures are distinct from confirmed empty lists. Reject contradictory states. Preserve accepted identifiers without re-normalization.

Automatic extraction is limited when the extracted title or accepted skills are absent. With both present, it is complete when summary, education level and employment history are all available, otherwise partial. A user-supplied title does not change automatic extraction status. A parser failure is a separate error.

## 7. Matching readiness

Preserve the research eligibility flag separately from the website decision. For a valid external profile, derive usable_for_matching_final from the strict upstream Boolean usable_for_matching. Reject missing values, strings and numbers in place of that Boolean. Never default it to true or change it when the user adds a title.

The proposed platform decision can_request_jobs is true only when all checks pass.

1. The active external session owns the exact resume and revision. Its snapshot is approved, verified and consistent across components.
2. Processing produced a valid profile with a recognized extraction status and consistent evidence. Reject failures and malformed or contradictory fields.
3. Upstream eligibility is true, skills_status is extracted and there is at least one valid accepted ESCO URI.
4. title_ready is true and professional_title is nonblank. Its source and value agree with the automatic title or, only when absent, the validated user title.

Block execution on any failed check. Request a title only when appropriate. A limited automatic status alone does not block a valid Option B request. Readiness never guarantees results.

## 8. Recommendation adapter

Layan's ranking adapter uses seven fields. JobCareerRuntime.external also needs primary_onet_soc. Pass these eight strings to the combined interface after section 7 succeeds.

| Runtime field | Conversion |
|---|---|
| resume_id | Preserve the original identifier |
| professional_title | Pass the validated effective title |
| esco_skill_uris | JSON-encode accepted_esco_uris once, preserving values and order |
| usable_for_matching_final | Serialize the validated research Boolean as True or False |
| occupation_source | Verified occupation provenance only |
| has_current_job | Verified employment indicator only |
| latest_title_norm | Verified normalized latest title only |
| primary_onet_soc | Verified primary ONET code only |

For absent occupational evidence in the reviewed Option B case, send empty strings for the last four fields at this boundary only. Preserve upstream unknowns. Never convert missing employment evidence to false or use title_source as occupation_source. Confirm the mapping for populated occupational records before enabling those cases.

## 9. Recommendation integrity

Keep direct results and exploratory opportunities distinct. Let the engine apply its own retrieval, ranking and fallback rules. Career exploration separately requires research eligibility, current employment, latest_job occupation provenance and a primary ONET code. Preserve the engine's eligibility state even when direct recommendations exist.

Preserve identifiers, rank, recommendation_score and associated skill evidence. Never present a score as a hiring probability or alter results for display. Distinguish an empty result from blocked execution or processing failure.

## 10. Skill-gap and learning integrity

Validate the selected job against the active recommendation set. Preserve resume_id, job_id, rank, score and evidence alignment. Distinguish matched, not evidenced and requires verification. Unknown evidence is unavailable, never zero coverage. Preserve approved course mapping, prioritization and traceability to skills and jobs.

## 11. Pending verification

- Confirm Salma's input schema, selected-job semantics, entry point and return structure.
- Confirm populated occupational fields, complete output schemas and the shared operational snapshot.
- Verify environment compatibility, server-side session handling, route wiring and revision invalidation in the shared application.

## 12. Acceptance criteria

| Case | Required behavior |
|---|---|
| Synthetic example before title entry, seven accepted URIs | Block the call and request the missing title |
| Same example after validated Data Analyst title | Allow direct execution when all other checks pass, retain limited and the same seven URIs |
| Missing career evidence | Preserve career ineligibility separately from direct results |
| Title alone, false eligibility, invalid flags or contradictory evidence | Block execution |
| Wrong snapshot, expired session, wrong resume or stale revision | Reject access and discard stale results |
| Eligible query returning no matches | Preserve the empty outcome without substituting other results |

Final acceptance requires team approval of the remaining interfaces and snapshot, passing contract and integration tests in the target environment, isolated demo and external workflows, and end-to-end validation without changes to research behavior.
