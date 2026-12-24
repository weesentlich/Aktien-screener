import json
import urllib.request
import pandas as pd
import streamlit as st

US = {"USA: alle Börsen": ["nyse", "nasdaq", "amex"], "USA: NYSE": ["nyse"],
      "USA: Nasdaq": ["nasdaq"], "USA: NYSE American": ["amex"]}
# Name: (TradingView-Markt, Börse, Yahoo-Endung, Land)
WELT = {"Schweiz (SIX)": ("switzerland", "SIX", ".SW", "Switzerland"),
        "Japan (Tokio)": ("japan", "TSE", ".T", "Japan"),
        "GB (London)": ("uk", "LSE", ".L", "United Kingdom"),
        "Deutschland (Xetra)": ("germany", "XETR", ".DE", "Germany")}
SORT = ["Handelsumsatz", "Stückzahl", "Börsenwert"]
WEG = "Warrant|Right| Unit|Preferred|Depositary|Notes|Debenture| Fund"
KOPF = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Content-Type": "application/json"}

def hole(url, daten=None):
    anfrage = urllib.request.Request(url, data=daten, headers=KOPF)
    with urllib.request.urlopen(anfrage, timeout=60) as antwort:
        return json.load(antwort)

@st.cache_data(ttl=3600, show_spinner="Aktienliste wird geladen ...")
def lade_welt(markt):
    land_tv, boerse, endung, _ = WELT[markt]
    spalten = ["name", "close", "average_volume_10d_calc", "market_cap_basic", "sector", "country"]
    frage = {"filter": [{"left": "exchange", "operation": "equal", "right": boerse},
                        {"left": "type", "operation": "equal", "right": "stock"}],
             "columns": spalten, "range": [0, 20000]}
    daten = hole(f"https://scanner.tradingview.com/{land_tv}/scan", json.dumps(frage).encode())["data"]
    df = pd.DataFrame([z["d"] for z in daten], columns=spalten)
    df["Stückzahl"] = df["average_volume_10d_calc"].fillna(0)
    df["Handelsumsatz"] = df["Stückzahl"] * df["close"].fillna(0)
    df["Börsenwert"] = df["market_cap_basic"].fillna(0)
    kurz = df["name"].str.rstrip(".").str.replace(".", "-", regex=False).str.replace("_", "-", regex=False)
    df["Kürzel"] = kurz + endung
    return df

@st.cache_data(ttl=3600, show_spinner="Aktienliste wird geladen ...")
def lade_usa(boersen):
    zeilen = []
    for b in boersen:
        zeilen += hole(f"https://api.nasdaq.com/api/screener/stocks?tableonly=true&download=true&exchange={b}")["data"]["rows"]
    df = pd.DataFrame(zeilen)
    df = df[~df["name"].str.contains(WEG) & ~df["symbol"].str.contains(r"\^")]
    zahl = lambda s: pd.to_numeric(df[s].astype(str).str.replace("[$,]", "", regex=True), errors="coerce").fillna(0)
    df["Stückzahl"] = zahl("volume")
    df["Handelsumsatz"] = zahl("volume") * zahl("lastsale")
    df["Börsenwert"] = zahl("marketCap")
    df["Kürzel"] = df["symbol"].str.strip().str.replace("/", "-")
    return df

def zeige(maerkte):
    with st.sidebar:
        st.header("✦ Auswahl")
        markt = st.selectbox("Börsenplatz", list(WELT) + list(US) + ["Eigene Listen"])
        titel = []
        if markt == "Eigene Listen":
            laender = st.multiselect("Länder", list(maerkte), default=["Europa"])
            titel = " ".join(maerkte[x] for x in laender).split()
        else:
            nach = st.selectbox("Sortieren nach", SORT)
            anzahl = st.select_slider("Anzahl", [25, 50, 100, 200, 500, "Alle"], value=50)
            try:
                df = lade_usa(US[markt]) if markt in US else lade_welt(markt)
                if markt in WELT and st.checkbox("Nur Firmen aus diesem Land"):
                    df = df[df["country"] == WELT[markt][3]]
                branchen = sorted(x for x in df["sector"].dropna().unique() if x)
                branche = st.selectbox("Branche", ["Alle"] + branchen)
                if branche != "Alle":
                    df = df[df["sector"] == branche]
                st.write(f"{len(df)} Aktien verfügbar")
                df = df.sort_values(nach, ascending=False)
                titel = df["Kürzel"].tolist() if anzahl == "Alle" else df["Kürzel"].head(anzahl).tolist()
            except Exception as e:
                st.error(f"Liste nicht geladen: {e}")
        liste = st.text_area("Aktien", " ".join(titel), height=200).split()
        st.write(f"{len(liste)} Aktien ausgewählt")
        start = st.button("Suchen", type="primary")
    return liste, start
