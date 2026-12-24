import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf

ZEIT = {"1T": ("1d", "5m", 0), "5T": ("5d", "15m", 0), "1M": ("10y", "1d", 1), "6M": ("10y", "1d", 6),
        "1J": ("10y", "1d", 12), "3J": ("10y", "1d", 36), "5J": ("10y", "1d", 60)}
ANZEIGE = ["Fibonacci", "Kaufzone", "50er-Linie", "200er-Linie", "Volumen", "RSI"]

@st.cache_data(ttl=300, show_spinner=False)
def kurse(k, periode, intervall, monate):
    h = yf.Ticker(k).history(period=periode, interval=intervall).dropna(subset=["Close"])
    c = h["Close"]
    h["S50"], h["S200"] = c.rolling(50).mean(), c.rolling(200).mean()
    diff = c.diff()
    auf, ab = diff.clip(lower=0).rolling(14).mean(), -diff.clip(upper=0).rolling(14).mean()
    h["RSI"] = 100 * auf / (auf + ab)
    if monate and not h.empty:
        h = h[h.index >= h.index[-1] - pd.DateOffset(months=monate)]
    return h

@st.cache_data(ttl=900, show_spinner=False)
def firma(k):
    t = yf.Ticker(k)
    daten = {}
    for feld in ["day_high", "day_low", "year_high", "year_low", "last_volume", "market_cap", "currency"]:
        try:
            daten[feld] = t.fast_info[feld]
        except Exception:
            daten[feld] = None
    try:
        info = t.info
    except Exception:
        info = {}
    for feld in ["sector", "country", "trailingPE"]:
        daten[feld] = info.get(feld)
    try:
        div = t.dividends
        daten["div"] = div[div.index >= pd.Timestamp.now(tz=div.index.tz) - pd.DateOffset(years=1)].sum()
    except Exception:
        daten["div"] = None
    try:
        j = t.income_stmt.loc[["Total Revenue", "Net Income"]].T.sort_index()
        j.index = j.index.year.astype(str)
        daten["jahre"] = j.rename(columns={"Total Revenue": "Umsatz", "Net Income": "Gewinn"})
    except Exception:
        daten["jahre"] = None
    return daten

def zahl(x, stellen=2):
    return "–" if x is None or pd.isna(x) else f"{x:,.{stellen}f}"

def mindestens(x, grenze):
    return bool(pd.notna(x) and x >= grenze)

def chart(k, z):
    zeit = st.radio("Zeitraum", list(ZEIT), index=4, horizontal=True)
    art = st.radio("Darstellung", ["Kerzen", "Linie"], horizontal=True)
    an = st.pills("Anzeigen", ANZEIGE, selection_mode="multi", default=["Kaufzone", "50er-Linie", "Volumen"])
    h = kurse(k, *ZEIT[zeit])
    if h.empty:
        st.write("Für diesen Zeitraum gibt es keine Kurse.")
        return
    x = h.index.strftime("%d.%m. %H:%M" if zeit in ("1T", "5T") else "%d.%m.%Y")
    extra = [n for n in ("Volumen", "RSI") if n in an]
    f = make_subplots(rows=1 + len(extra), cols=1, shared_xaxes=True, vertical_spacing=0.03,
                      row_heights=[0.66] + [0.17] * len(extra))
    if art == "Kerzen":
        f.add_trace(go.Candlestick(x=x, open=h["Open"], high=h["High"], low=h["Low"], close=h["Close"], name="Kurs"), 1, 1)
    else:
        f.add_trace(go.Scatter(x=x, y=h["Close"], name="Kurs", line_color="#6c55e0"), 1, 1)
    for name, spalte, farbe in [("50er-Linie", "S50", "#2a78d6"), ("200er-Linie", "S200", "#e8871e")]:
        if name in an:
            f.add_trace(go.Scatter(x=x, y=h[spalte], name=name, line=dict(color=farbe, width=1.5)), 1, 1)
    if "Fibonacci" in an:
        hoch, tief = h["High"].max(), h["Low"].min()
        for p in (0, 0.382, 0.5, 0.618, 1):
            f.add_hline(y=hoch - p * (hoch - tief), line_dash="dot", line_color="#8d86c9",
                        annotation_text=f"{p:.1%}", row=1, col=1)
    if "Kaufzone" in an:
        f.add_hrect(y0=z["Zone unten"], y1=z["Zone oben"], fillcolor="#2e9e6b", opacity=0.13, line_width=0, row=1, col=1)
        f.add_hline(y=z["Stopp unter"], line_dash="dash", line_color="#c0392b", annotation_text="Stopp", row=1, col=1)
    for nr, name in enumerate(extra, 2):
        if name == "Volumen":
            f.add_trace(go.Bar(x=x, y=h["Volume"], name=name, marker_color="#b9b0ee"), nr, 1)
        else:
            f.add_trace(go.Scatter(x=x, y=h["RSI"], name=name, line_color="#9b4dca"), nr, 1)
            for grenze in (30, 70):
                f.add_hline(y=grenze, line_dash="dot", line_color="#aaaaaa", row=nr, col=1)
    f.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white", height=620,
                    hovermode="x unified", dragmode="pan", margin=dict(l=10, r=10, t=10, b=10),
                    font_color="#222244", showlegend=False, xaxis_rangeslider_visible=False)
    f.update_xaxes(type="category", nticks=8)
    f.update_yaxes(side="right")
    st.plotly_chart(f, theme=None, config={"scrollZoom": True, "displaylogo": False})

def zeige(df):
    namen = dict(zip(df["Kürzel"], df["Name"]))
    if st.session_state.get("wahl") not in namen:
        st.session_state.pop("wahl", None)
    k = st.selectbox("Aktie im Detail", list(namen), format_func=lambda x: f"{namen[x]} ({x})", key="wahl")
    z = df[df["Kürzel"] == k].iloc[0]
    d = firma(k)
    st.subheader(f"{namen[k]} ({k})")
    st.write(f"{d['sector'] or '–'} · {d['country'] or '–'} · {d['currency'] or '–'} · Status: **{z['Status']}**")
    rendite = d["div"] / z["Kurs"] * 100 if d["div"] is not None else None
    werte = [("Kurs", zahl(z["Kurs"])), ("Tageshoch", zahl(d["day_high"])), ("Tagestief", zahl(d["day_low"])),
             ("52W-Hoch", zahl(d["year_high"])), ("52W-Tief", zahl(d["year_low"])),
             ("Volumen", zahl(d["last_volume"], 0)),
             ("Börsenwert (Mrd.)", zahl(d["market_cap"] / 1e9 if d["market_cap"] else None, 1)),
             ("KGV", zahl(d["trailingPE"], 1)), ("Dividende %", zahl(rendite))]
    kacheln = "".join(f"<div class='kachel'><small>{n}</small><br><b>{w}</b></div>" for n, w in werte)
    st.markdown(f"<div class='raster'>{kacheln}</div><br>", unsafe_allow_html=True)
    chart(k, z)
    a, b, c = st.columns(3)
    with a:
        st.markdown("**Buffett-Prüfung**")
        for name, ok in [("EK-Rendite ≥ 15 %", z["EK-Rendite %"] >= 15), ("Marge ≥ 10 %", z["Marge %"] >= 10),
                         ("Schulden/EK ≤ 0.5", z["Schulden/EK"] <= 0.5), ("Wachstum ≥ 5 %", z["Wachstum %"] >= 5),
                         ("Geldfluss positiv", pd.notna(z["Innerer Wert"])),
                         ("Sicherheitsmarge ≥ 25 %", mindestens(z["Sicherheit %"], 25))]:
            st.write(("✅ " if ok else "❌ ") + name)
    with b:
        st.markdown("**Einstieg**")
        st.write(f"Kaufzone: {zahl(z['Zone unten'])} bis {zahl(z['Zone oben'])}")
        st.write(f"Stopp unter: {zahl(z['Stopp unter'])}")
        st.write(f"Innerer Wert: {zahl(z['Innerer Wert'])}")
        st.write(f"Chart: {z['Chart']}")
    with c:
        st.markdown("**Umsatz und Gewinn**")
        if d["jahre"] is not None:
            st.bar_chart(d["jahre"], stack=False, height=220)

def tabelle(df):
    def klick():
        zellen = st.session_state["tabelle"]["selection"]["cells"]
        if zellen:
            st.session_state["wahl"] = df["Kürzel"].iloc[zellen[0][0]]
    st.dataframe(df, key="tabelle", on_select=klick, selection_mode="single-cell", hide_index=True)
