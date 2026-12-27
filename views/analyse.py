import pandas as pd
import streamlit as st
import yfinance as yf
from analysis.value_quality import kriterien
from components.charts import kerzen
from components.metric_cards import karten
from components.tables import ergebnis

@st.cache_data(ttl=3600, show_spinner=False)
def jahreszahlen(k):
    try:
        j = yf.Ticker(k).income_stmt.loc[["Total Revenue", "Net Income"]].T.sort_index()
        j.index = j.index.year.astype(str)
        return j.rename(columns={"Total Revenue": "Umsatz", "Net Income": "Gewinn"})
    except Exception:
        return None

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

def zahl(x):
    return x if pd.notna(x) else "–"

karten([(n, zahl(z[n])) for n in ["Kurs", "Heute %", "Buffett /6", "Innerer Wert", "Sicherheit %", "Status"]])
kerzen(k, z)

wert = z["Innerer Wert"] if pd.notna(z["Innerer Wert"]) else 0
sicher = z["Sicherheit %"] / 100 if pd.notna(z["Sicherheit %"]) else -1
a, b = st.columns(2)
a.subheader("Buffett-Prüfung")
for name, ok in kriterien(z["EK-Rendite %"] / 100, z["Marge %"] / 100, z["Schulden/EK"],
                          z["Wachstum %"] / 100, wert, sicher).items():
    a.write(("✅ " if ok else "❌ ") + name)
b.subheader("Einstieg")
b.write(f"Kaufzone: {z['Zone unten']} bis {z['Zone oben']}")
b.write(f"Stopp unter: {z['Stopp unter']}")
b.write(f"Chart: {z['Chart']}")

st.subheader("Top Aktien im Vergleich")
top = df.sort_values(["Buffett /6", "Sicherheit %"], ascending=False).head(5)
st.dataframe(top[["Name", "Kurs", "Innerer Wert", "Sicherheit %", "Buffett /6", "Status"]], hide_index=True)

urteil = ("erfüllt alle sechs Kriterien" if z["Buffett /6"] == 6
          else f"erfüllt {z['Buffett /6']} von 6 Kriterien und ist nach deinen Regeln kein Kauf")
st.info(f"🎯 Fazit: {namen[k]} {urteil}. Chart: {z['Chart']}. Keine Anlageberatung.")

jahre = jahreszahlen(k)
if jahre is not None:
    st.subheader("Umsatz und Gewinn")
    st.bar_chart(jahre, stack=False, height=240)import streamlit as st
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
