import streamlit as st
import yfinance as yf

# Yahoo-Branche: (deutscher Name, US-Branchenfonds als Massstab)
SEKTOREN = {"Technology": ("Technologie", "XLK"), "Healthcare": ("Gesundheit", "XLV"),
            "Financial Services": ("Finanzen", "XLF"), "Consumer Cyclical": ("Zyklischer Konsum", "XLY"),
            "Consumer Defensive": ("Basiskonsum", "XLP"), "Energy": ("Energie", "XLE"),
            "Industrials": ("Industrie", "XLI"), "Basic Materials": ("Grundstoffe", "XLB"),
            "Utilities": ("Versorger", "XLU"), "Real Estate": ("Immobilien", "XLRE"),
            "Communication Services": ("Kommunikation", "XLC")}

@st.cache_data(ttl=86400, show_spinner=False)
def angaben(k):
    i = yf.Ticker(k).info
    if not i.get("sector") and not i.get("longBusinessSummary"):
        raise ValueError("keine Angaben")
    return {x: i.get(x) for x in ("sector", "industry", "country", "fullTimeEmployees", "longBusinessSummary")}

@st.cache_data(ttl=3600, show_spinner=False)
def trend():
    d = yf.download([e for _, e in SEKTOREN.values()], period="6mo", progress=False)["Close"]
    werte = {}
    for name, etf in SEKTOREN.values():
        c = d[etf].dropna()
        if len(c) > 1:
            werte[name] = (c.iloc[-1] / c.iloc[0] - 1) * 100
    if not werte:
        raise ValueError("keine Kurse")
    return werte

def balken(name, wert, groesste, eigene):
    farbe = "#1faa59" if wert >= 0 else "#d85a30"
    marke = " ◀ diese" if name == eigene else ""
    return (f"<div style='display:grid;grid-template-columns:170px 1fr 60px;gap:10px;align-items:center;margin:7px 0'>"
            f"<span>{name}<b>{marke}</b></span><div style='background:#e8ecf7;height:9px;border-radius:5px'>"
            f"<div style='width:{abs(wert) / groesste:.0%};background:{farbe};height:9px;border-radius:5px'></div></div>"
            f"<span style='text-align:right'>{wert:+.0f} %</span></div>")

def portraet(k):
    try:
        i = angaben(k)
    except Exception:
        i = {}
    eigene = SEKTOREN.get(i.get("sector"), (None, None))[0]
    links, rechts = st.columns(2)
    with links.container(border=True, key="box_firma", height="stretch"):
        st.markdown("**🏢 Über die Firma**")
        if not i:
            st.write("Zurzeit keine Firmenangaben verfügbar.")
        else:
            leute = i.get("fullTimeEmployees")
            chips = [eigene, i.get("industry"), i.get("country"), f"{leute:,} Mitarbeitende" if leute else None]
            st.markdown(" ".join(f":blue-badge[{c}]" for c in chips if c))
            text = i.get("longBusinessSummary") or ""
            if text:
                st.write(text[:350].rsplit(" ", 1)[0] + " …" if len(text) > 350 else text)
                if len(text) > 350:
                    with st.expander("Ganze Beschreibung"):
                        st.write(text)
                st.caption("Beschreibung von Yahoo Finance, auf Englisch")
    with rechts.container(border=True, key="box_branche", height="stretch"):
        st.markdown("**🌡️ Branchen in den letzten 6 Monaten**")
        try:
            werte = sorted(trend().items(), key=lambda x: x[1], reverse=True)
        except Exception:
            st.write("Zurzeit keine Branchendaten verfügbar.")
            return
        groesste = max(abs(w) for _, w in werte) or 1
        st.caption("Stärkste")
        st.markdown("".join(balken(n, w, groesste, eigene) for n, w in werte[:3]), unsafe_allow_html=True)
        st.caption("Schwächste")
        st.markdown("".join(balken(n, w, groesste, eigene) for n, w in werte[-3:]), unsafe_allow_html=True)
        if eigene in dict(werte[3:-3]):
            st.caption("Diese Firma")
            st.markdown(balken(eigene, dict(werte)[eigene], groesste, eigene), unsafe_allow_html=True)
        st.caption("US-Branchenfonds als Massstab. Rückblick, keine Prognose.")
