"""Step 4: jobs, dates and experience (same rules as notebook 5). Needs the HTML tags (.jobtitle, .jobdates, ...)."""
import re
import unicodedata

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

from .text_cleaning import EMAIL, URL, PHONE

MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
CURRENT = re.compile(r"current|present|now|till date|to date|ongoing", re.I)


def parse_date(text):
    t = unicodedata.normalize("NFKC", text or "").lower().strip()
    if CURRENT.search(t):
        return None, None, True
    m = re.search(r"([a-z]{3})[a-z]*\.?,?\s+((?:19|20)\d{2})", t)
    if m and m.group(1) in MONTHS:
        return int(m.group(2)), MONTHS[m.group(1)], False
    m = re.search(r"\b(\d{1,2})[/-]((?:19|20)\d{2})\b", t)
    if m and 1 <= int(m.group(1)) <= 12:
        return int(m.group(2)), int(m.group(1)), False
    m = re.search(r"\b((?:19|20)\d{2})\b", t)
    if m:
        return int(m.group(1)), None, False
    return None, None, False


def tag_text(tag, sep=" "):
    if tag is None:
        return ""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", tag.get_text(sep, strip=True))).strip()


def desc_text(tag):
    if tag is None:
        return ""
    t = unicodedata.normalize("NFKC", tag.get_text("\n", strip=True))
    t = EMAIL.sub("[EMAIL]", URL.sub("[URL]", PHONE.sub("[PHONE]", t)))
    return "\n".join(re.sub(r"\s+", " ", ln).strip() for ln in t.split("\n") if ln.strip())


def parse_jobs(html_text):
    soup = BeautifulSoup(html_text or "", "lxml")
    jobs, seen = [], set()
    for jt in soup.select(".jobtitle"):
        block = jt.find_parent("div", class_="paragraph") or jt.parent
        if id(block) in seen:
            continue
        seen.add(id(block))
        dates = [tag_text(d) for d in block.select(".jobdates")]
        jobs.append({
            "title_raw": tag_text(block.select_one(".jobtitle")),
            "company_raw": tag_text(block.select_one(".companyname")),
            "city": tag_text(block.select_one(".jobcity")),
            "state": tag_text(block.select_one(".jobstate")),
            "start_text": dates[0] if len(dates) > 0 else "",
            "end_text": dates[1] if len(dates) > 1 else "",
            "n_titles_in_block": len(block.select(".jobtitle")),
            "description": desc_text(block.select_one(".jobline")),
        })
    return jobs


def norm_title(t):
    t = unicodedata.normalize("NFKC", t or "").lower()
    t = re.sub(r"[^a-z0-9+#&/ ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def to_idx(year, month, is_start):
    if pd.isna(year):
        return np.nan
    mth = month if not pd.isna(month) else (1 if is_start else 12)
    return int(year) * 12 + int(mth)


def merged_months(starts, ends):
    iv = sorted(zip(starts, ends))
    total, cur_s, cur_e = 0, None, None
    for s_, e_ in iv:
        if cur_s is None:
            cur_s, cur_e = s_, e_
        elif s_ <= cur_e + 1:
            cur_e = max(cur_e, e_)
        else:
            total += cur_e - cur_s + 1
            cur_s, cur_e = s_, e_
    if cur_s is not None:
        total += cur_e - cur_s + 1
    return total


def build_jobs(html_text, ref_year, max_year):
    """Jobs of one resume as a DataFrame with dates, status flags and normalized titles."""
    jobs = pd.DataFrame(parse_jobs(html_text))
    if jobs.empty:
        return jobs
    jobs.insert(0, "job_order", range(len(jobs)))
    s = jobs["start_text"].apply(parse_date)
    e = jobs["end_text"].apply(parse_date)
    jobs["start_year"], jobs["start_month"] = s.str[0], s.str[1]
    jobs["end_year"], jobs["end_month"] = e.str[0], e.str[1]
    jobs["is_current"] = e.str[2] | s.str[2]
    ref_idx = ref_year * 12 + 12
    jobs["start_idx"] = [to_idx(y, m, True) for y, m in zip(jobs["start_year"], jobs["start_month"])]
    jobs["end_idx"] = [max(ref_idx, s_) if cur and not pd.isna(s_) else (ref_idx if cur else to_idx(y, m, False))
                       for y, m, cur, s_ in zip(jobs["end_year"], jobs["end_month"], jobs["is_current"], jobs["start_idx"])]
    only_start = jobs["end_idx"].isna() & jobs["start_idx"].notna()
    jobs.loc[only_start, "end_idx"] = jobs.loc[only_start, "start_idx"] + 11
    jobs["duration_months"] = jobs["end_idx"] - jobs["start_idx"] + 1

    def status(r):
        if pd.isna(r["start_idx"]):
            return "no_start_date"
        if r["duration_months"] < 1:
            return "end_before_start"
        if r["start_year"] < 1960 or r["start_year"] > max_year + 1:
            return "year_out_of_range"
        if r["duration_months"] > 12 * 50:
            return "too_long"
        return "ok"
    jobs["date_status"] = jobs.apply(status, axis=1)
    jobs["title_norm"] = jobs["title_raw"].apply(norm_title)
    jobs["company_masked"] = jobs["company_raw"].str.lower().str.contains(r"^company name$|^$", regex=True)
    jobs["company"] = np.where(jobs["company_masked"], "", jobs["company_raw"])
    jobs["title_flag"] = np.select([jobs["title_norm"] == "", jobs["title_norm"].str.split().str.len() > 8],
                                   ["empty_title", "long_title"], default="ok")
    return jobs


def summarize_experience(jobs):
    """One-resume summary (the columns of resume_experience.parquet used by the profile)."""
    n_total = int(len(jobs))
    out = {"n_jobs_total": n_total, "n_jobs_dated": np.nan, "total_experience_months": np.nan,
           "total_experience_years": np.nan, "has_current_job": np.nan, "latest_title": np.nan,
           "latest_title_norm": np.nan, "latest_company": np.nan}
    if n_total == 0:
        out["experience_status"] = "no_jobs_found"
        return out
    valid = jobs[jobs["date_status"] == "ok"]
    if valid.empty:
        out["experience_status"] = "jobs_without_valid_dates"
        return out
    g = valid.sort_values("end_idx", ascending=False)
    months = int(merged_months(g["start_idx"].astype(int), g["end_idx"].astype(int)))
    out.update({"n_jobs_dated": len(g), "total_experience_months": months,
                "total_experience_years": round(months / 12, 1),
                "has_current_job": bool(g["is_current"].any()),
                "latest_title": g.iloc[0]["title_raw"], "latest_title_norm": g.iloc[0]["title_norm"],
                "latest_company": g.iloc[0]["company"], "experience_status": "ok"})
    return out
