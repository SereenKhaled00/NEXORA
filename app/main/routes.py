import hmac

from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    url_for
)

from app.shared.session_manager import (
    ensure_session,
    get_session_context,
    reset_session
)


main_bp = Blueprint("main", __name__)


def generate_csrf_token(session_id):
    key = current_app.secret_key

    if isinstance(key, str):
        key = key.encode("utf-8")

    message = f"session-reset:{session_id}".encode("utf-8")

    return hmac.new(key, message, "sha256").hexdigest()


@main_bp.route("/")
def home():
    context = ensure_session()

    csrf_token = generate_csrf_token(
        context["session_id"]
    )

    return render_template(
        "home.html",
        csrf_token=csrf_token,
        reset_url=url_for("main.start_new_session")
    )


@main_bp.route("/session/reset", methods=["POST"])
def start_new_session():
    context = get_session_context()

    if context is None:
        abort(403)

    submitted_token = request.form.get("csrf_token", "")

    expected_token = generate_csrf_token(
        context["session_id"]
    )

    if not submitted_token.isascii():
        abort(403)

    if not hmac.compare_digest(
        submitted_token,
        expected_token
    ):
        abort(403)

    reset_session()

    return redirect(url_for("main.home"), code=303)


@main_bp.route("/health")
def health():
    return {
        "application": "NEXORA",
        "status": "ok"
    }


@main_bp.route("/dev/dashboard")
def dashboard_preview():

    if not current_app.config.get(
        "ENABLE_DASHBOARD_PREVIEW", False
    ):
        abort(404)

    ensure_session()

    return render_template(
        "dashboard_preview.html",
        workspace_title="Workspace Preview",
        workspace_description=(
            "Explore the shared NEXORA workspace layout."
        )
    )