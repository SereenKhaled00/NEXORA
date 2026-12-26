"""v1.2 acceptance tests (run: python -I code/test_v1_2.py from the DATE_FIX_v1_2 folder)."""
import json, sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from nexora_resume.config import load_params
from nexora_resume.experience import build_jobs, summarize_experience

results = []
def check(name, ok, detail=""):
    results.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": str(detail)})

jobs = pd.read_parquet(ROOT / "processed/resume_jobs.parquet")
prof = pd.read_parquet(ROOT / "processed/resume_profiles.parquet")
check("no end_text equal to a separator ('to', '-')", int(jobs["end_text"].str.strip().str.lower().isin(["to", "-"]).sum()) == 0)
check("no start_text equal to a separator", int(jobs["start_text"].str.strip().str.lower().isin(["to", "-"]).sum()) == 0)
check("job rows unchanged (11,733)", len(jobs) == 11733, len(jobs))
check("profiles 2,481 / usable 2,476", len(prof) == 2481 and int(prof["usable_for_matching"].sum()) == 2476)
h = jobs[jobs.ID == "15906625"]
check("15906625 hyphen rows parsed (no 12-month default)", (h["end_text"] != "").all() and (h["date_status"] == "ok").all())
r = jobs[(jobs.ID == "31111279") & (jobs.start_text == "06/2004")].iloc[0]
check("31111279 end recovered = 06/2008 (pdf_text)", r.end_text == "06/2008" and r.end_source == "pdf_text")
check("16332348 latest title = Support Analyst (later start among current jobs)",
      prof.set_index("ID").at["16332348", "latest_title"] == "Support Analyst")
check("reversed dates stay excluded (end_before_start = 26)", int((jobs.date_status == "end_before_start").sum()) == 26)

# synthetic HTML tests of the module
def html(*blocks):
    out = "<div>"
    for title, dates in blocks:
        out += '<div class="paragraph"><span class="jobtitle">' + title + "</span>" + "".join(
            f'<span class="jobdates">{d}</span>' for d in dates) + "</div>"
    return out + "</div>"
j = build_jobs(html(("A", ["01/2015", "-", "03/2016"])), 2017, 2021)
check("synthetic: '-' separator", j.iloc[0].end_text == "03/2016" and j.iloc[0].duration_months == 15)
j = build_jobs(html(("Old", ["03/2014", "to", "Current"]), ("New", ["03/2015", "to", "Current"])), 2017, 2021)
check("synthetic: tie -> later start wins", summarize_experience(j)["latest_title"] == "New")
j = build_jobs(html(("Same1", ["03/2015", "Current"]), ("Same2", ["03/2015", "Current"])), 2017, 2021)
check("synthetic: full tie -> first in resume", summarize_experience(j)["latest_title"] == "Same1")
j = build_jobs(html(("X", ["06/2004", "to"])), 2017, 2021, pdf_text="Project Manager 06/2004 to 06/2008 Company")
check("synthetic: missing end recovered from PDF text", j.iloc[0].end_text == "06/2008")
j = build_jobs(html(("X", ["06/2004", ""]), ("Y", ["06/2004", "07/2005"])), 2017, 2021, pdf_text="06/2004 to 06/2008")
check("synthetic: ambiguous start -> no recovery (12-month default)", j.iloc[0].end_text == "" and j.iloc[0].duration_months == 12)
j = build_jobs(html(("C", ["01/2017", "Current"])), 2017, 2021)
check("synthetic: Current ends at reference date 2017-12", j.iloc[0].duration_months == 12)
j = build_jobs(html(("C", ["01/2017", "Current"])), 2026, 2026, ref_month=12)
check("synthetic: configurable reference date 2026-12", j.iloc[0].duration_months == 120)
j = build_jobs(html(("C", ["08/2020", "Current"])), 2017, 2021)
check("synthetic: job starting after reference date -> ends at its start month", j.iloc[0].duration_months == 1)
p = load_params("2026-12")
check("load_params override", p["reference_year"] == 2026 and p["reference_month"] == 12)
p = load_params()
check("load_params default = 2017-12", p["reference_year"] == 2017 and p["reference_month"] == 12)

df = pd.DataFrame(results)
print(df.to_string(index=False))
df.to_csv(ROOT / "quality" / "v1_2_acceptance_tests.csv", index=False)
print("PASS", int((df.status == "PASS").sum()), "FAIL", int((df.status == "FAIL").sum()))
sys.exit(int((df.status == "FAIL").sum() > 0))
