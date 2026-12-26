"""Step 7: Candidate Profile Builder.

    Raw resume  ->  cleaned text  ->  extracted information  ->  structured candidate profile

Input  : resume_id, category (optional), csv_text (plain text), html (optional), pdf_text (optional)
Output : a dict with the same fields as processed/resume_profiles.parquet (see the data dictionary).

The builder is independent of the notebooks and of Recommendation V2. It uses only the raw resume,
the reference files in reference/, and the frozen parameters in 02_FINAL_DATA/frozen_parameters/.
"""
import re

import numpy as np
import pandas as pd

from .config import load_params
from .esco_mapping import get_esco_mapper
from .experience import build_jobs, summarize_experience
from .onet_mapping import get_onet_mapper
from .sections import split_sections, wide_sections
from .skills import extract_skills
from .text_cleaning import choose_source, process

LEVELS = [
    (5, "doctorate", re.compile(r"\b(?:Ph\.?\s?D|PhD|Doctorate|Doctor of|Juris Doctor)\b", re.I)),
    (4, "master", re.compile(r"\bMaster'?s?\b|\bMBA\b|\bMSc\b|\bM\.S\.|\bM\.A\.|\bM\.Ed|(?<!, )\bM\.?S\b|(?<!, )\bMA\b", re.I)),
    (3, "bachelor", re.compile(r"\bBachelor'?s?\b|\bBSc\b|\bBBA\b|\bB\.S\.|\bB\.A\.|(?<!, )\bBS\b|(?<!, )\bBA\b|\bB\.Sc", re.I)),
    (2, "associate", re.compile(r"\bAssociate'?s?\b|\bA\.A\.S?\b|\bAAS\b", re.I)),
    (1, "diploma_or_school", re.compile(r"\bdiploma\b|\bhigh school\b|\bGED\b|\bcertificate\b|\bvocational\b", re.I)),
]


def education_level(txt):
    for num, label, rx in LEVELS:
        if txt and rx.search(txt):
            return num, label
    return 0, "unknown"


def experience_level(years):
    if pd.isna(years):
        return "unknown"
    for upper, label in [(2, "entry"), (5, "junior"), (10, "mid"), (20, "senior"), (100, "expert")]:
        if -0.01 < years <= upper:
            return label
    return "unknown"


def build_profile(resume_id, csv_text="", html="", pdf_text="", category="", reference_date=None):
    """Build one candidate profile. Never raises for empty or broken input: the profile says what is missing.

    reference_date ("YYYY-MM", optional): date used to end 'Current' jobs. Default = frozen 2017-12 (historical
    dataset). The website passes the upload month for external resumes (documented decision, AUD-08)."""
    params = load_params(reference_date)
    known = set(params["known_headings"])
    esco, onet = get_esco_mapper(), get_onet_mapper()
    notes = []

    # 1) cleaned text -------------------------------------------------------------------
    source = choose_source(csv_text, pdf_text)
    if source == "none":
        return _empty_profile(resume_id, category, "no_text")
    main_text = csv_text if source == "csv" else pdf_text
    clean, normalized, model, n_e, n_u, n_p = process(main_text, keep_lines=False)
    clean_pdf = process(pdf_text, keep_lines=True)[0] if isinstance(pdf_text, str) and pdf_text.strip() else ""

    # 2) sections -----------------------------------------------------------------------
    rows, header_title, route = split_sections(html, clean_pdf, set(known))
    wide = wide_sections(rows)
    if route == "none":
        notes.append("no_sections_found")
    if not (html or "").strip():
        notes.append("no_html_jobs_not_extracted")

    # 3) skills -------------------------------------------------------------------------
    skill_rows, skills_list = extract_skills(wide)

    # 4) experience ---------------------------------------------------------------------
    jobs = build_jobs(html, params["reference_year"], params["max_year"], pdf_text=clean_pdf,
                      ref_month=params.get("reference_month", 12))
    exp = summarize_experience(jobs)

    # 5) ESCO / O*NET -------------------------------------------------------------------
    esco_rows, _ = esco.map_resume(skills_list)
    occ = onet.resume_occupation(jobs, header_title, exp["latest_title_norm"])

    # 6) profile ------------------------------------------------------------------------
    edu_num, edu_label = education_level(wide["education"])
    p = {
        "ID": str(resume_id), "Category": category, "source_used": source, "header_title": header_title,
        "summary_section": wide["summary"], "skills_section": wide["skills"],
        "experience_section": wide["experience"], "education_section": wide["education"],
        "education_level": edu_label, "education_level_num": edu_num,
        "normalized_resume": normalized, "model_resume": model,
        "skills_extracted": skills_list, "n_skills_extracted": len(skills_list),
        "n_esco_skills": len(esco_rows),
        "esco_skill_uris": [r["conceptUri"] for r in esco_rows],
        "esco_skills": [r["canonical_skill"] for r in esco_rows],
        "total_experience_years": exp["total_experience_years"],
        "experience_level": experience_level(exp["total_experience_years"]),
        "n_jobs_total": exp["n_jobs_total"], "n_jobs_dated": exp["n_jobs_dated"],
        "has_current_job": exp["has_current_job"],
        "latest_title": exp["latest_title"], "latest_title_norm": exp["latest_title_norm"],
        "experience_status": exp["experience_status"],
        "primary_onet_soc": occ["primary_onet_soc"], "primary_onet_title": occ["primary_onet_title"],
        "primary_job_zone": occ["primary_job_zone"], "occupation_source": occ["occupation_source"],
        "distinct_onet_socs": occ["distinct_onet_socs"], "share_jobs_mapped": occ["share_jobs_mapped"],
        "primary_onet_group": occ["primary_onet_group"], "primary_onet_group_title": occ["primary_onet_group_title"],
        "group_source": occ["group_source"],
    }
    flags = {
        "has_summary": len(p["summary_section"]) > 0, "has_skills": p["n_skills_extracted"] > 0,
        "has_esco_skills": p["n_esco_skills"] > 0, "has_experience": p["experience_status"] == "ok",
        "has_occupation": p["primary_onet_soc"] is not None, "has_education": edu_num > 0,
    }
    p.update(flags)
    completeness = round(float(np.mean(list(flags.values()))), 3)
    p["profile_completeness"] = completeness
    p["profile_status"] = "complete" if completeness >= 0.84 else ("partial" if completeness >= 0.5 else "weak")
    p["usable_for_matching"] = bool(len(model) > 0 and p["n_esco_skills"] > 0)
    # builder-only convenience fields (not in the notebook tables)
    p["cleaned_text"] = clean
    latest, header = exp["latest_title"], header_title
    if isinstance(latest, str) and latest.strip():
        p["candidate_title"], p["candidate_title_source"] = latest.strip(), "latest_job"
    elif header:
        p["candidate_title"], p["candidate_title_source"] = header, "header_title"
    else:
        p["candidate_title"], p["candidate_title_source"] = "", "none"
    p["processing_notes"] = ";".join(notes)
    p["section_route"] = route
    p["contacts_masked"] = {"email": n_e, "url": n_u, "phone": n_p}
    return p


PROFILE_COLUMNS_FROM_NOTEBOOK_8 = None  # set by tests from processed/resume_profiles.parquet


def _empty_profile(resume_id, category, reason):
    """A resume with no usable text still gets a profile, flagged as unusable (nothing is invented)."""
    return {"ID": str(resume_id), "Category": category, "source_used": "none", "header_title": "",
            "summary_section": "", "skills_section": "", "experience_section": "", "education_section": "",
            "education_level": "unknown", "education_level_num": 0, "normalized_resume": "", "model_resume": "",
            "skills_extracted": [], "n_skills_extracted": 0, "n_esco_skills": 0, "esco_skill_uris": [], "esco_skills": [],
            "total_experience_years": np.nan, "experience_level": "unknown", "n_jobs_total": 0, "n_jobs_dated": np.nan,
            "has_current_job": np.nan, "latest_title": np.nan, "latest_title_norm": np.nan, "experience_status": "no_jobs_found",
            "primary_onet_soc": None, "primary_onet_title": None, "primary_job_zone": np.nan, "occupation_source": "none",
            "distinct_onet_socs": "", "share_jobs_mapped": np.nan, "primary_onet_group": None, "primary_onet_group_title": None,
            "group_source": "none", "has_summary": False, "has_skills": False, "has_esco_skills": False, "has_experience": False,
            "has_occupation": False, "has_education": False, "profile_completeness": 0.0, "profile_status": "weak",
            "usable_for_matching": False, "processing_notes": reason, "section_route": "none",
            "cleaned_text": "", "candidate_title": "", "candidate_title_source": "none",
            "contacts_masked": {"email": 0, "url": 0, "phone": 0}}
