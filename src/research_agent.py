"""Agent 1 — Research Agent.

Reads every news item, links it to its company, and scores the evidence.
Output: one evidence note per company, with a citation for every claim.

Sentiment scoring (transparent, no black box):
  positive = +1, neutral = 0, negative = -1.
  Recent items (last 90 days) count double — fresh news matters more.
"""
import pandas as pd


def run(market, news):
    notes = []
    for ticker, g in market.groupby("ticker"):
        company = g["company"].iloc[0]
        items = news[news["ticker"] == ticker].copy()
        if len(items) == 0:
            notes.append({"ticker": ticker, "company": company,
                          "n_items": 0, "sentiment_score": 0.0,
                          "verdict": "NO COVERAGE",
                          "evidence": [], "recent_items": 0})
            continue
        last_date = market["date"].max()
        items["weight"] = items["date"].apply(
            lambda d: 2.0 if (last_date - d).days <= 90 else 1.0)
        items["s"] = items["sentiment"].map(
            {"positive": 1, "neutral": 0, "negative": -1})
        score = float((items["s"] * items["weight"]).sum()
                      / items["weight"].sum())
        recent = items[items["weight"] == 2.0]
        verdict = ("POSITIVE" if score >= 0.34 else
                   "NEGATIVE" if score <= -0.34 else "MIXED")
        evidence = [{
            "news_id": r.news_id, "date": r.date.strftime("%Y-%m-%d"),
            "headline": r.headline, "source": r.source, "url": r.url,
            "sentiment": r.sentiment,
        } for r in items.itertuples()]
        notes.append({"ticker": ticker, "company": company,
                      "n_items": len(items), "sentiment_score": round(score, 2),
                      "verdict": verdict, "evidence": evidence,
                      "recent_items": len(recent)})
    return notes
