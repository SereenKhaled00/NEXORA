\# NEXORA - Component Integration Guide



\## 1. Purpose



This guide defines the shared integration requirements

for the NEXORA web application.



All components must operate within a single Flask

application while preserving their validated research

logic, data integrity, and individual responsibilities.



\## 2. Shared Architecture



The application uses a central Flask application

factory and separate component Blueprints.



Shared platform:

\- app/main/

\- app/shared/

\- app/templates/

\- app/static/



Resume component:

\- app/resume/



Job recommendation and career exploration:

\- app/jobs/



Skill-gap analysis and learning recommendations:

\- app/skills\_learning/



Component-specific implementation must remain within

its designated module.



\## 3. Shared Templates



The base application template is:



app/templates/base.html



Internal workspace pages must extend:



app/templates/dashboard.html



The dashboard provides the shared header, sidebar,

navigation, session reset controls, and footer.



Available template blocks:

\- workspace\_content

\- workspace\_css

\- workspace\_scripts



Available page variables:

\- workspace\_title

\- workspace\_description



Component templates must not duplicate the shared

sidebar, header, or session reset implementation.



\## 4. Shared Design System



Shared stylesheets:

\- app/static/css/main.css

\- app/static/css/dashboard.css



Approved design colors:

\- Primary Navy: #101F35

\- Premium Gold: #D4B16B

\- Emerald Green: #21866B

\- Background: #F5F7FA

\- Card Surface: #FFFFFF



Typography:

\- Inter

\- Segoe UI and Arial as fallback fonts



Component-specific styles must be scoped to avoid

conflicts with other components.



All pages must support desktop and mobile layouts.



\## 5. Navigation and Routes



Current shared endpoint names:



| Page | Endpoint |

| --- | --- |

| Home | main.home |

| Upload Resume | resume.upload |

| Profile | resume.profile |

| Job Matches | jobs.recommendations |

| Skill Gaps | skills\_learning.skill\_gaps |

| Learning | skills\_learning.learning |

| Career Paths | jobs.careers |

| Session Reset | main.start\_new\_session |



Navigation is managed centrally through:



app/shared/navigation.py



Existing endpoint names must be preserved unless

an integration change is explicitly approved.



\## 6. Session Management



The application uses centralized session management.



Shared modules:

\- app/shared/session\_store.py

\- app/shared/session\_manager.py

\- contracts/validators.py



Supported input modes:

\- demo

\- external



Supported processing states:

\- idle

\- processing

\- completed

\- partial

\- failed



Components must not introduce independent session

identifiers or conflicting session storage mechanisms.



Session reset must use the existing POST endpoint

and CSRF protection.



Result routes must remain protected.



Component-specific result readiness and session

ownership checks must be verified during integration.



\## 7. Research Data Integrity



Official research data must remain separate from

synthetic fixtures and development examples.



Integration requirements:

\- Use the approved research data snapshot.

\- Preserve validated algorithms and scoring policies.

\- Preserve identifiers as strings.

\- Preserve missing values instead of converting them to zero.

\- Do not fabricate recommendations or skill evidence.

\- Do not modify ranking results for presentation purposes.

\- Keep demo and external processing logically separate.

\- Preserve traceability between related outputs.

\- Verify component contracts before integration.



The final data snapshot and component-specific schemas

must be confirmed before operational integration.



\## 8. Privacy and Security



\- Do not commit personal resume data to Git.

\- Do not commit secret keys or credentials.

\- Do not expose local file paths in public responses.

\- Validate uploaded files before processing.

\- Restrict access to session-owned results.

\- Preserve session isolation.

\- Remove session-owned temporary data according

&#x20; to the approved cleanup policy.



Upload validation, temporary file cleanup, and

result ownership require integration verification.



\## 9. Development Preview



The dashboard development preview is available at:



/dev/dashboard



It is disabled by default and may only be enabled

explicitly for local development and testing.



Synthetic fixtures must not be treated as official

research results or production session data.



\## 10. Integration Procedure



Each component must be integrated independently.



1\. Receive the approved component package.

2\. Verify its files and dependencies.

3\. Review input and output contracts.

4\. Confirm compatibility with the approved environment.

5\. Verify research data and output integrity.

6\. Integrate through the shared application structure.

7\. Run component-specific tests.

8\. Run full application regression tests.

9\. Verify desktop and mobile interfaces.

10\. Record integration evidence.

11\. Commit the verified changes.



Unrelated components must not be modified without

review and explicit approval.



\## 11. Acceptance Requirements



A component is accepted only after its required

functional, data integrity, security, and interface

checks have passed.



Missing dependencies or incomplete outputs must

be documented rather than replaced with fabricated

results.



\## 12. Current Integration Status



The shared application foundation, session management,

schema validation, landing page, dashboard, and

navigation have been implemented.



The shared platform has 54 reported passing automated

tests before team component integration.



Team-specific operational integration, final data

verification, end-to-end testing, and deployment

remain pending.



This document defines integration requirements.

It does not certify that all requirements have

already been implemented or verified.

