"""Tests required by the website task split (Maymona, section 8) plus the error cases of section 3.
Each docstring = "<test case> Expected: <expected result>" (used for TEST_REPORT.csv)."""
import json

import pytest

from app.resume import services as svc
from .conftest import NO_SKILLS_CV, NO_SUMMARY_CV, SAMPLE_CV, make_pdf, upload


def api(client):
    return client.get("/resume/api/profile").get_json()


def choose_demo(client, rid):
    return client.post("/resume/demo", data={"demo_id": rid})


# ---------------------------------------------------------------- Demo mode
@pytest.mark.parametrize("rid", [r[0] for r in svc.DEFAULT_DEMO_RESUMES])
def test_demo_matches_snapshot(client, snapshot, rid):
    """Choose each Demo Resume and compare the shown data with the approved v1.2 snapshot. Expected: same resume_id, latest title, summary presence, education level, job count, ESCO URIs and experience years as the snapshot; no re-extraction."""
    assert choose_demo(client, rid).status_code == 302
    p = api(client)
    s = snapshot["resume_profiles"].set_index("ID").loc[rid]
    assert p["resume_id"] == rid and p["input_mode"] == "demo"
    assert (p["latest_title"] or "") == s.latest_title
    assert bool(p["summary"]) == (s.has_summary == "True")
    assert (p["education_level"] or "unknown") == s.education_level
    assert len(p["employment_history"]) == int(s.n_jobs_total)
    esco = snapshot["resume_esco_skills"]
    assert sorted(p["accepted_esco_uris"]) == sorted(esco[esco.ID == rid].conceptUri)
    years = float(s.total_experience_years) if s.total_experience_years else None
    assert (p["experience_duration"] or {}).get("total_years") == years
    assert p["data_snapshot"]["label"] == "v1.2"


def test_demo_page_renders_sections(client):
    """Open the Candidate Profile page for a demo resume. Expected: sections A–G and the three buttons are shown, with the Demo Mode indicator."""
    choose_demo(client, "12780508")
    html = client.get("/resume/profile").get_data(as_text=True)
    for text in ("Profile Overview", "Professional Summary", "Work Experience", "Education", "Extracted Skills",
                 "Normalized Skills (ESCO)", "Extraction Warnings", "Upload Another Resume", "View Skill Details",
                 "Find Job Matches", "Demo Mode"):
        assert text in html


# ---------------------------------------------------------------- External PDF mode
def test_external_valid_pdf(client):
    """Upload a valid text PDF (synthetic resume). Expected: a new ext_ resume_id, summary, skills, ESCO skills and education extracted; employment history empty with a warning; nothing invented."""
    r = upload(client, make_pdf(SAMPLE_CV))
    assert r.status_code == 302
    p = api(client)
    assert p["input_mode"] == "external" and p["resume_id"].startswith("ext_")
    assert p["summary"] and "SQL" in p["summary"]
    assert {"sql", "python", "project management"} <= set(p["extracted_skills"])
    assert "project management" in {s["esco_preferred_label"] for s in p["esco_skills"]}
    assert p["education_level"] == "bachelor"
    assert p["employment_history"] == [] and p["experience_duration"] is None
    assert "no_jobs_external" in {w["code"] for w in p["warnings"]}


@pytest.mark.parametrize("case,data,name,code", [
    ("not a PDF (.docx)", b"PK\x03\x04 fake word file", "resume.docx", "not_pdf"),
    ("text file renamed to .pdf", b"hello, this is not a pdf", "resume.pdf", "not_pdf"),
    ("empty file", b"", "resume.pdf", "empty"),
    ("larger than 10 MB", b"%PDF-1.4\n" + b"0" * (10 * 1024 * 1024 + 10), "big.pdf", "too_large"),
    ("damaged PDF", b"%PDF-1.4\n%garbage without structure", "broken.pdf", "corrupt"),
], ids=["not_pdf_docx", "renamed_text", "empty", "too_large", "damaged"])
def test_invalid_files(client, case, data, name, code):
    """Upload an invalid file (not PDF, renamed text, empty, too large, damaged). Expected: HTTP 400, the page stays up and shows the matching clear error message; no profile is created."""
    r = upload(client, data, name)
    assert r.status_code == 400, case
    html = r.get_data(as_text=True)
    assert svc.UPLOAD_ERRORS[code].split(".")[0] in html.replace("&#39;", "'")
    assert client.get("/resume/api/profile").status_code == 404


def test_no_file_chosen(client):
    """Press Analyze Resume without choosing a file. Expected: HTTP 400 with 'Please choose a PDF file first.'"""
    r = client.post("/resume/upload", data={}, content_type="multipart/form-data")
    assert r.status_code == 400 and "Please choose a PDF file first" in r.get_data(as_text=True)


def test_encrypted_pdf(client):
    """Upload a password-protected PDF. Expected: HTTP 400 with the encrypted-file message."""
    r = upload(client, make_pdf(SAMPLE_CV, encrypt=True))
    assert r.status_code == 400 and "password-protected" in r.get_data(as_text=True)


def test_scanned_pdf(client):
    """Upload a scanned (image-only) PDF without a text layer. Expected: HTTP 400 explaining that no text could be read and OCR is not supported."""
    r = upload(client, make_pdf(image_only=True))
    assert r.status_code == 400 and "scanned image" in r.get_data(as_text=True)


# ---------------------------------------------------------------- missing fields
def test_no_summary_demo_and_external(client):
    """Resume without a Summary (demo 21916744 and an external PDF). Expected: summary is None, 'Not available' is shown, a no_summary warning is given and no summary is generated."""
    choose_demo(client, "21916744")
    p = api(client)
    assert p["summary"] is None and "no_summary" in {w["code"] for w in p["warnings"]}
    assert "Not available" in client.get("/resume/profile").get_data(as_text=True)
    upload(client, make_pdf(NO_SUMMARY_CV))
    assert api(client)["summary"] is None


def test_no_professional_title_blocks_job_matching(client):
    """Resume without a valid professional title (external PDF). Expected: professional_title None, no_title warning, and Find Job Matches shows a warning instead of producing recommendations."""
    upload(client, make_pdf(SAMPLE_CV))
    p = api(client)
    assert p["professional_title"] is None and "no_title" in {w["code"] for w in p["warnings"]}
    r = client.post("/resume/find-jobs", follow_redirects=True)
    assert "No professional title could be identified" in r.get_data(as_text=True)


def test_no_extractable_skills(client):
    """Resume without extractable skills (external PDF) and a demo resume without accepted ESCO skills (25953797). Expected: empty skill lists with warnings; the demo profile is marked not eligible for skill-based matching."""
    upload(client, make_pdf(NO_SKILLS_CV))
    p = api(client)
    assert p["esco_skills"] == [] and {"no_skills", "no_esco"} & {w["code"] for w in p["warnings"]}
    choose_demo(client, "25953797")
    p = api(client)
    assert p["accepted_esco_uris"] == [] and p["usable_for_matching"] is False
    assert p["extraction_status"] == "limited"


# ---------------------------------------------------------------- work experience and the date fix
def test_multiple_jobs(client):
    """Resume with many jobs (demo 36574147). Expected: all 11 jobs listed in source order with titles and dates."""
    choose_demo(client, "36574147")
    h = api(client)["employment_history"]
    assert len(h) == 11 and [j["order"] for j in h] == list(range(1, 12))
    assert all(j["start_date"] for j in h)


def test_incomplete_and_unusual_dates(client):
    """Resumes with missing or unusual dates: recovered end date (31111279) and reversed range (31162167). Expected: 06/2008 recovered from PDF text and flagged; reversed job excluded with a warning and no duration."""
    choose_demo(client, "31111279")
    h = api(client)["employment_history"]
    rec = [j for j in h if j["end_date_source"] == "pdf_text"]
    assert len(rec) == 1 and rec[0]["end_date"] == "06/2008"
    choose_demo(client, "31162167")
    p = api(client)
    rev = [j for j in p["employment_history"] if j["date_status"] == "end_before_start"]
    assert len(rev) == 1 and rev[0]["duration_months"] is None
    assert "reversed_dates" in {w["code"] for w in p["warnings"]}
    assert p["title_source"] == "header_title"


def test_employment_date_fix(client):
    """Employment Date Fix (v1.2) on all demo resumes. Expected: no separator ('to', '-') stored as a start or end date; hyphen resume 15906625 fully dated; tie-break gives Support Analyst for 16332348."""
    for rid, _, _ in svc.DEFAULT_DEMO_RESUMES:
        choose_demo(client, rid)
        for j in api(client)["employment_history"]:
            assert (j["start_date"] or "").lower() not in ("to", "-") and (j["end_date"] or "").lower() not in ("to", "-")
    choose_demo(client, "15906625")
    assert all(j["end_date"] and j["date_status"] == "ok" for j in api(client)["employment_history"])
    choose_demo(client, "16332348")
    assert api(client)["latest_title"] == "Support Analyst"


# ---------------------------------------------------------------- isolation and readiness
def test_no_carry_over_between_resumes(client):
    """Upload resume A, then resume B, then a demo. Expected: each profile shows only its own data (B has none of A's skills; demo keeps its original ID); A's stored profile is deleted."""
    upload(client, make_pdf(SAMPLE_CV))
    a = api(client)
    upload(client, make_pdf(NO_SKILLS_CV))
    b = api(client)
    assert a["resume_id"] != b["resume_id"]
    assert not set(a["extracted_skills"]) & set(b["extracted_skills"]) - {"communication"}
    assert "sql" not in b["extracted_skills"]
    assert client.application.extensions["resume_store"].get(a["resume_id"]) is None
    choose_demo(client, "12780508")
    assert api(client)["resume_id"] == "12780508"


def test_sessions_are_isolated(app):
    """Two users at the same time. Expected: each session sees only its own resume; a new session without a resume is redirected to the upload page."""
    c1, c2, c3 = app.test_client(), app.test_client(), app.test_client()
    upload(c1, make_pdf(SAMPLE_CV))
    choose_demo(c2, "21916744")
    assert api(c1)["input_mode"] == "external" and api(c2)["resume_id"] == "21916744"
    r = c3.get("/resume/profile")
    assert r.status_code == 302 and "/resume/upload" in r.headers["Location"]


def test_upload_another_resume(client):
    """Press Upload Another Resume. Expected: the session is cleared, the external profile is deleted from the server and the user returns to the upload page."""
    upload(client, make_pdf(SAMPLE_CV))
    rid = api(client)["resume_id"]
    r = client.post("/resume/reset")
    assert r.status_code == 302 and "/resume/upload" in r.headers["Location"]
    assert client.get("/resume/api/profile").status_code == 404
    assert client.application.extensions["resume_store"].get(rid) is None


@pytest.mark.parametrize("mode", ["demo", "external"])
def test_profile_ready_for_other_modules(client, mode):
    """Candidate Profile contract for Layan's and Salma's modules (demo and external). Expected: all 12 agreed fields present, IDs are strings, missing values are null (never 0), accepted ESCO URIs listed, JSON-serialisable."""
    if mode == "demo":
        choose_demo(client, "21916744")
    else:
        upload(client, make_pdf(NO_SUMMARY_CV))
    p = api(client)
    assert set(svc.CONTRACT_FIELDS) <= set(p)
    assert isinstance(p["resume_id"], str)
    assert p["summary"] is None
    assert all(isinstance(u, str) and u.startswith("http://data.europa.eu/esco/") for u in p["accepted_esco_uris"])
    json.dumps(p)
    if mode == "external":
        assert p["experience_duration"] is None and p["employment_history"] == []


def test_profile_page_requires_resume(client):
    """Open /resume/profile before any resume was given. Expected: redirect to /resume/upload with an explanation (results pages are protected)."""
    r = client.get("/resume/profile", follow_redirects=True)
    assert "Please upload a resume or choose a demo resume first" in r.get_data(as_text=True)


def test_unknown_demo_rejected(client):
    """Request a demo ID that is not in the demo set. Expected: HTTP 400, 'This demo resume is not available.'"""
    r = choose_demo(client, "99999999")
    assert r.status_code == 400 and "not available" in r.get_data(as_text=True)
