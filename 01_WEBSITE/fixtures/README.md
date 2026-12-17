\# NEXORA Synthetic Fixtures



\## Purpose



This directory contains synthetic data fixtures used

for development, contract validation, and automated testing.



\## Available Fixtures



| File | Purpose |

| --- | --- |

| contracts/session\_context.json | Idle session |

| contracts/demo\_session\_context.json | Completed demo session |

| contracts/external\_session\_context.json | Completed external session |



\## Usage Rules



\- All fixture data is synthetic.

\- Fixtures contain no real personal information.

\- Fixtures are not official research data.

\- Fixtures must not be used to generate official results.

\- Synthetic identifiers must remain strings.

\- Missing values must remain null.

\- All timestamps must use UTC.

\- Fixed timestamps are intended for structural testing.

\- Demo and external input modes must remain separate.

\- Fixtures must not be loaded into production session storage.

\- Team-specific data contracts must be confirmed before integration.



\## Validation



All session fixtures are validated against the session

context contract using contracts/validators.py.



Automated fixture tests are available in:



tests/test\_fixtures.py



\## Research Integrity



Synthetic fixtures support software development only.

They do not represent actual resume processing,

job recommendations, skill-gap analysis, course

recommendations, or career opportunities.



Official research datasets and operational results

must remain separate from synthetic fixtures.

