import json
import urllib.request
import pandas as pd
import streamlit as st

US = {"USA: alle Börsen": ["nyse", "nasdaq", "amex"],
      "USA: NYSE": ["nyse"],
      "USA: Nasdaq": ["nasdaq"],
      "USA: NYSE American": ["amex"]}
SORT = ["Handelsumsatz ($)", "Stückzahl", "Börsenwert"]
WEG = "Warrant|Right| Unit|Preferred|Depositary|Notes|Debenture| Fund"

@st.cache_data(ttl=3600, show_spinner="Aktienliste wird geladen ...")
def lade(boersen):
    zeilen = []
    for b in boersen:
        url = f"https://api.nasdaq.com/api/screener/stocks?tableonly=true&download=true&exchange={b}"
        anfrage = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        with urllib.request.urlopen(anfrage, timeout=30) as antwort:
            zeilen += json.load(antwort)["data"]["rows"]
    df = pd.DataFrame(zeilen)
    df = df[~df["name"].str.contains(WEG) & ~df["symbol"].str.contains(r"\^")]
    zahl = lambda s: pd.to_numeric(df[s].astype(str).str.replace("[$,]", "", regex=True), errors="coerce").fillna(0)
    df["Stückzahl"] = zahl("volume")
    df["Handelsumsatz ($)"] = zahl("volume") * zahl("lastsale")
    df["Börsenwert"] = zahl("marketCap")
    df["Kürzel"] = df["symbol"].str.strip().str.replace("/", "-")
    return df

def zeige(maerkte):
    with st.sidebar:
        st.header("✦ Auswahl")
        markt = st.selectbox("Markt", ["Länderlisten"] + list(US))
        if markt == "Länderlisten":
            laender = st.multiselect("Länder", list(maerkte), default=["Schweiz"])
            titel = " ".join(maerkte[x] for x in laender).split()
        else:
            nach = st.selectbox("Sortieren nach", SORT)
            anzahl = st.select_slider("Anzahl", [25, 50, 100, 200], value=50)
            try:
                df = lade(US[markt])
                branchen = sorted(x for x in df["sector"].dropna().unique() if x)
                branche = st.selectbox("Branche", ["Alle"] + branchen)
                if branche != "Alle":
                    df = df[df["sector"] == branche]
                titel = df.nlargest(anzahl, nach)["Kürzel"].tolist()
                st.write(f"{len(df)} Aktien verfügbar")
            except Exception as e:
                st.error(f"Liste nicht geladen: {e}")
                titel = []
        liste = st.text_area("Aktien", " ".join(titel), height=200).split()
        st.write(f"{len(liste)} Aktien ausgewählt")
        start = st.button("Suchen", type="primary")
    return liste, start
