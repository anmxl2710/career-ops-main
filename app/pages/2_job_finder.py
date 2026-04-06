import streamlit as st

from components.ui import hero, inject_styles
from services.scan_service import run_scan


st.set_page_config(page_title="Job Finder", page_icon=":mag:", layout="wide")
inject_styles()
hero("Job Finder", "Discover matching openings and append to data/pipeline.md")

st.write("This uses your `portals.yml` queries and title filters.")

if st.button("Run Scan Now", type="primary"):
    with st.spinner("Scanning job sources..."):
        result = run_scan()
    st.success("Scan completed.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Queries", result["queries_executed"])
    c2.metric("Found", result["found_total"])
    c3.metric("Relevant", result["relevant_total"])
    c4.metric("Added to pipeline", result["added_to_pipeline"])

    st.subheader("Matching Jobs")
    for job in result["jobs"][:30]:
        st.markdown(f"- [{job['title']}]({job['url']}) — `{job['company']}`")
