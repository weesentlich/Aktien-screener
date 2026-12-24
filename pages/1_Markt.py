import streamlit as st
import design

design.zeige()
INDIZES = {"SMI": "^SSMI", "S&P 500": "^GSPC", "DAX": "^GDAXI", "Nikkei": "^N225", "FTSE 100": "^FTSE"}

st.title("🌍 Börsenbarometer")
kacheln = ""
for name, k in INDIZES.items():
    try:
        kurs, p = design.kurz(k)
        farbe = "#127a46" if p >= 0 else "#c0392b"
        kacheln += f"<div class='kachel'><small>{name}</small><br><b>{kurs:,.0f}</b><br><span style='color:{farbe}'>{p:+.2f} %</span></div>"
    except Exception:
        pass
st.markdown(f"<div class='raster'>{kacheln}</div><br>", unsafe_allow_html=True)

with st.container(key="karte_index"):
    name = st.radio("Index", list(INDIZES), horizontal=True)
    try:
        h = design.yf.Ticker(INDIZES[name]).history(period="1y").dropna()
        st.line_chart(h["Close"], height=380, color="#6c55e0")
    except Exception:
        st.write("Indexdaten zurzeit nicht verfügbar.")
