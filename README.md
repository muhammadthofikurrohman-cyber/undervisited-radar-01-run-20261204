# Undervisited Radar v4

OLS log-growth breakout ranker (ridge, λ=0.01) on the 12 public practice
snapshots. Predicts each eligible game (< 25,000 visits) log(R), the 30-day
gain over 30x its recent daily level, from recent level, growth slope,
spike shape, favorites share, session length, age and platform drift.
Picks the top 10 predicted over 100,000 visits (bar −0.4 − 10*drift),
or none. `python3 main.py` reads `/input/<id>.in`, writes `{"ranked":
[...]}` to `/output/<id>.out`. Python 3.13 stdlib only, deterministic.
