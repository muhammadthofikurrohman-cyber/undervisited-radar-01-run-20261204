# Undervisited Radar v5

Ridge (λ=0.01) on log(S30+1), 19 features + high-level hinge
max(0, log(lvl+1) − log(1500)), fitted on the 12 practice snapshots
(1,407 games after spike/age exclusions). Theil–Sen growth slopes,
recent level, age, favorites share, session length, platform drift,
pre-window visits, spike flag and interactions. Picks by predicted
log gain over 100,000 visits, gap > −0.55, count capped by week drift
and strong growers (10/7/5/2), none on a weak week. `python3 main.py`
reads `/input/<id>.in`, writes `{"ranked": [...]}` to `/output/<id>.out`.
Python 3.13 stdlib only, deterministic.
