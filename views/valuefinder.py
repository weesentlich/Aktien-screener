import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from components.metric_cards import karten
from components.tables import ergebnis
from data.data_quality import zeile, in_kurswaehrung

# grosse Banken und Versicherer, falls Yahoo die Branche nicht liefert
FINANZ = set("""SREN.SW ZURN.SW SLHN.SW UBSG.SW BAER.SW BALN.SW HELN.SW VONN.SW CMBN.SW
JPM BAC WFC C GS MS ALV.DE MUV2.DE HNR1.DE DBK.DE CBK.DE TLX.DE HSBA.L BARC.L LLOY.L
NWG.L STAN.L AV.L LGEN.L PRU.L PHNX.L MNG.L 8306.T 8316.T 8411.T 8766.T 8725.T 8750.T""".split())

@st.cache_data(ttl=3600, show_spinner=False)
def geldfluss(k):
    t = yf.Ticker(k)
    reihe = zeile(t.cashflow, "Free Cash Flow").head(4)
    aktien = zeile(t.balance_sheet, "Ordinary Shares Number").iloc[0]
    t.history(period="5d")
    return in_kurswaehrung(k, t, min(reihe.mean(), reihe.iloc[0]) / aktien)

def rechne(fcf, wachstum, zins):
    jahre, c = [], fcf
    for jahr in range(1, 11):
        c *= 1 + wachstum
        jahre.append((jahr, c, c / (1 + zins) ** jahr))
    endwert = c * 1.02 / (zins - 0.02) / (1 + zins) ** 10
    return sum(j[2] for j in jahre) + endwert, jahre, endwert

st.title("💎 Value-Finder")
df, _ = ergebnis()
if df is None:
    st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
    st.stop()

abschlag = st.slider("Mindestabschlag %", 10, 50, 30)
with st.expander("⚙️ Annahmen"):
    stufe = st.radio("Qualität", [40, 32],
