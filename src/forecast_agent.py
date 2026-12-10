"""Agent 3 — Forecast Agent.

Transparent, reproducible 30-day price forecast. No hidden model.

Method ("trend + mean-reversion", written in the output for every row):
  daily drift  = 0.5 * (capped 90-day trend) + 0.5 * (pull toward 60-day MA)
  - the 90-day trend is capped at +/-0.4% per day so one hot quarter
    cannot produce an absurd forecast.
  - the mean-reversion pull is (MA60 - price) / price / 30, also capped.
  The 30-day path is the deterministic expected path (no random draws),
  so re-running gives the exact same numbers.

  95% confidence band: last_close * exp(+/- 1.96 * daily_vol * sqrt(day)),
  using the last 60 days of daily volatility.

  Confidence label: HIGH if annualised vol < 35% and the debate verdict
  agrees with the forecast direction; MEDIUM if vol < 55%; else LOW.
"""
import numpy as np
import pandas as pd
from datetime import timedelta


def _daily_drift(row):
    trend = row["return_90d"] / 90.0
    trend = max(min(trend, 0.004), -0.004)          # cap +/-0.4% / day
    gap = (row["ma60"] - row["last_close"]) / row["last_close"] / 30.0
    gap = max(min(gap, 0.004), -0.004)
    return 0.5 * trend + 0.5 * gap


def run(market, stats, debates):
    verdict = {d["ticker"]: d["verdict"] for d in debates}
    last_date = market["date"].max()
    rows = []
    for _, s in stats.iterrows():
        g = market[market["ticker"] == s["ticker"]].sort_values("date")
        daily_vol = g["close"].pct_change().dropna().iloc[-60:].std()
        if pd.isna(daily_vol) or daily_vol == 0:
            daily_vol = 0.02
        drift = _daily_drift(s)
        price = s["last_close"]
        for day in range(1, 31):
            price = price * float(np.exp(drift))
            half = 1.96 * daily_vol * np.sqrt(day)
            lo = price * float(np.exp(-half))
            hi = price * float(np.exp(half))
            direction_agrees = (
                (verdict.get(s["ticker"]) == "SIGNAL" and drift > 0) or
                (verdict.get(s["ticker"]) == "NOISE" and drift < 0) or
                verdict.get(s["ticker"]) == "MIXED")
            if s["vol_annual"] < 0.35 and direction_agrees:
                conf = "HIGH"
            elif s["vol_annual"] < 0.55:
                conf = "MEDIUM"
            else:
                conf = "LOW"
            rows.append({
                "ticker": s["ticker"], "company": s["company"],
                "forecast_date": (last_date + timedelta(days=day)).strftime("%Y-%m-%d"),
                "predicted_price": round(price, 2),
                "lower_bound": round(lo, 2),
                "upper_bound": round(hi, 2),
                "method": "trend+mean-reversion (60d MA), 95% vol band",
                "confidence": conf,
            })
    return pd.DataFrame(rows)
