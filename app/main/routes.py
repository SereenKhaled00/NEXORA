import hmac

from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    render_template_string,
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

    return render_template_string("""
        <h1>Welcome to NEXORA</h1>
        <p>Application is running successfully.</p>

        <form method="POST"
              action="{{ url_for('main.start_new_session') }}">
            <input type="hidden"
                   name="csrf_token"
                   value="{{ csrf_token }}">

            <button type="submit">
                Start New Session
            </button>
        </form>
    """, csrf_token=csrf_token)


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