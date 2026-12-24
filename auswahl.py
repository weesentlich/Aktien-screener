import streamlit as st
import yfinance as yf

US = {"USA: NYSE (alle)": ["NYQ"],
      "USA: Nasdaq (alle)": ["NMS", "NGM", "NCM"],
      "USA: NYSE American (alle)": ["ASE"],
      "USA: alle Börsen": ["NYQ", "NMS", "NGM", "NCM", "ASE"]}

@st.cache_data(ttl=86400, show_spinner="Aktienliste wird geladen ...")
def lade(codes):
    teile = [yf.EquityQuery("eq", ["exchange", c]) for c in codes]
    abfrage = teile[0] if len(teile) == 1 else yf.EquityQuery("or", teile)
    titel = []
    for start in range(0, 10000, 250):
        r = yf.screen(abfrage, offset=start, size=250, sortField="intradaymarketcap", sortAsc=False)
        treffer = r.get("quotes", [])
        titel += [x["symbol"] for x in treffer]
        if len(treffer) < 250:
            break
    return titel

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
