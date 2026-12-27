import pandas as pd
import streamlit as st

def ergebnis():
    zeilen, fehler = st.session_state.get("ergebnis", ([], []))
    if not zeilen:
        return None, fehler
    return pd.DataFrame(zeilen).sort_values("Buffett /6", ascending=False).reset_index(drop=True), fehler
