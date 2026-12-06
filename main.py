"""Undervisited Radar v5: ridge (1e-2) on log(S30+1), 19 features +
high-level hinge, fitted on the 12 practice snapshots (1,407 games).
Gap > -0.55, count capped by week drift / strong growers, none on a
weak week. Python 3.13 stdlib only, deterministic.
"""
import json, math, os, sys

L = math.log
W = [2.938, .4806, 4.0783, -.2589, .0602, .0753, .3684, .3562, .8748,
     .0113, -.0081, 2.1777, 3.2235, .6349, 2.1076, .5003, -.2423,
     .4168, .4426, -1.802]


def med(a):
    a = sorted(a)
    n = len(a)
    return a[n // 2] if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2


def ts(x, y):
    s = sorted((y[b] - y[a]) / (x[b] - x[a]) for a in range(len(x))
               for b in range(a + 1, len(x)))
    return med(s) if s else 0


def cl(x):
    return -.35 if x < -.35 else .35 if x > .35 else x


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
    ds = []
    for g in gs:
        if g["visits"] >= 25000:
            d = g["daily_visits"]
            n = len(d)
            h = max(1, n // 2)
            u = sum(d[:h]) / h
            v = sum(d[h:]) / max(1, n - h)
            ds.append(v / u if u > 0 else 1)
    dr = med(ds) if ds else 1
    dr = dr or 1
    rk = []
    ns = 0
    for g in gs:
        if g["visits"] >= 25000:
            continue
        d = g["daily_visits"]
        v = g["visits"]
        nz = [x for x in d if x > 0]
        m = med(nz) if nz else 0
        sp = 0
        sj = -1
        dd = list(d)
        if m > 0 and max(d) > 4 * m:
            sp = 1
            sj = d.index(max(d))
            for k in range(sj, min(sj + 3, len(d))):
                dd[k] = 0
        if (sp and sj <= len(d) - 4) or g["days_since_release"] > 60:
            continue
        xs = []
        ys = []
        for j, x in enumerate(dd):
            if x > 0:
                xs.append(j)
                ys.append(L(x))
        s = cl(ts(xs, ys)) if len(xs) >= 3 else 0
        r = cl(ts(xs[-5:], ys[-5:])) if len(xs) >= 3 else s
        if len(nz) <= 4:
            s = max(-.2, min(.2, s / 6))
        q = [x for x in dd if x > 0]
        lv = med(q[-3:]) if q else 0
        f = min(g["favorites"] / v, .25) * 5 if v else 0
        e = min(g.get("avg_session_min", 0) / 30, 1.5)
        la = L(g["days_since_release"] + 1)
        y = 1 if len(nz) <= 4 else 0
        l1 = L(d[-1] + 1)
        lm = L(m + 1) if m > 0 else 0
        x = [1, L(lv + 1), s, r, la, len(nz) / 14, f, e, L(dr),
             L(max(v - sum(d), 0) + 1), sp, s * f, s * e, s * la, r * f,
             l1, l1 - lm, y * f, y * e, max(0, L(lv + 1) - L(1500))]
        mu = sum(a * b for a, b in zip(x, W))
        if s >= .1:
            ns += 1
        rk.append((mu - L(max(100000 - v, 1)), g["id"]))
    rk.sort(key=lambda t: -t[0])
    n = 0 if dr < .9 and ns <= 8 else 10 if dr > 1.12 else 7 if ns >= 20 \
        else 5 if ns >= 10 else 2
    with open(op, "w") as fh:
        json.dump({"ranked": [i for p, i in rk if p > -.55][:n]}, fh)


main()
