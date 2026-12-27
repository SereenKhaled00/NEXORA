"""Web adapter for the frozen v1.2 course component and priority policy."""
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
import sys
import pandas as pd
from .skill_gap import PACKAGE_ROOT, resources

KEYS = ['resume_id','job_id','rank']
PRIORITY_COLUMNS = ['resume_id','conceptUri','esco_skill','skill_type','reuse_level','recommended_jobs_requiring_skill','best_recommendation_rank','average_recommendation_rank','average_job_coverage_score','average_f1_skill_score','skill_priority_rank']

@lru_cache(maxsize=1)
def course_resources():
    path = PACKAGE_ROOT / '01_FINAL_CODE/Task5_Course_Recommendations/course_recommendation_component.py'
    spec = spec_from_file_location('_salma_original_courses', path)
    if spec is None or spec.loader is None:
        raise ImportError(str(path))
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    data = PACKAGE_ROOT / '02_FINAL_DATA'
    mapping = pd.read_csv(data/'Task5_Course_Recommendations/Input_References/esco_course_mapping_approved.csv', low_memory=False)
    catalog = pd.read_csv(data/'Task3_Resume_Job_Skill_Gap/V2_Top5_Input_References/course_catalog_prepared_VERIFIED_SOURCE.csv', usecols=['course_id','course_url','course_data_quality_score'], dtype={'course_id':'string','course_url':'string'})
    return module, mapping, catalog


def build_priorities(pair_summaries, skill_details):
    """Replay the approved v1.2 grouping and sorting; no ranking of jobs."""
    pairs = pd.DataFrame(pair_summaries).copy()
    evidence = pd.DataFrame(skill_details).copy()
    if evidence.empty:
        return pd.DataFrame(columns=PRIORITY_COLUMNS), pd.DataFrame(columns=KEYS+['conceptUri'])
    if pairs.empty or pairs.duplicated(KEYS).any() or evidence.duplicated(KEYS+['conceptUri']).any():
        raise ValueError('Missing or duplicate skill-gap pair/evidence keys')
    if not evidence.skill_evidence_status.isin(['matched','not_evidenced','requires_verification']).all():
        raise ValueError('Unexpected skill evidence classification')
    flags = evidence.eligible_for_course_priority
    if not flags.isin([True, False]).all() or not flags.eq(evidence.skill_evidence_status.eq('not_evidenced')).all():
        raise ValueError('Course eligibility conflicts with skill classification')
    if len(evidence.merge(pairs[KEYS],on=KEYS,how='inner',validate='many_to_one')) != len(evidence):
        raise ValueError('Evidence lacks pair lineage')
    missing = evidence[evidence.skill_evidence_status.eq('not_evidenced')].copy()
    if missing.empty:
        return pd.DataFrame(columns=PRIORITY_COLUMNS), missing
    labels = resources()[2]
    if not set(missing.conceptUri) <= set(labels):
        raise ValueError('Unknown ESCO URI in priorities')
    missing['esco_skill'] = missing.conceptUri.map(lambda u:labels[u]['preferredLabel'])
    missing['skill_type'] = missing.conceptUri.map(lambda u:labels[u]['skillType'])
    missing['reuse_level'] = missing.conceptUri.map(lambda u:labels[u]['reuseLevel'])
    missing = missing.merge(pairs[KEYS+['job_skill_coverage_pct','f1_skill_score_pct','policy_evidence_status']],on=KEYS,validate='many_to_one')
    if not missing.policy_evidence_status.eq('observed_partial').all() or missing[['job_skill_coverage_pct','f1_skill_score_pct']].isna().any().any():
        raise ValueError('Unknown evidence cannot be actionable')
    priority = (missing.groupby(['resume_id','conceptUri','esco_skill','skill_type','reuse_level'],dropna=False,as_index=False)
        .agg(recommended_jobs_requiring_skill=('job_id','nunique'),best_recommendation_rank=('rank','min'),average_recommendation_rank=('rank','mean'),average_job_coverage_score=('job_skill_coverage_pct','mean'),average_f1_skill_score=('f1_skill_score_pct','mean')))
    for col in ['average_recommendation_rank','average_job_coverage_score','average_f1_skill_score']:
        priority[col] = priority[col].round(2)
    priority = priority.sort_values(['resume_id','recommended_jobs_requiring_skill','best_recommendation_rank','average_recommendation_rank','esco_skill'],ascending=[True,False,True,True,True],kind='stable').reset_index(drop=True)
    priority['skill_priority_rank'] = priority.groupby('resume_id').cumcount()+1
    return priority, missing


def course_frames(pair_summaries, skill_details):
    """Batch-capable core; invokes original recommendation component unchanged."""
    priority, missing = build_priorities(pair_summaries,skill_details)
    module,mapping,catalog = course_resources()
    outputs = module.recommend_courses_for_missing_skills(priority,mapping,score_snapshot=catalog,max_skills=5,max_courses_per_skill=3,max_courses_per_resume=10)
    linked = outputs.skill_explanations.merge(missing[KEYS+['conceptUri']],on=['resume_id','conceptUri'],how='left',validate='many_to_many')
    if linked.job_id.isna().any():
        raise AssertionError('Recommended course has no job lineage')
    return {'priorities':priority,'courses':outputs.courses,'skill_explanations':outputs.skill_explanations,'skill_coverage':outputs.skill_coverage,'course_to_job_traceability':linked,'uncovered_skills':outputs.skill_coverage[outputs.skill_coverage.evidence_status.ne('ConfirmedCourseAvailable')].copy()}


def recommend_learning(gap_result):
    """One candidate's analyze_top5 result -> JSON-compatible learning results."""
    rows = gap_result['pair_summaries']
    if len(rows)>5 or len({str(r['resume_id']) for r in rows})>1:
        raise ValueError('Expected one candidate and at most five jobs')
    frames = course_frames(rows,gap_result['skill_details'])
    result = {k:v.astype(object).where(pd.notna(v),None).to_dict('records') for k,v in frames.items()}
    result['evidence_status'] = ('no_recommendations' if not rows else 'unknown_evidence' if not any(r['policy_evidence_status']=='observed_partial' for r in rows) else 'partial_evidence' if any(r['policy_evidence_status']!='observed_partial' for r in rows) else 'observed_evidence')
    return result
