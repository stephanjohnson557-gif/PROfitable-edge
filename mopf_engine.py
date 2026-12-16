

"""
MOPF 4.0
The PROfitable Edge
Core prediction engine foundation
"""

from dataclasses import dataclass


MIN_PROBABILITY = 70.0
PREFERRED_PROBABILITY = 80.0


@dataclass
class Prediction:
    match: str
    market: str
    probability: float
    odds: float

    @property
    def eligible(self):
        return self.probability >= MIN_PROBABILITY

    @property
    def expected_value(self):
        return (
            self.probability / 100 * self.odds
        ) - 1


def validate_prediction(prediction):
    if not 0 <= prediction.probability <= 100:
        raise ValueError("Probability must be between 0 and 100.")

    if prediction.odds <= 1:
        raise ValueError("Decimal odds must be greater than 1.")

    return prediction.eligible


def evaluate_prediction(prediction):
    if not validate_prediction(prediction):
        return {
            "status": "REJECTED",
            "reason": "Probability below 70% threshold."
        }

    return {
        "status": "ELIGIBLE",
        "match": prediction.match,
        "market": prediction.market,
        "probability": prediction.probability,
        "odds": prediction.odds,
        "expected_value": prediction.expected_value,
        "preferred_target": (
            prediction.probability >= PREFERRED_PROBABILITY
        )
    }
