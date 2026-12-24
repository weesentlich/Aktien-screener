import time
import pandas as pd
import streamlit as st
import yfinance as yf
import auswahl
import design
from maerkte import MAERKTE

USD_ABSCHLUSS = {"NOVN.SW", "ABBN.SW", "LOGN.SW", "ALC.SW", "AMRZ.SW", "TEMN.SW"}
GB_USD = {"AZN.L", "SHEL.L", "BP.L", "RIO.L", "DGE.L", "CPG.L", "EXPN.L", "GLEN.L"}
INDIZES = {"SMI": "^SSMI", "S&P 500": "^GSPC", "DAX": "^GDAXI", "Nikkei": "^N225", "FTSE 100": "^FTSE"}

def fx(paar):
    return yf.Ticker(paar).history(period="5d")["Close"].dropna().iloc[-1]

@st.cache_data(ttl=900, show_spinner=False)
def verlauf(k):
    return yf.Ticker(k).history(period="1y").dropna()

def innerer_wert(fcf, wachstum):
    g, c, wert = max(0, min(wachstum, 0.15)), fcf, 0
    for jahr in range(1, 11):
        c *= 1 + g
        wert += c / 1.09 ** jahr
    return wert + c * 1.025 / (0.09 - 0.025) / 1.09 ** 10

def einstieg(h):
    tief = h["Low"].min()
    hoch = h.loc[h["Low"].idxmin():, "High"].max()
    d = hoch - tief
    kurs = h["Close"].iloc[-1]
    unten, oben = hoch - 0.618 * d, hoch - 0.382 * d
    if d / tief < 0.15:
        status = "Keine klare Welle"
    elif kurs > oben:
        status = "Warten"
    elif kurs < unten:
        status = "Unter Zone"
    elif kurs > h["High"].iloc[-2]:
        status = "KAUFZONE + Signal"
    else:
        status = "In Zone, Signal abwarten"
    return kurs, unten, oben, tief, status

def zeile(tabelle, name):
    if name not in tabelle.index or tabelle.loc[name].dropna().empty:
        raise ValueError(f"Angabe fehlt: {name}")
    return tabelle.loc[name].dropna()

@st.cache_data(ttl=3600, show_spinner=False)
def pruefe(k):
    t = yf.Ticker(k)
    er, bilanz, geld = t.income_stmt, t.balance_sheet, t.cashflow
    g = zeile(er, "Net Income")
    if len(g) < 3 or g.iloc[0] <= 0 or g.iloc[-1] <= 0:
        raise ValueError("Gewinnreihe zu kurz oder Verlust")
    wachstum = (g.iloc[0] / g.iloc[-1]) ** (1 / (len(g) - 1)) - 1
    eigen = zeile(bilanz, "Stockholders Equity").iloc[0]
    if eigen <= 0:
        raise ValueError("Negatives Eigenkapital")
    roe = g.iloc[0] / eigen
    marge = g.iloc[0] / zeile(er, "Total Revenue").iloc[0]
    schuld = (zeile(bilanz, "Total Debt").iloc[0] if "Total Debt" in bilanz.index else 0) / eigen
    fcf = zeile(geld, "Free Cash Flow").head(4).mean() / zeile(bilanz, "Ordinary Shares Number").iloc[0]
    if k in USD_ABSCHLUSS:
        fcf *= fx("CHF=X")
    if k.endswith(".L"):
        if k in GB_USD:
            fcf *= fx("GBP=X")
        elif k == "ULVR.L":
            fcf *= fx("EURGBP=X")
        fcf *= 100
    h = verlauf(k)
    kurs, unten, oben, stopp, status = einstieg(h)
    wert = innerer_wert(fcf, wachstum) if fcf > 0 else 0
    marge_s = (wert - kurs) / wert if wert > 0 else -1
    punkte = int(sum([roe >= .15, marge >= .10, schuld <= .5, wachstum >= .05, fcf > 0, marge_s >= .25]))
    try:
        firma = t.history_metadata.get("longName") or k
    except Exception:
        firma = k
    return {"Name": firma, "Kürzel": k, "Buffett /6": punkte, "Kurs": round(kurs, 2),
            "Heute %": round((kurs / h["Close"].iloc[-2] - 1) * 100, 2),
            "Innerer Wert": round(wert, 2) if wert else None,
            "Sicherheit %": round(marge_s * 100) if wert else None,
            "EK-Rendite %": round(roe * 100), "Marge %": round(marge * 100),
            "Schulden/EK": round(schuld, 2), "Wachstum %": round(wachstum * 100),
            "Zone unten": round(unten, 2), "Zone oben": round(oben, 2), "Stopp unter": round(stopp, 2),
            "Chart": status, "Status": status if punkte == 6 else "Kein Kauf"}

def aktienfinder():
    liste, start = auswahl.zeige(MAERKTE)
    st.title("🔍 Aktienfinder")

    if start:
        zeilen, fehler = [], []
        balken = st.progress(0.0)
        for n, k in enumerate(liste, 1):
            try:
                zeilen.append(pruefe(k))
            except Exception as e:
                fehler.append(f"{k}: {e}")
            balken.progress(n / len(liste))
            time.sleep(0.5)
        st.session_state["ergebnis"] = (zeilen, fehler)

    zeilen, fehler = st.session_state.get("ergebnis", ([], []))
    if not zeilen:
        st.info("Links einen Markt wählen und auf «Suchen» klicken.")
    else:
        df = pd.DataFrame(zeilen).sort_values("Buffett /6", ascending=False)
        spalten = ["Name", "Kürzel", "Kurs", "Heute %", "Buffett /6"]
        a, b = st.columns(2)
        with a, st.container(key="karte_gewinner"):
            st.subheader("🟢 Tagesgewinner")
            st.dataframe(df.nlargest(5, "Heute %")[spalten], hide_index=True)
        with b, st.container(key="karte_verlierer"):
            st.subheader("🔴 Tagesverlierer")
            st.dataframe(df.nsmallest(5, "Heute %")[spalten], hide_index=True)

        with st.container(key="karte_signale"):
            st.subheader("Kaufsignale laut Chart")
            treffer = df[df["Chart"] == "KAUFZONE + Signal"]
            if treffer.empty:
                st.write("Zurzeit keine Kaufsignale.")
            else:
                st.dataframe(treffer, hide_index=True)

        with st.container(key="karte_detail"):
            namen = dict(zip(df["Kürzel"], df["Name"]))
            wahl = st.selectbox("Aktie im Detail", df["Kürzel"], format_func=lambda k: f"{namen[k]} ({k})")
            z = df[df["Kürzel"] == wahl].iloc[0]
            m = st.columns(4)
            m[0].metric("Kurs", z["Kurs"], f"{z['Heute %']:+.2f} %")
            m[1].metric("Buffett", f"{z['Buffett /6']}/6")
            m[2].metric("Kaufzone", f"{z['Zone unten']} - {z['Zone oben']}")
            m[3].metric("Status", z["Status"])
            kurve = verlauf(wahl)[["Close"]].rename(columns={"Close": "Kurs"})
            kurve["Zone oben"], kurve["Zone unten"] = z["Zone oben"], z["Zone unten"]
            st.line_chart(kurve, color=["#6c55e0", "#2e9e6b", "#d9822b"])

        with st.container(key="karte_alle"):
            st.subheader("Alle Aktien")
            st.dataframe(df, hide_index=True)

    if fehler:
        with st.expander(f"Nicht bewertet ({len(fehler)})"):
            st.write(fehler)

    st.caption("Vereinfachtes Fibonacci-Modell, nicht Borns Originalmethode. Keine Anlageberatung.")

def boersenbarometer():
    st.title("🌍 Börsenbarometer")
    kacheln = ""
    for name, k in INDIZES.items():
        try:
            kurs, p = design.kurz(k)
            farbe = "#127a46" if p >= 0 else "#c0392b"
            kacheln += f"<div class='kachel'><small>{name}</small><br><b>{kurs:,.0f}</b><br><span style='color:{farbe}'>{p:+.2f} %</span></div>"
        except Exception:
            pass
    st.markdown(f"<div class='raster'>{kacheln}</div><br>", unsafe_allow_html=True)
    with st.container(key="karte_index"):
        name = st.radio("Index", list(INDIZES), horizontal=True)
        try:
            st.line_chart(verlauf(INDIZES[name])["Close"], height=380, color="#6c55e0")
        except Exception:
            st.write("Indexdaten zurzeit nicht verfügbar.")

design.zeige()
st.navigation([
    st.Page(aktienfinder, title="Aktienfinder", icon="🔍", default=True),
    st.Page(boersenbarometer, title="Börsenbarometer", icon="🌍", url_path="barometer"),
]).run()
