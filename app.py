import streamlit as st
from components import ticker

st.set_page_config(page_title="Aktienfinder", page_icon="📈", layout="wide")
with open("assets/style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
ticker.laufband()
st.navigation([
    st.Page("views/screener.py", title="Aktien-Screener", icon="🔍", default=True),
    st.Page("views/valuefinder.py", title="Value-Finder", icon="💎", url_path="value"),
    st.Page("views/bewegungen.py", title="Tagesbewegungen", icon="📈"),
    st.Page("views/analyse.py", title="Aktienanalyse", icon="📊"),
    st.Page("views/barometer.py", title="Börsenbarometer", icon="🌍"),
    st.Page("views/watchlist.py", title="Watchlist", icon="⭐", url_path="watchlist"),
]).run()
