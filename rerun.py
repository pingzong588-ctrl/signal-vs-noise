#!/usr/bin/env python3
"""Judge tool: add a news item to the feed and re-run the whole analysis.

This is the live-demo hook for the PromptWaves hackathon. A judge pastes a
headline, the pipeline re-runs end to end, and the feed, forecasts,
portfolio and watchdog report all update.

Usage:
    python rerun.py --news "Nova Semiconductors wins a major chip contract" --ticker NVSC
    python rerun.py --news "Central bank surprises with emergency rate hike" --shock
    python rerun.py --news "LedgerLink insiders are dumping shares, filings show" --ticker LDGL --sentiment negative

Options:
    --news TEXT        headline (required)
    --ticker CODE      ticker the news is about (default: ALL)
    --sentiment        positive | neutral | negative (default: neutral)
    --source           source label (default: Judge-Added)
    --shock            mark this as a Market Shock -> triggers a full
                       re-run + portfolio rebalance note
    --no-rerun         only append the news, do not re-run the pipeline

The news is appended to data/news_feed.csv with the next news_id, then
`python -m src.main` runs the full pipeline.
"""
import argparse
import csv
import os
import subprocess
import sys
from datetime import date

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS_CSV = os.path.join(BASE, "data", "news_feed.csv")


def next_id():
    with open(NEWS_CSV, newline="") as f:
        rows = list(csv.DictReader(f))
    ids = [int(r["news_id"][1:]) for r in rows if r["news_id"][1:].isdigit()]
    return f"N{max(ids) + 1:04d}"


def main():
    p = argparse.ArgumentParser(description="Add news and re-run the analysis.")
    p.add_argument("--news", required=True, help="Headline text")
    p.add_argument("--ticker", default="ALL", help="Ticker, e.g. NVSC (default ALL)")
    p.add_argument("--sentiment", default="neutral",
                   choices=["positive", "neutral", "negative"])
    p.add_argument("--source", default="Judge-Added")
    p.add_argument("--shock", action="store_true",
                   help="Flag as a Market Shock (forces full re-run + rebalance)")
    p.add_argument("--no-rerun", action="store_true")
    args = p.parse_args()

    nid = next_id()
    today = date.today().isoformat()
    with open(NEWS_CSV, "a", newline="") as f:
        w = csv.writer(f)
        w.writerow([nid, today, args.ticker.upper(), args.ticker.upper(),
                    args.news, args.source,
                    f"https://synthetic.example/news/{nid[1:]}",
                    args.sentiment, "yes" if args.shock else "no"])
    print(f"Added {nid} ({today}, {args.ticker.upper()}, {args.sentiment}"
          f"{', SHOCK' if args.shock else ''}): {args.news}")

    if args.shock:
        print("!!! MARKET SHOCK DETECTED — full re-run + portfolio rebalance triggered.")
    if args.no_rerun:
        print("Skipping re-run (--no-rerun).")
        return
    print("Re-running the full pipeline ...")
    r = subprocess.run([sys.executable, "-m", "src.main"], cwd=BASE)
    if r.returncode == 0:
        print("Re-run complete. See outputs/feed.md, outputs/forecasts.csv, "
              "outputs/portfolio.csv, outputs/watchdog_report.md")
    else:
        print("Re-run FAILED — see the error above.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
