"""TEMPORARY development harness: NOT part of the delivery.

It exists only to run and test the Resume module until Sereen's Starter Project (application factory, base.html,
sidebar, design system, session management) is ready. When it arrives, the module in app/resume is registered in
her app and this folder is deleted. It deliberately uses the agreed identity only (no separate design).

usage:  python dev_harness/run_dev.py --data <folder containing 02_FINAL_DATA and processed/> [--port 5050]
"""
import argparse
import os
import secrets
import sys
from pathlib import Path

from flask import Flask, redirect, url_for

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def create_dev_app(data_dir=None, snapshot_dir=None):
    from app.resume import init_resume, resume_bp
    app = Flask(__name__, template_folder=str(Path(__file__).parent / "templates"))
    app.config.update(SECRET_KEY=secrets.token_hex(16), MAX_CONTENT_LENGTH=11 * 1024 * 1024,
                      RESUME_DATA_DIR=data_dir or os.environ.get("NEXORA_RESUME_DATA_DIR"),
                      RESUME_SNAPSHOT_DIR=snapshot_dir,
                      RESUME_USER_TITLE_ENABLED=True)  # option B (adopted; also the module default)
    init_resume(app)
    app.register_blueprint(resume_bp)

    @app.get("/")
    def home():
        return redirect(url_for("resume.upload"))

    @app.errorhandler(413)
    def too_large(_e):
        from app.resume.routes import _render_upload
        return _render_upload("too_large", 413)

    return app


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=False)
    ap.add_argument("--port", type=int, default=5050)
    a = ap.parse_args()
    create_dev_app(a.data).run(host="127.0.0.1", port=a.port, debug=False)
