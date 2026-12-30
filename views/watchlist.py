import json
import urllib.request
import streamlit as st
from components import watch
from components.sidebar import WELT
from data.fundamentals import pruefe

@st.cache_data(ttl=3600, show_spinner="Aktienliste wird geladen ...")
def namen_laden(markt):
    land, boersen, endung = WELT[markt]
    frage = {"filter": [{"left": "exchange", "operation": "in_range", "right": boersen},
                        {"left": "type", "operation": "equal", "right": "stock"}],
             "columns": ["name", "description"], "range": [0, 20000]}
    anfrage = urllib.request.Request(f"https://scanner.tradingview.com/{land}/scan", json.dumps(frage).encode(),
                                     {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    with urllib.request.urlopen(anfrage, timeout=60) as a:
        daten = [z["d"] for z in json.load(a)["data"]]
    namen = {n.rstrip(".").replace(".", "-").replace("_", "-") + endung: text
             for n, text in daten if "/" not in n}
    return dict(sorted(namen.items(), key=lambda x: str(x[1]).lower()))

st.title("⭐ Watchlist")
merk = watch.liste()
bekannt = st.session_state.setdefault("namen", {})

def titel(k):
    return f"{bekannt[k]} ({k})" if k in bekannt else k

markt = st.selectbox("Börse", list(WELT))
try:
    namen = namen_laden(markt)
    bekannt.update(namen)
except Exception as e:
    namen = {}
    st.error(f"Liste nicht geladen: {e}")

neu = st.selectbox("Aktie suchen (Firmennamen eintippen)", list(namen), index=None,
                   format_func=titel, placeholder="Aktie auswählen", key=f"neu_{markt}")
if neu and neu not in merk and st.button("➕ Zur Watchlist hinzufügen"):
    merk.append(neu)

behalten = st.multiselect("Meine Watchlist (mit × entfernen)", merk, default=merk, format_func=titel)
if behalten != merk:
    merk[:] = behalten
    st.rerun()
st.query_params["w"] = ",".join(merk)

if merk and st.button("Jetzt prüfen", type="primary"):
    zeilen = []
    for k in merk:
        try:
            zeilen.append(pruefe(k, 0.09, 0.15, st.session_state.get("mindest", 0.25)))
        except Exception as e:
            st.warning(f"{titel(k)}: {e}")
    if zeilen:
        st.dataframe(zeilen, hide_index=True)
st.caption("Lege diese Seite als Lesezeichen ab, um die Liste zu behalten.")
