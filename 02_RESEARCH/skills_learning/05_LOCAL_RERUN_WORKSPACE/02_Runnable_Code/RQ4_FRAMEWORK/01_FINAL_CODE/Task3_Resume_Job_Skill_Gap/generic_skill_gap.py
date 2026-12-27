"""NEXORA GP2: independent ESCO URI-based Resume–Job Skill Gap component.

Expected inputs are accepted ESCO concept URIs only. Unknown evidence is never
silently converted to a zero-skill profile. Not-evidenced != confirmed absent.
All coverage scores are percentages [0,100]; Jaccard is a proportion [0,1].
This module does NOT select/rank jobs and does NOT edit Recommendation V2.
"""
from __future__ import annotations

from collections import defaultdict
import csv
import re
from pathlib import Path
from typing import Iterable, Mapping

ESCO_URI_RE = re.compile(r"^https?://data\.europa\.eu/esco/skill/[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$")
EVIDENCE_STATUSES = frozenset({"complete", "partial", "unknown"})


def _uri_set(values: Iterable[str] | None, status: str, valid_uris: set[str] | None, role: str) -> set[str] | None:
    if status not in EVIDENCE_STATUSES:
        raise ValueError(f"{role}_evidence_status must be complete, partial, or unknown")
    if status == "unknown":
        if values is not None and list(values):
            raise ValueError(f"{role}: unknown evidence cannot include accepted URI values")
        return None
    if values is None:
        raise ValueError(f"{role}: missing URI list requires evidence_status='unknown'")
    result = set()
    for value in values:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{role}: empty or non-string ESCO URI")
        uri = value.strip()
        if not ESCO_URI_RE.fullmatch(uri):
            raise ValueError(f"{role}: invalid ESCO skill URI {uri!r}")
        if valid_uris is not None and uri not in valid_uris:
            raise ValueError(f"{role}: URI not in approved ESCO reference: {uri!r}")
        result.add(uri)
    return result


def calculate_skill_gap(resume_id, job_id, resume_skill_uris: Iterable[str] | None,
                        job_skill_uris: Iterable[str] | None, *,
                        resume_evidence_status: str = "complete",
                        job_evidence_status: str = "complete",
                        valid_uris: set[str] | None = None) -> dict:
    """Compare observed accepted ESCO skill sets for an arbitrary Resume–Job pair.

    'complete' means input is explicitly declared complete BY THE CALLER.
    A partial snapshot must use 'partial'. Absence of a source profile is 'unknown'.
    No downstream score proves semantic skill correctness.
    """
    r = _uri_set(resume_skill_uris, resume_evidence_status, valid_uris, "resume")
    j = _uri_set(job_skill_uris, job_evidence_status, valid_uris, "job")
    result = {
        "resume_id": str(resume_id), "job_id": str(job_id),
        "resume_evidence_status": resume_evidence_status,
        "job_evidence_status": job_evidence_status,
        "resume_skill_count": None if r is None else len(r),
        "job_skill_count": None if j is None else len(j),
        "matched_skill_count": None, "not_evidenced_skill_count": None,
        "resume_only_skill_count": None,
        "matched_skill_uris": None, "not_evidenced_skill_uris": None,
        "resume_only_skill_uris": None,
        "job_skill_coverage_pct": None,
        "candidate_skill_coverage_pct": None,
        "jaccard_similarity": None,
        "skill_evidence_status": "unknown",
        "interpretation": "unknown",
    }
    if r is None or j is None:
        if r is None and j is None:
            result["skill_evidence_status"] = "unknown_both"
        elif r is None:
            result["skill_evidence_status"] = "unknown_resume"
        else:
            result["skill_evidence_status"] = "unknown_job"
        return result

    matched = sorted(r & j)
    not_evidenced = sorted(j - r)
    resume_only = sorted(r - j)
    union = r | j
    result.update(
        matched_skill_count=len(matched),
        not_evidenced_skill_count=len(not_evidenced),
        resume_only_skill_count=len(resume_only),
        matched_skill_uris=matched,
        not_evidenced_skill_uris=not_evidenced,
        resume_only_skill_uris=resume_only,
        job_skill_coverage_pct=(round(100 * len(matched) / len(j), 4) if j else None),
        candidate_skill_coverage_pct=(round(100 * len(matched) / len(r), 4) if r else None),
        jaccard_similarity=(round(len(matched) / len(union), 6) if union else None),
        skill_evidence_status=("known_complete" if resume_evidence_status == job_evidence_status == "complete" else "observed_partial"),
        interpretation=("complete_input_comparison" if resume_evidence_status == job_evidence_status == "complete" else "provisional_observed_comparison"),
    )
    return result


def evaluate_pairs(pairs: Iterable[dict], resume_profiles: Mapping[str, dict],
                   job_profiles: Mapping[str, dict], valid_uris: set[str] | None = None) -> list[dict]:
    """Evaluate the supplied pairs AS-IS (no candidate retrieval or re-ranking)."""
    seen = set()
    out = []
    for pair in pairs:
        rid, jid = str(pair["resume_id"]), str(pair["job_id"])
        if (rid, jid) in seen:
            raise ValueError(f"Duplicate resume_id–job_id pair: {rid}, {jid}")
        seen.add((rid, jid))
        r = resume_profiles.get(rid, {"uris": None, "evidence_status": "unknown"})
        j = job_profiles.get(jid, {"uris": None, "evidence_status": "unknown"})
        out.append(calculate_skill_gap(
            rid, jid, r.get("uris"), j.get("uris"),
            resume_evidence_status=r.get("evidence_status", "unknown"),
            job_evidence_status=j.get("evidence_status", "unknown"),
            valid_uris=valid_uris,
        ))
    return out


def load_esco_reference(path: str | Path) -> set[str]:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if "conceptUri" not in (reader.fieldnames or []):
            raise ValueError("ESCO reference missing conceptUri")
        uris = {row["conceptUri"].strip() for row in reader if row["conceptUri"] and ESCO_URI_RE.fullmatch(row["conceptUri"].strip())}
    if not uris:
        raise ValueError("ESCO reference contains no valid skill URIs")
    return uris


def load_snapshot_profiles(resume_csv: str | Path, job_csv: str | Path,
                           valid_uris: set[str]) -> tuple[dict, dict, dict]:
    """Read upstream accepted ESCO skill snapshots (read-only) and audit exclusions.

    A listed URI proves *observed extraction*, NOT that all skills were extracted.
    Accordingly profiles from these snapshots are marked 'partial'. Missing IDs
    are treated as unknown, never as empty complete skill sets.
    """
    resumes = defaultdict(set)
    jobs = defaultdict(set)
    audit = defaultdict(int)

    with open(resume_csv, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"resume_id", "final_concept_uri"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Resume snapshot missing columns: {required-set(reader.fieldnames or [])}")
        for row in reader:
            audit["resume_rows"] += 1
            rid, uri = row["resume_id"].strip(), row["final_concept_uri"].strip()
            if not rid or not uri or not ESCO_URI_RE.fullmatch(uri) or uri not in valid_uris:
                audit["resume_invalid_or_missing_rows"] += 1
                continue
            if uri in resumes[rid]:
                audit["resume_duplicate_skill_links"] += 1
            resumes[rid].add(uri)

    with open(job_csv, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"job_id", "conceptUri", "skillType"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Job snapshot missing columns: {required-set(reader.fieldnames or [])}")
        for row in reader:
            audit["job_rows"] += 1
            jid, uri = row["job_id"].strip(), row["conceptUri"].strip()
            if (row["skillType"] or "").strip().casefold() == "digital competence area":
                audit["job_general_digital_area_excluded"] += 1
                continue
            if not jid or not uri or not ESCO_URI_RE.fullmatch(uri) or uri not in valid_uris:
                audit["job_invalid_or_missing_rows"] += 1
                continue
            if uri in jobs[jid]:
                audit["job_duplicate_skill_links"] += 1
            jobs[jid].add(uri)

    rp = {k: {"uris": sorted(v), "evidence_status": "partial"} for k, v in resumes.items()}
    jp = {k: {"uris": sorted(v), "evidence_status": "partial"} for k, v in jobs.items()}
    audit["resume_profiles_with_observed_skills"] = len(rp)
    audit["job_profiles_with_observed_skills"] = len(jp)
    audit["esco_reference_uris"] = len(valid_uris)
    return rp, jp, dict(audit)


SUMMARY_FIELDS = [
    "resume_id", "job_id", "resume_evidence_status", "job_evidence_status",
    "resume_skill_count", "job_skill_count", "matched_skill_count",
    "not_evidenced_skill_count", "resume_only_skill_count",
    "job_skill_coverage_pct", "candidate_skill_coverage_pct",
    "jaccard_similarity", "skill_evidence_status", "interpretation",
    "matched_skill_uris", "not_evidenced_skill_uris", "resume_only_skill_uris",
]


def export_summary(rows: list[dict], path: str | Path):
    import json
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        for result in rows:
            row = {k: (json.dumps(result[k], ensure_ascii=False) if isinstance(result[k], list) else result[k]) for k in SUMMARY_FIELDS}
            writer.writerow(row)


def export_skill_details(rows: list[dict], path: str | Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["resume_id", "job_id", "conceptUri", "skill_status", "interpretation"])
        writer.writeheader()
        for r in rows:
            for status, key in [("matched", "matched_skill_uris"), ("not_evidenced", "not_evidenced_skill_uris")]:
                for uri in r[key] or []:
                    writer.writerow({"resume_id": r["resume_id"], "job_id": r["job_id"], "conceptUri": uri, "skill_status": status, "interpretation": r["interpretation"]})
