"""Paths and frozen parameters for the Nexora resume component.

No hard-coded drive letter. Two locations are found automatically:

* PACKAGE  - the folder that contains `02_FINAL_DATA` (this delivery). The builder needs only this:
             the ESCO / O*NET reference snapshot in `02_FINAL_DATA/reference_snapshot/` and the frozen parameters.
* ROOT     - the full project folder (a parent that contains `raw/` and `reference/`). It is optional:
             only the notebooks, the regression test and the RQ2 preparation need it.

If `reference_snapshot/` is missing, the reference files are read from ROOT/reference.
"""
import json
import os
from pathlib import Path


def _find_parent(has, start=None):
    here = Path(start or __file__).resolve()
    for p in [here, *here.parents]:
        if all((p / h).exists() for h in has):
            return p
    return None


# Website use: NEXORA_RESUME_DATA points to the folder that contains 02_FINAL_DATA (set from the Flask config
# before this module is imported). Without it, the folder is found automatically as before.
_DATA_ENV = os.environ.get("NEXORA_RESUME_DATA", "").strip()
PACKAGE = Path(_DATA_ENV).resolve() if _DATA_ENV and (Path(_DATA_ENV) / "02_FINAL_DATA").is_dir() else _find_parent(["02_FINAL_DATA"])
ROOT = _find_parent(["raw", "reference"], PACKAGE / "x") if PACKAGE else _find_parent(["raw", "reference"])
if PACKAGE is None:
    raise FileNotFoundError("Package folder not found (a parent folder that contains 02_FINAL_DATA).")

FROZEN = PACKAGE / "02_FINAL_DATA" / "frozen_parameters"
_SNAPSHOT = PACKAGE / "02_FINAL_DATA" / "reference_snapshot"
if _SNAPSHOT.is_dir():
    REF = _SNAPSHOT
elif ROOT is not None:
    REF = ROOT / "reference"
else:
    raise FileNotFoundError("No reference files: neither 02_FINAL_DATA/reference_snapshot nor <project>/reference was found.")

ESCO_DIR = REF / "esco" / "Processed_Data"
ONET_DIR = REF / "onet"

# Only for notebooks, tests and evaluation preparation (None when the full project folder is not around)
RAW = ROOT / "raw" if ROOT else None
PROCESSED = ROOT / "processed" if ROOT else None
QUALITY = ROOT / "quality" if ROOT else None


def load_params(reference_date=None):
    """Parameters learned once from the corpus (see build_frozen_parameters.py).

    Reference date for 'Current' (v1.2, configurable): default reference_year 2017 / reference_month 12 from
    frozen_params.json (historical dataset). Override with reference_date="YYYY-MM" or the environment variable
    NEXORA_REFERENCE_DATE (e.g. the upload date for live resumes)."""
    with open(FROZEN / "frozen_params.json", encoding="utf-8") as f:
        params = json.load(f)
    params.setdefault("reference_month", 12)
    value = reference_date or os.environ.get("NEXORA_REFERENCE_DATE", "").strip()
    if value:
        y, m = (int(x) for x in str(value).split("-")[:2])
        if not 1 <= m <= 12:
            raise ValueError(f"reference month must be 1-12: {value}")
        params["reference_year"], params["reference_month"] = y, m
        params["max_year"] = max(int(params["max_year"]), y)
    return params
