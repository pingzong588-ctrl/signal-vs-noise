"""Agent 2 — Debate Agent.

For each company a bull case and a bear case argue from the SAME evidence
(the research notes + recent price action). The verdict is decided by a
published scoring rule, not by vibes:

  bull points: positive sentiment, strong 90-day return, price above 60-day MA
  bear points: negative sentiment, weak/negative 90-day return, high volatility
  watchdog flags count against the bull case (see watchdog_agent).

  score >= +2  -> SIGNAL (bull wins, evidence is real)
  score <= -2  -> NOISE (bear wins, the story does not hold up)
  otherwise    -> MIXED
"""
import pandas as pd


def run(stats, research_notes, watchdog_flags):
    # Only HIGH-severity flags (pump, burst, shock) count against the bull
    # case. A single volatile day (MEDIUM) is noise, not manipulation.
    flagged = {f["ticker"] for f in watchdog_flags if f["severity"] == "HIGH"}
    notes = {n["ticker"]: n for n in research_notes}
    out = []
    for _, s in stats.iterrows():
        t = s["ticker"]
        n = notes.get(t, {})
        sent = n.get("sentiment_score", 0.0)
        bull, bear = [], []
        score = 0

        if sent >= 0.34:
            bull.append(f"News sentiment is positive ({sent:+.2f} on -1..+1).")
            score += 1
        elif sent <= -0.34:
            bear.append(f"News sentiment is negative ({sent:+.2f} on -1..+1).")
            score -= 1
        else:
            bull.append("News sentiment is mixed; no clear narrative.")
            bear.append("News sentiment is mixed; no clear narrative.")

        if s["return_90d"] > 0.10:
            bull.append(f"Price up {s['return_90d']:.1%} over the last 90 days.")
            score += 1
        elif s["return_90d"] < -0.05:
            bear.append(f"Price down {s['return_90d']:.1%} over the last 90 days.")
            score -= 1

        if s["last_close"] > s["ma60"]:
            bull.append("Price is above its 60-day average (uptrend).")
            score += 1
        else:
            bear.append("Price is below its 60-day average (downtrend).")
            score -= 1

        if s["vol_annual"] > 0.55:
            bear.append(f"Very high volatility ({s['vol_annual']:.0%} annualised).")
            score -= 1

        if t in flagged:
            bear.append("Watchdog flagged this ticker (see watchdog report).")
            score -= 1

        verdict = ("SIGNAL" if score >= 2 else
                   "NOISE" if score <= -2 else "MIXED")
        out.append({"ticker": t, "company": s["company"],
                    "industry": s["industry"], "score": score,
                    "verdict": verdict, "bull": bull, "bear": bear})
    return out
