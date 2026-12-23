"""Resume Processing services: Demo mode, External PDF mode, validation, warnings and the Candidate Profile contract.

Rules followed (website task split, Maymona's part):
  * Demo mode reads the approved v1.2 snapshot and keeps the original resume_id; nothing is re-extracted.
  * External mode runs the approved engine on the uploaded PDF; it never reuses results of another resume.
  * Missing data is None in the contract and "Not available" on the page, never 0; nothing is invented.
  * The resume text is never put in cookies or logs.
"""
import html as _html
import math
import re
import threading
import time
import uuid
from datetime import date

from . import parser_adapter as pa

CONTRACT_VERSION = "candidate_profile/0.2 (option B adopted; final field names fixed by Sereen in the Shared Contract)"
CONTRACT_FIELDS = ("resume_id", "input_mode", "professional_title", "title_source", "latest_title",
                   "extracted_skills", "education_level", "employment_history", "experience_duration",
                   "summary", "extraction_status", "skills_status", "warnings")

# Option B (user-provided title) was adopted by the team as a design decision. On by default;
# the switch app.config["RESUME_USER_TITLE_ENABLED"] = False can still turn it off.
USER_TITLE_DEFAULT = True

# skills_status (agreed with Salma and Sereen). No "partial" value: the parser cannot detect partial extraction.
# A failed extraction (corrupt / encrypted / no text) never produces a profile; it is an upload error.
SKILLS_EXTRACTED, SKILLS_NO_ACCEPTED_ESCO, SKILLS_NONE_EXTRACTED = "extracted", "no_accepted_esco", "none_extracted"

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
NOT_AVAILABLE = "Not available"

# Demo resumes: anonymised resumes from the approved snapshot, chosen to cover the required test cases.
DEFAULT_DEMO_RESUMES = [
    ("12780508", "Accountant", "Complete profile"),
    ("21916744", "Designer", "No summary section"),
    ("36574147", "Business development", "Many jobs (11)"),
    ("31111279", "IT project management", "End date recovered from the PDF text"),
    ("15906625", "Accountant", "Hyphen date ranges (corrected in v1.2)"),
    ("16332348", "Advocate", "Concurrent current jobs (tie-break)"),
    ("31162167", "Digital media", "Reversed date range; title taken from the header"),
    ("25953797", "Chef", "No accepted ESCO skills"),
]

# ---------------------------------------------------------------- messages
UPLOAD_ERRORS = {
    "no_file": "Please choose a PDF file first.",
    "not_pdf": "Only PDF files are supported. Please upload your resume as a PDF.",
    "too_large": "The file is larger than 10 MB. Please upload a smaller PDF.",
    "empty": "The file is empty. Please choose another PDF.",
    pa.PDF_CORRUPT: "The PDF could not be opened. It may be damaged. Please try another file.",
    pa.PDF_ENCRYPTED: "The PDF is password-protected. Please upload an unprotected copy.",
    pa.PDF_NO_PAGES: "The PDF has no pages.",
    pa.PDF_NO_TEXT: ("No text could be read from this PDF. It looks like a scanned image. "
                     "Text recognition (OCR) is not supported; please upload a text-based PDF."),
    "parser_failed": "The resume could not be processed because of an internal error. Please try again or use another file.",
    "engine_unavailable": "Resume processing is not available: the reference data is not configured.",
    "unknown_demo": "This demo resume is not available.",
}

WARNINGS = {
    "no_title": ("Professional title", "No professional title could be identified. Job recommendations cannot be produced "
                 "for this resume until a title is available."),
    "no_summary": ("Professional summary", "No summary section was found in the resume. No summary was generated."),
    "no_skills": ("Skills", "No skills could be extracted from the resume."),
    "no_esco": ("Normalized skills (ESCO)", "None of the extracted skills could be linked to an ESCO concept, so the "
                "profile is not eligible for skill-based matching."),
    "no_education": ("Education", "The highest education level could not be identified."),
    "no_jobs_external": ("Work experience", "Employment history, dates and experience duration are not extracted from "
                         "uploaded PDFs. The validated extraction depends on the structured HTML of the evaluation "
                         "dataset, so these fields are shown as Not available instead of being guessed."),
    "no_jobs": ("Work experience", "No employment records were found."),
    "reversed_dates": ("Work experience", "{n} job(s) have an end date before the start date and are excluded from the "
                       "experience duration."),
    "unparsed_dates": ("Work experience", "{n} job(s) have dates that could not be read and are excluded from the "
                       "experience duration."),
    "default_duration": ("Work experience", "{n} job(s) have no end date in the resume; a 12-month default duration is "
                         "used for them."),
    "recovered_end": ("Work experience", "{n} end date(s) were missing in the structured data and were recovered from "
                      "the PDF text of the same resume (unambiguous match only)."),
    "historical_reference": ("Work experience", "Current jobs are counted up to December 2017, the reference date of this "
                             "historical dataset."),
    "snapshot_unverified": ("Data", "The demo data does not match the approved v1.2 snapshot."),
    "title_not_extracted": ("Professional title", "The professional title could not be extracted automatically from "
                            "the uploaded PDF (the validated title rule reads the structured HTML of the evaluation dataset)."),
    "title_user_provided": ("Professional title", "The professional title used for job matching was provided by you and "
                            "was not automatically extracted from your resume."),
}


def _warn(code, **kw):
    field, text = WARNINGS[code]
    return {"code": code, "field": field, "message": text.format(**kw)}


def _txt(v):
    """Clean display text from the snapshot; empty -> None (never 0 or a placeholder)."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    s = _html.unescape(str(v)).strip()
    return s or None


def _num(v):
    try:
        x = float(v)
        return None if math.isnan(x) else x
    except (TypeError, ValueError):
        return None


def _bool(v):
    return {"True": True, "False": False, True: True, False: False}.get(v)


def _split_list(v):
    s = _txt(v)
    return [x.strip() for x in s.split(" | ") if x.strip()] if s else []


# ---------------------------------------------------------------- upload validation
def validate_upload(filename, data):
    """Return None if the upload may be processed, else an error code from UPLOAD_ERRORS."""
    if not filename:
        return "no_file"
    if not filename.lower().endswith(".pdf"):
        return "not_pdf"
    if data is None or len(data) == 0:
        return "empty"
    if len(data) > MAX_UPLOAD_BYTES:
        return "too_large"
    if not data.lstrip()[:5].startswith(b"%PDF"):
        return "not_pdf"
    return None


# ---------------------------------------------------------------- ESCO normalization hook
def operational_skill_decisions(skills):
    """Decision of the operational resume-ESCO mapping (Section 3.7.2) for each extracted skill.

    Placeholder for Salma's ESCO Normalization Service: when that service is connected, the blueprint passes it
    as `normalizer` and its output replaces this one. Labels follow the operational mapping statuses."""
    from nexora_resume.esco_mapping import get_esco_mapper
    mapper = get_esco_mapper()
    status_label = {"accepted": "Accepted", "ambiguous": "Ambiguous", "blocked_ambiguous": "Ambiguous",
                    "rejected_low_confidence": "Unresolved (low confidence)", "unmapped": "Unmapped"}
    out = []
    for s in skills:
        d = mapper.map(s)
        out.append({"original_expression": s, "mapping_status": status_label.get(d["status"], d["status"]),
                    "esco_uri": d["conceptUri"], "esco_preferred_label": d["canonical_skill"],
                    "mapping_method": d["method"] or None, "score": _num(d["score"]),
                    "candidate_concepts": d.get("candidates") or None})
    return out


# ---------------------------------------------------------------- Demo mode
def demo_catalog(config):
    return config.get("RESUME_DEMO_RESUMES") or DEFAULT_DEMO_RESUMES


def demo_profile(resume_id, config):
    ids = tuple(r[0] for r in demo_catalog(config))
    if str(resume_id) not in ids:
        return None, "unknown_demo"
    profiles, jobs, esco = pa.load_demo_tables(ids)
    if str(resume_id) not in profiles.index:
        return None, "unknown_demo"
    snap = pa.snapshot_info()
    r = profiles.loc[str(resume_id)]
    jj = jobs[jobs.ID == str(resume_id)].copy()
    jj["o"] = jj["job_order"].astype(int)
    history = [{"order": int(j.o) + 1, "title": _txt(j.title_raw), "start_date": _txt(j.start_text),
                "end_date": _txt(j.end_text), "is_current": _bool(j.is_current),
                "duration_months": _num(j.duration_months) if j.date_status == "ok" else None,
                "date_status": j.date_status, "end_date_source": _txt(j.end_source)}
               for j in jj.sort_values("o").itertuples()]
    ee = esco[esco.ID == str(resume_id)]
    accepted = [{"original_expression": _txt(e.matched_from), "mapping_status": "Accepted", "esco_uri": e.conceptUri,
                 "esco_preferred_label": e.canonical_skill, "mapping_method": e.method, "score": _num(e.best_score),
                 "candidate_concepts": None} for e in ee.sort_values("canonical_skill").itertuples()]
    extracted = _split_list(r.skills_extracted)
    used = {a["original_expression"] for a in accepted}
    others = [d for d in operational_skill_decisions([s for s in extracted if s not in used])
              if d["mapping_status"] != "Accepted"]
    latest, header = _txt(r.latest_title), _txt(r.header_title)
    title, source = (latest, "latest_job") if latest else ((header, "header_title") if header else (None, None))
    years = _num(r.total_experience_years)
    profile = {
        "contract_version": CONTRACT_VERSION, "resume_id": str(resume_id), "input_mode": "demo",
        "data_snapshot": {"label": snap["label"], "resume_profiles_sha256": snap["profiles_sha256"]},
        "reference_date": "2017-12",
        "professional_title": title, "title_source": source, "latest_title": latest, "header_title": header,
        "summary": _txt(r.summary_section), "education_level": None if r.education_level == "unknown" else r.education_level,
        "education_text": _txt(r.education_section),
        "employment_history": history,
        "experience_duration": None if years is None else {
            "total_years": years, "experience_level": _txt(r.experience_level),
            "n_jobs_total": int(_num(r.n_jobs_total) or 0), "n_jobs_dated": int(_num(r.n_jobs_dated) or 0),
            "has_current_job": _bool(r.has_current_job)},
        "extracted_skills": extracted,
        "esco_skills": accepted, "unresolved_skills": others,
        "accepted_esco_uris": [a["esco_uri"] for a in accepted],
        "primary_occupation": None if not _txt(r.primary_onet_soc) else {
            "onet_soc": r.primary_onet_soc, "title": _txt(r.primary_onet_title), "source": _txt(r.occupation_source)},
        "usable_for_matching": _bool(r.usable_for_matching),
        "profile_status": r.profile_status,
    }
    _init_title_fields(profile)
    warnings = []
    if not snap["approved"]:
        warnings.append(_warn("snapshot_unverified"))
    warnings += _common_warnings(profile, title=False)
    if not history:
        warnings.append(_warn("no_jobs"))
    else:
        n_rev = sum(h["date_status"] == "end_before_start" for h in history)
        n_bad = sum(h["date_status"] not in ("ok", "end_before_start") for h in history)
        n_def = sum(h["date_status"] == "ok" and not h["end_date"] and not h["is_current"] for h in history)
        n_rec = sum(h["end_date_source"] == "pdf_text" for h in history)
        for code, n in (("reversed_dates", n_rev), ("unparsed_dates", n_bad), ("default_duration", n_def),
                        ("recovered_end", n_rec)):
            if n:
                warnings.append(_warn(code, n=n))
        if any(h["is_current"] for h in history):
            warnings.append(_warn("historical_reference"))
    profile["_base_warnings"] = warnings
    _refresh_title_state(profile)
    return profile, None


# ---------------------------------------------------------------- External PDF mode
def external_profile(filename, data, today=None):
    """Validate and process an uploaded PDF. Returns (profile, error_code)."""
    err = validate_upload(filename, data)
    if err:
        return None, err
    status, text, n_pages = pa.extract_pdf_text(data)
    if status != pa.PDF_OK:
        return None, status
    today = today or date.today()
    ref = f"{today.year:04d}-{today.month:02d}"
    resume_id = "ext_" + uuid.uuid4().hex[:12]
    try:
        p = pa.build_external_profile(resume_id, text, ref)
        decisions = operational_skill_decisions(p["skills_extracted"])
    except Exception:  # noqa: BLE001 - shown to the user as a clear error, details not logged with resume text
        return None, "parser_failed"
    if p.get("source_used") == "none":
        return None, pa.PDF_NO_TEXT
    accepted = [d for d in decisions if d["mapping_status"] == "Accepted"]
    seen, uniq = set(), []
    for a in accepted:  # one row per ESCO concept, as in the operational profile
        if a["esco_uri"] not in seen:
            seen.add(a["esco_uri"]); uniq.append(a)
    header = _txt(p.get("header_title"))
    profile = {
        "contract_version": CONTRACT_VERSION, "resume_id": resume_id, "input_mode": "external",
        "data_snapshot": {"engine_version": pa.engine_version(), "source_file_name": filename, "pages": n_pages},
        "reference_date": ref,
        "professional_title": header, "title_source": "header_title" if header else None,
        "latest_title": None, "header_title": header,
        "summary": _txt(p.get("summary_section")),
        "education_level": None if p.get("education_level") == "unknown" else p.get("education_level"),
        "education_text": _txt(p.get("education_section")),
        "employment_history": [], "experience_duration": None,
        "extracted_skills": list(p["skills_extracted"]),
        "esco_skills": sorted(uniq, key=lambda a: a["esco_preferred_label"]),
        "unresolved_skills": [d for d in decisions if d["mapping_status"] != "Accepted"],
        "accepted_esco_uris": [a["esco_uri"] for a in uniq],
        "primary_occupation": None,
        # engine flag, same definition as the snapshot (model text + >=1 accepted ESCO skill); title readiness is separate
        "usable_for_matching": bool(p.get("usable_for_matching")),
        "profile_status": p.get("profile_status"),
    }
    _init_title_fields(profile)
    profile["_base_warnings"] = _common_warnings(profile, title=False) + [_warn("no_jobs_external")]
    _refresh_title_state(profile)
    return profile, None


# ---------------------------------------------------------------- shared helpers
def _common_warnings(p, title=True):
    w = []
    if title and not p["professional_title"]:
        w.append(_warn("no_title"))
    if not p["summary"]:
        w.append(_warn("no_summary"))
    if not p["extracted_skills"]:
        w.append(_warn("no_skills"))
    elif not p["esco_skills"]:
        w.append(_warn("no_esco"))
    if not p["education_level"]:
        w.append(_warn("no_education"))
    return w


def skills_status(p):
    """extracted: >=1 accepted ESCO skill; no_accepted_esco: skills found but none accepted; none_extracted: no skills found."""
    if p["accepted_esco_uris"]:
        return SKILLS_EXTRACTED
    return SKILLS_NO_ACCEPTED_ESCO if p["extracted_skills"] else SKILLS_NONE_EXTRACTED


def _status(p):
    """Status of the AUTOMATIC extraction only (a user-provided title does not change it).
    complete: every section available; partial: some sections missing; limited: no extracted title or no accepted ESCO skill."""
    if not p["extracted_professional_title"] or not p["accepted_esco_uris"]:
        return "limited"
    missing = [p["summary"], p["education_level"], p["employment_history"]]
    return "complete" if all(missing) else "partial"


# ---------------------------------------------------------------- Option B: user-provided title
# Adopted by the team (Sereen's decision after the compatibility review). On by default (USER_TITLE_DEFAULT).
# The extracted title is never overwritten; the user title only fills the matching input and is labelled as such.
TITLE_MAX_LEN = 80
_TITLE_ALLOWED = re.compile(r"^[A-Za-z0-9 .,&/+#()'’:\-]+$")
TITLE_ERRORS = {
    "title_empty": "Please enter your current or most recent professional job title.",
    "title_too_short": "The title is too short. Please enter your full job title (e.g. Data Analyst).",
    "title_too_long": f"The title is too long. Please use at most {TITLE_MAX_LEN} characters.",
    "title_not_english": "Please enter the title in English. Job matching uses English job titles.",
    "title_invalid_chars": "The title contains characters that are not allowed. Use letters, numbers, spaces and . , & / + # ( ) ' : -",
    "title_not_allowed": "A professional title can only be entered for an uploaded resume whose title could not be extracted.",
    "title_disabled": "Entering a professional title is not enabled.",
}


def validate_title(raw):
    """Backend validation (the same rules apply to direct requests). Returns (clean_title, error_code)."""
    s = re.sub(r"\s+", " ", str(raw or "")).strip()
    if not s:
        return None, "title_empty"
    if len(s) > TITLE_MAX_LEN:
        return None, "title_too_long"
    if any(ch.isalpha() and not ch.isascii() for ch in s):
        return None, "title_not_english"
    if not _TITLE_ALLOWED.match(s):
        return None, "title_invalid_chars"
    if sum(ch.isalpha() for ch in s) < 2:
        return None, "title_too_short"
    return s, None


def _init_title_fields(p):
    p["extracted_professional_title"] = p["professional_title"]
    p["extracted_title_source"] = p["title_source"]
    p["user_provided_title"] = None
    p["profile_revision"] = 1


def _refresh_title_state(p):
    """Effective title for matching = extracted title, else the user-provided title. Recomputes the title warnings."""
    if p["extracted_professional_title"]:
        p["professional_title"], p["title_source"] = p["extracted_professional_title"], p["extracted_title_source"]
    elif p["user_provided_title"]:
        p["professional_title"], p["title_source"] = p["user_provided_title"], "user_provided"
    else:
        p["professional_title"], p["title_source"] = None, None
    p["title_ready"] = bool(p["professional_title"])
    w = []
    if p["input_mode"] == "external" and not p["extracted_professional_title"]:
        w.append(_warn("title_not_extracted"))          # stays, also after the user enters a title
    if not p["professional_title"]:
        w.append(_warn("no_title"))
    elif p["title_source"] == "user_provided":
        w.append(_warn("title_user_provided"))
    p["warnings"] = w + p["_base_warnings"]
    p["extraction_status"] = _status(p)
    p["skills_status"] = skills_status(p)   # independent of the title


def set_user_title(profile, raw, enabled):
    """Apply a user-provided title to an external profile. Returns an error code or None. Increments profile_revision
    so that results computed for the previous title can be invalidated by the platform."""
    if not enabled:
        return "title_disabled"
    if profile["input_mode"] != "external" or profile["extracted_professional_title"]:
        return "title_not_allowed"
    clean, err = validate_title(raw)
    if err:
        return err
    if clean != profile["user_provided_title"]:
        profile["user_provided_title"] = clean
        profile["profile_revision"] += 1
        _refresh_title_state(profile)
    return None


def contract_view(profile):
    """Only the agreed contract fields (+ ESCO and occupation fields needed by Layan and Salma)."""
    keys = CONTRACT_FIELDS + ("contract_version", "data_snapshot", "reference_date", "header_title", "education_text",
                              "extracted_professional_title", "user_provided_title", "title_ready", "profile_revision",
                              "esco_skills",
                              "accepted_esco_uris", "unresolved_skills", "primary_occupation", "usable_for_matching")
    return {k: profile.get(k) for k in keys}


_EDU_SEPARATORS = {":", ",", "-", "–", "—", "|"}


def education_display(text):
    """Display only (the contract keeps education_text exactly as extracted): the HTML puts separators such as
    ':' or ',' on their own lines; join them with the neighbouring lines so the qualification reads as one line."""
    if not text:
        return text
    out, join_next = [], False
    for line in str(text).splitlines():
        s = line.strip()
        if not s:
            continue
        if s in _EDU_SEPARATORS:
            if out:
                out[-1] += s if s in ":," else " " + s
                join_next = True
        elif join_next and out:
            out[-1] += " " + s
            join_next = False
        else:
            out.append(s)
    return "\n".join(out)


JOB_BLOCKERS = {
    "no_title": "A professional title is required for job recommendations.",
    "not_usable": ("Job recommendations need at least one skill linked to an accepted ESCO concept. None of the "
                   "skills in this resume could be linked, so job recommendations are not available for this profile."),
}


def job_blockers(profile):
    """Reasons that block Find Job Matches in this module (front-end check only). It follows the original eligibility
    rule kept by the team (usable_for_matching: model text + >=1 accepted ESCO skill) plus an effective title.
    The final readiness flag usable_for_matching_final is decided by the Platform, never here."""
    if not profile:
        return ["no_title"]
    out = []
    if not profile.get("professional_title"):
        out.append("no_title")
    if not profile.get("usable_for_matching"):
        out.append("not_usable")
    return out


def can_request_jobs(profile):
    """True only if nothing blocks Find Job Matches; otherwise we warn instead of sending an ineligible profile."""
    return not job_blockers(profile)


# ---------------------------------------------------------------- temporary server-side store
class ProfileStore:
    """In-memory store of external profiles (resume text is not stored). Temporary until Sereen's Session
    Management is connected; entries expire after `ttl` seconds."""

    def __init__(self, ttl=3600, max_items=200):
        self.ttl, self.max_items, self._d, self._lock = ttl, max_items, {}, threading.Lock()

    def put(self, profile):
        with self._lock:
            self._purge()
            if len(self._d) >= self.max_items:
                self._d.pop(min(self._d, key=lambda k: self._d[k][0]))
            self._d[profile["resume_id"]] = (time.time(), profile)

    def get(self, resume_id):
        with self._lock:
            self._purge()
            item = self._d.get(resume_id)
            return item[1] if item else None

    def delete(self, resume_id):
        with self._lock:
            self._d.pop(resume_id, None)

    def _purge(self):
        now = time.time()
        for k in [k for k, (t, _) in self._d.items() if now - t > self.ttl]:
            del self._d[k]
