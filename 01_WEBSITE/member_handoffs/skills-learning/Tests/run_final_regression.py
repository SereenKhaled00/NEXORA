"""Run the complete standalone component QA in Salma's exact approved environment."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'Integration_Handoff/STAGED_SOURCE_SHA256.json'
SUITES = [
    ('Original job skills', 'Source_Code/FINAL_MEMBER_PACKAGE/03_TESTS/Task2_Job_Enrichment/Job_Skills/test_job_skills_component.py', 8),
    ('Original skill gap', 'Source_Code/FINAL_MEMBER_PACKAGE/03_TESTS/Task3_Resume_Job_Skill_Gap/test_generic_skill_gap.py', 29),
    ('Original RQ4', 'Source_Code/FINAL_MEMBER_PACKAGE/03_TESTS/Task4_RQ4_Evaluation/test_rq4_evaluation.py', 30),
    ('Original courses', 'Source_Code/FINAL_MEMBER_PACKAGE/03_TESTS/Task5_Course_Recommendations/Task5_Official_Closeout/test_course_recommendation_component.py', 20),
    ('Normalization', 'Tests/test_web_normalization.py', 8),
    ('Skill gap', 'Tests/test_web_skill_gap.py', 12),
    ('Courses', 'Tests/test_web_courses.py', 12),
    ('Skills page', 'Tests/test_web_skills_page.py', 12),
    ('Learning page', 'Tests/test_web_learning_page.py', 12),
    ('Traceability', 'Tests/test_web_traceability.py', 14),
    ('Runtime modes', 'Tests/test_web_runtime_modes.py', 18),
    ('Normalization metadata', 'Tests/test_web_normalization_metadata.py', 6),
    ('Skills audit', 'Tests/test_web_skills_audit.py', 10),
    ('Learning audit', 'Tests/test_web_learning_audit.py', 12),
    ('Traceability audit', 'Tests/test_web_traceability_audit.py', 14),
    ('Operational provider', 'Tests/test_operational_provider.py', 12),
    ('Operational pages', 'Tests/test_operational_pages.py', 14),
]
EXPECTED_TOTAL = sum(t[2] for t in SUITES)

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def verified_sources():
    manifest_hash = sha(MANIFEST)
    inventory = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for name, expected in inventory.items():
        p = ROOT / name
        if not p.is_file() or sha(p) != expected:
            raise ValueError('Source missing or SHA-256 mismatch: ' + name)
    return manifest_hash, inventory

def run_cmd(args, env):
    return subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding='utf-8',
                          errors='replace', env=env)

def environment(env):
    freeze = run_cmd([sys.executable, '-m', 'pip', 'freeze'], env)
    check = run_cmd([sys.executable, '-m', 'pip', 'check'], env)
    expected = set(filter(None, (ROOT/'Documentation/requirements_salma.txt').read_text(encoding='utf-8-sig').splitlines()))
    frozen = set(filter(None, freeze.stdout.splitlines()))
    venv = Path(sys.prefix).resolve() == (ROOT/'.venv').resolve() and sys.prefix != sys.base_prefix
    ok = (sys.version_info[:3] == (3,12,4) and venv and
          check.returncode == freeze.returncode == 0 and expected == frozen)
    return ok, [sys.version, 'Interpreter: '+sys.executable, 'Project .venv: '+str(venv),
                'pip freeze:', freeze.stdout, 'pip check:', check.stdout, 'Environment exact match: '+str(ok)]

def save_results(lines, outcomes, env_ok, source_ok, manifest_hash, passed):
    log = ROOT/'Documentation/FINAL_TEST_RESULTS_CLEAN.txt'
    summary = ROOT/'Documentation/FINAL_TEST_SUMMARY.json'
    log.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    report = dict(passed=passed, environment_pass=env_ok, source_integrity_pass=source_ok,
                  source_manifest_sha256=manifest_hash, python_version=list(sys.version_info[:3]),
                  test_count=sum(t['count'] for t in outcomes), suite_count=len(outcomes),
                  suites=outcomes, log_sha256=sha(log),
                  generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    summary.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')

def main():
    # No dependencies are installed or modified. No test can use an alternate data root.
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
    for key in ('SALMA_OPERATIONAL_ROOT', 'PYTHONPATH', 'PYTHONHOME'):
        env.pop(key, None)
    outcomes = []
    lines = ['FINAL REGRESSION — UPDATED STANDALONE HANDOFF', 'Expected: 243 tests / 17 suites']
    manifest_hash, source_ok, env_ok = None, False, False
    try:
        manifest_hash, inventory = verified_sources()
        source_ok = True
        lines.append(f'Before tests: source hashes {len(inventory)}/{len(inventory)} PASS')
        print(lines[-1], flush=True)
        env_ok, env_lines = environment(env)
        lines.extend(env_lines)
        print(env_lines[-1], flush=True)
        if env_ok:
            for name,path,expected in SUITES:
                p = run_cmd([sys.executable, '-B', '-W', 'default::ResourceWarning', str(ROOT/path)], env)
                matches = re.findall(r'Ran (\d+) tests? in [\d.]+s', p.stdout)
                count = int(matches[-1]) if matches else 0
                passed = (p.returncode == 0 and count == expected and bool(re.search(r'^OK\s*$', p.stdout, re.M))
                          and not re.search(r'ResourceWarning|\bskipped=|\bexpected failures=|\bunexpected successes=', p.stdout))
                line = f'{name}: {count}/{expected} '+('PASS' if passed else 'CHECK')
                print(line, flush=True)
                lines.extend([f'Running: {path}',p.stdout,line,f'Exit code: {p.returncode}'])
                outcomes.append(dict(name=name,path=path,expected=expected,count=count,passed=passed,returncode=p.returncode))
            after_hash, after_inventory = verified_sources()
            source_ok = after_hash == manifest_hash and after_inventory == inventory
            lines.append(f'After tests: source hashes {len(inventory)}/{len(inventory)} '+('PASS' if source_ok else 'CHECK'))
            print(lines[-1], flush=True)
        else:
            lines.append('Tests not started: use the exact approved project virtual environment.')
    except (OSError, ValueError, RuntimeError) as exc:
        source_ok = False
        lines.append('ERROR: '+str(exc))
        print(lines[-1], flush=True)
    passed = (env_ok and source_ok and len(outcomes)==len(SUITES) and
              sum(t['count'] for t in outcomes)==EXPECTED_TOTAL and all(t['passed'] for t in outcomes))
    lines.append(f'Final status: {"PASS" if passed else "CHECK"}; {sum(t["count"] for t in outcomes)}/{EXPECTED_TOTAL} tests; {sum(t["passed"] for t in outcomes)}/{len(SUITES)} suites')
    save_results(lines,outcomes,env_ok,source_ok,manifest_hash,passed)
    print(lines[-1], flush=True)
    return 0 if passed else 1

if __name__ == '__main__':
    raise SystemExit(main())
