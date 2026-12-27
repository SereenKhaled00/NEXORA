"""NEXORA GP2 / Official Task 2: independent LinkedIn–ESCO job skill validation.

Technical ESCO-reference QA only; accepted URIs are NOT independently verified
semantic ground truth. Jobs without accepted ESCO evidence are UNKNOWN, not skill-free.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ESCO_URI_REGEX = r"http://data\.europa\.eu/esco/skill/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
ACCEPTED_TYPES = {"knowledge", "skill/competence"}
RELATION_COLUMNS = ["job_id", "conceptUri", "esco_skill", "skillType", "reuseLevel", "matched_aliases"]
SKILL_COLUMNS = ["conceptUri", "preferredLabel", "skillType", "reuseLevel", "conceptType"]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def read_inputs(relations_file: Path, skills_file: Path, jobs_file: Path):
    """Read fixed source snapshots without modifying them.

    Read ONLY job_id from the large LinkedIn dataset: no unnecessary free-text
    job descriptions are loaded or copied into analytical outputs.
    """
    rel = pd.read_csv(relations_file, dtype='string', keep_default_na=False, encoding='utf-8-sig')
    skills = pd.read_csv(skills_file, dtype='string', keep_default_na=False, encoding='utf-8-sig')
    jobs = pd.read_csv(jobs_file, dtype='string', keep_default_na=False, usecols=['job_id'], encoding='utf-8-sig')
    for name, frame, cols in [('Job relations', rel, RELATION_COLUMNS), ('ESCO skills', skills, SKILL_COLUMNS), ('LinkedIn jobs',jobs,['job_id'])]:
        missing = set(cols) - set(frame.columns)
        if missing:
            raise ValueError(f'{name} missing required columns: {sorted(missing)}')
    if skills['conceptUri'].duplicated().any():
        raise ValueError('ESCO reference contains duplicate conceptUri values')
    if jobs['job_id'].duplicated().any():
        raise ValueError('LinkedIn source has duplicate job_id values; audit before merging')
    return rel, skills, jobs


def validate_job_skills(relations: pd.DataFrame, skills: pd.DataFrame, jobs: pd.DataFrame):
    """Return (accepted_relations, excluded_audit, all_job_profiles, metrics, qa_report).

    Reference data may contain legitimate ESCO concept URIs whose record type is
    generic `digital competence area` in this LinkedIn mapping. Isolate these
    instead of treating them as granular accepted skill evidence.
    """
    r = relations.loc[:, RELATION_COLUMNS].copy()
    s = skills.loc[:, SKILL_COLUMNS].copy()
    j = jobs.loc[:, ['job_id']].copy()
    for frame, cols in [(r,RELATION_COLUMNS),(s,SKILL_COLUMNS),(j,['job_id'])]:
        for c in cols:
            frame[c] = frame[c].astype('string').str.strip()
    s = s.rename(columns={'preferredLabel':'reference_preferredLabel', 'skillType':'reference_skillType', 'reuseLevel':'reference_reuseLevel','conceptType':'reference_conceptType'})
    m = r.merge(s, on='conceptUri', how='left', validate='many_to_one', sort=False, indicator=True)
    has_job = m['job_id'].ne('')
    has_uri = m['conceptUri'].ne('')
    valid_uri = m['conceptUri'].str.fullmatch(ESCO_URI_REGEX).fillna(False)
    in_reference = m['_merge'].eq('both')
    has_catalog_job = m['job_id'].isin(set(j['job_id']))
    raw_type = m['skillType'].str.lower()
    ref_type = m['reference_skillType'].fillna('').str.lower().str.strip()
    is_generic_area = raw_type.eq('digital competence area')
    ref_is_granular = ref_type.isin(ACCEPTED_TYPES)
    raw_is_granular = raw_type.isin(ACCEPTED_TYPES)
    type_matches = raw_type.eq(ref_type)
    reuse_matches = m['reuseLevel'].eq(m['reference_reuseLevel'].fillna(''))
    duplicate_pair = m.duplicated(['job_id','conceptUri'], keep='first')
    conditions = [
        ~has_job, ~has_uri, ~valid_uri, ~in_reference, ~has_catalog_job,
        is_generic_area, ~raw_is_granular, ~ref_is_granular,
        ~type_matches, ~reuse_matches, duplicate_pair,
    ]
    reasons = [
        'missing_job_id', 'missing_uri', 'invalid_uri_format', 'uri_not_in_esco',
        'job_id_not_in_linkedin_snapshot', 'generic_digital_competence_area',
        'unsupported_source_skill_type', 'reference_not_granular_skill',
        'skill_type_metadata_mismatch', 'reuse_level_metadata_mismatch',
        'duplicate_job_skill_pair'
    ]
    m['validation_reason'] = np.select([np.asarray(c.fillna(False),dtype=bool) for c in conditions], reasons, default='accepted')
    accepted = m.loc[m['validation_reason'].eq('accepted')].drop(columns=['_merge']).copy()
    excluded = m.loc[m['validation_reason'].ne('accepted')].drop(columns=['_merge']).copy()
    accepted['validation_status'] = 'Accepted_ESCO_Reference'
    excluded['validation_status'] = 'Excluded_From_Accepted_Evidence'

    # Generate reproducible profiles for every job, including jobs with no links.
    # Sort URI values lexicographically (no dependence on source row order).
    reduced = accepted[['job_id','conceptUri']].drop_duplicates().sort_values(['job_id','conceptUri'],kind='stable')
    by_job = reduced.groupby('job_id', sort=False)['conceptUri'].agg(list).rename('skill_uri_list')
    raw_counts = r.groupby('job_id',sort=False).size().rename('raw_relation_count')
    excluded_counts = excluded.groupby('job_id',sort=False).size().rename('excluded_relation_count')
    profiles = j.merge(raw_counts, left_on='job_id',right_index=True,how='left', validate='one_to_one')
    profiles = profiles.merge(excluded_counts,left_on='job_id',right_index=True,how='left', validate='one_to_one')
    profiles = profiles.merge(by_job,left_on='job_id',right_index=True,how='left', validate='one_to_one')
    profiles['raw_relation_count'] = profiles['raw_relation_count'].fillna(0).astype('int64')
    profiles['excluded_relation_count'] = profiles['excluded_relation_count'].fillna(0).astype('int64')
    profiles['skill_uri_list'] = profiles['skill_uri_list'].map(lambda v: v if isinstance(v,list) else [])
    profiles['accepted_skill_count'] = profiles['skill_uri_list'].map(len).astype('int64')
    profiles['accepted_esco_skill_uris'] = profiles['skill_uri_list'].map(lambda values: json.dumps(values, ensure_ascii=False, separators=(',',':')))
    profiles['skill_evidence_status'] = np.where(profiles['accepted_skill_count']>0, 'accepted', 'unknown')
    profiles['unknown_reason'] = np.select([
        profiles['accepted_skill_count'].gt(0),
        profiles['raw_relation_count'].eq(0),
    ], ['', 'no_job_skill_relationship_record'], default='only_unaccepted_relationships')
    profiles['evidence_interpretation'] = np.where(profiles['accepted_skill_count']>0,
        'Has accepted ESCO URI evidence; semantic relevance not independently verified',
        'Unknown: absence of accepted mapped evidence does not establish no required skills')
    profiles=profiles.drop(columns=['skill_uri_list'])

    original_pair_count = len(r)
    metrics = {
        'source_relationship_rows':len(r),
        'source_job_ids_with_links':int(r.job_id.nunique()),
        'source_unique_esco_concepts':int(r.conceptUri.nunique()),
        'linkedin_jobs_in_snapshot':len(j),
        'esco_reference_skills':len(s),
        'source_duplicate_pairs':int(r.duplicated(['job_id','conceptUri']).sum()),
        'source_invalid_esco_uri_format':int((~valid_uri).sum()),
        'source_uri_missing_from_esco':int((~in_reference).sum()),
        'source_unknown_job_ids':int((~has_catalog_job).sum()),
        'accepted_relationship_rows':len(accepted),
        'excluded_relationship_rows':len(excluded),
        'excluded_generic_digital_area_rows':int(excluded['validation_reason'].eq('generic_digital_competence_area').sum()),
        'excluded_unique_concepts':int(excluded['conceptUri'].nunique()),
        'jobs_with_accepted_skill_evidence':int(profiles['accepted_skill_count'].gt(0).sum()),
        'jobs_with_unknown_skill_evidence':int(profiles['accepted_skill_count'].eq(0).sum()),
        'unknown_jobs_without_any_links':int(profiles['raw_relation_count'].eq(0).sum()),
        'unknown_jobs_only_unaccepted_links':int((profiles['raw_relation_count'].gt(0)&profiles['accepted_skill_count'].eq(0)).sum()),
        'accepted_unique_esco_concepts':int(accepted['conceptUri'].nunique()),
    }
    test_values = [
        ('Source required columns', set(RELATION_COLUMNS).issubset(relations.columns)),
        ('Reference required columns', set(SKILL_COLUMNS).issubset(skills.columns)),
        ('LinkedIn IDs unique', len(j)==j.job_id.nunique()),
        ('All source job IDs known', metrics['source_unknown_job_ids']==0),
        ('Source duplicate job-ESCO pairs', metrics['source_duplicate_pairs']==0),
        ('ESCO URI syntax valid', metrics['source_invalid_esco_uri_format']==0),
        ('ESCO URIs in reference', metrics['source_uri_missing_from_esco']==0),
        ('All rows accounted for', len(accepted)+len(excluded)==original_pair_count),
        ('Accepted pairs unique', not accepted.duplicated(['job_id','conceptUri']).any()),
        ('Accepted types granular', accepted['skillType'].isin(ACCEPTED_TYPES).all()),
        ('Accepted reference types granular', accepted['reference_skillType'].isin(ACCEPTED_TYPES).all()),
        ('Accepted metadata consistent', (accepted['skillType']==accepted['reference_skillType']).all() and (accepted['reuseLevel']==accepted['reference_reuseLevel']).all()),
        ('Digital areas absent from accepted', not accepted['skillType'].eq('digital competence area').any()),
        ('Digital area exceptions audited', (r.skillType.eq('digital competence area').sum()==metrics['excluded_generic_digital_area_rows'])),
        ('One profile per LinkedIn job', len(profiles)==len(j) and profiles.job_id.is_unique),
        ('Accepted profile totals reconcile', profiles.accepted_skill_count.sum()==len(accepted)),
        ('Unknown not labeled skill-free', (profiles.loc[profiles.skill_evidence_status.eq('unknown'),'evidence_interpretation'].str.startswith('Unknown')).all()),
    ]
    qa = pd.DataFrame([{'check_name':label,'passed':bool(passed),'status':'PASS' if passed else 'FAIL'} for label,passed in test_values])
    return accepted,excluded,profiles,metrics,qa
