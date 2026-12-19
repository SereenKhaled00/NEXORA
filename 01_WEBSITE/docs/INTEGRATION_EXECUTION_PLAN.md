\# NEXORA - Integration Execution Plan



\## 1. Objective



Integrate all approved member components into the shared

NEXORA website without modifying research algorithms,

configurations, or validated research outputs.



\## 2. Baseline



\- Platform baseline commit: f982341

\- Baseline automated tests: 162 passed

\- Python: 3.12.4

\- NumPy: 1.26.4

\- Pandas: 2.2.2

\- SciPy: 1.13.1

\- Scikit-learn: 1.4.2

\- Flask: 3.1.3



The baseline must remain recoverable throughout integration.



\## 3. Repository Organization



\- 01\_WEBSITE: Website platform and integrated components.

\- 02\_RESEARCH: Approved research source code and experiments.



Member handoffs must remain isolated until reviewed.



\## 4. Branch Ownership



| Branch | Owner | Responsibility |

|---|---|---|

| main | Sereen | Approved platform and integration |

| feature/resume | Maymona | Resume processing |

| feature/jobs | Layan | Recommendations and career exploration |

| feature/skills-learning | Salma | Skills and learning components |



Member contributions must be submitted through pull requests.



Direct member pushes to main, force pushes, and unauthorized

merges are prohibited by team agreement.



Branch protection is not technically enforced under

the current private repository configuration.



\## 5. Handoff Acceptance Checklist



For each member contribution, verify:



\- \[ ] Correct branch.

\- \[ ] Handoff commit identifier.

\- \[ ] Pull request available.

\- \[ ] Expected component files present.

\- \[ ] Research code separated from website files.

\- \[ ] Component entry points documented.

\- \[ ] Input and output contracts documented.

\- \[ ] Dependencies documented.

\- \[ ] Required data files identified.

\- \[ ] Data versions and SHA-256 available.

\- \[ ] Validation results available.

\- \[ ] Known limitations documented.

\- \[ ] No sensitive information committed.

\- \[ ] No unauthorized changes to shared platform files.



Handoff acceptance does not imply final integration approval.



\## 6. Integration Order



1\. Review all member handoff interfaces.

2\. Confirm the shared candidate profile contract.

3\. Integrate resume processing.

4\. Connect approved skill normalization outputs.

5\. Integrate direct job recommendations.

6\. Integrate career exploration.

7\. Integrate skill-gap analysis.

8\. Integrate learning recommendations.

9\. Connect session-bound workflow and result pages.

10\. Perform full system validation.



The exact runtime execution order must be confirmed against

the verified component dependencies.



\## 7. Dependency Management



The approved core research versions must remain unchanged.



Collect the following from every member:



\- Python version.

\- Complete pip freeze output.

\- pip check output.

\- Additional dependency requirements.



Establish the final requirements.txt only after verifying

compatibility across the integrated components.



No uncontrolled library upgrades or downgrades are permitted.



\## 8. Data Snapshot Selection



The final operational data snapshot must be explicitly approved.



Verify consistency among:



\- Resume profiles.

\- Resume-ESCO skill profiles.

\- Job reference data.

\- Job-ESCO skill profiles.

\- Direct recommendations.

\- Recommendation skill evidence.

\- Career opportunities.

\- Skill-gap outputs.

\- Approved course mappings.

\- Learning recommendation outputs.



Original research results and subsequent corrected or

validation results must remain distinguishable.



Do not mix outputs from different snapshots without

documented and validated compatibility.



No operational snapshot is approved by this document alone.



\## 9. Data Manifest



For every required operational or reference file, record:



\- Logical file identifier.

\- Actual filename.

\- Component owner.

\- Source and version.

\- Applicable data snapshot.

\- File size.

\- SHA-256 hash.

\- Required runtime mode.

\- Expected relative storage path.

\- Privacy or access restrictions.



Sensitive record contents must not appear in the manifest.



\## 10. Local Data Storage



Operational data may be stored under the ignored website

data directory after the final file layout is verified.



Proposed local structure:



\- data/reference/

\- data/approved\_snapshots/

\- data/runtime/



Session databases and temporary user files must use

protected local storage outside tracked Git files.



Private datasets, resumes, credentials, virtual environments,

and temporary files must not be committed.



Data transfer must respect access permissions and

applicable dataset restrictions.



\## 11. Pull Request Review Checklist



Before approving a pull request:



\- \[ ] Review all changed files.

\- \[ ] Confirm permitted scope of changes.

\- \[ ] Inspect component source before execution.

\- \[ ] Review dependency requirements.

\- \[ ] Verify data contracts and adapters.

\- \[ ] Verify approved configuration integrity.

\- \[ ] Verify source and output traceability.

\- \[ ] Check accidental disclosure of private information.

\- \[ ] Execute relevant tests in a controlled environment.

\- \[ ] Confirm existing platform regression tests pass.

\- \[ ] Record findings and unresolved issues.

\- \[ ] Obtain integration approval from Sereen.



Do not merge incompatible or unverified components into main.



\## 12. Final Integration Testing



The integrated system must undergo:



\- Environment compatibility testing.

\- Schema and contract validation.

\- Component integration testing.

\- Research regression testing.

\- Data integrity testing.

\- Demo mode testing.

\- External resume mode testing.

\- Session isolation testing.

\- Privacy and security testing.

\- Missing data and failure scenario testing.

\- End-to-end functional testing.

\- Visual and responsive validation.



\## 13. Research Integrity Acceptance



\- Recommendation scores and ranks remain consistent

&#x20; with approved outputs for the same inputs and configuration.

\- Direct and exploratory opportunities remain distinct.

\- Unknown evidence is not represented as zero coverage.

\- Approved mapping and learning policies remain unchanged.

\- No unsupported or fabricated results are displayed.



\## 14. Release Acceptance



Final release requires:



\- All required components integrated.

\- Approved operational data snapshot.

\- Final compatible requirements.txt.

\- Verified runtime modes.

\- Successful final validation.

\- Updated documentation.

\- Final Git commit and verified backup.

\- Integration Lead approval.

