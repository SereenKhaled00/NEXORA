"""Step 5: map normalized skill strings to ESCO concepts (same stages as notebook 6).

Stages, in order. Only 'accepted' results are used downstream; nothing is guessed.
  1. exact match on a name that belongs to ONE ESCO skill (preferred, alternative or hidden label)
  2. blocklist (short names that mean something else in a resume, e.g. POS) -> not mapped
  3. ambiguous names: accepted only if the name is the PREFERRED label of exactly one skill
  4. plural/singular variant that is the preferred label of exactly one skill
  5. curated bridge list (reference/skill_bridge.csv)
  6. fuzzy match (rapidfuzz ratio >= 92, margin >= 3 over the runner-up, same digits, stem overlap >= 0.6)
"""
import re
from functools import lru_cache

import numpy as np
import pandas as pd
from rapidfuzz import fuzz, process

from .config import ESCO_DIR, REF
from .skills import norm_skill

DIGITS = re.compile(r"\d+")


def _variants(t):
    v = set()
    if t.endswith("es"):
        v.add(t[:-2])
    if t.endswith("s"):
        v.add(t[:-1])
    v.add(t + "s")
    return v - {t}


def _stem_overlap(a, b):
    sa, sb = {w.rstrip("s") for w in a.split()}, {w.rstrip("s") for w in b.split()}
    return len(sa & sb) / len(sa | sb)


class EscoMapper:
    def __init__(self):
        esco_skills = pd.read_csv(ESCO_DIR / "Skills_output/clean_skills.csv",
                                  usecols=["conceptUri", "preferredLabel", "skillType", "reuseLevel"])
        alias_raw = pd.read_csv(ESCO_DIR / "Skills_output/skill_alias_lookup.csv",
                                usecols=["conceptUri", "canonical_skill", "skillType", "reuseLevel", "alias", "alias_type"])
        alias = alias_raw.assign(alias_norm=alias_raw["alias"].map(norm_skill))
        alias = alias[alias["alias_norm"] != ""].drop_duplicates(["conceptUri", "alias_norm"]).reset_index(drop=True)
        n_concepts = alias.groupby("alias_norm")["conceptUri"].nunique().rename("n_concepts")
        alias = alias.merge(n_concepts, on="alias_norm")
        self.unique_alias = alias[alias["n_concepts"] == 1].set_index("alias_norm")
        ambiguous = alias[alias["n_concepts"] > 1]
        self.amb_names = set(ambiguous["alias_norm"])
        self.pref_owner = (ambiguous[ambiguous["alias_type"] == "preferred"]
                           .groupby("alias_norm").filter(lambda g: g["conceptUri"].nunique() == 1)
                           .drop_duplicates("alias_norm").set_index("alias_norm"))
        self.amb_candidates = (ambiguous.groupby("alias_norm")["canonical_skill"]
                               .agg(lambda s: " | ".join(sorted(set(s))[:3])))
        self.preferred_names = self.unique_alias[self.unique_alias["alias_type"] == "preferred"]
        self.valid_uris = set(esco_skills["conceptUri"])
        self.pref = (esco_skills.assign(label_norm=esco_skills["preferredLabel"].map(norm_skill))
                     .drop_duplicates("label_norm").set_index("label_norm"))
        bl = pd.read_csv(REF / "skill_blocklist.csv")
        self.blocklist = set(bl["skill_norm"].map(norm_skill))
        bridge = pd.read_csv(REF / "skill_bridge.csv")
        bridge["skill_norm"] = bridge["skill_norm"].map(norm_skill)
        bridge = bridge[bridge["esco_preferred_label"].map(norm_skill).isin(self.pref.index)]
        self.bridge = {r.skill_norm: norm_skill(r.esco_preferred_label) for r in bridge.itertuples()}
        self.choices = self.unique_alias.index.to_numpy()
        self.choice_concept = self.unique_alias["conceptUri"].to_numpy()
        self.meta = (self.unique_alias.reset_index().drop_duplicates("conceptUri")
                     .set_index("conceptUri")[["canonical_skill", "skillType", "reuseLevel"]])
        self._cache = {}

    def _accepted(self, uri, canonical, method, score, how):
        return {"status": "accepted", "conceptUri": uri, "canonical_skill": canonical, "method": method,
                "score": score, "alias_type": how, "candidates": ""}

    def map(self, skill_norm):
        if skill_norm not in self._cache:
            self._cache[skill_norm] = self._map(skill_norm)
        return self._cache[skill_norm]

    def _map(self, s):
        res = {"status": "", "conceptUri": None, "canonical_skill": None, "method": "", "score": np.nan,
               "alias_type": None, "candidates": ""}
        # 1) exact on a name owned by one concept
        if s in self.unique_alias.index:
            r = self.unique_alias.loc[s]
            res = self._accepted(r["conceptUri"], r["canonical_skill"], "exact", 100.0, r["alias_type"])
        # 2) blocklist
        if s in self.blocklist:
            res = {"status": "blocked_ambiguous", "conceptUri": None, "canonical_skill": None, "method": "blocklist",
                   "score": np.nan, "alias_type": None, "candidates": ""}
        # 3) ambiguous names (only while still open)
        if res["status"] == "" and s in self.amb_names:
            if s in self.pref_owner.index:
                r = self.pref_owner.loc[s]
                res = self._accepted(r["conceptUri"], r["canonical_skill"], "exact_preferred", 100.0, "preferred")
            else:
                res["status"], res["method"] = "ambiguous", "exact_ambiguous"
            res["candidates"] = self.amb_candidates.get(s, "")
        # 4) plural / singular
        if res["status"] == "" and len(s) >= 5:
            hits = [v for v in _variants(s) if v in self.preferred_names.index]
            if len(hits) == 1:
                r = self.preferred_names.loc[hits[0]]
                res = self._accepted(r["conceptUri"], r["canonical_skill"], "plural_singular", 98.0, "plural:" + hits[0])
        # 5) curated bridge (also overrides blocked / ambiguous, as in notebook 6)
        if res["status"] != "accepted" and s in self.bridge:
            r = self.pref.loc[self.bridge[s]]
            res = self._accepted(r["conceptUri"], r["preferredLabel"], "curated_bridge", 100.0, "bridge")
        # 6) fuzzy (only still-open, long, multi-word skills)
        if res["status"] == "" and len(s) >= 6 and " " in s:
            row = process.cdist([s], self.choices, scorer=fuzz.ratio, score_cutoff=90, dtype=np.uint8)[0]
            idx = np.nonzero(row)[0]
            if len(idx):
                best = {}
                for j in idx:
                    c = self.choice_concept[j]
                    if row[j] > best.get(c, (0, 0))[0]:
                        best[c] = (int(row[j]), j)
                ranked = sorted(best.items(), key=lambda kv: -kv[1][0])[:2]
                c1, (s1, j1) = ranked[0]
                s2 = ranked[1][1][0] if len(ranked) > 1 else 0
                same_digits = DIGITS.findall(s) == DIGITS.findall(self.choices[j1])
                if s1 >= 92 and (s1 - s2) >= 3 and same_digits and _stem_overlap(s, self.choices[j1]) >= 0.6:
                    res = self._accepted(c1, self.meta.loc[c1, "canonical_skill"], "fuzzy", float(s1), "fuzzy:" + self.choices[j1])
                else:
                    res = {"status": "rejected_low_confidence", "conceptUri": None, "canonical_skill": None,
                           "method": "fuzzy_rejected", "score": np.nan, "alias_type": None,
                           "candidates": f"{self.choices[j1]} ({s1})"}
        if res["status"] == "":
            res["status"], res["method"] = "unmapped", "none"
        return res

    def map_resume(self, skills_list):
        """Accepted ESCO skills of one resume, sorted by official name. Also returns the decision for every skill."""
        decisions = {s: self.map(s) for s in skills_list}
        seen, out = set(), []
        for s, d in decisions.items():
            if d["status"] == "accepted" and d["conceptUri"] not in seen:
                seen.add(d["conceptUri"])
                out.append({"conceptUri": d["conceptUri"], "canonical_skill": d["canonical_skill"],
                            "matched_from": s, "method": d["method"], "score": d["score"]})
        out.sort(key=lambda r: r["canonical_skill"])
        return out, decisions


@lru_cache(maxsize=1)
def get_esco_mapper():
    return EscoMapper()
