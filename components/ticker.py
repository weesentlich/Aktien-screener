import streamlit as st
from data.market_data import kurz

WERTE = {"🥇 Gold": "GC=F", "🥈 Silber": "SI=F", "⚪ Platin": "PL=F", "🟠 Kupfer": "HG=F",
         "🛢️ Öl WTI": "CL=F", "🛢️ Öl Brent": "BZ=F", "🔥 Erdgas": "NG=F", "💵 CHF/USD": "CHFUSD=X",
         "💶 CHF/EUR": "CHFEUR=X", "💴 CHF/JPY": "CHFJPY=X", "₿ Bitcoin": "BTC-USD"}

@st.fragment(run_every=60)
def laufband():
    teile = ""
    for name, k in WERTE.items():
        try:
            kurs, p = kurz(k)
            n = 4 if "CHF" in name else 2
            teile += f"<span><b>{name}</b> {kurs:,.{n}f} <b class='{'auf' if p >= 0 else 'ab'}'>{p:+.2f} %</b></span>"
        except Exception:
            pass
    st.markdown(f"<div class='band'><div class='lauf'>{teile}{teile}</div></div>", unsafe_allow_html=True)
