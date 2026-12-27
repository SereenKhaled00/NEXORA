
"""NEXORA recommendation services.

Read-only demo results and live recommendation
engine integration.
"""

import csv
import hashlib
import json
import math
from pathlib import Path
from threading import Lock

import pandas as pd

from .ranking_adapter import RankingAdapter, PROFILE_FIELDS
from .score_explanation import build_score_explanation
from .job_description_source import JobDescriptionSource
from .job_details import (
    build_job_details,
    build_recommendation_explanation,
)


DIRECT_PATH = "outputs/direct_recommendations/v1_2"

PROFILE_PATH = (
    "data/processed/resume_profiles_final_v1_2.csv"
)

JOB_PATH = "data/processed/job_profiles_runtime.csv"

CONFIG_PATH = "config/project_config.json"

OUTPUT_NAMES = (
    "direct_recommendations",
    "skill_evidence",
    "resume_status",
)

JOB_FIELDS = (
    "job_id",
    "title",
    "title_normalized",
    "company_name",
    "location",
    "formatted_experience_level",
    "industries",
    "required_skills",
    "gp2_final_onet_soc_code",
    "gp2_final_occupation_title",
)

JOB_DETAIL_FIELDS = (
    *JOB_FIELDS,
    "gp2_mapping_status",
    "esco_mapping_status",
)

FLOAT_FIELDS = {
    "recommendation_score",
    "title_similarity",
    "skill_coverage",
    "smoothed_skill_signal",
}

INT_FIELDS = {
    "rank",
    "matched_skill_count",
    "resume_skill_count",
    "job_skill_count",
    "not_evidenced_skill_count",
    "recommendation_count",
}

LIST_FIELDS = {
    "matched_skill_uris",
    "not_evidenced_skill_uris",
    "matched_skill_names",
    "not_evidenced_skill_names",
}


def read_csv(path, **kwargs):
    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        **kwargs,
    )


def verify_files(root, names):
    """Verify source integrity without modifying files."""

    with (root / "SHA256_MANIFEST.csv").open(
        encoding="utf-8-sig"
    ) as f:
        rows = list(csv.DictReader(f))

    manifest = {
        row["relative_path"]: row
        for row in rows
    }

    if len(manifest) != len(rows):
        raise ValueError("Duplicate manifest paths.")

    for name in names:
        path = root / name
        entry = manifest.get(name)

        if entry is None or not path.is_file():
            raise ValueError(f"Missing source: {name}")

        with path.open("rb") as f:
            digest = hashlib.file_digest(
                f, "sha256"
            ).hexdigest()

        if (
            digest != entry["sha256"].lower()
            or path.stat().st_size != int(entry["size_bytes"])
        ):
            raise ValueError(
                f"Source integrity failure: {name}"
            )


def convert_value(field, value):
    """Convert engine values into JSON-compatible values."""

    if pd.isna(value) or value == "":
        return None

    if field in FLOAT_FIELDS:
        result = float(value)

        if not math.isfinite(result):
            raise ValueError(
                f"Non-finite value: {field}"
            )

        return result

    if field in INT_FIELDS:
        return int(value)

    if field in LIST_FIELDS:
        result = json.loads(value)

        if not isinstance(result, list):
            raise ValueError(
                f"Expected JSON list: {field}"
            )

        return result

    if field == "comparison_available":
        text = str(value).lower()

        if text not in ("true", "false"):
            raise ValueError(
                "Invalid comparison status."
            )

        return text == "true"

    return str(value)


def to_records(frame):
    return [
        {
            field: convert_value(field, value)
            for field, value in row.items()
        }
        for row in frame.to_dict("records")
    ]


class RecommendationService:
    """Provide demo and live recommendation results."""

    def __init__(self, reference_root):

        self.root = Path(reference_root).resolve()
        self._adapter = None
        self._lock = Lock()

        self._description_source = None
        self._description_lock = Lock()

        source_files = [
            CONFIG_PATH,
            PROFILE_PATH,
            JOB_PATH,
        ] + [
            f"{DIRECT_PATH}/{name}.csv"
            for name in OUTPUT_NAMES
        ]

        verify_files(self.root, source_files)

        config = json.loads(
            (self.root / CONFIG_PATH).read_text(
                encoding="utf-8"
            )
        )

        self._score_config = config

        self.release_status = config["release_status"]

        self.resume_processing_version = config[
            "resume_processing_version"
        ]

        if self.resume_processing_version != "v1.2":
            raise ValueError(
                "Unexpected research snapshot."
            )

        profiles = read_csv(
            self.root / PROFILE_PATH,
            usecols=["resume_id"],
        )

        if not profiles["resume_id"].is_unique:
            raise ValueError("Duplicate resume IDs.")

        self._profile_ids = set(profiles["resume_id"])

        jobs = read_csv(
            self.root / JOB_PATH,
            usecols=list(JOB_DETAIL_FIELDS),
        )

        if not jobs["job_id"].is_unique:
            raise ValueError("Duplicate job IDs.")

        self._jobs = jobs.set_index(
            "job_id",
            drop=False,
        )

        self._demo = {
            name: read_csv(
                self.root / DIRECT_PATH / f"{name}.csv"
            )
            for name in OUTPUT_NAMES
        }

    @staticmethod
    def validate_id(resume_id):

        if (
            not isinstance(resume_id, str)
            or not resume_id.strip()
        ):
            raise ValueError(
                "resume_id must be a nonempty string."
            )

    def get_job_details(self, job_id):
        """Return original and enriched job metadata."""

        if (
            not isinstance(job_id, str)
            or not job_id.strip()
        ):
            raise ValueError(
                "job_id must be a nonempty string."
            )

        if job_id not in self._jobs.index:
            raise ValueError(
                f"Unknown job: {job_id}"
            )

        with self._description_lock:

            if self._description_source is None:

                self._description_source = (
                    JobDescriptionSource(self.root)
                )

            source = self._description_source

        job = self._jobs.loc[job_id].to_dict()

        description = source.get_description(job_id)

        original_details = {
            field: convert_value(field, job[field])
            for field in JOB_FIELDS
        }

        enriched_details = build_job_details(
            job,
            description,
        )

        for field, value in enriched_details.items():

            if field not in original_details:

                original_details[field] = value

        return original_details

    def format_results(self, mode, resume_id, results):

        direct = to_records(
            results["direct_recommendations"]
        )

        evidence = to_records(
            results["skill_evidence"]
        )

        statuses = to_records(
            results["resume_status"]
        )

        direct.sort(key=lambda row: row["rank"])
        evidence.sort(key=lambda row: row["rank"])

        direct_keys = [
            (r["resume_id"], r["job_id"], r["rank"])
            for r in direct
        ]

        evidence_keys = [
            (r["resume_id"], r["job_id"], r["rank"])
            for r in evidence
        ]

        if direct_keys != evidence_keys:
            raise ValueError(
                "Recommendation and evidence mismatch."
            )

        if len(statuses) > 1 or (direct and not statuses):
            raise ValueError("Invalid resume status.")

        if statuses:
            if statuses[0]["recommendation_count"] != len(direct):
                raise ValueError(
                    "Recommendation count mismatch."
                )

        for row in direct:

            job_id = row["job_id"]

            if job_id not in self._jobs.index:
                raise ValueError(
                    f"Unknown recommended job: {job_id}"
                )

            row["job_details"] = self.get_job_details(
                job_id
            )

            row["score_breakdown"] = build_score_explanation(
                row,
                self._score_config,
            )

            row["recommendation_explanation"] = (
                build_recommendation_explanation(row)
            )

        return {
            "mode": mode,
            "resume_id": resume_id,
            "release_status": self.release_status,
            "resume_processing_version": (
                self.resume_processing_version
            ),
            "direct_recommendations": direct,
            "skill_evidence": evidence,
            "resume_status": (
                statuses[0] if statuses else None
            ),
        }

    def demo(self, resume_id):
        """Read stored reference recommendations."""

        self.validate_id(resume_id)

        if resume_id not in self._profile_ids:
            raise KeyError("Unknown demo resume ID.")

        results = {
            name: frame.loc[
                frame["resume_id"].eq(resume_id)
            ].copy()
            for name, frame in self._demo.items()
        }

        return self.format_results(
            "demo",
            resume_id,
            results,
        )

    def external(self, profile):
        """Run the original engine on an upstream profile.

        Accepted ESCO skills and occupational evidence
        must be supplied by the trusted resume processor.
        """

        missing = set(PROFILE_FIELDS) - set(profile)

        if missing:
            raise ValueError(
                f"Missing profile fields: {sorted(missing)}"
            )

        self.validate_id(profile["resume_id"])

        raw = profile["esco_skill_uris"]

        if not isinstance(raw, str):
            raise ValueError(
                "ESCO skills must use JSON string format."
            )

        skills = json.loads(raw)

        if not isinstance(skills, list) or any(
            not isinstance(s, str) or not s.strip()
            for s in skills
        ):
            raise ValueError("Invalid ESCO skill list.")

        with self._lock:

            if self._adapter is None:
                self._adapter = RankingAdapter(self.root)

            results = self._adapter.recommend(profile)

        return self.format_results(
            "external",
            profile["resume_id"],
            results,
        )
