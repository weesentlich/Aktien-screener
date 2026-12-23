import time
import pandas as pd
import streamlit as st
import yfinance as yf

START = """NESN.SW NOVN.SW ROG.SW GIVN.SW SCHN.SW EMMN.SW LISN.SW BCHN.SW INRN.SW VZN.SW BEAN.SW BELL.SW
AAPL MSFT GOOGL V MA KO PEP PG JNJ COST ADBE MCO TXN
6861.T 7974.T 4063.T 9433.T 6098.T 8035.T"""

def innerer_wert(fcf, wachstum):
    g, c, wert = min(wachstum, 0.15), fcf, 0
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

@st.cache_data(ttl=3600, show_spinner=False)
def pruefe(k):
    t = yf.Ticker(k)
    i = t.info
    if i.get("currency") != i.get("financialCurrency"):
        raise ValueError("Kurs- und Bilanzwährung verschieden")
    g = t.income_stmt.loc["Net Income"].dropna()
    if len(g) < 3 or g.iloc[0] <= 0 or g.iloc[-1] <= 0:
        raise ValueError("Gewinnreihe zu kurz oder Verlust")
    wachstum = (g.iloc[0] / g.iloc[-1]) ** (1 / (len(g) - 1)) - 1
    roe, marge, schuld = i["returnOnEquity"], i["profitMargins"], i["debtToEquity"] / 100
    fcf = i["freeCashflow"] / i["sharesOutstanding"]
    kurs, unten, oben, stopp, status = einstieg(t.history(period="1y").dropna())
    wert = innerer_wert(fcf, wachstum) if fcf > 0 else 0
    marge_s = (wert - kurs) / wert if wert > 0 else -1
    punkte = int(sum([roe >= .15, marge >= .10, schuld <= .5, wachstum >= .05, fcf > 0, marge_s >= .25]))
    return {"Kürzel": k, "Name": i.get("shortName", ""), "Buffett /6": punkte,
            "Kurs": round(kurs, 2), "Innerer Wert": round(wert, 2) if wert else None,
            "Sicherheit %": round(marge_s * 100) if wert else None,
            "Einstiegszone": f"{unten:.2f} - {oben:.2f}", "Stopp unter": round(stopp, 2),
            "Status": status if punkte == 6 else "Kein Kauf"}

st.set_page_config(page_title="Aktien-Screener", layout="wide")
st.title("Buffett-Screener mit Einstiegsprüfung")
liste = st.text_area("Aktien (Yahoo-Kürzel)", START).split()

if st.button("Suchen"):
    zeilen, fehler = [], []
    balken = st.progress(0.0)
    for n, k in enumerate(liste, 1):
        try:
            zeilen.append(pruefe(k))
        except Exception as e:
            fehler.append(f"{k}: {e}")
        balken.progress(n / len(liste))
        time.sleep(0.5)
    if zeilen:
        st.dataframe(pd.DataFrame(zeilen).sort_values("Buffett /6", ascending=False), hide_index=True)
    if fehler:
        with st.expander(f"Nicht bewertet ({len(fehler)})"):
            st.write(fehler)

st.caption("Vereinfachtes Fibonacci-Modell, nicht Borns Originalmethode. Keine Anlageberatung.")
