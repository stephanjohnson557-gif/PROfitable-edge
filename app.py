
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="The PROfitable Edge",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ The PROfitable Edge")
st.subheader("Football Predictions")

st.markdown("---")

st.markdown("### Powered by MOPF 4.0")

st.info(
    "A data-driven football prediction platform "
    "built around calculated risk and statistical analysis."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Prediction Engine", "MOPF 4.0")

with col2:
    st.metric("Minimum Probability", "70%")

with col3:
    st.metric("Preferred Target", "80%+")

st.markdown("---")

st.header("Match Analysis")

st.write(
    "Your football analysis dashboard will appear here."
)

st.warning(
    "Predictions will only be displayed after sufficient "
    "reliable match data has been collected and analysed."
)

st.caption("The PROfitable Edge | Football Predictions")

