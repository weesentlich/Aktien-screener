import pandas as pd
import streamlit as st
import yfinance as yf
from analysis.intrinsic_value import rechne
from analysis.value_quality import kriterien
from components import watch
from components.charts import kerzen
from components.firma import portraet
from components.tables import ergebnis

STIL = """<style>
[class*="st-key-box_"] {background:#fff; padding:16px 18px}
</style>"""

@st.cache_data(ttl=3600, show_spinner=False)
def jahreszahlen(k):
    try:
        j = yf.Ticker(k).income_stmt.loc[["Total Revenue", "Net Income"]].T.sort_index()
        j.index = j.index.year.astype(str)
        return j.rename(columns={"Total Revenue": "Umsatz", "Net Income": "Gewinn"})
    except Exception:
        return None

def urteil(z):
    if z["Value-Check /6"] == 6 and z["Chart"] == "KAUFZONE + Signal":
        return "Kaufen prüfen", "green"
    if z["Value-Check /6"] >= 5:
        return "Beobachten", "orange"
    return "Kein Kauf", "gray"

def seite():
    st.markdown(STIL, unsafe_allow_html=True)
    df, _ = ergebnis()
    if df is None:
        st.title("📊 Aktienanalyse")
        st.info("Zuerst im Aktien-Screener eine Prüfung starten.")
        return

    namen = dict(zip(df["Kürzel"], df["Name"]))
    alle = list(namen)
    merk = st.session_state.get("aktie")
    k = st.selectbox("Aktie", alle, index=alle.index(merk) if merk in alle else 0,
                     format_func=lambda x: f"{namen[x]} ({x})", label_visibility="collapsed")
    z = df[df["Kürzel"] == k].iloc[0]
    wert, sicher = z["Innerer Wert"], z["Sicherheit %"]
    text, ton = urteil(z)

    with st.container(border=True, key="box_kopf"):
        a, b, c = st.columns([3, 1.3, 1], vertical_alignment="center")
        a.subheader(namen[k])
        a.badge(text, color=ton)
        b.metric(f"Kurs · {k}", f"{z['Kurs']:,.2f}", f"{z['Heute %']:+.2f} % heute")
        c.metric("AVT-Score", f"{z['AVT']} / 100")
        watch.knopf(k)
    if z["Daten"] != "ok":
        st.warning(f"⚠️ Daten mit Vorsicht lesen: {z['Daten']}")

    with st.container(border=True, key="box_chart"):
        kerzen(k, z)

    a, b, c = st.columns(3)
    with a.container(border=True, key="box_wert", height="stretch"):
        st.markdown("**💎 Bewertung**")
        if pd.isna(wert):
            st.write("Innerer Wert nicht verlässlich berechenbar.")
        else:
            lage = f"{sicher:.0f} % günstiger" if sicher >= 0 else f"{-sicher:.0f} % zu teuer"
            st.metric("Innerer Wert", f"{wert:,.2f}")
            st.write(f"Der Kurs ist **{lage}**.")
        for feld, maximum, titel in [("V", 40, "Value"), ("Q", 40, "Qualität"), ("T", 20, "Timing")]:
            st.progress(int(z[feld]) / maximum, text=f"{titel}: {z[feld]} / {maximum}")
    with b.container(border=True, key="box_check", height="stretch"):
        st.markdown(f"**✅ Kriterien: {z['Value-Check /6']} von 6**")
        punkte = kriterien(z["EK-Rendite %"] / 100, z["Marge %"] / 100, z["Schulden/EK"], z["Wachstum %"] / 100,
                           1 if z["Geldfluss ok"] else 0, -1 if pd.isna(sicher) else sicher / 100)
        for name, ok in punkte.items():
            st.write(("✅ " if ok else "❌ ") + name)
    with c.container(border=True, key="box_einstieg", height="stretch"):
        st.markdown("**🎯 Einstieg**")
        st.metric("Kaufzone", f"{z['Zone unten']:,.2f} – {z['Zone oben']:,.2f}")
        st.metric("Stopp unter", f"{z['Stopp unter']:,.2f}")
        st.write(f"Chart: **{z['Chart']}**")

    if pd.notna(wert):
        with st.expander("🧮 So entsteht der innere Wert"):
            _, jahre, endwert = rechne(z["Geldfluss je Aktie"], z["Wachstum genau"], z["Zins"], z["Deckel"])
            st.write(f"Geldfluss je Aktie heute: **{z['Geldfluss je Aktie']:,.2f}** · Wachstum höchstens "
                     f"{z['Deckel']:.0%} pro Jahr · Abzinsung {z['Zins']:.0%} · nach 10 Jahren 2 % pro Jahr")
            st.dataframe(pd.DataFrame(jahre, columns=["Jahr", "Geldfluss", "Heute wert"]).round(2), hide_index=True)
            st.write(f"10 Jahre: {wert - endwert:,.2f} + Endwert: {endwert:,.2f} = **{wert:,.2f}**")
    portraet(k)

    zahlen, vergleich = st.tabs(["Umsatz und Gewinn", "Vergleich Top 5"])
    with zahlen:
        jahre = jahreszahlen(k)
        if jahre is None:
            st.write("Keine Jahreszahlen verfügbar.")
        else:
            st.bar_chart(jahre, stack=False, height=260)
    vergleich.dataframe(df.head(5)[["Name", "AVT", "Kurs", "Innerer Wert", "Sicherheit %", "Value-Check /6"]],
                        hide_index=True)
    st.caption("Keine Anlageberatung.")

seite()
