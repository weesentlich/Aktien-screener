def einstieg(h):
    tief = h["Low"].min()
    hoch = h.loc[h["Low"].idxmin():, "High"].max()
    d, kurs = hoch - tief, h["Close"].iloc[-1]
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
