import streamlit as st
import yfinance as yf

WERTE = {"🇨🇭 SMI": "^SSMI", "🇩🇪 DAX": "^GDAXI", "🇪🇺 Euro Stoxx 50": "^STOXX50E", "🇬🇧 FTSE 100": "^FTSE",
         "🇺🇸 S&P 500": "^GSPC", "🇺🇸 Nasdaq": "^IXIC", "🇺🇸 Dow Jones": "^DJI", "🇯🇵 Nikkei": "^N225",
         "₿ Bitcoin USD": "BTC-USD", "🥇 Gold": "GC=F", "🥈 Silber": "SI=F", "⚪ Platin": "PL=F",
         "🟠 Kupfer": "HG=F", "🛢️ Öl WTI": "CL=F", "🛢️ Öl Brent": "BZ=F", "🔥 Erdgas": "NG=F",
         "💵 CHF/USD": "CHFUSD=X", "💶 CHF/EUR": "CHFEUR=X", "💴 CHF/JPY": "CHFJPY=X"}

@st.cache_data(ttl=120, show_spinner=False)
def holen():
    try:
        d = yf.download(list(WERTE.values()), period="1mo", progress=False)["Close"]
    except Exception:
        return {}
    werte = {}
    for k in d.columns:
        c = d[k].dropna()
        if len(c) >= 2:
            werte[k] = (c.iloc[-1], (c.iloc[-1] / c.iloc[-2] - 1) * 100)
    return werte

@st.fragment(run_every=60)
def laufband():
    werte, teile = holen(), ""
    for name, k in WERTE.items():
        if k in werte:
            kurs, p = werte[k]
            n = 4 if "CHF" in name else 2
            teile += f"<span><b>{name}</b> {kurs:,.{n}f} <b class='{'auf' if p >= 0 else 'ab'}'>{p:+.2f} %</b></span>"
        else:
            teile += f"<span><b>{name}</b> keine Daten</span>"
    st.markdown(f"<div class='band'><div class='lauf' style='animation-duration:100s'>{teile}{teile}</div></div>",
                unsafe_allow_html=True)
