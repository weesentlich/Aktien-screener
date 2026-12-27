import time
import streamlit as st
from components.sidebar import auswahl
from components.tables import ergebnis
from data.fundamentals import pruefe

liste, start = auswahl()
st.title("🔍 Aktien-Screener")
if start:
    zeilen, fehler, balken = [], [], st.progress(0.0)
    for n, k in enumerate(liste, 1):
        try:
            zeilen.append(pruefe(k))
        except Exception as e:
            fehler.append(f"{k}: {e}")
        balken.progress(n / len(liste))
        time.sleep(0.5)
    st.session_state["ergebnis"] = (zeilen, fehler)

df, fehler = ergebnis()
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
        st.write(fehler)
st.caption("Vereinfachtes Fibonacci-Modell, nicht Borns Originalmethode. Keine Anlageberatung.")
