\# NEXORA

## Repository Layout

Run all website commands from the 01_WEBSITE directory.

For the existing integration workspace, activate the virtual environment from the repository root before entering 01_WEBSITE.

For a fresh installation, a local .venv inside 01_WEBSITE is also supported.

The 02_RESEARCH directory is separate from the web application.




Intelligent Career Guidance Platform



NEXORA is a graduation project that integrates resume

processing, job recommendations, career exploration,

skill-gap analysis, and course recommendations.



\## Project Status



The shared application foundation is implemented.



Final research component integration and end-to-end

validation are in progress.



\## Development Environment



| Dependency | Required Version |

|---|---|

| Python | 3.12.4 |

| NumPy | 1.26.4 |

| Pandas | 2.2.2 |

| SciPy | 1.13.1 |

| Scikit-learn | 1.4.2 |

| Flask | 3.1.3 |



The initial development dependency versions are recorded in:



requirements-dev.txt



The final requirements.txt will be established after all

module dependencies have been verified and integrated.



\## Windows Setup



For a new development environment, first verify the

installed Python version.



```cmd

py -3.12 --version

```



The required version is Python 3.12.4.



Create the project virtual environment only if it

does not already exist.



```cmd

py -3.12 -m venv .venv

```



Activate the virtual environment.



```cmd

.venv\Scripts\activate

```



For a new environment, install the pinned development

dependencies.



```cmd

python -m pip install -r requirements-dev.txt

```



Existing validated environments should be preserved.



\## Environment Validation



```cmd

python check\_environment.py

```



The validation checks Python, the project virtual environment,

pinned development dependency versions, and package compatibility.



\## Application Startup Check



```cmd

python run.py --check

```



Expected output:



```text

Application Startup Check: PASS

Health Endpoint: PASS

```



\## Running the Application



```cmd

python run.py

```



Open:



http://127.0.0.1:5000



The local health endpoint is available at:



http://127.0.0.1:5000/health



Press Ctrl+C to stop the development server.



The launcher binds to the local loopback interface

and disables debug mode.



\## Session Configuration



The local launcher generates a temporary random secret key

when NEXORA\_SECRET\_KEY is not configured.



Browser sessions using that temporary key do not persist

across server restarts.



Secret keys must never be committed to Git.



Production deployment requires separate configuration,

HTTPS, and appropriate secret management.



\## Automated Testing



Run the complete local test suite:



```cmd

python -m unittest discover -s tests -v

```



Review dependency compatibility:



```cmd

python -m pip check

```



\## Shared Application Structure



```text

NEXORA\_WEB/

&#x20;   app/

&#x20;       main/

&#x20;       resume/

&#x20;       jobs/

&#x20;       skills\_learning/

&#x20;       shared/

&#x20;       templates/

&#x20;       static/

&#x20;       config.py

&#x20;       \_\_init\_\_.py

&#x20;   contracts/

&#x20;   docs/

&#x20;   fixtures/

&#x20;   tests/

&#x20;   run.py

&#x20;   check\_environment.py

&#x20;   requirements-dev.txt

&#x20;   README.md

```



\## Integration Documentation



\- docs/ENVIRONMENT.md

\- docs/INTEGRATION\_GUIDE.md

\- docs/contracts/COMMON\_RULES.md

\- docs/contracts/SESSION\_CONTEXT.md

\- docs/SECURITY\_AND\_PRIVACY.md

\- docs/ERROR\_HANDLING.md

\- docs/SHARED\_UI\_COMPONENTS.md

\- docs/WORKFLOW.md



\## Research Integrity



Approved research algorithms, configurations,

and operational data must remain unchanged

during website integration.



Demo data and external resume processing

must remain logically separated.



Synthetic fixtures are restricted to testing

and development.



The final operational dataset must be validated

before integrated system evaluation.



\## Privacy and Version Control



Sensitive resume information, session databases,

temporary uploads, secret keys, and local environments

must not be committed to Git.



\## Project Ownership



NEXORA Graduation Project



Shared platform and integration maintained

by the Platform and Integration Lead.
