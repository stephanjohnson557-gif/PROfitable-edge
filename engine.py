
import numpy as np


MINIMUM_PROBABILITY = 70.0
PREFERRED_PROBABILITY = 80.0


def calculate_probability(probability):
    """
    Validate and classify a model-estimated probability.
    """
    probability = float(probability)

    if not 0 <= probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")

    return {
        "probability": round(probability, 2),
        "eligible": probability >= MINIMUM_PROBABILITY,
        "preferred": probability >= PREFERRED_PROBABILITY
    }


def calculate_expected_value(probability, odds):
    """
    Calculate expected value using decimal odds.
    """
    probability = float(probability) / 100
    odds = float(odds)

    if not 0 <= probability <= 1:
        raise ValueError("Probability must be between 0 and 1.")

    if odds <= 1:
        raise ValueError("Decimal odds must be greater than 1.")

    return round((probability * odds) - 1, 4)


def rank_predictions(predictions):
    """
    Filter eligible predictions and rank by probability.
    """
    eligible = []

    for prediction in predictions:
        probability = calculate_probability(
            prediction["probability"]
        )

        if probability["eligible"]:
            eligible.append({
                **prediction,
                "eligible": True,
                "expected_value": calculate_expected_value(
                    prediction["probability"],
                    prediction["odds"]
                )
            })

    eligible.sort(
        key=lambda x: (
            x["probability"],
            x["expected_value"]
        ),
        reverse=True
    )

    return eligible[:3]
