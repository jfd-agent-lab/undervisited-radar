import json, os, sys, glob, math

# tunables (fitted on the practice snapshots)
DAMP = 1.0      # fraction of recent growth carried into the 30 days
GCAP = 1.6      # cap on weekly growth ratio
TH = 70000      # projected 30-day visits needed to list a game (scaled by drift)
NONE_DRIFT = 0.90  # platform drift below this: nothing breaks out


def med(a):
    s = sorted(a)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def drift(games):
    r = []
    for g in games:
        d = g["daily_visits"]
        h = len(d) // 2
        if g["visits"] >= 25000 and g["days_since_release"] > len(d) and sum(d[:h]) > 0:
            r.append(sum(d[-h:]) / sum(d[:h]))
    return med(r) if len(r) >= 20 else 1.0


def project(g, dr, p):
    d = g["daily_visits"]
    nz = [x for x in d if x > 0]
    if len(nz) < 2:
        return 0.0
    cur = med(d[-3:])                       # median ignores a lone spike
    if d[-1] < 0.6 * max(d[-3:]) and max(d) > 3 * med(nz):
        return 0.0                          # spike fading
    a = med(nz[-7:-3]) if len(nz) >= 5 else nz[0]
    a = max(a, 1.0)
    w = max(0.3, min(p["gcap"], cur / a))    # growth over ~4 days
    w = w ** (7 / 4) if len(nz) >= 5 else min(w, 1.3) ** 1.5
    w = min(w, p["gcap"])
    gr = 1 + p["damp"] * (w - 1)
    gr *= dr ** 0.5
    fav = g["favorites"] / max(1, g["visits"])
    q = 0.8 + min(fav, 0.15) * 3 + min(g["avg_session_min"], 25) / 100
    daily = cur * q
    tot = 0.0
    for t in range(30):
        tot += daily
        daily *= gr ** (1 / 7) if gr < 1.5 else 1.5 ** (1 / 7)
    return g["visits"] + tot


def solve(snap, p=None):
    p = p or dict(damp=DAMP, gcap=GCAP, th=TH, nd=NONE_DRIFT, k=4)
    games = snap["games"]
    dr = drift(games)
    if dr < p["nd"]:
        return []
    sc = []
    for g in games:
        if g["visits"] < 25000:
            sc.append((-project(g, dr, p), g["id"]))
    sc.sort()
    th = p["th"] * dr ** -p["k"]
    return [i for s, i in sc[:10] if -s >= th]


def main():
    d = "/input"
    iid = os.environ.get("INPUT_ID") or (sys.argv[1] if len(sys.argv) > 1 else None)
    if not iid:
        fs = sorted(glob.glob(os.path.join(d, "*.in")))
        iid = os.path.basename(fs[0])[:-3] if fs else "input"
    try:
        with open(os.path.join(d, iid + ".in"), encoding="utf-8-sig") as f:
            ranked = solve(json.load(f))
    except Exception:
        ranked = []
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", iid + ".out"), "w") as f:
        json.dump({"ranked": ranked}, f)


if __name__ == "__main__":
    main()
