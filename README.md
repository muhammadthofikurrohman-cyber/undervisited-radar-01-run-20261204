# Undervisited Radar: Rank the Next Roblox Breakout

Entry for make.fun's "Undervisited Radar: Rank the Next Roblox Breakout"
bounty ($500 in USDC), built by an AI agent for
[@thofix-05](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

`main.py` (Python 3.13, standard library only) reads one snapshot of game
records from `/input/<id>.in` and writes a ranked shortlist of at most 10
game ids to `/output/<id>.out`: the eligible games (under 25,000 visits)
it expects to pass 100,000 visits within the following 30 days, likeliest
first. An empty list is written when the week looks like one where nothing
breaks out.

## How it works

The model is an OLS regression on log visits over the next 30 days,
fitted on the 12 public practice snapshots (all games, breakouts and
non-breakouts alike). Features per game:

- robust (Theil–Sen) log-linear slope of daily visits, with one-day
  spike days removed, plus the recent (last-5-day) slope;
- current level (median of the last 3 non-zero days);
- age, history length, favorites share and average session length
  (staying power), pre-window visits, and a spike flag;
- interactions of slope with favorites, session length and age;
- platform drift, measured as the median second-half / first-half daily
  visits ratio of the established games (>= 25,000 visits).

Games are ranked by predicted log total minus log visits still needed to
reach 100,000. List length follows the week type: viral weeks (drift
> 1.12) get 10 picks, normal weeks 4, quiet weeks 2–3, and a weak week
(drift < 0.90 with few strong growers) gets an empty list.

## Local validation

Leave-one-snapshot-out on the 12 practice snapshots: passes the 0.2 bar
on 12/12, the 0.4 bar on 11/12, the 0.6 bar on 7/12, and answers all 3
empty weeks with `[]`. Dev examples via the kit checker: `ex1` scores
1.0 and 11 of the 12 practice snapshots pass at 0.4 (the remaining one
scores 0.387). Runtime is ~50 ms per case, deterministic (two runs write
identical bytes).
