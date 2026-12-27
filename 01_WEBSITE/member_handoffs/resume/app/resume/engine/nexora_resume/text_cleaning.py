"""Step 1: Raw resume text -> cleaned text (same rules as notebook 2)."""
import re
import unicodedata

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"(?:https?://|www\.)\S+|\b(?:linkedin|github)\.com/\S+", re.I)
# Phones need 10+ digits, so years and date ranges such as 2013-2015 are not touched
PHONE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]*)?\(?\d{3}\)?[\s.-]*\d{3}[\s.-]*\d{4}(?!\d)")


def is_empty(s):
    return not isinstance(s, str) or s.strip() == ""


def mask_contacts(text):
    text, n_email = EMAIL.subn(" [EMAIL] ", text)
    text, n_url = URL.subn(" [URL] ", text)
    text, n_phone = PHONE.subn(" [PHONE] ", text)
    return text, n_email, n_url, n_phone


def basic_clean(text, keep_lines=False):
    text = unicodedata.normalize("NFKC", text or "")
    text = re.sub(r"[•●▪‣·]", " - ", text)
    text = re.sub(r"[–—−－]", "-", text)
    text = re.sub(r"[​-‏﻿\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    if keep_lines:
        text = re.sub(r"[ \t\r\f]+", " ", text)
        text = re.sub(r" ?\n ?", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
    else:
        text = re.sub(r"\s+", " ", text)
    return text.strip()


TECH = {"c++": "cplusplus", "c#": "csharp", ".net": "dotnet", "node.js": "nodejs",
        "asp.net": "aspdotnet", "vb.net": "vbdotnet", "f#": "fsharp", "react.js": "reactjs",
        "vue.js": "vuejs", "angular.js": "angularjs", "d3.js": "dthreejs"}
TECH_RE = re.compile("|".join(re.escape(k) + r"(?![\w+#])" for k in sorted(TECH, key=len, reverse=True)))
BACK = {v: k for k, v in TECH.items()}


def normalize(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def model_text(text):
    t = normalize(text)
    t = TECH_RE.sub(lambda m: " " + TECH[m.group(0)] + " ", t)
    t = re.sub(r"\[(email|url|phone)\]", " ", t)
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return " ".join(BACK.get(w, w) for w in t.split())


def process(text, keep_lines):
    """clean text, normalized text, model text, and the number of masked contacts"""
    clean = basic_clean(text, keep_lines=keep_lines)
    clean, e, u, p = mask_contacts(clean)
    clean = basic_clean(clean, keep_lines=keep_lines)
    return clean, normalize(clean), model_text(clean), e, u, p


def choose_source(csv_text, pdf_text):
    """CSV is the main source; PDF text is the fallback; 'none' means the resume is unusable."""
    csv_empty, pdf_empty = is_empty(csv_text), is_empty(pdf_text)
    if not csv_empty:
        return "csv"
    return "pdf_fallback" if not pdf_empty else "none"
