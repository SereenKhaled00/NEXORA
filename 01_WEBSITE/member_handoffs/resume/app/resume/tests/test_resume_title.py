"""Tests of option B (user-provided professional title, adopted by the team), skills_status, the Find Job Matches checks,
plus checks that the External mode uses the operational ESCO normalization only once.
Docstring format: "<test case> Expected: <expected result>"."""
import pytest
from flask import Flask
from jinja2 import ChoiceLoader, DictLoader

from app.resume import services as svc
from .conftest import BASE, SAMPLE_CV, make_pdf, upload


def _make_app(app, name, **extra):
    from app.resume import init_resume, resume_bp
    a = Flask(name)
    a.config.update(SECRET_KEY="test-only-" + name, TESTING=True, RESUME_DATA_DIR=app.config["RESUME_DATA_DIR"], **extra)
    a.jinja_loader = ChoiceLoader([DictLoader({"base.html": BASE}), a.jinja_loader])
    init_resume(a)
    a.register_blueprint(resume_bp)
    return a


@pytest.fixture(scope="module")
def app_b(app):
    """Same module with RESUME_USER_TITLE_ENABLED=True set explicitly."""
    return _make_app(app, "resume_tests_b", RESUME_USER_TITLE_ENABLED=True)


@pytest.fixture(scope="module")
def app_off(app):
    """Same module with option B switched off (RESUME_USER_TITLE_ENABLED=False)."""
    return _make_app(app, "resume_tests_off", RESUME_USER_TITLE_ENABLED=False)


@pytest.fixture()
def cb(app_b):
    return app_b.test_client()


def api(c):
    return c.get("/resume/api/profile").get_json()


def set_title(c, value):
    return c.post("/resume/title", data={"professional_title": value}, follow_redirects=True)


def test_option_b_on_by_default(client):
    """Option B adopted: app without the switch set. Expected: the title input is shown for an uploaded PDF without an extracted title, and a valid title is accepted as user_provided."""
    upload(client, make_pdf(SAMPLE_CV))
    assert "Confirm Professional Title" in client.get("/resume/profile").get_data(as_text=True)
    set_title(client, "Data Analyst")
    p = api(client)
    assert p["professional_title"] == "Data Analyst" and p["title_source"] == "user_provided"


def test_option_b_can_be_switched_off(app_off):
    """RESUME_USER_TITLE_ENABLED=False. Expected: no title input is shown; a direct POST is refused with 'not enabled' and the profile stays unchanged."""
    c = app_off.test_client()
    upload(c, make_pdf(SAMPLE_CV))
    assert "Confirm Professional Title" not in c.get("/resume/profile").get_data(as_text=True)
    r = set_title(c, "Data Analyst")
    assert "not enabled" in r.get_data(as_text=True)
    assert api(c)["professional_title"] is None


# ---------------------------------------------------------------- skills_status
NO_SKILL_WORDS_CV = ["Summary", "I am looking for a new opportunity near my home city.", "Education", "High School Diploma"]
ODD_SKILLS_CV = ["Summary", "Hobbyist with many interests outside of work and a long list of personal pastimes.",
                 "Skills", "Zorbing", "Quidditch", "Kite Surfing Lessons",
                 "Education", "High School Diploma"]


def test_skills_status_extracted(client):
    """Uploaded PDF with mappable skills. Expected: skills_status = extracted, accepted ESCO URIs present."""
    upload(client, make_pdf(SAMPLE_CV))
    p = api(client)
    assert p["skills_status"] == svc.SKILLS_EXTRACTED and p["accepted_esco_uris"]


def test_skills_status_none_extracted(client):
    """Uploaded PDF with no skills at all. Expected: skills_status = none_extracted, no_skills warning, page explains no skills were found."""
    upload(client, make_pdf(NO_SKILL_WORDS_CV))
    p = api(client)
    assert p["skills_status"] == svc.SKILLS_NONE_EXTRACTED and not p["extracted_skills"]
    assert "no_skills" in [w["code"] for w in p["warnings"]]
    assert "no skills were found in the resume" in client.get("/resume/profile").get_data(as_text=True)


def test_skills_status_no_accepted_esco(client):
    """Uploaded PDF whose skills cannot be linked to ESCO. Expected: skills_status = no_accepted_esco, extracted skills kept, no accepted URIs, no_esco warning, page explains the different reason."""
    upload(client, make_pdf(ODD_SKILLS_CV))
    p = api(client)
    assert p["extracted_skills"] and not p["accepted_esco_uris"]
    assert p["skills_status"] == svc.SKILLS_NO_ACCEPTED_ESCO
    assert "no_esco" in [w["code"] for w in p["warnings"]]
    assert "none could be linked to an accepted ESCO concept" in client.get("/resume/profile").get_data(as_text=True)


def test_skills_status_demo_matches_snapshot(client, snapshot):
    """All demo resumes. Expected: skills_status follows the snapshot (extracted if the resume has accepted ESCO rows; the Chef demo 25953797 has none)."""
    with_esco = set(snapshot["resume_esco_skills"].ID)
    for rid, _, _ in svc.DEFAULT_DEMO_RESUMES:
        client.post("/resume/demo", data={"demo_id": rid})
        p = api(client)
        if rid in with_esco:
            assert p["skills_status"] == svc.SKILLS_EXTRACTED, rid
        else:
            assert p["skills_status"] in (svc.SKILLS_NO_ACCEPTED_ESCO, svc.SKILLS_NONE_EXTRACTED), rid
    client.post("/resume/demo", data={"demo_id": "25953797"})
    assert api(client)["skills_status"] != svc.SKILLS_EXTRACTED


def test_skills_status_not_changed_by_title(client):
    """Enter a title for an uploaded PDF with no accepted ESCO skills. Expected: skills_status and usable_for_matching do not change; only the title fields and revision change."""
    upload(client, make_pdf(ODD_SKILLS_CV))
    before = api(client)
    set_title(client, "Data Analyst")
    after = api(client)
    assert after["skills_status"] == before["skills_status"] == svc.SKILLS_NO_ACCEPTED_ESCO
    assert after["usable_for_matching"] == before["usable_for_matching"] is False
    assert after["profile_revision"] == before["profile_revision"] + 1


def test_user_title_separated_from_extraction(cb):
    """Enter 'Data Analyst' for an uploaded PDF without an extracted title. Expected: effective title = Data Analyst, title_source user_provided, extracted title still null, revision 2, extraction warning kept, extraction_status and all extracted fields unchanged."""
    upload(cb, make_pdf(SAMPLE_CV))
    before = api(cb)
    html = cb.get("/resume/profile").get_data(as_text=True)
    assert "Please enter your current or most recent professional job title." in html
    set_title(cb, "Data Analyst")
    after = api(cb)
    assert after["professional_title"] == "Data Analyst" and after["title_source"] == "user_provided"
    assert after["user_provided_title"] == "Data Analyst" and after["extracted_professional_title"] is None
    assert after["title_ready"] is True and after["profile_revision"] == before["profile_revision"] + 1 == 2
    codes = {w["code"] for w in after["warnings"]}
    assert {"title_not_extracted", "title_user_provided", "no_jobs_external"} <= codes and "no_title" not in codes
    for k in ("extraction_status", "usable_for_matching", "extracted_skills", "accepted_esco_uris", "summary",
              "education_level", "employment_history", "experience_duration", "latest_title", "primary_occupation"):
        assert after[k] == before[k], k
    assert "User-provided" in cb.get("/resume/profile").get_data(as_text=True)


@pytest.mark.parametrize("value,code", [
    ("", "title_empty"), ("     ", "title_empty"), ("x" * 81, "title_too_long"),
    ("<script>alert(1)</script>", "title_invalid_chars"), ("Analyst\"; DROP TABLE", "title_invalid_chars"),
    ("محاسب", "title_not_english"), ("1234", "title_too_short"), ("A", "title_too_short"),
], ids=["empty", "whitespace", "too_long", "html_js", "special_chars", "arabic", "digits_only", "one_letter"])
def test_invalid_titles_rejected_on_server(cb, value, code):
    """Invalid titles sent directly to the backend (empty, whitespace, too long, HTML/JS, special characters, non-English, digits, one letter). Expected: refused with the matching message; nothing stored; revision unchanged."""
    upload(cb, make_pdf(SAMPLE_CV))
    r = set_title(cb, value)
    assert svc.TITLE_ERRORS[code].split(".")[0].replace("'", "&#39;") in r.get_data(as_text=True)
    p = api(cb)
    assert p["user_provided_title"] is None and p["profile_revision"] == 1


@pytest.mark.parametrize("value,stored", [
    ("C++ Developer", "C++ Developer"), ("R&D Engineer", "R&D Engineer"), ("  Senior   Data  Analyst ", "Senior Data Analyst"),
    ("C# .NET Developer", "C# .NET Developer"), ("Sales Rep (B2B)", "Sales Rep (B2B)"),
], ids=["cpp", "rnd", "spaces", "csharp", "brackets"])
def test_valid_titles_with_symbols(cb, value, stored):
    """Valid titles that contain symbols (C++ Developer, R&D Engineer, C# .NET Developer...). Expected: accepted, whitespace normalised, stored exactly."""
    upload(cb, make_pdf(SAMPLE_CV))
    set_title(cb, value)
    assert api(cb)["user_provided_title"] == stored


def test_change_title_increments_revision(cb):
    """Change the title after confirming it (Data Analyst → Accountant). Expected: revision 2 → 3 (signal for the platform to invalidate results computed for the old title); same title again does not change the revision."""
    upload(cb, make_pdf(SAMPLE_CV))
    set_title(cb, "Data Analyst")
    set_title(cb, "Accountant")
    p = api(cb)
    assert p["professional_title"] == "Accountant" and p["profile_revision"] == 3
    set_title(cb, "Accountant")
    assert api(cb)["profile_revision"] == 3
    with cb.session_transaction() as s:
        assert s["profile_revision"] == 3


def test_demo_title_cannot_be_overridden(cb):
    """Direct POST of a title for a Demo resume. Expected: refused ('can only be entered for an uploaded resume'); demo title and revision unchanged (Demo mode stays as approved)."""
    cb.post("/resume/demo", data={"demo_id": "12780508"})
    r = set_title(cb, "Data Analyst")
    assert "can only be entered for an uploaded resume" in r.get_data(as_text=True)
    p = api(cb)
    assert p["professional_title"] == "Accountant II" and p["title_source"] == "latest_job" and p["profile_revision"] == 1


def test_title_not_carried_to_new_resume(cb):
    """Enter a title, then upload another resume. Expected: the new resume has no user title (new resume_id, revision 1)."""
    upload(cb, make_pdf(SAMPLE_CV))
    set_title(cb, "Data Analyst")
    first = api(cb)["resume_id"]
    upload(cb, make_pdf(SAMPLE_CV))
    p = api(cb)
    assert p["resume_id"] != first and p["user_provided_title"] is None and p["profile_revision"] == 1


def test_find_jobs_after_user_title(cb):
    """Find Job Matches before and after entering a title (Job Matching module not registered in this test app). Expected: before → 'No professional title' warning; after → passes the title check (shows 'not connected yet' instead)."""
    upload(cb, make_pdf(SAMPLE_CV))
    assert "No professional title could be identified" in cb.post("/resume/find-jobs", follow_redirects=True).get_data(as_text=True)
    set_title(cb, "Data Analyst")
    assert "not connected to this build yet" in cb.post("/resume/find-jobs", follow_redirects=True).get_data(as_text=True)


def test_find_jobs_blocked_without_accepted_esco(client):
    """Demo 25953797 (title Head Chef, no accepted ESCO skill; one of the 5 resumes without recommendations in the research outputs). Expected: the page explains why, and Find Job Matches shows the ESCO warning instead of moving on."""
    client.post("/resume/demo", data={"demo_id": "25953797"})
    p = api(client)
    assert p["professional_title"] and p["usable_for_matching"] is False
    assert svc.JOB_BLOCKERS["not_usable"] in client.get("/resume/profile").get_data(as_text=True)
    r = client.post("/resume/find-jobs", follow_redirects=True).get_data(as_text=True)
    assert svc.JOB_BLOCKERS["not_usable"] in r and "not connected to this build yet" not in r


def test_find_jobs_user_title_does_not_unblock_missing_esco(client):
    """Uploaded PDF with no accepted ESCO skill, then a user title. Expected: still blocked by the ESCO rule (a title is not skill evidence); usable_for_matching_final is never set by this module."""
    upload(client, make_pdf(ODD_SKILLS_CV))
    set_title(client, "Data Analyst")
    p = api(client)
    assert p["title_ready"] is True and "usable_for_matching_final" not in p
    r = client.post("/resume/find-jobs", follow_redirects=True).get_data(as_text=True)
    assert svc.JOB_BLOCKERS["not_usable"] in r and "not connected to this build yet" not in r


def test_education_display_joins_separator_lines():
    """Education text with separators on their own lines (as in the dataset HTML). Expected: displayed as one readable line; the contract value is unchanged."""
    raw = "Associate of Applied Science Degree\n:\nCulinary Arts\n,\n04/2011\nRobert Morris University\n-\nCity\n,\nState"
    assert svc.education_display(raw) == ("Associate of Applied Science Degree: Culinary Arts, 04/2011\n"
                                          "Robert Morris University - City, State")
    assert svc.education_display(None) is None


def test_external_esco_equals_engine_operational_mapping(app):
    """External mode ESCO normalization vs the engine's own operational mapping for the same PDF. Expected: identical accepted ESCO URI set (one normalization, the operational one; no second set)."""
    from app.resume import parser_adapter as pa
    with app.app_context():
        status, text, _ = pa.extract_pdf_text(make_pdf(SAMPLE_CV))
        engine = pa.build_external_profile("ext_check", text, "2026-12")
        prof, err = svc.external_profile("cv.pdf", make_pdf(SAMPLE_CV))
    assert err is None and set(prof["accepted_esco_uris"]) == set(engine["esco_skill_uris"])
