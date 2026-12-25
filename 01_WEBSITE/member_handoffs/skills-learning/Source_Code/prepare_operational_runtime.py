"""Stage approved frozen v1.2 results locally; never change upstream archives."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import zipfile
from collections import Counter
from decimal import Decimal

MAY = '02_UPSTREAM_TEAM_INPUTS/01_MAYMONA_Resume_Processing_v1_2/16_v1_2_FOR_TEAM.zip'
LAY = '02_UPSTREAM_TEAM_INPUTS/02_LAYAN_Operational_Outputs_v1_2/NEXORA_v1_2_TEAM_OUTPUTS.zip'
SAL = '03_DOCTOR_AUDIT_UPDATES/03_AUD02_Operational_Regeneration/Salma_AUD02_v1_2_Member_Closeout_Evidence.zip'
NESTED = 'Prior_Execution_Evidence/Salma_AUD02_v1_2_Operational_Results_PRELIMINARY.zip'
NESTED_SHA = 'd3c1df728c1b9b80d02042535cd9bf551acc2fae44dcb87879f63173845191ea'
JOB = '01_ORIGINAL_PROJECT/02_FINAL_DATA/Task2_Job_Enrichment/Final_Outputs/Job_Skills/job_esco_skill_profiles.csv'
JOB_SHA = '8c656372b75468b1f4bccc39c8467d0f1e966ec02836bb624c2349b22f21260c'
MAY_FILES = {
    'resume_profiles.csv': (2481, '6e8e1465897d170421a9323b4194b138b3c80b048bb51b4fa202444f067028a5'),
    'resume_esco_skill_profiles.csv': (32099, 'e1f1177fe2788f25b6255125702186326af5e3b5880fe3b31e01845e1356f707'),
}
LAY_FILES = {
    'direct_recommendations.csv': (12355, '4a6c59b352d78f571330be10cda84d2f785f3bd2f4fa4d40ecca4539d3dc3388'),
    'skill_evidence.csv': (12355, 'b9ce14670f028a91980e6eabeee9dfbb880f4c3b279079bf70f7937f3cbd1b06'),
    'resume_status.csv': (2476, 'ac87f24c386b4369323a99b4207060a4d10d4c9b9316c52e51e9e84ef32a7f11'),
    'career_opportunities.csv': (2105, '63f0326399ae937f7f683944fe2a3bf53ec9200a1d19fe05b8c157222fdea38d'),
}
OUTPUTS = {
    'operational_top5_pair_skill_gap_summary.csv': (12355, 'bbf642506db23e2dc6b48502b33a0ad4a65321189c4512922ba410b2ebfba334', 3),
    'operational_top5_skill_evidence_details.csv': (89825, '492d5382d4283b47ab812236fd61ea49e29bb75cd761632324baeb832630c493', 3),
    'operational_top5_missing_skill_priorities.csv': (56805, '61a69866694a841131eca8bef0d821a70a8122070e95e9579f3dacc21b9f7d17', 3),
    'operational_top5_course_recommendations.csv': (22653, '42602114c620c24a0e70f9521229889a114b0d52b8758dd1c6952e01e70e169e', 5),
    'operational_top5_course_skill_explanations.csv': (22670, 'f15d8361e59f631930414da273e887f5a307865864aa4b5b6368bccbe0ccaaf1', 5),
    'operational_top5_course_coverage.csv': (56805, 'df5bb148e4965178e5f46ff4bca33ab1dae8e3dc8a224db6d523cfc886848230', 5),
    'operational_top5_course_to_job_traceability.csv': (44780, '3f714f5b770c445275013234181d8a1ecf0758107a06871cab41398a2d5fbd9c', 5),
}
COMBINED = ('operational_top5_skill_gap.csv', 12355, '46023ba32b6c801944d8a0759c2074ddf6b2c8369a93bd9e4721d6219affb3af')

def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def require(ok, msg):
    if not ok: raise ValueError(msg)
def member(z, name, expected):
    require(z.namelist().count(name) == 1, 'Missing/duplicate member: ' + name)
    b = z.read(name)
    require(sha(b) == expected, 'SHA-256 mismatch: ' + name)
    return b
def rows(b, count, name):
    r = list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'), newline='')))
    require(len(r) == count and all(None not in x and None not in x.values() for x in r), 'Invalid CSV/count: ' + name)
    return r
def pair(r): return (r['resume_id'], r['job_id'], int(r['rank']))
def keyset(rs, keys, name):
    keys = tuple(keys)
    s = {tuple(r[k] for k in keys) for r in rs}
    require(len(s) == len(rs), 'Duplicate key: ' + name)
    return s
def write_csv(path, fields, data):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader(); w.writerows({k:r[k] for k in fields} for r in data)

def run(workspace):
    root = workspace.parent
    dest = workspace / 'Runtime_Data/Operational_v1_2'
    require(not dest.exists(), 'Destination already exists; no overwrite: ' + str(dest))
    sources = {}; checks = []
    def log(name, n, digest):
        sources[name] = {'rows': n, 'sha256': digest}; print(f'PASS {name}: {n} rows')
    upstream = {}
    for rel, specs, prefix in [(MAY, MAY_FILES, '16_v1_2_FOR_TEAM/DATA_v1_2/'), (LAY, LAY_FILES, 'NEXORA_v1_2_TEAM_OUTPUTS/')]:
        with zipfile.ZipFile(root/rel) as z:
            for name,(n,digest) in specs.items():
                upstream[name] = rows(member(z,prefix+name,digest),n,name); log(name,n,digest)
    require(file_sha(root/JOB)==JOB_SHA,'Job skill source SHA-256 mismatch')
    sources['job_esco_skill_profiles.csv']={'sha256':JOB_SHA}; print('PASS job_esco_skill_profiles.csv SHA-256')
    result = {}; blobs = {}
    with zipfile.ZipFile(root/SAL) as outer:
        nested = member(outer,NESTED,NESTED_SHA)
        with zipfile.ZipFile(io.BytesIO(nested)) as z:
            for name,(n,digest,task) in OUTPUTS.items():
                folder = 'Task3_Resume_Job_Skill_Gap' if task==3 else 'Task5_Course_Recommendations'
                b = member(z,'02_FINAL_DATA/'+folder+'/Operational_v1_2_Outputs/'+name,digest)
                result[name] = rows(b,n,name); blobs[name]=b; log(name,n,digest)
            name,n,digest = COMBINED
            combined = rows(member(z,'02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Operational_v1_2_Outputs/'+name,digest),n,name)
            log(name,n,digest)
    profiles = upstream['resume_profiles.csv']; ids = {r['ID'] for r in profiles}
    require(len(ids)==2481 and all(ids),'Invalid resume IDs')
    rec = upstream['direct_recommendations.csv']; status = upstream['resume_status.csv']
    statuses = {r['resume_id']:r for r in status}
    require(len(statuses)==2476 and set(statuses)<=ids,'Invalid eligibility status IDs')
    counts=Counter(r['resume_id'] for r in rec)
    require(len(counts)==2472 and set(counts)<=set(statuses) and all(1<=v<=5 for v in counts.values()),'Invalid direct recommendation distribution')
    require(all(int(r['recommendation_count'])==counts.get(r['resume_id'],0) for r in status),'Status counts mismatch')
    pairs={pair(r) for r in rec}; require(len(pairs)==len(rec),'Duplicate direct keys')
    require(len({(r['resume_id'],r['job_id']) for r in rec})==len(rec) and len({(r['resume_id'],r['rank']) for r in rec})==len(rec),'Duplicate job/rank')
    summary=result['operational_top5_pair_skill_gap_summary.csv']; evidence=result['operational_top5_skill_evidence_details.csv']
    require(pairs=={pair(r) for r in summary}=={pair(r) for r in upstream['skill_evidence.csv']}=={pair(r) for r in combined},'Pair keys/ranks mismatch')
    scores={pair(r):Decimal(r['recommendation_score']) for r in rec}
    require(all(scores[pair(r)]==Decimal(r['recommendation_score']) for r in combined),'Score mismatch')
    require(all(pair(r) in pairs for r in evidence),'Orphan evidence')
    keyset(evidence,['resume_id','job_id','rank','conceptUri'],'evidence')
    priorities=result['operational_top5_missing_skill_priorities.csv']; coverage=result['operational_top5_course_coverage.csv']
    pk=keyset(priorities,['resume_id','conceptUri'],'priorities')
    require(pk==keyset(coverage,['resume_id','conceptUri'],'coverage'),'Coverage keys mismatch')
    courses=result['operational_top5_course_recommendations.csv']; ck=keyset(courses,['resume_id','course_id'],'courses')
    require(max(Counter(r['resume_id'] for r in courses).values())<=10,'Course cap exceeded')
    exp=result['operational_top5_course_skill_explanations.csv']; ek=keyset(exp,['resume_id','course_id','conceptUri'],'explanations')
    missing={(r['resume_id'],r['job_id'],int(r['rank']),r['conceptUri']) for r in evidence if r['skill_evidence_status']=='not_evidenced'}
    for r in result['operational_top5_course_to_job_traceability.csv']:
        require((r['resume_id'],r['course_id'],r['conceptUri']) in ek and (r['resume_id'],r['course_id']) in ck and (r['resume_id'],r['conceptUri']) in pk and (*pair(r),r['conceptUri']) in missing,'Invalid traceability link')
    checks=['resume IDs and statuses','Top-5 counts and unique keys','pair IDs and ranks','original recommendation scores','evidence keys','priority/coverage keys','course uniqueness and cap','traceability to Not Evidenced skills']
    for c in checks: print('PASS',c)
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.operational_stage_',dir=dest.parent))
    try:
        for name,b in blobs.items(): (tmp/name).write_bytes(b)
        # Preserve original ID/rank/score strings. Do not copy raw profile text or resume titles/queries.
        write_csv(tmp/'direct_recommendations_runtime.csv',['resume_id','job_id','rank','job_title','recommendation_score','skill_evidence_status'],rec)
        write_csv(tmp/'resume_index.csv',['resume_id','runtime_status','recommendation_count'],[
            {'resume_id':rid,'runtime_status':('has_recommendations' if counts[rid] else 'eligible_no_recommendations' if rid in statuses else 'not_eligible'), 'recommendation_count':counts[rid]} for rid in sorted(ids)])
        (tmp/'.gitignore').write_text('*\n!.gitignore\n',encoding='utf-8')
        manifest={'snapshot':'v1.2','source_hashes':sources,'nested_archive_sha256':NESTED_SHA,'validation_checks':checks,'staged_sha256':{p.name:file_sha(p) for p in sorted(tmp.glob('*.csv'))},'note':'Seven original result CSVs unchanged; two minimal derived indexes; local only, not for GitHub.'}
        (tmp/'RUNTIME_SOURCE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
        require(not dest.exists(),'Destination appeared during staging; no overwrite')
        tmp.rename(dest)
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True); raise
    print('PASS frozen result CSVs: 7/7')
    print('PASS upstream source files: 7/7')
    print('PASS combined score reference: 1/1')
    print('PASS cross-file checks: 8/8')
    print('Resume index: 2481; with recommendations: 2472; eligible without: 4; not eligible: 5')
    print('Final status: PASS; staged 9 CSV files; source data unchanged (read-only access)')
    print('Runtime folder:',dest)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--workspace',type=Path,default=Path.cwd())
    args=parser.parse_args()
    try: run(args.workspace.resolve())
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as e:
        print('Final status: FAIL;',e); raise SystemExit(1)
