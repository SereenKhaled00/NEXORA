"""Session-scoped skills and learning. Only immutable reference data is shared."""
from functools import lru_cache
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
from threading import RLock

from flask import Blueprint, abort, current_app, redirect, render_template, request, url_for
from app.shared.workspace_manager import active_workspace
from app.shared.workspace_store import WorkspaceError
from app.shared.recommendation_adapter import RecommendationBlocked
from app.shared.skills_adapter import external_payload

skills_learning_bp = Blueprint("skills_learning", __name__)
_MANIFEST = "a30477aaa1ffa1f87f1a78e0bd4fd5047786d5804963afadd552945f4f4bf088"
_lock = RLock()


def _sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@lru_cache(maxsize=1)
def _resources():
    default = Path.home() / "NEXORA_INTEGRATION_LAB" / "SALMA_2ddb45d3"
    root = Path(os.environ.get("NEXORA_SALMA_ROOT") or default).resolve()
    manifest = root / "Integration_Handoff/STAGED_SOURCE_SHA256.json"
    if _sha(manifest) != _MANIFEST:
        raise ValueError("Invalid component manifest")
    files = json.loads(manifest.read_text(encoding="utf-8"))
    source = root / "Source_Code"
    for name, digest in files.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or _sha(path) != digest:
            raise ValueError("Component integrity error")
    for pkg in ("salma_services", "salma_web"):
        for path in (source / pkg).rglob("*.py"):
            if path.relative_to(root).as_posix() not in files:
                raise ValueError("Unexpected module")
        if pkg in sys.modules and Path(sys.modules[pkg].__file__).resolve() != source / pkg / "__init__.py":
            raise ValueError("Unexpected component origin")
    if str(source) not in sys.path:
        sys.path.append(str(source))
    for pkg in ("salma_services", "salma_web"):
        if Path(importlib.util.find_spec(pkg).origin).resolve() != source / pkg / "__init__.py":
            raise ValueError("Component path mismatch")
    from salma_web import skills, learning, runtime_modes, operational_provider
    jobs = root / "Runtime_Data/job_esco_skill_profiles.csv"
    if _sha(jobs) != runtime_modes.JOB_SHA256:
        raise ValueError("Unverified job profiles")
    return skills, learning, runtime_modes, operational_provider, jobs


@lru_cache(maxsize=1)
def _snapshot(provider):
    return provider.OperationalProvider()


def _gap(sid, binding, profile, context, verified, bundle):
    skills, learning, runtime, provider, job_file = _resources()
    jobs = bundle["jobs"]
    mode = binding.input_mode
    rows = jobs["direct_recommendations"]
    if (jobs["resume_id"] != binding.resume_id or jobs["mode"] != mode
            or not isinstance(rows, list) or len(rows) > 5):
        abort(409)
    if mode == "demo":
        gap = _snapshot(provider).get_candidate(binding.resume_id)
        saved = gap["recommendations"]
        if len(saved) != len(rows):
            abort(409)
        for actual, frozen in zip(rows, saved):
            if (actual["resume_id"] != binding.resume_id or actual["job_id"] != frozen["job_id"]
                    or str(actual["rank"]) != str(frozen["rank"])
                    or not math.isclose(float(actual["recommendation_score"]),
                                        float(frozen["recommendation_score"]), rel_tol=0, abs_tol=1e-12)):
                abort(409)
        gap["recommendations"] = [dict(f, recommendation_score=a["recommendation_score"])
                                  for f, a in zip(saved, rows)]
        return gap, "operational"
    if mode != "external":
        abort(409)
    from app.resume.services import validate_title
    # store.results(sid, binding) has already checked the persisted result revision.
    bound = {key: getattr(binding, key) for key in (
        "session_id", "resume_id", "input_mode", "profile_revision", "data_snapshot")}
    payload = external_payload(
        profile, context, bundle, result_binding=bound, owner_session_id=sid,
        current_revision=binding.profile_revision, approved_snapshot=verified["data_snapshot"],
        verified_manifest=verified, processing_succeeded=context["processing_status"] in ("completed", "partial"),
        validate_title=validate_title)
    state = profile["skills_status"]
    if state in ("no_accepted_esco", "none_extracted"):
        if payload["accepted_uris"]:
            abort(409)
        payload["accepted_uris"] = None
    elif state != "extracted" or not payload["accepted_uris"]:
        abort(409)
    profiles = runtime.load_job_profiles(job_file, [row["job_id"] for row in rows])
    gap = runtime.external_gap(payload, profiles)
    if gap["recommendations"] != rows:
        abort(409)
    gap.update(skills_status=state, extraction_status=profile["extraction_status"],
               data_snapshot=binding.data_snapshot)
    return gap, mode


def _page(page):
    allowed = {"job_id"}
    if page == "skills":
        allowed.update(("status", "tab"))
    if page == "traceability":
        allowed.add("course_id")
    if any(key not in allowed or len(request.args.getlist(key)) != 1 for key in request.args):
        abort(400)
    try:
        store, sid = active_workspace()
        binding, profile = store.read(sid)
        bundle = store.results(sid, binding).get("bundle")
        if bundle is None:
            return redirect(url_for("resume.profile"), code=303)
        verified = current_app.extensions.get("resume_verification")
        context = current_app.extensions["session_store"].get(sid)
        if (not context or not verified or verified.get("passed") is not True
                or binding.data_snapshot != verified["data_snapshot"]
                or binding.session_id != sid or binding.resume_id != context["resume_id"]
                or binding.input_mode != context["input_mode"]
                or binding.profile_revision != profile["profile_revision"]):
            abort(409)
        job = request.args.get("job_id")
        if job is not None and job not in {r["job_id"] for r in bundle["jobs"]["direct_recommendations"]}:
            abort(404)
        with _lock:
            gap, mode = _gap(sid, binding, profile, context, verified, bundle)
        skills, learning, *_ = _resources()
        if page == "skills":
            status = request.args.get("status", "all")
            tab = request.args.get("tab", "details")
            if status not in ("all", *skills.STATUS) or tab not in skills.TABS:
                abort(400)
            view = skills.make_view(gap, job, status, tab, mode)
        elif page == "learning":
            view = learning.make_learning_view(gap, mode, job)
        else:
            try:
                view = learning.make_traceability_view(gap, mode, request.args.get("course_id"), job)
            except KeyError:
                abort(404)
        if "bundle" not in store.results(sid, binding):
            abort(409)
        return render_template("salma/" + page + ".html", view=view, page=page,
                               evidence_state=gap.get("skills_status"))
    except WorkspaceError:
        return redirect(url_for("resume.upload"), code=303)
    except RecommendationBlocked:
        abort(409)
    except (ImportError, OSError, ValueError, TypeError, RuntimeError, KeyError) as error:
        current_app.logger.error("Skills page unavailable (%s)", type(error).__name__)
        abort(503)


@skills_learning_bp.after_request
def private_results(response):
    response.headers["Cache-Control"] = "private, no-store"
    return response


@skills_learning_bp.get("/skills")
def skill_gaps():
    return _page("skills")


@skills_learning_bp.get("/learning")
def learning():
    return _page("learning")


@skills_learning_bp.get("/learning/traceability")
def traceability():
    return _page("traceability")
