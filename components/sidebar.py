import json
import urllib.request
import pandas as pd
import streamlit as st
from maerkte import MAERKTE

# Markt: (TradingView-Land, Börsen, Yahoo-Endung)
WELT = {"🇨🇭 Schweiz": ("switzerland", ["SIX"], ".SW"), "🇩🇪 Deutschland": ("germany", ["XETR"], ".DE"),
        "🇬🇧 London": ("uk", ["LSE"], ".L"), "🇯🇵 Japan": ("japan", ["TSE"], ".T"),
        "🇺🇸 USA": ("america", ["NYSE", "NASDAQ", "AMEX"], "")}
SORT = {"💰 Umsatz": "umsatz", "📊 Stückzahl": "stueck", "🏢 Börsenwert": "wert"}

@st.cache_data(ttl=3600, show_spinner="Aktienliste wird geladen ...")
def lade(markt):
    land, boersen, endung = WELT[markt]
    spalten = ["name", "close", "average_volume_10d_calc", "market_cap_basic"]
    frage = {"filter": [{"left": "exchange", "operation": "in_range", "right": boersen},
                        {"left": "type", "operation": "equal", "right": "stock"}],
             "columns": spalten, "range": [0, 20000]}
    anfrage = urllib.request.Request(f"https://scanner.tradingview.com/{land}/scan", json.dumps(frage).encode(),
                                     {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=60) as a:
        df = pd.DataFrame([z["d"] for z in json.load(a)["data"]], columns=spalten)
    df = df[~df["name"].str.contains("/")]
    df["stueck"] = df["average_volume_10d_calc"].fillna(0)
    df["umsatz"] = df["stueck"] * df["close"].fillna(0)
    df["wert"] = df["market_cap_basic"].fillna(0)
    df["k"] = df["name"].str.rstrip(".").str.replace("[._]", "-", regex=True) + endung
    return df

def auswahl():
    with st.sidebar:
        oben = st.container()
        markt = st.pills("Börsenplatz", list(WELT) + ["⭐ Listen"], default="🇨🇭 Schweiz") or "🇨🇭 Schweiz"
        titel = []
        if markt == "⭐ Listen":
            laender = st.multiselect("Länder", list(MAERKTE), default=["Europa"])
            titel = " ".join(MAERKTE[x] for x in laender).split()
        else:
            nach = SORT[st.pills("Sortieren nach", list(SORT), default="💰 Umsatz") or "💰 Umsatz"]
            anzahl = st.segmented_control("Anzahl", [25, 50, 100, 200, "Alle"], default=50) or 50
            try:
                df = lade(markt).sort_values(nach, ascending=False)
                st.caption(f"{len(df)} Aktien verfügbar")
                titel = df["k"].tolist() if anzahl == "Alle" else df["k"].head(anzahl).tolist()
            except Exception as e:
                st.error(f"Liste nicht geladen: {e}")
        with st.expander("📝 Titel ändern"):
            liste = st.text_area("Kürzel", " ".join(titel), label_visibility="collapsed").split()
        start = oben.button(f"🔍 {len(liste)} Aktien prüfen", type="primary", disabled=not liste)
    return liste, start
