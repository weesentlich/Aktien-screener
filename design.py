import streamlit as st
import yfinance as yf

ROHSTOFFE = {"Gold": "GC=F", "Silber": "SI=F", "Platin": "PL=F", "Kupfer": "HG=F",
             "Öl WTI": "CL=F", "Öl Brent": "BZ=F", "Erdgas": "NG=F",
             "USD/CHF": "CHF=X", "EUR/CHF": "EURCHF=X", "Bitcoin": "BTC-USD"}

@st.cache_data(ttl=60, show_spinner=False)
def kurz(k):
    c = yf.Ticker(k).history(period="5d")["Close"].dropna()
    return c.iloc[-1], (c.iloc[-1] / c.iloc[-2] - 1) * 100

@st.fragment(run_every=60)
def laufband():
    teile = []
    for name, k in ROHSTOFFE.items():
        try:
            kurs, p = kurz(k)
            farbe = "#127a46" if p >= 0 else "#c0392b"
            teile.append(f"<span><b>{name}</b> {kurs:,.2f} <em style='color:{farbe}'>{p:+.2f} %</em></span>")
        except Exception:
            pass
    inhalt = "".join(teile)
    st.markdown(f"<div class='band'><div class='lauf'>{inhalt}{inhalt}</div></div>", unsafe_allow_html=True)

def zeige():
    st.set_page_config(page_title="Aktien-Screener", page_icon="📈", layout="wide")
    st.markdown("""<style>
.stApp {background: linear-gradient(150deg, #cdc3f7, #ece9fd 45%, #d9d0fa); color: #222244;}
header[data-testid="stHeader"] {background: transparent;}
section[data-testid="stSidebar"] {background: rgba(255,255,255,0.65);}
.block-container {padding: 3.5rem clamp(0.6rem, 3vw, 3rem) 2rem;}
h1 {font-size: clamp(1.6rem, 4vw, 2.6rem) !important;}
h1, h2, h3, label, p {color: #222244 !important;}
[class*="st-key-karte"] {background: rgba(255,255,255,0.85); border-radius: 18px;
  padding: clamp(10px, 2vw, 20px); box-shadow: 0 8px 24px rgba(90,70,180,0.12);}
div[data-baseweb="select"] > div, textarea {background: #ffffff !important; color: #222244 !important;}
.stButton button {background: #6c55e0; border: none; border-radius: 12px; width: 100%;}
.stButton button p {color: #ffffff !important; font-weight: 600;}
.band {overflow: hidden; background: #ffffff; border-radius: 12px; padding: 10px 0; white-space: nowrap;}
.lauf {display: inline-block; animation: lauf 40s linear infinite;}
.lauf:hover {animation-play-state: paused;}
.lauf span {margin: 0 22px;} .lauf em {font-style: normal;}
@keyframes lauf {from {transform: translateX(0);} to {transform: translateX(-50%);}}
.raster {display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px;}
.kachel {background: #ffffff; border-radius: 14px; padding: 14px; font-size: 1.3rem;}
</style>""", unsafe_allow_html=True)
    laufband()
          st.markdown("<style>[data-testid='stSidebarNav'] {display: none;}</style>", unsafe_allow_html=True)
    st.sidebar.page_link("app.py", label="Aktienfinder", icon="🔍")
    st.sidebar.page_link("pages/1_Markt.py", label="Börsenbarometer", icon="🌍")
