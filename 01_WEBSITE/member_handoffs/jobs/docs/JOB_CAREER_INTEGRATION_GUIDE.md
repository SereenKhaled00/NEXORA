# NEXORA — Job Recommendations and Career Exploration
## Component Integration Guide

### 1. Component Overview

Component: Job Recommendations and Career Exploration
Target branch: feature/jobs

This component provides:

- Direct job recommendations.
- Job details and original job descriptions.
- Explainable recommendation scores.
- Career exploration using accepted ONET relationships.
- Recommendation and career result presentation.
- Navigation routes and integration interfaces.
- Independent functional and reference-data validation.

The component is designed for integration into the shared
NEXORA Flask application. It is not a separate production
website.

### 2. Implementation Status

The independent component implementation and local validation
have been completed.

The remaining integration activities require the shared
application, the upstream resume-processing and skill
normalization components, and the downstream skill-gap
component.

Local validation must not be interpreted as completed
end-to-end validation of the integrated website.

### 3. Environment

Python: 3.12.4
Flask: 3.1.3
Jinja2: 3.1.6
NumPy: 1.26.4
Pandas: 2.2.2
SciPy: 1.13.1
Scikit-learn: 1.4.2
Joblib: 1.4.2
Threadpoolctl: 2.2.0

Locally installed Flask dependencies:

- Werkzeug 3.1.9
- MarkupSafe 3.0.4
- Blinker 1.9.0
- Click 8.5.1
- ItsDangerous 2.2.0

The original research dependency files remain unchanged.

The shared application dependency configuration must
preserve compatibility with the validated research
environment.

### 4. Component Structure

app/jobs/

- runtime.py
- services.py
- ranking\_adapter.py
- career\_service.py
- career\_presentation.py
- job\_presentation.py
- job\_details.py
- job\_description\_source.py
- score\_explanation.py
- routes.py

templates/jobs/

- \_recommendation\_card.html
- recommendations.html
- details.html
- careers.html

static/jobs/

- jobs.css
- recommendations.css
- details.css
- careers.css

tests/

Contains the component unit, service, integration,
presentation, and route tests.

docs/

Contains technical documentation and recorded validation
evidence.

The numbered development update scripts and their backups
are not required to apply the completed modifications again.

All completed modifications are already present in the
current component files.

### 5. Reference Data

The local reference root is:

reference/corrected\_source/

The runtime supports an explicitly supplied reference root.
The configured reference root must point to the extracted
reference directory, not the outer archive.

Important reference paths:

- SHA256\_MANIFEST.csv
- config/project\_config.json
- data/processed/resume\_profiles\_final\_v1\_2.csv
- data/processed/job\_profiles\_runtime.csv
- data/reference/related\_occupations\_master.csv
- outputs/direct\_recommendations/v1\_2/
- outputs/related\_occupations/v1\_2/

The complete verified reference structure must be preserved,
including the original research engine dependencies and
the archived job-description source.

The final local integrity check verified all 199 manifest
entries successfully.

### 6. Snapshot and Release Status

The corrected resume-processing v1.2 outputs are used for
the locally validated operational component.

The team previously approved the corrected operational
rerun and its recommendation outputs.

The preserved reference configuration still records:

PENDING\_TEAM\_APPROVAL

This original metadata has not been modified because the
reference files must retain their verified integrity.

Operational rerun approval does not establish completion
of shared website integration or approval of every
production deployment configuration.

The shared application must identify the selected data
snapshot explicitly and maintain consistent upstream and
downstream results.

### 7. Runtime Interface

Entry point:

from app.jobs.runtime import JobCareerRuntime

Initialize one reusable runtime instance with the verified
reference root.

Demo mode:

runtime.demo(resume\_id)

External profile mode:

runtime.external(profile)

Both interfaces return a recommendation bundle containing:

- jobs
- careers

Demo mode retrieves stored operational results.

External mode accepts an upstream processed profile and
uses the preserved research ranking and career engines.

External mode does not parse an uploaded PDF itself.

The upstream processing components are responsible for
providing the correct normalized profile and accepted
occupational and skill evidence.

Do not create a new runtime instance for every job
selection or page navigation.

### 8. Blueprint Interface

Entry point:

from app.jobs.routes import create\_jobs\_blueprint

The Blueprint factory accepts:

- load\_context
- career\_presentation
- render\_page
- profile\_url
- skill\_gaps\_url

Registered routes:

GET /jobs
GET /jobs/<job\_id>
GET /careers

The routes consume already computed results.

They do not execute the ranking engine during navigation.

The shared application must register the component
Blueprint and supply the required callbacks.

The internal callback contract is an integration interface,
not a replacement for the shared session-management
contract.

### 9. Results Context

The load\_context callback must provide authorized
server-side results for the active session.

The component context requires:

- resume\_id
- mode
- resume\_processing\_version
- release\_status
- bundle

An optional accepted\_primary\_code may be provided when
supported by trusted upstream occupational evidence.

The jobs and careers results must agree with the context
resume ID, mode, version and release status.

The shared application must additionally enforce actual
session ownership and data snapshot consistency.

The component rejects result ID inconsistencies, duplicate
job IDs and prohibited direct-career overlap.

A selected direct job ID outside the current recommendation
results returns HTTP 404.

Unavailable results return HTTP 409.

Result responses include private, no-store cache control.

### 10. Shared Layout

The render\_page callback receives:

- title
- body
- stylesheet\_paths

The body is rendered using Jinja template macros.

The shared application must provide the common layout,
sidebar, navigation and responsive viewport configuration.

HTML escaping must remain enabled.

Do not insert untrusted resume or job data into raw HTML.

The component CSS files must be included for their
corresponding pages.

The local browser preview is a development and validation
tool only. Its minimal page wrapper is not the final shared
NEXORA layout.

### 11. Cross-Component Navigation

The profile\_url callback must return the appropriate
current-profile URL.

The skill\_gaps\_url callback must construct the correct
downstream URL for the selected job ID.

The exact selected job ID must be preserved.

The shared application and the skill-gap component must
verify that the selected job belongs to the active
candidate's authorized recommendation results.

The preview-only profile and skill-gap routes must not
be used as production routes.

Local browser validation confirmed correct transfer of
the selected job ID to the preview destination.

Actual downstream navigation remains an integration task.

### 12. Ranking Method

The original configured hybrid ranking method is preserved:

S = 0.7T + 0.3E

T = Title similarity

E = Smoothed ESCO alignment

E = m / (j + 3)

where comparable skill evidence is available.

m = Matched skill count
j = Job skill count

The displayed score and its contributions are provided
by the backend.

The interface does not independently recalculate ranking
scores.

The original title-diversity and retrieval policies remain
in effect.

The recommendation score is not a hiring probability.

Skill coverage is distinct from the ranking score.

Missing skill evidence is not interpreted as confirmed
absence of candidate skills.

ONET occupational mapping is not a required condition
for direct job recommendations.

### 13. Career Exploration Policy

Career exploration uses the preserved related-occupation
reference and accepted occupational mappings.

The original career rank and relationship tiers are
preserved.

Career opportunities remain separate from direct job
recommendations.

No additional suitability or recommendation score is
assigned to career opportunities.

The following disclaimer must remain visible:

These opportunities are provided for career exploration.
Candidate eligibility has not been verified.

Missing occupational evidence or unavailable related
opportunities must not generate invented career paths.

### 14. Job Data Presentation

Job descriptions originate from the verified archived
job source.

The original required\_skills metadata is displayed
separately from accepted ESCO skill evidence.

Broad source categories must not be presented as verified
skill requirements.

Empty source metadata is displayed as Not available.

The LinkedIn dataset contains historical postings.

Current vacancy availability is not verified.

Original posting URLs and employment types are not
invented when unavailable in the reference data.

### 15. Local Validation Summary

Resume profiles: 2481
LinkedIn job records: 123842
Eligible resumes: 2476
Resumes receiving direct recommendations: 2472
Direct recommendations: 12355
Recommendation coverage: 99.84%

Resumes receiving five recommendations: 2470
Resumes receiving partial recommendations: 2
Eligible resumes without recommendations: 4

Career opportunities: 2105
Resumes receiving career opportunities: 421
Career policy statuses: 433

Duplicate direct recommendation pairs: 0
Duplicate career opportunity pairs: 0
Direct-career overlap: 0

Available ranking skill evidence: 11990
Unknown ranking skill evidence: 365

The evidence counts refer to the ranking snapshot, not
the downstream skill-gap classification results.

### 16. Test Evidence

Distinct tests passed across separate executions:

- Backend regression tests: 60
- Career presentation tests: 5
- Route tests: 13
- Job presentation helper tests: 6
- Additional display integration tests: 4

Total distinct successful tests: 88

The backend regression suite reported OK for all 60 tests,
but its process required manual termination afterward.
A normal exit code was therefore not established for
that execution.

The later responsive preview regression run completed:

17/17 PASS
37.216 seconds
Exit code: 0

The final component validation completed:

45/45 PASS
Reference integrity: 199/199
Python syntax: 23 files
Required component files: 22/22
Exit code: 0

The final validation was a lightweight structural,
reference-data and recorded-evidence check. It was not
a new execution of the complete backend regression suite.

See:

- job\_details\_full\_regression\_validation.txt
- jobs\_routes\_validation.txt
- job\_presentation\_validation.txt
- job\_display\_integration\_validation.txt
- responsive\_preview\_validation.txt
- final\_component\_validation.txt

### 17. Local Visual Validation

The job recommendations and career exploration pages
were reviewed using actual stored demo results.

Local screenshots cover desktop and narrow-screen layouts,
job details, career relationships and empty-result examples.

The local preview viewport was corrected without changing
the component's research logic.

The final shared layout and navigation must be visually
validated again after integration.

### 18. Integration Responsibilities

Layan:

- Recommendation and career runtime interfaces.
- Job and career results and presentation.
- Explainable recommendation scores.
- Component routes, tests and documentation.

Shared application:

- Application factory and Blueprint registration.
- Session ownership and server-side result storage.
- Shared layout and navigation.
- Snapshot consistency.
- Cross-component orchestration.

Upstream components:

- Actual PDF processing.
- Candidate profile construction.
- Accepted ESCO skill evidence.
- Accepted primary occupational evidence.

Downstream skill-gap component:

- Consumption of the exact direct recommendation results.
- Preservation of resume IDs, job IDs, ranks and scores.
- Skill-gap and course recommendation integration.

### 19. Remaining Shared Acceptance Checks

- Confirm the common data contract and callback adapters.
- Register the Blueprint in the shared application.
- Connect the actual profile and skill-gap destinations.
- Verify session isolation using the shared session system.
- Verify the complete demo-mode journey.
- Verify the actual external PDF journey.
- Confirm selected data snapshot consistency.
- Measure integrated runtime and navigation performance.
- Verify the final layout with the common sidebar.
- Confirm all cross-component IDs, ranks and scores.

The component's local empty-result explanation uses the
recorded retrieval status. It does not invent a more
specific retrieval failure cause when the stored status
does not distinguish one.

### 20. Delivery and Data Protection

Do not commit private resumes, confidential source data,
local virtual environments, temporary caches or sensitive
configuration to the shared repository.

Deliver reference data through the agreed private team
mechanism.

Retain original sources and development backups separately.

Use the final component files directly. Do not rerun the
numbered update scripts to reconstruct them.

Final independent component validation: PASS.

Shared application acceptance: pending integration.
