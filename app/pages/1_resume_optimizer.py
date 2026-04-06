import streamlit as st

from components.ui import hero, inject_styles
from services.resume_service import (
    extract_text_from_uploaded_pdf,
    load_current_cv,
    normalize_resume_to_markdown,
    optimize_resume,
    save_cv,
)
from services.storage import load_profile


st.set_page_config(page_title="Resume Optimizer", page_icon=":memo:", layout="wide")
inject_styles()
hero("Resume Optimizer", "Upload, normalize, optimize, and save to cv.md")

profile = load_profile()
target_roles = profile.get("target_roles", {}).get("primary", [])
st.write("Target roles:", ", ".join(target_roles) if target_roles else "Not configured")

uploaded = st.file_uploader("Upload resume PDF", type=["pdf"])
if uploaded:
    raw = extract_text_from_uploaded_pdf(uploaded.read())
    md = normalize_resume_to_markdown(raw)
    st.subheader("Extracted Markdown Preview")
    st.code(md[:8000] or "(No text extracted)")
    if st.button("Save as cv.md"):
        save_cv(md)
        st.success("Saved to cv.md")

current_cv = load_current_cv()
st.subheader("Current CV (source of truth)")
edited = st.text_area("Edit cv.md content", value=current_cv, height=320)

if st.button("Run Optimization Suggestions"):
    result = optimize_resume(edited, target_roles)
    st.subheader("Optimized Version Preview")
    st.code(result.optimized_markdown[:10000])
    st.subheader("Suggestions")
    for s in result.suggestions:
        st.write(f"- {s}")
    if st.button("Save Optimized CV to cv.md"):
        save_cv(result.optimized_markdown)
        st.success("Optimized CV saved.")
