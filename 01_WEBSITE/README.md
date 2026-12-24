# NEXORA

NEXORA is a graduation project for career guidance. It turns a PDF resume or an approved demo profile into job recommendations, skill evidence, course suggestions and related career opportunities. Results depend on the available evidence and do not guarantee eligibility or employment.

## Start on the configured Windows workstation

1. Open `01_WEBSITE` and double-click `Start_NEXORA.cmd`.
2. Keep the terminal open. The launcher checks the local configuration and opens [NEXORA](http://127.0.0.1:5001/).
3. Select **Get Started** and upload a PDF or choose a demo resume. Review the profile and supply a professional title if prompted.
4. Select **Find Job Matches**. Open a job to explore **Skill Gaps**, **Learning** and **Course Traceability**. **Career Paths** may contain no results for some profiles.
5. Press Ctrl+C in the server window when finished. Restart after template, configuration or data changes.

The launcher expects the project at `%USERPROFILE%\\NEXORA_WEB\\01_WEBSITE` and the interpreter at `%USERPROFILE%\\NEXORA_INTEGRATION_VENV\\Scripts\\python.exe`. A desktop shortcut can point to the launcher. If port 5001 is busy, stop the previous NEXORA instance before restarting.

## Set up a different computer

Read [Environment and data setup](docs/ENVIRONMENT.md) before installation. The repository requires separate authorized data and the verified skills component. A Git checkout alone cannot reproduce the integrated demonstration.

Use Windows, Python 3.12.4 and [requirements.txt](requirements.txt) for the recorded integration environment. Keep the original development baseline in `requirements-dev.txt`. Run commands from `01_WEBSITE`. The sibling `02_RESEARCH` directory is separate.

## Validation and limitations

The integration workstation reported 223 tests passing after the landing-page update. Repeat the [checks](docs/ENVIRONMENT.md#validation) after setup on each machine. The health endpoint checks application startup only. Verify job ranking, skills and courses with an approved demo as well.

Use one local server process. The launcher binds to loopback with debugging disabled. A temporary session key is generated when `NEXORA_SECRET_KEY` is unset. Restarting then invalidates previous sessions. Use a new session between demonstrations.

Keep resumes, private datasets, local settings, credentials, databases, backups and virtual environments outside Git. Use only the approved synthetic PDF for tests. Preserve approved ranking, evidence and course mappings. Review [security and privacy](docs/SECURITY_AND_PRIVACY.md), [data integrity](docs/DATA_INTEGRITY.md) and the [workflow](docs/WORKFLOW.md).

## Team

- Sereen — platform and integration
- Maymona — resume processing
- Layan — job recommendations and career exploration
- Salma — skill normalization, skill-gap analysis and learning recommendations
