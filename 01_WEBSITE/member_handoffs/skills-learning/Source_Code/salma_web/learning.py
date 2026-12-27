"""Presentation adapter for the tested course service; no course re-ranking."""
from urllib.parse import urlsplit
from salma_services.courses import recommend_learning
from .operational_context import operational_context
from .mapping_evidence import mapping_evidence, MappingEvidenceError

NOTES = {
    'no_recommendations': 'No direct job recommendations are available yet.',
    'unknown_evidence': 'Skill evidence is unavailable. No learning gap can be inferred from unknown evidence.',
    'partial_evidence': 'Some recommended jobs have unknown evidence. Courses are based only on evaluable jobs.',
    'observed_evidence': 'Courses are based on Not Evidenced skills and approved ESCO mappings.'
}

def safe_url(value):
    if not isinstance(value, str): return None
    try:
        u = urlsplit(value)
        return value if u.scheme in ('https','http') and u.hostname and not u.username and not u.password and not any(c.isspace() or ord(c)<32 for c in value) else None
    except ValueError:
        return None

def make_learning_view(gap, mode='mock', job_id=None):
    if mode not in ('mock','demo','external','operational'): raise ValueError('Invalid mode')
    context = operational_context(gap, mode)
    # Operational mode displays the frozen course results, not a replay.
    result = gap['frozen_learning'] if mode == 'operational' else recommend_learning(gap)
    labels = {p['conceptUri']:p['esco_skill'] for p in result['priorities']}
    jobs = {(str(r['job_id']),int(r['rank'])):r.get('job_title') or r.get('title') or r.get('title_clean') or f"Job {r['job_id']}" for r in gap['recommendations']}
    job_options = [{'id': jid, 'rank': rank, 'title': title} for (jid,rank),title in jobs.items()]
    chosen = next((j for j in job_options if j['id']==job_id),None) if job_id is not None else None
    if job_id is not None and chosen is None:
        raise KeyError('Job not in current recommendations')
    cards=[]
    for course in result['courses']:
        cid=course['course_id']
        explanations=[e for e in result['skill_explanations'] if e['course_id']==cid]
        links=[dict(t,job_title=jobs[(str(t['job_id']),int(t['rank']))],skill=labels[t['conceptUri']]) for t in result['course_to_job_traceability'] if t['course_id']==cid]
        cards.append(dict(course, safe_url=safe_url(course['course_url']), skills=[dict(e,label=labels[e['conceptUri']],**mapping_evidence(cid,e['conceptUri'])) for e in explanations], links=links))
    total_courses = len(cards)
    selected_uris = None
    state = result['evidence_status']
    if chosen is not None:
        pair = next(p for p in gap['pair_summaries'] if str(p['job_id'])==chosen['id'] and int(p['rank'])==chosen['rank'])
        state = 'observed_evidence' if pair['policy_evidence_status']=='observed_partial' else 'unknown_evidence'
        selected_uris = {d['conceptUri'] for d in gap['skill_details']
                         if str(d['job_id'])==chosen['id'] and int(d['rank'])==chosen['rank']
                         and d['skill_evidence_status']=='not_evidenced' and d['eligible_for_course_priority']}
        # Filter recorded job links, not ranks or the course-generation inputs.
        cards = [c for c in cards if any(str(t['job_id'])==chosen['id'] and int(t['rank'])==chosen['rank'] for t in c['links'])]
    for c in cards:
        relevant_links = [t for t in c['links'] if chosen is None or (str(t['job_id'])==chosen['id'] and int(t['rank'])==chosen['rank'])]
        linked_uris = {t['conceptUri'] for t in relevant_links}
        c['visible_links'] = relevant_links
        c['visible_skills'] = [s for s in c['skills'] if s['conceptUri'] in linked_uris]
    def in_scope(row):
        return selected_uris is None or row['conceptUri'] in selected_uris
    coverage_rows = [dict(r,label=labels[r['conceptUri']]) for r in result['skill_coverage'] if in_scope(r)]
    uncovered = [r for r in coverage_rows if r['evidence_status']=='NoConfirmedCourse']
    unknown_mapping = [r for r in coverage_rows if r['evidence_status']=='UnknownSkillEvidence']
    # Mapping availability is not a promise of course selection under research caps.
    represented = {t['conceptUri'] for c in cards for t in c['visible_links']}
    mapped_not_selected = [r for r in coverage_rows if r['evidence_status']=='ConfirmedCourseAvailable' and r['conceptUri'] not in represented]
    empty = ('No courses can be inferred from unavailable evidence.' if state=='unknown_evidence'
             else 'No direct job recommendations are available.' if state=='no_recommendations'
             else 'Approved mappings exist, but no selected course is linked within this view.' if mapped_not_selected
             else 'No approved course mappings were found for the actionable skills.' if uncovered
             else 'No learning recommendation is supported by the available skill evidence.' if unknown_mapping
             else 'No actionable Not Evidenced skills were found in the evaluable recommendations.')
    return dict(**context,mode=mode,cards=cards,uncovered=uncovered,state=state,note=NOTES[state],empty=empty,
                priority_count=sum(in_scope(r) for r in result['priorities']),job_options=job_options,chosen_job=chosen,
                total_courses=total_courses,mapped_not_selected=mapped_not_selected,unknown_mapping=unknown_mapping)

def make_traceability_view(gap, mode='mock', course_id=None, job_id=None):
    """Filter the original course-to-job links for presentation only."""
    view = make_learning_view(gap, mode) if job_id is None else make_learning_view(gap, mode, job_id)
    options = [{'id': c['course_id'], 'name': c['course_name'],
                'rank': c['course_recommendation_rank']} for c in view['cards']]
    if course_id is not None and course_id not in {o['id'] for o in options}:
        raise KeyError('Course not in current recommendations')
    cards = [c for c in view['cards'] if course_id is None or c['course_id'] == course_id]
    # Keep all distinct course-skill-job relationships, not just one per course.
    rows = [dict(link, course_name=c['course_name'], course_mapping_method=c['mapping_method'],
                 **mapping_evidence(c['course_id'],link['conceptUri']))
            for c in cards for link in (c['links'] if job_id is None else c['visible_links'])]
    return dict(view, cards=cards, options=options, selected=course_id, rows=rows,
                skill_count=len({r['conceptUri'] for r in rows}),
                job_count=len({(str(r['job_id']), int(r['rank'])) for r in rows}))


def create_learning_blueprint(provider, mode='mock'):
    from flask import Blueprint, render_template, request, abort
    bp=Blueprint('salma_learning',__name__,template_folder='templates')
    @bp.get('/learning')
    def learning_page():
        try:
            view = make_learning_view(provider(),mode,request.args.get('job_id') or None)
        except MappingEvidenceError:
            abort(503, description='Approved mapping evidence unavailable; no recommendations displayed')
        except KeyError:
            abort(404, description='Job not in current recommendations')
        return render_template('salma/learning.html',view=view,active_page='learning')
    @bp.get('/learning/traceability')
    def traceability_page():
        try:
            view = make_traceability_view(provider(), mode, request.args.get('course_id') or None,
                                          request.args.get('job_id') or None)
        except MappingEvidenceError:
            abort(503, description='Approved mapping evidence unavailable; no traceability displayed')
        except KeyError:
            abort(404, description='Job or course not in current recommendations')
        return render_template('salma/traceability.html', view=view, active_page='learning')
    return bp
