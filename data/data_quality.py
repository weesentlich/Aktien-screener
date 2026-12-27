import yfinance as yf

# Ersatzlisten, falls Yahoo die Abschlusswährung nicht liefert
USD_BEKANNT = {"NOVN.SW", "ABBN.SW", "LOGN.SW", "ALC.SW", "AMRZ.SW", "TEMN.SW",
               "AZN.L", "SHEL.L", "BP.L", "RIO.L", "DGE.L", "CPG.L", "EXPN.L", "GLEN.L"}
EUR_BEKANNT = {"ULVR.L"}

def zeile(tabelle, name):
    if name not in tabelle.index or tabelle.loc[name].dropna().empty:
        raise ValueError(f"Angabe fehlt: {name}")
    return tabelle.loc[name].dropna()

def fx(von, nach):
    if von == nach:
        return 1.0
    return yf.Ticker(f"{von}{nach}=X").history(period="5d")["Close"].dropna().iloc[-1]

def in_kurswaehrung(k, ticker, wert):
    kurs_w = ticker.history_metadata.get("currency")
    try:
        abschluss_w = ticker.info.get("financialCurrency")
    except Exception:
        abschluss_w = None
    hinweis = ""
    if not abschluss_w:
        if k in USD_BEKANNT:
            abschluss_w = "USD"
        elif k in EUR_BEKANNT:
            abschluss_w = "EUR"
        else:
            hinweis = "Währung ungeprüft"
            abschluss_w = "GBP" if kurs_w == "GBp" else kurs_w
    pence = kurs_w == "GBp"  # Londoner Kurse in Pence
    ziel = "GBP" if pence else kurs_w
    wert *= fx(abschluss_w, ziel)
    return (wert * 100 if pence else wert), hinweis
