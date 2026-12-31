import streamlit as st

st.set_page_config(page_title="AgriOpt | Irrigation Planning", page_icon="🌱", layout="wide")

from views import home, cotton, farm, trust

PAGES = {
    "Overview": home,
    "Cotton field": cotton,
    "Multi-crop farm": farm,
    "Trust Lab": trust,
}

st.sidebar.title("🌱 AgriOpt")
st.sidebar.caption("Evidence-aware irrigation planning")
selection = st.sidebar.radio("Navigate", list(PAGES))
PAGES[selection]
