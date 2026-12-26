"""Bridge between Flask and the approved Resume Processing engine (nexora_resume v1.2, rules unchanged).

The algorithm is NOT re-implemented here. This file only:
  * points the engine at its reference data (RESUME_DATA_DIR, no machine-specific path),
  * extracts text from an uploaded PDF with PyMuPDF (the tool documented in Section 3.4.3),
  * calls the engine's build_profile() for an external PDF,
  * reads the approved v1.2 snapshot for Demo resumes (no re-extraction).
"""
import hashlib
import os
import sys
from functools import lru_cache
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent / "engine"

# SHA-256 of the approved v1.2 snapshot file (Sereen confirmed v1.2 as the operational version).
APPROVED_V12_PROFILES_SHA256 = "6e8e1465897d170421a9323b4194b138b3c80b048bb51b4fa202444f067028a5"
SNAPSHOT_FILES = ("resume_profiles.csv", "resume_jobs.csv", "resume_esco_skills.csv")

_state = {"data_dir": None, "snapshot_dir": None}


class EngineUnavailable(RuntimeError):
    """The reference data needed by the engine is not configured or not found."""


def init_engine(data_dir, snapshot_dir=None):
    """Called once by the blueprint with app.config values. Must run before the engine is imported."""
    data_dir = Path(data_dir).resolve() if data_dir else None
    if data_dir is None or not (data_dir / "02_FINAL_DATA").is_dir():
        raise EngineUnavailable("RESUME_DATA_DIR must point to a folder that contains 02_FINAL_DATA/")
    os.environ["NEXORA_RESUME_DATA"] = str(data_dir)
    _state["data_dir"] = data_dir
    _state["snapshot_dir"] = Path(snapshot_dir).resolve() if snapshot_dir else data_dir / "processed"
    if str(ENGINE_DIR) not in sys.path:
        sys.path.insert(0, str(ENGINE_DIR))


def snapshot_dir():
    if _state["snapshot_dir"] is None:
        raise EngineUnavailable("Resume engine not initialised (init_engine was not called).")
    return _state["snapshot_dir"]


# ---------------------------------------------------------------- PDF text (PyMuPDF)
PDF_OK, PDF_CORRUPT, PDF_ENCRYPTED, PDF_NO_PAGES, PDF_NO_TEXT = "ok", "corrupt", "encrypted", "no_pages", "no_text"
MIN_TEXT_CHARS = 40  # below this the PDF is treated as scanned / without an extractable text layer


def extract_pdf_text(data: bytes):
    """Return (status, text, n_pages). Never raises."""
    try:
        import pymupdf
    except ImportError:  # older PyMuPDF releases
        import fitz as pymupdf
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception:  # noqa: BLE001 - any parse failure means a damaged file
        return PDF_CORRUPT, "", 0
    try:
        if doc.needs_pass or doc.is_encrypted:
            return PDF_ENCRYPTED, "", doc.page_count
        pages = doc.page_count
        if pages == 0:
            return PDF_NO_PAGES, "", 0
        text = "\n".join(page.get_text() for page in doc)
    except Exception:  # noqa: BLE001
        return PDF_CORRUPT, "", 0
    finally:
        doc.close()
    if len(text.strip()) < MIN_TEXT_CHARS:
        return PDF_NO_TEXT, text, pages
    return PDF_OK, text, pages


# ---------------------------------------------------------------- engine calls
def build_external_profile(resume_id: str, pdf_text: str, reference_date: str):
    """Run the approved engine on the text of an uploaded PDF.

    There is no Kaggle HTML for an uploaded file, so the engine extracts no employment records (it never guesses
    jobs or dates from plain text). reference_date = upload month (documented decision, AUD-08)."""
    from nexora_resume.profile_builder import build_profile
    return build_profile(resume_id, csv_text="", html="", pdf_text=pdf_text, reference_date=reference_date)


def engine_version():
    import nexora_resume
    return nexora_resume.__version__


# ---------------------------------------------------------------- approved snapshot (Demo mode)
@lru_cache(maxsize=1)
def snapshot_info():
    """Identify the data snapshot by the SHA-256 of resume_profiles.csv."""
    path = snapshot_dir() / "resume_profiles.csv"
    if not path.is_file():
        raise EngineUnavailable(f"Demo snapshot not found: {path}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"profiles_sha256": digest, "label": "v1.2" if digest == APPROVED_V12_PROFILES_SHA256 else "unverified",
            "approved": digest == APPROVED_V12_PROFILES_SHA256}


@lru_cache(maxsize=1)
def load_demo_tables(demo_ids: tuple):
    """Read only the rows of the Demo resumes from the approved snapshot (read once, then cached)."""
    import pandas as pd
    d = snapshot_dir()
    read = lambda name: pd.read_csv(d / name, dtype=str, keep_default_na=False)  # noqa: E731 - IDs stay strings
    ids = set(demo_ids)
    profiles = read("resume_profiles.csv")
    jobs = read("resume_jobs.csv")
    esco = read("resume_esco_skills.csv")
    return (profiles[profiles.ID.isin(ids)].set_index("ID"),
            jobs[jobs.ID.isin(ids)],
            esco[esco.ID.isin(ids)])
