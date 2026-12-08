import os
import sys
from pathlib import Path

import streamlit as st

src_directory = str(Path(__file__).resolve().parents[1])
if src_directory not in sys.path:
    sys.path.insert(0, src_directory)

from agentic_ai.main import analyze_incident


st.set_page_config(page_title="IT Incident Resolution Assistant", page_icon="🛠️")
st.title("IT Incident Resolution Assistant")
st.write("Describe an IT issue to receive practical troubleshooting guidance.")

if "incident_resolution" not in st.session_state:
    st.session_state.incident_resolution = None
if "resolution_feedback" not in st.session_state:
    st.session_state.resolution_feedback = None

with st.form("incident_form"):
    category = st.selectbox(
        "Incident Category", ["Network", "Software", "Hardware", "Access"]
    )
    severity = st.select_slider(
        "Severity", options=["Low", "Medium", "High", "Critical"]
    )
    description = st.text_area(
        "Incident Description",
        placeholder="Describe what happened, any error messages, and what you have tried.",
    )
    submitted = st.form_submit_button("Get recommended steps")

if submitted:
    if not description.strip():
        st.error("Enter an incident description before submitting.")
    elif not os.getenv("OPENAI_API_KEY"):
        st.error("Set the OPENAI_API_KEY environment variable before submitting.")
    else:
        incident = (
            f"Category: {category}\n"
            f"Severity: {severity}\n"
            f"Description: {description.strip()}"
        )
        with st.spinner("Analyzing the incident..."):
            st.session_state.incident_resolution = analyze_incident(incident)
        st.session_state.resolution_feedback = None

if st.session_state.incident_resolution:
    with st.container():
        st.subheader("Recommended Resolution Steps")
        st.code(st.session_state.incident_resolution, language="text")

        st.write("Was this helpful?")
        feedback_yes, feedback_no = st.columns(2)
        if feedback_yes.button("Yes", key="feedback_yes"):
            st.session_state.resolution_feedback = "yes"
        if feedback_no.button("No", key="feedback_no"):
            st.session_state.resolution_feedback = "no"

        if st.session_state.resolution_feedback == "yes":
            st.success("Thanks for your feedback!")
        elif st.session_state.resolution_feedback == "no":
            st.info("Thanks for letting us know.")