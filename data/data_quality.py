import yfinance as yf

USD_IN_CHF = {"NOVN.SW", "ABBN.SW", "LOGN.SW", "ALC.SW", "AMRZ.SW", "TEMN.SW"}
GB_USD = {"AZN.L", "SHEL.L", "BP.L", "RIO.L", "DGE.L", "CPG.L", "EXPN.L", "GLEN.L"}

def zeile(tabelle, name):
    if name not in tabelle.index or tabelle.loc[name].dropna().empty:
        raise ValueError(f"Angabe fehlt: {name}")
    return tabelle.loc[name].dropna()

def fx(paar):
    return yf.Ticker(paar).history(period="5d")["Close"].dropna().iloc[-1]

def in_kurswaehrung(k, wert):
    if k in USD_IN_CHF:
        wert *= fx("CHF=X")
    if k.endswith(".L"):
        if k in GB_USD:
            wert *= fx("GBP=X")
        elif k == "ULVR.L":
            wert *= fx("EURGBP=X")
        wert *= 100  # Londoner Kurse in Pence
    return wert
