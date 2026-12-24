import streamlit as st
import yfinance as yf

ROHSTOFFE = {"Gold": "GC=F", "Silber": "SI=F", "Platin": "PL=F", "Kupfer": "HG=F",
             "Öl WTI": "CL=F", "Öl Brent": "BZ=F", "Erdgas": "NG=F",
             "CHF/USD": "CHFUSD=X", "CHF/EUR": "CHFEUR=X", "CHF/JPY": "CHFJPY=X", "Bitcoin": "BTC-USD"}
SYMBOL = {"Gold": "🥇", "Silber": "🥈", "Platin": "⚪", "Kupfer": "🟠", "Öl WTI": "🛢️", "Öl Brent": "🛢️",
          "Erdgas": "🔥", "CHF/USD": "💵", "CHF/EUR": "💶", "CHF/JPY": "💴", "Bitcoin": "₿"}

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
            stellen = 4 if name.startswith("CHF") else 2
            klasse, pfeil = ("auf", "▲") if p >= 0 else ("ab", "▼")
            teile.append(f"<span>{SYMBOL[name]} <b>{name}</b> {kurs:,.{stellen}f} <em class='{klasse}'>{pfeil} {p:+.2f} %</em></span>")
        except Exception:
            pass
    inhalt = "".join(teile)
    st.markdown(f"<div class='band'><div class='lauf'>{inhalt}{inhalt}</div></div>", unsafe_allow_html=True)

STIL = """<style>
.stApp {background: #f1f4fc; color: #14213d;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding: 3.5rem clamp(0.6rem, 2vw, 2rem) 2rem;}
h1 {font-size: clamp(1.5rem, 3vw, 2.2rem) !important;}
h1, h2, h3, label, p {color: #14213d !important;}
section[data-testid="stSidebar"] {background: linear-gradient(180deg, #0f1f45, #132a5e);}
section[data-testid="stSidebar"] :is(h2, h3, label, p, span) {color: #ffffff !important;}
section[data-testid="stSidebar"] :is(button, [data-baseweb="select"], [data-testid="stExpander"]) :is(p, span, label) {color: #14213d !important;}
section[data-testid="stSidebar"] button[kind="primary"] p {color: #ffffff !important;}
section[data-testid="stSidebar"] button[kind="primary"] {background: #1f5eea; border: none;}
[data-testid="stSidebarNav"] a[aria-current="page"] {background: #1f5eea;}
[class*="st-key-karte"] {background: #ffffff; border-radius: 14px; padding: 16px;
  box-shadow: 0 4px 14px rgba(20,33,61,0.07);}
.st-key-karte_detail {background: transparent; box-shadow: none; padding: 0;}
.band {overflow: hidden; background: #0f1f45; border-radius: 12px; padding: 9px 0; white-space: nowrap;}
.lauf {display: inline-block; animation: lauf 45s linear infinite;}
.lauf:hover {animation-play-state: paused;}
.lauf span {display: inline-block; background: #1b2f63; color: #ffffff; border-radius: 9px; padding: 5px 12px; margin: 0 5px;}
.lauf em {font-style: normal;} .lauf .auf {color: #4ade80;} .lauf .ab {color: #ff7b7b;}
@keyframes lauf {from {transform: translateX(0);} to {transform: translateX(-50%);}}
.raster {display: grid; grid-template-columns: repeat(auto-fit, minmax(125px, 1fr)); gap: 10px;}
.kachel {background: #ffffff; border-radius: 12px; padding: 12px; font-size: 1.15rem;
  box-shadow: 0 4px 14px rgba(20,33,61,0.07);}
.kachel small {color: #5b6785;} .kachel i {display: block; font-style: normal; font-size: 0.8rem;}
.signal {border-radius: 12px; padding: 12px 16px; font-weight: 600;}
.gruen {background: #e3f6e8; color: #127a46;} .gelb {background: #fff3d6; color: #8a5a00;}
.grau {background: #e8ebf5; color: #3d4866;}
.ring {width: 110px; height: 110px; border-radius: 50%; display: grid; place-items: center; margin: 4px auto 10px;}
.ring div {width: 84px; height: 84px; border-radius: 50%; background: #ffffff; display: grid;
  place-items: center; font-size: 1.5rem; font-weight: 700; color: #14213d;}
.fazit {background: #0f1f45; color: #ffffff; border-radius: 14px; padding: 18px;}
</style>"""

def zeige():
    st.set_page_config(page_title="Aktienfinder", page_icon="📈", layout="wide")
    st.markdown(STIL, unsafe_allow_html=True)
    laufband()
