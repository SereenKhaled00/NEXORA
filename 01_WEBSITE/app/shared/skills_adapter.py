"""Review implementation. Caller supplies fresh, authorized server-side records only."""
from copy import deepcopy
from .recommendation_adapter import build_external_job_input

def external_payload(profile, context, bundle, *, result_binding, selected_job_id=None, **trust):
    """Use the server's stored binding from computation time, never client parameters."""
    build_external_job_input(profile, context, **trust)
    if context['processing_status'] not in ('completed', 'partial'):
        raise ValueError('processing_incomplete')
    for key in ('session_id', 'resume_id', 'input_mode', 'data_snapshot'):
        if result_binding.get(key) != context[key]:
            raise ValueError('binding_mismatch')
    rev = result_binding.get('profile_revision')
    if type(rev) is not int or rev != profile['profile_revision']:
        raise ValueError('stale_results')
    rid = profile['resume_id']
    jobs = bundle['jobs']
    if jobs['resume_id'] != rid or jobs['mode'] != 'external':
        raise ValueError('invalid_job_context')
    rows = jobs['direct_recommendations']
    if not isinstance(rows, list) or len(rows) > 5:
        raise ValueError('invalid_top5')
    ids, ranks = set(), set()
    for row in rows:
        jid, rank = row['job_id'], str(row['rank'])
        if (row['resume_id'] != rid or not isinstance(jid, str) or not jid.strip()
                or jid in ids or rank not in ('1','2','3','4','5') or rank in ranks):
            raise ValueError('invalid_pair')
        ids.add(jid)
        ranks.add(rank)
    if selected_job_id is not None and selected_job_id not in ids:
        raise ValueError('job_outside_direct_results')
    return dict(resume_id=rid, accepted_uris=list(profile['accepted_esco_uris']),
                recommendations=deepcopy(rows))
