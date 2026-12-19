\# NEXORA - Shared Integration Policy



\## 1. Purpose



Define the shared integration policy for external resume

processing, recommendation readiness, skill evidence, and

inter-module data exchange.



The policy preserves approved research algorithms,

configurations, scoring, ranking, and research outputs.



\## 2. Decision Status



\- Selected integration approach: Option B.

\- Platform owner: Sereen.

\- Implementation status: Pending component interface verification.

\- Policy scope: Shared website integration.

\- Research algorithms must remain unchanged.



Final implementation requires verification against the actual

interfaces of all participating components.



\## 3. Option B



Option B allows the user to provide a professional title

for an external resume when required.



The supplied title may be passed to the recommendation

engine through the approved adapter.



The system must preserve the origin of the professional title.



A user-provided title must not be presented as information

automatically extracted from the resume.



Missing employment history, experience, dates, and skills

must not be fabricated.



The presence of a professional title alone does not establish

recommendation readiness.



\## 4. Input Modes



\### Demo Mode



\- Use the approved existing resume profiles and data snapshot.

\- Preserve approved recommendation ranks and scores.

\- Preserve associated skill and learning outputs.

\- Do not mix incompatible data versions.



\### External Resume Mode



\- Process the newly submitted resume.

\- Preserve its independently generated resume identifier.

\- Use the actual available professional information.

\- Apply Option B when required.

\- Execute the approved recommendation components.

\- Never reuse precomputed results belonging to another resume.



\## 5. Candidate Profile Contract



The proposed shared candidate profile includes:



| Field | Proposed Type | Purpose |

|---|---|---|

| resume\_id | string | Candidate identifier |

| professional\_title | string or null | Professional title |

| accepted\_esco\_uris | list or null | Accepted skill identifiers |

| extraction\_status | string | Resume extraction state |

| skills\_status | string | Skill extraction and mapping state |

| data\_snapshot | string or null | Applicable approved data snapshot |



Professional title provenance must also be preserved.



The exact provenance field name, extraction status values,

required fields, and nullability rules require confirmation

against the actual resume component interface.



No unresolved field definition shall be treated as a

verified implementation requirement.



\## 6. Skills Status Policy



The proposed shared skills\_status values are:



\### extracted



Skill extraction produced at least one accepted ESCO skill.



\### no\_accepted\_esco



Skill mentions were extracted, but no ESCO skill mapping

was accepted.



\### none\_extracted



No skill mentions were extracted.



These states must remain distinct.



A processing failure must not be silently interpreted as

none\_extracted.



The extraction status and missing information must be

preserved according to the upstream contract.



The final consistency rules between extraction\_status,

skills\_status, and accepted\_esco\_uris require interface

verification.



\## 7. Matching Readiness Policy



The platform is responsible for determining

usable\_for\_matching\_final for external candidates.



Readiness must not be automatically set to True.



Before enabling recommendation execution, the platform must:



\- Validate the candidate identifier.

\- Validate the available professional information.

\- Validate the skill evidence representation.

\- Verify the applicable data snapshot.

\- Apply the actual eligibility conditions of the

&#x20; approved recommendation engine.

\- Preserve the existing research restrictions and fallbacks.



Incomplete information must be handled according to the

approved engine requirements.



Missing or unsuccessful processing must not be interpreted

as successful readiness.



If readiness cannot be established, recommendation execution

must remain blocked until the relevant issue is resolved.



The final executable readiness conditions require

verification against the recommendation engine source code.



\## 8. Inter-Module Adapter



A shared adapter may translate compatible field names

and representations without modifying scientific evidence.



The proposed mapping for the recommendation component is:



\- accepted\_esco\_uris to esco\_skill\_uris.



This mapping must be verified against the actual engine

interface before implementation.



The adapter must preserve identifiers, semantic meaning,

missing values, and approved evidence.



It must not fabricate fields or perform undocumented

skill normalization.



\## 9. Recommendation Integrity



\- Preserve approved scoring and ranking.

\- Preserve recommendation identifiers.

\- Preserve the distinction between direct recommendations

&#x20; and exploratory career opportunities.

\- Do not interpret recommendation scores as hiring

&#x20; probabilities.

\- Do not modify recommendations to improve visual outputs.



\## 10. Skill-Gap and Learning Integrity



\- Consume the approved recommendation and skill evidence

&#x20; interfaces.

\- Preserve resume\_id, job\_id, rank, and score.

\- Preserve the distinction between matched, not evidenced,

&#x20; and requires verification.

\- Unknown evidence must not be treated as zero coverage.

\- Preserve approved course mapping and prioritization policies.

\- Preserve course-to-skill and course-to-job traceability.



\## 11. Pending Interface Verification



\- External candidate profile example.

\- Professional title provenance field.

\- Final extraction status definitions.

\- Final skills status consistency rules.

\- Recommendation engine eligibility conditions.

\- Final recommendation input and output schemas.

\- Skill-gap component input schema and entry point.

\- Approved shared data snapshot.



\## 12. Acceptance Criteria



The integration policy can be finalized for execution when:



\- Actual component interfaces have been verified.

\- Shared contracts and adapter mappings are consistent.

\- Matching readiness conditions are explicitly defined.

\- Demo and external modes remain isolated.

\- Research algorithms and configurations remain unchanged.

\- Contract and integration tests pass.

\- No unsupported results are generated.

