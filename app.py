"""app.py - PHASE 5 starter: a Streamlit web app.
Run:  streamlit run app.py
"""
import tempfile

import pandas as pd
import plotly.express as px
import streamlit as st

from agent.agent import run_agent
from agent.profiler import profile_dataframe, profile_to_text

st.set_page_config(page_title="AI Data Analyst", layout="wide")
st.title("AI Data Analyst Agent")

file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])

if file:
    df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)
    st.subheader("Preview")
    st.dataframe(df.head(20), use_container_width=True)

    with st.expander("Data profile (what the AI sees)"):
        st.text(profile_to_text(profile_dataframe(df)))

    st.subheader("Quick chart")
    num_cols = df.select_dtypes("number").columns.tolist()
    if num_cols:
        col = st.selectbox("Column to plot", num_cols)
        st.plotly_chart(px.histogram(df, x=col), use_container_width=True)

    st.subheader("Ask the agent")
    question = st.text_input("Your question", "What are the main insights in this data?")
    if st.button("Analyse") and question:
        # The agent reads from a CSV path, so save the upload as a temp CSV.
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w", newline="") as tmp:
            df.to_csv(tmp.name, index=False)
        with st.spinner("Agent is working..."):
            answer, steps = run_agent(question, tmp.name, verbose=False)
        st.markdown(answer)
        with st.expander(f"See the {len(steps)} steps the agent took"):
            for s in steps:
                st.markdown(f"**Step {s['step']} - {s['tool']}**")
                st.code(s["input"].get("code") or s["input"].get("query"), language="python")
                st.text(s["output"])
