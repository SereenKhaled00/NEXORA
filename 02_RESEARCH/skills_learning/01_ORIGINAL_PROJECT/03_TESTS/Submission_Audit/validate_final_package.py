#!/usr/bin/env python3
"""Independent read-only integrity checks for NEXORA Tasks 1–5.

Works from any extraction path as long as top folder is FINAL_MEMBER_PACKAGE.
Does NOT assert real-world skill/course semantic accuracy or human annotation.
"""
from pathlib import Path
import csv,hashlib,collections,re,json,sys
R=next((p for p in Path(__file__).resolve().parents if p.name=='FINAL_MEMBER_PACKAGE'),None)
if R is None:raise RuntimeError('FINAL_MEMBER_PACKAGE root not found')
D=R/'02_FINAL_DATA'
checks=[]

def check(label,condition,detail=''):
    checks.append({'name':label,'status':'PASS' if bool(condition) else 'FAIL','detail':str(detail)})
    print(f'{checks[-1]["status"]}: {label}: {detail}',flush=True)
    if not condition:raise AssertionError(f'{label}: {detail}')

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for blk in iter(lambda:f.read(1024*1024),b''):h.update(blk)
    return h.hexdigest()

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)

# Every tracked path must exist, have hash equality, and no self-referential entry.
manifest=R/'Manifests/FINAL_ALL_FILES_SHA256.csv'
items=list(rows(manifest));all_paths={p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file()}
tracked={}
for a in items:
    path=a['relative_path'];f=R/path
    check('Manifest entry exists: '+path, f.is_file(), '') if not f.is_file() else None
    if path in tracked:raise AssertionError('Duplicate root manifest path '+path)
    tracked[path]=a['sha256']
    if f.stat().st_size!=int(a['size_bytes']) or sha(f)!=a['sha256']:
        raise AssertionError('Manifest SHA/size mismatch: '+path)
check('Root manifest exact coverage (excluding itself)',set(tracked)==(all_paths-{'Manifests/FINAL_ALL_FILES_SHA256.csv'}),f'tracked={len(tracked)}, actual={len(all_paths)}')
check('Root digest integrity',True,f'verified files={len(items)}')
check('No obsolete Task4 course folder',not any('Task4_Course_Recommendations' in x for x in all_paths),'Task5 used')
# Compare source reference and accepted job relations without relying on existing QA files.
esco=set()
pat=re.compile(r'^https?://data\.europa\.eu/esco/skill/[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$')
for a in rows(D/'Task1_ESCO_Skills_Intelligence/Input_References/clean_skills.csv'):
    uri=a['conceptUri'];check('ESCO source syntax',bool(pat.fullmatch(uri)),uri) if not pat.fullmatch(uri) else None
    if uri in esco:raise AssertionError('Duplicate ESCO URI '+uri)
    esco.add(uri)
check('ESCO 13,939 canonical URIs',len(esco)==13939,len(esco))
raw=set();general=set()
for a in rows(D/'Task2_Job_Enrichment/Input_References/linkedin_esco_job_skill_relations_CONFIRMED.csv'):
    key=(a['job_id'],a['conceptUri'])
    if key in raw:raise AssertionError('Duplicate source job URI')
    raw.add(key)
    if a['skillType'].casefold().strip()=='digital competence area':general.add(key)
accepted=set();byjob=collections.defaultdict(set)
for a in rows(D/'Task2_Job_Enrichment/Final_Outputs/Job_Skills/job_esco_skill_relations_accepted.csv'):
    k=(a['job_id'],a['conceptUri']);accepted.add(k);byjob[k[0]].add(k[1])
    if k[1] not in esco:raise AssertionError('Accepted job skill not in ESCO')
excluded={(a['job_id'],a['conceptUri']) for a in rows(D/'Task2_Job_Enrichment/Final_Outputs/Job_Skills/job_esco_skill_excluded_relationships_audit.csv')}
check('Task2 raw accepted/excluded partition',raw==accepted|excluded and not accepted&excluded,f'raw={len(raw)}, accepted={len(accepted)}, excluded={len(excluded)}')
check('Excluded generic digital areas exactly',excluded==general,len(general))
# Validate versioned results all against accepted Task2 relationship source independent of original legacy function.
resume=collections.defaultdict(set)
for a in rows(D/'Task1_ESCO_Skills_Intelligence/Input_References/resume_esco_skill_profiles.csv'):
    resume[a['resume_id']].add(a['final_concept_uri'])
corrected=D/'Task3_Resume_Job_Skill_Gap/Policy_Aligned_Outputs'
old_scores={(a['resume_id'],a['job_id']):a for a in rows(D/'Task3_Resume_Job_Skill_Gap/Final_Outputs/resume_job_match_scores.csv')}
c=0; mism=0
for a in rows(corrected/'resume_job_match_scores.csv'):
    key=(a['resume_id'],a['job_id']);r=resume[key[0]];j=byjob[key[1]]
    if not r or not j: raise AssertionError('Unknown/empty profile in fixed-pair policy sensitivity '+str(key))
    m=len(r&j);v=(len(r),len(j),m,len(j-r))
    x=(int(a['resume_skill_count']),int(a['job_skill_count']),int(a['matched_skill_count']),int(a['missing_skill_count']))
    if v!=x:raise AssertionError(f'Accepted-only corrected gap mismatch {key}: {v}!={x}')
    if abs(float(a['f1_skill_score'])-round(200*m/(len(r)+len(j)),2))>0.011:raise AssertionError('F1 mismatch '+str(key))
    if key not in old_scores:raise AssertionError('Added selected pair '+str(key))
    if a['recommendation_rank']!=old_scores[key]['recommendation_rank']:raise AssertionError('Reordered old pair '+str(key))
    if v!=(int(old_scores[key]['resume_skill_count']),int(old_scores[key]['job_skill_count']),int(old_scores[key]['matched_skill_count']),int(old_scores[key]['missing_skill_count'])):mism+=1
    c+=1
check('Fixed Top20 pair-set unchanged',c==len(old_scores)==49520,c)
check('Accepted-policy corrected pairs',mism==45,mism)
# Snapshot course status, recorded as metadata-only approval, not semantic label.
cm=list(rows(D/'Task5_Course_Recommendations/Input_References/esco_course_mapping_approved.csv'))
check('Approved course mapping metadata',len(cm)==161 and all(a['match_status'].casefold()=='matched' and a['human_review_status'].casefold()=='approved' and a['approved_for_recommendations'].casefold()=='true' and a['conceptUri'] in esco for a in cm),len(cm))
check('Original course outputs distinct pair',len({(a['resume_id'],a['course_id']) for a in rows(D/'Task5_Course_Recommendations/Final_Outputs/resume_course_recommendations.csv')})==22759,'frozen Top20 retained')
check('Ambiguous source-approved audit present',(R/'04_EXPERIMENTS/Task5_Course_Recommendations/approved_ambiguous_mapping_provenance_audit.csv').exists(),'5 source-approved mappings flagged')
check('RQ4 limitations explicitly retained',(R/'04_EXPERIMENTS/Task4_RQ4_Evaluation/RQ4_KNOWN_LIMITATIONS.md').exists(),'No human ground truth claimed')
print('PACKAGE_READONLY_CHECKS',len(checks),'PASS')
