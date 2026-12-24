# NEXORA integration environment

## Windows setup

Use **Command Prompt (CMD)**. Place the repository at `%USERPROFILE%\\NEXORA_WEB`. Run the following from a fresh account with Python 3.12.4 available. Confirm the version before creating the environment. Preserve existing validated environments.

```cmd
cd /d "%USERPROFILE%\\NEXORA_WEB\\01_WEBSITE"
py -3.12 --version
```

For a new installation only, run the following commands one at a time. Stop if any command fails.

```cmd
py -3.12 -m venv "%USERPROFILE%\\NEXORA_INTEGRATION_VENV"
set "NX_PY=%USERPROFILE%\\NEXORA_INTEGRATION_VENV\\Scripts\\python.exe"
"%NX_PY%" -m pip install -r requirements.txt
"%NX_PY%" -m pip check
```

The 29 pins reproduce the installed package inventory, including test tools. The workstation used pip 24.0. Package availability and a fresh installation on a second machine still require verification. If a pin is unavailable, obtain the approved package source from the team before changing versions.

## Private resources

Obtain the approved handoffs separately. Keep the directory structure, source code and verified manifests intact. Use the following paths relative to `%USERPROFILE%\\NEXORA_INTEGRATION_LAB` for the default launcher.

| Setting | Default relative path | Purpose |
|---|---|---|
| NEXORA_PATHS_FILE | NEXORA_PATHS_562a4a8.json | Local resume configuration |
| NEXORA_REFERENCE_ROOT | LAYAN/NEXORA_LAYAN_FINAL_HANDOFF/04_REFERENCE_DATA_PRIVATE/reference/corrected_source | Job and career references |
| NEXORA_SALMA_ROOT | SALMA_2ddb45d3 | Skills source, Integration_Handoff and Runtime_Data |
| NX10_TEST_ROOT | MAYMONA_epdor6s_/data | Resume test data |
| NX10_TEST_PDF | MAYMONA_epdor6s_/website/docs/external_example/SYNTHETIC_EXTERNAL_RESUME.pdf | Approved synthetic fixture |

The external JSON file must contain the key `RESUME_DATA_DIR` with the absolute path to the resume data directory for this account. Preserve other keys in an existing configuration. Example for a new local file, replacing USERNAME with the actual account name:

```json
{
  "RESUME_DATA_DIR": "C:/Users/USERNAME/NEXORA_INTEGRATION_LAB/MAYMONA_epdor6s_/data"
}
```

The resume service checks 19 files against its manifest. Verify the jobs and skills handoffs independently. A missing dependency or invalid snapshot can leave a page unavailable even if the server starts.

## Validation

Set the following variables in the same CMD window. Adjust the paths for a custom private installation. Double-clicking the launcher uses its defaults or inherited environment variables. To use temporary CMD settings, start it from that window.

```cmd
cd /d "%USERPROFILE%\\NEXORA_WEB\\01_WEBSITE"
set "NX_PY=%USERPROFILE%\\NEXORA_INTEGRATION_VENV\\Scripts\\python.exe"
set "LAB=%USERPROFILE%\\NEXORA_INTEGRATION_LAB"
set "NEXORA_PATHS_FILE=%LAB%\\NEXORA_PATHS_562a4a8.json"
set "NEXORA_REFERENCE_ROOT=%LAB%\\LAYAN\\NEXORA_LAYAN_FINAL_HANDOFF\\04_REFERENCE_DATA_PRIVATE\\reference\\corrected_source"
set "NEXORA_SALMA_ROOT=%LAB%\\SALMA_2ddb45d3"
set "NX10_TEST_ROOT=%LAB%\\MAYMONA_epdor6s_\\data"
set "NX10_TEST_PDF=%LAB%\\MAYMONA_epdor6s_\\website\\docs\\external_example\\SYNTHETIC_EXTERNAL_RESUME.pdf"
"%NX_PY%" -B -m pip check
"%NX_PY%" -B run.py --check
"%NX_PY%" -B -W always::ResourceWarning -m unittest discover -s tests
```

At application revision fdbcc1f the expected result is 223 tests, OK, no skips or resource warnings. Missing test settings can silently exclude data-dependent checks. Confirm the demo and external skills flows and workspace navigation in the output.

Run `Start_NEXORA.cmd` for port 5001. The separate manual command `"%NX_PY%" -B run.py` uses port 5000. Run one at a time. Verify the Accountant demo, job details, skills, learning, traceability, career paths and session reset. For the external workflow, use the approved synthetic PDF and confirm Data Analyst when prompted.
