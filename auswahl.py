import json
import urllib.request
import pandas as pd
import streamlit as st

US = {"Alle": ["NYSE", "NASDAQ", "AMEX"], "NYSE": ["NYSE"], "Nasdaq": ["NASDAQ"], "American": ["AMEX"]}
# Name: (TradingView-Markt, Börse, Yahoo-Endung, Land)
WELT = {"🇨🇭 Schweiz": ("switzerland", "SIX", ".SW", "Switzerland"),
        "🇩🇪 Deutschland": ("germany", "XETR", ".DE", "Germany"),
        "🇬🇧 London": ("uk", "LSE", ".L", "United Kingdom"),
        "🇯🇵 Japan": ("japan", "TSE", ".T", "Japan"),
        "🇺🇸 USA": ("america", None, "", "United States")}
MAERKTE_WAHL = list(WELT) + ["⭐ Listen"]
SORT = {"💰 Umsatz": "Handelsumsatz", "📊 Stückzahl": "Stückzahl", "🏢 Börsenwert": "Börsenwert"}
STIL = """<style>
section[data-testid="stSidebar"] {min-width: 300px;}
section[data-testid="stSidebar"] [data-testid="stExpander"] {background: #ffffff; border-radius: 12px;}
section[data-testid="stSidebar"] .stButton button {padding: 0.7rem; font-size: 1.05rem;
  box-shadow: 0 6px 16px rgba(108,85,224,0.35);}
section[data-testid="stSidebar"] .stButton button:disabled {background: #b9b0ee;}
</style>"""

@st.cache_data(ttl=3600, show_spinner="Aktienliste wird geladen ...")
def lade(markt, boersen):
    land_tv, _, endung, _ = WELT[markt]
    spalten = ["name", "close", "average_volume_10d_calc", "market_cap_basic", "sector", "country"]
    frage = {"filter": [{"left": "exchange", "operation": "in_range", "right": list(boersen)},
                        {"left": "type", "operation": "equal", "right": "stock"}],
             "columns": spalten, "range": [0, 20000]}
    anfrage = urllib.request.Request(
        f"https://scanner.tradingview.com/{land_tv}/scan", data=json.dumps(frage).encode(),
        headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=60) as antwort:
        daten = json.load(antwort)["data"]
    df = pd.DataFrame([z["d"] for z in daten], columns=spalten)
    df = df[~df["name"].str.contains("/")]  # Vorzugsaktien mit Sonderkürzel
    df["Stückzahl"] = df["average_volume_10d_calc"].fillna(0)
    df["Handelsumsatz"] = df["Stückzahl"] * df["close"].fillna(0)
    df["Börsenwert"] = df["market_cap_basic"].fillna(0)
    kurz = df["name"].str.rstrip(".").str.replace(".", "-", regex=False).str.replace("_", "-", regex=False)
    df["Kürzel"] = kurz + endung
    return df

def zeige(maerkte):
    with st.sidebar:
        st.markdown(STIL, unsafe_allow_html=True)
        oben = st.container()
        markt = st.pills("Börsenplatz", MAERKTE_WAHL, default=MAERKTE_WAHL[0]) or MAERKTE_WAHL[0]
        titel = []
        if markt == "⭐ Listen":
            laender = st.multiselect("Länder", list(maerkte), default=["Europa"])
            titel = " ".join(maerkte[x] for x in laender).split()
        else:
            usa = markt == "🇺🇸 USA"
            if usa:
                teil = st.segmented_control("US-Börse", list(US), default="Alle") or "Alle"
            boersen = US[teil] if usa else [WELT[markt][1]]
            nach = SORT[st.pills("Sortieren nach", list(SORT), default="💰 Umsatz") or "💰 Umsatz"]
            anzahl = st.segmented_control("Anzahl", [25, 50, 100, 200, "Alle"], default=50) or 50
            try:
                df = lade(markt, tuple(boersen))
                with st.expander("⚙️ Filter"):
                    if not usa and st.toggle("Nur inländische Firmen"):
                        df = df[df["country"] == WELT[markt][3]]
                    branchen = sorted(x for x in df["sector"].dropna().unique() if x)
                    branche = st.selectbox("Branche", ["Alle"] + branchen)
                    if branche != "Alle":
                        df = df[df["sector"] == branche]
                st.caption(f"{len(df)} Aktien verfügbar")
                df = df.sort_values(nach, ascending=False)
                titel = df["Kürzel"].tolist() if anzahl == "Alle" else df["Kürzel"].head(anzahl).tolist()
            except Exception as e:
                st.error(f"Liste nicht geladen: {e}")
        with st.expander("📝 Titel ansehen oder ändern"):
            liste = st.text_area("Kürzel", " ".join(titel), height=180, label_visibility="collapsed").split()
        start = oben.button(f"🔍 {len(liste)} Aktien prüfen", type="primary", disabled=not liste)
    return liste, start
