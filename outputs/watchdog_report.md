# Watchdog Report — Manipulation & Risk Flags

Rules are published in `src/watchdog_agent.py`. A flag is an observation from the data, not an accusation.

**Total flags: 41** (5 HIGH, 36 MEDIUM)

### [HIGH] BURST — LDGL — 2026-09-14

3 news items about one ticker on a single day. Coordinated bursts often precede pump-and-dump moves.

### [HIGH] PUMP — LDGL — 2026-09-15

3-day return +32.6% with volume 3.4x the 30-day average. Classic pump shape: fast rise on abnormal volume.

### [HIGH] PUMP — LDGL — 2026-09-16

3-day return +48.7% with volume 4.0x the 30-day average. Classic pump shape: fast rise on abnormal volume.

### [HIGH] PUMP — LDGL — 2026-09-18

3-day return +51.5% with volume 3.6x the 30-day average. Classic pump shape: fast rise on abnormal volume.

### [HIGH] SHOCK — ALL — 2026-12-08

Market shock reported: 'Surprise rate decision rattles markets; broad sell-off across sectors'. Pipeline re-run and portfolio rebalance triggered.

### [MEDIUM] SPIKE — HLXB — 2025-01-03

One-day move -11.8% is more than 3 standard deviations (sigma 3.9%).

### [MEDIUM] SPIKE — AMPR — 2025-01-20

One-day move -10.2% is more than 3 standard deviations (sigma 3.3%).

### [MEDIUM] SPIKE — LDGL — 2025-01-20

One-day move +15.2% is more than 3 standard deviations (sigma 4.1%).

### [MEDIUM] VOLUME — NRSF — 2025-01-20

Volume 5.4x the 30-day average with no matching news that day.

### [MEDIUM] SPIKE — NRSF — 2025-03-13

One-day move +12.0% is more than 3 standard deviations (sigma 3.4%).

### [MEDIUM] SPIKE — DTFL — 2025-03-14

One-day move +8.4% is more than 3 standard deviations (sigma 2.7%).

### [MEDIUM] SPIKE — DTFL — 2025-06-10

One-day move -8.9% is more than 3 standard deviations (sigma 2.7%).

### [MEDIUM] SPIKE — QCLB — 2025-06-19

One-day move +11.7% is more than 3 standard deviations (sigma 3.1%).

### [MEDIUM] SPIKE — GGRD — 2025-07-22

One-day move -10.7% is more than 3 standard deviations (sigma 3.3%).

### [MEDIUM] SPIKE — PYBR — 2025-08-15

One-day move -8.0% is more than 3 standard deviations (sigma 2.5%).

### [MEDIUM] SPIKE — AMPR — 2025-08-21

One-day move -10.3% is more than 3 standard deviations (sigma 3.3%).

### [MEDIUM] SPIKE — NVSC — 2025-09-17

One-day move +9.0% is more than 3 standard deviations (sigma 2.5%).

### [MEDIUM] SPIKE — SLPK — 2025-09-22

One-day move -8.3% is more than 3 standard deviations (sigma 2.6%).

### [MEDIUM] SPIKE — GGRD — 2025-10-24

One-day move -9.9% is more than 3 standard deviations (sigma 3.3%).

### [MEDIUM] SPIKE — SLPK — 2025-11-06

One-day move +8.1% is more than 3 standard deviations (sigma 2.6%).

### [MEDIUM] SPIKE — QCLB — 2025-11-20

One-day move +9.6% is more than 3 standard deviations (sigma 3.1%).

### [MEDIUM] SPIKE — GNCR — 2025-12-01

One-day move -10.9% is more than 3 standard deviations (sigma 3.5%).

### [MEDIUM] SPIKE — NRSF — 2025-12-09

One-day move +13.3% is more than 3 standard deviations (sigma 3.4%).

### [MEDIUM] SPIKE — DTFL — 2025-12-19

One-day move +10.4% is more than 3 standard deviations (sigma 2.7%).

### [MEDIUM] VOLUME — GNCR — 2026-01-19

Volume 5.3x the 30-day average with no matching news that day.

### [MEDIUM] SPIKE — DTFL — 2026-01-23

One-day move -8.1% is more than 3 standard deviations (sigma 2.7%).

### [MEDIUM] SPIKE — VLDR — 2026-02-18

One-day move -12.7% is more than 3 standard deviations (sigma 3.6%).

### [MEDIUM] SPIKE — VLDR — 2026-04-02

One-day move +11.8% is more than 3 standard deviations (sigma 3.6%).

### [MEDIUM] VOLUME — CLVT — 2026-04-21

Volume 5.0x the 30-day average with no matching news that day.

### [MEDIUM] VOLUME — GNCR — 2026-06-25

Volume 5.6x the 30-day average with no matching news that day.

### [MEDIUM] SPIKE — AMPR — 2026-07-06

One-day move -10.3% is more than 3 standard deviations (sigma 3.3%).

### [MEDIUM] SPIKE — MKTN — 2026-07-15

One-day move -9.7% is more than 3 standard deviations (sigma 3.1%).

### [MEDIUM] SPIKE — GGRD — 2026-07-22

One-day move +10.2% is more than 3 standard deviations (sigma 3.3%).

### [MEDIUM] VOLUME — LDGL — 2026-08-13

Volume 5.1x the 30-day average with no matching news that day.

### [MEDIUM] SPIKE — MKTN — 2026-08-17

One-day move -9.9% is more than 3 standard deviations (sigma 3.1%).

### [MEDIUM] SPIKE — ORBW — 2026-08-17

One-day move -9.4% is more than 3 standard deviations (sigma 2.8%).

### [MEDIUM] VOLUME — CLHV — 2026-08-31

Volume 5.5x the 30-day average with no matching news that day.

### [MEDIUM] SPIKE — LDGL — 2026-09-17

One-day move +16.3% is more than 3 standard deviations (sigma 4.1%).

### [MEDIUM] VOLUME — MKTN — 2026-09-22

Volume 6.2x the 30-day average with no matching news that day.

### [MEDIUM] VOLUME — DTFL — 2026-11-19

Volume 5.3x the 30-day average with no matching news that day.

### [MEDIUM] SPIKE — QCLB — 2026-11-26

One-day move +10.2% is more than 3 standard deviations (sigma 3.1%).

## Market Shock handling

A shock item was present in the feed, so this run re-ran the full pipeline and rebalanced the simulated portfolio. Shock item(s):
- 2026-12-08 — “Surprise rate decision rattles markets; broad sell-off across sectors” [N0114] (SyntheticWire)

## Risk notes

- Flagged tickers are capped at 3% weight in the portfolio.
- NOISE-verdict tickers get 0% weight.
- Effective caps this run: max 22% per holding, max 43% per industry (6 holdings qualified; caps were relaxed from the 15%/40% targets so weights sum to 1.00 — see src/portfolio_agent.py).
- All trading is simulated. No real orders are placed.