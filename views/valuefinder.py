import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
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

STIL = """<style>
[class*="st-key-vf_"] {background:#fff; padding:14px 18px}
[class*="st-key-vf_"] button p {font-weight:700; font-size:1.05rem; text-align:left}
.skala {position:relative; height:12px; background:#e8ecf7; border-radius:6px; margin:6px 0 22px}
.skala i {position:absolute; left:0; top:0; height:12px; border-radius:6px}
.skala b {position:absolute; top:-4px; width:3px; height:20px; background:#14213d}
.skala u {position:absolute; top:-4px; width:0; height:20px; border-left:2px dashed #888}
.skala small {position:absolute; top:16px; transform:translateX(-50%); white-space:nowrap; color:#5b6478; font-size:11px}
</style>"""

def skala(p, grenze):
    ende = max(p, 100) * 1.12
    farbe = "#1faa59" if p <= grenze else "#8fb0f5"
    return (f"<div class='skala'><i style='width:{p / ende:.1%};background:{farbe}'></i>"
            f"<b style='left:{grenze / ende:.1%}'></b><small style='left:{grenze / ende:.1%}'>Kaufgrenze</small>"
            f"<u style='left:{100 / ende:.1%}'></u><small style='left:{100 / ende:.1%}'>Innerer Wert</small></div>")

st.markdown(STIL, unsafe_allow_html=True)
st.title("💎 Value-Finder")
st.caption("Qualitätsfirmen, deren Kurs deutlich unter einem vorsichtig berechneten Wert liegt.")
df, _ = ergebnis()
if df is None:
    st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
    st.stop()

links, rechts = st.columns([4, 1], vertical_alignment="bottom")
abschlag = links.segmented_control("Mindestens so viel günstiger", [20, 30, 40, 50], default=30,
                                   format_func=lambda x: f"{x} %") or 30
with rechts.popover("⚙️ Annahmen", width="stretch"):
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
grenze = 100 - abschlag
treffer = sum(firmen[k]["kurs"] / firmen[k]["wert"] * 100 <= grenze for k in reihenfolge)
a, b = st.columns(2)
a.metric("Treffer", treffer, border=True)
b.metric("Qualitätsfirmen bewertet", len(firmen), border=True)
if st.session_state.get("vf_wahl") not in firmen:
    st.session_state["vf_wahl"] = reihenfolge[0]

for k in reihenfolge:
    d = firmen[k]
    ziel = d["wert"] * grenze / 100
    with st.container(border=True, key=f"vf_{k}"):
        a, b, c, e = st.columns([2.4, 1, 1, 1], vertical_alignment="center")
        if a.button(d["name"], key=f"wahl {k}", type="tertiary"):
            st.session_state["vf_wahl"] = k
        if d["kurs"] <= ziel:
            a.badge("Unter der Kaufgrenze", color="green")
        else:
            a.badge(f"Noch {1 - ziel / d['kurs']:.0%} Rückgang nötig", color="gray")
        b.metric("Kurs", f"{d['kurs']:,.2f}")
        c.metric("Innerer Wert", f"{d['wert']:,.2f}")
        e.metric("Kaufgrenze", f"{ziel:,.2f}")
        st.markdown(skala(d["kurs"] / d["wert"] * 100, grenze), unsafe_allow_html=True)

k = st.session_state["vf_wahl"]
d = firmen[k]
wert, jahre, endwert = rechne(d["fcf"], d["g"], zins)
with st.container(border=True, key="vf_detail"):
    st.subheader(f"So entsteht der Wert: {d['name']}")
    if d["hinweis"]:
        st.warning(f"Bitte prüfen: {d['hinweis']}")
    a, b, c = st.columns(3)
    a.metric("Geldfluss je Aktie heute", f"{d['fcf']:,.2f}")
    b.metric("Wachstum pro Jahr", f"{d['g']:.1%}")
    c.metric("Anteil Endwert", f"{endwert / wert:.0%}", help="Wert nach Jahr 10. Je höher, desto unsicherer.")
    g = go.Figure([go.Bar(x=[j[0] for j in jahre], y=[j[1] for j in jahre], name="Erwartet", marker_color="#c5d4f7"),
                   go.Bar(x=[j[0] for j in jahre], y=[j[2] for j in jahre], name="Heute wert", marker_color="#1f5eea")])
    g.update_layout(template="plotly_white", height=280, legend=dict(orientation="h"),
                    margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Jahr")
    g.update_xaxes(dtick=1)
    st.plotly_chart(g, theme=None)
    with st.expander("🧮 Ganze Rechnung anzeigen"):
        st.write(f"Abzinsung {zins:.0%}, nach 10 Jahren 2 % Wachstum pro Jahr.")
        st.dataframe(pd.DataFrame(jahre, columns=["Jahr", "Geldfluss", "Heute wert"]).round(2), hide_index=True)
        st.write(f"10 Jahre: {wert - endwert:,.2f} + Endwert: {endwert:,.2f} = **{wert:,.2f}**")
if offen:
    with st.expander(f"Ohne Wert ({len(offen)})"):
        st.write(offen)
st.caption("Schätzung aus automatischen Daten. Keine Anlageberatung.")
