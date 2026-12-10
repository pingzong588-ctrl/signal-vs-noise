# Demo Video Script — Signal vs Noise (under 3 minutes)

**Total: ~2 minutes 45 seconds.** Record the screen at 1080p, speak the
narration lines as written (about 150 words per minute). Every number below
comes from the actual run in `outputs/` — do not improvise numbers.

## Shot list / storyboard

### 0:00–0:15 — Hook (screen: terminal + project title)
**On screen:** terminal, run `python3 -m src.main`; the five "Agent 1/5…5/5"
lines print in about a second. Cut to the README title.
**Narration:** "Investment research is drowning in noise — hype, rumors,
pump-and-dumps. We built a five-agent system that tells signal from noise:
it reads the news, argues with itself, forecasts prices, hunts manipulation,
and builds a portfolio. Five agents, one command, about a second."

### 0:15–0:40 — The five agents (screen: architecture diagram)
**On screen:** the mermaid diagram from the README (or five boxes drawn on
a slide): Research → Debate → Forecast → Watchdog → Portfolio, with the
data files on the left and the four outputs on the right.
**Narration:** "Agent one, Research, links every news item to its company
and scores the evidence. Agent two, Debate, makes bull and bear argue from
the same evidence — the verdict comes from a published scoring rule, not
vibes. Agent three forecasts thirty days ahead. Agent four is the watchdog.
Agent five builds the portfolio. Every claim ends up cited in a public feed."

### 0:40–1:05 — The feed (screen: outputs/feed.md)
**On screen:** scroll `feed.md`; stop on one SIGNAL company and one NOISE
company, bull/bear bullets visible, then the cited evidence list with
news IDs and sources.
**Narration:** "This is the public feed. Four companies came out SIGNAL,
five NOISE, eleven mixed. Each verdict shows both sides of the argument —
and every claim cites its news item by ID, date and source, so a judge can
check our work instead of trusting it."

### 1:05–1:30 — The watchdog catch (screen: watchdog_report.md)
**On screen:** the HIGH flags at the top of the report: BURST 2026-09-14,
PUMP 2026-09-15/16/18, all LedgerLink; then the SHOCK entry 2026-12-08.
**Narration:** "The watchdog earns its keep. It caught a coordinated
three-story hype burst about LedgerLink on September 14th, then the pump —
plus twenty-five percent in three days on four times normal volume — and
flagged it HIGH. It also caught the market shock on December 8th, a
surprise rate decision, and triggered a full re-run and rebalance."

### 1:30–1:55 — Judge, add news live (screen: terminal, rerun.py)
**On screen:** type live:
`python3 rerun.py --news "Nova Semiconductors wins a major chip contract" --ticker NVSC --sentiment positive`
Watch the pipeline re-run; then `grep` the feed to show the new item cited.
**Narration:** "And this is the part for the judges. Add any news item —
yours, right now — and the whole system re-runs: new evidence, new debate,
new forecasts, new portfolio. Try to break it. Add a shock, and it
re-runs and rebalances automatically."

### 1:55–2:20 — Forecasts + portfolio (screen: forecasts.csv, portfolio.csv)
**On screen:** `forecasts.csv` — 600 rows, 20 companies, 30 days, price
plus lower/upper band and confidence on every row. Then `portfolio.csv` —
six holdings, weights summing to one, all forecast returns positive.
**Narration:** "Thirty-day forecasts for all twenty companies — six hundred
rows, every one with a price band and a confidence label, from a method we
publish in full. The simulated portfolio holds six names — only six passed
every filter — with weights summing to exactly one hundred percent."

### 2:20–2:45 — Honest close (screen: README honesty note)
**On screen:** the "Honesty note" at the top of the README, then the
backtest table (±2%: 3/20, ±5%: 5/20, ±10%: 12/20, synthetic data).
**Narration:** "One honest note: the official dataset lives in the
WhatsApp group and we couldn't get it, so we built on clearly-labelled
synthetic data — and we show you the backtest on that data, warts and all,
instead of hiding it. Swap in the real CSVs, same filenames, and the whole
system runs unchanged. Signal vs Noise — five agents, every claim cited,
no real money at risk."

**End card (2:45–2:50, optional):** project name, "Simulated trading only",
GitHub repo link (add after pushing).

## Recording checklist
- [ ] Close other windows; terminal font large enough to read at 1080p.
- [ ] Run `python3 -m src.main` once before recording so outputs are fresh.
- [ ] For the live 1:30 segment, use a headline you have NOT added before
      (re-running `rerun.py` appends a duplicate row otherwise).
- [ ] After recording, restore the demo state if you added test news:
      `git checkout data/news_feed.csv` (or re-copy the backup) and re-run
      `python3 -m src.main`.
- [ ] Keep the final video under 3:00 — trim pauses, not content.
