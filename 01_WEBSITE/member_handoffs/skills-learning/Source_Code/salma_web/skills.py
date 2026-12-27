"""Skills view adapter. The only data source is the injected STEP 05 result."""
from decimal import Decimal, InvalidOperation
from .operational_context import operational_context

STATUS = {'matched': ('Matched','check','Accepted ESCO evidence is present in the candidate profile.'),
          'not_evidenced': ('Not Evidenced','document','No accepted matching ESCO evidence was found in the available profile. This is not proof of missing competency.'),
          'requires_verification': ('Requires Verification','shield','A disputed, unverified ESCO link requires review; it is not accepted evidence or eligible for course priority.')}
TABS = {'details':'Skill Details','overview':'Coverage Overview','evidence':'Evidence'}

def score_display(value):
    # Only the presentation is rounded; the original score remains untouched.
    if value is None or value == '' or isinstance(value, bool):
        return 'N/A'
    try:
        number = Decimal(str(value))
        return format(number, '.4f') if number.is_finite() else 'N/A'
    except (InvalidOperation, ValueError):
        return 'N/A'

def make_view(gap, job_id=None, status='all', tab='details', mode='mock'):
    rows = gap['recommendations']; pairs = gap['pair_summaries']; details = gap['skill_details']
    if mode not in ('mock','demo','external','operational'): raise ValueError('Invalid mode')
    context = operational_context(gap, mode)
    if status not in ('all',*STATUS): raise ValueError('Invalid skill filter')
    if tab not in TABS: raise ValueError('Invalid tab')
    summaries = {(str(p['job_id']),int(p['rank'])):p for p in pairs}
    options = []
    for row in rows:
        key = (str(row['job_id']),int(row['rank']))
        p = summaries[key]
        options.append({'id':key[0], 'rank':key[1], 'title':row.get('job_title') or row.get('title') or row.get('title_clean') or f'Job {key[0]}', 'location':row.get('location'), 'employment_type':row.get('employment_type') or row.get('work_type'), 'coverage':p['job_skill_coverage_pct'], 'recommendation_score':row.get('recommendation_score', row.get('score'))})
    for option in options:
        option['recommendation_score_display'] = score_display(option['recommendation_score'])
    if not options:
        if mode == 'operational' and job_id is not None:
            raise KeyError('Selected job is not in the supplied Top-5')
        return dict(**context, options=[], selected=None, mode=mode, status=status, tab=tab, tabs=TABS, statuses=STATUS, details=[], summary=None, metrics=[], note='No direct job recommendations are available.')
    selected = next((o for o in options if o['id']==job_id),None) if job_id is not None else options[0]
    if selected is None: raise KeyError('Selected job is not in the supplied Top-5')
    p=summaries[(selected['id'],selected['rank'])]; cov=p['job_skill_coverage_pct']
    evidence_available=p['policy_evidence_status']=='observed_partial'
    metrics=[{'key':k,'label':v[0],'count':p[col] if evidence_available else None,'icon':v[1]} for (k,v),col in zip(STATUS.items(),['matched_skill_count','not_evidenced_skill_count','requires_verification_skill_count'])]
    requirement_count=p['job_accepted_esco_skill_count']
    distribution=[dict(m, percent=100*m['count']/requirement_count) for m in metrics] if evidence_available and requirement_count else []
    selected_details=[]
    for d in details:
        if str(d['job_id'])!=selected['id'] or int(d['rank'])!=selected['rank']: continue
        k=d['skill_evidence_status']
        if status!='all' and status!=k: continue
        label,icon,explanation=STATUS[k]
        selected_details.append({'name':d['esco_preferred_label'],'uri':d['conceptUri'],'key':k,'label':label,'icon':icon,'explanation':explanation,'policy':d['operational_skill_policy'],'eligible':d['eligible_for_course_priority'], 'reference':d.get('evidence_reference') or d.get('source_reference') or d.get('source')})
    note=('Job skill evidence is unknown; coverage is unavailable, not zero.' if p['policy_evidence_status']=='unknown_job_skill_evidence' else 'Candidate skill evidence is unknown; coverage is unavailable, not zero.' if not evidence_available else 'Coverage is the share of accepted job-skill requirements evidenced by the candidate profile; it is not the job recommendation score.')
    return dict(**context, options=options,selected=selected,mode=mode,status=status,tab=tab,tabs=TABS,statuses=STATUS,details=selected_details,summary=p,metrics=metrics,note=note,coverage=cov,requirement_count=requirement_count,distribution=distribution)

def create_skills_blueprint(provider, mode='mock'):
    from flask import Blueprint, render_template, request, abort
    bp=Blueprint('salma_skills',__name__,template_folder='templates',static_folder='static',static_url_path='/salma-assets')
    @bp.get('/skills')
    def skills_page():
        gap=provider()
        try:
            view=make_view(gap,request.args.get('job_id'),request.args.get('status','all'),request.args.get('tab','details'),mode)
        except KeyError:
            abort(404,description='Job not in current recommendations')
        except ValueError:
            abort(400,description='Invalid skills filter or view')
        return render_template('salma/skills.html',view=view)
    return bp
