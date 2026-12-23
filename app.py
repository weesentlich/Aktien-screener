CH = """
NESN NOVN ROG ABBN ALC GEBN GIVN HOLN KNIN LOGN
LONN SIKA SCMN AMRZ CFR UHR SCHN SOON STMN SGSN
EMMN LISN BCHN INRN VZN BEAN BELL TEMN BARN SFSN
BUCN DKSH SDZ GALD AVOL FHZN FI-N GF SUN HUBN
COMET IFCN VACN TECN YPSN SKAN PMN KARN BOSN DAE
BYS INA CICN SWON SOFT ADEN CLN EMSN DOCM ZEHN
ARBN FORN MBTN MEDX BSLN IDIA COTN KOMN OERL RIEN
SRAIL SWTQ LAND PEDU ORON HOCN JFN LEHN METN MOVE
PHPN SENS TKBP APGN ALSN ALLN ASWN AUTN CPHN VETN
GURN MOBN PSPN SPSN ACLN SIGN VONN UBXN KUD POLN
"""
USA = """
AAPL MSFT GOOGL AMZN META NVDA AVGO ORCL CRM ADBE
V MA PYPL ACN CSCO IBM INTU NOW TXN QCOM
AMD INTC MU AMAT LRCX KLAC ADI SNPS CDNS ANET
KO PEP PG JNJ MRK ABBV LLY UNH PFE TMO
ABT DHR BMY AMGN GILD ISRG SYK MDT VRTX REGN
HD LOW MCD SBUX NKE TJX COST WMT TGT BKNG
CMG MAR ORLY AZO ROST YUM HSY GIS KMB CL
MDLZ MO PM STZ MNST KDP KR SYY ADM EL
CAT DE HON GE RTX LMT NOC GD UPS UNP
CSX NSC ETN EMR ITW PH MMM WM RSG CTAS
MCO SPGI MSCI FDS VRSK ADP PAYX ROP FAST GWW
"""
EUROPA = """
SAP.DE SIE.DE BEI.DE ADS.DE HEN3.DE MRK.DE RAA.DE SY1.DE DTE.DE BAS.DE
BAYN.DE BMW.DE MBG.DE VOW3.DE IFX.DE DHL.DE MTX.DE HEI.DE FRE.DE FME.DE
CON.DE EVK.DE PUM.DE SHL.DE BNR.DE NEM.DE G1A.DE KBX.DE NDA.DE EOAN.DE
MC.PA OR.PA RMS.PA AI.PA SU.PA TTE.PA SAN.PA AIR.PA SAF.PA EL.PA
KER.PA BN.PA RI.PA DG.PA SGO.PA CAP.PA DSY.PA PUB.PA LR.PA ML.PA
ORA.PA ENGI.PA VIE.PA HO.PA TEP.PA EN.PA RNO.PA STMPA.PA BVI.PA ERF.PA
ASML.AS WKL.AS AD.AS HEIA.AS PHIA.AS ASM.AS BESI.AS AKZA.AS RAND.AS KPN.AS
ITX.MC IBE.MC TEF.MC REP.MC AMS.MC FER.MC ACS.MC AENA.MC RACE.MI ENI.MI
ENEL.MI MONC.MI PRY.MI CPR.MI REC.MI NOVO-B.CO DSV.CO CARL-B.CO COLO-B.CO ORSTED.CO
ATCO-A.ST VOLV-B.ST HM-B.ST ERIC-B.ST SAND.ST ASSA-B.ST HEXA-B.ST ALFA.ST EPI-A.ST ESSITY-B.ST
NOKIA.HE KNEBV.HE NESTE.HE UPM.HE EQNR.OL MOWI.OL ABI.BR UCB.BR SOLB.BR UMI.BR
"""
JAPAN = """
7203 6758 6861 7974 4063 9433 6098 8035 4568 9432
9434 9984 7267 7269 7270 7201 6902 7011 7012 7013
6501 6503 6504 6506 6594 6645 6701 6702 6723 6752
6762 6857 6920 6954 6971 6981 7733 7741 7751 7752
4502 4503 4507 4519 4523 4151 4543 4901 4911 4452
2502 2503 2801 2802 2914 2269 2282 3382 8267 9983
3092 7453 9843 4661 4689 4755 2413 4324 9602 9735
8001 8002 8031 8053 8058 8015 3407 3402 4005 4188
4183 4021 4004 5108 5201 5332 5333 5401 5411 5713
5802 5803 6301 6305 6326 6367 6273 6146 7832 7309
9020 9021 9022 9101 9104 9107 9201 9202 1925 1928
"""
GB = """
AZN SHEL BP RIO GLEN ULVR DGE GSK BATS IMB
REL LSEG CPG EXPN TSCO NXT SGE AUTO RMV HLMA
BA AAL ANTO FRES SBRY MKS KGF JD BRBY WTB
IHG PSON INF WPP ITV VOD BT-A NG SSE CNA
SVT UU PNN RR MRO SMIN SPX WEIR IMI RTO
BNZL DCC CRDA JMAT HLN RKT CCH ABF CWK TATE
SN CTEC HIK IDS EZJ IAG WIZZ TW PSN BDEV
BKG VTY CRST RDW BWY HWDN TPK GFTU DPLM SXS
BME GRG DOM MAB JDW PETS DNLM CURY FRAS WOSG
QQ CHG BAB SRP MTO HAS PAGE ITRK RWS KNOS
CCC SCT BYG GAW OXIG RSW VCT ELM HFG PFD
"""

def mit(text, endung=""):
    return " ".join(dict.fromkeys(t + endung for t in text.split()))

MAERKTE = {
    "Schweiz": mit(CH, ".SW"),
    "USA": mit(USA),
    "Europa": mit(EUROPA),
    "Japan": mit(JAPAN, ".T"),
    "GB": mit(GB, ".L"),
}

# Kurs in CHF, Abschluss in USD
USD_ABSCHLUSS = {"NOVN.SW", "ABBN.SW", "LOGN.SW", "ALC.SW", "AMRZ.SW", "TEMN.SW"}
# Kurs in London, Abschluss in USD
GB_USD = {"AZN.L", "SHEL.L", "BP.L", "RIO.L", "DGE.L", "CPG.L", "EXPN.L", "GLEN.L"}

def fx(paar):
    return yf.Ticker(paar).history(period="5d")["Close"].dropna().iloc[-1]

def innerer_wert(fcf, wachstum):
    g, c, wert = max(0, min(wachstum, 0.15)), fcf, 0
    from maerkte import MAERKTE for jahr in range(1, 11):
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
