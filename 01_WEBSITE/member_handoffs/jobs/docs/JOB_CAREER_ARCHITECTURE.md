# NEXORA Job and Career Component Architecture

## 1. Scope

This document describes the independently implemented
Job Recommendations and Career Exploration component.

The component is intended for integration into the
single shared NEXORA Flask application.

The local preview is a development tool, not a separate
production application.

## 2. Component Architecture

```mermaid
flowchart TD
    A[Authorized Candidate Input] --> B[JobCareerRuntime]
    B --> C[RecommendationService]
    B --> D[CareerService]
    R[Verified Reference Data] --> C
    R --> D
    C --> E[RankingAdapter]
    C --> F[Score Explanation]
    C --> G[Job Details]
    D --> G
    C --> H[Combined Results Bundle]
    D --> H
    H --> I[Shared Server-Side Results Context]
    I --> J[Jobs Blueprint]
    J --> K[Job Recommendations and Details]
    J --> L[Career Presentation]
    L --> M[Career Exploration Page]
    K --> N[Skill-Gap Integration]
```

The shared candidate input, server-side session context
and downstream skill-gap destination represent integration
boundaries.

Their final shared implementations are not replaced by
the local component.

## 3. Runtime and Service Responsibilities

| Module | Responsibility |
|---|---|
| runtime.py | Reusable runtime and service initialization |
| services.py | Direct recommendations and associated evidence |
| ranking_adapter.py | Preserved research engine interface |
| career_service.py | Related-occupation exploration |
| score_explanation.py | Verified score components and contributions |
| job_description_source.py | Original job-description retrieval |
| job_details.py | Structured job information and explanations |
| career_presentation.py | Career and occupation presentation |
| job_presentation.py | Display-only metadata and empty-state formatting |
| routes.py | Flask Blueprint and result navigation |

The research reference files remain read-only.

Presentation helpers do not modify ranking scores,
recommendation membership or original career ranks.

## 4. Demo Mode Data Flow

1. The shared application identifies an authorized demo
   resume using its original resume_id.

2. JobCareerRuntime.demo(resume_id) retrieves the stored
   corrected operational results.

3. RecommendationService prepares the direct results,
   skill evidence, job details and score explanations.

4. CareerService prepares the stored exploratory results.

5. The runtime returns the combined jobs and careers bundle.

6. The shared application stores the authorized results
   in its server-side session context.

7. The component Blueprint renders the requested page.

Stored demo results are used without rerunning the
ranking engine.

## 5. External Resume Data Flow

```mermaid
flowchart TD
    A[External PDF] --> B[Upstream Resume Processing]
    B --> C[Accepted ESCO Normalization]
    C --> D[Engine-Compatible Candidate Profile]
    D --> E[JobCareerRuntime.external]
    E --> F[Direct Retrieval and Ranking]
    F --> G[Related-Occupation Exploration]
    F --> H[Direct Results and Evidence]
    G --> I[Combined Results Bundle]
    H --> I
    I --> J[Shared Results Context]
```

External PDF extraction and skill normalization belong
to the upstream components.

The job and career runtime receives the processed profile,
not the raw PDF.

The actual external PDF journey must be validated after
integration with the upstream and shared components.

Stored demo results must never substitute for external
candidate results.

## 6. Ranking and Explanation Flow

The preserved ranking configuration uses:

S = 0.7T + 0.3E

E = m / (j + 3)

The alignment formula applies when comparable skill
evidence is available.

The backend supplies the actual score, title similarity,
smoothed ESCO alignment, configured weights and weighted
contributions.

The frontend displays those values without independently
recalculating the recommendation score.

The ranking score is not a hiring probability.

## 7. Career Exploration Flow

CareerService uses the accepted primary occupation
evidence and the preserved ONET relationship reference.

The original exploratory ordering and relationship tiers
are retained.

Direct recommendation pairs are excluded from the career
opportunities.

CareerPresentation prepares occupation labels and
relationship information for display without altering
the original opportunity ranks.

Candidate eligibility is not verified.

No direct recommendation score is assigned to career
opportunities.

## 8. Frontend and Navigation

The component provides:

- GET /jobs
- GET /jobs/<job_id>
- GET /careers

The Blueprint obtains already computed results through
its load_context callback.

Job selection retrieves the selected record from the
current authorized result set.

The requested job identifier must belong to that set.

Selecting a job or navigating between the component
pages does not rerun the ranking engine.

The templates use backend values and HTML escaping.

The CSS files provide local desktop and narrow-screen
presentation.

The shared application supplies the final layout,
sidebar, navigation and session implementation.

## 9. Cross-Component Data Flow

Upstream:

- Candidate identity.
- Professional title and occupational evidence.
- Accepted ESCO skill identifiers.
- Engine-compatible candidate profile.

Downstream:

- resume_id.
- job_id.
- rank.
- Original recommendation_score.
- Relevant ranking evidence.

The exact direct recommendation keys and scores must
be preserved when passing results to the skill-gap
component.

The downstream skill-gap classification follows its
own approved evidence policy.

## 10. Reference Data and Reproducibility

The local reference root is:

reference/corrected_source/

The runtime uses the corrected v1.2 operational snapshot.

The reference manifest and original source configuration
are retained unchanged.

All 199 manifest entries passed the final local SHA-256
and file-size verification.

The preserved release-status metadata remains distinct
from the previously communicated operational rerun approval.

## 11. Security and Integration Boundaries

The shared application must enforce actual session
ownership, authorized result access and snapshot consistency.

The component checks result-context consistency,
selected job membership, duplicate job identifiers
and prohibited direct-career overlap.

Local preview routes are not production routes.

Private resumes, sensitive datasets and confidential
configuration must not be committed to GitHub.

## 12. Validation Status

The independent component has passed its local functional,
presentation, reference-data and structural validation.

Recorded distinct successful tests: 88.

Final component validation checks: 45/45.

Reference integrity verification: 199/199.

The final integrated session security, external PDF
workflow, cross-component navigation and shared layout
remain subject to team integration testing.

See the integration guide and both data contract
documents for the implemented interfaces.
