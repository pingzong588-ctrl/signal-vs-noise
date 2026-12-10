#!/usr/bin/env python3
"""Honest out-of-sample check of the forecast method, on synthetic data.

Pretends it is 2026-11-09 (30 days before the last data date), runs the
same forecast_agent code using ONLY data up to that date, and compares the
day-30 predicted price with the actual close on 2026-12-09.

This is a check on synthetic data, not a claim about real markets.
Run:  python3 tools/backtest.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from src import common, research_agent, debate_agent, forecast_agent, watchdog_agent

CUTOFF = "2026-11-09"

market = common.load_market()
news = common.load_news()
past = market[market["date"] <= CUTOFF].copy()
actual = market[market["date"] == "2026-12-09"].set_index("ticker")["close"]

stats = common.last_prices(past)
research = research_agent.run(past, news[news["date"] <= CUTOFF])
flags = watchdog_agent.run(past, news[news["date"] <= CUTOFF])
debates = debate_agent.run(stats, research, flags)
fc = forecast_agent.run(past, stats, debates)
day30 = fc[fc["forecast_date"] == fc["forecast_date"].max()].set_index("ticker")

rows = []
for t in day30.index:
    pred = day30.loc[t, "predicted_price"]
    act = actual.get(t)
    if pd.isna(act):
        continue
    err = pred / act - 1
    rows.append((t, round(pred, 2), round(float(act), 2), round(err * 100, 2)))
df = pd.DataFrame(rows, columns=["ticker", "predicted", "actual", "err_pct"])
for band in (2, 5, 10):
    print(f"within ±{band}%: {(df.err_pct.abs() <= band).sum()}/{len(df)} "
          f"= {(df.err_pct.abs() <= band).mean():.0%}")
print(f"mean abs error: {df.err_pct.abs().mean():.2f}%   "
      f"median abs error: {df.err_pct.abs().median():.2f}%")
print(df.sort_values("err_pct").to_string(index=False))
