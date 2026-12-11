#!/usr/bin/env python3
"""Long Valley — the rides' empty stretches (11 Dec 2026; the variety audit's measure, Project docs
claude/long-valley-variety-plan.md and -status.md): for each ride, the share of its length with nothing — no building,
no landmark piece, no bridge — within 150 m of the road, and its longest empty stretches.

    python3 tools/longvalley/qc_emptiness.py            # the table, the longest gaps; exit 1 past the limits
    python3 tools/longvalley/qc_emptiness.py --gaps 20  # more of the gaps

Limits (so a later map change can't quietly empty a stretch again): a ride at most 35 % empty (the desert's 55 %: it is
left open on purpose), no empty stretch over 2.2 km (the desert's 3 km). Reads the built map: routes/cities/longvalley.json,
-city.json and its tiles, -heroes.json. Atmospherics (mist, birds, fog, reeds…) don't count as something.
"""
import argparse, base64, collections, glob, json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
NEAR_M, STEP_M = 150, 50
LIMIT, LIMIT_DESERT, GAP_M, GAP_DESERT_M = .35, .55, 2200, 3000
DESERT = ('dunes', 'oasis', 'boucle-braise')   # (and the volcanic island's loop: bare lava, on purpose)
EXCL = {('lv_pic', 'roads'), ('lv_rails', 'runs'), ('lv_coastcliffs', 'coast'), ('lv_harbour', 'shore'), ('lv_desert', 'fog'),
        ('lv_desert', 'scrub'), ('lv_desert', 'birds'), ('lv_desert', 'doves'), ('lv_desert', 'devils'), ('lv_braise', 'flow'),
        ('lv_braise', 'island'), ('lv_braise', 'birds'), ('lv_braise', 'plants'), ('lv_gorge', 'stream'), ('lv_moor', 'mist'),
        ('lv_moor', 'thorns'), ('lv_lake', 'reeds'), ('lv_desert', 'reeds'), ('lv_cloudsea', 'ring'), ('lv_desert', 'seaCliff'),
        ('lv_desert', 'palms'), ('canal', 'path'), ('canal', 'levels'), ('lv_desert', 'spouts'), ('lv_braise', 'vents'),
        ('lv_moments', 'flock'), ('lv_moments', 'balloons'), ('lv_moments', 'paraglide'), ('lv_moments', 'ferry'),
        ('lv_country', 'paint')}


def load():
    G = json.load(open(os.path.join(R, 'routes/cities/longvalley.json')))
    lat0, lon0 = G['origin']['lat'], G['origin']['lon']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    xy = lambda la, lo: ((np.asarray(lo) - lon0) * kx, (np.asarray(la) - lat0) * ky)
    kl, ke = G['unit']['latlon'], G['unit']['ele']
    edges = {}
    for e in G['edges']:
        edges[e['id']] = dict(name=e['name'], lat=np.cumsum(e['lat']) * kl, lon=np.cumsum(e['lon']) * kl, ele=np.cumsum(e['ele']) * ke, bridges=e.get('bridges', []))
    C = json.load(open(os.path.join(R, 'routes/cities/longvalley-city.json')))
    o, U = C['origin'], C['unit']
    pts = []
    for f in glob.glob(os.path.join(R, 'routes/cities/longvalley-city/*.json')):
        B = json.load(open(f))['buildings']
        st = np.frombuffer(base64.b64decode(B['starts']), np.uint32) if B['starts'] else np.zeros(0, np.uint32)
        q = (np.frombuffer(base64.b64decode(B['xy']), np.int16) if B['xy'] else np.zeros(0, np.int16)).reshape(-1, 2)
        for k in range(B['count']):
            r = q[st[k]:st[k + 1]]; pts.append((o[0] + r[:, 0].mean() * U, o[1] + r[:, 1].mean() * U))
    H = json.load(open(os.path.join(R, 'routes/cities/longvalley-heroes.json')))

    def coords(v, out):
        if isinstance(v, dict):
            for w in v.values(): coords(w, out)
        elif isinstance(v, list):
            if len(v) >= 2 and all(isinstance(t, (int, float)) for t in v[:2]) and 44.2 < v[0] < 44.45 and -3.6 < v[1] < -3.3: out.append((v[0], v[1]))
            else:
                for w in v: coords(w, out)
    for L in H['landmarks']:
        for k, v in L.items():
            if k in ('label', 'model') or (L['model'], k) in EXCL: continue
            if L['model'] == 'lv_country' and k == 'items':   # (each piece's first spot: the builder's usual choice)
                for it in v: pts.append(tuple(it['p'][0]))
                continue
            coords(v, pts)
    for e in edges.values():
        for a, b in e['bridges']:
            for i in range(a, b + 1, 3): pts.append((e['lat'][i], e['lon'][i]))
    P = np.array(pts); px, py = xy(P[:, 0], P[:, 1])
    return G, edges, xy, cKDTree(np.c_[px, py])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--gaps', type=int, default=8); a = ap.parse_args()
    G, edges, xy, T = load()
    bad, gaps = [], []
    print(f"{'ride':22s} {'km':>6s}  empty   longest")
    for p in G['presets']:
        L, N = [], []
        for s in p['path']:
            e = edges[s[:-1]]; la, lo = e['lat'], e['lon']
            if s[-1] == '-': la, lo = la[::-1], lo[::-1]
            L += list(zip(la, lo)); N += [e['name']] * len(la)
        LL = np.array(L); x, y = xy(LL[:, 0], LL[:, 1])
        d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
        tgt = np.arange(0, d[-1], STEP_M); idx = np.searchsorted(d, tgt).clip(0, len(d) - 1)
        empty = T.query(np.c_[x[idx], y[idx]])[0] > NEAR_M
        longest, k = 0, 0
        while k < len(tgt):
            if not empty[k]: k += 1; continue
            j = k
            while j + 1 < len(tgt) and empty[j + 1]: j += 1
            ln = tgt[j] - tgt[k] + STEP_M; longest = max(longest, ln)
            if ln >= 800: gaps.append((ln, p['id'], tgt[k] / 1000, sorted({N[i] for i in idx[k:j + 1]})))
            k = j + 1
        desert = any(w in p['id'] for w in DESERT)
        lim, glim = (LIMIT_DESERT, GAP_DESERT_M) if desert else (LIMIT, GAP_M)
        ok = empty.mean() <= lim and longest <= glim
        if not ok: bad.append(p['id'])
        print(f"{p['id']:22s} {d[-1] / 1000:6.1f}  {empty.mean() * 100:4.0f} %  {longest / 1000:4.1f} km {'' if ok else '  ✗'}")
    print('\nlongest empty stretches:')
    for ln, rid, at, roads in sorted(gaps, reverse=True)[:a.gaps]:
        print(f"  {rid:22s} at {at:5.1f} km  {ln / 1000:4.1f} km  {', '.join(roads[:3])}")
    if bad: print(f"\n✗ past the limits: {', '.join(bad)}"); sys.exit(1)
    print('\n✓ every ride within its limits')


if __name__ == '__main__':
    main()
