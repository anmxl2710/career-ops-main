import streamlit as st

from components.ui import hero, inject_styles
from services.fit_service import evaluate_url_fit
from services.report_service import save_fit_report


st.set_page_config(page_title="URL Fit Check", page_icon=":dart:", layout="wide")
inject_styles()
hero("URL Fit Check", "Paste a job URL and evaluate fit against your resume/profile.")

url = st.text_input("Job URL", placeholder="https://...")

if st.button("Evaluate Fit", type="primary") and url:
    with st.spinner("Analyzing job listing..."):
        try:
            result = evaluate_url_fit(url)
        except Exception as e:
            st.error(f"Could not analyze URL: {e}")
            st.stop()

    st.subheader(result.jd_title)
    st.metric("Fit Score", f"{result.score}/5")
    if result.score < 4.0:
        st.warning("Low fit based on current scoring logic. Recommendation: do not apply by default.")
    else:
        st.success("Strong fit detected.")

    col1, col2 = st.columns(2)
    with col1:
        st.write("**Strengths**")
        for s in result.strengths:
            st.write(f"- {s}")
    with col2:
        st.write("**Gaps**")
        for g in result.gaps:
            st.write(f"- {g}")

    st.info(f"Recommendation: {result.recommendation}")

    company_guess = url.replace("https://", "").replace("http://", "").split("/")[0].replace("www.", "")
    if st.button("Save Report to reports/"):
        report_path = save_fit_report(
            company=company_guess,
            role=result.jd_title[:120],
            url=url,
            score=result.score,
            strengths=result.strengths,
            gaps=result.gaps,
            recommendation=result.recommendation,
        )
        st.success(f"Report saved: {report_path}")
