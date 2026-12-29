import time
import streamlit as st
import yfinance as yf
from components.sidebar import auswahl
from components.tables import ergebnis
from data.fundamentals import pruefe

@st.cache_data(ttl=86400, show_spinner=False)
def firmenname(k):
    try:
        t = yf.Ticker(k)
        t.history(period="5d")
        return t.history_metadata.get("longName") or k
    except Exception:
        return k

def regler(text, schluessel, von, bis, standard):
    st.session_state[schluessel] = st.session_state.get(schluessel, standard)
    return st.slider(text, von, bis, key=schluessel) / 100

liste, start = auswahl()
with st.sidebar.expander("🎛️ Annahmen"):
    zins = regler("Abzinsung %", "e_zins", 7, 12, 9)
    max_wachstum = regler("Höchstes Wachstum %", "e_wachstum", 0, 20, 15)
    mindest = regler("Sicherheitsmarge %", "e_marge", 0, 50, 25)

st.title("🔍 Aktien-Screener")
if start:
    st.session_state["mindest"] = mindest
    zeilen, fehler, balken = [], [], st.progress(0.0)
    for n, k in enumerate(liste, 1):
        try:
            zeilen.append(pruefe(k, zins, max_wachstum, mindest))
        except Exception as e:
            fehler.append({"Name": firmenname(k), "Kürzel": k, "Grund": str(e)})
        balken.progress(n / len(liste))
        time.sleep(0.5)
    st.session_state["ergebnis"] = (zeilen, fehler)

df, fehler = ergebnis()
if df is not None and (df["Heute %"].abs() >= 8).any(): st.warning("⚡ Starke Tagesbewegung: " + " · ".join(f"{z['Name']} {z['Heute %']:+.1f} %" for _, z in df[df["Heute %"].abs() >= 8].iterrows()))
if df is None:
    st.info("Links einen Markt wählen und die Prüfung starten.")
else:
    st.subheader("Kaufsignale laut Chart")
    st.dataframe(df[df["Chart"] == "KAUFZONE + Signal"], hide_index=True)
    st.subheader("Alle Aktien (anklicken für die Analyse)")
    wahl = st.dataframe(df, on_select="rerun", selection_mode="single-cell", hide_index=True, key="alle")
    if wahl.selection.cells:
        st.session_state["aktie"] = df["Kürzel"].iloc[wahl.selection.cells[0][0]]
        st.switch_page("views/analyse.py")
if fehler:
    with st.expander(f"Nicht bewertet ({len(fehler)})"):
        st.dataframe(fehler, hide_index=True)
st.caption("Bewertung nach Prinzipien des klassischen Value-Investings, Einstieg nach vereinfachtem Fibonacci-Modell. Keine Anlageberatung.")
