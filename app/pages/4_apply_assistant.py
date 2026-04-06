import streamlit as st

from components.ui import hero, inject_styles
from services.apply_service import run_apply_assistant


st.set_page_config(page_title="Apply Assistant", page_icon=":rocket:", layout="wide")
inject_styles()
hero("Apply Assistant", "Auto-fill application fields and pause before final submit.")

st.warning("Safety guard is always ON: the app never auto-submits.")

job_url = st.text_input("Application page URL", placeholder="https://...")
headless = st.checkbox("Run headless (no browser window)", value=False)

if st.button("Start Auto-Fill", type="primary") and job_url:
    with st.spinner("Launching automation..."):
        try:
            result = run_apply_assistant(job_url=job_url, headless=headless)
        except Exception as e:
            st.error(f"Automation failed: {e}")
            st.stop()

    st.success("Automation run finished.")
    st.write("**Run Steps**")
    for step in result.steps:
        st.write(f"- {step}")

    if result.paused_before_submit:
        st.info("Paused before submit. Review manually and submit yourself.")
