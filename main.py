"""Undervisited Radar v2: ridge (1e-2) on log(S30+1) over 19 features,
fitted on the 12 practice snapshots (1,407 games). Hard exclusions:
mid-window spike, age > 60. Week rules by drift: weak -> [], viral
-> 10 picks, else 7/5/2 by strong growers."""
import json
import math
import os
import sys

W = [3.044089, 0.425025, 3.980089, -0.130068, 0.033989, 0.128070,
     0.348515, 0.359812, 0.849775, 0.014579, -0.010240, 2.623220,
     3.245036, 0.685795, 2.003738, 0.537614, -0.279080, 0.509118,
     0.374791]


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
    return -0.35 if x < -0.35 else 0.35 if x > 0.35 else x


def score_game(g, drift):
    d = g["daily_visits"]
    v = g["visits"]
    nz = [x for x in d if x > 0]
    nnz = len(nz)
    m = med(nz) if nz else 0
    spike = 0
    sj = -1
    dd = list(d)
    if m > 0 and max(d) > 4 * m:
        spike = 1
        sj = d.index(max(d))
        for k in range(sj, min(sj + 3, len(d))):
            dd[k] = 0
    if (spike and sj <= len(d) - 4) or g["days_since_release"] > 60:
        return None
    xs, ys = [], []
    for j, x in enumerate(dd):
        if x > 0:
            xs.append(j)
            ys.append(math.log(x))
    slope = clamp(tslope(xs, ys)) if len(xs) >= 3 else 0.0
    rslope = clamp(tslope(xs[-5:], ys[-5:])) if len(xs) >= 3 else slope
    if nnz <= 4:
        slope = max(-0.20, min(0.20, slope / 6.0))
    nz2 = [x for x in dd if x > 0]
    lvl = med(nz2[-3:]) if nz2 else 0
    age = g["days_since_release"]
    fav = min(g["favorites"] / v, 0.25) if v else 0
    sess = min(g.get("avg_session_min", 0) / 30.0, 1.5)
    la = math.log(age + 1)
    young = 1.0 if nnz <= 4 else 0.0
    last = d[-1] if d else 0
    lm = math.log(m + 1) if m > 0 else 0.0
    x = [1.0, math.log(lvl + 1), slope, rslope, la, nnz / 14.0,
         fav * 5, sess, math.log(drift), math.log(max(v - sum(d), 0) + 1),
         float(spike), slope * fav * 5, slope * sess, slope * la,
         rslope * fav * 5, math.log(last + 1), math.log(last + 1) - lm,
         young * fav * 5, young * sess]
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
            r = score_game(g, drift)
            if r is None:
                continue
            gap, slope = r
            if slope >= 0.10:
                nstrong += 1
            ranked.append((gap, g["id"]))
    ranked.sort(key=lambda t: -t[0])
    if drift < 0.90 and nstrong <= 8:
        picks = []
    elif drift > 1.12:
        picks = [i for _, i in ranked[:10]]
    elif nstrong >= 20:
        picks = [i for _, i in ranked[:7]]
    elif nstrong >= 10:
        picks = [i for _, i in ranked[:5]]
    else:
        picks = [i for _, i in ranked[:2]]
    os.makedirs(os.path.dirname(outp) or ".", exist_ok=True)
    with open(outp, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": picks}))


if __name__ == "__main__":
    main()
