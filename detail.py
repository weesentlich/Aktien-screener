import html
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

def haken(ok, text):
    st.write(("✅ " if ok else "❌ ") + text)

def chart(k, z):
    zeit = st.segmented_control("Zeitraum", list(ZEIT), default="1J") or "1J"
    art = st.segmented_control("Darstellung", ["Kerzen", "Linie"], default="Kerzen") or "Kerzen"
    an = st.pills("Anzeigen", ANZEIGE, selection_mode="multi",
                  default=["Kaufzone", "50er-Linie", "200er-Linie", "Volumen"])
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
        f.add_hrect(y0=z["Zone unten"], y1=z["Zone oben"], fillcolor="#2e9e6b", opacity=0.15, line_width=0,
                    annotation_text="Kaufzone", row=1, col=1)
        f.add_hline(y=z["Stopp unter"], line_dash="dash", line_color="#c0392b", annotation_text="Stopp", row=1, col=1)
    for nr, name in enumerate(extra, 2):
        if name == "Volumen":
            f.add_trace(go.Bar(x=x, y=h["Volume"], name=name, marker_color="#8fb0f5"), nr, 1)
        else:
            f.add_trace(go.Scatter(x=x, y=h["RSI"], name=name, line_color="#9b4dca"), nr, 1)
            for grenze in (30, 70):
                f.add_hline(y=grenze, line_dash="dot", line_color="#aaaaaa", row=nr, col=1)
    f.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white", height=560,
                    hovermode="x unified", dragmode="pan", margin=dict(l=10, r=10, t=10, b=10),
                    font_color="#14213d", showlegend=False, xaxis_rangeslider_visible=False)
    f.update_xaxes(type="category", nticks=8)
    f.update_yaxes(side="right")
    st.plotly_chart(f, theme=None, config={"scrollZoom": True, "displaylogo": False})

def zeige(df):
    namen = dict(zip(df["Kürzel"], df["Name"]))
    if st.session_state.get("wahl") not in namen:
        st.session_state.pop("wahl", None)
    k = st.selectbox("Aktie suchen", list(namen), format_func=lambda x: f"{namen[x]} ({x})", key="wahl")
    z = df[df["Kürzel"] == k].iloc[0]
    d = firma(k)
    punkte, kurs, waehrung = int(z["Buffett /6"]), z["Kurs"], d["currency"] or ""
    boerse = f"{d['market_cap'] / 1e9:,.1f} Mrd. {waehrung}" if d["market_cap"] else "–"

    links, rechts = st.columns([3, 1])
    with links:
        st.subheader(f"{namen[k]} ({k})")
        st.write(f"{d['sector'] or '–'} | {d['country'] or '–'} | Börsenwert: {boerse}")
    with rechts:
        if z["Chart"] == "KAUFZONE + Signal":
            klasse, text = ("gruen", "✅ Kaufsignal aktiv") if punkte == 6 else ("gelb", "⚠️ Chartsignal, Buffett nicht erfüllt")
        else:
            klasse, text = "grau", z["Chart"]
        st.markdown(f"<div class='signal {klasse}'>{text}<br><small>Buffett {punkte}/6</small></div>", unsafe_allow_html=True)

    def abstand(wert):
        return f"{(kurs / wert - 1) * 100:+.1f} %" if wert else ""

    rendite = d["div"] / kurs * 100 if d["div"] is not None else None
    werte = [("Kurs", zahl(kurs), f"{z['Heute %']:+.2f} %"), ("Tageshoch", zahl(d["day_high"]), ""),
             ("Tagestief", zahl(d["day_low"]), ""), ("52W-Hoch", zahl(d["year_high"]), abstand(d["year_high"])),
             ("52W-Tief", zahl(d["year_low"]), abstand(d["year_low"])), ("Volumen", zahl(d["last_volume"], 0), ""),
             ("KGV", zahl(d["trailingPE"], 1), ""), ("Dividende %", zahl(rendite), "")]
    kacheln = "".join(f"<div class='kachel'><small>{n}</small><br><b>{w}</b><i>{i}</i></div>" for n, w, i in werte)
    st.markdown(f"<div class='raster'>{kacheln}</div><br>", unsafe_allow_html=True)

    with st.container(key="karte_chart"):
        chart(k, z)

    jahr = kurse(k, "10y", "1d", 12)
    a, b, c, e = st.columns(4)
    with a, st.container(key="karte_analyse"):
        st.markdown("**💡 Unsere Analyse**")
        grad = punkte * 60
        st.markdown(f"<div class='ring' style='background:conic-gradient(#1faa59 {grad}deg,#e5e8f2 {grad}deg)'><div>{punkte}/6</div></div>", unsafe_allow_html=True)
        haken(z["EK-Rendite %"] >= 15, "EK-Rendite ≥ 15 %")
        haken(z["Marge %"] >= 10, "Marge ≥ 10 %")
        haken(z["Schulden/EK"] <= 0.5, "Schulden/EK ≤ 0.5")
        haken(z["Wachstum %"] >= 5, "Wachstum ≥ 5 %")
        haken(pd.notna(z["Innerer Wert"]), "Geldfluss positiv")
        haken(pd.notna(z["Sicherheit %"]) and z["Sicherheit %"] >= 25, "Marge zum Wert ≥ 25 %")
    with b, st.container(key="karte_wert"):
        st.markdown("**🧮 Bewertung**")
        st.write(f"Innerer Wert: **{zahl(z['Innerer Wert'])}**")
        st.write(f"Aktueller Kurs: **{zahl(kurs)}**")
        st.write(f"Sicherheitsmarge: **{zahl(z['Sicherheit %'], 0)} %** (Ziel 25 %)")
        sm = z["Sicherheit %"]
        st.progress(0.0 if pd.isna(sm) else min(max(sm / 100, 0.0), 1.0))
    with c, st.container(key="karte_technik"):
        st.markdown("**📊 Technische Signale**")
        if not jahr.empty:
            haken(pd.notna(jahr["S200"].iloc[-1]) and kurs > jahr["S200"].iloc[-1], "Kurs über 200-Tage-Linie")
            haken(len(jahr) > 10 and jahr["S50"].iloc[-1] > jahr["S50"].iloc[-10], "50-Tage-Linie steigt")
        haken(z["Zone unten"] <= kurs <= z["Zone oben"], "Kurs in der Kaufzone")
        st.write(f"Zone: {zahl(z['Zone unten'])} bis {zahl(z['Zone oben'])}")
        st.write(f"Stopp unter: {zahl(z['Stopp unter'])}")
    with e, st.container(key="karte_daten"):
        st.markdown("**🏛️ Fundamentaldaten**")
        st.write(f"Börsenwert: **{boerse}**")
        st.write(f"EK-Rendite: **{z['EK-Rendite %']} %**")
        st.write(f"Marge: **{z['Marge %']} %**")
        st.write(f"Schulden/EK: **{z['Schulden/EK']}**")
        st.write(f"Gewinnwachstum: **{z['Wachstum %']} %**")

    links, rechts = st.columns([2, 1])
    with links, st.container(key="karte_vergleich"):
        st.markdown("**📋 Top Aktien im Vergleich**")
        top = df.sort_values(["Buffett /6", "Sicherheit %"], ascending=False).head(5)
        st.dataframe(top[["Name", "Kurs", "Innerer Wert", "Sicherheit %", "Buffett /6", "Status"]], hide_index=True)
    with rechts:
        urteil = ("erfüllt alle sechs Kriterien." if punkte == 6 else f"erfüllt {punkte} von 6 Kriterien und ist nach deinen Regeln kein Kauf.")
        st.markdown(f"<div class='fazit'><b>🎯 Fazit</b><br>{html.escape(namen[k])} {urteil}<br>Chart: {z['Chart']}.<br><small>Automatisch berechnet, keine Anlageberatung.</small></div>", unsafe_allow_html=True)

    if d["jahre"] is not None:
        with st.expander("Umsatz und Gewinn der letzten Jahre"):
            st.bar_chart(d["jahre"], stack=False, height=240)

def tabelle(df):
    def klick():
        zellen = st.session_state["tabelle"]["selection"]["cells"]
        if zellen:
            st.session_state["wahl"] = df["Kürzel"].iloc[zellen[0][0]]
    st.dataframe(df, key="tabelle", on_select=klick, selection_mode="single-cell", hide_index=True)
