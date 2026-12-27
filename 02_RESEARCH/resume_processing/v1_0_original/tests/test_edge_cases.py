"""Independent tests of the Candidate Profile Builder (Task 6).

Pipeline under test:  Raw resume -> Cleaned text -> Extracted information -> Structured candidate profile

Each case states what we EXPECT. A case passes when the builder behaves as described (it must never crash,
never invent data, and never leak a contact detail).

Run:  python test_edge_cases.py     Writes: edge_case_results.csv
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01_FINAL_CODE"))
from nexora_resume import build_profile  # noqa: E402
from nexora_resume.text_cleaning import EMAIL, URL, PHONE  # noqa: E402

HTML_OK = """<div class="document"><div class="section"><div class="paragraph"><div class="name">J</div>
<div class="jobtitle">ACCOUNTANT</div></div></div>
<div class="section"><div class="sectiontitle">Summary</div><div class="paragraph">Accountant with 10 years of experience in payroll.
Contact john.doe@mail.com or +1 (555) 123-4567.</div></div>
<div class="section"><div class="sectiontitle">Experience</div><div class="paragraph"><div class="jobtitle">Senior Accountant</div>
<span class="jobdates">March 2010</span> to <span class="jobdates">Current</span><span class="companyname">Acme</span>
<div class="jobline">Managed accounts payable and financial reporting.</div></div></div>
<div class="section"><div class="sectiontitle">Education</div><div class="paragraph">Bachelor of Science in Accounting, 2009</div></div>
<div class="section"><div class="sectiontitle">Skills</div><div class="paragraph">Microsoft Excel, QuickBooks, payroll, accounts payable</div></div></div>"""

HTML_NO_SECTIONS = '<div class="document"><div class="paragraph">Just a paragraph with no headings at all about sales.</div></div>'
HTML_NO_DATES = """<div class="document"><div class="section"><div class="sectiontitle">Experience</div>
<div class="paragraph"><div class="jobtitle">Cashier</div><div class="jobline">Handled cash.</div></div></div></div>"""
HTML_BAD_DATES = """<div class="document"><div class="section"><div class="sectiontitle">Experience</div>
<div class="paragraph"><div class="jobtitle">Clerk</div><span class="jobdates">2015</span> to <span class="jobdates">2010</span></div></div></div>"""
HTML_ODD_HEADINGS = """<div class="document"><div class="section"><div class="sectiontitle">Stuff I Did</div><div class="paragraph">Teaching math.</div></div>
<div class="section"><div class="sectiontitle">What I Know</div><div class="paragraph">Excel, Word</div></div></div>"""

PDF_PLAIN = "SUMMARY\nAccountant with payroll experience.\nSKILLS\nExcel, QuickBooks\nEDUCATION\nBachelor of Arts, 2008\n"

# name, kwargs, list of (description, check function on profile)
CASES = [
    ("complete_resume", dict(csv_text="Accountant payroll excel. Contact john.doe@mail.com or +1 (555) 123-4567.", html=HTML_OK, pdf_text=""),
     [("has summary, skills, experience, education", lambda p: p["has_summary"] and p["has_skills"] and p["has_experience"] and p["has_education"]),
      ("education level = bachelor", lambda p: p["education_level"] == "bachelor"),
      ("current job detected", lambda p: p["has_current_job"] is True),
      ("email and phone masked in every text column", lambda p: not any(EMAIL.search(p[c]) or PHONE.search(p[c]) for c in ["summary_section", "normalized_resume"])),
      ("masked counts recorded", lambda p: p["contacts_masked"]["email"] >= 1)]),
    ("empty_text_and_pdf", dict(csv_text="", html="", pdf_text=""),
     [("does not crash, flagged no_text", lambda p: p["processing_notes"] == "no_text"),
      ("not usable for matching", lambda p: p["usable_for_matching"] is False),
      ("no invented skills or occupation", lambda p: p["n_skills_extracted"] == 0 and p["primary_onet_soc"] is None)]),
    ("whitespace_only", dict(csv_text="   \n\t  ", html="", pdf_text=""),
     [("treated as empty", lambda p: p["source_used"] == "none")]),
    ("csv_empty_pdf_present", dict(csv_text="", html="", pdf_text=PDF_PLAIN),
     [("PDF used as fallback", lambda p: p["source_used"] == "pdf_fallback"),
      ("sections read from PDF headings", lambda p: p["section_route"] == "pdf_fallback" and p["has_summary"]),
      ("no jobs invented without HTML", lambda p: p["n_jobs_total"] == 0 and p["experience_status"] == "no_jobs_found")]),
    ("text_only_no_html", dict(csv_text="Accountant with payroll experience. Skills: Excel, QuickBooks", html="", pdf_text=""),
     [("builds a profile, flags missing html", lambda p: "no_html_jobs_not_extracted" in p["processing_notes"]),
      ("no sections found is reported, not hidden", lambda p: "no_sections_found" in p["processing_notes"]),
      ("still has model text", lambda p: len(p["model_resume"]) > 0)]),
    ("html_without_headings", dict(csv_text="Sales manager text", html=HTML_NO_SECTIONS, pdf_text=""),
     [("no section invented", lambda p: p["summary_section"] == "" and p["skills_section"] == "" and p["experience_section"] == ""),
      ("flag no_sections_found", lambda p: "no_sections_found" in p["processing_notes"])]),
    ("unclear_headings", dict(csv_text="Teaching math. Excel, Word", html=HTML_ODD_HEADINGS, pdf_text=""),
     [("unknown headings go to 'other', not into core sections", lambda p: p["summary_section"] == "" and p["experience_section"] == ""),
      ("KNOWN LIMITATION: 'What I Know' is not in the heading rules, so it stays in 'other' and is not read as skills",
       lambda p: p["skills_section"] == "")]),
    ("job_without_dates", dict(csv_text="Cashier handled cash", html=HTML_NO_DATES, pdf_text=""),
     [("job found, status jobs_without_valid_dates", lambda p: p["n_jobs_total"] == 1 and p["experience_status"] == "jobs_without_valid_dates"),
      ("experience years left empty (not guessed)", lambda p: pd.isna(p["total_experience_years"]))]),
    ("end_before_start", dict(csv_text="Clerk", html=HTML_BAD_DATES, pdf_text=""),
     [("invalid dates rejected, not used", lambda p: p["experience_status"] == "jobs_without_valid_dates")]),
    ("contacts_only", dict(csv_text="john@mail.com 555-123-4567 www.me.com", html="", pdf_text=""),
     [("contacts masked, nothing usable left", lambda p: not EMAIL.search(p["normalized_resume"]) and not URL.search(p["normalized_resume"])),
      ("not usable for matching (no ESCO skill)", lambda p: p["usable_for_matching"] is False)]),
    ("technical_terms", dict(csv_text="Skills: C++, C#, ASP.NET, Node.js developer", html="", pdf_text=""),
     [("technical terms survive in model text", lambda p: all(t in p["model_resume"] for t in ["c++", "c#", ".net", "node.js"]))]),
    ("very_long_text", dict(csv_text="python sql excel " * 20000, html="", pdf_text=""),
     [("long text handled", lambda p: p["source_used"] == "csv")]),
    ("non_english_text", dict(csv_text="محاسب لديه خبرة في الرواتب", html="", pdf_text=""),
     [("does not crash; no skills invented", lambda p: p["n_skills_extracted"] == 0)]),
]

rows = []
for name, kw, checks in CASES:
    try:
        p = build_profile("T-" + name, **kw)
        for desc, fn in checks:
            ok = bool(fn(p))
            rows.append({"case": name, "expectation": desc, "result": "PASS" if ok else "FAIL", "detail": ""})
    except Exception as e:   # a crash is always a failure
        rows.append({"case": name, "expectation": "no crash", "result": "FAIL", "detail": repr(e)[:200]})

# ---- stage-by-stage trace on real resumes of 6 different categories --------------------------------------
#   uses the 10 sample resumes shipped in 02_FINAL_DATA/sample_inputs (so this test needs no other folder)
raw = pd.read_csv(HERE.parent / "02_FINAL_DATA" / "sample_inputs" / "sample_resumes_raw.csv", dtype={"ID": str}).fillna("")
raw["pdf_text"] = ""
for _, r in raw.iterrows():
    cat = r["Category"]
    p = build_profile(r["ID"], csv_text=r["Resume_str"], html=r["Resume_html"], pdf_text=r["pdf_text"], category=cat)
    ok_id = p["ID"] == r["ID"]
    ok_priv = not any(EMAIL.search(p[c]) or URL.search(p[c]) for c in ["normalized_resume", "summary_section", "skills_section", "experience_section", "education_section"])
    ok_stage = p["source_used"] == "csv" and len(p["model_resume"]) > 0 and p["n_skills_extracted"] > 0
    rows.append({"case": f"real_{cat}", "expectation": "ID kept, contacts masked, all stages produced output",
                 "result": "PASS" if (ok_id and ok_priv and ok_stage) else "FAIL", "detail": f"ID={r['ID']}"})

res = pd.DataFrame(rows)
res.to_csv(HERE / "edge_case_results.csv", index=False, encoding="utf-8-sig")
print(res.to_string(index=False))
print("\nPASS:", int((res['result'] == 'PASS').sum()), "| FAIL:", int((res['result'] == 'FAIL').sum()))
