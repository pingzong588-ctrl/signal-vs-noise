"""Shared helpers: load the CSVs, basic price statistics.

Everything here reads from data/ so the real dataset can be dropped in
later under the same filenames and column names.
"""
import os
import pandas as pd
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "outputs")


def load_market():
    df = pd.read_csv(os.path.join(DATA, "market_data.csv"), parse_dates=["date"])
    return df.sort_values(["ticker", "date"])


def load_news():
    df = pd.read_csv(os.path.join(DATA, "news_feed.csv"), parse_dates=["date"])
    return df.sort_values("date")


def last_prices(market):
    """One row per ticker: last close, 30d/90d returns, volatility."""
    rows = []
    for ticker, g in market.groupby("ticker"):
        g = g.sort_values("date")
        close = g["close"]
        last = close.iloc[-1]
        r30 = close.iloc[-1] / close.iloc[-31] - 1 if len(close) > 31 else np.nan
        r90 = close.iloc[-1] / close.iloc[-91] - 1 if len(close) > 91 else np.nan
        rets = close.pct_change().dropna()
        vol20 = rets.iloc[-20:].std() * np.sqrt(252)  # annualised
        ma60 = close.iloc[-60:].mean()
        rows.append({
            "ticker": ticker,
            "company": g["company"].iloc[0],
            "industry": g["industry"].iloc[0],
            "last_close": round(float(last), 2),
            "last_date": g["date"].iloc[-1],
            "return_30d": round(float(r30), 4),
            "return_90d": round(float(r90), 4),
            "vol_annual": round(float(vol20), 4),
            "ma60": round(float(ma60), 2),
        })
    return pd.DataFrame(rows)
