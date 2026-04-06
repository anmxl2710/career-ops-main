import streamlit as st

from components.ui import hero, inject_styles
from services.storage import load_profile


st.set_page_config(page_title="Career-Ops App", page_icon=":briefcase:", layout="wide")
inject_styles()

profile = load_profile()
name = profile.get("candidate", {}).get("full_name", "Candidate")

hero(
    "Career-Ops Interactive App",
    "Upload and optimize resume, find jobs, check fit, and run apply assistant.",
)

st.write(f"Welcome, **{name}**.")
st.info("Use the left sidebar to open each page: Resume Optimizer, Job Finder, URL Fit Check, Apply Assistant.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Resume", "Ready")
c2.metric("Job Finder", "Enabled")
c3.metric("Fit Check", "Enabled")
c4.metric("Apply Flow", "Pre-submit safety on")
