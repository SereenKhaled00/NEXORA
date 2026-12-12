from flask import Blueprint

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/jobs")
def recommendations():
    return "Job Recommendations - Development Placeholder"


@jobs_bp.route("/careers")
def careers():
    return "Career Exploration - Development Placeholder"