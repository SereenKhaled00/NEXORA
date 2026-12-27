"""NEXORA explainable recommendation score.

Explain existing ranking results without modifying
the original algorithm, scores, or recommendation order.
"""

import math


def finite_number(value, field):
    """Validate a numerical value."""

    if value is None or isinstance(value, bool):
        raise ValueError(f"Missing or invalid value: {field}")

    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Invalid numerical value: {field}"
        ) from exc

    if not math.isfinite(number):
        raise ValueError(
            f"Non-finite value: {field}"
        )

    return number


def build_score_explanation(recommendation, config):
    """Explain a recommendation using original engine values."""

    ranking = config["ranking"]

    title_weight = finite_number(
        ranking["title_weight"],
        "title_weight",
    )

    esco_weight = finite_number(
        ranking["esco_weight"],
        "esco_weight",
    )

    smoothing = finite_number(
        ranking["skill_smoothing_constant"],
        "skill_smoothing_constant",
    )

    tolerance = finite_number(
        config["reproducibility"]["numerical_tolerance"],
        "numerical_tolerance",
    )

    if tolerance <= 0 or smoothing <= 0:
        raise ValueError("Invalid ranking configuration.")

    if (
        title_weight < 0
        or esco_weight < 0
        or not math.isclose(
            title_weight + esco_weight,
            1.0,
            rel_tol=0.0,
            abs_tol=tolerance,
        )
    ):
        raise ValueError("Invalid ranking weights.")

    title_similarity = finite_number(
        recommendation["title_similarity"],
        "title_similarity",
    )

    esco_alignment = finite_number(
        recommendation["smoothed_skill_signal"],
        "smoothed_skill_signal",
    )

    final_score = finite_number(
        recommendation["recommendation_score"],
        "recommendation_score",
    )

    for field, value in (
        ("title_similarity", title_similarity),
        ("esco_alignment", esco_alignment),
        ("recommendation_score", final_score),
    ):
        if value < -tolerance or value > 1.0 + tolerance:
            raise ValueError(
                f"Score outside expected range: {field}"
            )

    title_contribution = title_weight * title_similarity

    skill_contribution = esco_weight * esco_alignment

    explained_score = (
        title_contribution + skill_contribution
    )

    difference = abs(
        final_score - explained_score
    )

    if not math.isclose(
        final_score,
        explained_score,
        rel_tol=0.0,
        abs_tol=tolerance,
    ):
        raise ValueError(
            "Score explanation does not match "
            "the original recommendation score."
        )

    return {
        "formula": "S = w_title * T + w_esco * E",
        "title_weight": title_weight,
        "esco_weight": esco_weight,
        "skill_smoothing_constant": smoothing,
        "title_similarity": title_similarity,
        "esco_alignment": esco_alignment,
        "title_contribution": title_contribution,
        "skill_contribution": skill_contribution,
        "matched_skill_count": recommendation.get(
            "matched_skill_count"
        ),
        "job_skill_count": recommendation.get(
            "job_skill_count"
        ),
        "skill_coverage": recommendation.get(
            "skill_coverage"
        ),
        "skill_evidence_status": recommendation.get(
            "skill_evidence_status"
        ),
        "final_score": final_score,
        "explained_score": explained_score,
        "absolute_difference": difference,
        "numerical_tolerance": tolerance,
        "score_verified": True,
        "disclaimer": (
            "The recommendation score represents "
            "ranking relevance, not hiring probability."
        ),
    }