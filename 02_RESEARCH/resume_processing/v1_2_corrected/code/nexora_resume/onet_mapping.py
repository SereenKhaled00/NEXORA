"""Step 6: map job titles to O*NET occupations (same stages as notebook 7).

Stages, in order (a title keeps the first accepted decision):
  exact -> exact_official -> exact_team_lookup -> level_stripped -> first_part -> fuzzy
Ambiguous or low-confidence titles are NOT mapped.
"""
import re
import unicodedata
from functools import lru_cache

import numpy as np
import pandas as pd
from rapidfuzz import fuzz, process

from .config import ONET_DIR

LEVEL = re.compile(r"\b(?:senior|junior|sr|jr|lead|principal|trainee|temporary|seasonal|freelance|part time|full time|interim)\b")
SPLIT = re.compile(r"\s*(?:/|&|,|;|\||\band\b|\bor\b)\s*")

SOC_GROUPS = {"11": "Management", "13": "Business and Financial Operations", "15": "Computer and Mathematical", "17": "Architecture and Engineering",
              "19": "Life, Physical, and Social Science", "21": "Community and Social Service", "23": "Legal", "25": "Educational Instruction and Library",
              "27": "Arts, Design, Entertainment, Sports, and Media", "29": "Healthcare Practitioners and Technical", "31": "Healthcare Support",
              "33": "Protective Service", "35": "Food Preparation and Serving Related", "37": "Building and Grounds Cleaning and Maintenance",
              "39": "Personal Care and Service", "41": "Sales and Related", "43": "Office and Administrative Support", "45": "Farming, Fishing, and Forestry",
              "47": "Construction and Extraction", "49": "Installation, Maintenance, and Repair", "51": "Production", "53": "Transportation and Material Moving",
              "55": "Military Specific"}


def norm_title(t):
    t = unicodedata.normalize("NFKC", str(t) if pd.notna(t) else "").lower()
    t = re.sub(r"[^a-z0-9+#&/ ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def stem(w):
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")) else w


def key(t):
    return " ".join(stem(w) for w in re.sub(r"[/&]", " ", norm_title(t)).split())


def team_normalize(title):
    if pd.isna(title):
        return ""
    title = str(title).lower().strip()
    title = title.replace("c++", "cpp").replace("c#", "csharp").replace(".net", "dotnet").replace("&", " and ")
    title = re.sub(r"[-_/]", " ", title)
    title = re.sub(r"[^a-z0-9\s]", " ", title)
    return re.sub(r"\s+", " ", title).strip()


def strip_levels(t):
    return re.sub(r"\s+", " ", LEVEL.sub(" ", t)).strip()


def _overlap(a, b):
    sa, sb = set(a.split()), set(b.split())
    return len(sa & sb) / len(sa | sb)


class OnetMapper:
    def __init__(self):
        occ = pd.read_csv(ONET_DIR / "clean_occupation_data.csv", usecols=["O*NET-SOC Code", "Title"])
        alt = pd.read_csv(ONET_DIR / "clean_job_titles_data.csv", usecols=["O*NET-SOC Code", "Title", "Job Title", "Short Title"])
        zones = pd.read_csv(ONET_DIR / "clean_job_zones_data.csv", usecols=["O*NET-SOC Code", "Job Zone"])
        team_unique = pd.read_csv(ONET_DIR / "Integration" / "onet_unique_job_title_lookup.csv")
        team_ambiguous = pd.read_csv(ONET_DIR / "Integration" / "onet_ambiguous_job_title_lookup.csv")
        self.valid_soc = set(occ["O*NET-SOC Code"])
        official = occ.rename(columns={"O*NET-SOC Code": "soc", "Title": "official"}).assign(alias=lambda d: d["official"], kind="official")
        alt = alt.rename(columns={"O*NET-SOC Code": "soc", "Title": "official"})
        alt_main = alt.assign(alias=alt["Job Title"].astype(str).str.replace(r"\(.*?\)", "", regex=True), kind="alternate")
        alt_short = alt[alt["Short Title"].notna()].assign(alias=lambda d: d["Short Title"], kind="short")
        names = pd.concat([official[["soc", "official", "alias", "kind"]], alt_main[["soc", "official", "alias", "kind"]],
                           alt_short[["soc", "official", "alias", "kind"]]], ignore_index=True)
        names["key"] = names["alias"].map(key)
        names = names[names["key"] != ""].drop_duplicates(["soc", "key"]).reset_index(drop=True)
        n_soc = names.groupby("key")["soc"].nunique().rename("n_soc")
        names = names.merge(n_soc, on="key")
        self.unique_names = names[names["n_soc"] == 1].set_index("key")
        amb = names[names["n_soc"] > 1]
        self.official_owner = (amb[amb["kind"] == "official"].groupby("key").filter(lambda g: g["soc"].nunique() == 1)
                               .drop_duplicates("key").set_index("key"))
        self.candidates = amb.groupby("key")["official"].agg(lambda s: " | ".join(sorted(set(s))[:3]))
        self.team_u = team_unique.drop_duplicates("normalized_job_title").set_index("normalized_job_title")
        self.team_cand_socs = team_ambiguous.groupby("normalized_job_title")["onet_soc_code"].agg(lambda x: sorted(set(x))).to_dict()
        self.zone = zones.drop_duplicates("O*NET-SOC Code").set_index("O*NET-SOC Code")["Job Zone"]
        self.choices = self.unique_names.index.to_numpy()
        self.choice_soc = self.unique_names["soc"].to_numpy()
        self._cache = {}

    # -- helpers -------------------------------------------------------------------------
    def _plausible(self, k, official_title):
        if len(k.split()) > 1:
            return True
        heads = {w[:5] for w in key(official_title).split()}
        return k[:5] in heads

    def _lookup_exact(self, k):
        if k in self.unique_names.index:
            r = self.unique_names.loc[k]
            if not self._plausible(k, r["official"]):
                return None
            return r["soc"], r["official"]
        return None

    @staticmethod
    def _acc(soc, off, method, score, margin, part=""):
        return {"status": "accepted", "soc": soc, "official": off, "method": method, "score": score,
                "margin": margin, "part_used": part, "candidates": ""}

    def map_title(self, title_norm, raw_title=None):
        """Decision for one normalized title. raw_title is used only by the team lookup normalizer."""
        ck = (title_norm, raw_title)
        if ck not in self._cache:
            self._cache[ck] = self._map(title_norm, raw_title if raw_title is not None else title_norm)
        return self._cache[ck]

    def _map(self, title_norm, raw):
        res = {"status": "", "soc": "", "official": "", "method": "", "score": np.nan, "margin": np.nan, "part_used": "", "candidates": ""}
        if not title_norm:
            return {**res, "status": "no_title", "method": "none"}
        k = key(title_norm)
        hit = self._lookup_exact(k)
        if hit:
            return self._acc(hit[0], hit[1], "exact", 100.0, 100.0)
        # official owner / ambiguous
        if k in self.official_owner.index:
            return self._acc(self.official_owner.at[k, "soc"], self.official_owner.at[k, "official"], "exact_official", 100.0, 100.0)
        if k in self.candidates.index:
            res.update({"status": "ambiguous", "method": "exact_ambiguous", "candidates": self.candidates[k]})
        # team lookup: only titles with no decision at all
        if res["status"] == "":
            tk = team_normalize(raw)
            if tk in self.team_u.index:
                r = self.team_u.loc[tk]
                if self._plausible(key(tk), r["official_occupation_title"]):
                    return self._acc(r["onet_soc_code"], r["official_occupation_title"], "exact_team_lookup", 100.0, 100.0)
        # level words removed
        t = strip_levels(title_norm)
        if t and t != title_norm:
            hit = self._lookup_exact(key(t))
            if hit:
                return self._acc(hit[0], hit[1], "level_stripped", 97.0, 100.0, t)
        # first matching part of a compound title
        parts = [p for p in SPLIT.split(title_norm) if p]
        if len(parts) >= 2:
            for p in parts:
                hit = self._lookup_exact(key(p)) or self._lookup_exact(key(strip_levels(p)))
                if hit:
                    return self._acc(hit[0], hit[1], "first_part", 95.0, 100.0, p)
        # fuzzy
        if len(k) >= 6:
            row = process.cdist([k], self.choices, scorer=fuzz.token_sort_ratio, score_cutoff=90, dtype=np.uint8)[0]
            idx = np.nonzero(row)[0]
            if len(idx):
                best = {}
                for j in idx:
                    c = self.choice_soc[j]
                    if row[j] > best.get(c, (0, 0))[0]:
                        best[c] = (int(row[j]), j)
                ranked = sorted(best.items(), key=lambda kv: -kv[1][0])[:2]
                soc1, (s1, j1) = ranked[0]
                s2 = ranked[1][1][0] if len(ranked) > 1 else 0
                off = self.unique_names.iloc[j1]["official"]
                shares_word = len(set(k.split()) & set(key(off).split())) > 0
                if s1 >= 92 and (s1 - s2) >= 3 and _overlap(k, self.choices[j1]) >= 0.6 and shares_word:
                    return self._acc(soc1, off, "fuzzy", float(s1), float(s1 - s2), self.choices[j1])
                return {**res, "status": "rejected_low_confidence", "method": "fuzzy_rejected",
                        "candidates": f"{self.choices[j1]} ({s1})"}
        if res["status"] == "":
            res.update({"status": "unmapped", "method": "none"})
        return res

    def decision(self, title_norm, raw_title=None):
        d = self.map_title(title_norm, raw_title)
        d = dict(d)
        d["mapping_accepted"] = d["status"] == "accepted"
        d["job_zone"] = self.zone.get(d["soc"], np.nan) if d["mapping_accepted"] else np.nan
        return d

    # -- resume level ---------------------------------------------------------------------
    def _pick(self, title):
        t = norm_title(title)
        d = self.decision(t, title) if t else None
        if d and d["mapping_accepted"]:
            return d["soc"], d["official"], d["job_zone"], t
        return None, None, None, t

    def _one_family(self, title):
        cs = self.team_cand_socs.get(team_normalize(title))
        return cs[0][:2] if cs and len({c[:2] for c in cs}) == 1 else None

    def resume_occupation(self, jobs, header_title, latest_title_norm):
        """Primary occupation and family of one resume. jobs: DataFrame from experience.build_jobs (may be empty)."""
        decided = []
        if len(jobs):
            for r in jobs.itertuples():
                d = self.decision(r.title_norm, r.title_raw)
                decided.append((r, d))
        acc = [(r, d) for r, d in decided if d["mapping_accepted"]]
        h_soc, h_off, h_zone, h_norm = self._pick(header_title)
        l_soc, l_off, l_zone, l_norm = self._pick(latest_title_norm if isinstance(latest_title_norm, str) else "")
        if l_soc:
            p = (l_soc, l_off, l_zone, "latest_job")
        elif h_soc:
            p = (h_soc, h_off, h_zone, "header_title")
        elif acc:
            socs = pd.Series([d["soc"] for _, d in acc])
            top = socs.value_counts().index[0]
            first = next(d for _, d in acc if d["soc"] == top)
            p = (top, first["official"], first["job_zone"], "most_frequent_job")
        else:
            p = (None, None, None, "none")
        if p[0]:
            grp, grp_src = p[0][:2], "from_occupation"
        else:
            grp, grp_src = None, "none"
            raw_titles = list(jobs.sort_values("job_order")["title_raw"]) if len(jobs) else []
            for t_ in raw_titles + [header_title]:
                grp = self._one_family(t_)
                if grp:
                    grp_src = "ambiguous_title_one_family"
                    break
        return {"primary_onet_soc": p[0], "primary_onet_title": p[1], "primary_job_zone": p[2], "occupation_source": p[3],
                "distinct_onet_socs": " | ".join(sorted({d["soc"] for _, d in acc})),
                "n_jobs_mapped": len(acc),
                "share_jobs_mapped": round(len(acc) / len(decided), 3) if decided else np.nan,
                "primary_onet_group": grp, "primary_onet_group_title": SOC_GROUPS.get(grp), "group_source": grp_src}


@lru_cache(maxsize=1)
def get_onet_mapper():
    return OnetMapper()
