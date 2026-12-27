#!/usr/bin/env python3
"""The land shaped by hand in the baked ground (plan.py says where): banks beside the road laid back so that tea can stand on them, even slopes between the legs of the hairpins, the falls' wall and its pool, the shelf and the valley of the railway, the factory's spur, the garden at the finish;
and what grows where. Always from main's own files as they were before this route was treated:      python3 tools/nuwaraeliya/land.py"""
import gzip, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from nuwaraeliya import plan as P, way as W
from nuwaraeliya.plan import S
from wuling.land import noise
BASE = '21511e9'; F = lambda q: os.path.join(W.ROOT, 'routes/scenes', q); GRID, PLACES, NOTE = 'nuwaraeliya-terrain.grid.bin.gz', 'nuwaraeliya-places.bin.gz', 'tools/nuwaraeliya/land.py'
ROCK = []      # (left bare on purpose: from, to, side, how high)


def legs(x, y):
    """For places between two legs of the road: how far off each is, and their heights → r1, h1, r2, h2 (r2 1e9 where there is no second leg across from the first)"""
    q, h, n = W.Q[::2], W.H[::2], len(W.Q[::2]); m = np.arange(n) * 4.; r1, h1, r2, h2, m1, m2 = (np.full(x.shape, v) for v in (1e9, 0., 1e9, 0., 0., 0.)); I = np.arange(len(x))
    for k in np.array_split(I, max(1, len(I) // 1500)):
        dx, dy = q[:, 0][None] - x[k][:, None], q[:, 1][None] - y[k][:, None]; d = np.hypot(dx, dy); i = d.argmin(1); a = np.arange(len(k)); r1[k], h1[k], m1[k] = d[a, i], h[i], m[i]; ux, uy = dx[a, i] / d[a, i].clip(.1), dy[a, i] / d[a, i].clip(.1)
        other = (np.abs(m[None] - m[i][:, None]) > 60) & ((dx * ux[:, None] + dy * uy[:, None]) < -.55 * d); d2 = np.where(other, d, 1e9); j = d2.argmin(1); r2[k], h2[k], m2[k] = d2[a, j], h[j], m[j]
    return r1, h1, r2, h2, m1, m2


def falls(h, x, y):
    s, u = P.fall_uv(x, y); n = noise(x, y, 46, 3) - .5; n2 = noise(x, y, 17, 4) - .5; a = np.abs(u); L = np.array(P.LINE); off = np.maximum(a - 58 + 30 * (noise(x, y, 70, 9) - .5) + 16 * (noise(x, y, 27, 10) - .5), 0) * np.where(u > 0, 1.0, .66)      # (a spur of the mountain: from the lip its crest falls away to both sides, steeper towards the hairpins)
    top = 1237 + .17 * np.maximum(-s, 0) + 14 * n * S(30, 80, a) + 3 * n2 + .30 * np.clip(a - 15, 0, 48) - 2.2 * S(17, 6, a) - off * (1 - .55 * S(0, -260, s)); top = np.where(s < -240, top - .5 * (-240 - s), top); back = 5 + .52 * np.maximum(a - 58, 0) + 16 * n * S(35, 90, a); wall = np.interp(s + back, L[:, 0], L[:, 1] - 1.5, left=1e9)
    gentle = 1237 - off - (.95 + .3 * n) * np.maximum(s + back - 8, 0); wall = np.where(a > 58, wall + (gentle - wall) * S(62, 120, a), wall); up = np.minimum(top, np.where(s + back < 0, 1e9, wall)); h = np.where(s < 46 + .8 * a, np.maximum(up, h), h)
    # the floor before it: the pool, a level place, then the valley as it was
    f = S(118, 78, a) * S(-4, 40, s) * S(168, 92, s); floor = P.POOL + .5 + .035 * np.maximum(s - 62, 0) + .06 * np.maximum(a - 40, 0) + 1.4 * n2 * S(26, 60, a); h = h + (floor - h) * f; q = np.hypot((s - 60) / 20, u / 36); return h - 2.6 * S(1.15, .7, q)


def railway(h, x, y, r, m, lat, road):
    from scipy.spatial import cKDTree
    R = P.RAIL; d, i = cKDTree(R[:, :2]).query(np.c_[x, y]); z, s = R[i, 2], P.RAIL_S[i]; a, b = P.BRIDGE
    beside = S(0, 14, s) * S(a + 4, a - 14, s); shelf = z - .55; out = shelf - .62 * np.maximum(d - 5.2, 0); k = beside * (r > 6.5); h = np.where(k > 0, h + (np.where((lat > P.RAIL_LAT), np.maximum(out, np.minimum(h, shelf + 0 * h)), shelf + (road - .55 - shelf) * S(6.2, 0, r - 6.6)) - h) * k * S(44, 26, d), h)
    # the valley the viaduct stands in is deeper than the map's
    deep = S(a, a + 90, s) * S(b, b - 90, s) * S(150, 20, d) * S(24, 95, r); h = h - 11 * deep
    # past it: a shallow cutting up to a tunnel's mouth, a knoll of tea over that
    h = h + (np.maximum(h, z - .55 - .62 * np.maximum(d - 4.2, 0)) - h) * S(b - 5, b + 1, s) * S(60, 40, d)
    c = S(b - 14, b + 8, s) * S(26, 10, d); h = h + (np.minimum(h, z - .55 + .75 * np.maximum(d - 3.4, 0)) - h) * c; e = P.RAIL_S[-1]; k2 = S(24, 10, d) * S(e - 26, e - 16, s); k2 = np.maximum(k2, S(26, 11, d) * S(36, 22, s) * S(7, 14, r)); return h + (np.maximum(h, z + 10.2) - h) * k2


def near(h, x, y, r, m, lat, road):
    n = noise(x, y, 34, 5) - .5; n2 = noise(x, y, 12, 6) - .5; r1, h1, r2, h2, m1, m2 = legs(x, y)
    cap = road - .15 + .18 * np.clip(r - 5.5, 0, 1.4) + (.40 + .12 * n) * np.maximum(r - 6.9, 0) + (.16 + .06 * n) * np.maximum(r - 20, 0) + 1.2 * n2 * S(9, 20, r); foot = road - .45 - (.60 + .16 * n) * np.maximum(r - 6.6, 0)
    soft = np.clip(h, foot, np.maximum(cap, foot)); one = h + (soft - h) * S(118, 44, r)
    # between two legs: one even slope from verge to verge
    up = h2 > h1; lo, hi, ml = np.where(up, h1, h2), np.where(up, h2, h1), np.where(up, m2, m1); A, B = P.WALLS; wall = np.minimum(4.4, (hi - lo) * .26) * S(A, A + 26, ml) * S(B, B - 26, ml)      # (in the stack of bends the upper leg stands on a wall, the slope below it is the gentler for it)
    t = np.clip((r1 - 6.6) / np.maximum(r1 + r2 - 13.2, 1), 0, 1); t = np.where(up, t, 1 - t); both = lo - .3 + (hi - .3 - wall - lo + .3) * t; rl, rh = np.where(up, r1, r2), np.where(up, r2, r1); both = np.where(wall > .3, both, np.maximum(np.minimum(both, lo - .3 + .70 * np.maximum(rl - 6.6, 0)), hi - .3 - 1.5 * np.maximum(rh - 6.6, 0))); k = S(175, 120, r1 + r2) * (r1 > 5); g = one + (both - one) * k; own = ~up & (r2 < 1e8) & (k > .4); g = np.where(own & (r < 8.5), np.minimum(g, hi - .3 - wall * S(.4, 3.4, r)), g)      # (the land drops right behind the wall, not beyond it)
    # km 8.4–8.8: the ground falls straight away from the verge, so that the valley, the arches and the train on them lie open below
    for m0, sd, foot, H in P.BROOKS:      # (a niche for each brook: a level floor by the road, a steep back, its sides closing in)
        dm = np.abs(m - m0); q = (np.sign(lat) == sd) * S(23, 9 + 3 * n, dm) * S(7.8, 11, r) * S(foot + 40, foot + 16, r); back = road - .5 + np.clip((r - foot - 1) / 7.5, 0, 1) * H + .42 * np.maximum(r - foot - 8.5, 0); g = g + (back - g) * q
    a, b = P.OPEN; f = S(a, a + 60, m) * S(b, b - 40, m) * (lat > 0) * S(5.6, 8, r); return g + (np.minimum(g, road - .5 - .62 * np.maximum(r - 7, 0)) - g) * f


def pads(h, x, y, r):
    cx, cy = P.FACTORY['xy']; a = math.radians(P.FACTORY['along']); dx, dy = x - cx, y - cy; u, v = np.abs(dx * math.sin(a) + dy * math.cos(a)), np.abs(dx * math.cos(a) - dy * math.sin(a)); A, B = P.FACTORY['half']; d = np.hypot(np.maximum(u - A, 0), np.maximum(v - B, 0)); y0 = P.FACTORY['y']
    h = h + (np.clip(h, y0 - .55 * d, y0 + .5 * d) - h) * S(60, 34, d) * S(5.5, 9, r); hx, hy = P.HOTEL['xy']; ex, ey = W.xy(20380); L = np.hypot(hx - ex, hy - ey); fx, fy = (hx - ex) / L, (hy - ey) / L; u, v = (x - ex) * fx + (y - ey) * fy, np.abs((x - ex) * fy - (y - ey) * fx)
    e = W.ele(20380); lawn = e - .25; k = S(70, 48, v) * S(-10, 4, u) * S(L + 60, L + 30, u) * S(5.2, 8.5, r); return h + (lawn - h) * k


def seats(h, x, y, m0, l0, A, B):
    X, Y = W.xy(m0); i = W._i(m0); f = W.D[i]; dx, dy = x - X, y - Y; u, v = dx * f[0] + dy * f[1], dx * f[1] - dy * f[0]; d = np.hypot(np.maximum(np.abs(u) - A, 0), np.maximum(np.abs(v - l0) - B, 0)); e = W.ele(m0); q = d < 1
    if not q.any(): return h
    y0 = float(np.clip(np.mean(h[q]), e - .5 - .03 * abs(l0), e + .2 + .07 * abs(l0))); r = W.near(x, y)[0]; return h + (np.clip(h, y0 - .6 * d, y0 + .75 * d) - h) * S(16, 9, d) * S(5.6, 7.4, r)


def shape(h, la, lo):
    s = h.shape; la, lo = np.broadcast_to(la, s), np.broadcast_to(lo, s); x, y = W.local(la, lo); r, m, lat, road = W.near(x, y); h = np.array(h, float); k = r < 900
    if not k.any(): return h
    x, y, r, m, lat, road = (q[k] for q in (x, y, r, m, lat, road)); g = falls(h[k], x, y); q = r < 130; g[q] = near(g[q], x[q], y[q], r[q], m[q], lat[q], road[q]); q = (m > 7600) & (m < 9000) & (r < 420)
    if q.any(): g[q] = railway(g[q], x[q], y[q], r[q], m[q], lat[q], road[q])
    q = ((m > 8850) & (m < 10100)) | (m > 19900)
    if q.any(): g[q] = pads(g[q], x[q], y[q], r[q])
    for q0 in P.SEATS:
        X, Y = W.xy(q0[0], q0[1]); q = np.hypot(x - X, y - Y) < 52
        if q.any(): g[q] = seats(g[q], x[q], y[q], *q0)
    h[k] = g; return h


def cover():
    from far_cover import read, write
    magic, H, body = read(F(PLACES)); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses'].index; j, i = np.mgrid[0:L['ny'], 0:L['nx']]
    x, y = W.local(L['north'] - (j + .5) * L['cellM'] / L['mlat'], L['west'] + (i + .5) * L['cellM'] / L['mlon']); r, m, lat, _ = W.near(x, y); a, b = P.WOOD; n1 = noise(x, y, 90, 61)
    tea = (m > 640) & (m < a) & (r < 700) & np.isin(C, [K('built'), K('farmland'), K('pasture'), K('meadow')]); C[tea] = K('orchard'); wood = (m > a) & (m < b) & (r < 420) & (n1 > .12); C[wood] = K('broadleaf')
    town = (m >= b) & (r < 700) & np.isin(C, [K('built'), K('farmland')]); C[town] = K('meadow'); s, u = P.fall_uv(x, y); C[(np.abs(u) < 130) & (s > -14) & (s < 58)] = K('rock'); C[(np.abs(u) < 90) & (s >= 58) & (s < 130)] = K('meadow'); hx, hy = P.HOTEL['xy']; C[np.hypot(x - hx, y - hy) < 170] = K('meadow')
    for m0, l0, rr in [(12330, 24, 25), (P.POT[0], P.POT[2] - 4, 17)] + [(q[0], (11 if q[1] == 'right' else -11), 11) for q in P.SHEDS + P.TEASHOPS] + [(q[0], 8 if q[1] == 'right' else -8, 11) for q in P.LORRIES] + [(m, l, 9) for m, l in P.STANDING]: X, Y = W.xy(m0, l0); C[np.hypot(x - X, y - Y) < rr] = K('meadow')      # (no bushes in a yard)
    # the map's buildings: no blocks of flats in this country (they came out six floors high), none beside the road where the route has its own houses, none under the falls, on the factory's spur, by the viaduct or round the garden
    keep = []
    for b in H['buildings']:
        c = np.array(b[2], float).reshape(-1, 2) / 10; size = np.ptp(c, axis=0); x, y = W.local(b[0], b[1]); r, m0 = (float(v) for v in W.near(x, y)[:2]); s, u = P.fall_uv(x, y); far = lambda q, d: np.hypot(x - q[0], y - q[1]) > d
        if max(size) < 19 and r > (40 if m0 > 19150 or m0 < 640 else 115) and not (abs(u) < 230 and -300 < s < 190) and far(P.FACTORY['xy'], 95) and far(P.HOTEL['xy'], 190) and far(P.BRIDGE_MID, 190): keep.append(b)
    print(len(H['buildings']), 'buildings,', len(keep), 'kept'); H['buildings'] = keep
    out = bytearray(body); out[o:o + n] = C.tobytes(); write(F(PLACES), magic, H, bytes(out), NOTE)


if __name__ == '__main__':
    for q in (GRID, PLACES): open(F(q), 'wb').write(subprocess.run(['git', 'show', f'{BASE}:routes/scenes/{q}'], capture_output=True, check=True, cwd=W.ROOT).stdout)
    G = Grid(F(GRID)); G.each(shape); G.save(NOTE); cover(); sys.path.insert(0, os.path.join(W.ROOT, 'tools')); from drop_houses import drop; drop('nuwaraeliya')
