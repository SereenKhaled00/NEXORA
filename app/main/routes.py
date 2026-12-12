from flask import Blueprint

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    return "<h1>Welcome to NEXORA</h1><p>Application is running successfully.</p>"


@main_bp.route("/health")
def health():
    return {
        "application": "NEXORA",
        "status": "ok"
    }
