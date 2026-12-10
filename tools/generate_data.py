#!/usr/bin/env python3
"""
Generate SYNTHETIC stand-in data for the PromptWaves 2026 hackathon.

This data is 100% fictional. Company names, tickers, prices and news are
invented by a random-number generator so the pipeline can be demonstrated
while the official "Time Machine Market Dataset" is unavailable.

Schema matches the described official dataset so the real files can be
dropped in later under the same filenames and column names.

  data/market_data.csv  -> date, ticker, company, industry, open, high, low,
                           close, volume
  data/news_feed.csv    -> news_id, date, ticker, company, headline, source,
                           url, sentiment, is_shock
"""

import csv
import random
from datetime import date, timedelta

random.seed(20261210)  # fixed seed -> reproducible synthetic data

COMPANIES = [
    # ticker, company, industry, start_price, annual_drift, annual_vol
    ("NVSC", "Nova Semiconductors", "Semiconductors", 142.0, 0.22, 0.38),
    ("QCLB", "QuantumChip Labs", "Semiconductors", 86.0, 0.31, 0.52),
    ("CHPF", "ChipFoundry Co", "Semiconductors", 54.0, 0.12, 0.30),
    ("CLHV", "CloudHaven Inc", "Cloud Software", 210.0, 0.18, 0.34),
    ("DTFL", "DataFlow Systems", "Cloud Software", 64.0, 0.26, 0.44),
    ("NRSF", "NeuralSoft AI", "Cloud Software", 118.0, 0.35, 0.58),
    ("VLDR", "VoltDrive Motors", "Electric Vehicles", 96.0, 0.15, 0.55),
    ("AMPR", "Ampere Auto", "Electric Vehicles", 41.0, -0.04, 0.48),
    ("HLXB", "Helix Bio", "Biotech", 38.0, 0.28, 0.62),
    ("GNCR", "GeneCure Therapeutics", "Biotech", 72.0, 0.08, 0.55),
    ("CLVT", "CellVita Pharma", "Biotech", 129.0, 0.10, 0.28),
    ("PYBR", "PayBridge", "Fintech", 88.0, 0.20, 0.40),
    ("LDGL", "LedgerLink", "Fintech", 23.0, 0.33, 0.60),
    ("SLPK", "SolarPeak Energy", "Renewable Energy", 47.0, 0.16, 0.42),
    ("WNDH", "WindHarbor Power", "Renewable Energy", 61.0, 0.06, 0.32),
    ("GGRD", "GreenGrid Storage", "Renewable Energy", 33.0, 0.24, 0.50),
    ("SHSP", "ShopSphere", "E-commerce", 154.0, 0.14, 0.36),
    ("MKTN", "MarketNest", "E-commerce", 29.0, -0.02, 0.46),
    ("ORBW", "OrbitWorks", "Aerospace", 77.0, 0.19, 0.45),
    ("SKFG", "SkyForge Dynamics", "Aerospace", 105.0, 0.11, 0.33),
]

START = date(2024, 12, 10)
END = date(2026, 12, 9)  # last data date; forecasts start 2026-12-10
N_DAYS = (END - START).days + 1  # 730

# --- planted events the watchdog is meant to catch (documented, synthetic) ---
# 1. A pump pattern: LDGL (small fintech) spikes +38% over 3 days in Sep 2026
#    with almost no volume justification, then fades.
# 2. A coordinated news burst: 3 hyped items about LDGL on the same day.
# 3. A market shock: a surprise rate decision on 2026-12-08 that hits the
#    whole market (all prices dip ~4-6% that day).
PUMP_TICKER = "LDGL"
PUMP_START = date(2026, 9, 14)
SHOCK_DATE = date(2026, 12, 8)


def business_days(start, end):
    d = start
    while d <= end:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)


def gen_prices():
    rows = []
    for ticker, company, industry, p0, drift, vol in COMPANIES:
        price = p0
        mu = drift / 252.0
        sigma = vol / (252.0 ** 0.5)
        for d in business_days(START, END):
            shock = random.gauss(mu, sigma)
            # planted pump: LDGL jumps for 3 days, then mean-reverts
            if ticker == PUMP_TICKER and PUMP_START <= d <= PUMP_START + timedelta(days=4):
                shock += 0.13
            if ticker == PUMP_TICKER and PUMP_START + timedelta(days=5) <= d <= PUMP_START + timedelta(days=9):
                shock -= 0.10
            # planted market shock: everything falls on SHOCK_DATE
            if d == SHOCK_DATE:
                shock -= 0.05
            close = max(price * (1 + shock), 0.50)
            open_p = price
            high = max(open_p, close) * (1 + abs(random.gauss(0, 0.006)))
            low = min(open_p, close) * (1 - abs(random.gauss(0, 0.006)))
            volume = int(random.lognormvariate(13.5, 0.6))
            if ticker == PUMP_TICKER and PUMP_START <= d <= PUMP_START + timedelta(days=4):
                volume *= 4  # pump days carry abnormal volume
            rows.append([d.isoformat(), ticker, company, industry,
                         round(open_p, 2), round(high, 2), round(low, 2),
                         round(close, 2), volume])
            price = close
    return rows


NEWS_TEMPLATES = [
    ("{c} beats quarterly earnings expectations; revenue up {n}% year over year",
     "positive", "Earnings"),
    ("{c} misses revenue guidance; shares slide in after-hours trading",
     "negative", "Earnings"),
    ("{c} announces new product line aimed at enterprise customers",
     "positive", "Product"),
    ("Analysts upgrade {c} on strong order backlog",
     "positive", "Analyst"),
    ("Analysts downgrade {c} citing margin pressure",
     "negative", "Analyst"),
    ("{c} signs major supply agreement with an industry partner",
     "positive", "Partnership"),
    ("Regulators open inquiry into {c} sales practices",
     "negative", "Regulatory"),
    ("{c} CEO says demand remains resilient despite macro headwinds",
     "neutral", "Executive"),
    ("{c} unveils next-generation platform at annual conference",
     "positive", "Product"),
    ("Supply-chain delays hit {c} deliveries this quarter",
     "negative", "Operations"),
    ("{c} expands into two new regional markets",
     "positive", "Expansion"),
    ("Short-seller report questions {c} accounting; company denies claims",
     "negative", "Short report"),
]

SOURCES = ["SyntheticWire", "SyntheticWire", "Fictional Finance Daily",
           "Demo Markets Journal", "SyntheticWire Business"]


def gen_news():
    rows = []
    nid = 1
    days = list(business_days(START, END))
    # ~110 routine items spread across the period
    for _ in range(110):
        d = random.choice(days)
        ticker, company, industry, *_ = random.choice(COMPANIES)
        tmpl, sent, kind = random.choice(NEWS_TEMPLATES)
        headline = tmpl.format(c=company, n=random.randint(4, 28))
        src = random.choice(SOURCES)
        rows.append([f"N{nid:04d}", d.isoformat(), ticker, company, headline,
                     src, f"https://synthetic.example/news/{nid:04d}", sent, "no"])
        nid += 1
    # planted coordinated burst: 3 hyped items about LDGL on the same day
    burst_day = PUMP_START.isoformat()
    for h in ["Insiders say LedgerLink set to 10x as secret deal nears close",
              "LedgerLink: the tiny fintech Wall Street is about to discover",
              "Why everyone is suddenly talking about LedgerLink"]:
        rows.append([f"N{nid:04d}", burst_day, "LDGL", "LedgerLink", h,
                     "SyntheticWire", f"https://synthetic.example/news/{nid:04d}",
                     "positive", "no"])
        nid += 1
    # planted market shock item
    rows.append([f"N{nid:04d}", SHOCK_DATE.isoformat(), "ALL",
                 "All companies",
                 "Surprise rate decision rattles markets; broad sell-off across sectors",
                 "SyntheticWire", f"https://synthetic.example/news/{nid:04d}",
                 "negative", "yes"])
    nid += 1
    # a few recent items so the feed looks alive near the forecast date
    for i, (tk, comp) in enumerate([("NVSC", "Nova Semiconductors"),
                                    ("NRSF", "NeuralSoft AI"),
                                    ("VLDR", "VoltDrive Motors"),
                                    ("HLXB", "Helix Bio")]):
        rows.append([f"N{nid:04d}", (END - timedelta(days=i)).isoformat(), tk,
                     comp, f"{comp} reports steady progress on its latest roadmap",
                     "SyntheticWire", f"https://synthetic.example/news/{nid:04d}",
                     "neutral", "no"])
        nid += 1
    rows.sort(key=lambda r: (r[1], r[0]))
    return rows


def main():
    prices = gen_prices()
    with open("data/market_data.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "ticker", "company", "industry", "open", "high",
                    "low", "close", "volume"])
        w.writerows(prices)
    news = gen_news()
    with open("data/news_feed.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["news_id", "date", "ticker", "company", "headline",
                    "source", "url", "sentiment", "is_shock"])
        w.writerows(news)
    print(f"market_data.csv: {len(prices)} rows, "
          f"{len(set(r[1] for r in prices))} tickers, "
          f"{prices[0][0]} to {prices[-1][0]}")
    print(f"news_feed.csv: {len(news)} rows")


if __name__ == "__main__":
    main()
