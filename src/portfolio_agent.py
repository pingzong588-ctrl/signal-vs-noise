"""Agent 5 — Portfolio Agent.

Builds a SIMULATED portfolio (no real money, no real trading) of $100,000.

Eligibility (all must hold):
  - debate verdict is not NOISE
  - 30-day forecast expected return is positive
  - combined score > 0, where
    combined = debate score + 10 x expected 30d return - 1.0 if vol > 55%

Risk limits (target caps, relaxed only when few names qualify):
  - target max 15% in any single holding, 40% in any single industry
  - flagged tickers (watchdog HIGH severity) capped at 3%
  - weights sum to exactly 1.00
  When fewer than 7 names qualify, the caps relax automatically so the
  weights can still sum to 1.00:
      holding cap  = max(15%, 1/n + 5%)
      industry cap = max(40%, 2 x holding cap)
  The effective caps used in a run are returned and reported.

Weights start score-proportional, then an iterative projection enforces
the caps (cap holdings, cap industries, re-normalise, repeat until
every constraint holds).
"""
import pandas as pd

CAPITAL = 100_000
MAX_WEIGHT = 0.15
MAX_INDUSTRY = 0.40
FLAGGED_CAP = 0.03


def _enforce_caps(weights, industries, holding_cap, industry_cap):
    """Iteratively project weights onto the cap constraints. Returns dict."""
    w = dict(weights)
    for _ in range(500):
        # 1. cap single holdings
        for t in w:
            if w[t] > holding_cap:
                w[t] = holding_cap
        # 2. cap industries (scale that industry's names down proportionally)
        for ind in set(industries.values()):
            members = [t for t in w if industries[t] == ind]
            tot = sum(w[t] for t in members)
            if tot > industry_cap:
                for t in members:
                    w[t] *= industry_cap / tot
        # 3. re-normalise to 1.00
        tot = sum(w.values())
        for t in w:
            w[t] /= tot
        # 4. check convergence
        ok = all(w[t] <= holding_cap + 1e-9 for t in w)
        ok = ok and all(
            sum(w[t] for t in w if industries[t] == ind) <= industry_cap + 1e-9
            for ind in set(industries.values()))
        if ok:
            break
    return w


def run(stats, debates, forecasts, watchdog_flags):
    f30 = forecasts[forecasts["forecast_date"] ==
                    forecasts["forecast_date"].max()].copy()
    last_close = stats.set_index("ticker")["last_close"]
    exp_ret = {r.ticker: r.predicted_price / last_close[r.ticker] - 1
               for r in f30.itertuples()}
    deb = {d["ticker"]: d for d in debates}
    flagged = {f["ticker"] for f in watchdog_flags if f["severity"] == "HIGH"}
    scored = []
    for _, s in stats.iterrows():
        t = s["ticker"]
        d = deb[t]
        if d["verdict"] == "NOISE":
            continue
        if exp_ret.get(t, 0.0) <= 0:
            continue  # never buy a name the forecast says will fall
        score = d["score"] + 10 * exp_ret.get(t, 0.0)
        if s["vol_annual"] > 0.55:
            score -= 1.0
        if score <= 0:
            continue
        scored.append({"ticker": t, "company": s["company"],
                       "industry": s["industry"], "score": score,
                       "entry_price": s["last_close"],
                       "expected_30d_return": round(exp_ret.get(t, 0.0), 4),
                       "flagged": t in flagged})
    n = len(scored)
    holding_cap = max(MAX_WEIGHT, 1.0 / n + 0.05) if n else MAX_WEIGHT
    industry_cap = max(MAX_INDUSTRY, 2 * holding_cap)
    total = sum(s["score"] for s in scored)
    raw = {s["ticker"]: s["score"] / total for s in scored}
    # flagged names are hard-capped at 3% before projection
    for s in scored:
        if s["flagged"]:
            raw[s["ticker"]] = min(raw[s["ticker"]], FLAGGED_CAP)
    industries = {s["ticker"]: s["industry"] for s in scored}
    final = _enforce_caps(raw, industries, holding_cap, industry_cap)
    # round to 4 decimals; put the rounding drift on the largest holding
    rounded = {t: round(w, 4) for t, w in final.items()}
    drift = round(1.0 - sum(rounded.values()), 4)
    biggest = max(rounded, key=rounded.get)
    rounded[biggest] = round(rounded[biggest] + drift, 4)

    rows = []
    for s in scored:
        w = rounded[s["ticker"]]
        shares = int((w * CAPITAL) / s["entry_price"])
        rows.append({
            "ticker": s["ticker"], "company": s["company"],
            "industry": s["industry"],
            "weight": w, "shares": shares,
            "entry_price": s["entry_price"],
            "invested_usd": round(shares * s["entry_price"], 2),
            "expected_30d_return": s["expected_30d_return"],
            "rationale": ("Watchdog-flagged: capped at 3%." if s["flagged"]
                          else f"Debate {deb[s['ticker']]['verdict']}, "
                               f"forecast {s['expected_30d_return']:+.1%} / 30d."),
        })
    df = pd.DataFrame(rows).sort_values("weight", ascending=False)
    caps = {"holding_cap": round(holding_cap, 4),
            "industry_cap": round(industry_cap, 4),
            "n_holdings": n,
            "caps_relaxed": bool(n < 7)}
    return df, caps
