from pathlib import Path
import streamlit as st

def load_theme():
    css_path = Path(__file__).resolve().parents[1] / "assets" / "style.css"
    st.markdown(css_path.read_text(encoding="utf-8"), unsafe_allow_html=True)
