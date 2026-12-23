import time
import pandas as pd
import streamlit as st
import yfinance as yf

MAERKTE = {
    "Schweiz": "NESN.SW NOVN.SW ROG.SW ABBN.SW ALC.SW GEBN.SW GIVN.SW HOLN.SW KNIN.SW LOGN.SW LONN.SW SIKA.SW SCMN.SW AMRZ.SW SCHN.SW EMMN.SW LISN.SW BCHN.SW INRN.SW VZN.SW BEAN.SW BELL.SW SOON.SW STMN.SW TEMN.SW BARN.SW SGSN.SW SFSN.SW BUCN.SW DKSH.SW",
    "USA": "AAPL MSFT GOOGL AMZN META NVDA V MA KO PEP PG JNJ COST ADBE MCO TXN MRK ABBV LLY UNH HD MCD NKE ORCL CRM AVGO",
    "Europa": "SAP.DE SIE.DE BEI.DE ADS.DE HEN3.DE MRK.DE RAA.DE SY1.DE ASML.AS WKL.AS MC.PA OR.PA RMS.PA AI.PA SU.PA ITX.MC RACE.MI NOVO-B.CO ATCO-A.ST",
    "Japan": "6861.T 7974.T 4063.T 9433.T 6098.T 8035.T 7203.T 6758.T 4568.T",
    "GB": "AZN.L SHEL.L BP.L RIO.L GLEN.L ULVR.L DGE.L GSK.L BATS.L IMB.L REL.L LSEG.L CPG.L EXPN.L TSCO.L NXT.L SGE.L AUTO.L RMV.L HLMA.L BA.L",
}

# Kurs in CHF, Abschluss in USD
USD_ABSCHLUSS = {"NOVN.SW", "ABBN.SW", "LOGN.SW", "ALC.SW", "AMRZ.SW", "TEMN.SW"}
# Kurs in London, Abschluss in USD
GB_USD = {"AZN.L", "SHEL.L", "BP.L", "RIO.L", "DGE.L", "CPG.L", "EXPN.L", "GLEN.L"}

def fx(paar):
    return yf.Ticker(paar).history(period="5d")["Close"].dropna().iloc[-1]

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
    return tabelle.loc[name].dropna()  # neuestes Jahr zuerst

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
    if k.endswith(".L"):  # Londoner Kurse sind in Pence
        if k in GB_USD:
            fcf *= fx("GBP=X")
        elif k == "ULVR.L":
            fcf *= fx("EURGBP=X")
        fcf *= 100
    kurs, unten, oben, stopp, status = einstieg(t.history(period="1y").dropna())
    wert = innerer_wert(fcf, wachstum) if fcf > 0 else 0
    marge_s = (wert - kurs) / wert if wert > 0 else -1
    punkte = int(sum([roe >= .15, marge >= .10, schuld <= .5, wachstum >= .05, fcf > 0, marge_s >= .25]))
    return {"Kürzel": k, "Buffett /6": punkte,
            "EK-Rendite %": round(roe * 100), "Marge %": round(marge * 100),
            "Schulden/EK": round(schuld, 2), "Wachstum %": round(wachstum * 100),
            "Kurs": round(kurs, 2), "Innerer Wert": round(wert, 2) if wert else None,
            "Sicherheit %": round(marge_s * 100) if wert else None,
            "Einstiegszone": f"{unten:.2f} - {oben:.2f}", "Stopp unter": round(stopp, 2),
            "Chart": status, "Status": status if punkte == 6 else "Kein Kauf"}

st.set_page_config(page_title="Aktien-Screener", page_icon="📈", layout="wide")
st.markdown("""<style>
.stApp {background: linear-gradient(160deg, #eef4fb, #e6f2ee); color: #1f2a37;}
header[data-testid="stHeader"] {background: transparent;}
h1, h3, label, p {color: #1f2a37 !important;}
h1 {font-weight: 800; letter-spacing: -0.5px;}
div[data-baseweb="select"] > div, textarea {
  background: #ffffff !important; color: #1f2a37 !important; border-radius: 12px !important;}
.stButton button {background: #1f6f8b; border: none; border-radius: 12px; padding: 0.6rem 2.5rem;}
.stButton button p {color: #ffffff !important; font-weight: 600;}
div[data-testid="stDataFrame"] {background: #ffffff; border-radius: 12px; padding: 6px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.08);}
</style>""", unsafe_allow_html=True)

st.title("📈 Buffett-Screener")
laender = st.multiselect("Länder", list(MAERKTE), default=["Schweiz"])
vorgabe = " ".join(MAERKTE[x] for x in laender)
liste = st.text_area("Aktien", vorgabe).split()
st.write(f"{len(liste)} Aktien ausgewählt")

if st.button("Suchen", type="primary"):
    zeilen, fehler = [], []
    balken = st.progress(0.0)
    for n, k in enumerate(liste, 1):
        try:
            zeilen.append(pruefe(k))
        except Exception as e:
            fehler.append(f"{k}: {e}")
        balken.progress(n / len(liste))
        time.sleep(0.5)
    st.write(f"{len(liste)} abgefragt, {len(zeilen)} bewertet")
    if zeilen:
        df = pd.DataFrame(zeilen).sort_values("Buffett /6", ascending=False)
        st.subheader("Kaufsignale laut Chart")
        treffer = df[df["Chart"] == "KAUFZONE + Signal"]
        if treffer.empty:
            st.write("Heute keine Kaufsignale.")
        else:
            st.dataframe(treffer, hide_index=True)
        st.subheader("Alle Aktien")
        st.dataframe(df, hide_index=True)
    if fehler:
        with st.expander(f"Nicht bewertet ({len(fehler)})"):
            st.write(fehler)

st.caption("Vereinfachtes Fibonacci-Modell, nicht Borns Originalmethode. Keine Anlageberatung.")
