# NEXORA Recommendation Data Contract

## 1. Scope

This document describes the implemented component interface
and actual corrected v1.2 CSV schemas.

The common team contract must be mapped to these fields
during integration. This document does not replace the
shared application contract.

## 2. Runtime inputs

Demo mode:

`JobCareerRuntime.demo(resume_id)`

The identifier must be a nonempty string belonging to the
verified reference profile set.

External mode:

`JobCareerRuntime.external(profile)`

The combined external runtime requires the eight fields
documented across this and the career contract.

The upstream adapter must preserve the original engine's
string-format fields.

| Field | Input representation |
|---|---|
| resume_id | Nonempty string |
| professional_title | Original professional title string |
| esco_skill_uris | JSON-encoded list of accepted ESCO URI strings |
| usable_for_matching_final | Original eligibility flag string |
| occupation_source | Original occupational evidence source string |
| has_current_job | Original current-employment flag string |
| latest_title_norm | Normalized latest occupational title string |

Do not invent a title, skill URI, occupational mapping or
eligibility flag when upstream evidence is missing.

The combined runtime additionally requires primary_onet_soc
as documented in the career contract.

## 3. Representation rules

CSV columns are initially read as strings.

The service converts numeric, integer, list and boolean
fields into JSON-compatible runtime values.

Missing CSV values become null at runtime. The field types
listed below describe nonmissing values.

IDs must remain strings.

Do not convert missing skill coverage to zero.

Display rounding does not change the original stored score.

## 4. Verified output schemas

## direct_recommendations.csv

Reference path: `outputs/direct_recommendations/v1_2/direct_recommendations.csv`

| Field | Runtime type | Description |
|---|---|---|
| `resume_id` | string | Candidate identifier; preserve as a string. |
| `job_id` | string | Job identifier; preserve as a string. |
| `resume_title` | string | Professional title recorded by the ranking engine. |
| `job_title` | string | Job title from the reference data. |
| `recommendation_score` | number | Original final hybrid ranking score. |
| `title_similarity` | number | Title similarity component T. |
| `skill_coverage` | number | Skill coverage; null when comparison is unavailable. |
| `smoothed_skill_signal` | number | Smoothed ESCO alignment component E. |
| `matched_skill_count` | integer | Recorded matched skill count; interpret with evidence status. |
| `resume_skill_count` | integer | Resume skill count used by the ranking engine. |
| `job_skill_count` | integer | Job skill count used by the ranking engine. |
| `matched_skill_uris` | array | Recorded matched ESCO concept identifiers. |
| `skill_evidence_status` | string | Availability of ranking skill evidence. |
| `query_used` | string | Recorded retrieval query. |
| `query_source` | string | Recorded source of the retrieval query. |
| `rank` | integer | Rank within the corresponding direct or career result set. |

## skill_evidence.csv

Reference path: `outputs/direct_recommendations/v1_2/skill_evidence.csv`

| Field | Runtime type | Description |
|---|---|---|
| `resume_id` | string | Candidate identifier; preserve as a string. |
| `job_id` | string | Job identifier; preserve as a string. |
| `rank` | integer | Rank within the corresponding direct or career result set. |
| `matched_skill_count` | integer | Recorded matched skill count; interpret with evidence status. |
| `not_evidenced_skill_count` | integer | Recorded count of job skills not evidenced in the resume. |
| `skill_coverage` | number | Skill coverage; null when comparison is unavailable. |
| `matched_skill_uris` | array | Recorded matched ESCO concept identifiers. |
| `not_evidenced_skill_uris` | array | Recorded ESCO identifiers not evidenced in the resume. |
| `matched_skill_names` | array | Recorded labels of matched skills. |
| `not_evidenced_skill_names` | array | Recorded labels of skills not evidenced in the resume. |
| `comparison_available` | boolean | Whether skill comparison is available. |

## resume_status.csv

Reference path: `outputs/direct_recommendations/v1_2/resume_status.csv`

| Field | Runtime type | Description |
|---|---|---|
| `resume_id` | string | Candidate identifier; preserve as a string. |
| `query_source` | string | Recorded source of the retrieval query. |
| `query_used` | string | Recorded retrieval query. |
| `recommendation_count` | integer | Number of returned direct recommendations. |
| `status` | string | Recorded recommendation outcome. |

## 5. Runtime result structure

The combined runtime returns an object with jobs and careers.

The jobs result contains:

- mode
- resume_id
- release_status
- resume_processing_version
- direct_recommendations
- skill_evidence
- resume_status

The direct_recommendations and skill_evidence fields are
lists of records. resume_status is one record or null.

Each direct recommendation also includes:

- job_details
- score_breakdown
- recommendation_explanation

These nested objects are produced by the backend and
must not be reconstructed from rounded UI values.

The score breakdown exposes the configured weights,
smoothing constant, original score, title similarity,
ESCO alignment and weighted contributions.

## 6. Mapping to the shared contract

| Shared concept | Implemented field |
|---|---|
| Score | recommendation_score |
| ESCO alignment | smoothed_skill_signal |
| Title contribution | score_breakdown.title_contribution |
| Skill contribution | score_breakdown.skill_contribution |
| Ranking evidence availability | skill_evidence_status |
| Recommendation rank | rank |

These are integration mappings, not changes to the
original output column names.

## 7. Downstream traceability

The direct recommendation and skill evidence record keys
must match using resume_id, job_id and rank.

Preserve the exact recommendation_score when passing
recommendations to downstream components.

Ranking evidence and downstream skill-gap classifications
must remain distinct.

Do not interpret a missing comparison as a confirmed
absence of candidate skills.

The downstream skill-gap component applies its own
approved evidence and verification policy.

## 8. Ranking policy

S = 0.7T + 0.3E

E = m / (j + 3) when comparable skill evidence is available.

The original title retrieval, threshold, ranking and
title-diversity policies remain unchanged.

A maximum of five direct recommendations is returned.

Direct recommendations do not require an accepted ONET
mapping.

## 9. Observed corrected snapshot

Eligible resumes: 2476
Resumes with recommendations: 2472
Direct recommendation records: 12355
Duplicate resume-job pairs: 0

Available ranking skill evidence: 11990
Unknown ranking skill evidence: 365

Four eligible resumes have zero recommendations.

The recorded insufficient_title_evidence status does not
independently distinguish every detailed retrieval cause.

## 10. Integration validation

The shared application must enforce session ownership,
snapshot consistency and authorization before exposing
candidate results.

Do not rerun ranking when a user selects a job or navigates
between results pages.

The actual external PDF workflow and cross-component
navigation require integrated acceptance testing.
