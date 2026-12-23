from pathlib import Path

from flask import Flask, redirect, request, url_for

from app.config import Config
from app.shared.session_store import SessionStore
from app.shared.session_manager import get_session_context
from app.shared.navigation import build_workspace_navigation
from app.shared.security import apply_security_headers
from app.shared.error_handlers import register_error_handlers


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("NEXORA_SECRET_KEY is not configured")

    database_path = (
        Path(app.instance_path)
        / app.config["SESSION_DATABASE_NAME"]
    )

    app.extensions["session_store"] = SessionStore(
        database_path,
        ttl_seconds=app.config["SESSION_TTL_SECONDS"]
    )

    from app.shared.workspace_store import WorkspaceStore
    app.extensions["workspace_store"] = WorkspaceStore(
        app.extensions["session_store"],
        retention=app.config.get("RESUME_RETENTION_SECONDS", 3600)
    )

    from app.main.routes import main_bp, generate_csrf_token
    from app.resume import resume_bp, init_resume
    init_resume(app)
    from app.jobs.routes import jobs_bp
    from app.skills_learning.routes import skills_learning_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(skills_learning_bp)

    app.after_request(apply_security_headers)

    register_error_handlers(app)

    @app.before_request
    def protect_result_pages():
        protected = (
            request.endpoint == "resume.profile"
            or request.blueprint in {
                "jobs",
                "skills_learning"
            }
        )

        if not protected:
            return None

        context = get_session_context()

        if (
            context is None
            or not context["resume_id"]
            or context["input_mode"] not in {"demo", "external"}
        ):
            return redirect(
                url_for("resume.upload"),
                code=303
            )

        return None

    @app.context_processor
    def inject_workspace_context():
        context = get_session_context()

        navigation = build_workspace_navigation(
            context=context,
            active_endpoint=request.endpoint
        )

        csrf_token = None
        reset_url = None

        if context is not None:
            csrf_token = generate_csrf_token(
                context["session_id"]
            )

            reset_url = url_for(
                "main.start_new_session"
            )

        return {
            "workspace_navigation": navigation,
            "csrf_token": csrf_token,
            "reset_url": reset_url
        }

    return app