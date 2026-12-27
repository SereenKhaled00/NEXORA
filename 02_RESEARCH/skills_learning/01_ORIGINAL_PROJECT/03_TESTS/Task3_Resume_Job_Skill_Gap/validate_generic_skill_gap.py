"""Validation of the independent Task 3 generic model and its fixed real-data sample.
Does not claim human-reviewed RQ4 semantic precision/recall/F1.
"""
import csv
import hashlib
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CODE = ROOT / '01_FINAL_CODE' / 'Task3_Resume_Job_Skill_Gap'
DATA = ROOT / '02_FINAL_DATA' / 'Task3_Resume_Job_Skill_Gap'
sys.path.insert(0, str(CODE))
from generic_skill_gap import load_esco_reference, calculate_skill_gap
from run_generic_skill_gap import run_sample, run_snapshot


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check_and_report(run_computation=True):
    orig = [DATA / 'Input_References' / x for x in [
        'clean_skills.csv', 'resume_esco_skill_profiles.csv',
        'linkedin_esco_job_skill_relations_CONFIRMED.csv']]
    def hash_file(path):
        h=hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(2**20), b''):h.update(block)
        return h.hexdigest()
    before = [hash_file(p) for p in orig]
    if run_computation:
        sample_results=run_sample()
        real_results,audit=run_snapshot()
    else:
        sample_results=read_csv(DATA / 'Generic_Outputs' / 'generic_skill_gap_sample_results.csv')
        real_results=read_csv(DATA / 'Generic_Outputs' / 'generic_skill_gap_real_snapshot_results.csv')
        audit=dict((r['metric'],int(r['value'])) for r in read_csv(HERE / 'generic_skill_gap_input_snapshot_audit.csv') if r['metric'] not in ('',))
    checks=[]
    def record(name, ok, detail):checks.append({'test_name':name,'status':'PASS' if ok else 'FAIL','detail':str(detail)})
    record('Inputs unchanged SHA256 after computation',before==[hash_file(p) for p in orig],'3 source CSV snapshots read-only')
    record('ESCO reference size',audit.get('esco_reference_uris')==13939,audit.get('esco_reference_uris'))
    record('Resume snapshot profiles observed',audit.get('resume_profiles_with_observed_skills')==2476,audit.get('resume_profiles_with_observed_skills'))
    record('Job snapshot profiles observed',audit.get('job_profiles_with_observed_skills')==119626,audit.get('job_profiles_with_observed_skills'))
    record('General digital competence exclusions',audit.get('job_general_digital_area_excluded')==84,audit.get('job_general_digital_area_excluded'))
    record('No invalid or missing URI source rows', audit.get('job_invalid_or_missing_rows',0)==0 and audit.get('resume_invalid_or_missing_rows',0)==0, f"jobs={audit.get('job_invalid_or_missing_rows',0)}, resumes={audit.get('resume_invalid_or_missing_rows',0)}")
    record('No duplicate links in source snapshots',audit.get('job_duplicate_skill_links',0)==0 and audit.get('resume_duplicate_skill_links',0)==0,'resume_id–conceptUri / job_id–conceptUri')
    record('13 fixed synthetic examples evaluated',len(sample_results)==13,len(sample_results))
    pairs=read_csv(DATA/'Generic_Sample_Inputs'/'real_snapshot_pairs_sample.csv')
    record('12 fixed real-source pairs evaluated',len(real_results)==len(pairs)==12,len(real_results))
    record('Pair order preserved',[(x['resume_id'],x['job_id']) for x in real_results]==[(x['resume_id'],x['job_id']) for x in pairs], 'no reranking')
    unknown=[x for x in real_results if 'unknown' in x['skill_evidence_status']]
    record('Unknown profiles not treated as empty',len(unknown)==2 and all(x['matched_skill_count'] in (None,'') for x in unknown),len(unknown))
    record('Real source comparisons flagged provisional',all(x['interpretation']=='provisional_observed_comparison' for x in real_results[:10]),'10/10 partial evidence')
    cross=[];matched_count_ok=True;coverage_ok=True;setmath_ok=True
    for r,pair in zip(real_results[:10],pairs[:10]):
        m=int(r['matched_skill_count']);nr=int(r['not_evidenced_skill_count']);j=int(r['job_skill_count'])
        rm=int(r['resume_skill_count']);o=int(r['resume_only_skill_count'])
        bcount=int(pair['legacy_matched_count_reference_only'])
        bcov=float(pair['legacy_job_coverage_reference_only'])
        passed_count=m==bcount
        passed_cov=round(float(r['job_skill_coverage_pct']),2)==bcov
        passed_sets=m+nr==j and m+o==rm
        matched_count_ok&=passed_count;coverage_ok&=passed_cov;setmath_ok&=passed_sets
        cross.append({'resume_id':r['resume_id'],'job_id':r['job_id'],
                      'legacy_matched_count':bcount,'generic_matched_count':m,
                      'count_match':passed_count,'legacy_job_coverage_pct':bcov,
                      'generic_job_coverage_pct':r['job_skill_coverage_pct'],
                      'coverage_match_2dp':passed_cov,'set_partition_integrity':passed_sets})
    record('Matched skill counts agree with saved legacy sample',matched_count_ok,'10/10 pairs')
    record('Job coverage agrees with saved legacy sample to 2dp',coverage_ok,'10/10 pairs')
    record('Matched and not-evidenced partition counts valid',setmath_ok,'10/10 pairs')
    # Independent fixed examples are separately tested by unittest, not inferred from outputs.
    suite=unittest.defaultTestLoader.discover(str(HERE),pattern='test_generic_skill_gap.py')
    import io
    stream=io.StringIO()
    test_result=unittest.TextTestRunner(stream=stream,verbosity=1).run(suite)
    record('Independent generic model unit tests',test_result.wasSuccessful() and test_result.testsRun>=29, f"{test_result.testsRun} tests; failures={len(test_result.failures)} errors={len(test_result.errors)}")
    with (HERE/'generic_skill_gap_qa_report.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['test_name','status','detail']);w.writeheader();w.writerows(checks)
    with (HERE/'generic_skill_gap_legacy_sample_comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cross[0]));w.writeheader();w.writerows(cross)
    print(f"Generic Skill-Gap QA: {sum(c['status']=='PASS' for c in checks)}/{len(checks)} PASS")
    if any(c['status']!='PASS' for c in checks):
        print(*[c for c in checks if c['status']!='PASS'],sep='\n')
        raise AssertionError('Generic Skill-Gap QA did not pass')
    return checks

if __name__=='__main__':check_and_report()
