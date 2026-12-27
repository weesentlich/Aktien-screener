import streamlit as st
from components.metric_cards import karten
from data.market_data import kurz, kurse

INDIZES = {"SMI": "^SSMI", "S&P 500": "^GSPC", "DAX": "^GDAXI", "Nikkei": "^N225", "FTSE 100": "^FTSE"}

st.title("🌍 Börsenbarometer")
werte = []
for name, k in INDIZES.items():
    try:
        kurs, p = kurz(k)
        werte.append((name, f"{kurs:,.0f} ({p:+.2f} %)"))
    except Exception:
        pass
karten(werte)
name = st.radio("Index", list(INDIZES), horizontal=True)
st.line_chart(kurse(INDIZES[name])["Close"], height=380)
