
"""NEXORA verified job description source.

Read original job descriptions from the reference
archive without modifying research data or rankings.
"""

from pathlib import Path
from zipfile import ZipFile

import pandas as pd


ARCHIVE_PATH = (
    "data/raw/"
    "NEXORA_Operational_V2_OPTION_B_FINAL_CORRECTED_HANDOFF.zip"
)

ARCHIVE_MEMBER = (
    "05_Operational_V2_Release_Candidate/"
    "02_Inputs/job_profiles_with_esco_onet.csv"
)

RUNTIME_PATH = (
    "data/processed/job_profiles_runtime.csv"
)

IDENTITY_FIELDS = (
    "job_id",
    "title",
    "company_name",
    "location",
    "has_description",
)

SOURCE_FIELDS = (
    *IDENTITY_FIELDS,
    "description",
)


class JobDescriptionSource:
    """Load and validate original job descriptions once."""

    def __init__(self, reference_root):

        from .services import verify_files

        self.root = Path(reference_root).resolve()

        verify_files(
            self.root,
            [ARCHIVE_PATH, RUNTIME_PATH],
        )

        runtime = pd.read_csv(
            self.root / RUNTIME_PATH,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
            usecols=list(IDENTITY_FIELDS),
        )

        if not runtime["job_id"].is_unique:
            raise ValueError(
                "Duplicate runtime job identifiers."
            )

        if runtime["job_id"].str.strip().eq("").any():
            raise ValueError(
                "Empty runtime job identifier."
            )

        expected = {
            row[0]: row[1:]
            for row in runtime[
                list(IDENTITY_FIELDS)
            ].itertuples(index=False, name=None)
        }

        descriptions = {}

        with ZipFile(self.root / ARCHIVE_PATH) as archive:

            matches = [
                name
                for name in archive.namelist()
                if name == ARCHIVE_MEMBER
            ]

            if len(matches) != 1:
                raise ValueError(
                    "Expected one verified job source."
                )

            with archive.open(ARCHIVE_MEMBER) as source:

                chunks = pd.read_csv(
                    source,
                    dtype=str,
                    keep_default_na=False,
                    encoding="utf-8-sig",
                    usecols=list(SOURCE_FIELDS),
                    chunksize=5000,
                )

                for chunk in chunks:

                    rows = chunk[
                        list(SOURCE_FIELDS)
                    ].itertuples(
                        index=False,
                        name=None,
                    )

                    for row in rows:

                        job_id = row[0]
                        metadata = row[1:-1]
                        description = row[-1]

                        if job_id in descriptions:
                            raise ValueError(
                                "Duplicate source job ID."
                            )

                        if job_id not in expected:
                            raise ValueError(
                                "Unexpected source job ID."
                            )

                        if metadata != expected[job_id]:
                            raise ValueError(
                                "Job metadata mismatch: "
                                f"{job_id}"
                            )

                        if (
                            metadata[-1].strip().lower()
                            != "true"
                        ):
                            raise ValueError(
                                "Unexpected description "
                                "availability indicator."
                            )

                        if not description.strip():
                            raise ValueError(
                                "Missing original description: "
                                f"{job_id}"
                            )

                        descriptions[job_id] = description

        if descriptions.keys() != expected.keys():
            raise ValueError(
                "Source and runtime job universe mismatch."
            )

        self._descriptions = descriptions

    def __len__(self):
        """Return the number of verified descriptions."""

        return len(self._descriptions)

    def get_description(self, job_id):
        """Return the original description by exact job ID."""

        if (
            not isinstance(job_id, str)
            or not job_id.strip()
        ):
            raise ValueError(
                "job_id must be a nonempty string."
            )

        if job_id not in self._descriptions:
            raise KeyError("Unknown job identifier.")

        return self._descriptions[job_id]
