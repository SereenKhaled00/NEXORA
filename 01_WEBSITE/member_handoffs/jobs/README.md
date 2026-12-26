# NEXORA — Layan Website Component Handoff

## Scope

Component: Job Recommendations and Career Exploration

Repository branch: feature/jobs

This handoff contains the independently validated website

component for review and integration into the shared platform.

It is not a standalone production website.

## Component Structure

- app/jobs/: runtime, services, adapters, routes and explanations.

- templates/jobs/: component templates.

- static/jobs/: component stylesheets.

- tests/: component tests.

- docs/: integration guide, architecture and data contracts.

- docs/validation/: original test report and approved-environment

  compatibility evidence.

The shared application files must not be replaced automatically.

## Environment

Python 3.12.4 is required with the validated research dependencies.

Refer to requirements-research.txt and

requirements-research-lock.txt.

The approved operational snapshot uses corrected resume-processing

v1.2 outputs.

## Runtime and Integration

Entry point: app.jobs.runtime.JobCareerRuntime

Demo mode: runtime.demo(resume_id)

External mode: runtime.external(profile)

Flask Blueprint factory:

app.jobs.routes.create_jobs_blueprint

The privately delivered reference directory must retain its

original structure at reference/corrected_source/ in the

standalone component workspace.

An explicit runtime reference root or NEXORA_REFERENCE_ROOT

may be used for runtime initialization.

Use one reusable runtime instance. Navigation must consume

authorized, already computed results rather than reranking.

Refer to the integration guide and both data contracts.

## Option B Compatibility

The external adapter must provide all eight required keys:

- resume_id

- professional_title

- esco_skill_uris

- usable_for_matching_final

- occupation_source

- has_current_job

- latest_title_norm

- primary_onet_soc

All eight values must use engine-compatible string representation.

Accepted ESCO URIs must be passed as a JSON-encoded list of

strings. An empty accepted list is represented as "[]".

Input readiness is determined by the shared platform under the

agreed team policy. Do not invent employment or occupational

evidence, override ineligibility, or infer readiness solely

from a nonempty title.

Application-level title provenance and skills status must be

preserved separately from the engine input.

Direct recommendations do not require accepted ONET mapping.

Career exploration follows its original occupational eligibility

policy and remains separate from direct recommendations.

Ranking weights, threshold, smoothing, retrieval, diversity,

ranks and scores are unchanged.

## Validation

- 88 distinct successful component tests in recorded executions.

- Final component validation: 45/45 PASS.

- Reference integrity: 199/199 PASS.

- Approved Python 3.12.4 compatibility replay: 11/11 PASS.

- Exact output equality: 11/11.

- Compatibility replay exit code: 0.

- Original archives and all 234 extracted source files unchanged.

The original 60-test regression execution reported OK, but

normal process termination was not established.

These results do not establish completed shared application

or external PDF-to-results acceptance.

## Test Data Protection

Two repository test files have privacy-safe adaptations:

- test_job_details.py

- test_job_details_integration.py

Their private demo identifiers are supplied locally through:

- NEXORA_PRIVATE_SCORE_DEMO_ID

- NEXORA_PRIVATE_JSON_DEMO_ID

The affected tests are skipped when those identifiers are absent.

The adapted files passed syntax and identifier checks; they have

not been executed as a new regression suite.

Original test files and their execution evidence are preserved in

the private handoff.

The remaining tests require the appropriate privately delivered

reference data and expected standalone component layout.

## Private Materials

Do not commit private resumes, reference datasets, original

archives, sensitive screenshots, private demo identifiers,

credentials, virtual environments or confidential logs.

Original reference data, raw execution logs and screenshots

remain available through the agreed private delivery mechanism.

## Remaining Shared Acceptance

- Shared session ownership and authorization.

- Final team input-readiness and adapter agreement.

- End-to-end demo and external PDF journeys.

- Downstream skill-gap and course navigation.

- Snapshot consistency and final shared layout.
