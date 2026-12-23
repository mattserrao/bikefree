#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] Where the South Side's hills are lived on, and where its streets have a gap: read off the map once, kept beside this file (southside_sites.json) for southside.py.
  python3 tools/pghoakland/southside_sites.py      needs the map's caches (tools/.cache/osm-pghoakland, open-pghoakland: tools/fetch_osm_corridor.py, fetch_open_landdata.py) and the built terrain
hills: the real houses beyond the mapped streets, on ground the rider can see: [model, east m, up m (over the sea), south m, turn degrees] from the road at `at`; lamps: street lamps on their streets.
gaps: [from, to, side, front m from the road's middle] where no house stands at the pavement. cross: [metre, side] where a street leaves. tracks: the inclines' lamps."""
import gzip, json, math, os, re, struct
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = lambda *a: os.path.join(ROOT, *a); OUT = P('tools/pghoakland/southside_sites.json')
AT = 16750; ML = 111320


def bftg(f):
    b = gzip.open(P(f)).read(); n = struct.unpack('<I', b[4:8])[0]; return json.loads(b[8:8 + n]), b[8 + n + (4 - (8 + n) % 4) % 4:]
def bil(A, j, i):
    i, j = np.clip(i, 0, A.shape[1] - 1.001), np.clip(j, 0, A.shape[0] - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; return (A[b, a] * (1 - u) + A[b, a + 1] * u) * (1 - v) + (A[b + 1, a] * (1 - u) + A[b + 1, a + 1] * u) * v
class Map:
    def __init__(s):
        G = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(P('routes/parks/pghoakland.gpx')).read())]); s.la0, s.lo0 = G[:, 0].min() / 2 + G[:, 0].max() / 2, G[:, 1].min() / 2 + G[:, 1].max() / 2; s.mo = ML * math.cos(math.radians(s.la0))
        s.R = np.stack(s.xy(G[:, 0], G[:, 1]), 1); la, lo = np.radians(G).T; h = np.sin(np.diff(la) / 2) ** 2 + np.cos(la[:-1]) * np.cos(la[1:]) * np.sin(np.diff(lo) / 2) ** 2; s.D = np.concatenate([[0], np.cumsum(2 * 6371000 * np.arcsin(np.sqrt(h)))])
        T, B = bftg('routes/scenes/pghoakland-terrain.grid.bin.gz'); s.T = T; F, C = T['fine'], T['coarse']; s.ny, s.nx = F['ny'], F['nx']
        rows = lambda o, sh: (np.cumsum(np.frombuffer(B[o['h']['$bin'][0]:sum(o['h']['$bin'])], '<u2').reshape(sh).astype(np.int64), -1) & 0xFFFF) * T['scale'] + T['base']
        s.H = bil(rows(C, (C['ny'], C['nx'])), *np.meshgrid(np.arange(s.ny) / C['step'], np.arange(s.nx) / C['step'], indexing='ij')); k = round((F['h']['$bin'][1] // 2 // len(F['blocks'])) ** .5)
        for b, h in zip(F['blocks'], rows(F, (len(F['blocks']), k, k))): j, i = divmod(b, F['bnx']); w = s.H[j * F['block']:j * F['block'] + k, i * F['block']:i * F['block'] + k]; w[:] = h[:w.shape[0], :w.shape[1]]
    def xy(s, la, lo): return (np.asarray(lo) - s.lo0) * s.mo, (s.la0 - np.asarray(la)) * ML
    def pt(s, m, lat): x, z = (np.interp(m, s.D, s.R[:, k]) for k in (0, 1)); a, b = (np.interp(m + 4, s.D, s.R[:, k]) - np.interp(m - 4, s.D, s.R[:, k]) for k in (0, 1)); L = np.hypot(a, b) + 1e-9; return x - b / L * lat, z + a / L * lat
    def ground(s, x, z): la, lo = s.la0 - np.asarray(z) / ML, s.lo0 + np.asarray(x) / s.mo; T = s.T; return bil(s.H, (T['north'] - la) / (T['north'] - T['south']) * (s.ny - 1), (lo - T['west']) / (T['east'] - T['west']) * (s.nx - 1))
def inside(x, z, p):
    c, j = False, len(p) - 1
    for i in range(len(p)):
        (a, b), (d, e) = p[i], p[j]
        if (b > z) != (e > z) and x < (d - a) * (z - b) / (e - b) + a: c = not c
        j = i
    return c


def main():
    from pittsburgh_oakland_road import streets
    ST, DECKS = streets(); B = dict(zip(('clemente', 'warhol', 'forbes', 'schenley', 'hotmetal', 'smithfield'), DECKS)); M = Map(); rng = np.random.default_rng(5)
    near = [(float(x), float(z), np.array(b[2]).reshape(-1, 2) / 10) for b in bftg('routes/scenes/pghoakland-places.bin.gz')[0]['buildings'] for x, z in [M.xy(b[0], b[1])]]; N2 = np.array([(x, z) for x, z, _ in near])
    streets_ = [(q['pts'], q.get('name', '')) for q in json.load(open(P('tools/.cache/open-pghoakland/osm-streets.json')))['streets'] if q['kind'] == 'street']; F = json.load(open(P('tools/.cache/osm-pghoakland/features.json')))
    # ---- the hills: every mapped house from 235 m up, past the ones the city draws, that some part of my stretch can see
    eyes = np.concatenate([np.arange(3800, 6300, 110), np.arange(12600, 18600, 110)]); ex, ez = M.pt(eyes, 0); ey = M.ground(ex, ez) + 3; ey[(eyes > B['hotmetal'][0]) & (eyes < B['hotmetal'][1])] = 236; ey[eyes > B['smithfield'][0]] = 236
    def seen(x, z, y):
        d = np.hypot(ex - x, ez - z); best = 0
        for i in np.argsort(d)[:44:2]:
            if d[i] > 1500: break
            t = np.linspace(.04, .97, 26); best += bool(np.all(M.ground(ex[i] + (x - ex[i]) * t, ez[i] + (z - ez[i]) * t) < ey[i] + (y - ey[i]) * t))
        return best
    ox, oz = (float(v) for v in M.pt(AT, 0)); houses = []
    for b in F['buildings']:
        g = np.array(b['ring']); x, z = M.xy(g[:, 0], g[:, 1]); q = np.stack([x, z], 1)[:-1]; A = abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2; cx, cz = q.mean(0)
        if not 38 < A < 520: continue
        d = np.hypot(M.R[:, 0] - cx, M.R[:, 1] - cz).min(); y = float(M.ground(cx, cz))
        if d < 90 or d > 1350 or y < 233 or np.hypot(N2[:, 0] - cx, N2[:, 1] - cz).min() < 11: continue
        n = seen(cx, cz, y + 6)
        if not n: continue
        e = np.roll(q, -1, 0) - q; k = np.hypot(*e.T).argmax(); u = e[k] / np.hypot(*e[k]); p, r = q @ u, q @ [-u[1], u[0]]; long = np.ptp(p) >= np.ptp(r); v = u if long else np.array([-u[1], u[0]]); houses.append((n, d, float(cx), y, float(cz), math.degrees(math.atan2(-v[0], -v[1])), A))
    houses.sort(key=lambda h: (h[1] > 700) * 1 - min(h[0], 6) * .1 + rng.random() * .5); keep, taken = [], {}
    for h in houses:      # (one to a plot: a terrace of the map is many outlines)
        c = (round(h[2] / 9), round(h[4] / 9))
        if any((c[0] + i, c[1] + j) in taken for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0) and abs(i) + abs(j) < 2) and rng.random() < .7 or c in taken: continue
        taken[c] = 1; keep.append(h)
        if len(keep) >= 1900: break
    hills = [[(5 if h[6] > 190 else int(rng.integers(5))), round(h[2] - ox, 1), round(h[3] - .3, 1), round(h[4] - oz, 1), round(h[5])] for h in keep]
    lamps, last = [], []
    for p, _ in streets_ + [(l['pts'], '') for l in F['lines'] if l['tags'].get('highway') in ('residential', 'tertiary', 'secondary', 'unclassified')]:
        x, z = M.xy(*np.array(p).T); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
        for s in np.arange(20, L[-1], 48):
            a, c = float(np.interp(s, L, x)), float(np.interp(s, L, z)); y = float(M.ground(a, c)); d = np.hypot(M.R[:, 0] - a, M.R[:, 1] - c).min()
            if y < 233 or not 60 < d < 1300 or any(math.hypot(a - i, c - j) < 30 for i, j in last) or not seen(a, c, y + 7): continue
            last.append((a, c)); lamps.append([round(a - ox, 1), round(y, 1), round(c - oz, 1)])
    # ---- both inclines' tracks, a lamp each side every 9 m of the climb (the cars run on the straight line from end to end)
    tracks = []
    for q in json.load(open(P('tools/sources/pittsburgh-places.json')))['inclines']:
        (x0, x1), (z0, z1) = M.xy(*np.array([q['path'][0], q['path'][-1]]).T); y0, y1 = float(M.ground(x0, z0)), float(M.ground(x1, z1)); L = math.hypot(x1 - x0, z1 - z0); n = int(math.hypot(L, y1 - y0) / 9)
        tracks += [[round(x0 + (x1 - x0) * i / n - (z1 - z0) / L * o - ox, 1), round(y0 + (y1 - y0) * i / n, 1), round(z0 + (z1 - z0) * i / n + (x1 - x0) / L * o - oz, 1)] for i in range(n + 1) for o in (-2.6, 6.8)]
    # ---- the streets: gaps in the fronts, and where a side street leaves
    SG = np.concatenate([np.concatenate([a[:-1], a[1:]], 1) for p, _ in streets_ for a in [np.stack(M.xy(*np.array(p).T), 1)]]); V = SG[:, 2:] - SG[:, :2]
    def lane(x, z): t = np.clip(((x - SG[:, 0]) * V[:, 0] + (z - SG[:, 1]) * V[:, 1]) / ((V ** 2).sum(1) + 1e-9), 0, 1); return np.hypot(SG[:, 0] + V[:, 0] * t - x, SG[:, 1] + V[:, 1] * t - z).min()
    polys = [(x, z, p + [x, z], np.abs(p).max() * 1.5) for x, z, p in near]; built = lambda x, z: any(abs(q[0] - x) < q[3] and abs(q[1] - z) < q[3] and inside(x, z, q[2]) for q in polys); gaps, cross = [], []
    e = ST['East Carson Street'][0]; b = ST['Bates Street'][0]
    for a, c, l, r, wl, wr in ((3716, 6290, 6.2, 5, 2.8, 2.8), (b - 150, b + 420, 5.6, 3.95, 2.4, 2.4), (b + 420, B['hotmetal'][0] - 10, 5.8, 5.8, 1.8, 1.8), (B['hotmetal'][1] + 8, e, 5.8, 5.8, 3.4, 3.4), (e, 17300, 6.6, 6.6, 3.6, 3.6), (17300, B['smithfield'][0] - 40, 6.2, 6.2, 3, 3)):
        for sd, h in ((-1, l + wl), (1, r + wr)):
            f, run, way = round(h + 1.2, 1), None, None
            for s in range(int(a), int(c) + 2, 1):
                X = [(float(x), float(z)) for q in (h + 4, h + 9, h + 14) for x, z in [M.pt(s, sd * q)]]; w = lane(*X[1]) < 5.5; free = s < c - 1 and not w and not any(built(*q) for q in X)
                if w and way is None: way = s
                if not w and way is not None: cross += [[round((way + s) / 2), sd]] if 4 < s - way < 34 else []; way = None
                if free and run is None: run = s
                if run is not None and (not free or s - run >= 40 and (a > b or s > 5660)):
                    if s - run >= 7: y = float(np.mean([M.ground(*M.pt(q, sd * (h + 13))) - M.ground(*M.pt(q, 0)) for q in (run + 2, (run + s) / 2, s - 2)])); gaps.append([run, s, sd, f, round(y, 1)])
                    run = s if free else None
    json.dump({'at': AT, 'hills': hills, 'lamps': lamps, 'tracks': tracks, 'gaps': gaps, 'cross': cross}, open(OUT, 'w'), separators=(',', ':')); print(len(houses), 'houses seen,', len(hills), 'kept,', len(lamps), 'lamps,', len(gaps), 'gaps,', sum(g[1] - g[0] for g in gaps), 'm,', len(cross), 'side streets'); return gaps, cross


if __name__ == '__main__':
    import sys
    sys.path.insert(0, P('tools')); g, c = main(); [print(*q) for q in g]; print(c)
