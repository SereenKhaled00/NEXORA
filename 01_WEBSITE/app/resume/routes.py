from flask import Blueprint

resume_bp = Blueprint("resume", __name__)


@resume_bp.route("/resume/upload")
def upload():
    return "Resume Upload - Development Placeholder"


@resume_bp.route("/resume/profile")
def profile():
    return "Candidate Profile - Development Placeholder"