import streamlit as st
from components.tables import ergebnis

st.title("📈 Tagesbewegungen")
df, _ = ergebnis()
if df is None:
    st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
    st.stop()
spalten = ["Name", "Kürzel", "Kurs", "Heute %", "Value-Check /6"]
a, b = st.columns(2)
a.subheader("🟢 Gewinner")
a.dataframe(df.nlargest(10, "Heute %")[spalten], hide_index=True)
b.subheader("🔴 Verlierer")
b.dataframe(df.nsmallest(10, "Heute %")[spalten], hide_index=True)
