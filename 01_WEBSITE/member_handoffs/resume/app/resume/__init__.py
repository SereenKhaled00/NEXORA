"""Resume Processing & Candidate Profile module (Maymona). Flask Blueprint mounted at /resume.

Register in Sereen's application factory:
    from app.resume import resume_bp, init_resume
    init_resume(app)                 # reads RESUME_DATA_DIR / RESUME_SNAPSHOT_DIR from app.config
    app.register_blueprint(resume_bp)
"""
from flask import Blueprint

resume_bp = Blueprint("resume", __name__, url_prefix="/resume", template_folder="templates",
                      static_folder="static", static_url_path="/static")


def init_resume(app):
    """Connect the engine to its data. Missing data does not crash the app: the pages show a clear error."""
    from . import parser_adapter
    from .services import ProfileStore
    app.extensions["resume_store"] = ProfileStore(ttl=app.config.get("RESUME_RETENTION_SECONDS", 3600))
    try:
        parser_adapter.init_engine(app.config.get("RESUME_DATA_DIR"), app.config.get("RESUME_SNAPSHOT_DIR"))
        app.extensions["resume_engine_error"] = None
    except parser_adapter.EngineUnavailable as exc:
        app.extensions["resume_engine_error"] = str(exc)


from . import routes  # noqa: E402,F401  (registers the views on resume_bp)
