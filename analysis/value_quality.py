def kriterien(roe, marge, schuld, wachstum, fcf, sicherheit):
    return {"EK-Rendite ≥ 15 %": roe >= .15, "Marge ≥ 10 %": marge >= .10,
            "Schulden/EK ≤ 0.5": schuld <= .5, "Wachstum ≥ 5 %": wachstum >= .05,
            "Geldfluss positiv": fcf > 0, "Sicherheitsmarge ≥ 25 %": sicherheit >= .25}
