
# NEXORA GP2 - ESCO Skill Mapper
# ESCO Version: 1.2.1

from pathlib import Path
import pandas as pd
import re


# Locate directories inside FINAL_MEMBER_PACKAGE

MODULE_DIR = Path(__file__).resolve().parent

PACKAGE_ROOT = MODULE_DIR.parent.parent

# ESCO dataset inside the delivery package
DEFAULT_ALIASES_FILE = (
    PACKAGE_ROOT
    / "02_FINAL_DATA"
    / "Task1_ESCO_Skills_Intelligence"
    / "Input_References"
    / "skill_alias_lookup.csv"
)

# Verify the dataset location
if not DEFAULT_ALIASES_FILE.is_file():
    raise FileNotFoundError(
        f"ESCO alias file not found: {DEFAULT_ALIASES_FILE}"
    )


def normalize_skill_label(text):

    if pd.isna(text):
        return pd.NA

    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s+#./-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def load_skill_aliases(alias_file=None):

    path = (
        Path(alias_file)
        if alias_file is not None
        else DEFAULT_ALIASES_FILE
    )

    if not path.is_file():
        raise FileNotFoundError(path)

    aliases = pd.read_csv(path)

    required_columns = {
        "alias",
        "normalized_alias",
        "conceptUri"
    }

    missing = required_columns - set(aliases.columns)

    if missing:
        raise ValueError(
            f"Missing alias columns: {missing}"
        )

    return aliases

# Build reusable ESCO alias lookup
def build_alias_lookup(aliases):

    lookup = (
        aliases
        .groupby("normalized_alias")["conceptUri"]
        .agg(
            lambda values: tuple(
                sorted(set(values.dropna()))
            )
        )
        .to_dict()
    )

    return lookup


# Map an input skill to ESCO
def map_skill(skill_name, lookup):

    normalized = normalize_skill_label(skill_name)

    # Case 1: Missing or empty input
    if pd.isna(normalized) or normalized == "":
        status = "Unknown"
        uris = ()

    else:
        uris = lookup.get(normalized, ())

        # Case 2: No matching ESCO concept
        if len(uris) == 0:
            status = "Unmapped"

        # Case 3: Exactly one matching concept
        elif len(uris) == 1:
            status = "Accepted"

        # Case 4: Multiple matching concepts
        else:
            status = "Ambiguous"

    return {
        "input_skill": skill_name,
        "normalized_skill": normalized,
        "mapping_status": status,
        "conceptUri": uris[0] if len(uris) == 1 else None,
        "candidate_count": len(uris),
        "candidate_uris": list(uris)
    }
