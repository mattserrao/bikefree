#!/usr/bin/env python3
"""[kigali treatment, 25 Dec 2026] The land of Kigali, on the built grid: streets level between their houses and the banks behind them no steeper than a garden wall can hold; the dome on a level terrace and the crests before it lowered (at most 12 m), so that it stands over the
avenue; a lake in the bend by the golf course; and the hills across the valleys as the eye remembers them, 100 to 250 m higher and near enough to carry lights (the owner's choice, "larger and closer").
  python3 tools/build_terrain_grid.py kigali && python3 tools/kigali/ground.py      (once on a freshly built grid: it refuses to do it twice; the land beyond the grid, which phones draw, from tools/far_terrain_route.py kigali)"""
import base64, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from citylib.grid_edit import Grid
from kigali import ROOT, VIEWS, way
NOTE = 'tools/kigali/ground.py'
ease = lambda k: (lambda q: q * q * (3 - 2 * q))(np.clip(k, 0, 1))
DOME, TERRACE, REACH = (-1.9542, 30.0930), 1499.0, 98.      # the Convention Centre: where, how high its floor, how far that is level
# hills across the valleys: [lat, lon, top m, long half-axis m, short one, the long one's compass bearing]
HILLS = [(-1.9470, 30.0560, 1735, 1500, 900, 20), (-1.9660, 30.0220, 2090, 3000, 2100, 150), (-1.9150, 30.0590, 1735, 1500, 900, 40), (-1.8980, 30.1090, 1740, 1700, 1000, 100), (-1.9400, 30.1310, 1700, 1500, 900, 10), (-1.9930, 30.0900, 1800, 1900, 1100, 80), (-1.9250, 30.0350, 1850, 1700, 1100, 30)]
LAKE = dict(m=5900, lat=-84, along=300, out=66, level=1387.4)      # in the bend at the bottom of the valley, left of the road
EYES = [*range(4460, 5060, 60), *range(8640, 10060, 50), *range(14240, 15620, 50)]      # from where the dome is looked at


def noise(x, y, wave, seed): r = np.random.default_rng(seed); o = 0; [o := o + np.sin((x * math.cos(a) + y * math.sin(a)) * 6.283 / (wave * k) + p) for a, p, k in zip(r.uniform(0, 6.28, 6), r.uniform(0, 6.28, 6), r.uniform(.7, 1.6, 6))]; return o / 3.


def hills(h, W, x, y, r):
    o = np.array(h, float)
    for la, lo, top, a, b, deg in HILLS:
        X, Y = W.local(la, lo); t = math.radians(deg); dx, dy = x - X, y - Y; u, v = dx * math.sin(t) + dy * math.cos(t), dx * math.cos(t) - dy * math.sin(t); g = np.arctan2(v / b, u / a); q = np.hypot(u / a, v / b) / (1 + .16 * np.sin(3 * g + deg) + .09 * np.sin(7 * g + 2 * deg)); k = np.exp(-(q * 1.18) ** 2.1); want = 1385 + (top - 1385) * k + 9 * noise(x, y, 420, int(deg) + 5) * k
        o = np.where(q < 1.9, np.maximum(o, o + (want - o) * ease((r - 520) / 620)), o)
    return o


def lake(W, m, lat): return np.hypot((m - LAKE['m']) / LAKE['along'], (lat - LAKE['lat']) / LAKE['out']) + .08 * np.sin(m / 31.) + .05 * np.sin(m / 13. + lat / 17.)


def main():
    path = os.path.join(ROOT, 'routes/scenes/kigali-terrain.grid.bin.gz'); G = Grid(path); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already done: start from the built grid'
    W = way(); DX, DY = W.local(*DOME); eyes = [(*W.xy(m), W.ele(m) + 2.2) for m in EYES]
    def fn(h, la, lo):
        s = np.shape(h); o = np.array(h, float).ravel(); la, lo = (np.broadcast_to(v, s).ravel() for v in (la, lo)); x, y = W.local(la, lo); r, m, lat, road = W.near(la, lo); o = np.maximum(o, 1330)      # (the survey has a hole down to the sea in one corner)
        # the street: level out to the back of the pavement and a house's front, then a bank
        flat = np.where((m > 12860) & (m < 13980), 11., np.where((m > 4420) & (m < 6600), 10., 19.)); b = np.maximum(0, r - flat); up = np.where((m > 12860) & (m < 13980), .62, .42); o = np.where(r < 700, np.clip(o, road - .35 - b * .55, road - .35 + b * up + np.maximum(0, b - 60) * 1.2), o); o = np.where(r < 700, np.minimum(o, np.maximum(road - .35 + b * up, o * 0 - 1e9) + np.maximum(0, r - 90) * 3), o)
        # the market square, left of km 2.2
        k = (lat < 0) * ease((74 + lat) / 20) * ease((108 - np.abs(m - 2270)) / 16) * (r < 90); o = o + (road - .30 - o) * k
        # the places where one looks out: the land falls from behind the low wall
        for a, b, sd, *_ in VIEWS: k = ease((m - a + 34) / 34) * ease((b + 34 - m) / 34) * (lat * sd > 0) * ease((190 - r) / 60) * ease((r - 6.2) / 3); o = o + (np.maximum(np.minimum(o, road - .7 - np.maximum(0, r - 9) * .13), o - 16) - o) * k
        # what stands between the eye and the dome
        d = np.hypot(x - DX, y - DY); cut = np.array(o)
        for X, Y, e in eyes:
            L = math.hypot(DX - X, DY - Y); ux, uy = (DX - X) / L, (DY - Y) / L; t = (x - X) * ux + (y - Y) * uy; w = np.abs((x - X) * -uy + (y - Y) * ux); half = 8 + t / L * 78
            line = e + (TERRACE + 9 - e) * t / L - 4.5; on = (t > 16) & (t < L - 40) & (w < half * 1.35); cut = np.where(on, np.minimum(cut, o + (np.minimum(o, line) - o) * ease((half * 1.35 - w) / (half * .35))), cut)
        most = np.where(d < 520, 26., 12.); cut = np.maximum(cut, o - most); cut = np.where(r < 26, np.maximum(cut, np.minimum(o, road - .4)), cut); o = cut
        # its terrace
        k = ease((REACH + 52 - d) / 52) * ease((r - 17) / 16); o = o + (TERRACE - o) * k
        o = hills(o, W, x, y, r)
        q = lake(W, m, lat); on = (r < 260) & (lat < -13) & (np.abs(m - LAKE['m']) < 460); bed = np.where(q < 1, LAKE['level'] - 4.5 * np.maximum(0, 1 - q) ** .5 - .5, LAKE['level'] + .35 + (q - 1) * 9); k = ease((1.5 - q) / .3) * ease((-lat - 13) / 7); o = np.where(on, o + (bed - o) * k, o)
        return o.reshape(s)
    G.each(fn); H = G.H; L = H['lakes']; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = H['north'] - J / (L['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + I / (L['nx'] - 1) * (H['east'] - H['west']); r, m, lat, _ = (np.asarray(q).reshape(J.shape) for q in W.near(la, lo))
    wet = (r < 200) & (lat < -13) & (np.abs(m - LAKE['m']) < 460) & (lake(W, m, lat) < 1.16); c = W.at(LAKE['m'], LAKE['lat']); a = np.where(wet, 1, 0).ravel(); cutat = np.r_[0, np.flatnonzero(np.diff(a)) + 1, len(a)]; L['rle'] = [int(q) for p, e in zip(cutat[:-1], cutat[1:]) for q in (a[p], e - p)]
    L['list'] = [{'id': 1, 'level': LAKE['level'], 'areaHa': round(float(wet.sum()) * L['cellM'] ** 2 / 1e4, 1), 'lat': c[0], 'lon': c[1]}]; print('lake', L['list']); G.save(NOTE); far(W)


def far(W):
    """the same hills in the land beyond the grid"""
    p = os.path.join(ROOT, 'routes/scenes/kigali-far.json'); d = json.load(open(p)); assert NOTE not in d.get('edits', []), 'the far land has it already'
    n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] - Z / 110740; lo = d['center'][1] + X / (111320 * np.cos(np.radians(d['center'][0]))); x, y = W.local(la, lo); r = W.near(la, lo)[0]
    o = np.maximum(hills(h.ravel(), W, x.ravel(), y.ravel(), np.ravel(r)).reshape(n, n), 1300); base = float(np.floor(o.min())); d['base'] = base; d['h'] = base64.b64encode(np.clip(np.round(o - base), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(p, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
