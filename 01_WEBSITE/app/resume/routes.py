"""Shared-session resume endpoints. Only services and the engine process candidates."""
import hmac

from flask import abort, current_app, flash, jsonify, redirect, render_template, request, url_for
from app.main.routes import generate_csrf_token
from app.shared.session_manager import ensure_session, get_session_context, reset_session
from app.shared.workspace_manager import active_workspace
from app.shared.workspace_store import WorkspaceError
from app.shared.workflow import WorkflowStateError
from . import resume_bp, services as svc


def _go(endpoint):
    return redirect(url_for('resume.' + endpoint), code=303)


@resume_bp.before_request
def protect_actions():
    if request.method != 'POST':
        return
    request.max_content_length = svc.MAX_UPLOAD_BYTES + 128 * 1024
    request.max_form_parts = 8
    ctx = get_session_context()
    if not ctx:
        abort(403)
    token = request.form.get('csrf_token','')
    if not token.isascii() or not hmac.compare_digest(token,generate_csrf_token(ctx['session_id'])):
        abort(403)


def _verification():
    return current_app.extensions['resume_verification']


def _render_upload(error=None, status=200):
    ensure_session()
    return render_template('resume/upload.html', demos=svc.demo_catalog(current_app.config),
        error_code=error, error=svc.UPLOAD_ERRORS.get(error), max_mb=svc.MAX_UPLOAD_BYTES//(1024*1024),
        engine_error=None if _verification() else 'Check the local data configuration.'), status


@resume_bp.get('/upload')
def upload():
    return _render_upload()


def _accept(profile, error):
    if error:
        return _render_upload(error,400)
    verified = _verification()
    ctx = get_session_context()
    if not ctx:
        abort(409)
    if ctx['processing_status'] != 'idle':
        ctx = reset_session()
    try:
        current_app.extensions['workspace_store'].start(
            ctx['session_id'], profile, approved_snapshot=verified['data_snapshot'],
            verified_manifest=verified,
            outcome='completed' if profile['extraction_status']=='complete' else 'partial')
    except (WorkspaceError, WorkflowStateError):
        abort(409)
    return _go('profile')


@resume_bp.post('/upload')
def upload_post():
    if not _verification():
        return _render_upload('engine_unavailable',503)
    f = request.files.get('resume_file')
    name = f.filename if f else ''
    data = f.read(svc.MAX_UPLOAD_BYTES+1) if name else b''
    return _accept(*svc.external_profile(name,data))


@resume_bp.post('/demo')
def demo_select():
    if not _verification():
        return _render_upload('engine_unavailable',503)
    return _accept(*svc.demo_profile(request.form.get('demo_id',''),current_app.config))


def _read():
    store,sid = active_workspace()
    binding,p = store.read(sid)
    if not _verification() or binding.data_snapshot != _verification()['data_snapshot']:
        raise WorkspaceError('snapshot_unavailable')
    return binding,p


def _enabled():
    return current_app.config.get('RESUME_USER_TITLE_ENABLED',svc.USER_TITLE_DEFAULT) is True


@resume_bp.get('/profile')
def profile():
    try:
        _,p = _read()
    except WorkspaceError:
        return _go('upload')
    blockers = svc.job_blockers(p)
    return render_template('resume/profile.html',p=p,NA=svc.NOT_AVAILABLE,can_request_jobs=not blockers,
        job_notes=[svc.JOB_BLOCKERS[b] for b in blockers], jobs_connected=True,
        title_input=_enabled() and p['input_mode']=='external' and not p['extracted_professional_title'],
        title_max=svc.TITLE_MAX_LEN,education_display=svc.education_display(p.get('education_text')))


@resume_bp.post('/title')
def confirm_title():
    try:
        binding,p = _read()
        if request.form.get('revision') != str(binding.profile_revision):
            abort(409)
        if not _enabled() or binding.input_mode!='external' or p['extracted_professional_title']:
            abort(403)
        raw=request.form.get('professional_title','')
        _,error=svc.validate_title(raw)
        if error:
            flash(svc.TITLE_ERRORS[error],'error')
            return _go('profile')
        store,sid=active_workspace()
        store.edit_title(sid,binding,raw,set_user_title=svc.set_user_title,enabled=_enabled())
    except WorkspaceError:
        abort(409)
    flash('Professional title saved as provided by you.','info')
    return _go('profile')


@resume_bp.get('/api/profile')
def api_profile():
    try:
        _,p=_read()
    except WorkspaceError:
        return jsonify(error='no_resume_in_session'),404
    return jsonify(svc.contract_view(p))


@resume_bp.post('/reset')
def reset():
    reset_session()
    return _go('upload')


@resume_bp.post('/find-jobs')
def find_jobs():
    from app.jobs.routes import run_matching
    from app.shared.recommendation_adapter import RecommendationBlocked
    try:
        binding, p = _read()
    except WorkspaceError:
        return _go("upload")
    if "revision" not in request.form:
        flash("Please review your current profile and select Find Job Matches again.", "warning")
        return _go("profile")
    if request.form.get("revision") != str(binding.profile_revision):
        abort(409)
    blockers = svc.job_blockers(p)
    if blockers:
        for reason in blockers:
            flash(svc.JOB_BLOCKERS[reason], "warning")
        return _go("profile")
    try:
        run_matching(binding, p, _verification())
    except RecommendationBlocked:
        flash("Check the title and skills in your profile before matching.", "warning")
        return _go("profile")
    except WorkspaceError:
        abort(409)
    except (OSError, ImportError, ValueError, RuntimeError) as exc:
        current_app.logger.error("Job matching unavailable (%s)", type(exc).__name__)
        abort(503)
    return redirect(url_for("jobs.recommendations"), code=303)


@resume_bp.context_processor
def workspace_result_state():
    """Unlock result links only for the active, published revision."""
    available = False
    try:
        store, sid = active_workspace()
        binding, _ = store.read(sid)
        verified = _verification()
        if verified and verified.get("passed") and binding.data_snapshot == verified["data_snapshot"]:
            available = "bundle" in store.results(sid, binding)
    except WorkspaceError:
        pass
    return {"workspace_has_matches": available}
