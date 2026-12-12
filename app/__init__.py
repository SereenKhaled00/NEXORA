from flask import Flask


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    from app.main.routes import main_bp
    from app.resume.routes import resume_bp
    from app.jobs.routes import jobs_bp
    from app.skills_learning.routes import skills_learning_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(skills_learning_bp)

    return app
