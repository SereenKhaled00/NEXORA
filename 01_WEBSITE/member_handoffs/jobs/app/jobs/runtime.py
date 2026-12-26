"""Shared runtime for NEXORA job and career services."""

import os
from pathlib import Path
from threading import RLock

from .services import RecommendationService, verify_files
from .career_service import CareerService


PROJECT_ROOT = Path(__file__).resolve().parents[2]

REFERENCE_ENV = "NEXORA_REFERENCE_ROOT"

ENGINE_FILES = (
    "src/__init__.py",
    "src/data_loader.py",
    "src/candidate_retrieval.py",
    "src/hybrid_scoring.py",
    "src/recommendation_engine.py",
    "src/related_occupations.py",
)


def resolve_reference_root(reference_root=None):
    """Resolve the configured research snapshot."""

    if reference_root is None:
        reference_root = (
            os.environ.get(REFERENCE_ENV)
            or PROJECT_ROOT / "reference" / "corrected_source"
        )

    root = Path(reference_root).expanduser().resolve()

    if not root.is_dir():
        raise FileNotFoundError(root)

    if not (root / "SHA256_MANIFEST.csv").is_file():
        raise FileNotFoundError(
            "Research source manifest not found."
        )

    return root


class JobCareerRuntime:
    """Reuse services and the fitted ranking engine."""

    def __init__(self, reference_root=None):

        self.reference_root = resolve_reference_root(
            reference_root
        )

        self._lock = RLock()
        self._recommendations = None
        self._careers = None

    @property
    def recommendations(self):

        with self._lock:

            if self._recommendations is None:

                verify_files(
                    self.reference_root,
                    ENGINE_FILES,
                )

                self._recommendations = (
                    RecommendationService(
                        self.reference_root
                    )
                )

            return self._recommendations

    @property
    def careers(self):

        with self._lock:

            if self._careers is None:

                self._careers = CareerService(
                    self.reference_root,
                    self.recommendations,
                )

            return self._careers

    def demo(self, resume_id):
        return self.careers.demo_bundle(resume_id)

    def external(self, profile):
        return self.careers.external_bundle(profile)
