"""NEXORA website adapter for the validated recommendation engine.

The original research algorithm, configuration, and data
remain unchanged.
"""

import importlib
import importlib.util
import sys
from pathlib import Path

import pandas as pd


PROFILE_FIELDS = (
    "resume_id",
    "professional_title",
    "esco_skill_uris",
    "usable_for_matching_final",
    "occupation_source",
    "has_current_job",
    "latest_title_norm",
)

DIRECT_COLUMNS = (
    "resume_id",
    "job_id",
    "resume_title",
    "job_title",
    "recommendation_score",
    "title_similarity",
    "skill_coverage",
    "smoothed_skill_signal",
    "matched_skill_count",
    "resume_skill_count",
    "job_skill_count",
    "matched_skill_uris",
    "skill_evidence_status",
    "query_used",
    "query_source",
    "rank",
)

EVIDENCE_COLUMNS = (
    "resume_id",
    "job_id",
    "rank",
    "matched_skill_count",
    "not_evidenced_skill_count",
    "skill_coverage",
    "matched_skill_uris",
    "not_evidenced_skill_uris",
    "matched_skill_names",
    "not_evidenced_skill_names",
    "comparison_available",
)

STATUS_COLUMNS = (
    "resume_id",
    "query_source",
    "query_used",
    "recommendation_count",
    "status",
)


def load_research_package(reference_root):
    """Load the original research engine as a separate package."""

    source = Path(reference_root).resolve() / "src"
    init_file = source / "__init__.py"
    package_name = "_nexora_reference_engine"

    if not init_file.is_file():
        raise FileNotFoundError(init_file)

    existing = sys.modules.get(package_name)

    if existing is not None:
        if Path(existing.__file__).resolve() != init_file:
            raise RuntimeError(
                "A different research source is already loaded."
            )

        return package_name

    spec = importlib.util.spec_from_file_location(
        package_name,
        init_file,
        submodule_search_locations=[str(source)],
    )

    if spec is None or spec.loader is None:
        raise ImportError(
            "Cannot load the reference engine."
        )

    package = importlib.util.module_from_spec(spec)
    sys.modules[package_name] = package

    try:
        spec.loader.exec_module(package)
    except Exception:
        sys.modules.pop(package_name, None)
        raise

    return package_name


class RankingAdapter:
    """Connect the website to the original recommendation engine."""

    def __init__(self, reference_root):

        self.reference_root = Path(reference_root).resolve()

        previous_setting = sys.dont_write_bytecode
        sys.dont_write_bytecode = True

        try:
            package = load_research_package(
                self.reference_root
            )

            loader = importlib.import_module(
                f"{package}.data_loader"
            )

            engine_module = importlib.import_module(
                f"{package}.recommendation_engine"
            )

        finally:
            sys.dont_write_bytecode = previous_setting

        config, _, jobs, _, _, label_map = loader.load_runtime(
            self.reference_root
        )

        self.release_status = config["release_status"]

        self.resume_processing_version = config[
            "resume_processing_version"
        ]

        self.engine = engine_module.RecommendationEngine(
            jobs,
            config["ranking"],
            label_map,
        )

    def recommend(self, profile):
        """Generate recommendations for one resume profile."""

        missing = set(PROFILE_FIELDS) - set(profile)

        if missing:
            raise ValueError(
                f"Missing profile fields: {sorted(missing)}"
            )

        row = {
            field: profile[field]
            for field in PROFILE_FIELDS
        }

        if not isinstance(row["resume_id"], str):
            raise TypeError(
                "resume_id must be a string."
            )

        if not row["resume_id"].strip():
            raise ValueError(
                "resume_id cannot be empty."
            )

        if not isinstance(row["esco_skill_uris"], str):
            raise TypeError(
                "esco_skill_uris must use the original JSON string format."
            )

        resumes = pd.DataFrame(
            [row],
            columns=PROFILE_FIELDS,
        )

        results = self.engine.run(
            resumes,
            diversity=True,
            progress_every=0,
        )

        return {
            "direct_recommendations": results[
                "direct_recommendations"
            ].reindex(columns=DIRECT_COLUMNS),

            "skill_evidence": results[
                "skill_evidence"
            ].reindex(columns=EVIDENCE_COLUMNS),

            "resume_status": results[
                "resume_status"
            ].reindex(columns=STATUS_COLUMNS),
        }
