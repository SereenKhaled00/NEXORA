"""Independent mode adapters: no PDF parsing, retrieval, ranking or persistent sessions."""
from pathlib import Path
import json, hashlib
from salma_services.normalization import normalize_skills
from salma_services.skill_gap import analyze_top5, load_job_profiles

WORKSPACE = Path(__file__).resolve().parents[2]
DEMO_FILE = WORKSPACE / 'Runtime_Data/demo_v1_2.json'
JOB_SHA256 = '8c656372b75468b1f4bccc39c8467d0f1e966ec02836bb624c2349b22f21260c'
DEFAULT_JOB_FILE = WORKSPACE.parent / '01_ORIGINAL_PROJECT/02_FINAL_DATA/Task2_Job_Enrichment/Final_Outputs/Job_Skills/job_esco_skill_profiles.csv'


def read_json(path):
    with Path(path).open(encoding='utf-8-sig') as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError('Expected JSON object')
    return data


def demo_gap(path=DEMO_FILE):
    data = read_json(path)
    return analyze_top5(data['resume_id'], data['accepted_uris'], data['recommendations'], data['job_profiles'], data['disputed_uris'])


def external_gap(payload, job_profiles):
    """Accept candidate-specific upstream input and approved job profiles only.
    Missing raw/accepted evidence -> unknown. Ambiguous/unmapped phrases never
    become accepted or disputed links automatically. Disputes must be explicit.
    """
    rid = payload['resume_id']
    if not isinstance(rid,str) or not rid.strip(): raise ValueError('Expected a nonempty string resume_id')
    if 'raw_skills' in payload and 'accepted_uris' in payload:
        raise ValueError('Supply raw_skills OR accepted_uris, not both')
    normalized = None
    if 'raw_skills' in payload and payload['raw_skills'] is not None:
        normalized = normalize_skills(payload['raw_skills'])
        accepted = normalized['accepted_esco_skill_uris'] or None
    else:
        accepted = payload.get('accepted_uris')
        if accepted is not None and (not isinstance(accepted,list) or not all(isinstance(u,str) for u in accepted)):
            raise ValueError('accepted_uris must be a list of vetted URI strings or null')
    disputed = payload.get('disputed_uris',[])
    if not isinstance(disputed,list) or not all(isinstance(u,str) for u in disputed):
        raise ValueError('disputed_uris must be a list of candidate-specific URI strings')
    rec = payload['recommendations']
    if not isinstance(rec,list) or not all(isinstance(r,dict) for r in rec):
        raise ValueError('recommendations must be a list of direct job records')
    gap = analyze_top5(rid, accepted, rec, job_profiles, disputed)
    gap['normalization'] = normalized
    return gap


def external_from_file(path, job_file=None):
    payload = read_json(path)
    # Demo job profiles are only for the explicitly provided example. Real
    # integration must pass approved job profiles or a verified full CSV.
    if job_file is None:
        job_file = DEFAULT_JOB_FILE
    with Path(job_file).open('rb') as fh:
        actual = hashlib.file_digest(fh,'sha256').hexdigest()
    if actual != JOB_SHA256:
        raise ValueError('Job profile file does not match the approved v1.2 source SHA-256')
    ids = [str(r['job_id']) for r in payload['recommendations']]
    return external_gap(payload,load_job_profiles(job_file,ids))


def external_example_gap():
    return external_gap(read_json(WORKSPACE/'Runtime_Data/external_example.json'), read_json(DEMO_FILE)['job_profiles'])
