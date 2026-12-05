# Undervisited Radar v2

Rank eligible Roblox games (< 25,000 visits) by predicted breakout:
a game breaks out when visits + next-30-days visits reach 100,000.

## Model

Ridge regression (lambda 1e-2) on log(S30+1), S30 = outcome − visits,
fitted on the 12 public practice snapshots (1,407 eligible games).
19 features: robust log level and Theil–Sen slope with the spike day
dropped, last-5-day slope, age, history length, favorites share,
session length, platform drift, pre-window visits, spike flag, slope
interactions, recency (last day raw and vs median), young-launch
interactions. Hard exclusions: mid-window spike and age > 60 days
never break out in practice, so those games are never picked.
Young-launch slope is shrunk /6 and capped at ±0.20.

## Week rules

Platform drift comes from games with ≥ 25,000 visits. Weak week
(drift < 0.90, few strong growers) → empty list. Viral week
(drift > 1.12) → 10 picks. Otherwise 7, 5 or 2 picks by the count
of strong growers (slope ≥ 0.10).

## Validation (kit checker, Python 3.13)

Dev 100/100 (13/13 pass, all above bar 0.4); LOSO 0.2 12/12,
0.4 12/12, 0.6 11/12; empty weeks 3/3. Deterministic (2 runs
byte-identical), 37–83 ms per test (limit 2 s).

## Run

`python3.13 main.py <input.json> <output.json>` — or set
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` and run with no args.
Python 3.13 standard library only.
