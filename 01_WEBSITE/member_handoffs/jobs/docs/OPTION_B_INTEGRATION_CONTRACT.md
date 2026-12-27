# NEXORA - Option B Technical Integration Contract

## 1. Scope

Component: Job Recommendations and Career Exploration.

Reference snapshot: corrected operational v1.2.

Approved local environment: Python 3.12.4.

This document describes the existing implementation. It does not

introduce a new ranking algorithm or upstream eligibility policy.

## 2. External Profile Input Contract

The combined JobCareerRuntime.external(profile) interface requires

all eight fields below. The integration adapter must supply strings.

| Field | Representation and requirements |

|---|---|

| resume_id | Nonblank, unique external identifier issued by the platform |

| professional_title | Validated effective professional title |

| esco_skill_uris | JSON-encoded array of accepted ESCO URI strings |

| usable_for_matching_final | Canonical string True or False |

| occupation_source | Trusted occupational evidence source, or empty string |

| has_current_job | True, False, or empty string if unknown |

| latest_title_norm | Evidence-supported normalized latest job title, or empty string |

| primary_onet_soc | Accepted ONET code, or empty string |

A new external resume identifier does not need to exist in the stored

demo reference population. The shared platform must establish its

ownership and authorization.

## 3. Option B Adapter

Pass the validated effective professional title into professional_title.

Convert upstream accepted_esco_uris into the engine's esco_skill_uris

field using JSON serialization of the accepted URI list.

An empty accepted URI list must be encoded as the string "[]".

Do not pass a native list, null, or an empty string.

Keep title provenance and skills_status separately at application level.

Do not fabricate occupational evidence from a user-provided title.

Do not perform a second ESCO normalization or invent accepted URIs.

## 4. Input Readiness

The ranking engine consumes usable_for_matching_final; it does not

derive or authenticate the upstream readiness decision.

The shared platform must apply the agreed resume-processing and

input-readiness policy before invoking the engine.

A nonempty title alone does not establish readiness.

Use canonical "True" and "False" strings consistently.

The direct engine recognizes true, 1 and yes case-insensitively.

The career engine recognizes true after trimming and case normalization.

Unresolved readiness must not be silently converted to True.

Direct recommendations do not require nonempty accepted skills or

accepted ONET mapping once valid input readiness is established.

## 5. Title Retrieval and Fallback Policy

The existing engine attempts queries in this order:

1\. Effective professional title.

2\. Configured controlled title alias, if available.

3\. Latest normalized job title, only when occupation_source is

   latest_job, current employment is asserted, and the fallback title

   is nonempty and different from the effective title.

A query must have a nonzero TF-IDF vector and at least one candidate

meeting the original title similarity threshold of 0.15.

If no query qualifies, return the existing insufficient-evidence

outcome. Do not invent or translate titles, lower the threshold,

or substitute demo results.

Preserve title_source, occupation_source, and query_source as

separate concepts.

## 6. Recommendation Score and Missing Skill Evidence

Original scoring:

S = 0.7T + 0.3E

E = m / (j + 3) when comparable skill evidence exists.

T is title similarity, m is matched skill count and j is job skill count.

Skill comparison is available only when both accepted candidate and

job skill sets are nonempty.

If either set is empty:

- skill_coverage is null.

- skill_evidence_status is unknown.

- comparison_available is false.

- smoothed_skill_signal is zero.

- unavailable skill deficits are not asserted.

If both sets are nonempty but have no overlap:

- skill_coverage is zero.

- skill_evidence_status is available.

- comparison_available is true.

Unknown evidence must not be interpreted as a confirmed skills gap.

Do not change title retrieval, candidate limits, diversity rules,

weights, smoothing, tie-breaking, rank or score.

The top-k limit remains five direct recommendations.

## 7. Career Exploration

Career exploration additionally requires an eligible profile,

current employment, occupation_source equal to latest_job,

and a nonblank accepted primary ONET code.

The original selection policy permits Primary-Short and Primary-Long

relationship tiers, applies the existing diversity restrictions,

returns at most five opportunities and excludes direct recommendation

pairs.

Career opportunities are exploratory, not suitability predictions.

Do not create artificial recommendation scores for career outcomes.

Candidate eligibility has not been independently verified.

## 8. Runtime and Flask Integration

Initialize one reusable JobCareerRuntime with the intact, verified

private reference root.

Demo mode: runtime.demo(resume_id)

External mode: runtime.external(profile)

The returned bundle contains separate jobs and careers results.

Register the create_jobs_blueprint factory through the shared Flask

application, providing authorized result-context and layout callbacks.

Store the unrounded output, original rank, job ID and score.

Navigation must use authorized existing results rather than reranking.

If effective title or upstream evidence changes, the shared platform

must invalidate stale dependent results and recompute when authorized.

See RECOMMENDATION_DATA_CONTRACT.md, CAREER_OPPORTUNITY_DATA_CONTRACT.md,

JOB_CAREER_INTEGRATION_GUIDE.md and NEXORA_LAYAN_RUNTIME_DATA_INVENTORY.csv.

## 9. Compatibility Evidence

Approved-environment compatibility replay:

- Python 3.12.4.

- 11/11 recorded synthetic cases passed.

- Exact equality with recorded outputs in all 11 cases.

- Original source archives unchanged.

- Reference manifest validation: 199/199.

See validation/COMPATIBILITY_SUMMARY.json and

../tests/fixtures/option_b/.

These cases establish local external-profile compatibility.

They do not establish full PDF-to-results integration or positive

career eligibility for a newly uploaded external resume.

Shared input-readiness derivation, session ownership, title provenance,

and end-to-end integration remain team acceptance responsibilities.
