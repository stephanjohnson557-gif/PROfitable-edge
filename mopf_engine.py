
"""
MOPF 4.1
The PROfitable Edge
Core prediction engine

Foundation:
- Probability validation
- Minimum eligibility threshold
- Preferred probability target
- Expected Value calculation
- Implied probability
- Edge assessment
- Structured evaluation results

NOTE:
This version evaluates supplied probabilities.
It does not yet generate automated match predictions.
"""

from dataclasses import dataclass
from math import isfinite


# --------------------------------------------------
# ENGINE CONFIGURATION
# --------------------------------------------------

MIN_PROBABILITY = 70.0
PREFERRED_PROBABILITY = 80.0

MIN_ODDS = 1.0


# --------------------------------------------------
# PREDICTION DATA MODEL
# --------------------------------------------------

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
    def preferred_target(self):
        return self.probability >= PREFERRED_PROBABILITY

    @property
    def implied_probability(self):
        return 1 / self.odds * 100

    @property
    def expected_value(self):
        return (
            (self.probability / 100) * self.odds
        ) - 1

    @property
    def expected_value_percent(self):
        return self.expected_value * 100

    @property
    def probability_edge(self):
        return (
            self.probability - self.implied_probability
        )


# --------------------------------------------------
# INPUT VALIDATION
# --------------------------------------------------

def validate_prediction(prediction):

    if not isinstance(prediction, Prediction):
        raise TypeError(
            "Input must be a Prediction instance."
        )

    if not isinstance(prediction.match, str) or not prediction.match.strip():
        raise ValueError("A valid match must be provided.")

    if not isinstance(prediction.market, str) or not prediction.market.strip():
        raise ValueError("A valid prediction market must be provided.")

    if isinstance(prediction.probability, bool):
        raise ValueError("Probability must be numeric.")

    if not isinstance(prediction.probability, (int, float)):
        raise ValueError("Probability must be numeric.")

    if not isfinite(prediction.probability):
        raise ValueError("Probability must be finite.")

    if not 0 <= prediction.probability <= 100:
        raise ValueError(
            "Probability must be between 0 and 100."
        )

    if isinstance(prediction.odds, bool):
        raise ValueError("Odds must be numeric.")

    if not isinstance(prediction.odds, (int, float)):
        raise ValueError("Odds must be numeric.")

    if not isfinite(prediction.odds):
        raise ValueError("Odds must be finite.")

    if prediction.odds <= MIN_ODDS:
        raise ValueError(
            "Decimal odds must be greater than 1."
        )

    return prediction.eligible


# --------------------------------------------------
# MOPF 4.1 EVALUATION ENGINE
# --------------------------------------------------

def evaluate_prediction(prediction):

    eligible = validate_prediction(prediction)

    if not eligible:
        return {
            "status": "REJECTED",
            "reason": (
                "Probability below mandatory "
                "70% eligibility threshold."
            ),
            "probability": prediction.probability,
            "minimum_probability": MIN_PROBABILITY
        }

    ev = prediction.expected_value

    return {
        "status": "ELIGIBLE",

        "match": prediction.match.strip(),

        "market": prediction.market.strip(),

        "probability": prediction.probability,

        "odds": prediction.odds,

        "implied_probability": (
            prediction.implied_probability
        ),

        "probability_edge": (
            prediction.probability_edge
        ),

        "expected_value": ev,

        "expected_value_percent": (
            prediction.expected_value_percent
        ),

        "preferred_target": (
            prediction.preferred_target
        ),

        "minimum_probability": MIN_PROBABILITY,

        "message": (
            "Meets mandatory probability eligibility."
        ),

        "warning": (
            "Eligibility is not a guarantee of success. "
            "Expected Value depends on probability accuracy."
        )
    }
