import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from components.metric_cards import karten
from components.tables import ergebnis
from data.data_quality import zeile, in_kurswaehrung

# grosse Banken und Versicherer, falls Yahoo die Branche nicht liefert
FINANZ = set("""SREN.SW ZURN.SW SLHN.SW UBSG.SW BAER.SW BALN.SW HELN.SW VONN.SW CMBN.SW
JPM BAC WFC C GS MS ALV.DE MUV2.DE HNR1.DE DBK.DE CBK.DE TLX.DE HSBA.L BARC.L LLOY.L
NWG.L STAN.L AV.L LGEN.L PRU.L PHNX.L MNG.L 8306.T 8316.T 8411.T 8766.T 8725.T 8750.T""".split())

@st.cache_data(ttl=3600, show_spinner=False)
def geldfluss(k):
    t = yf.Ticker(k)
    reihe = zeile(t.cashflow, "Free Cash Flow").head(4)
    aktien = zeile(t.balance_sheet, "Ordinary Shares Number").iloc[0]
    t.history(period="5d")
    return in_kurswaehrung(k, t, min(reihe.mean(), reihe.iloc[0]) / aktien)

def rechne(fcf, wachstum, zins):
    jahre, c = [], fcf
    for jahr in range(1, 11):
        c *= 1 + wachstum
        jahre.append((jahr, c, c / (1 + zins) ** jahr))
    endwert = c * 1.02 / (zins - 0.02) / (1 + zins) ** 10
    return sum(j[2] for j in jahre) + endwert, jahre, endwert

st.title("💎 Value-Finder")
df, _ = ergebnis()
if df is None:
    st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
    st.stop()

abschlag = st.slider("Mindestabschlag %", 10, 50, 30)
with st.expander("⚙️ Annahmen"):
    stufe = st.radio("Qualität", [40, 32], horizontal=True,
                     format_func={40: "5 von 5", 32: "mind. 4 von 5"}.get)
    zins = st.slider("Abzinsung %", 8, 12, 10) / 100
    hoechst = st.slider("Höchstes Wachstum %", 0, 12, 8) / 100

firmen, offen = {}, []
with st.spinner("Werte werden berechnet ..."):
    for _, z in df[(df["Q"] >= stufe) & ~df["Kürzel"].isin(FINANZ)].iterrows():
        k = z["Kürzel"]
        try:
            fcf, hinweis = geldfluss(k)
            if not fcf > 0:
                raise ValueError("Geldfluss nicht positiv")
            g = max(0, min(z["Wachstum %"] / 100, hoechst))
            firmen[k] = {"name": z["Name"], "kurs": z["Kurs"], "fcf": fcf, "g": g,
                         "wert": rechne(fcf, g, zins)[0],
                         "hinweis": ", ".join(x for x in [z["Daten"], hinweis] if x and x != "ok")}
        except Exception as e:
            offen.append(f"{z['Name']}: {e}")

if not firmen:
    st.info("Keine Firma erfüllt die Qualitätsstufe. Prüfe mehr Aktien oder wähle unter Annahmen «mind. 4 von 5».")
    st.stop()

reihenfolge = sorted(firmen, key=lambda k: firmen[k]["kurs"] / firmen[k]["wert"])
prozent = [firmen[k]["kurs"] / firmen[k]["wert"] * 100 for k in reihenfolge]
grenze = 100 - abschlag
treffer = sum(p <= grenze for p in prozent)
st.subheader(f"{treffer} Treffer von {len(firmen)} Firmen")

f = go.Figure(go.Bar(x=prozent, y=[f"{firmen[k]['name']} ({k})" for k in reihenfolge], orientation="h",
                     marker_color=["#1faa59" if p <= grenze else "#8fb0f5" for p in prozent],
                     text=[f"{p:.0f} %" for p in prozent], textposition="auto"))
f.add_vline(x=grenze, line_width=3, line_color="#14213d", annotation_text="Kaufgrenze")
f.add_vline(x=100, line_dash="dot", line_color="#888888", annotation_text="Innerer Wert")
f.update_layout(template="plotly_white", height=140 + 45 * len(firmen), margin=dict(l=10, r=10, t=30, b=10),
                xaxis_title="Kurs in % des inneren Werts", yaxis_autorange="reversed")
st.plotly_chart(f, theme=None)

k = st.selectbox("Firma ansehen", reihenfolge, format_func=lambda x: f"{firmen[x]['name']} ({x})")
d = firmen[k]
karten([("Kurs", f"{d['kurs']:,.2f}"), ("Innerer Wert", f"{d['wert']:,.2f}"),
        ("Kaufgrenze", f"{d['wert'] * grenze / 100:,.2f}")])
if d["hinweis"]:
    st.warning(f"Bitte prüfen: {d['hinweis']}")

wert, jahre, endwert = rechne(d["fcf"], d["g"], zins)
g = go.Figure([go.Bar(x=[j[0] for j in jahre], y=[j[1] for j in jahre], name="Erwartet", marker_color="#c5d4f7"),
               go.Bar(x=[j[0] for j in jahre], y=[j[2] for j in jahre], name="Heute wert", marker_color="#1f5eea")])
g.update_layout(template="plotly_white", height=300, title="Geldfluss je Aktie, 10 Jahre",
                legend=dict(orientation="h"), margin=dict(l=10, r=10, t=50, b=10))
g.update_xaxes(dtick=1)
st.plotly_chart(g, theme=None)

with st.expander("🧮 Ganze Rechnung anzeigen"):
    st.write(f"Start: {d['fcf']:,.2f} je Aktie, Wachstum {d['g']:.1%}, Abzinsung {zins:.0%}, danach 2 % pro Jahr.")
    st.dataframe(pd.DataFrame(jahre, columns=["Jahr", "Geldfluss", "Heute wert"]).round(2), hide_index=True)
    st.write(f"10 Jahre: {wert - endwert:,.2f} + Endwert: {endwert:,.2f} = **{wert:,.2f}**")
    st.write(f"Der Endwert macht {endwert / wert:.0%} aus. Je höher, desto unsicherer.")
if offen:
    with st.expander(f"Ohne Wert ({len(offen)})"):
        st.write(offen)
st.caption("Schätzung aus automatischen Daten. Keine Anlageberatung.")
