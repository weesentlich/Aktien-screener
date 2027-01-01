import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from components.ticker import WERTE
from data.market_data import kurse

namen = list(WERTE)
GRUPPEN = {"📈 Indizes": namen[:8], "🛢️ Rohstoffe": namen[9:16], "💱 Bitcoin und Devisen": [namen[8]] + namen[16:]}
ZEIT = {"1T": ("1d", "5m"), "5T": ("5d", "30m"), "1M": ("1mo", "60m"), "3M": ("3mo", "1d"), "6M": ("6mo", "1d"),
        "YTD": ("ytd", "1d"), "1J": ("1y", "1d"), "5J": ("5y", "1wk"), "Alle": ("max", "1mo")}
GRUEN, ROT = "#26a69a", "#ef5350"

def zeichne(h, n, schluessel):
    muster = "%d.%m. %H:%M" if h.index[-1] - h.index[0] < pd.Timedelta(days=40) else "%d.%m.%y"
    x = h.index.strftime(muster)
    farben = [GRUEN if c >= o else ROT for o, c in zip(h["Open"], h["Close"])]
    letzter = h["Close"].iloc[-1]
    fig = go.Figure()
    if h["Volume"].sum() > 0:
        fig.add_bar(x=x, y=h["Volume"], marker_color=farben, opacity=0.4, yaxis="y2", name="Volumen")
    fig.add_candlestick(x=x, open=h["Open"], high=h["High"], low=h["Low"], close=h["Close"], name="Kurs",
                        increasing=dict(line_color=GRUEN, fillcolor=GRUEN),
                        decreasing=dict(line_color=ROT, fillcolor=ROT))
    fig.add_hline(y=letzter, line=dict(color=farben[-1], width=1, dash="dot"))
    fig.add_annotation(x=1, xref="paper", y=letzter, xanchor="left", showarrow=False,
                       text=f"{letzter:,.{n}f}", bgcolor=farben[-1], font=dict(color="white", size=11))
    fig.update_layout(template="plotly_white", height=460, margin=dict(l=0, r=70, t=10, b=0),
                      showlegend=False, dragmode="pan", hovermode="x unified", newshape=dict(line_color="#1f5eea"),
                      xaxis=dict(type="category", nticks=8, rangeslider_visible=False),
                      yaxis=dict(side="right", tickformat=f",.{n}f"),
                      yaxis2=dict(overlaying="y", visible=False, range=[0, h["Volume"].max() * 5 or 1]))
    st.plotly_chart(fig, key=schluessel, config={"scrollZoom": True, "displaylogo": False,
                    "modeBarButtonsToAdd": ["drawline", "drawrect", "eraseshape"]})

def fenster(gruppe):
    name = st.pills("Wert", GRUPPEN[gruppe], default=GRUPPEN[gruppe][0], key=f"wert {gruppe}",
                    label_visibility="collapsed") or GRUPPEN[gruppe][0]
    oben = st.container()
    zeit = st.segmented_control("Zeitraum", list(ZEIT), default="1J", key=f"zeit {gruppe}",
                                label_visibility="collapsed") or "1J"
    k = WERTE[name]
    n = 4 if "CHF" in name else 2
    with oben:
        try:
            h = kurse(k, *ZEIT[zeit]).dropna(subset=["Open", "High", "Low", "Close"])
            if h.empty:
                st.info("Für diesen Zeitraum gibt es noch keine Daten.")
                return
            z = h.iloc[-1]
            veraenderung = (z["Close"] / h["Close"].iloc[0] - 1) * 100
            farbe = "green" if veraenderung >= 0 else "red"
            st.markdown(f"**{name}** · E {z['Open']:,.{n}f} · H {z['High']:,.{n}f} · T {z['Low']:,.{n}f} · "
                        f"S {z['Close']:,.{n}f} · :{farbe}[{veraenderung:+.2f} % ({zeit})]")
            zeichne(h, n, f"chart {gruppe}")
        except Exception:
            st.warning("Zurzeit keine Daten. Bitte später nochmals versuchen.")

def knoepfe():
    for spalte, gruppe in zip(st.columns(3), GRUPPEN):
        if spalte.button(gruppe, width="stretch"):
            st.dialog(gruppe, width="large")(fenster)(gruppe)
