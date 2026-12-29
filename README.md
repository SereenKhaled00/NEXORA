# NEXORA

Intelligent Career Guidance Platform - Graduation Project

## Repository Structure

- [01_WEBSITE](01_WEBSITE/README.md): Integrated web application.

- [02_RESEARCH](02_RESEARCH/README.md): Research code,

  algorithms, experiments, and evaluation.

## Development Team

| Member | Responsibility |
|---|---|
| Sereen | Platform and Integration Lead |
| Maymona | Resume Processing |
| Layan | Job Recommendations and Career Exploration |
| Salma | Skill Normalization, Skill-Gap Analysis and Learning |

## Development Branches

- main: Integration and approved project baseline.

- feature/resume: Resume Processing.

- feature/jobs: Job Recommendations and Career Exploration.

- feature/skills-learning: Skills and Learning Recommendations.

## Collaboration Policy

- Work on the assigned development branch.

- Submit changes through a Pull Request.

- Do not push directly to main without integration approval.

- Do not force push or delete shared branches.

- Preserve approved research algorithms and configurations.

- Do not commit credentials, private datasets, resumes,

  local databases, or virtual environments.

## Release status (29 December 2026)

The team merged the [website](01_WEBSITE/README.md) and
[research components](02_RESEARCH/README.md) into main at `48f0a39`.
The Windows operational delivery uses revision `444f5d7` and Python 3.12.4.
Earlier references to pending contributions or candidate handoffs describe
the status at the time of archiving. Frozen files and manifests retain that history.

The integration workstation reported 223 passing tests. The 148-test startup
log and 162-test baseline log document earlier runs. The fourth-round review
identified 223 test definitions. The supervisor still needs to review
the revision-specific test log and demonstration video (AUD-03).

### Operational results

Job recommendation and career exploration use a title weight of 0.70, an
ESCO weight of 0.30, smoothing of 3 and a maximum of five recommendations.
The operational outputs contain 12,355 direct recommendation pairs and
2,105 career opportunities. The configuration is fixed for this release.

### Evaluation scope

- **AUD-04 (resume skills).** The primary reference F1 remains 0.400.
  The deterministic adjudication is exploratory. The team excluded AI draft
  decisions from all metrics. Restricted inspection of decisions, rules and
  bounds code and formal approval of the alternative scope remain pending.
- **AUD-09 (raw phrases).** The earlier AI-only evaluation and blank review
  template predate the internal human review of 26 December 2026. One reviewer
  knew aggregate results but could not see individual AI judgments. The reviewer
  confirmed 20 of 24 accepted mappings (83.33% precision). Accepted mappings
  covered 24 of 200 phrases (12%). This study establishes neither recall nor
  external validation. The dated register and protocol await private inspection.
- **AUD-10 (job and ESCO links).** A single AI reviewer classified 69 of 100
  links as supported, 22 as unsupported and 9 as uncertain. Support among
  determinate cases was 69/91 (75.82%). The team prepared a reproducible
  30-case subset without independent human labeling. The register, rubric
  and subset await restricted review and the AI-only scope awaits approval.

### Access and evidence

- Public source includes code, setup instructions and selected research evidence.
- Historical archives preserve original configurations, results and handoff labels.
- The private runtime package supplies selected authorized data for the website.
  A public checkout alone cannot reproduce the integrated demonstration.
- Restricted research records include case-level decisions and completed review
  registers. Share them only with authorized reviewers through an approved
  secure channel. Keep personal data and private archives out of Git.
