#!/usr/bin/env python3
"""Any graph map — the rides' empty stretches (11 Dec 2026; generalised from tools/longvalley/qc_emptiness.py, the
Long Valley variety audit's measure): for each preset ride, the share of its length with nothing — no building, no
landmark piece, no bridge — within 150 m of the road, and its longest empty stretches.

    python3 tools/qc_emptiness.py --map outwest           # the table, the longest gaps; exit 1 past the limits
    python3 tools/qc_emptiness.py --map pgh --gaps 20     # more of the gaps
    python3 tools/qc_emptiness.py --all                   # every map in tools/qc_emptiness.json (exit 1 if any fails)
    npm run qc:emptiness -- --map skan

Limits per map in tools/qc_emptiness.json (so a later map change can't quietly empty a stretch again): `limit` (share
empty) and `gapM` (longest empty stretch), with looser `open` limits for the rides left open on purpose (ride ids
containing one of `openRides`). `exclude`: [model, key] pairs of a landmark's data that are atmospherics or ground
(mist, birds, the road's own lines…) and don't count as something. Reads the built map: routes/cities/<id>.json,
-city.json and its tiles, -heroes.json. Route scenes (one fixed route) aren't measured here.
"""
import argparse, base64, glob, json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NEAR_M, STEP_M = 150, 50
CFG_PATH = os.path.join(R, 'tools', 'qc_emptiness.json')
SET_PIECES = ('lv_country', 'ow_country')   # (the countryside kits: each item's first spot, the builder's usual choice)


def config(map_id):
    C = json.load(open(CFG_PATH))
    m = {**C['default'], **C['maps'].get(map_id, {})}
    m['exclude'] = {tuple(p) for p in m.get('exclude', [])}
    return m


def load(map_id, cfg, skip_models=()):
    G = json.load(open(os.path.join(R, f'routes/cities/{map_id}.json')))
    lat0, lon0 = G['origin']['lat'], G['origin']['lon']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    xy = lambda la, lo: ((np.asarray(lo) - lon0) * kx, (np.asarray(la) - lat0) * ky)
    kl, ke = G['unit']['latlon'], G['unit']['ele']
    edges = {}
    for e in G['edges']:
        edges[e['id']] = dict(name=e['name'], lat=np.cumsum(e['lat']) * kl, lon=np.cumsum(e['lon']) * kl, ele=np.cumsum(e['ele']) * ke, bridges=e.get('bridges', []))
    # (the map's extent, 0.1° round its ways: a landmark's numbers inside it are places)
    la_all = np.concatenate([e['lat'] for e in edges.values()]); lo_all = np.concatenate([e['lon'] for e in edges.values()])
    box = (la_all.min() - .1, la_all.max() + .1, lo_all.min() - .1, lo_all.max() + .1)
    pts = []
    city = os.path.join(R, G.get('cityData') or f'routes/cities/{map_id}-city.json')
    if os.path.exists(city):
        C = json.load(open(city))
        o, U = C['origin'], C['unit']
        for f in glob.glob(os.path.join(R, f'routes/cities/{map_id}-city/*.json')):
            B = json.load(open(f)).get('buildings')
            if not B or not B.get('count'): continue
            st = np.frombuffer(base64.b64decode(B['starts']), np.uint32) if B['starts'] else np.zeros(0, np.uint32)
            q = (np.frombuffer(base64.b64decode(B['xy']), np.int16) if B['xy'] else np.zeros(0, np.int16)).reshape(-1, 2)
            for k in range(B['count']):
                r = q[st[k]:st[k + 1]]; pts.append((o[0] + r[:, 0].mean() * U, o[1] + r[:, 1].mean() * U))

    def coords(v, out):
        if isinstance(v, dict):
            for w in v.values(): coords(w, out)
        elif isinstance(v, list):
            if len(v) >= 2 and all(isinstance(t, (int, float)) for t in v[:2]) and box[0] < v[0] < box[1] and box[2] < v[1] < box[3]: out.append((v[0], v[1]))
            else:
                for w in v: coords(w, out)
    heroes = os.path.join(R, G.get('heroes') or f'routes/cities/{map_id}-heroes.json')
    if os.path.exists(heroes):
        H = json.load(open(heroes))
        for b in H.get('buildings', []):
            if b.get('ring'): coords(b['ring'][:1], pts)
        for L in H.get('landmarks', []):
            for k, v in L.items():
                if L['model'] in skip_models: break
                if k in ('label', 'model', 'note') or (L['model'], k) in cfg['exclude']: continue
                if L['model'] in SET_PIECES and k == 'items':   # (fill: false — fences, mailboxes, kiosks — aren't a place)
                    for it in v:
                        if it.get('fill', True): pts.append(tuple(it['p'][0]))
                    continue
                coords(v, pts)
    for f in cfg.get('extra', []):   # (a map's other landmark files: PGH's landmarks and dressing)
        p = os.path.join(R, f)
        if os.path.exists(p): coords(json.load(open(p)), pts)
    for e in edges.values():
        for a, b in e['bridges']:
            for i in range(a, b + 1, 3): pts.append((e['lat'][i], e['lon'][i]))
    P = np.array(pts) if pts else np.zeros((1, 2)) + 90
    px, py = xy(P[:, 0], P[:, 1])
    return G, edges, xy, cKDTree(np.c_[px, py]), len(pts)


def ride_paths(G, edges):
    for p in G['presets']:
        L, N = [], []
        for s in p['path']:
            e = edges[s[:-1]]; la, lo = e['lat'], e['lon']
            if s[-1] == '-': la, lo = la[::-1], lo[::-1]
            L += list(zip(la, lo)); N += [e['name']] * len(la)
        yield p, np.array(L), N


def measure(map_id, gaps_n=8, quiet=False):
    """The map's table; returns (rows, bad): rows [(id, km, empty share, longest m, ok)], bad [ride ids past the limits]."""
    cfg = config(map_id)
    G, edges, xy, T, npts = load(map_id, cfg)
    bad, gaps, rows = [], [], []
    out = (lambda *a: None) if quiet else print
    out(f"{map_id}: {npts} things (buildings, landmark pieces, bridges); limits {cfg['limit'] * 100:.0f} % / {cfg['gapM'] / 1000:.1f} km"
        + (f", open rides ({', '.join(cfg['openRides'])}) {cfg['openLimit'] * 100:.0f} % / {cfg['openGapM'] / 1000:.1f} km" if cfg.get('openRides') else ''))
    out(f"{'ride':24s} {'km':>6s}  empty   longest")
    for p, LL, N in ride_paths(G, edges):
        x, y = xy(LL[:, 0], LL[:, 1])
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
        is_open = any(w in p['id'] for w in cfg.get('openRides', []))
        lim, glim = (cfg['openLimit'], cfg['openGapM']) if is_open else (cfg['limit'], cfg['gapM'])
        ok = bool(empty.mean() <= lim and longest <= glim)
        if not ok: bad.append(p['id'])
        rows.append((p['id'], d[-1] / 1000, float(empty.mean()), longest, ok))
        out(f"{p['id']:24s} {d[-1] / 1000:6.1f}  {empty.mean() * 100:4.0f} %  {longest / 1000:4.1f} km {'' if ok else '  ✗'}")
    out('\nlongest empty stretches:')
    for ln, rid, at, roads in sorted(gaps, reverse=True)[:gaps_n]:
        out(f"  {rid:24s} at {at:5.1f} km  {ln / 1000:4.1f} km  {', '.join(roads[:3])}")
    return rows, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--map', default=None); ap.add_argument('--all', action='store_true'); ap.add_argument('--gaps', type=int, default=8)
    a = ap.parse_args()
    maps = list(json.load(open(CFG_PATH))['maps']) if a.all or not a.map else [a.map]
    failed = []
    for m in maps:
        _, bad = measure(m, a.gaps)
        if bad: print(f"\n✗ {m}: past the limits: {', '.join(bad)}\n"); failed.append(m)
        else: print(f'\n✓ {m}: every ride within its limits\n')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
