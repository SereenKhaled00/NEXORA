"""Step 3: skill extraction (same rules as notebook 4).

Two routes:
  explicit - items listed in the skills section;
  spotted  - vocabulary terms found by a longest-match scan in summary, skills, experience and accomplishments.
The vocabulary is frozen (02_FINAL_DATA/frozen_parameters/skill_vocabulary.csv) so a single resume
gives the same result today and next month.
"""
import re
import unicodedata
from functools import lru_cache

import pandas as pd

from .config import FROZEN

TOKEN = re.compile(r"[a-z0-9][a-z0-9+#.\-/]*[a-z0-9+#]|[a-z0-9+#]")
STOP = set("a an the and or of in on at to for with by from as is are be this that it its my our your their i we you he she they "
           "also very well other etc including include such using use used various several many all any more most".split())

GENERIC = set()
GENERIC |= set("""work working team time life art arts business management service services support data system systems
program programs project projects process processes plan planning report reports sales marketing training learning
development design general office customer client clients company people health care field job position role
production quality safety market food water power energy language languages english communication office""".split())
GENERIC |= set("""skills skill experience professional professionals manager managers procedures responsible operations excellent policies
organization organizations organized managing meetings materials technical personnel documentation reporting maintenance
inventory financial summary highlights accomplishments education qualifications responsibilities duties
effective efficient strong ability including knowledge years year new current present
director directors increase increased solutions solution clients tools tool cost costs positive store stores proficient access phone phones
delivery computer computers technology strategic organizational standards standard results result issues issue needs need levels level
staff employees employee customers customer vendors vendor members member orders order records record files file items item
systems equipment environment environments setting settings analysis analyze analyzed review reviews""".split())

SPOT_COLS = ["skills", "summary", "experience", "accomplishments"]   # section names (notebook: <name>_section)

LEAD = re.compile(r"^(?:proficient|proficiency|skilled|experienced|experience|knowledge|knowledgeable|expertise|expert|strong|excellent|"
                  r"good|great|advanced|basic|working knowledge|familiar|familiarity|ability|able|solid|extensive|demonstrated|proven)"
                  r"(?:\s+(?:in|with|of|at|to|on))?\s+", re.I)
TRAIL = re.compile(r"\s+(?:skills?|abilities|ability|experience|proficiency|knowledge)$", re.I)
JUNK = re.compile(r"company name|\[email\]|\[url\]|\[phone\]|references? (?:available|upon)|available upon|city\b.*state|^\W*$|^\d+$", re.I)


def tokens(text):
    return TOKEN.findall(unicodedata.normalize("NFKC", text).lower())


def norm_skill(text):
    return " ".join(tokens(text))


def split_line(line):
    line = line.strip(" -*•\t")
    if ":" in line:
        head, tail = line.split(":", 1)
        if tail.strip() and len(head.split()) <= 4:
            line = tail
    parts = re.split(r"[,;|]|\s{2,}|\s-\s|\s/\s|•", line)
    return [p.strip(" -.:()[]") for p in parts if p.strip(" -.:()[]")]


def clean_item(item):
    item = LEAD.sub("", item)
    item = TRAIL.sub("", item)
    if JUNK.search(item):
        return None
    n = norm_skill(item)
    words = n.split()
    if not words or len(words) > 6 or len(n) < 2 or len(n) > 60:
        return None
    if all(w in STOP for w in words):
        return None
    # Note: the GENERIC list is NOT applied to explicit skills (the candidate wrote them in the skills
    # section). In notebook 4 the list was still empty when explicit skills were extracted; it is used only
    # to build the vocabulary for the "spotted" route (see build_frozen_parameters.py).
    return n


def explicit_skills(text):
    items = []
    for line in text.split("\n"):
        for part in split_line(line):
            c = clean_item(part)
            if c:
                items.append(c)
    return items


@lru_cache(maxsize=1)
def load_vocab():
    v = pd.read_csv(FROZEN / "skill_vocabulary.csv", keep_default_na=False)
    vocab = dict(zip(v["term"], v["source"]))
    return vocab, max(len(t.split()) for t in vocab)


def spot(text):
    vocab, max_n = load_vocab()
    toks = tokens(text)
    found, i = [], 0
    while i < len(toks):
        hit = None
        for n in range(min(max_n, len(toks) - i), 0, -1):
            cand = " ".join(toks[i:i + n])
            if cand in vocab:
                hit = (cand, n)
                break
        if hit:
            found.append(hit[0])
            i += hit[1]
        else:
            i += 1
    return found


def extract_skills(wide):
    """wide: dict of section texts. Returns the evidence rows and the sorted list of distinct skills."""
    vocab, _ = load_vocab()
    rows = []
    for it in set(explicit_skills(wide.get("skills", "") or "")):
        rows.append({"skill_norm": it, "route": "explicit", "section": "skills", "vocab_type": vocab.get(it, "not_in_vocab")})
    for sec in SPOT_COLS:
        for s in spot(wide.get(sec, "") or ""):
            rows.append({"skill_norm": s, "route": "spotted", "section": sec, "vocab_type": vocab.get(s)})
    skills_list = sorted({r["skill_norm"] for r in rows})
    return rows, skills_list
