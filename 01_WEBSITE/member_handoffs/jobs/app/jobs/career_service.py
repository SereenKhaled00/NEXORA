
"""NEXORA career exploration service."""

import hashlib
import importlib
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

from .ranking_adapter import (
    PROFILE_FIELDS,
    load_research_package,
)

from .services import (
    RecommendationService,
    JOB_FIELDS,
    JOB_PATH,
    read_csv,
    verify_files,
)


CAREER_PATH = "outputs/related_occupations/v1_2"

ARCHIVE_PATH = (
    "data/raw/"
    "NEXORA_Operational_V2_OPTION_B_FINAL_CORRECTED_HANDOFF.zip"
)

ONET_PATH = "data/reference/related_occupations_master.csv"

CAREER_PROFILE_FIELDS = (
    *PROFILE_FIELDS,
    "primary_onet_soc",
)

CAREER_INT_FIELDS = {
    "rank",
    "job_opportunity_rank",
    "opportunity_count",
    "direct_candidates_skipped_before_stop",
}


def career_records(frame):

    records = []

    for record in frame.to_dict("records"):

        row = {}

        for field, value in record.items():

            if pd.isna(value) or value == "":
                row[field] = None

            elif field in CAREER_INT_FIELDS:
                row[field] = int(value)

            elif field == "eligibility_verified":

                if str(value).lower() != "false":
                    raise ValueError(
                        "Unexpected eligibility claim."
                    )

                row[field] = False

            else:
                row[field] = str(value)

        records.append(row)

    return records


class CareerService:
    """Provide exploratory career opportunities."""

    def __init__(
        self,
        reference_root,
        recommendation_service=None,
    ):

        self.root = Path(reference_root).resolve()

        self.recommendations = (
            recommendation_service
            if recommendation_service is not None
            else RecommendationService(self.root)
        )

        if self.recommendations.root != self.root:
            raise ValueError(
                "Research snapshots do not match."
            )

        verify_files(
            self.root,
            [
                ARCHIVE_PATH,
                ONET_PATH,
                JOB_PATH,
                f"{CAREER_PATH}/career_opportunities.csv",
                f"{CAREER_PATH}/career_status.csv",
            ],
        )

        previous_setting = sys.dont_write_bytecode
        sys.dont_write_bytecode = True

        try:

            package = load_research_package(self.root)

            self._career = importlib.import_module(
                f"{package}.related_occupations"
            )

        finally:

            sys.dont_write_bytecode = previous_setting

        with zipfile.ZipFile(
            self.root / ARCHIVE_PATH
        ) as archive:

            raw = archive.read(
                self._career.PREFIX
                + "02_Inputs/"
                + "nexora_related_occupation_job_opportunities_edit.csv"
            )

        if (
            hashlib.sha256(raw).hexdigest()
            != self._career.SOURCE_HASH
        ):
            raise ValueError(
                "Career source integrity failure."
            )

        if (
            self._career.sha(self.root / ONET_PATH)
            != self._career.REFERENCE_HASH
        ):
            raise ValueError(
                "ONET reference integrity failure."
            )

        self._opportunities = read_csv(
            io.BytesIO(raw)
        )

        if len(self._opportunities) != 78867:
            raise ValueError(
                "Unexpected career source size."
            )

        self._demo = read_csv(
            self.root
            / CAREER_PATH
            / "career_opportunities.csv"
        )

        self._status = read_csv(
            self.root
            / CAREER_PATH
            / "career_status.csv"
        )

        if not self._status["resume_id"].is_unique:
            raise ValueError(
                "Duplicate career status IDs."
            )

        jobs = read_csv(
            self.root / JOB_PATH,
            usecols=list(JOB_FIELDS),
        )

        if not jobs["job_id"].is_unique:
            raise ValueError("Duplicate job IDs.")

        self._jobs = jobs.set_index(
            "job_id",
            drop=False,
        )

    def format_results(
        self,
        direct,
        opportunities,
        status,
    ):

        resume_id = direct["resume_id"]

        rows = career_records(opportunities)
        statuses = career_records(status)

        rows.sort(key=lambda row: row["rank"])

        direct_ids = {
            row["job_id"]
            for row in direct["direct_recommendations"]
        }

        career_ids = [
            row["job_id"]
            for row in rows
        ]

        if len(career_ids) != len(set(career_ids)):
            raise ValueError(
                "Duplicate career opportunities."
            )

        if direct_ids.intersection(career_ids):
            raise ValueError(
                "Direct and career overlap."
            )

        if len(rows) > self._career.POLICY["top_k"]:
            raise ValueError(
                "Career opportunity limit exceeded."
            )

        if [r["rank"] for r in rows] != list(
            range(1, len(rows) + 1)
        ):
            raise ValueError("Invalid career ranks.")

        if len(statuses) > 1 or (rows and not statuses):
            raise ValueError(
                "Invalid career status."
            )

        if statuses:

            if statuses[0]["resume_id"] != resume_id:
                raise ValueError(
                    "Career resume mismatch."
                )

            if statuses[0]["opportunity_count"] != len(rows):
                raise ValueError(
                    "Career count mismatch."
                )

        for row in rows:

            if row["resume_id"] != resume_id:
                raise ValueError(
                    "Career resume mismatch."
                )

            if row["eligibility_verified"] is not False:
                raise ValueError(
                    "Invalid career eligibility."
                )

            if (
                row["recommendation_type"]
                != "exploratory_career_transition"
            ):
                raise ValueError(
                    "Invalid career classification."
                )

            if row["relatedness_tier"] not in self._career.TIERS:
                raise ValueError(
                    "Invalid relatedness tier."
                )

            job_id = row["job_id"]

            if job_id not in self._jobs.index:
                raise ValueError(
                    "Unknown career job ID."
                )

            row["job_details"] = (
                self.recommendations.get_job_details(
                    job_id
                )
            )

        if not statuses:

            state = "not_eligible_under_career_policy"

        elif rows:

            state = "opportunities_available"

        else:

            state = "no_opportunities_found"

        return {
            "mode": direct["mode"],
            "resume_id": resume_id,
            "release_status": direct["release_status"],
            "resume_processing_version": (
                direct["resume_processing_version"]
            ),
            "career_opportunities": rows,
            "career_status": (
                statuses[0] if statuses else None
            ),
            "career_state": state,
            "eligibility_verified": False,
        }

    def demo(self, resume_id):
        return self.demo_bundle(resume_id)["careers"]

    def demo_bundle(self, resume_id):

        direct = self.recommendations.demo(resume_id)

        rows = self._demo.loc[
            self._demo["resume_id"].eq(resume_id)
        ].copy()

        status = self._status.loc[
            self._status["resume_id"].eq(resume_id)
        ].copy()

        return {
            "jobs": direct,
            "careers": self.format_results(
                direct, rows, status
            ),
        }

    def external(self, profile):
        return self.external_bundle(profile)["careers"]

    def external_bundle(self, profile):
        """Use trusted upstream occupational evidence."""

        missing = set(CAREER_PROFILE_FIELDS) - set(profile)

        if missing:
            raise ValueError(
                f"Missing profile fields: {sorted(missing)}"
            )

        if any(
            not isinstance(profile[field], str)
            for field in CAREER_PROFILE_FIELDS
        ):
            raise ValueError(
                "Expected original string-format profile fields."
            )

        direct = self.recommendations.external(profile)

        profiles = pd.DataFrame(
            [
                {
                    field: profile[field]
                    for field in CAREER_PROFILE_FIELDS
                }
            ]
        )

        direct_pairs = pd.DataFrame(
            [
                {
                    "resume_id": row["resume_id"],
                    "job_id": row["job_id"],
                }
                for row in direct["direct_recommendations"]
            ],
            columns=["resume_id", "job_id"],
        )

        rows, status = self._career.generate(
            profiles,
            self._opportunities,
            direct_pairs,
        )

        return {
            "jobs": direct,
            "careers": self.format_results(
                direct, rows, status
            ),
        }

