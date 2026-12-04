"""Undervisited Radar: rank eligible games by predicted log visits in the
next 30 days.  A game breaks out when visits + next-30-days >= 100000.
Model: OLS on log(next-30-days) fitted on the 12 public practice
snapshots (features: robust log-slope, recent slope, level, age, history
length, favorites share, session length, platform drift, pre-window
visits, spike flag, and slope interactions).  Ranking score is the
predicted log total minus log(visits still needed).  Week type comes
from the platform drift of big games: a weak week (drift < 0.90, few
strong growers) is answered with an empty list; a viral week (drift
> 1.12) gets 10 picks; otherwise the list is short (2-4 picks, by the
count of strong growers)."""
import json
import math
import os
import sys

W = [3.362702, 0.971801, 2.440413, -0.452923, -0.108557, 0.092899,
     0.445846, 0.257485, 0.742875, 0.038115, -0.122069, 1.458288,
     2.061260, 0.812540, 0.802923, 0.337975]


def med(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def tslope(xs, ys):
    ss = []
    for a in range(len(xs)):
        for b in range(a + 1, len(xs)):
            ss.append((ys[b] - ys[a]) / (xs[b] - xs[a]))
    return med(ss) if ss else 0.0


def clamp(x):
    return -0.15 if x < -0.15 else 0.35 if x > 0.35 else x


def score_game(g, drift):
    d = g["daily_visits"]
    v = g["visits"]
    nz = [x for x in d if x > 0]
    m = med(nz) if nz else 0
    spike = 0
    dd = list(d)
    if m > 0 and max(d) > 4 * m:
        spike = 1
        j = d.index(max(d))
        for k in range(j, min(j + 3, len(d))):
            dd[k] = 0
    xs, ys = [], []
    for j, x in enumerate(dd):
        if x > 0:
            xs.append(j)
            ys.append(math.log(x))
    slope = clamp(tslope(xs, ys)) if len(xs) >= 3 else 0.0
    rslope = clamp(tslope(xs[-5:], ys[-5:])) if len(xs) >= 3 else slope
    nz2 = [x for x in dd if x > 0]
    lvl = med(nz2[-3:]) if nz2 else 0
    age = g["days_since_release"]
    fav = min(g["favorites"] / v, 0.25) if v else 0
    sess = min(g.get("avg_session_min", 0) / 30.0, 1.5)
    la = math.log(age + 1)
    x = [1.0, math.log(lvl + 1), slope, rslope, la, len(nz) / 14.0,
         fav * 5, sess, math.log(drift), math.log(max(v - sum(d), 0) + 1),
         float(spike), slope * fav * 5, slope * sess, slope * la,
         rslope * fav * 5, max(slope, 0) ** 2 * 10]
    mu = sum(a * b for a, b in zip(x, W))
    return mu - math.log(max(100000 - v, 1)), slope


def main():
    if len(sys.argv) >= 3:
        inp, outp = sys.argv[1], sys.argv[2]
    else:
        indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        names = sorted(f for f in os.listdir(indir) if f.endswith(".in"))
        cid = names[0][:-3] if names else "x"
        inp = os.path.join(indir, names[0]) if names else ""
        outp = os.path.join(outdir, cid + ".out")
    try:
        with open(inp, encoding="utf-8") as f:
            snap = json.load(f)
    except Exception:
        snap = {"games": []}
    games = snap.get("games", []) if isinstance(snap, dict) else []
    ds = []
    for g in games:
        if g["visits"] >= 25000:
            d = g["daily_visits"]
            n = len(d)
            h = max(1, n // 2)
            a = sum(d[:h]) / h
            b = sum(d[h:]) / max(1, n - h)
            ds.append(b / a if a > 0 else 1.0)
    drift = med(ds) if ds else 1.0
    ranked = []
    nstrong = 0
    for g in games:
        if g["visits"] < 25000:
            gap, slope = score_game(g, drift)
            if slope >= 0.10:
                nstrong += 1
            ranked.append((gap, g["id"]))
    ranked.sort(key=lambda t: -t[0])
    if drift < 0.90 and nstrong <= 8:
        picks = []
    elif drift > 1.12:
        picks = [i for _, i in ranked[:10]]
    elif nstrong >= 20:
        picks = [i for _, i in ranked[:4]]
    elif nstrong >= 10:
        picks = [i for _, i in ranked[:3]]
    else:
        picks = [i for _, i in ranked[:2]]
    os.makedirs(os.path.dirname(outp) or ".", exist_ok=True)
    with open(outp, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": picks}))


if __name__ == "__main__":
    main()
