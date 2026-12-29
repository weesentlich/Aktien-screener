import pandas as pd
import streamlit as st
import yfinance as yf
from components.tables import ergebnis
from data.data_quality import zeile, in_kurswaehrung

@st.cache_data(ttl=3600, show_spinner=False)
def geldfluss(k):
    t = yf.Ticker(k)
    reihe = zeile(t.cashflow, "Free Cash Flow").head(4)
    aktien = zeile(t.balance_sheet, "Ordinary Shares Number").iloc[0]
    t.history(period="5d")
    fcf, hinweis = in_kurswaehrung(k, t, min(reihe.mean(), reihe.iloc[0]) / aktien)
    return fcf, hinweis

def rechne(fcf, wachstum, zins, ende=0.02):
    jahre, c = [], fcf
    for jahr in range(1, 11):
        c *= 1 + wachstum
        jahre.append({"Jahr": jahr, "Geldfluss je Aktie": c, "Heute wert": c / (1 + zins) ** jahr})
    endwert = c * (1 + ende) / (zins - ende) / (1 + zins) ** 10
    return sum(j["Heute wert"] for j in jahre) + endwert, jahre, endwert

st.title("💎 Value-Finder")
df, _ = ergebnis()
if df is None:
    st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
    st.stop()

a, b, c, d = st.columns(4)
stufe = a.selectbox("Qualität", [40, 32], format_func={40: "5 von 5", 32: "mind. 4 von 5"}.get)
zins = b.slider("Abzinsung %", 8, 12, 10) / 100
hoechst = c.slider("Höchstes Wachstum %", 0, 12, 8) / 100
abschlag = d.slider("Mindestabschlag %", 20, 50, 30)

gute = df[df["Q"] >= stufe]
zeilen, merk, offen = [], {}, []
with st.spinner("Werte werden berechnet ..."):
    for _, z in gute.iterrows():
        k = z["Kürzel"]
        try:
            fcf, hinweis = geldfluss(k)
            if not fcf > 0:
                raise ValueError("Geldfluss nicht positiv")
            g = max(0, min(z["Wachstum %"] / 100, hoechst))
            wert = rechne(fcf, g, zins)[0]
            rabatt = (1 - z["Kurs"] / wert) * 100
            merk[k] = (z["Name"], fcf, g, z["Kurs"])
            zeilen.append({"Name": z["Name"], "Kürzel": k, "Kurs": z["Kurs"],
                           "Konservativer Wert": round(wert, 2), "Abschlag %": round(rabatt),
                           "Treffer": "✅" if rabatt >= abschlag else "",
                           "Hinweis": ", ".join(x for x in [z["Daten"], hinweis] if x and x != "ok")})
        except Exception as e:
            offen.append(f"{z['Name']}: {e}")

st.caption(f"{len(df)} bewertet, {len(gute)} erfüllen die Qualitätsstufe")
if zeilen:
    liste = pd.DataFrame(zeilen).sort_values("Abschlag %", ascending=False)
    treffer = liste[liste["Treffer"] == "✅"]
    st.subheader(f"Mindestens {abschlag} % unter dem Wert: {len(treffer)}")
    st.dataframe(treffer, hide_index=True)
    st.subheader("Alle Qualitätsunternehmen")
    st.dataframe(liste, hide_index=True)

    k = st.selectbox("Rechnung nachvollziehen", list(merk), format_func=lambda x: f"{merk[x][0]} ({x})")
    name, fcf, g, kurs = merk[k]
    wert, jahre, endwert = rechne(fcf, g, zins)
    st.write(f"Start: {fcf:,.2f} Geldfluss je Aktie, Wachstum {g:.1%}, Abzinsung {zins:.0%}, danach 2 % pro Jahr.")
    st.dataframe(pd.DataFrame(jahre).round(2), hide_index=True)
    st.write(f"Summe 10 Jahre: **{wert - endwert:,.2f}** + Endwert: **{endwert:,.2f}** = Wert: **{wert:,.2f}**")
    st.write(f"Der Endwert macht **{endwert / wert:.0%}** des Ergebnisses aus. Je höher, desto unsicherer.")
    for spalte, (titel, dg, dz) in zip(st.columns(3), [("Vorsichtig", -0.03, 0.01), ("Basis", 0, 0), ("Günstig", 0.02, -0.01)]):
        spalte.metric(titel, f"{rechne(fcf, max(0, g + dg), zins + dz)[0]:,.2f}", f"Kurs {kurs:,.2f}", delta_color="off")
if offen:
    with st.expander(f"Ohne Wert ({len(offen)})"):
        st.write(offen)
st.caption("Schätzung aus automatischen Daten. Keine Anlageberatung.")
