import plotly.graph_objects as go
import streamlit as st
from components.ticker import WERTE, holen
from data.market_data import kurse

namen = list(WERTE)
GRUPPEN = {"📈 Indizes": namen[:8], "🛢️ Rohstoffe": namen[9:16], "💱 Bitcoin und Devisen": [namen[8]] + namen[16:]}
ZEIT = {"1M": "1mo", "6M": "6mo", "1J": "1y", "5J": "5y"}

def fenster(gruppe):
    name = st.pills("Wert", GRUPPEN[gruppe], default=GRUPPEN[gruppe][0], key=f"wert {gruppe}",
                    label_visibility="collapsed") or GRUPPEN[gruppe][0]
    zeit = st.segmented_control("Zeitraum", list(ZEIT), default="1J", key=f"zeit {gruppe}",
                                label_visibility="collapsed") or "1J"
    k = WERTE[name]
    n = 4 if "CHF" in name else 2
    try:
        h = kurse(k, ZEIT[zeit])
        stand = holen().get(k)
        kurs, p = stand if stand else (h["Close"].iloc[-1], 0)
        st.metric(name, f"{kurs:,.{n}f}", f"{p:+.2f} % zum Vortag" if stand else None)
        fig = go.Figure(go.Scatter(x=h.index, y=h["Close"], line=dict(color="#1f5eea", width=2)))
        fig.update_layout(template="plotly_white", height=320, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, key=f"chart {gruppe}")
        veraenderung = (h["Close"].iloc[-1] / h["Close"].iloc[0] - 1) * 100
        st.caption(f"Veränderung im Zeitraum {zeit}: {veraenderung:+.1f} %")
    except Exception:
        st.warning("Zurzeit keine Daten. Bitte später nochmals versuchen.")

def knoepfe():
    for spalte, gruppe in zip(st.columns(3), GRUPPEN):
        if spalte.button(gruppe, width="stretch"):
            st.dialog(gruppe, width="large")(fenster)(gruppe)
