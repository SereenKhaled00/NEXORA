\# NEXORA - Workflow Foundation



\## 1. Purpose



Provide centralized server-side workflow state management

for the integrated NEXORA application.



The workflow foundation preserves session isolation,

input mode separation, and data snapshot traceability.



\## 2. Implementation Files



\- app/shared/workflow.py

\- app/shared/workflow\_manager.py

\- tests/test\_workflow.py

\- tests/test\_workflow\_manager.py

\- docs/WORKFLOW\_TEST\_RESULTS.txt



\## 3. Supported Processing States



| State | Description |

|---|---|

| idle | Processing has not started |

| processing | Processing is in progress |

| completed | Processing has completed |

| partial | Processing has produced partial results |

| failed | Processing has failed |



\## 4. State Transitions



Supported transitions:



\- idle to processing

\- processing to completed

\- processing to partial

\- processing to failed



Final states cannot restart processing within the same session.

A new session is required.



\## 5. Input Mode Separation



\### Demo Mode



The workflow requires an existing resume identifier

and a data snapshot identifier before processing starts.



The integration layer must verify that the selected resume

belongs to the approved demo dataset.



\### External Resume Mode



Processing may begin before a resume identifier is available.



An external resume identifier may be assigned

once the corresponding module produces it.



The assigned identifier cannot be replaced with a

different identifier within the same workflow.



External resumes must never receive precomputed

recommendations belonging to demo resumes.



\## 6. Session Integration



Workflow metadata is maintained in the existing

server-side session database.



The workflow updates are performed within

SQLite transactions.



Expired or deleted sessions are rejected.



The workflow manager obtains the active session

through the existing session management interface.



Client-provided session identifiers must not be

used to authorize workflow operations.



\## 7. Shared Workflow Interface



| Function | Responsibility |

|---|---|

| get\_workflow\_context | Retrieve current workflow metadata |

| start\_current\_workflow | Begin processing |

| bind\_current\_external\_resume | Associate an external resume |

| finish\_current\_workflow | Record the final processing state |



\## 8. Proposed Integrated Processing Sequence



The final execution sequence will coordinate:



\- Resume input and profile generation.

\- Approved skill normalization interfaces.

\- Direct job recommendations.

\- Career exploration opportunities.

\- Skill-gap analysis.

\- Course recommendations.



The exact dependencies and execution order

must be verified against the delivered module interfaces.



\## 9. Research Integrity



The workflow foundation does not modify:



\- Research algorithms.

\- Recommendation scores or rankings.

\- Approved research configurations.

\- Skill mapping policies.

\- Operational datasets.

\- Research dependency versions.



\## 10. Validation



Workflow tests cover valid state transitions,

invalid transitions, input mode separation,

resume identifier binding, expired sessions,

deleted sessions, session isolation,

concurrent processing attempts, and session reset.



Detailed regression evidence is maintained in:



docs/WORKFLOW\_TEST\_RESULTS.txt



\## 11. Pending Integration Requirements



The following requirements must be completed

during module integration:



\- Verify actual module input and output contracts.

\- Validate resume and data snapshot existence.

\- Implement the integrated execution coordinator.

\- Validate each stage output.

\- Store results under the correct session and resume.

\- Define completion and partial-result criteria.

\- Connect workflow states to application pages.

\- Enforce result-specific readiness and access checks.

\- Validate temporary data cleanup and failure recovery.

\- Perform end-to-end regression testing.



Workflow state management alone does not establish

the availability or validity of module results.



\## 12. Implementation Status



Workflow state management: Implemented.



Current-session workflow interface: Implemented.



Integrated module execution: Pending team integration.



\## 13. Ownership



Owner: Platform and Integration Lead.
