"""Signal vs Noise — full pipeline runner.

Runs the five agents in order and writes everything to outputs/:
  outputs/forecasts.csv        30-day forecasts, 20 companies x 30 days
  outputs/portfolio.csv        simulated portfolio (weights sum to 1.00)
  outputs/feed.md              public feed with citations
  outputs/watchdog_report.md   flagged items and risk notes
  outputs/run_summary.json     run metadata (dates, counts, shock status)

Usage:
    python -m src.main            (from the project root)
    python src/main.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd  # noqa: E402
from src import common  # noqa: E402
from src import research_agent, debate_agent, forecast_agent  # noqa: E402
from src import watchdog_agent, portfolio_agent  # noqa: E402


def build_feed(research, debates, news):
    lines = ["# Signal vs Noise — Public Feed",
             "",
             "Every entry cites its source news item. "
             "Data is synthetic stand-in data (see README.md).",
             ""]
    deb = {d["ticker"]: d for d in debates}
    for n in sorted(research, key=lambda x: -x["sentiment_score"]):
        d = deb[n["ticker"]]
        lines.append(f"## {n['company']} ({n['ticker']}) — **{d['verdict']}**")
        lines.append("")
        lines.append(f"Debate score {d['score']:+d}. "
                     f"News sentiment {n['sentiment_score']:+.2f} "
                     f"across {n['n_items']} items "
                     f"({n['recent_items']} in the last 90 days).")
        lines.append("")
        lines.append("**Bull case:**")
        for b in d["bull"]:
            lines.append(f"- {b}")
        lines.append("**Bear case:**")
        for b in d["bear"]:
            lines.append(f"- {b}")
        lines.append("")
        lines.append("**Evidence (cited):**")
        for e in n["evidence"][-5:]:
            lines.append(f"- {e['date']} — “{e['headline']}” — "
                         f"{e['source']} [{e['news_id']}] ({e['url']})")
        lines.append("")
    return "\n".join(lines)


def build_watchdog_report(flags, news, caps):
    lines = ["# Watchdog Report — Manipulation & Risk Flags", "",
             "Rules are published in `src/watchdog_agent.py`. "
             "A flag is an observation from the data, not an accusation.",
             ""]
    if not flags:
        lines.append("No flags. Nothing in the data tripped any rule.")
    sev = {"HIGH": 0, "MEDIUM": 0}
    for f in flags:
        sev[f["severity"]] = sev.get(f["severity"], 0) + 1
    lines.append(f"**Total flags: {len(flags)}** "
                 f"({sev.get('HIGH', 0)} HIGH, {sev.get('MEDIUM', 0)} MEDIUM)")
    lines.append("")
    for f in flags:
        lines.append(f"### [{f['severity']}] {f['type']} — "
                     f"{f['ticker']} — {f['date']}")
        lines.append("")
        lines.append(f["detail"])
        lines.append("")
    shocks = news[news["is_shock"] == "yes"]
    if len(shocks):
        lines.append("## Market Shock handling")
        lines.append("")
        lines.append("A shock item was present in the feed, so this run "
                     "re-ran the full pipeline and rebalanced the simulated "
                     "portfolio. Shock item(s):")
        for r in shocks.itertuples():
            lines.append(f"- {r.date.strftime('%Y-%m-%d')} — “{r.headline}” "
                         f"[{r.news_id}] ({r.source})")
        lines.append("")
    lines.append("## Risk notes")
    lines.append("")
    lines.append("- Flagged tickers are capped at 3% weight in the portfolio.")
    lines.append("- NOISE-verdict tickers get 0% weight.")
    lines.append(f"- Effective caps this run: max {caps['holding_cap']:.0%} per "
                 f"holding, max {caps['industry_cap']:.0%} per industry "
                 f"({caps['n_holdings']} holdings qualified; "
                 f"caps {'were relaxed from the 15%/40% targets' if caps['caps_relaxed'] else 'are at the 15%/40% targets'} "
                 "so weights sum to 1.00 — see src/portfolio_agent.py).")
    lines.append("- All trading is simulated. No real orders are placed.")
    return "\n".join(lines)


def main():
    os.makedirs(common.OUT, exist_ok=True)
    market = common.load_market()
    news = common.load_news()
    stats = common.last_prices(market)

    print("Agent 1/5 research ...", flush=True)
    research = research_agent.run(market, news)
    print("Agent 2/5 watchdog ...", flush=True)
    flags = watchdog_agent.run(market, news)
    print("Agent 3/5 debate ...", flush=True)
    debates = debate_agent.run(stats, research, flags)
    print("Agent 4/5 forecast ...", flush=True)
    forecasts = forecast_agent.run(market, stats, debates)
    print("Agent 5/5 portfolio ...", flush=True)
    portfolio, caps = portfolio_agent.run(stats, debates, forecasts, flags)

    forecasts.to_csv(os.path.join(common.OUT, "forecasts.csv"), index=False)
    portfolio.to_csv(os.path.join(common.OUT, "portfolio.csv"), index=False)
    with open(os.path.join(common.OUT, "feed.md"), "w") as f:
        f.write(build_feed(research, debates, news))
    with open(os.path.join(common.OUT, "watchdog_report.md"), "w") as f:
        f.write(build_watchdog_report(flags, news, caps))

    summary = {
        "last_data_date": market["date"].max().strftime("%Y-%m-%d"),
        "forecast_window": [forecasts["forecast_date"].min(),
                            forecasts["forecast_date"].max()],
        "companies": int(stats.shape[0]),
        "news_items": int(len(news)),
        "forecast_rows": int(len(forecasts)),
        "portfolio_holdings": int(len(portfolio)),
        "portfolio_weight_sum": round(float(portfolio["weight"].sum()), 4),
        "watchdog_flags": len(flags),
        "shock_detected": bool((news["is_shock"] == "yes").any()),
        "portfolio_caps": caps,
        "verdicts": pd.Series([d["verdict"] for d in debates]).value_counts().to_dict(),
    }
    with open(os.path.join(common.OUT, "run_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
    print("Done. Outputs in outputs/.")


if __name__ == "__main__":
    main()
