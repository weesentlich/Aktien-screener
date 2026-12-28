import pandas as pd

TIMING = {"KAUFZONE + Signal": 20, "In Zone, Signal abwarten": 12, "Warten": 5}

def teile(z, mindest):
    sicher = z["Sicherheit %"]
    if pd.isna(sicher):
        value = 0
    elif mindest <= 0:
        value = 40 if sicher >= 0 else 0
    else:
        value = round(40 * min(max(sicher / 100 / mindest, 0), 1))
    qualitaet = 8 * sum([bool(z["EK-Rendite %"] >= 15), bool(z["Marge %"] >= 10),
                         bool(z["Schulden/EK"] <= 0.5), bool(z["Wachstum %"] >= 5),
                         bool(pd.notna(z["Innerer Wert"]))])
    return value, qualitaet, TIMING.get(z["Chart"], 0)
