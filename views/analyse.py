import streamlit as st
from analysis.value_quality import kriterien
from components.charts import kerzen
from components.metric_cards import karten
from components.tables import ergebnis

st.title("📊 Aktienanalyse")
df, _ = ergebnis()
if df is None:
    st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
    st.stop()
namen = dict(zip(df["Kürzel"], df["Name"]))
alle = list(namen)
merk = st.session_state.get("aktie")
k = st.selectbox("Aktie", alle, index=alle.index(merk) if merk in alle else 0,
                 format_func=lambda x: f"{namen[x]} ({x})")
z = df[df["Kürzel"] == k].iloc[0]
karten([(n, z[n]) for n in ["Kurs", "Heute %", "Buffett /6", "Innerer Wert", "Sicherheit %", "Status"]])
kerzen(k, z)
a, b = st.columns(2)
a.subheader("Buffett-Prüfung")
sicher = z["Sicherheit %"] / 100 if z["Sicherheit %"] == z["Sicherheit %"] else -1
for name, ok in kriterien(z["EK-Rendite %"] / 100, z["Marge %"] / 100, z["Schulden/EK"], z["Wachstum %"] / 100,
                          z["Innerer Wert"] if z["Innerer Wert"] == z["Innerer Wert"] else 0, sicher).items():
    a.write(("✅ " if ok else "❌ ") + name)
b.subheader("Einstieg")
b.write(f"Kaufzone: {z['Zone unten']} bis {z['Zone oben']}")
b.write(f"Stopp unter: {z['Stopp unter']}")
b.write(f"Chart: {z['Chart']}")
