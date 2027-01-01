def rechne(fcf, wachstum, zins=0.10, max_wachstum=0.08):
    g, c, jahre = max(0, min(wachstum, max_wachstum)), fcf, []
    for jahr in range(1, 11):
        c *= 1 + g
        jahre.append((jahr, c, c / (1 + zins) ** jahr))
    endwert = c * 1.02 / (zins - 0.02) / (1 + zins) ** 10
    return sum(j[2] for j in jahre) + endwert, jahre, endwert

def innerer_wert(fcf, wachstum, zins=0.10, max_wachstum=0.08):
    return rechne(fcf, wachstum, zins, max_wachstum)[0]
