import time
import pandas as pd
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

def urteil(z):
    if z["Value-Check /6"] == 6 and z["Chart"] == "KAUFZONE + Signal":
        return "Kaufen prüfen", "green"
    if z["Value-Check /6"] >= 5:
        return "Beobachten", "orange"
    return "Kein Kauf", "gray"

STIL = """<style>
[class*="st-key-karte_"] {background:#fff; padding:8px 16px}
[class*="st-key-karte_"] [data-testid="stVerticalBlock"] {gap:0}
[class*="st-key-karte_"] button p {font-weight:700; text-align:left}
[class*="st-key-karte_"] [data-testid="stMarkdownContainer"] p {margin:0}
</style>"""

def liste_zeigen(df):
    st.markdown(STIL, unsafe_allow_html=True)
    gruppen = {"Alle": df,
               "🎯 Kaufzone": df[df["Chart"].isin(["KAUFZONE + Signal", "In Zone, Signal abwarten"])],
               "💎 30 % günstiger": df[pd.to_numeric(df["Sicherheit %"], errors="coerce") >= 30],
               "⭐ 5+ Kriterien": df[df["Value-Check /6"] >= 5]}
    wahl = st.pills("Filter", list(gruppen), default="Alle", label_visibility="collapsed",
                    format_func=lambda x: f"{x} ({len(gruppen[x])})") or "Alle"
    auswahl_df = gruppen[wahl]
    if auswahl_df.empty:
        st.info("Keine Aktie erfüllt diesen Filter.")
        return
    breiten = [2.4, 1.1, 1.6, 1, 1.1]
    for spalte, titel in zip(st.columns(breiten), ["Aktie", "Kurs · heute", "zum inneren Wert", "Kriterien", "Urteil"]):
        spalte.caption(titel)
    menge = st.session_state.get("menge", 25)
    for _, z in auswahl_df.head(menge).iterrows():
        with st.container(border=True, key=f"karte_{z['Kürzel']}"):
            a, b, c, d, e = st.columns(breiten, vertical_alignment="center")
            if a.button(z["Name"], key=f"zeile {z['Kürzel']}", type="tertiary"):
                st.session_state["aktie"] = z["Kürzel"]
                st.switch_page("views/analyse.py")
            hinweis = "" if z["Daten"] == "ok" else f" · ⚠️ {z['Daten']}"
            a.caption(z["Kürzel"] + hinweis)
            farbe = "green" if z["Heute %"] >= 0 else "red"
            b.markdown(f"{z['Kurs']:,.2f}  \n:{farbe}[{z['Heute %']:+.2f} %]")
            s = z["Sicherheit %"]
            if pd.isna(s):
                c.caption("nicht berechenbar")
            elif s >= 0:
                c.progress(min(int(s), 50) / 50, text=f"{s:.0f} % günstiger")
            else:
                c.markdown(f"{-s:.0f} % zu teuer")
            d.markdown("●" * int(z["Value-Check /6"]) + "○" * (6 - int(z["Value-Check /6"])))
            text, ton = urteil(z)
            e.badge(text, color=ton)
    if len(auswahl_df) > menge and st.button("Mehr anzeigen"):
        st.session_state["menge"] = menge + 25
        st.rerun()

def regler(text, schluessel, von, bis, standard):
    st.session_state[schluessel] = st.session_state.get(schluessel, standard)
    return st.slider(text, von, bis, key=schluessel) / 100

liste, start = auswahl()
with st.sidebar.expander("🎛️ Annahmen"):
    zins = regler("Abzinsung %", "e_zins", 7, 12, 10)
    max_wachstum = regler("Höchstes Wachstum %", "e_wachstum", 0, 20, 8)
    mindest = regler("Sicherheitsmarge %", "e_marge", 0, 50, 30)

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
    liste_zeigen(df)
    with st.expander("Alle Zahlen als Tabelle"):
        st.dataframe(df, hide_index=True)
if fehler:
    with st.expander(f"Nicht bewertet ({len(fehler)})"):
        st.dataframe(fehler, hide_index=True)
st.caption("Bewertung nach Prinzipien des klassischen Value-Investings, Einstieg nach vereinfachtem Fibonacci-Modell. Keine Anlageberatung.")
