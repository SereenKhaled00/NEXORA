"""Build a private, verified standalone handoff. Never alter research files."""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import os
import runpy
import shutil
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_JOB = '8c656372b75468b1f4bccc39c8467d0f1e966ec02836bb624c2349b22f21260c'
JOB_ENTRY = 'Runtime_Data/job_esco_skill_profiles.csv'
SOURCE_MANIFEST = ROOT/'Integration_Handoff/STAGED_SOURCE_SHA256.json'
OUT = ROOT/'Integration_Handoff/NEXORA_SALMA_FINAL_HANDOFF.zip'

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def job_data(requested):
    original = ROOT.parent/'01_ORIGINAL_PROJECT/02_FINAL_DATA/Task2_Job_Enrichment/Final_Outputs/Job_Skills/job_esco_skill_profiles.csv'
    paths = [requested] if requested is not None else [original, ROOT/JOB_ENTRY]
    for path in paths:
        if path.is_file():
            payload = path.read_bytes()
            require(hashlib.sha256(payload).hexdigest()==EXPECTED_JOB, 'Job profile SHA-256 mismatch: '+str(path))
            print('Verified job profiles:',path,flush=True)
            return payload
    require(requested is None, 'Requested job profile not found: '+str(requested))
    # A prior local handoff may hold the approved file even when its original path
    # is unavailable. Never trust the archive name alone; verify the actual bytes.
    old = ROOT/'Documentation/Audit_Backups/NEXORA_SALMA_BEFORE_AUDIT.zip'
    for archive in (OUT, old):
        if archive.is_file():
            with zipfile.ZipFile(archive) as z:
                if z.namelist().count(JOB_ENTRY) == 1:
                    payload = z.read(JOB_ENTRY)
                    require(hashlib.sha256(payload).hexdigest()==EXPECTED_JOB, 'Archived job profile SHA-256 mismatch')
                    print('Verified job profiles from:',archive,flush=True)
                    return payload
    raise ValueError('Approved job_esco_skill_profiles.csv not found; provide --job-profiles.')

def validate_sources():
    m = json.loads(SOURCE_MANIFEST.read_text(encoding='utf-8'))
    for name, digest in m.items():
        path = ROOT/name
        require(path.is_file() and sha(path)==digest,'Missing/changed source: '+name)
    return m

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--job-profiles', type=Path)
    args = parser.parse_args()
    require(sys.version_info[:3]==(3,12,4) and Path(sys.prefix).resolve()==(ROOT/'.venv').resolve(),
            'Run in the approved Python 3.12.4 project .venv.')
    inventory = validate_sources()
    runner = runpy.run_path(str(ROOT/'Tests/run_final_regression.py'))
    expected = runner['SUITES']
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
    for key in ('SALMA_OPERATIONAL_ROOT','PYTHONPATH','PYTHONHOME'):
        env.pop(key,None)
    env_ok, _ = runner['environment'](env)
    require(env_ok, 'Current dependency freeze/pip check does not match the approved environment.')
    log = ROOT/'Documentation/FINAL_TEST_RESULTS_CLEAN.txt'
    report = ROOT/'Documentation/FINAL_TEST_SUMMARY.json'
    results = json.loads(report.read_text(encoding='utf-8'))
    expected_rows=[dict(name=n,path=p,expected=c,count=c,passed=True,returncode=0) for n,p,c in expected]
    require(results.get('passed') is True and results.get('environment_pass') is True
            and results.get('source_integrity_pass') is True
            and results.get('python_version')==[3,12,4]
            and results.get('test_count')==243 and results.get('suite_count')==17
            and results.get('suites')==expected_rows
            and results.get('source_manifest_sha256')==sha(SOURCE_MANIFEST)
            and results.get('log_sha256')==sha(log),
            'Latest full regression evidence missing or not PASS. Run Tests/run_final_regression.py first.')
    job = job_data(args.job_profiles)
    entries = {name:ROOT/name for name in inventory}
    for path in (SOURCE_MANIFEST, log, report):
        entries[path.relative_to(ROOT).as_posix()] = path
    payload_hashes = dict(inventory)
    payload_hashes.update({path.relative_to(ROOT).as_posix():sha(path) for path in (SOURCE_MANIFEST,log,report)})
    require(JOB_ENTRY not in entries,'Unexpected job CSV in staged inventory')
    payload_hashes[JOB_ENTRY] = EXPECTED_JOB
    # New archive is staged and verified BEFORE preserving/replacing old handoff.
    fd, tmp_name = tempfile.mkstemp(prefix='NEXORA_SALMA_',suffix='.tmp',dir=OUT.parent)
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name,path in sorted(entries.items()):
                z.write(path,name)
            z.writestr(JOB_ENTRY,job)
            z.writestr('Integration_Handoff/FINAL_FILE_SHA256.json',json.dumps(payload_hashes,indent=2,sort_keys=True)+'\n')
        with zipfile.ZipFile(tmp) as z:
            require(z.testzip() is None,'Archive CRC failure')
            require(len(z.namelist())==len(payload_hashes)+1 and
                    set(z.namelist())==set(payload_hashes)|{'Integration_Handoff/FINAL_FILE_SHA256.json'},'Archive inventory mismatch')
            for name,digest in payload_hashes.items():
                require(hashlib.sha256(z.read(name)).hexdigest()==digest,'Archive hash mismatch: '+name)
        require(validate_sources()==inventory,'Staged sources changed during packaging')
        if OUT.exists():
            backups = ROOT/'Documentation/Audit_Backups'
            backups.mkdir(parents=True,exist_ok=True)
            timestamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            backup = backups/f'NEXORA_SALMA_HANDOFF_BEFORE_UPDATE_{timestamp}.zip'
            shutil.copy2(OUT,backup)
            require(sha(backup)==sha(OUT),'Old handoff backup mismatch')
            print('Previous handoff preserved:',backup,flush=True)
        os.replace(tmp,OUT)
        print('Handoff verified:',OUT)
        print('Archive SHA-256:',sha(OUT))
        print('Files:',len(payload_hashes)+1)
        print('Final status: PASS — standalone handoff; shared platform integration pending.')
    finally:
        if tmp.exists():
            tmp.unlink()

if __name__ == '__main__':
    try:
        main()
    except (ValueError,OSError,zipfile.BadZipFile) as exc:
        raise SystemExit('Handoff not created: '+str(exc))
