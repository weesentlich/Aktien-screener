import streamlit as st
from components import watch
from data.fundamentals import pruefe

st.title("⭐ Watchlist")
merk = watch.liste()
text = st.text_input("Kürzel, mit Komma getrennt", ",".join(merk))
merk[:] = list(dict.fromkeys(k.strip().upper() for k in text.split(",") if k.strip()))
st.query_params["w"] = ",".join(merk)

if merk and st.button("Jetzt prüfen", type="primary"):
    zeilen = []
    for k in merk:
        try:
            zeilen.append(pruefe(k, 0.09, 0.15, st.session_state.get("mindest", 0.25)))
        except Exception as e:
            st.warning(f"{k}: {e}")
    st.dataframe(zeilen, hide_index=True)
st.caption("Lege diese Seite als Lesezeichen ab, um die Liste zu behalten.")
