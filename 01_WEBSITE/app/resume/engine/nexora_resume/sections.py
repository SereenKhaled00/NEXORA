"""Step 2: split a resume into sections (same rules as notebook 3).

Primary route: the HTML structure (div.section / div.sectiontitle).
Fallback route: heading lines in the PDF text, only for headings seen at least 5 times in the corpus.
"""
import re
import unicodedata

from bs4 import BeautifulSoup

from .text_cleaning import EMAIL, URL, PHONE

SECTION_RULES = [
    ("summary",        r"summary of (qualification|skill)|career summary|professional summary|executive summary"),
    ("certifications", r"certif|licen[sc]|credential|accreditation|clearance"),
    ("education",      r"educat|academic|training|coursework|degree|schooling|professional development|thesis|dissertation"),
    ("experience",     r"experience|employment|work history|career history|professional background|positions? held|work background"),
    ("skills",         r"skill|expertise|competenc|proficienc|strength|qualification|technical|abilit|software|highlight|specialt|knowledge|literacy|value offered|acumen"),
    ("summary",        r"summary|profile|objective|overview|about me|career goal|career focus|statement|introduction"),
    ("accomplishments", r"accomplish|achievement|award|honou?r|distinction|scholarship|presentation|speaking|publication|project|patent"),
    ("languages",      r"language"),
    ("affiliations",   r"affiliation|membership|association|volunteer|community|organization|leadership"),
    ("interests",      r"interest|hobb|activit"),
    ("additional",     r"additional|other|personal|reference|military|miscellaneous|availability"),
]
RULES = [(name, re.compile(rx)) for name, rx in SECTION_RULES]
ALL_SECTIONS = ["summary", "skills", "experience", "education", "certifications", "accomplishments",
                "languages", "affiliations", "interests", "additional", "other"]


def canonical(heading):
    h = re.sub(r"[^a-z& ]+", " ", heading.lower()).strip()
    for name, rx in RULES:
        if rx.search(h):
            return name
    return "other"


def norm_heading(h):
    return re.sub(r"[^a-z& ]+", " ", h.lower()).strip()


def clean_block(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[•●▪·]", "-", text)
    text = re.sub(r"[–—−－]", "-", text)
    text = EMAIL.sub("[EMAIL]", text)
    text = URL.sub("[URL]", text)
    text = PHONE.sub("[PHONE]", text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def parse_html_sections(html):
    soup = BeautifulSoup(html or "", "lxml")
    out = []
    for i, sec in enumerate(soup.select("div.section")):
        title_tag = sec.select_one("div.sectiontitle")
        title = title_tag.get_text(" ", strip=True) if title_tag else ""
        if title_tag:
            title_tag.extract()
        body = clean_block(sec.get_text("\n", strip=True))
        if body or title:
            out.append((i, title, body))
    return out


def parse_pdf_sections(text, known):
    """A heading line is short (<= 45 chars) and equals a known heading."""
    out, cur_head, cur_lines, order = [], None, [], 0
    for line in (text or "").split("\n"):
        key = norm_heading(line.rstrip(": "))
        if key in known and len(line) <= 45:
            if cur_head is not None:
                out.append((order, cur_head, "\n".join(cur_lines).strip()))
                order += 1
            cur_head, cur_lines = line.strip(), []
        elif cur_head is not None and line.strip():
            cur_lines.append(line.strip())
    if cur_head is not None:
        out.append((order, cur_head, "\n".join(cur_lines).strip()))
    return out


def split_sections(html, clean_pdf_text, known_headings):
    """Return (long_rows, header_title, route).

    long_rows: list of dicts (order, heading_raw, section, text, method).
    route: 'html', 'pdf_fallback' or 'none' (no titled section found anywhere).
    """
    rows = []
    for order, title, body in parse_html_sections(html):
        if title == "":
            if order == 0 and body:
                rows.append({"order": order, "heading_raw": "", "section": "header", "text": body, "method": "html"})
            continue
        rows.append({"order": order, "heading_raw": title, "section": canonical(title), "text": body, "method": "html"})
    has_titled_html = any(r["section"] != "header" for r in rows)
    route = "html" if has_titled_html else "none"
    if not has_titled_html:
        for order, head, body in parse_pdf_sections(clean_pdf_text, known_headings):
            rows.append({"order": order, "heading_raw": head, "section": canonical(head), "text": body, "method": "pdf_fallback"})
        if any(r["method"] == "pdf_fallback" for r in rows):
            route = "pdf_fallback"
    header_title = ""
    for r in rows:
        if r["section"] == "header":
            header_title = r["text"].split("\n")[0].strip()
            break
    return rows, header_title, route


def wide_sections(rows):
    """One text per section type (sections of the same type are joined with a new line, in order)."""
    wide = {s: "" for s in ALL_SECTIONS}
    titled = sorted((r for r in rows if r["section"] != "header"), key=lambda r: r["order"])
    for s in ALL_SECTIONS:
        wide[s] = "\n".join(r["text"] for r in titled if r["section"] == s)
    return wide
