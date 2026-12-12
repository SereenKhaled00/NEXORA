from flask import Blueprint

skills_learning_bp = Blueprint("skills_learning", __name__)


@skills_learning_bp.route("/skills")
def skill_gaps():
    return "Skill-Gap Analysis - Development Placeholder"


@skills_learning_bp.route("/learning")
def learning():
    return "Learning Recommendations - Development Placeholder"