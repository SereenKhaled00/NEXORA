# NEXORA Career Opportunity Data Contract

## 1. Scope

This document describes the implemented career exploration
interface and actual corrected v1.2 CSV schemas.

Career exploration is separate from direct recommendation
ranking.

## 2. Runtime inputs

Demo mode uses the verified stored resume identifier.

The combined external runtime requires the seven direct
recommendation profile fields plus:

| Field | Input representation |
|---|---|
| primary_onet_soc | Accepted primary ONET code string |

All eight profile fields are passed in the original
engine-compatible string representation.

Missing primary occupation evidence must not be replaced
with an invented occupational code.

Career eligibility is determined by the preserved career
policy, not by a new frontend decision.

## 3. Verified output schemas

## career_opportunities.csv

Reference path: `outputs/related_occupations/v1_2/career_opportunities.csv`

| Field | Runtime type | Description |
|---|---|---|
| `resume_id` | string | Candidate identifier; preserve as a string. |
| `rank` | integer | Rank within the corresponding direct or career result set. |
| `job_id` | string | Job identifier; preserve as a string. |
| `job_title` | string | Job title from the reference data. |
| `primary_onet_soc` | string | Primary occupational code supported by accepted evidence. |
| `related_onet_soc_code` | string | Related occupational code from the ONET reference. |
| `relatedness_tier` | string | Recorded relationship tier, Primary-Short or Primary-Long. |
| `relatedness_index` | string | Original relatedness reference value; not a suitability score. |
| `job_opportunity_rank` | integer | Original opportunity rank within its related occupation. |
| `recommendation_type` | string | Exploratory career transition classification. |
| `source_occupation_evidence` | string | Recorded source occupational evidence. |
| `eligibility_verified` | boolean | False; candidate eligibility has not been verified. |

## career_status.csv

Reference path: `outputs/related_occupations/v1_2/career_status.csv`

| Field | Runtime type | Description |
|---|---|---|
| `resume_id` | string | Candidate identifier; preserve as a string. |
| `primary_onet_soc` | string | Primary occupational code supported by accepted evidence. |
| `opportunity_count` | integer | Number of returned exploratory opportunities. |
| `direct_candidates_skipped_before_stop` | integer | Recorded count of excluded direct candidates before stopping. |

## 4. Runtime result structure

The careers result contains:

- mode
- resume_id
- release_status
- resume_processing_version
- career_opportunities
- career_status
- career_state
- eligibility_verified

career_opportunities is a list of records.

career_status is one record or null.

Missing CSV values are represented as null at runtime.

Each opportunity includes a backend job_details object.

The career presentation adapter additionally provides:

- primary_occupation
- related_occupations
- opportunity_count

It also attaches the verified related_occupation_title
to the displayed opportunity records.

Original opportunity ranks and identifiers are preserved.

## 5. Career states

- opportunities_available
- no_opportunities_found
- not_eligible_under_career_policy

These states describe the application policy and available
results. They do not establish employment eligibility.

## 6. Mapping to the shared contract

| Shared concept | Implemented field |
|---|---|
| Career rank | rank |
| Primary ONET code | primary_onet_soc |
| Related ONET code | related_onet_soc_code |
| Relationship type | relatedness_tier |
| Eligibility verified | eligibility_verified |

Do not rename original research columns or interpret
relatedness_index as a candidate suitability score.

## 7. Integrity and ranking rules

- Use accepted occupational evidence.
- Preserve the original related occupation reference.
- Preserve Primary-Short and Primary-Long relationships.
- Return at most five exploratory opportunities.
- Preserve the separate career ranking.
- Reject duplicate resume-job pairs.
- Exclude direct recommendation pairs.
- Do not assign a direct recommendation score.
- Do not claim verified candidate eligibility.

Required disclaimer:

These opportunities are provided for career exploration.
Candidate eligibility has not been verified.

## 8. Observed corrected snapshot

Career opportunity records: 2105
Resumes receiving career opportunities: 421
Career policy statuses: 433
Duplicate career pairs: 0
Direct-career overlap: 0

## 9. Integration requirements

The career result must agree with the corresponding direct
result and authorized session context.

The shared application must preserve the selected data
snapshot, candidate identity and input mode.

External candidate processing and accepted occupational
evidence must be supplied by the upstream components.

The common team contract must be finalized during
integration without changing the preserved research
outputs.
