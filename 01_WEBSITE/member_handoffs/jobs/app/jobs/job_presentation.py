
"""Display-only helpers for NEXORA job recommendations."""

import ast
from collections.abc import Mapping


MISSING_SOURCE_VALUES = {
    "",
    "[]",
    "{}",
    "null",
    "none",
    "nan",
}


def source_values(value):
    """Format original dataset metadata without changing evidence."""

    if value is None:
        return ()

    if not isinstance(value, str):
        raise TypeError(
            "Expected original string-format metadata."
        )

    raw = value.strip()

    if raw.lower() in MISSING_SOURCE_VALUES:
        return ()

    try:

        parsed = ast.literal_eval(raw)

    except (ValueError, SyntaxError):

        # Preserve unexpected source text instead of
        # inventing or silently discarding values.
        return (raw,)

    if isinstance(parsed, (list, tuple)):

        if all(isinstance(item, str) for item in parsed):

            return tuple(
                item.strip()
                for item in parsed
                if item.strip()
            )

    return (raw,)


def recommendation_empty_reason(status):
    """Explain an empty result using recorded retrieval evidence."""

    if status is None:

        return (
            "No retrieval status is available for "
            "this profile. No direct job recommendations "
            "are currently available."
        )

    if not isinstance(status, Mapping):

        raise TypeError(
            "Invalid recommendation status."
        )

    outcome = status.get("status")
    query_source = status.get("query_source")

    if (
        outcome == "insufficient_evidence"
        and query_source == "insufficient_title_evidence"
    ):

        return (
            "The system did not obtain sufficient "
            "professional title evidence for job retrieval "
            "under the current recommendation policy."
        )

    if outcome == "insufficient_evidence":

        return (
            "The available evidence was insufficient "
            "to return direct job recommendations "
            "under the current policy."
        )

    return (
        "No direct job recommendations were returned "
        "for this profile under the current "
        "recommendation policies."
    )
