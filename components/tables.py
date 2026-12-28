import pandas as pd
import streamlit as st
from analysis.avt_score import teile

def ergebnis():
    zeilen, fehler = st.session_state.get("ergebnis", ([], []))
    if not zeilen:
        return None, fehler
    df = pd.DataFrame(zeilen)
    mindest = st.session_state.get("mindest", 0.25)
    punkte = [teile(z, mindest) for _, z in df.iterrows()]
    df.insert(2, "AVT", [sum(p) for p in punkte])
    df["V"], df["Q"], df["T"] = zip(*punkte)
    return df.sort_values(["AVT", "Value-Check /6"], ascending=False).reset_index(drop=True), fehler
