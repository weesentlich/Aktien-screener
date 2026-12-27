import streamlit as st

def kriterien(roe, marge, schuld, wachstum, fcf, sicherheit, mindest=None):
    if mindest is None:
        mindest = st.session_state.get("mindest", 0.25)
    return {"EK-Rendite ≥ 15 %": roe >= .15, "Marge ≥ 10 %": marge >= .10,
            "Schulden/EK ≤ 0.5": schuld <= .5, "Wachstum ≥ 5 %": wachstum >= .05,
            "Geldfluss positiv": fcf > 0,
            f"Sicherheitsmarge ≥ {mindest:.0%}": sicherheit >= mindest}def kriterien(roe, marge, schuld, wachstum, fcf, sicherheit):
    return {"EK-Rendite ≥ 15 %": roe >= .15, "Marge ≥ 10 %": marge >= .10,
            "Schulden/EK ≤ 0.5": schuld <= .5, "Wachstum ≥ 5 %": wachstum >= .05,
            "Geldfluss positiv": fcf > 0, "Sicherheitsmarge ≥ 25 %": sicherheit >= .25}
