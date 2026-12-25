#!/usr/bin/env python3
"""Shapes the land once, after tools/build_terrain_grid.py stelvio and tools/far_terrain_route.py stelvio: the Ortler stood at the head of the Trafoi valley, four kilometres nearer than in life; the ridges before it let down; the old one behind it lowered;
the streams' beds; the falling side of the upper bends cut back to a terrace wall's foot (wall.py); level ground where houses and people stand.
  python3 tools/stelvio/ground.py      (refuses to do it twice: git checkout origin/main -- the grid, the far file and the places first)"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stelvio import way, water
from citylib.grid_edit import Grid
from scipy.spatial import cKDTree
ROOT = way.ROOT; NOTE = 'tools/stelvio/ground.py'; K, KX = way.K, way.KX; GRID, FAR = (os.path.join(ROOT, 'routes/scenes', n) for n in ('stelvio-terrain.grid.bin.gz', 'stelvio-far.json'))
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
PEAK = (46.5098, 10.4993, 3990)      # really 46.5089 N 10.5430 E, 3,905 m
OLD = (46.5086, 10.5447); PX, PY = (PEAK[1] - way.LO0) * KX, (PEAK[0] - way.LA0) * K
UPHILL = np.array([way.beside(m, 14) - way.beside(m, -14) for m in np.arange(len(way.A)) * way.STEP])      # (> 0: the hill is on the right)
# level ground: from, to, metres right of the road from, to, over the road, how wide its slope
PADS = []


def noise(x, y, w, seed):
    r = np.random.default_rng(seed); o = 0
    for k in range(5): a = r.uniform(0, 6.28); o = o + np.sin((x * math.cos(a) + y * math.sin(a)) * 6.283 / (w / (1 + .7 * k)) + r.uniform(0, 6.28)) / (1 + .6 * k)
    return o / 2.4


# the ribs of dark rock that come down from the ice cap: compass way, how high they stand over the ice between them, how wide
RIBS = [(348, 230, 300), (22, 250, 280), (52, 180, 260), (84, 200, 300), (118, 190, 300), (155, 190, 300), (196, 170, 300), (232, 190, 300), (268, 200, 280), (296, 220, 270), (322, 170, 220)]


def ortler(x, y):
    """the mountain's height at x east, y north of its summit: a white cap that hangs over steep faces, ribs of rock, ice between them        pure"""
    wx, wy = x + 90 * noise(x, y, 1500, 5), y + 90 * noise(x, y, 1500, 6); r, a = np.hypot(wx, wy), np.arctan2(wx, wy); top = PEAK[2]
    H = top - .26 * np.minimum(r, 330) - 1.30 * np.clip(r - 330, 0, 620) - .80 * np.clip(r - 950, 0, 900) - 1.0 * np.clip(r - 1850, 0, 1e9)
    for deg, hi, wide in RIBS:
        d = (a - math.radians(deg) + math.pi) % (2 * math.pi) - math.pi; off = np.abs(d) * r + 1e3 * (np.abs(d) > 1.2); H = H + hi * np.maximum(0, 1 - off / wide) * S(240, 620, r) * (1 - .55 * S(1300, 2300, r)) * (.82 + .36 * np.abs(noise(wx, wy, 520, int(deg))))
    # a second, lower head to the east and a shoulder toward the pass, so its outline is no cone
    for ex, ey, h, s in ((560, 120, top - 205, 1.05), (-620, -80, top - 330, 1.05), (980, 430, top - 640, 1.15)): H = np.maximum(H, h - s * np.maximum(0, np.hypot(wx - ex, wy - ey) - 60))
    st = S(420, 700, r) * S(2300, 1700, r); z = H / 92.; f = z - np.floor(z); H = H + ((np.floor(z) + S(.30, .92, f)) * 92 - H) * .55 * st      # (beds of limestone: a face, a shelf, a face)
    return H + 26 * noise(x, y, 260, 9) * S(350, 800, r)


def mountain(h, lat, lon):
    x, y = (lon - way.LO0) * KX, (lat - way.LA0) * K; ox, oy = (OLD[1] - way.LO0) * KX, (OLD[0] - way.LA0) * K
    low = np.maximum(h - 2900, 0); h = h - low * .62 * S(3600, 1700, np.hypot(x - ox, y - oy))      # (the survey's Ortler: a shoulder of the new one)
    H = ortler(x - PX, y - PY); k = 50.; m = H - h; up = np.where(m > k, m, np.where(m > -k, (m + k) ** 2 / (4 * k), 0)); return h + up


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
        cut = z - 1.6 + np.maximum(0, d - half - 1) * .42; toward = r < 26      # its bed, and banks that fall evenly to it; the road's own side comes down from the road's edge
        want = np.minimum(h, cut); k = S(46, 30, d) * S(4.5, 9, r); h = h + (want - h) * k
    return h


def terraces(h, r, m, side, road, up):
    """the falling side of the road under a wall: 5–7 m down at the wall's foot, on every leg above the last trees; the bends in the woods 3 m"""
    deep = 6.2 * S(17150, 17500, m) * (1 - S(23700, 23800, m)) + 3.4 * S(11600, 11750, m) * S(15600, 15450, m); falls = side * up < 0; far = np.maximum(0, r - 8); want = road - deep - .35 * far
    k = S(4.2, 7.5, r) * S(30, 14, r) * falls * S(1.5, 4, np.abs(up)) * (deep > .1); return h + (np.minimum(h, want) - h) * k


def pads(h, lat, lon):
    for a, b, r0, r1, up, slope in PADS:
        la, lo = way.at((a + b) / 2); X0 = np.hypot((lat - la) * K, (lon - lo) * KX) < (b - a) / 2 + max(-r0, r1) + slope + 25
        if not X0.any(): continue
        P = np.arange(a - 40, b + 41, 2.); Q = np.array([way.row(s) for s in P]); X = np.c_[(Q[:, 1] - way.LO0) * KX, (Q[:, 0] - way.LA0) * K]; f = np.c_[(lon[X0] - way.LO0) * KX, (lat[X0] - way.LA0) * K]; i = cKDTree(X).query(f)[1]; v = f - X[i]; right = v[:, 0] * Q[i, 3] - v[:, 1] * Q[i, 4]
        off = np.hypot(np.maximum(np.maximum(r0 - right, right - r1), 0), np.maximum(np.maximum(a - P[i], P[i] - b), 0)); k = S(slope, 0, off); h = h.copy(); h[X0] = h[X0] * (1 - k) + (Q[i, 2] + up) * k
    return h


def shape(h, lat, lon):
    lat, lon = np.broadcast_to(lat, h.shape), np.broadcast_to(lon, h.shape); r, m, side, road, up = near(lat, lon); g = view(h, lat, lon); g = mountain(g, lat, lon); h = h + (g - h) * S(250, 600, r)
    return pads(streams(terraces(h, r, m, side, road, up), lat, lon, r, road), lat, lon)


def gardens():
    """what the land cover calls built is meadow here: the engine lays plots there with a trodden line round each"""
    from far_cover import read, write
    p = os.path.join(ROOT, 'routes/scenes/stelvio-places.bin.gz'); magic, H, body = read(p); L = H['landcover']
    if NOTE in H.get('provenance', {}).get('edits', []): return
    a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.nonzero(a == 10); lat, lon = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; a[J, I] = 4
    J, I = np.mgrid[0:L['ny'], 0:L['nx']]; lat, lon = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']; d = np.hypot((lat - PEAK[0]) * K, (lon - PEAK[1]) * KX); a[(d < 1900) & (a != 8)] = 7; write(p, magic, H, a.tobytes(), NOTE); print('gardens to grass; bare rock under the Ortler')


if __name__ == '__main__':
    gardens(); F = json.load(open(FAR)); G = Grid(GRID); assert NOTE not in F.get('edits', []) and NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the files first'
    n, c = F['n'], F['cellM']; a = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]; la0, lo0 = F['center']; lat = la0 - (J - (n - 1) / 2) * c / K; lon = lo0 + (I - (n - 1) / 2) * c / (K * math.cos(math.radians(la0)))
    b = mountain(view(a, lat, lon), lat, lon); F['h'] = base64.b64encode(np.round(b - F['base']).astype('<i2').tobytes()).decode(); F['crag'] = 1; F['snow'] = [2150., 2500.]; F['edits'] = [*F.get('edits', []), NOTE]; json.dump(F, open(FAR, 'w'), separators=(',', ':')); print('far land', a.max(), '→', b.max())
    G.each(shape); G.save(NOTE)
