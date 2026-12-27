"""AUD-08 example: a synthetic resume with a "Present" job, processed by the v1.2 engine with two reference dates.
The resume is invented; it contains no real person's data.
usage: python aud08_present_example.py CODE_FOLDER 2026-12
CODE_FOLDER contains nexora_resume/. A parent folder must contain 02_FINAL_DATA (not in GitHub), as in
4_RESEARCH_PACKAGE/01_CORRECTED_CODE of the team package "maymona edit 2".
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1])))
from nexora_resume.config import load_params
from nexora_resume.experience import build_jobs, summarize_experience

JOBS = [('Data Analyst', ['03/2015', 'to', 'Present']), ('Junior Analyst', ['01/2012', 'to', '06/2015'])]
HTML = '<div>' + ''.join('<div class="paragraph"><span class="jobtitle">' + t + '</span>' +
       ''.join(f'<span class="jobdates">{d}</span>' for d in ds) + '</div>' for t, ds in JOBS) + '</div>'
for name, ref in (('Research dataset (default)', None), ('Website upload month', sys.argv[2])):
    q = load_params(ref)
    j = build_jobs(HTML, q['reference_year'], q['max_year'], ref_month=q['reference_month'])
    s = summarize_experience(j)
    print(f"{name}: reference date {q['reference_year']}-{q['reference_month']:02d}")
    for r in j.itertuples():
        print(f'   {r.title_raw}: {r.start_text} to {r.end_text}, current={bool(r.is_current)}, {int(r.duration_months)} months')
    print(f"   total (overlap counted once): {s['total_experience_months']} months = {s['total_experience_years']} years; latest title: {s['latest_title']}")
