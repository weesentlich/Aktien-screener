import streamlit as st
import yfinance as yf
from analysis.intrinsic_value import innerer_wert
from analysis.technical_timing import einstieg
from analysis.value_quality import kriterien
from data.data_quality import zeile, in_kurswaehrung
from data.market_data import kurse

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
    fcf = in_kurswaehrung(k, fcf)
    h = kurse(k)
    kurs, unten, oben, stopp, status = einstieg(h)
    wert = innerer_wert(fcf, wachstum) if fcf > 0 else 0
    sicher = (wert - kurs) / wert if wert > 0 else -1
    punkte = int(sum(kriterien(roe, marge, schuld, wachstum, fcf, sicher).values()))
    try:
        name = t.history_metadata.get("longName") or k
    except Exception:
        name = k
    return {"Name": name, "Kürzel": k, "Buffett /6": punkte, "Kurs": round(kurs, 2),
            "Heute %": round((kurs / h["Close"].iloc[-2] - 1) * 100, 2),
            "Innerer Wert": round(wert, 2) if wert else None,
            "Sicherheit %": round(sicher * 100) if wert else None,
            "EK-Rendite %": round(roe * 100), "Marge %": round(marge * 100),
            "Schulden/EK": round(schuld, 2), "Wachstum %": round(wachstum * 100),
            "Zone unten": round(unten, 2), "Zone oben": round(oben, 2), "Stopp unter": round(stopp, 2),
            "Chart": status, "Status": status if punkte == 6 else "Kein Kauf"}
