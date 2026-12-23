# NEXORA | Shared website contract
Integration review for Sereen, Layan, Maymona and Salma • Base 562a4a8

This document specifies the interface for testing. Team confirmation covers the standalone packages. Deployment approval, snapshot approval and end-to-end acceptance remain separate. The original policy is preserved in SHARED_INTEGRATION_POLICY.md. This document resolves its open Salma interface question and takes precedence for this review.

## 1. Authoritative records

Use the platform session ID from the signed session to load a fresh server record. Preserve the eight fields in SESSION_CONTEXT.md. A separate server binding must carry session_id, resume_id, input_mode, data_snapshot (approved string ID), profile_revision (positive integer) and title_source. Only the first five identify a result version. Keep the candidate snapshot object separately. The current SQLite baseline does not yet persist these new bindings. Do not source ownership, snapshot, processing success or revision from a form.

A new resume starts at revision 1. Changing a normalized title increments the revision once. Repeating it leaves results valid. Invalidate selected jobs, recommendations, skill gaps, courses and traceability on change, reset or expiry. Check the binding again immediately before publishing. A different owner or older revision must fail even if the resume ID matches. Keep candidate data server-side, enforce the shorter of the profile and session lifetimes and protect state-changing POSTs with CSRF.

## 2. Candidate and matching readiness

Use the candidate_profile/0.2 fields and types in SHARED_INTEGRATION_POLICY.md sections 5–6. Retain header_title, latest_title, primary_occupation, employment_history and experience_duration in the full export. In PDF mode without structured employment these are respectively null, null, null, [], null. Do not infer occupation or dates. Keep extracted_professional_title separate from user_provided_title. Require Maymona's validate_title for a supplied title. Keep automatic extraction limited after title entry.

The binding layer must first establish successful processing and a completed or usable partial workflow. Verify the configured data manifest independently. Call evaluate_matching_readiness with the current context, the stored owner, current revision, approved snapshot ID, verified manifest result, processing outcome and title validator. Use decision.can_request_jobs. The external adapter repeats the decision.

| Situation | Required action |
|---|---|
| Valid eligible profile, title absent | title_required. Do not rank even if usable_for_matching_final is true |
| Eligible, valid title and accepted skills | ready plus strict Boolean true allows a call |
| Mentions without accepted ESCO / no mentions | Preserve no_accepted_esco / none_extracted. Block matching |
| Invalid ownership, expiry, revision, snapshot or failed processing | Reject. Do not use cached results |
| Duplicate accepted URIs or unverified occupation fields | Reject at adapter boundary |
| Successful query with no rows | Render the empty result separately from errors |

## 3. Jobs and careers

Demo calls runtime.demo(resume_id) with the authorized snapshot ID for that candidate's data verified separately. External calls runtime.external(build_external_job_input(profile, context, **trusted_inputs)). See the exact eight string fields in policy section 8 and tests/test_recommendation_adapter.py. Preserve URI order, aliases, ranks and scores.

Supply create_jobs_blueprint with load_context, career_presentation, render_page and link callbacks. Register only once, replacing the placeholder blueprint. load_context must return authorized server results with resume_id, mode, resume_processing_version, release_status and bundle. Map session input_mode to mode. Both bundle.jobs and bundle.careers repeat the four metadata fields. Verify consistency, row ownership, unique IDs and disjoint results. Only pass accepted_primary_code from verified evidence. Missing career evidence cannot create an occupation from a typed title.

For layout, extend dashboard.html using workspace_css and workspace_content. The base uses extra_css, not a head block. Render trusted Jinja macro output with escaped user values. Keep /jobs, /jobs/<job_id> and /careers. Generate the skill link only for a current direct job. A missing result context may yield 409. A job outside the current set yields 404.

## 4. Skills and learning

Use app/shared/skills_adapter.py as a review helper after authorization. Supply the binding captured when results were computed. It is not a store. Pass external_gap(payload, job_profiles) the following values.

| Input | Rule |
|---|---|
| resume_id | Current external ID |
| accepted_uris | Copy accepted_esco_uris unchanged. Omit raw_skills |
| recommendations | Preserve all 0–5 direct rows, order, job_id, resume_id, rank and original scores. Exclude career opportunities |
| selected_job_id | Validate membership for navigation. Keep the whole list for course prioritization |
| job_profiles | Approved job ID lookup with uris and status accepted or unknown. Missing job means unknown |
| disputed_uris | Omit when no verified register exists. Never invent disputes |

Empty extraction is unknown evidence. Do not equate null with a known empty list. Block ineligible requests upstream. Preserve recommendations, pair_summaries and skill_details and keep normalization null for accepted URIs. Use the pinned operational provider for authorized demo results. Register /skills, /learning, /learning/traceability and /salma-assets once. Replace placeholders and supply a per-request mode dispatcher before accepting mixed traffic. The standalone preview binds mode at registration.

## 5. Review requested from Layan

Return the tested revision, Python version, pass/fail details and redacted screenshots. Check the eight fields against JobCareerRuntime.external, test a valid and an empty result, verify career ineligibility without ONET evidence and inspect desktop and mobile layouts. Report callback or CSS conflicts separately. Do not include real resumes, credentials, session values or private data. The shared preview alone cannot certify engine integration.
