"""Validate the explicit frozen-output presentation path; no research calculations."""
def operational_context(gap, mode):
    if mode != 'operational':
        return {}
    rid = gap.get('resume_id')
    state = gap.get('runtime_status')
    learning = gap.get('frozen_learning')
    if (not isinstance(rid, str) or not rid or gap.get('data_snapshot') != 'v1.2'
            or state not in ('has_recommendations','eligible_no_recommendations','not_eligible')
            or not isinstance(learning, dict)):
        raise ValueError('Operational mode requires verified candidate-scoped v1.2 results')
    # Prevent accidental cross-candidate rows in a future integration adapter.
    for key in ('recommendations','pair_summaries','skill_details'):
        if not isinstance(gap.get(key), list) or any(r.get('resume_id') != rid for r in gap[key]):
            raise ValueError('Operational candidate mismatch')
    for key in ('priorities','courses','skill_explanations','skill_coverage','course_to_job_traceability','uncovered_skills'):
        if not isinstance(learning.get(key), list) or any(r.get('resume_id') != rid for r in learning[key]):
            raise ValueError('Operational learning candidate mismatch')
    return {'known_resume_id': rid, 'runtime_status': state}
