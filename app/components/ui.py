import streamlit as st


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.2rem; max-width: 1100px;}
        .hero {
          background: linear-gradient(135deg, #1f2937, #334155);
          border-radius: 14px; padding: 18px 20px; color: #fff;
          margin-bottom: 16px;
        }
        .metric-card {
          background: #111827; border: 1px solid #1f2937;
          border-radius: 12px; padding: 14px; margin: 8px 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h2 style="margin:0">{title}</h2>'
        f'<p style="margin:6px 0 0 0">{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
