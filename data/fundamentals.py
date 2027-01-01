import streamlit as st
import yfinance as yf
from analysis.intrinsic_value import innerer_wert
from analysis.technical_timing import einstieg
from analysis.value_quality import kriterien
from data.data_quality import zeile, in_kurswaehrung
from data.market_data import kurse

FINANZ = set("""SREN.SW ZURN.SW SLHN.SW UBSG.SW BAER.SW BALN.SW HELN.SW VONN.SW CMBN.SW
JPM BAC WFC C GS MS ALV.DE MUV2.DE HNR1.DE DBK.DE CBK.DE TLX.DE HSBA.L BARC.L LLOY.L
NWG.L STAN.L AV.L LGEN.L PRU.L PHNX.L MNG.L 8306.T 8316.T 8411.T 8766.T 8725.T 8750.T""".split())

@st.cache_data(ttl=3600, show_spinner=False)
def pruefe(k, zins, max_wachstum, mindest):
    t = yf.Ticker(k)
    try:
        branche = t.info.get("industry") or ""
    except Exception:
        branche = ""
    if k in FINANZ or (branche.startswith(("Banks", "Insurance")) and "Broker" not in branche):
        raise ValueError("Bank oder Versicherung, Kriterien nicht geeignet")
    er, bilanz, geld = t.income_stmt, t.balance_sheet, t.cashflow
    g = zeile(er, "Net Income")
    if len(g) < 3 or g.iloc[0] <= 0 or g.iloc[-1] <= 0:
        raise ValueError("Gewinnreihe zu kurz oder Verlust")
    wachstum = (g.iloc[0] / g.iloc[-1]) ** (1 / (len(g) - 1)) - 1
    eigen = zeile(bilanz, "Stockholders Equity").iloc[0]
    if eigen <= 0:
        raise ValueError("Negatives Eigenkapital")
    roe = g.iloc[0] / eigen
    umsatz = er.reindex(["Total Revenue", "Operating Revenue"])[g.index[0]].dropna()
    if umsatz.empty:
        raise ValueError("Angabe fehlt: Umsatz")
    marge = g.iloc[0] / umsatz.iloc[0]
    hinweise = [] if branche else ["Branche ungeprüft"]
    if "Total Debt" in bilanz.index and not bilanz.loc["Total Debt"].dropna().empty:
        schuld = bilanz.loc["Total Debt"].dropna().iloc[0] / eigen
    else:
        schuld = 0
        hinweise.append("Schulden fehlen")
    reihe = zeile(geld, "Free Cash Flow").head(4)
    fcf = min(reihe.mean(), reihe.iloc[0]) / zeile(bilanz, "Ordinary Shares Number").iloc[0]
    h = kurse(k)
    fcf, waehrung = in_kurswaehrung(k, t, fcf)
    if waehrung:
        hinweise.append(waehrung)
    kurs, unten, oben, stopp, status = einstieg(h)
    wert = innerer_wert(fcf, wachstum, zins, max_wachstum) if fcf > 0 else 0
    if wert and not kurs / 4 <= wert <= kurs * 4:
        wert = 0
        hinweise.append("Wert nicht verlässlich")
    sicher = (wert - kurs) / wert if wert > 0 else -1
    if marge > 0.4 and roe > 0.6 or wachstum > 0.5:
        hinweise.append("Sondereffekt möglich")
    punkte = int(sum(kriterien(roe, marge, schuld, wachstum, fcf, sicher, mindest).values()))
    try:
        name = t.history_metadata.get("longName") or k
    except Exception:
        name = k
    return {"Name": name, "Kürzel": k, "Value-Check /6": punkte, "Kurs": round(kurs, 2),
            "Heute %": round((kurs / h["Close"].iloc[-2] - 1) * 100, 2),
            "Innerer Wert": round(wert, 2) if wert else None,
            "Sicherheit %": round(sicher * 100) if wert else None,
            "EK-Rendite %": round(roe * 100), "Marge %": round(marge * 100),
            "Schulden/EK": round(schuld, 2), "Wachstum %": round(wachstum * 100),
            "Zone unten": round(unten, 2), "Zone oben": round(oben, 2), "Stopp unter": round(stopp, 2),
            "Chart": status, "Status": status if punkte == 6 else "Kein Kauf",
            "Daten": ", ".join(hinweise) or "ok", "Geldfluss ok": bool(fcf > 0),
            "Geldfluss je Aktie": float(fcf), "Wachstum genau": float(wachstum), "Zins": zins, "Deckel": max_wachstum}
