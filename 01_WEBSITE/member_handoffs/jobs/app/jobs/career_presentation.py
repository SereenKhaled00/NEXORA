

"""Presentation adapter for verified ONET career opportunities."""

import csv
from pathlib import Path

from .services import verify_files


ONET_REFERENCE = (
    "data/reference/related_occupations_master.csv"
)

RESUME_TITLE_REFERENCE = (
    "data/corrected_resumes/resume_onet_titles.csv"
)

REQUIRED_COLUMNS = {
    "O*NET-SOC Code",
    "Official Occupation Title",
    "Related O*NET-SOC Code",
    "Official Related Occupation Title",
    "Relatedness Tier",
    "Relatedness Index",
}

RESUME_TITLE_COLUMNS = {
    "primary_onet_soc",
    "primary_onet_title",
}


class CareerPresentation:

    def __init__(self, reference_root):

        self.root = Path(reference_root).resolve()

        verify_files(
            self.root,
            [
                ONET_REFERENCE,
                RESUME_TITLE_REFERENCE,
            ],
        )

        self._titles = {}
        self._title_sources = {}
        self._relationships = set()

        self._load_relationship_reference()
        self._load_supplementary_titles()

    def _load_relationship_reference(self):

        with (self.root / ONET_REFERENCE).open(
            encoding="utf-8-sig",
            newline="",
        ) as source:

            reader = csv.DictReader(source)

            if not REQUIRED_COLUMNS.issubset(
                set(reader.fieldnames or [])
            ):
                raise ValueError(
                    "Invalid ONET reference schema."
                )

            for row in reader:

                primary = row["O*NET-SOC Code"].strip()

                related = row[
                    "Related O*NET-SOC Code"
                ].strip()

                tier = row["Relatedness Tier"].strip()

                self._register_title(
                    primary,
                    row["Official Occupation Title"].strip(),
                    ONET_REFERENCE,
                )

                self._register_title(
                    related,
                    row[
                        "Official Related Occupation Title"
                    ].strip(),
                    ONET_REFERENCE,
                )

                if not tier:
                    raise ValueError(
                        "Missing relationship tier."
                    )

                self._relationships.add(
                    (primary, related, tier)
                )

        if not self._relationships:
            raise ValueError(
                "Empty ONET relationship reference."
            )

    def _load_supplementary_titles(self):
        """Recover missing labels without adding relationships."""

        reference_codes = set(self._titles)

        with (self.root / RESUME_TITLE_REFERENCE).open(
            encoding="utf-8-sig",
            newline="",
        ) as source:

            reader = csv.DictReader(source)

            if not RESUME_TITLE_COLUMNS.issubset(
                set(reader.fieldnames or [])
            ):
                raise ValueError(
                    "Invalid resume occupation title schema."
                )

            for row in reader:

                code = (
                    row["primary_onet_soc"] or ""
                ).strip()

                title = (
                    row["primary_onet_title"] or ""
                ).strip()

                if not code or not title:
                    continue

                # The ONET relationship reference takes priority.
                if code in reference_codes:
                    continue

                self._register_title(
                    code,
                    title,
                    RESUME_TITLE_REFERENCE,
                )

    def _register_title(self, code, title, source):

        if not code or not title:
            raise ValueError(
                "Missing official occupational evidence."
            )

        previous = self._titles.get(code)

        if previous is not None:

            if previous.casefold() != title.casefold():
                raise ValueError(
                    f"Conflicting ONET titles for {code}."
                )

            return

        self._titles[code] = title
        self._title_sources[code] = source

    def occupation_title(self, code):

        return self._titles.get(code)

    def occupation_title_source(self, code):

        return self._title_sources.get(code)

    def build(
        self,
        result,
        accepted_primary_code=None,
    ):

        rows = result["career_opportunities"]
        status = result["career_status"]
        state = result["career_state"]

        if result["eligibility_verified"] is not False:
            raise ValueError(
                "Unexpected eligibility claim."
            )

        if state not in {
            "opportunities_available",
            "no_opportunities_found",
            "not_eligible_under_career_policy",
        }:
            raise ValueError(
                "Unknown career state."
            )

        expected_state = (
            "opportunities_available"
            if rows
            else (
                "no_opportunities_found"
                if status is not None
                else "not_eligible_under_career_policy"
            )
        )

        if state != expected_state:
            raise ValueError(
                "Inconsistent career state."
            )

        primary_code = (
            status["primary_onet_soc"]
            if status is not None
            else accepted_primary_code
        )

        if accepted_primary_code is not None:

            if not isinstance(
                accepted_primary_code, str
            ) or not accepted_primary_code.strip():
                raise ValueError(
                    "Invalid primary occupation code."
                )

            if primary_code != accepted_primary_code:
                raise ValueError(
                    "Primary occupation mismatch."
                )

        if rows and status is None:
            raise ValueError(
                "Missing career status."
            )

        if status is not None:

            if status["resume_id"] != result["resume_id"]:
                raise ValueError(
                    "Career status resume mismatch."
                )

            if status["opportunity_count"] != len(rows):
                raise ValueError(
                    "Career opportunity count mismatch."
                )

        related_occupations = []
        opportunities = []
        seen = set()

        for row in rows:

            if row["resume_id"] != result["resume_id"]:
                raise ValueError(
                    "Career resume mismatch."
                )

            if row["eligibility_verified"] is not False:
                raise ValueError(
                    "Unexpected candidate eligibility."
                )

            if row["primary_onet_soc"] != primary_code:
                raise ValueError(
                    "Primary occupation mismatch."
                )

            related_code = row["related_onet_soc_code"]
            tier = row["relatedness_tier"]

            relationship = (
                primary_code,
                related_code,
                tier,
            )

            if relationship not in self._relationships:
                raise ValueError(
                    "Career relationship not found "
                    "in the verified ONET reference."
                )

            related_title = self.occupation_title(
                related_code
            )

            occupation = {
                "onet_code": related_code,
                "occupation_title": related_title,
                "relationship_type": tier,
            }

            key = (related_code, tier)

            if key not in seen:

                seen.add(key)

                related_occupations.append(
                    occupation.copy()
                )

            display_row = dict(row)

            display_row["related_occupation_title"] = (
                related_title
            )

            opportunities.append(display_row)

        return {
            **result,
            "primary_occupation": {
                "onet_code": primary_code,
                "occupation_title": (
                    self.occupation_title(primary_code)
                ),
                "title_source": (
                    self.occupation_title_source(
                        primary_code
                    )
                ),
            },
            "related_occupations": related_occupations,
            "career_opportunities": opportunities,
            "opportunity_count": len(opportunities),
        }
