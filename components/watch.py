import streamlit as st

def liste():
    if "watch" not in st.session_state:
        text = st.query_params.get("w", "")
        st.session_state["watch"] = [k for k in text.split(",") if k]
    return st.session_state["watch"]

def knopf(k):
    merk = liste()
    if k in merk:
        if st.button("★ Aus der Watchlist entfernen"):
            merk.remove(k)
            st.rerun()
    elif st.button("☆ Zur Watchlist"):
        merk.append(k)
        st.rerun()
