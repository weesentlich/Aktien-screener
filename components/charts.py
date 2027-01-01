import plotly.graph_objects as go
import streamlit as st
from data.market_data import kurse

ZEIT = {"1T": ("1d", "5m", 0), "5T": ("5d", "15m", 0), "1M": ("10y", "1d", 1), "6M": ("10y", "1d", 6),
        "1J": ("10y", "1d", 12), "3J": ("10y", "1d", 36), "5J": ("10y", "1d", 60)}
ANZEIGE = ["Kaufzone", "Fibonacci", "50er-Linie", "200er-Linie", "Volumen", "RSI"]
GRUEN, ROT = "#26a69a", "#ef5350"

def kerzen(k, z):
    oben = st.container()
    links, rechts = st.columns([4, 1], vertical_alignment="center")
    zeit = links.segmented_control("Zeitraum", list(ZEIT), default="1J", label_visibility="collapsed") or "1J"
    with rechts.popover("⚙️ Anzeige", width="stretch"):
        art = st.segmented_control("Darstellung", ["Kerzen", "Linie"], default="Kerzen") or "Kerzen"
        an = st.pills("Einblenden", ANZEIGE, selection_mode="multi", default=["Kaufzone", "200er-Linie", "Volumen"])
    h = kurse(k, *ZEIT[zeit])
    if h.empty:
        oben.info("Keine Kurse für diesen Zeitraum.")
        return
    x = h.index.strftime("%d.%m. %H:%M" if zeit in ("1T", "5T") else "%d.%m.%y")
    farben = [GRUEN if c >= o else ROT for o, c in zip(h["Open"], h["Close"])]
    letzter = h["Close"].iloc[-1]
    f = go.Figure()
    if "Volumen" in an and h["Volume"].sum() > 0:
        f.add_bar(x=x, y=h["Volume"], name="Volumen", marker_color=farben, opacity=0.35, yaxis="y2")
    if art == "Kerzen":
        f.add_candlestick(x=x, open=h["Open"], high=h["High"], low=h["Low"], close=h["Close"], name="Kurs",
                          increasing=dict(line_color=GRUEN, fillcolor=GRUEN),
                          decreasing=dict(line_color=ROT, fillcolor=ROT))
    else:
        f.add_scatter(x=x, y=h["Close"], name="Kurs", line=dict(color="#1f5eea", width=2))
    for name, spalte, farbe in [("50er-Linie", "S50", "#1f5eea"), ("200er-Linie", "S200", "#e8871e")]:
        if name in an:
            f.add_scatter(x=x, y=h[spalte], name=name, line=dict(color=farbe, width=1.5))
    if "Fibonacci" in an:
        hoch, tief = h["High"].max(), h["Low"].min()
        for p in (0, 0.382, 0.5, 0.618, 1):
            f.add_hline(y=hoch - p * (hoch - tief), line=dict(dash="dot", color="#8d86c9", width=1),
                        annotation_text=f"{p:.1%}")
    if "Kaufzone" in an:
        f.add_hrect(y0=z["Zone unten"], y1=z["Zone oben"], fillcolor=GRUEN, opacity=0.12, line_width=0,
                    annotation_text="Kaufzone", annotation_position="top left")
        f.add_hline(y=z["Stopp unter"], line=dict(dash="dash", color="#c0392b", width=1), annotation_text="Stopp")
    f.add_hline(y=letzter, line=dict(color=farben[-1], width=1, dash="dot"))
    f.add_annotation(x=1, xref="paper", y=letzter, xanchor="left", showarrow=False, text=f"{letzter:,.2f}",
                     bgcolor=farben[-1], font=dict(color="white", size=11))
    f.update_layout(template="plotly_white", height=500, margin=dict(l=0, r=70, t=10, b=0), showlegend=False,
                    dragmode="pan", hovermode="x unified", newshape=dict(line_color="#1f5eea"),
                    xaxis=dict(type="category", nticks=8, rangeslider_visible=False),
                    yaxis=dict(side="right"),
                    yaxis2=dict(overlaying="y", visible=False, range=[0, h["Volume"].max() * 5 or 1]))
    if "RSI" in an:
        f.update_layout(height=620, yaxis_domain=[0.25, 1], yaxis2_domain=[0.25, 1],
                        yaxis3=dict(domain=[0, 0.18], side="right", range=[0, 100], tickvals=[30, 70]),
                        xaxis_anchor="y3")
        f.add_scatter(x=x, y=h["RSI"], name="RSI", line=dict(color="#9b4dca", width=1.5), yaxis="y3")
    oben.plotly_chart(f, theme=None, config={"scrollZoom": True, "displaylogo": False,
                      "modeBarButtonsToAdd": ["drawline", "drawrect", "eraseshape"]})
