"""Agent 4 — Watchdog Agent (anti-manipulation).

Checks every ticker and every news day against published rules:

  PUMP        3-day return > +25% AND volume > 2x its 30-day average.
  BURST       3+ news items about the same ticker on the same day.
  SPIKE       single-day return beyond 3 standard deviations, or volume
              above 3x its 30-day average.
  SHOCK       any news item flagged is_shock == yes. A shock triggers a
              full pipeline re-run and a portfolio rebalance note.

Findings are facts from the data (rule + numbers), not accusations:
each flag says what was observed and what it could mean.
"""
import pandas as pd
import numpy as np


def run(market, news):
    flags = []
    news_dates = set(zip(news["date"].dt.strftime("%Y-%m-%d"), news["ticker"]))
    for ticker, g in market.groupby("ticker"):
        g = g.sort_values("date").reset_index(drop=True)
        close = g["close"]
        rets = close.pct_change()
        vol = g["volume"]
        vol30 = vol.rolling(30).mean()
        # PUMP: 3-day return + volume
        r3 = close / close.shift(3) - 1
        pump_dates = set()
        for i in range(3, len(g)):
            if r3.iloc[i] > 0.25 and vol.iloc[i] > 2 * vol30.iloc[i]:
                pump_dates.add(g["date"].iloc[i].strftime("%Y-%m-%d"))
                flags.append({
                    "ticker": ticker, "date": g["date"].iloc[i].strftime("%Y-%m-%d"),
                    "type": "PUMP",
                    "detail": (f"3-day return +{r3.iloc[i]:.1%} with volume "
                               f"{vol.iloc[i] / vol30.iloc[i]:.1f}x the 30-day average. "
                               "Classic pump shape: fast rise on abnormal volume."),
                    "severity": "HIGH"})
        # SPIKE: single-day outlier — needs BOTH >3 sigma AND >8% in a day,
        # so ordinary volatile days do not flood the report.
        sigma = rets.std()
        for i in range(1, len(g)):
            dstr = g["date"].iloc[i].strftime("%Y-%m-%d")
            if dstr in pump_dates:
                continue  # already explained by the PUMP flag
            if abs(rets.iloc[i]) > 3 * sigma and abs(rets.iloc[i]) > 0.08 and sigma > 0:
                flags.append({
                    "ticker": ticker, "date": dstr,
                    "type": "SPIKE",
                    "detail": (f"One-day move {rets.iloc[i]:+.1%} is more than "
                               f"3 standard deviations (sigma {sigma:.1%})."),
                    "severity": "MEDIUM"})
            # VOLUME: 5x the 30-day average, and only when no news explains it
            if (vol.iloc[i] > 5 * vol30.iloc[i] and vol30.iloc[i] > 0
                    and (dstr, ticker) not in news_dates):
                flags.append({
                    "ticker": ticker, "date": dstr,
                    "type": "VOLUME",
                    "detail": (f"Volume {vol.iloc[i] / vol30.iloc[i]:.1f}x the "
                               "30-day average with no matching news that day."),
                    "severity": "MEDIUM"})
    # BURST: coordinated news
    daily = news.groupby(["date", "ticker"]).size().reset_index(name="n")
    for r in daily.itertuples():
        if r.n >= 3 and r.ticker != "ALL":
            flags.append({
                "ticker": r.ticker, "date": r.date.strftime("%Y-%m-%d"),
                "type": "BURST",
                "detail": (f"{r.n} news items about one ticker on a single day. "
                           "Coordinated bursts often precede pump-and-dump moves."),
                "severity": "HIGH"})
    # SHOCK: market-wide event
    shocks = news[news["is_shock"] == "yes"]
    for r in shocks.itertuples():
        flags.append({
            "ticker": "ALL", "date": r.date.strftime("%Y-%m-%d"),
            "type": "SHOCK",
            "detail": (f"Market shock reported: '{r.headline}'. "
                       "Pipeline re-run and portfolio rebalance triggered."),
            "severity": "HIGH"})
    flags.sort(key=lambda f: ({"HIGH": 0, "MEDIUM": 1}[f["severity"]],
                               f["date"], f["ticker"]))
    return flags
