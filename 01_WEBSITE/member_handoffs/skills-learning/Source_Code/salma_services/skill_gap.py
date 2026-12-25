"""Web adaptation of the original generic skill gap and v1.2 Option B policy.
No job retrieval/ranking or writes to original research data.
"""
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import csv
import json
import pandas as pd

PACKAGE_ROOT = Path(__file__).resolve().parents[1] / 'FINAL_MEMBER_PACKAGE'

@lru_cache(maxsize=1)
def resources():
    path = PACKAGE_ROOT / '01_FINAL_CODE/Task3_Resume_Job_Skill_Gap/generic_skill_gap.py'
    spec = spec_from_file_location('_salma_original_gap', path)
    if spec is None or spec.loader is None:
        raise ImportError(str(path))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    ref = PACKAGE_ROOT / '02_FINAL_DATA/Task3_Resume_Job_Skill_Gap/Input_References/clean_skills.csv'
    valid = module.load_esco_reference(ref)
    meta = pd.read_csv(ref, usecols=['conceptUri','preferredLabel','skillType','reuseLevel'], dtype=str)
    labels = meta.set_index('conceptUri').to_dict('index')
    return module, valid, labels


def load_job_profiles(path, job_ids=None):
    """Read Task2 accepted profiles; missing job IDs are not fabricated."""
    wanted = None if job_ids is None else {str(x) for x in job_ids}
    out = {}
    with open(path, encoding='utf-8-sig', newline='') as fh:
        reader = csv.DictReader(fh)
        if not {'job_id','accepted_esco_skill_uris','skill_evidence_status'}.issubset(reader.fieldnames or []):
            raise ValueError('Invalid job profile schema')
        for row in reader:
            jid = row['job_id']
            if wanted is not None and jid not in wanted:
                continue
            if jid in out:
                raise ValueError('Duplicate job profile: '+jid)
            uris = json.loads(row['accepted_esco_skill_uris'])
            status = row['skill_evidence_status']
            if not isinstance(uris,list) or status not in {'accepted','unknown'} or (status=='unknown') != (not uris):
                raise ValueError('Invalid job evidence: '+jid)
            out[jid] = {'uris': uris, 'status': status}
    return out


def analyze_top5(resume_id, accepted_uris, recommendations, job_profiles, disputed_uris=()):
    """One candidate, 0–5 supplied recommendation rows, in their original order.
    accepted_uris must be vetted upstream; None means unknown candidate evidence.
    Returns original rows, separate downstream summaries and per-skill evidence.
    A disputed URI must not also be accepted. Disputes must be candidate-specific.
    """
    module, valid, labels = resources()
    rid = str(resume_id)
    if not rid.strip(): raise ValueError('Missing resume ID')
    if isinstance(accepted_uris,str) or isinstance(disputed_uris,str):
        raise TypeError('Use URI collections, not a string')
    r = None if accepted_uris is None else set(accepted_uris)
    disputed = set(disputed_uris)
    if not disputed <= valid or (r is not None and (not r <= valid or r & disputed)):
        raise ValueError('Invalid or overlapping accepted/disputed skill URIs')
    rows = [dict(row) for row in recommendations]
    if len(rows)>5: raise ValueError('Maximum five direct recommendations')
    jobs_seen, ranks_seen = set(), set()
    summaries, details = [], []
    for row in rows:
        jid = str(row['job_id']); raw_rank = row['rank']
        if isinstance(raw_rank,bool) or str(raw_rank) not in {'1','2','3','4','5'}:
            raise ValueError('Invalid recommendation rank')
        rank = int(raw_rank)
        if not jid.strip() or str(row.get('resume_id',rid))!=rid or rank not in range(1,6) or rank in ranks_seen or jid in jobs_seen:
            raise ValueError('Invalid/duplicate Top-5 pair or rank')
        jobs_seen.add(jid); ranks_seen.add(rank)
        profile = job_profiles.get(jid)
        if profile is None:
            j = None
        else:
            status = profile['status']; uris = profile['uris']
            if status not in {'accepted','unknown'} or not isinstance(uris,(list,tuple,set)) or (status=='unknown') != (not uris):
                raise ValueError('Invalid job evidence: '+jid)
            j = None if status=='unknown' else set(uris)
        if j is not None and not j <= valid: raise ValueError('Unknown job URI')
        source_status = row.get('skill_evidence_status')
        if source_status is not None and (source_status not in {'available','unknown'} or (source_status=='unknown') != (j is None)):
            raise ValueError('Ranking/job evidence status mismatch: '+jid)
        x = module.calculate_skill_gap(rid,jid,r,j,resume_evidence_status='unknown' if r is None else 'partial',job_evidence_status='unknown' if j is None else 'partial',valid_uris=valid)
        base = dict(resume_id=rid,job_id=jid,rank=rank,candidate_esco_skill_count=None if r is None else len(r),job_accepted_esco_skill_count=None if j is None else len(j),matched_skill_count=None,not_evidenced_skill_count=None,requires_verification_skill_count=0 if j is None else None,job_skill_coverage_pct=None,candidate_skill_coverage_pct=None,jaccard_similarity=None,f1_skill_score_pct=None,skill_gap_score_pct=None,eligible_not_evidenced_count=None,policy_evidence_status='unknown_job_skill_evidence' if j is None else 'unknown_resume_skill_evidence',evidence_note='Unknown job skill evidence; null scores; not zero' if j is None else 'Unknown candidate evidence; null scores; not zero')
        if r is not None and j is not None:
            match=r&j; rv=(j-r)&disputed; missing=j-r-rv
            cov=round(100*len(match)/len(j),2)
            base.update(matched_skill_count=len(match),not_evidenced_skill_count=len(missing),requires_verification_skill_count=len(rv),job_skill_coverage_pct=cov,candidate_skill_coverage_pct=x['candidate_skill_coverage_pct'],jaccard_similarity=x['jaccard_similarity'],f1_skill_score_pct=round(200*len(match)/(len(r)+len(j)),2),skill_gap_score_pct=round(100-cov,2),eligible_not_evidenced_count=len(missing),policy_evidence_status='observed_partial',evidence_note='Skill gap score = 100 - observed job coverage; not proof of confirmed missing skill')
            for classification,uris,policy in [('matched',match,'accepted_native'),('not_evidenced',missing,'potential_not_evidenced'),('requires_verification',rv,'excluded_unverified_from_course')]:
                for uri in sorted(uris):
                    details.append(dict(resume_id=rid,job_id=jid,rank=rank,conceptUri=uri,esco_preferred_label=labels[uri]['preferredLabel'],skill_evidence_status=classification,operational_skill_policy=policy,eligible_for_course_priority=classification=='not_evidenced'))
        summaries.append(base)
    return {'recommendations':rows,'pair_summaries':summaries,'skill_details':details}
