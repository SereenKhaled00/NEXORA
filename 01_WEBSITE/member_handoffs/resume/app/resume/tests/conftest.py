"""Test setup for the Resume module.

The app under test is a bare Flask app with the Resume blueprint and a minimal base.html (so the tests do not depend
on Sereen's layout). Data: NEXORA_RESUME_DATA_DIR must point to the folder containing 02_FINAL_DATA/ and processed/.
Writes the Test Report (Test Case / Expected Result / Actual Result / Status) to app/resume/tests/TEST_REPORT.csv.
"""
import csv
import io
import os
import sys
from datetime import datetime
from pathlib import Path

import pytest
from flask import Flask
from jinja2 import ChoiceLoader, DictLoader

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

BASE = ("<!doctype html><html><head><title>{% block title %}{% endblock %}</title>{% block head %}{% endblock %}</head>"
        "<body>{% block content %}{% endblock %}{% block scripts %}{% endblock %}</body></html>")


@pytest.fixture(scope="session")
def app():
    from app.resume import init_resume, resume_bp
    data = os.environ.get("NEXORA_RESUME_DATA_DIR")
    if not data:
        pytest.exit("Set NEXORA_RESUME_DATA_DIR to the folder that contains 02_FINAL_DATA/ and processed/", 2)
    a = Flask("resume_tests")
    a.config.update(SECRET_KEY="test-only", TESTING=True, RESUME_DATA_DIR=data)
    a.jinja_loader = ChoiceLoader([DictLoader({"base.html": BASE}), a.jinja_loader])
    init_resume(a)
    a.register_blueprint(resume_bp)
    return a


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def snapshot():
    import pandas as pd
    d = Path(os.environ["NEXORA_RESUME_DATA_DIR"]) / "processed"
    return {n: pd.read_csv(d / f"{n}.csv", dtype=str, keep_default_na=False)
            for n in ("resume_profiles", "resume_jobs", "resume_esco_skills")}


# ---------------------------------------------------------------- PDF fixtures (synthetic, no personal data)
def make_pdf(lines=None, image_only=False, encrypt=False):
    import pymupdf
    doc = pymupdf.open()
    page = doc.new_page()
    if image_only:  # a "scanned" page: a picture, no text layer
        pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 400, 200), False)
        pix.clear_with(200)
        page.insert_image(page.rect, pixmap=pix)
    else:
        y = 72
        for ln in lines or []:
            page.insert_text((72, y), ln, fontsize=11)
            y += 16
    if encrypt:
        return doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="owner", user_pw="user")
    return doc.tobytes()


SAMPLE_CV = ["Summary", "Data analyst with experience in reporting, SQL and dashboard design for operations teams.",
             "Skills", "SQL", "Python", "Data Analysis", "Project Management", "Communication",
             "Education", "Bachelor of Science in Computer Science"]
NO_SUMMARY_CV = ["Skills", "Accounting", "Payroll", "Microsoft Excel", "Education", "Bachelor of Commerce"]
NO_SKILLS_CV = ["Summary", "Motivated person looking for a new opportunity in a friendly team environment.",
                "Education", "High School Diploma"]


def upload(client, data, name="resume.pdf"):
    return client.post("/resume/upload", data={"resume_file": (io.BytesIO(data), name)},
                       content_type="multipart/form-data")


# ---------------------------------------------------------------- Test Report
_rows = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" or (rep.when == "setup" and rep.outcome != "passed"):
        doc = (item.function.__doc__ or "").strip()
        case, _, expected = doc.partition("Expected:")
        actual = "As expected" if rep.passed else (str(rep.longrepr).strip().splitlines()[-1][:300] if rep.longrepr else rep.outcome)
        _rows.append({"Test Case": case.strip() or item.name, "Expected Result": expected.strip(),
                      "Actual Result": actual, "Status": "PASS" if rep.passed else "FAIL", "test_id": item.nodeid})


def pytest_sessionfinish(session, exitstatus):
    if not _rows:
        return
    out = Path(__file__).parent / "TEST_REPORT.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(_rows[0]))
        w.writeheader()
        w.writerows(_rows)
    with open(Path(__file__).parent / "TEST_RUN_INFO.txt", "w", encoding="utf-8") as f:
        f.write(f"run: {datetime.now().isoformat(timespec='seconds')}\npython: {sys.version.split()[0]}\n"
                f"passed: {sum(r['Status'] == 'PASS' for r in _rows)} / {len(_rows)}\n")
