@echo off
setlocal EnableExtensions DisableDelayedExpansion
title NEXORA - Local website
set "NX_PY=%USERPROFILE%\NEXORA_INTEGRATION_VENV\Scripts\python.exe"
if not exist "%NX_PY%" (
    echo Missing Python environment: "%NX_PY%"
    goto failed
)
set "NX_LAUNCHER=%~f0"
"%NX_PY%" -I -B -u -c "import os,pathlib; p=pathlib.Path(os.environ['NX_LAUNCHER']); exec(compile(p.read_text(encoding='ascii').split('# PYTHON START'+chr(10),1)[1],str(p),'exec'))"
if errorlevel 1 goto failed
exit /b 0
:failed
echo NEXORA stopped. Check the message above.
pause
exit /b 1
# PYTHON START
import os, socket, sys, webbrowser
from pathlib import Path

def main():
    home = Path.home()
    project = home / "NEXORA_WEB/01_WEBSITE"
    lab = home / "NEXORA_INTEGRATION_LAB"
    settings = {
        "NEXORA_REFERENCE_ROOT": lab / "LAYAN/NEXORA_LAYAN_FINAL_HANDOFF/04_REFERENCE_DATA_PRIVATE/reference/corrected_source",
        "NEXORA_PATHS_FILE": lab / "NEXORA_PATHS_562a4a8.json",
        "NEXORA_SALMA_ROOT": lab / "SALMA_2ddb45d3",
    }
    for key, default in settings.items():
        os.environ[key] = os.environ.get(key) or str(default)
    for file in [project / "run.py", Path(os.environ["NEXORA_PATHS_FILE"]),
                 Path(os.environ["NEXORA_SALMA_ROOT"]) / "Integration_Handoff/STAGED_SOURCE_SHA256.json"]:
        if not file.is_file():
            raise SystemExit(f"Missing file: {file}")
    jobs = Path(os.environ["NEXORA_REFERENCE_ROOT"])
    if not jobs.is_dir():
        raise SystemExit(f"Missing jobs folder: {jobs}")
    host, port = "127.0.0.1", 5001
    with socket.socket() as probe:
        try:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            probe.bind((host, port))
        except OSError as error:
            raise SystemExit(f"Port 5001 unavailable. Close the previous NEXORA server with Ctrl+C and retry. {error}")
    print("Starting NEXORA. Checking local configuration...")
    os.chdir(project)
    sys.path.insert(0, str(project))
    from run import build_local_app
    from werkzeug.serving import make_server
    app = build_local_app()
    if not app.extensions.get("resume_verification"):
        raise SystemExit("Resume data verification failed. Check NEXORA_PATHS_FILE.")
    with app.test_client() as client:
        with client.get("/health") as response:
            if response.status_code != 200 or response.get_json() != {"application":"NEXORA","status":"ok"}:
                raise SystemExit("NEXORA health check failed.")
    with make_server(host, port, app, threaded=True) as server:
        url = f"http://{host}:{port}/"
        print("NEXORA ready:", url)
        print("Keep this window open. Press Ctrl+C here to stop.")
        try:
            webbrowser.open(url)
        except (OSError, webbrowser.Error):
            print("Open the link above in your browser.")
        server.serve_forever()

try:
    main()
except KeyboardInterrupt:
    print("NEXORA stopped.")
