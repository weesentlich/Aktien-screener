import plotly.graph_objects as go
import streamlit as st
from data.market_data import kurse

ZEIT = {"1T": ("1d", "5m", 0), "5T": ("5d", "15m", 0), "1M": ("10y", "1d", 1), "6M": ("10y", "1d", 6),
        "1J": ("10y", "1d", 12), "3J": ("10y", "1d", 36), "5J": ("10y", "1d", 60)}

def kerzen(k, z):
    zeit = st.segmented_control("Zeitraum", list(ZEIT), default="1J") or "1J"
    h = kurse(k, *ZEIT[zeit])
    if h.empty:
        st.write("Keine Kurse für diesen Zeitraum.")
        return
    x = h.index.strftime("%d.%m. %H:%M" if zeit in ("1T", "5T") else "%d.%m.%Y")
    f = go.Figure(go.Candlestick(x=x, open=h["Open"], high=h["High"], low=h["Low"], close=h["Close"], name="Kurs"))
    for spalte, farbe in [("S50", "#1f5eea"), ("S200", "#e8871e")]:
        f.add_scatter(x=x, y=h[spalte], name=spalte, line_color=farbe)
    f.add_hrect(y0=z["Zone unten"], y1=z["Zone oben"], fillcolor="#2e9e6b", opacity=0.15, line_width=0)
    f.add_hline(y=z["Stopp unter"], line_dash="dash", line_color="#c0392b", annotation_text="Stopp")
    f.update_layout(template="plotly_white", height=520, dragmode="pan", hovermode="x unified",
                    showlegend=False, xaxis_rangeslider_visible=False, margin=dict(l=10, r=10, t=10, b=10))
    f.update_xaxes(type="category", nticks=8)
    f.update_yaxes(side="right")
    st.plotly_chart(f, theme=None, config={"scrollZoom": True})
