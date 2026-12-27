def innerer_wert(fcf, wachstum, zins=0.09, max_wachstum=0.15):
    g, c, wert = max(0, min(wachstum, max_wachstum)), fcf, 0
    for jahr in range(1, 11):
        c *= 1 + g
        wert += c / (1 + zins) ** jahr
    return wert + c * 1.025 / (zins - 0.025) / (1 + zins) ** 10
