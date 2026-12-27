import streamlit as st

def karten(werte):
    inhalt = "".join(f"<div class='kachel'><small>{n}</small><br><b>{w}</b></div>" for n, w in werte)
    st.markdown(f"<div class='raster'>{inhalt}</div>", unsafe_allow_html=True)
