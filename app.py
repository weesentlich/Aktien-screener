import time
import pandas as pd
import streamlit as st
import yfinance as yf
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
    return {"Kürzel": k, "Buffett /6": punkte, "Kurs": round(kurs, 2),
            "Heute %": round((kurs / h["Close"].iloc[-2] - 1) * 100, 2),
            "Innerer Wert": round(wert, 2) if wert else None,
            "Sicherheit %": round(marge_s * 100) if wert else None,
            "EK-Rendite %": round(roe * 100), "Marge %": round(marge * 100),
            "Schulden/EK": round(schuld, 2), "Wachstum %": round(wachstum * 100),
            "Zone unten": round(unten, 2), "Zone oben": round(oben, 2), "Stopp unter": round(stopp, 2),
            "Chart": status, "Status": status if punkte == 6 else "Kein Kauf"}

st.set_page_config(page_title="Aktien-Screener", page_icon="📈", layout="wide")
st.markdown("""<style>
.stApp {background: linear-gradient(150deg, #cdc3f7, #ece9fd 45%, #d9d0fa); color: #222244;}
header[data-testid="stHeader"] {background: transparent;}
section[data-testid="stSidebar"] {background: rgba(255,255,255,0.65);}
h1, h2, h3, label, p {color: #222244 !important;}
[class*="st-key-karte"] {background: rgba(255,255,255,0.85); border-radius: 18px;
  padding: 18px; box-shadow: 0 8px 24px rgba(90,70,180,0.12);}
div[data-baseweb="select"] > div, textarea {background: #ffffff !important; color: #222244 !important;}
.stButton button {background: #6c55e0; border: none; border-radius: 12px; width: 100%;}
.stButton button p {color: #ffffff !important; font-weight: 600;}
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.header("✦ Auswahl")
    laender = st.multiselect("Länder", list(MAERKTE), default=["Schweiz"])
    liste = st.text_area("Aktien", " ".join(MAERKTE[x] for x in laender), height=250).split()
    st.write(f"{len(liste)} Aktien ausgewählt")
    start = st.button("Suchen", type="primary")

st.title("Buffett-Screener")

links, rechts = st.columns([2, 1])
with links, st.container(key="karte_index"):
    name = st.radio("Index", list(INDIZES), horizontal=True)
    try:
        h = verlauf(INDIZES[name])
        neu, alt = h["Close"].iloc[-1], h["Close"].iloc[-2]
        st.metric(name, f"{neu:,.2f}", f"{(neu / alt - 1) * 100:+.2f} %")
        st.area_chart(h["Close"], height=220, color="#6c55e0")
    except Exception:
        st.write("Indexdaten zurzeit nicht verfügbar.")
with rechts, st.container(key="karte_markt"):
    st.subheader("Marktübersicht")
    for n, k in INDIZES.items():
        try:
            c = verlauf(k)["Close"]
            p = (c.iloc[-1] / c.iloc[-2] - 1) * 100
            farbe = "green" if p >= 0 else "red"
            st.markdown(f"**{n}** · {c.iloc[-1]:,.0f} · :{farbe}[{p:+.2f} %]")
        except Exception:
            st.write(f"{n}: keine Daten")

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
if zeilen:
    df = pd.DataFrame(zeilen).sort_values("Buffett /6", ascending=False)
    spalten = ["Kürzel", "Kurs", "Heute %", "Buffett /6"]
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
        wahl = st.selectbox("Aktie im Detail", df["Kürzel"])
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
