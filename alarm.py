import os
import yfinance as yf
from data.data_quality import zeile, in_kurswaehrung

ABSCHLAG = float(os.environ.get("ABSCHLAG", "30"))

def pruefe(k):
    t = yf.Ticker(k)
    branche = t.info.get("industry") or ""
    if branche.startswith(("Banks", "Insurance")) and "Broker" not in branche:
        raise ValueError("Bank oder Versicherung")
    er, bilanz = t.income_stmt, t.balance_sheet
    g = zeile(er, "Net Income")
    if len(g) < 3 or g.iloc[0] <= 0 or g.iloc[-1] <= 0:
        raise ValueError("Gewinnreihe zu kurz oder Verlust")
    wachstum = (g.iloc[0] / g.iloc[-1]) ** (1 / (len(g) - 1)) - 1
    eigen = zeile(bilanz, "Stockholders Equity").iloc[0]
    schulden = bilanz.loc["Total Debt"].dropna() if "Total Debt" in bilanz.index else []
    schuld = schulden.iloc[0] / eigen if len(schulden) else 0
    reihe = zeile(t.cashflow, "Free Cash Flow").head(4)
    fcf = min(reihe.mean(), reihe.iloc[0]) / zeile(bilanz, "Ordinary Shares Number").iloc[0]
    kurs = t.history(period="5d")["Close"].dropna().iloc[-1]
    fcf, hinweis = in_kurswaehrung(k, t, fcf)
    if not fcf > 0 or eigen <= 0:
        raise ValueError("Geldfluss oder Eigenkapital nicht positiv")

    c, wert = fcf, 0
    for jahr in range(1, 11):
        c *= 1 + max(0, min(wachstum, 0.08))
        wert += c / 1.10 ** jahr
    wert += c * 1.02 / (0.10 - 0.02) / 1.10 ** 10

    umsatz = zeile(er, "Total Revenue").iloc[0]
    qualitaet = sum([g.iloc[0] / eigen >= .15, g.iloc[0] / umsatz >= .10,
                     schuld <= .5, wachstum >= .05, fcf > 0])
    return kurs, wert, (1 - kurs / wert) * 100, int(qualitaet), hinweis

liste = open("watchlist.txt").read().split()
treffer, namen, fehler = [], [], 0
for k in liste:
    try:
        kurs, wert, rabatt, qualitaet, hinweis = pruefe(k)
        print(f"{k}: Kurs {kurs:.2f}, Wert {wert:.2f}, Abschlag {rabatt:.0f} %")
        if rabatt >= ABSCHLAG:
            namen.append(k)
            treffer.append(f"- **{k}**: Kurs {kurs:.2f}, Wert {wert:.2f}, "
                           f"Abschlag {rabatt:.0f} %, Qualität {qualitaet}/5 {hinweis}")
    except Exception as e:
        fehler += 1
        print(f"{k}: nicht bewertet ({e})")

if liste and fehler == len(liste):
    raise SystemExit("Keine einzige Aktie konnte geprüft werden")
if treffer:
    with open("titel.txt", "w") as f:
        f.write("Value-Alarm: " + ", ".join(namen))
    with open("meldung.md", "w") as f:
        f.write("\n".join(treffer) + "\n\nSchätzung aus automatischen Daten, vor einem Kauf prüfen.")
