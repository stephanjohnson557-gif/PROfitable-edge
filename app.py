
import streamlit as st
import pandas as pd
import numpy as np

from mopf_engine import Prediction, evaluate_prediction

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="The PROfitable Edge",
    page_icon="⚽",
    layout="wide"
)

# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.title("⚽ The PROfitable Edge")
st.subheader("Football Predictions")

st.markdown("---")

st.markdown("### Powered by MOPF 4.0")

st.info(
    "A data-driven football prediction platform "
    "built around calculated risk, statistical analysis "
    "and disciplined decision-making."
)

# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Prediction Engine", "MOPF 4.0")

with col2:
    st.metric("Minimum Eligibility", "70%")

with col3:
    st.metric("Preferred Target", "80%+")

st.markdown("---")

# --------------------------------------------------
# PREDICTION INPUT
# --------------------------------------------------

st.header("Match Evaluation")

st.write(
    "Enter the match and market information "
    "to evaluate a potential football prediction."
)

with st.form("prediction_form"):

    match = st.text_input(
        "Match",
        placeholder="Example: Arsenal vs Liverpool"
    )

    market = st.selectbox(
        "Prediction Market",
        [
            "Home Win",
            "Away Win",
            "Draw",
            "Over 1.5 Goals",
            "Over 2.5 Goals",
            "Under 2.5 Goals",
            "Both Teams To Score"
        ]
    )

    col1, col2 = st.columns(2)

    with col1:
        probability = st.number_input(
            "Estimated Probability (%)",
            min_value=0.0,
            max_value=100.0,
            value=80.0,
            step=1.0
        )

    with col2:
        odds = st.number_input(
            "Available Decimal Odds",
            min_value=1.01,
            value=1.50,
            step=0.05
        )

    submitted = st.form_submit_button(
        "Evaluate Prediction",
        use_container_width=True
    )

# --------------------------------------------------
# PREDICTION VALIDATION
# --------------------------------------------------

if submitted:

    if not match.strip():
        st.error("Please enter a valid match.")

    elif probability < 70:
        st.error(
            "REJECTED: Probability is below "
            "the mandatory 70% eligibility threshold."
        )

    else:

        # --------------------------------------------------
        # MOPF 4.0 EVALUATION
        # --------------------------------------------------

        prediction = Prediction(
            match=match,
            market=market,
            probability=probability / 100,
            odds=odds
        )

        result = evaluate_prediction(prediction)

        # --------------------------------------------------
        # RESULTS
        # --------------------------------------------------

        st.markdown("---")
        st.header("MOPF 4.0 Evaluation Results")

        st.write(f"**Match:** {match}")
        st.write(f"**Market:** {market}")

        st.metric(
            "Estimated Probability",
            f"{probability:.1f}%"
        )

        st.metric(
            "Available Odds",
            f"{odds:.2f}"
        )

        st.metric(
            "Expected Value",
            f"{(probability / 100 * odds - 1) * 100:.2f}%"
        )

        if probability >= 80:
            st.success(
                "Meets the preferred 80% probability target."
            )
        else:
            st.warning(
                "Eligible at 70–79.9%, but below the "
                "preferred 80% target."
            )

        st.write("### Engine Evaluation")
        st.write(result)

        st.caption(
            "MOPF 4.0 eligibility is not a guarantee "
            "of a winning outcome."
        )

# --------------------------------------------------
# DISCLAIMER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "The PROfitable Edge | Powered by MOPF 4.0"
)

st.caption(
    "This dashboard currently uses manually entered "
    "probabilities. Automated statistical calculations, "
    "data integration and validation must be implemented "
    "before predictions can be considered fully automated."
)
