"""Undervisited Radar v4: OLS log-growth ranker (ridge, lambda 0.01, fitted
on the 12 public practice snapshots). Predicts each eligible game's 30-day
gain multiple from recent level, growth slope, spike shape, favorites share,
session length, age and platform drift; picks the top 10 predicted over
100k visits, or none. Python 3.13 stdlib only, deterministic.
"""
import json
import math
import os
import sys

L = math.log
E = math.exp

# Folded ridge weights: pred_logR = C + sum(A[i] * feat[i]).
A = [37.2464, -9.3534, 12.663, -1.4616, -0.1755, 7.0388,
     1.2892, -0.0494, -0.0408, -0.0045, 0.5273, 0.2328]
C = 0.6341


def med(a):
    a = sorted(a)
    n = len(a)
    return a[n // 2] if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2


def slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    d = sum((x - mx) ** 2 for x in xs)
    if not d:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / d


def wslope(d):
    """Log-linear slope of daily visits, winsorized at 3x the median."""
    m = med(d)
    cap = max(3 * m, 1)
    return slope(list(range(len(d))), [L(min(x, cap) + 1) for x in d])


def feats(g, pl):
    d = g["daily_visits"]
    v = g["visits"]
    n = len(d)
    m = med(d)
    cap = max(3 * m, 1)
    w = [min(x, cap) for x in d]
    lg = [L(x + 1) for x in d]
    nz = [i for i, x in enumerate(d) if x]
    sn = slope(nz, [lg[i] for i in nz]) if len(nz) > 1 else 0.0
    sp = sn if sn > 0 else 0.0
    l1 = L(d[-1] + 1)
    l2 = L(sum(d[-2:]) / 2 + 1)
    l3 = L(sum(d[-3:]) / 3 + 1)
    ga = L((sum(w[-3:]) / 3 + 1) / (sum(w[:3]) / 3 + 1))
    j1 = L((d[-1] + 1) / (med(d[-7:-1]) + 1))
    sm = L((max(d) + 1) / (sum(d) / n + 1))
    se = g["avg_session_min"]
    return [
        g["favorites"] / max(v, 1) * sp,  # fav share x growth
        sm * sp,                          # spike size x growth
        sp,                               # positive growth slope
        l2,                               # recent daily level (2d)
        L(g["days_since_release"]),       # age
        pl,                               # platform drift
        l1,                               # last-day level
        ga,                               # overall log growth
        l3 * min(max(j1, 0), 1),          # level x capped last-day jump
        se,                               # session length
        l1 * sp,                          # last-day level x growth
        L(se + 1),                        # log session length
    ]


def main():
    a = sys.argv
    if len(a) > 2:
        ip, op = a[1], a[2]
    else:
        idir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        odir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        ip = [os.path.join(idir, f) for f in os.listdir(idir)
              if f.endswith(".in")][0]
        op = os.path.join(odir, os.path.basename(ip)[:-3] + ".out")
    gs = json.load(open(ip))["games"]
    pl = med([wslope(g["daily_visits"]) for g in gs])
    sc = []
    for g in gs:
        if g["visits"] >= 25000:
            continue
        pr = C + sum(x * y for x, y in zip(A, feats(g, pl)))
        m3 = sum(g["daily_visits"][-3:]) / 3
        pred = g["visits"] + max((30 * m3 + 1) * E(pr) - 1, 0)
        sc.append((pred, g["id"]))
    sc.sort(reverse=True)
    gap = -0.4 - 10 * pl
    picks = [i for p, i in sc if L(max(p, 1)) - L(100000) > gap][:10]
    with open(op, "w") as fh:
        json.dump({"ranked": picks}, fh)


main()
