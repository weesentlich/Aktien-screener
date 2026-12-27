import pandas as pd
import streamlit as st
import yfinance as yf

@st.cache_data(ttl=60, show_spinner=False)
def kurz(k):
    c = yf.Ticker(k).history(period="5d")["Close"].dropna()
    return c.iloc[-1], (c.iloc[-1] / c.iloc[-2] - 1) * 100

@st.cache_data(ttl=300, show_spinner=False)
def kurse(k, periode="1y", intervall="1d", monate=0):
    h = yf.Ticker(k).history(period=periode, interval=intervall).dropna(subset=["Close"])
    h["S50"], h["S200"] = h["Close"].rolling(50).mean(), h["Close"].rolling(200).mean()
    d = h["Close"].diff()
    auf, ab = d.clip(lower=0).rolling(14).mean(), -d.clip(upper=0).rolling(14).mean()
    h["RSI"] = 100 * auf / (auf + ab)
    if monate and not h.empty:
        h = h[h.index >= h.index[-1] - pd.DateOffset(months=monate)]
    return h
