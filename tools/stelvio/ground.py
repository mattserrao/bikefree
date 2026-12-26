#!/usr/bin/env python3
"""Shapes the land once, after tools/build_terrain_grid.py stelvio and tools/far_terrain_route.py stelvio: the Ortler stood at the head of the Trafoi valley, four kilometres nearer than in life; the ridges before it let down; the old one behind it lowered;
the streams' beds; the falling side of the upper bends cut back to a terrace wall's foot (wall.py); level ground where houses and people stand.
  python3 tools/stelvio/ground.py      (refuses to do it twice: git checkout origin/main -- the grid, the far file and the places first)"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stelvio import bends, ortler, way, water
from citylib.grid_edit import Grid
from scipy.spatial import cKDTree
ROOT = way.ROOT; NOTE = 'tools/stelvio/ground.py'; K, KX = way.K, way.KX; GRID, FAR = (os.path.join(ROOT, 'routes/scenes', n) for n in ('stelvio-terrain.grid.bin.gz', 'stelvio-far.json'))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
PEAK = ortler.PEAK
OLD = (46.5086, 10.5447); PX, PY = (PEAK[1] - way.LO0) * KX, (PEAK[0] - way.LA0) * K
UPHILL = np.array([way.side_up(m) for m in np.arange(len(way.A)) * way.STEP])      # (> 0: the hill is on the right)
# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = [(m - h - 4, m + h + 4, *((3, o + 3) if sd == 'right' else (-o - 3, -3)), -.10, 5) for m, sd, h, o in bends.BAYS] + [(9880, 10446, -25, 23, -.12, 24), (2600, 2650, 13, 40, -2.6, 12), (24052, 24239, -11, 46, -.10, 26), (14440, 14620, -30, -3, -.10, 12), (17812, 17985, -24, -3, -.10, 6)]


def mountain(h, lat, lon):
    x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K; ox, oy = (OLD[1] - way.LO0) * KX, (OLD[0] - way.LA0) * K
    low = np.maximum(h - 2900, 0); h = h - low * .62 * S(3600, 1700, np.hypot(x - ox, y - oy))      # (the survey's Ortler: a shoulder of the new one)
    px, py = x - PX, y - PY; H = np.where((px > -2480) & (px < 2080) & (py > -880) & (py < 2880), SOFT(px, py), -1e9); return np.maximum(h, H)


from scipy import ndimage
def SOFT(px, py):      # the land under the mountain (ortler.py draws it): 45 m lower than its skin, smooth
    X, Y, H, *_ = ortler.heights(); q = ndimage.gaussian_filter(H, 4) - 45 - 60 * S(.8, 1.6, ndimage.gaussian_filter(np.hypot(*np.gradient(H, ortler.CELL)), 3)); return ndimage.map_coordinates(q, [(py - ortler.BOX[2]) / ortler.CELL, (px - ortler.BOX[0]) / ortler.CELL], order=1, cval=-1e9)


def view(h, lat, lon):
    """the ridges between Trafoi and the mountain, let down to 7° over the eye"""
    for m0 in (9100, 11450, 14050):
        la, lo = way.at(m0); x, y = (lon - lo) * KX, (lat - la) * K; r = np.hypot(x, y); b = np.degrees(np.arctan2(x, y)); c = math.degrees(math.atan2((PEAK[1] - lo) * KX, (PEAK[0] - la) * K)); far = math.hypot((PEAK[1] - lo) * KX, (PEAK[0] - la) * K)
        w = S(20, 9, np.abs((b - c + 180) % 360 - 180)) * S(500, 900, r) * S(far - 1500, far - 2100, r); h = h - np.maximum(0, h - (way.h(m0) + r * math.tan(math.radians(7)))) * w * .9
    return h


T = cKDTree(way.XY)
def near(lat, lon):
    p = np.c_[((lon - way.LO0) * KX).ravel(), ((lat - way.LA0) * K).ravel()]; d, i = T.query(p, workers=-1); r = way.A[i]; v = p - way.XY[i]; side = np.where(v[:, 0] * r[:, 3] - v[:, 1] * r[:, 4] > 0, 1, -1); q = lambda a: a.reshape(lat.shape); return q(d), q(i * way.STEP), q(side), q(r[:, 2]), q(UPHILL[i])


W = [(cKDTree(q[:, :2]), q) for q in water.lines()]
def streams(h, lat, lon, r, road):
    p = np.c_[((lon - way.LO0) * KX).ravel(), ((lat - way.LA0) * K).ravel()]
    for t, q in W:
        d, i = t.query(p, workers=-1); d, half, z = d.reshape(h.shape), q[i, 2].reshape(h.shape), q[i, 3].reshape(h.shape); n = q[i, :2] - p
        cut = z - .45 + np.maximum(0, d - half - 1) * .42; toward = r < 26      # its bed, and banks that fall evenly to it; the road's own side comes down from the road's edge
        want = np.minimum(h, cut); k = S(46, 30, d) * S(4.5, 9, r); h = h + (want - h) * k
    return h


DEEP = lambda m: (9.2 + 2.6 * np.sin(m / 190.)) * S(17150, 17500, m) * (1 - S(23700, 23800, m)) + 5.2 * S(11600, 11750, m) * S(15600, 15450, m)      # how far under the road the land lies at its wall's foot: the bends in the woods 3 m, the great wall 7–12
def terraces(h, lat, lon, r, m, road):
    """the falling side of every leg cut back to its wall's foot, also where the point lies nearer to the leg below; never lower than that leg's own bank"""
    out = h.copy(); near_ = (r < 34) & (((m > 11500) & (m < 15700)) | (m > 17000)); p = np.c_[((lon - way.LO0) * KX)[near_], ((lat - way.LA0) * K)[near_]]
    if not len(p): return out
    d, i = T.query(p, k=48, distance_upper_bound=32, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); A = way.A[i]; v = p[:, None] - way.XY[i]; right = v[..., 0] * A[..., 3] - v[..., 1] * A[..., 4]; deep = DEEP(i * way.STEP); fall = (right * UPHILL[i] < 0) & ok & (deep > .1) & (np.abs(v[..., 0] * A[..., 4] + v[..., 1] * A[..., 3]) < 6)      # (measured square to the leg)
    want = np.where(fall, A[..., 2] - deep - .35 * np.maximum(0, d - 8), 1e9); k = S(4.2, 7.5, d) * S(32, 20, d); g = h[near_]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[near_] + .10 * np.maximum(0, r[near_] - 5); own = np.any(fall & (d < r[near_][:, None] + .5), 1)
    out[near_] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


def pads(h, lat, lon, r, m):
    for a, b, r0, r1, up, slope in PADS:
        la, lo = way.at((a + b) / 2); X0 = np.hypot((lat - la) * K, (lon - lo) * KX) < (b - a) / 2 + max(-r0, r1) + slope + 25
        if not X0.any(): continue
        P = np.arange(a - 40, b + 41, 2.); Q = np.array([way.row(s) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; f = np.c_[(lon[X0] - way.LO0) * KX, (lat[X0] - way.LA0) * K]; i = cKDTree(X).query(f)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]
        off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0)); k = S(slope, 0, off) * np.where((m[X0] < a - 6) | (m[X0] > b + 6), S(20, 30, r[X0]), 1); h = h.copy(); h[X0] = h[X0] * (1 - k) + (Q[i, 2] + up) * k
    return h


SEAT = (np.arange(len(way.A)) * way.STEP, way.A[:, 2] - .14)
def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); r, m, side, road, up = near(lat, lon); g = view(h, lat, lon); g = mountain(g, lat, lon); h = h + (g - h) * S(250, 600, r)
    h = streams(h, lat, lon, r, road); smooth = np.interp(m, SEAT[0], SEAT[1]); h = h + (smooth - h) * S(15.5, 9.0, r)      # (its own seat: level with the road for some nine metres, or the ground's mesh cuts through its edge)
    return saddle(pads(terraces(h, lat, lon, r, m, road), lat, lon, r, m), lat, lon)


def saddle(h, lat, lon):      # past the finish the pass stands open: the road runs on over the crest and away, peaks beyond
    e = way.row(way.END); x, y = (lon - e[1]) * KX, (lat - e[0]) * K; f = x * e[4] + y * e[3]; k = np.abs(x * e[3] - y * e[4]); lid = e[2] - .2 + .012 * np.minimum(f, 60) - .11 * np.maximum(0, f - 45) + np.maximum(0, k - 26) * .30
    return h + (np.minimum(h, lid) - h) * S(1, 14, f) * S(520, 380, f) * S(150, 100, k)


def gardens():
    """what the land cover calls built is meadow here: the engine lays plots there with a trodden line round each"""
    from far_cover import read, write
    p = os.path.join(ROOT, 'routes/scenes/stelvio-places.bin.gz'); magic, H, body = read(p); L = H['landcover']
    if NOTE in H.get('provenance', {}).get('edits', []): return
    a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.nonzero(a == 10); lat, lon = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; a[J, I] = 4
    J, I = np.mgrid[0:L['ny'], 0:L['nx']]; lat, lon = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; d = np.hypot((lat - PEAK[0]) * K, (lon - PEAK[1]) * KX); a[(d < 1900) & (a != 8)] = 7; r = near(lat, lon)[0]; low = np.vectorize(way.ground)(lat[::4, ::4], lon[::4, ::4]).repeat(4, 0).repeat(4, 1)[:a.shape[0], :a.shape[1]]; a[(r > 300) & (low < 1800) & (lat < 46.565) & np.isin(a, (4, 5, 6, 13))] = 2; write(p, magic, H, a.tobytes(), NOTE); print('gardens to grass; bare rock under the Ortler')


if __name__ == '__main__':
    gardens(); F = json.load(open(FAR)); G = Grid(GRID); assert NOTE not in F.get('edits', []) and NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the files first'
    n, c = F['n'], F['cellM']; a = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]; la0, lo0 = F['center']; lat = la0 - (J - (n - 1) / 2) * c / K; lon = lo0 + (I - (n - 1) / 2) * c / (K * math.cos(math.radians(la0)))
    b = mountain(view(a, lat, lon), lat, lon); F['h'] = base64.b64encode(np.round(b - F['base']).astype('<i2').tobytes()).decode(); F['crag'] = 1; F['snow'] = [2150., 2500.]; F['edits'] = [*F.get('edits', []), NOTE]; json.dump(F, open(FAR, 'w'), separators=(',', ':')); print('far land', a.max(), '→', b.max())
    G.each(shape); G.save(NOTE)
