"""Isolated downstream reproduction from the validated Stage 00 snapshot."""
from pathlib import Path
import argparse, csv, gzip, hashlib, importlib.metadata as md, json, os, platform, shutil, subprocess, sys

REQUIRED = {'numpy':'1.26.4','pandas':'2.2.2','scipy':'1.13.1','scikit-learn':'1.4.2','joblib':'1.4.2','threadpoolctl':'2.2.0'}
RUNTIME_HASH='c50defeaf16676dc0e2ab7ed961df45274866c4e08341246854ba0442b2cd2f2'
STAGE00_QA = {'job_id_integrity_qa.csv':7,'job_title_qa.csv':7,'job_universe_and_onet_qa.csv':26,'esco_resume_integration_qa.csv':26,'runtime_handoff_qa.csv':12}
OUTPUTS = ['validation/engine_baseline','validation/career_baseline','outputs/direct_recommendations/v1_2','outputs/related_occupations/v1_2','evaluation/operational_impact','evaluation/comparative/v1_2','evaluation/weight_sensitivity/v1_2','evaluation/aud10_automated']
STEPS = ['01','02','03','04','05','AUD10','06']

def sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def text_sha(p):
    """Digest decompressed CSV text with universal newline normalization only."""
    op=gzip.open if p.suffix=='.gz' else open
    h=hashlib.sha256()
    with op(p,'rt',encoding='utf-8',newline=None) as f:
        for chunk in iter(lambda:f.read(1024*1024),''): h.update(chunk.encode('utf-8'))
    return h.hexdigest()

def read_csv(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def write_json(p,value): p.write_text(json.dumps(value,indent=2),encoding='utf-8')

def safe(root,rel):
    p=(root/rel).resolve()
    if not p.is_relative_to(root.resolve()): raise ValueError(f'Unsafe path {rel}')
    return p

def check_file(root,rel,digest=None,size=None):
    p=safe(root,rel)
    if not p.is_file(): raise FileNotFoundError(p)
    if digest and sha(p)!=digest: raise ValueError(f'Hash mismatch: {rel}')
    if size is not None and p.stat().st_size!=int(size): raise ValueError(f'Size mismatch: {rel}')
    return p

def historical_inventory(root):
    folder=root/'Original_Source_Inputs'
    spec=root/'documentation/source_recovery/input_inventory.csv'
    if not spec.is_file(): spec=Path(__file__).with_name('historical_input_inventory.csv')
    results=[]
    for r in read_csv(spec):
        name=r['filename']; paths=list(folder.rglob(name)) if folder.is_dir() else []
        if not paths: results.append({'name':name,'status':'NOT_FOUND_IN_INPUT_FOLDER','expected_rows':r['expected_rows_if_known']});continue
        for p in paths:
            n=None; error=None
            try:
                if p.suffix=='.csv':
                    with p.open(encoding='utf-8-sig',newline='') as f:
                        reader=csv.reader(f);next(reader);n=sum(1 for _ in reader)
            except Exception as e: error=str(e)
            expected=r['expected_rows_if_known']; status='READ_ERROR' if error else ('ROW_COUNT_MISMATCH' if expected and n!=int(expected) else 'CANDIDATE_ONLY')
            results.append({'name':name,'path':str(p),'rows':n,'expected_rows':expected,'sha256':sha(p),'status':status,'error':error})
    return results

def prepare(source,dest):
    source=Path(source).resolve();dest=Path(dest).resolve()
    if dest==source or dest.is_relative_to(source) or source.is_relative_to(dest):raise ValueError('Use a new sibling directory outside the original project.')
    if dest.exists():raise FileExistsError(f'Choose a new empty destination: {dest}')
    manifest='validation/runtime_input_manifest.csv';check_file(source,manifest,RUNTIME_HASH)
    rows=read_csv(source/manifest);assert len(rows)==14 and len({r['role'] for r in rows})==14
    inputs={manifest}
    for r in rows:check_file(source,r['relative_path'],r['sha256'],r['size_bytes']);inputs.add(r['relative_path'])
    for f,n in STAGE00_QA.items():
        rel='validation/'+f;q=read_csv(check_file(source,rel));assert len(q)==n and all(r['status']=='PASS' for r in q),rel;inputs.add(rel)
    extra_manifest=Path(__file__).with_name('release_source_hashes.csv')
    for r in read_csv(extra_manifest):
        rel=r['relative_path'];check_file(source,rel,r['sha256']);inputs.add(rel)
    # Existing local Module 03 notebook can be autosaved. Copy the released version
    # bundled with this tool, not its current mutable outputs.
    nb=Path(__file__).with_name('03_Operational_Evaluation_and_Impact.ipynb')
    # Verify the saved artifact gate before taking comparison targets.
    status=json.loads(check_file(source,'handoff/report_evidence_candidate/verification_status.json').read_text(encoding='utf-8'))
    assert status['status']=='SAVED_ARTIFACT_QA_PASS' and status['checks_passed']==44
    q=read_csv(check_file(source,'validation/final_cross_module/final_qa.csv'));assert len(q)==44 and all(r['status']=='PASS' for r in q)
    # Check current saved artifact manifests rather than trusting old PASS alone.
    manifests=['outputs/direct_recommendations/v1_2/run_manifest.csv','outputs/related_occupations/v1_2/run_manifest.csv','evaluation/operational_impact/impact_manifest.csv','evaluation/comparative/v1_2/run_manifest.csv','evaluation/weight_sensitivity/v1_2/run_manifest.csv','evaluation/aud10_automated/run_manifest.csv']
    verified=set()
    for m in manifests:
        for r in read_csv(check_file(source,m)):
            rel=r.get('relative_path') or str(Path(m).parent/r['file'])
            if rel=='03_Operational_Evaluation_and_Impact.ipynb':
                a=json.loads(check_file(source,rel).read_text(encoding='utf-8'));b=json.loads(nb.read_text(encoding='utf-8'))
                cells=lambda n:[(c['cell_type'],''.join(c['source'])) for c in n['cells']]
                assert cells(a)==cells(b),'Module 03 cell sources changed'
            else:check_file(source,rel,r['sha256'],r['size_bytes'])
            verified.add(Path(rel).as_posix())
    expected=[]
    for rel in sorted(verified):
        p=source/rel
        if any(rel.startswith(d+'/') for d in OUTPUTS) and (p.suffix=='.csv' or p.name.endswith('.csv.gz')) and not p.name.endswith('manifest.csv'):
            expected.append({'path':rel,'sha256':sha(p),'normalized_csv_sha256':text_sha(p)})
    # Gate key outputs explicitly: they must be freshly written and compared.
    must=['outputs/direct_recommendations/v1_2/direct_recommendations.csv','outputs/direct_recommendations/v1_2/skill_evidence.csv','outputs/related_occupations/v1_2/career_opportunities.csv','evaluation/comparative/v1_2/paired_bootstrap_ci.csv','evaluation/weight_sensitivity/v1_2/sensitivity_summary.csv','evaluation/aud10_automated/relationship_textual_evidence.csv.gz']
    assert set(must)<= {r['path'] for r in expected}
    bytes_needed=sum((source/p).stat().st_size for p in inputs)
    if shutil.disk_usage(dest.parent).free<bytes_needed+2*1024**3:raise OSError('Need copied-input size plus at least 2 GiB free for environment and output.')
    hist=historical_inventory(source)
    dest.mkdir();(dest/'logs').mkdir()
    for rel in sorted(inputs):
        p=safe(dest,rel);p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/rel,p);assert sha(p)==sha(source/rel)
    shutil.copy2(nb,dest/nb.name)
    for name in ['run_pipeline.py','requirements.txt','README.md']:
        shutil.copy2(Path(__file__).with_name(name),dest/name)
    write_json(dest/'expected_outputs.json',expected)
    write_json(dest/'logs/historical_input_preflight.json',hist)
    write_json(dest/'logs/staging_summary.json',{'status':'STAGED_NOT_RUN','source':str(source),'input_files_copied':len(inputs),'comparison_targets':len(expected),'runtime_snapshot_sha256':RUNTIME_HASH,'stage00':'ARCHIVED_INPUTS_AND_QA_ONLY','upstream_reproduction':'NOT_RUN','release_status':'PENDING_TEAM_APPROVAL'})
    print('STAGING: PASS (no model run yet)');print('Expected CSV comparisons:',len(expected));print('Historical input candidates:',sum(r['status']=='CANDIDATE_ONLY' for r in hist));print('Workspace:',dest)
    return dest

def step(root,s):
    if s=='01':
        from src.run_engine import initialize,run_baseline,run_corrected
        config,paths,jobs,historical,corrected,engine,reference=initialize(root)
        _,qa,structure=run_baseline(root,config,jobs,historical,engine,reference)
        run_corrected(root,config,paths,jobs,corrected,engine,qa,structure)
    else:
        from importlib import import_module
        module={'02':'related_occupations','03':'operational_impact','04':'ranking_evaluation','05':'weight_sensitivity','AUD10':'aud10_automated','06':'final_evidence'}[s]
        import_module('src.'+module).run(root)

def run(root):
    if not (root/'logs/staging_summary.json').is_file():raise RuntimeError('Only run inside staged workspace.')
    if sys.prefix==sys.base_prefix:raise RuntimeError('Activate the new virtual environment or use its Python executable.')
    if platform.python_version()!='3.12.4':raise RuntimeError('Expected Python 3.12.4, got '+platform.python_version())
    actual={k:md.version(k) for k in REQUIRED}
    if actual!=REQUIRED:raise RuntimeError(f'Dependency mismatch: {actual}')
    for d in OUTPUTS+['validation/final_cross_module','handoff/report_evidence_candidate']:
        if (root/d).exists():raise RuntimeError('Workspace contains previous outputs; stage a fresh workspace instead of overwriting.')
    env=dict(os.environ);env.pop('PYTHONPATH',None);env['PYTHONNOUSERSITE']='1';env['PYTHONUNBUFFERED']='1';env['PYTHONUTF8']='1'
    with open(root/'logs/pip_freeze.txt','w',encoding='utf-8') as log:
        subprocess.run([sys.executable,'-m','pip','freeze'],stdout=log,stderr=subprocess.STDOUT,check=True)
    write_json(root/'logs/environment.json',{'python':platform.python_version(),'executable':sys.executable,'packages':actual,'platform':platform.platform()})
    write_json(root/'logs/reproduction_status.json',{'status':'RUNNING','completed':[]})
    done=[]
    for s in STEPS:
        print('Running',s,flush=True)
        with open(root/'logs'/f'{s}.log','w',encoding='utf-8') as log:
            proc=subprocess.run([sys.executable,str(root/'run_pipeline.py'),'--step',s],cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT)
        if proc.returncode:
            write_json(root/'logs/reproduction_status.json',{'status':'FAILED','completed':done,'failed_step':s,'returncode':proc.returncode});raise RuntimeError(f'Step {s} failed. See logs/{s}.log')
        done.append(s);print('PASS',s,flush=True)
    comparison=[]
    for r in json.loads((root/'expected_outputs.json').read_text(encoding='utf-8')):
        p=safe(root,r['path']); raw=sha(p) if p.is_file() else None; norm=text_sha(p) if p.is_file() else None
        comparison.append({'path':r['path'],'status':'PASS' if norm==r['normalized_csv_sha256'] else 'FAIL','byte_identical':raw==r['sha256'],'expected_normalized_sha256':r['normalized_csv_sha256'],'actual_normalized_sha256':norm})
    with open(root/'logs/reproduction_comparison.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(comparison[0]));w.writeheader();w.writerows(comparison)
    ok=all(r['status']=='PASS' for r in comparison)
    final={'status':'DOWNSTREAM_REPRODUCTION_PASS' if ok else 'OUTPUT_DIFFERENCES_REQUIRE_REVIEW','completed':done,'csv_matches':sum(r['status']=='PASS' for r in comparison),'csv_total':len(comparison),'byte_identical':sum(r['byte_identical'] for r in comparison),'stage00':'ARCHIVED_INPUTS_AND_QA_ONLY','original_upstream':'NOT_RERUN','release_status':'PENDING_TEAM_APPROVAL','aud10':'PARTIAL_PENDING_SUPERVISOR_ACCEPTANCE'}
    write_json(root/'logs/reproduction_status.json',final);print(json.dumps(final,indent=2));return 0 if ok else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--prepare',nargs=2,metavar=('SOURCE','DEST'));p.add_argument('--run',action='store_true');p.add_argument('--step',choices=STEPS);a=p.parse_args()
    root=Path(__file__).resolve().parent
    if a.prepare:prepare(*a.prepare)
    elif a.run:sys.exit(run(root))
    elif a.step:step(root,a.step)
    else:p.print_help()
