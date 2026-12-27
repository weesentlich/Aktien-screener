import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from data.market_data import kurse

ZEIT = {"1T": ("1d", "5m", 0), "5T": ("5d", "15m", 0), "1M": ("10y", "1d", 1), "6M": ("10y", "1d", 6),
        "1J": ("10y", "1d", 12), "3J": ("10y", "1d", 36), "5J": ("10y", "1d", 60)}
ANZEIGE = ["Kaufzone", "Fibonacci", "50er-Linie", "200er-Linie", "Volumen", "RSI"]

def kerzen(k, z):
    zeit = st.segmented_control("Zeitraum", list(ZEIT), default="1J") or "1J"
    art = st.segmented_control("Darstellung", ["Kerzen", "Linie"], default="Kerzen") or "Kerzen"
    an = st.pills("Anzeigen", ANZEIGE, selection_mode="multi",
                  default=["Kaufzone", "50er-Linie", "200er-Linie", "Volumen"])
    h = kurse(k, *ZEIT[zeit])
    if h.empty:
        st.write("Keine Kurse für diesen Zeitraum.")
        return
    x = h.index.strftime("%d.%m. %H:%M" if zeit in ("1T", "5T") else "%d.%m.%Y")
    extra = [n for n in ("Volumen", "RSI") if n in an]
    f = make_subplots(rows=1 + len(extra), cols=1, shared_xaxes=True, vertical_spacing=0.03,
                      row_heights=[0.66] + [0.17] * len(extra))
    if art == "Kerzen":
        f.add_trace(go.Candlestick(x=x, open=h["Open"], high=h["High"], low=h["Low"],
                                   close=h["Close"], name="Kurs"), 1, 1)
    else:
        f.add_trace(go.Scatter(x=x, y=h["Close"], name="Kurs", line_color="#1f5eea"), 1, 1)
    for name, spalte, farbe in [("50er-Linie", "S50", "#1f5eea"), ("200er-Linie", "S200", "#e8871e")]:
        if name in an:
            f.add_trace(go.Scatter(x=x, y=h[spalte], name=name, line=dict(color=farbe, width=1.5)), 1, 1)
    if "Fibonacci" in an:
        hoch, tief = h["High"].max(), h["Low"].min()
        for p in (0, 0.382, 0.5, 0.618, 1):
            f.add_hline(y=hoch - p * (hoch - tief), line_dash="dot", line_color="#8d86c9",
                        annotation_text=f"{p:.1%}", row=1, col=1)
    if "Kaufzone" in an:
        f.add_hrect(y0=z["Zone unten"], y1=z["Zone oben"], fillcolor="#2e9e6b", opacity=0.15,
                    line_width=0, row=1, col=1)
        f.add_hline(y=z["Stopp unter"], line_dash="dash", line_color="#c0392b",
                    annotation_text="Stopp", row=1, col=1)
    for nr, name in enumerate(extra, 2):
        if name == "Volumen":
            f.add_trace(go.Bar(x=x, y=h["Volume"], name=name, marker_color="#8fb0f5"), nr, 1)
        else:
            f.add_trace(go.Scatter(x=x, y=h["RSI"], name=name, line_color="#9b4dca"), nr, 1)
            for grenze in (30, 70):
                f.add_hline(y=grenze, line_dash="dot", line_color="#aaaaaa", row=nr, col=1)
    f.update_layout(template="plotly_white", height=580, dragmode="pan", hovermode="x unified",
                    showlegend=False, xaxis_rangeslider_visible=False, margin=dict(l=10, r=10, t=10, b=10))
    f.update_xaxes(type="category", nticks=8)
    f.update_yaxes(side="right")
    st.plotly_chart(f, theme=None, config={"scrollZoom": True, "displaylogo": False})
