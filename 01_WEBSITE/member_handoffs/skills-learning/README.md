# NEXORA - Skills and Learning Website Component

## Scope

This handoff contains Salma's skills and learning component,
including skill normalization, skill-gap analysis, course
recommendations, learning pages, and recommendation traceability.

## Repository Content

- Component source code
- HTML templates and CSS
- Integration instructions
- Dependency specifications
- Selected tests and validation documentation

The original research algorithms and ranking policies are unchanged.

## Private Runtime Dependencies

This repository directory is a source-code handoff, not a
self-contained runtime distribution.

The complete authorized private package is:

NEXORA_SALMA_FINAL_HANDOFF.zip

SHA256:
2DDB45D3E5095D0749EE2EA41760A3B0C4E007A2840F146981C871FB399ED3BA

Archive file count: 112

The private package contains the runtime datasets, reference
tables, manifests, complete tests, and original documentation.

Candidate identifiers and candidate-linked runtime data are
excluded from this GitHub handoff.

## Environment

Python 3.12.4

Dependency specification:
Documentation/requirements_salma.txt

Integration instructions:
Integration_Handoff/INTEGRATION_GUIDE.md

## Full Validation

Extract the verified private package into a separate workspace.
Create an isolated Python environment and install the documented
dependencies.

From the extracted package root, run:

    .\.venv\Scripts\python.exe -B .\Tests\run_final_regression.py

The previous full regression recorded 243 passing tests
across 17 suites on December 20, 2026.

This is historical validation evidence. A fresh regression and
cross-machine validation must be reported separately.

The GitHub-only directory does not contain all fixtures and
manifests required to reproduce the full regression.

## Integration Policy

Preserve the shared platform contracts and session isolation.
Do not modify other members' components without coordination.
Do not publish private runtime datasets or candidate records.

Final integration and merging remain subject to team approval.
