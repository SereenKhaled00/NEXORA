"""Routes of the Resume module: /resume/upload and /resume/profile (+ the actions behind their buttons)."""
from flask import (current_app, flash, jsonify, redirect, render_template, request, session, url_for)

from . import resume_bp
from . import services as svc
from .parser_adapter import EngineUnavailable

SESSION_KEYS = ("resume_id", "input_mode", "data_snapshot", "profile_revision")


def _engine_error():
    return current_app.extensions.get("resume_engine_error", "Resume module not initialised (init_resume).")


def _store():
    return current_app.extensions["resume_store"]


def _set_session(profile):
    session["resume_id"] = profile["resume_id"]
    session["input_mode"] = profile["input_mode"]
    session["data_snapshot"] = profile["data_snapshot"].get("label") or profile["data_snapshot"].get("engine_version")
    session["profile_revision"] = profile["profile_revision"]


def current_profile():
    """The profile of this session, or None. Results of one session are never shown to another."""
    rid, mode = session.get("resume_id"), session.get("input_mode")
    if not rid:
        return None
    if mode == "demo":
        profile, _ = svc.demo_profile(rid, current_app.config)
        return profile
    if mode == "external":
        return _store().get(rid)
    return None


def _render_upload(error_code=None, status=200):
    demos = svc.demo_catalog(current_app.config)
    return render_template("resume/upload.html", demos=demos, error=svc.UPLOAD_ERRORS.get(error_code),
                           error_code=error_code, max_mb=svc.MAX_UPLOAD_BYTES // (1024 * 1024),
                           engine_error=_engine_error()), status


@resume_bp.get("/upload")
def upload():
    return _render_upload()


@resume_bp.post("/upload")
def upload_post():
    if _engine_error():
        return _render_upload("engine_unavailable", 503)
    f = request.files.get("resume_file")
    filename = f.filename if f else ""
    data = f.read(svc.MAX_UPLOAD_BYTES + 1) if f and filename else b""
    try:
        profile, err = svc.external_profile(filename, data)
    except EngineUnavailable:
        profile, err = None, "engine_unavailable"
    if err:
        return _render_upload(err, 400)
    _clear_current()
    _store().put(profile)
    _set_session(profile)
    return redirect(url_for("resume.profile"))


@resume_bp.post("/demo")
def demo_select():
    if _engine_error():
        return _render_upload("engine_unavailable", 503)
    try:
        profile, err = svc.demo_profile(request.form.get("demo_id", ""), current_app.config)
    except EngineUnavailable:
        profile, err = None, "engine_unavailable"
    if err:
        return _render_upload(err, 400)
    _clear_current()
    _set_session(profile)
    return redirect(url_for("resume.profile"))


@resume_bp.get("/profile")
def profile():
    p = current_profile()
    if p is None:
        flash("Please upload a resume or choose a demo resume first.", "info")
        return redirect(url_for("resume.upload"))
    jobs_url = _jobs_url()
    title_input = (_title_enabled() and p["input_mode"] == "external"
                   and not p["extracted_professional_title"])
    blockers = svc.job_blockers(p)
    return render_template("resume/profile.html", p=p, NA=svc.NOT_AVAILABLE, can_request_jobs=not blockers,
                           job_notes=[svc.JOB_BLOCKERS[b] for b in blockers],
                           jobs_connected=jobs_url is not None, title_input=title_input,
                           title_max=svc.TITLE_MAX_LEN,
                           education_display=svc.education_display(p.get("education_text")))


def _title_enabled():
    return bool(current_app.config.get("RESUME_USER_TITLE_ENABLED", svc.USER_TITLE_DEFAULT))


@resume_bp.post("/title")
def confirm_title():
    """Option B (adopted): the user confirms their current or most recent professional title for an uploaded
    resume whose title could not be extracted. Validated on the server; can be disabled with RESUME_USER_TITLE_ENABLED=False."""
    p = current_profile()
    if p is None:
        return redirect(url_for("resume.upload"))
    err = svc.set_user_title(p, request.form.get("professional_title", ""), _title_enabled())
    if err:
        flash(svc.TITLE_ERRORS[err], "error")
        return redirect(url_for("resume.profile")), 302
    session["profile_revision"] = p["profile_revision"]
    flash("Professional title saved. It is marked as provided by you.", "info")
    return redirect(url_for("resume.profile"))


@resume_bp.post("/reset")
def reset():
    """Upload Another Resume: forget the current resume (external profile deleted from the server store)."""
    _clear_current()
    return redirect(url_for("resume.upload"))


@resume_bp.post("/find-jobs")
def find_jobs():
    p = current_profile()
    if p is None:
        return redirect(url_for("resume.upload"))
    blockers = svc.job_blockers(p)
    if blockers:
        for b in blockers:
            flash(svc.WARNINGS["no_title"][1] if b == "no_title" else svc.JOB_BLOCKERS[b], "warning")
        return redirect(url_for("resume.profile"))
    url = _jobs_url()
    if url is None:
        flash("The Job Matching module is not connected to this build yet. Your profile is ready for it.", "info")
        return redirect(url_for("resume.profile"))
    return redirect(url)


@resume_bp.get("/api/profile")
def api_profile():
    """Candidate Profile contract of the current session, for the Job Matching and Skills modules."""
    p = current_profile()
    if p is None:
        return jsonify({"error": "no_resume_in_session"}), 404
    return jsonify(svc.contract_view(p))


def _clear_current():
    if session.get("input_mode") == "external" and session.get("resume_id"):
        _store().delete(session["resume_id"])
    for k in SESSION_KEYS:
        session.pop(k, None)


def _jobs_url():
    """Layan's /jobs page, if her blueprint is registered in this app."""
    for rule in current_app.url_map.iter_rules():
        if rule.rule == "/jobs" and "GET" in rule.methods:
            return url_for(rule.endpoint)
    return None
