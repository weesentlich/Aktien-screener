import urllib.request
import streamlit as st

BASIS = "https://www.nasdaqtrader.com/dynamic/SymDir/"
US = {"USA: NYSE (alle)": ["N"],
      "USA: Nasdaq (alle)": ["Q"],
      "USA: NYSE American (alle)": ["A"],
      "USA: alle Börsen": ["N", "Q", "A"]}
WEG = ("Warrant", "Right", " Unit", "Preferred", "Depositary", "Notes", "Debentures", " Fund", " ETN")

def lies(datei):
    anfrage = urllib.request.Request(BASIS + datei, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(anfrage, timeout=30) as antwort:
        zeilen = antwort.read().decode("utf-8", "ignore").splitlines()
    kopf = zeilen[0].split("|")
    return [dict(zip(kopf, z.split("|"))) for z in zeilen[1:-1]]

@st.cache_data(ttl=86400, show_spinner="Aktienliste wird geladen ...")
def lade(boersen):
    alle = [(z["Symbol"], "Q", z) for z in lies("nasdaqlisted.txt")]
    alle += [(z["ACT Symbol"], z["Exchange"], z) for z in lies("otherlisted.txt")]
    titel = []
    for kuerzel, boerse, z in alle:
        if boerse not in boersen or z.get("ETF") == "Y" or z.get("Test Issue") == "Y":
            continue
        if "$" in kuerzel or any(w in z["Security Name"] for w in WEG):
            continue
        titel.append(kuerzel.replace(".", "-"))
    return sorted(titel)

def zeige(maerkte):
    with st.sidebar:
        st.header("✦ Auswahl")
        markt = st.selectbox("Markt", ["Länderlisten"] + list(US))
        if markt == "Länderlisten":
            laender = st.multiselect("Länder", list(maerkte), default=["Schweiz"])
            titel = " ".join(maerkte[x] for x in laender).split()
        else:
            try:
                alle = lade(US[markt])
            except Exception as e:
                st.error(f"Liste nicht geladen: {e}")
                alle = []
            bloecke = max(1, (len(alle) + 99) // 100)
            nr = st.number_input(f"Block (1 bis {bloecke})", 1, bloecke, 1)
            st.write(f"{len(alle)} Aktien an diesem Markt")
            titel = alle[(nr - 1) * 100 : nr * 100]
        liste = st.text_area("Aktien", " ".join(titel), height=250).split()
        st.write(f"{len(liste)} Aktien ausgewählt")
        start = st.button("Suchen", type="primary")
    return liste, start
