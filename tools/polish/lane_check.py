#!/usr/bin/env python3
"""[london treatment, 23 Dec 2026] Does anything of a street kit stand in the ridden lane? For any route with scene "street": place_check.py reads only the list "place"; this one reads street.items and the resting place of drawbridges, takes every model's own triangles and
looks for what comes within HALF m of the road's middle, on any pass, between .35 and 4 m over it. What lies flat, hangs higher or only borders the road is left out. A thing without its own height ("y") is taken to stand on the road's level.
  python3 tools/polish/lane_check.py london [--half 3.2] [--full]      exit code 1 when something is found
--full [toolbox review, 1 Jan 2027]: "street" and "roadKit" on every route, also what is set down by "ll" on the map (without "y" it is taken to stand on the level of the road nearest to it). Without it a roadKit is read only
on the routes whose own marker is named below, so that an older route's numbers stay what they were: a new route needs no marker, it is checked with --full."""
import base64, itertools, json, math, os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R_ = 6378137 * math.pi / 180


def corners(L):
    n = L['n']; un = lambda k, t: np.frombuffer(base64.b64decode(L[k]), t)
    p = un('p', np.int16).reshape(n, 4)[:, :3] if 'p' in L else np.cumsum(un('q', np.int16).reshape(3, n).T.astype(np.int64), 0).astype(np.int16)
    i = un('i', np.uint16) if 'i' in L else np.cumsum(un('j', np.uint16).astype(np.int64)).astype(np.uint16)
    return p.astype(float) / L['s'], i.astype(int).reshape(-1, 3)


def main():
    full = '--full' in sys.argv; rid = [a for a in sys.argv[1:] if a != '--full'][0]; half = float(sys.argv[sys.argv.index('--half') + 1]) if '--half' in sys.argv else 3.2; S = json.load(open(os.path.join(ROOT, f'routes/scenes/{rid}.json'))); T = S.get('street') or (S.get('roadKit') if S.get('zipLine') or S.get('grandTrees') or S.get('terraceDance') or S.get('iceBreaks') or S.get('phantomShip') or S.get('mailCoach') else None)      # (a country road's kit too: jebeljais)
    sets = [S[k] for k in ('street', 'roadKit') if S.get(k)] if full else [T] if T else []
    if not sets: print(f'{rid}: no street kit'); return 0
    def kit(T):
        K = {}
        for f in [T.get('kit') or 'models/nippon/tokyo-street.json', *T.get('kits', [])]: K.update(json.load(open(os.path.join(ROOT, f)))['assets'])
        return K
    G = np.array([[float(v) for v in m] for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(os.path.join(ROOT, f'routes/parks/{rid}.gpx')).read())])
    la0, lo0 = [(G[:, i].min() + G[:, i].max()) / 2 for i in (0, 1)]; kx = R_ * math.cos(math.radians(la0)); X = np.stack([(G[:, 1] - lo0) * kx, -(G[:, 0] - la0) * R_], 1); D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(X, axis=0).T))])
    s = np.arange(0, D[-1], 1.0); Q = np.stack([np.interp(s, D, X[:, 0]), np.interp(s, D, X[:, 1])], 1); E = np.interp(s, D, G[:, 2]); hw, found = half, {}
    way = lambda m: (lambda v: v / (np.hypot(*v) + 1e-9))(np.array([np.interp(m + 5, D, X[:, k]) - np.interp(m - 5, D, X[:, k]) for k in (0, 1)]))
    for q, K, mesh in itertools.chain.from_iterable(((q, K, mesh) for q in T.get('items', [])) for T, K, mesh in [(T, kit(T), {}) for T in sets]):
        by = full and 'll' in q      # (by its place on the map: the metre is that of the road nearest to it)
        if by: c = np.array([(q['ll'][1] - lo0) * kx, -(q['ll'][0] - la0) * R_]); q = {**q, 'atM': q.get('atM', float(s[np.hypot(*(Q - c).T).argmin()]))}
        if q['asset'] not in K or 'atM' not in q: continue      # ([capepoint treatment] a thing placed by "ll" has no metre of the ride)
        if q['asset'] not in mesh: mesh[q['asset']] = corners(K[q['asset']][0])
        P, I = mesh[q['asset']]; k = q.get('scale', 1); m = q['atM']; u = way(m); r = np.array([-u[1], u[0]]); sd = -1 if q.get('side') == 'left' else 1
        if by: pass
        elif 'xz' in q: c = np.array(q['xz'], float)
        elif q.get('lat') is not None: c = np.array([np.interp(m, D, X[:, j]) for j in (0, 1)]) + r * sd * q['lat']
        else: continue
        near = np.hypot(*(Q - c).T); reach = float(np.abs(P[:, [0, 2]]).max()) * k * 1.5 + hw
        if near.min() > reach: continue
        f = -r * sd if q.get('face', 'road') == 'road' else r * sd if full and q['face'] == 'away' else u; yaw = q['yaw'] if 'yaw' in q else math.degrees(math.atan2(-f[0], -f[1])) + q.get('rot', 0); a = math.radians(yaw); W = P * k; x, z = W[:, 0] * math.cos(a) + W[:, 2] * math.sin(a) + c[0], W[:, 2] * math.cos(a) - W[:, 0] * math.sin(a) + c[1]; y = W[:, 1] + (q['y'] if 'y' in q else float(E[near.argmin()] if by else np.interp(m, D, G[:, 2])) + q.get('up', 0))
        V = np.stack([x, y, z], 1)[I]; pick = near < reach; Qn, En, sn = Q[pick], E[pick], s[pick]
        size = np.linalg.norm(V.max(1) - V.min(1), axis=1); n = np.clip(np.ceil(size / 1.2), 1, 40).astype(int)      # (points all over each triangle, about a metre apart)
        pts = [V.mean(1)]
        for j in np.unique(n):
            if j < 2: continue
            t = V[n == j]; pts += [(t[:, 0] * (1 - b - c2) + t[:, 1] * b + t[:, 2] * c2) for b in np.linspace(0, 1, j + 1) for c2 in np.linspace(0, 1 - b, max(1, int(round(j * (1 - b))) + 1))]
        A = np.concatenate(pts)
        for lo in range(0, len(A), 4000):
            B = A[lo:lo + 4000]; d = np.hypot(B[:, None, 0] - Qn[None, :, 0], B[:, None, 2] - Qn[None, :, 1]); i = d.argmin(1); h = B[:, 1] - En[i]; bad = (d[np.arange(len(B)), i] < hw) & (h > .35) & (h < 4)
            for m_, l, g in zip(sn[i[bad]], d[np.arange(len(B)), i][bad], h[bad]):
                key = (q['asset'], round(q['atM']), int(m_ // 40)); o = found.get(key); found[key] = (min(o[0], l), min(o[1], m_), max(o[2], m_)) if o else (l, m_, m_)
    for (n, at, _), (l, a, b) in sorted(found.items(), key=lambda v: v[1][1]): print(f'km {a / 1000:6.2f}–{b / 1000:.2f}  IN THE LANE  {n:18} (placed at {at} m)  {l:.1f} m from the middle')
    print(f'{rid}: {sum(len(T.get("items", [])) for T in sets)} street things, {len(found)} in the lane'); return 1 if found else 0


if __name__ == '__main__': sys.exit(main())
