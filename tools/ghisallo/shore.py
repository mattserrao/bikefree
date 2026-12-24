#!/usr/bin/env python3
"""[ghisallo treatment, 24 Dec 2026] The villages across the lake: Lenno, Tremezzo, Cadenabbia, Menaggio, Varenna, Bellano … each one model, its houses standing where the map has houses, on the baked ground, well over life size (the owner's choice), each with its bell tower at the water.
    python3 tools/ghisallo/shore.py      → models/ghisallo/shore.json and tools/ghisallo/shore-at.json (where each stands: ghisallo/far.py reads it). After ground.py; needs nothing from the net."""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import read
from pittsburgh_kit import rgb
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SCALE = 36; BIG = 1.55; KY = 6378137 * math.pi / 180; LAKE = 189.5
# name, lat, lon, houses, radius m, how many towers, a grand hotel on the water
VILLAGES = [('lenno', 45.9722, 9.1935, 86, 700, 2, 1), ('tremezzo', 45.9850, 9.2150, 94, 780, 1, 1), ('cadenabbia', 45.9915, 9.2320, 76, 600, 1, 1), ('menaggio', 46.0205, 9.2375, 90, 760, 2, 1), ('ossuccio', 45.9665, 9.1740, 58, 640, 1, 0), ('argegno', 45.9435, 9.1290, 43, 560, 1, 0),
            ('varenna', 46.0110, 9.2850, 79, 640, 1, 1), ('fiumelatte', 45.9950, 9.2935, 36, 520, 1, 0), ('bellano', 46.0425, 9.3030, 65, 620, 1, 0), ('lierna', 45.9590, 9.3030, 65, 700, 1, 0), ('olcio', 45.9360, 9.3110, 43, 640, 1, 0), ('mandello', 45.9170, 9.3180, 94, 760, 2, 0)]
WALLS = ['#ecd3a0', '#e6b98c', '#f0e4cc', '#dfa284', '#e9c67e', '#f3ecdc', '#d9947a', '#ead9b8']; ROOFS = ['#a5583c', '#b0623f', '#94503a', '#a86a4c']; DARK = '#4a4a44'


class Tris:
    def __init__(s): s.P, s.C, s.N = [], [], []
    def quad(s, a, b, c, d, col): s.tri(a, b, c, col); s.tri(a, c, d, col)
    def tri(s, a, b, c, col):
        a, b, c = (np.array(q, float) for q in (a, b, c)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-9; s.P += [a, b, c]; s.N += [n] * 3; s.C += [col] * 3
    def pack(s): return {'position': enc(np.round(np.array(s.P) * SCALE), '<i2'), 'normal': enc(np.round(np.array(s.N) * 127), 'i1'), 'color': enc(np.clip(np.array(s.C), 0, 255), 'u1'), 'triangles': len(s.P) // 3}


enc = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode()


def house(T, x, z, y, foot, w, d, h, yaw, wall, roof, rise, rows=0):
    """Four walls down to `foot`, a hipped roof; on the side to the lake its rows of windows as dark bands of openings."""
    c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v, t: (x + u * c + v * s, t, z - u * s + v * c); W, D = w / 2, d / 2; top = y + h; e = .9; A = [(-W, -D), (W, -D), (W, D), (-W, D)]
    for i in range(4):
        (u0, v0), (u1, v1) = A[i], A[(i + 1) % 4]; k = (1, .93, .86, .93)[i]; T.quad(at(u1, v1, foot), at(u0, v0, foot), at(u0, v0, top), at(u1, v1, top), wall * k)
    for r in range(rows):
        n = max(2, int(w / 4.6)); y0 = y + 1.6 + r * (h - 1.2) / rows
        for i in range(n): u = -W + (i + .5) * w / n; T.quad(at(u + .75, -D - .12, y0), at(u - .75, -D - .12, y0), at(u - .75, -D - .12, y0 + 2), at(u + .75, -D - .12, y0 + 2), rgb(DARK))
    E = [(-W - e, -D - e), (W + e, -D - e), (W + e, D + e), (-W - e, D + e)]; R = max(0, W - D * .8); a, b = at(-R, 0, top + rise), at(R, 0, top + rise); q = [at(u, v, top - .2) for u, v in E]
    T.quad(q[1], q[0], a, b, roof); T.quad(q[3], q[2], b, a, roof * .9); T.tri(q[0], q[3], a, roof * .95); T.tri(q[2], q[1], b, roof * .95)


def village(G, cover, name, la0, lo0, count, rad, towers, hotel):
    H = G.H; c = G.coarse; kx = KY * math.cos(math.radians(la0)); R = np.random.default_rng(sum(map(ord, name)))
    def high(x, z): j = (H['north'] - (la0 - z / KY)) / (H['north'] - H['south']) * (c.shape[0] - 1); i = (lo0 + x / kx - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1); return ndimage.map_coordinates(c, [np.atleast_1d(j), np.atleast_1d(i)], order=1, mode='nearest')
    def slope(x, z, r=30): return float((high(x + r, z) - high(x - r, z))[0]) / 2 / r, float((high(x, z + r) - high(x, z - r))[0]) / 2 / r
    L, A = cover; g = np.arange(-rad, rad + 1, 10.); X, Z = np.meshgrid(g, g); inside = np.hypot(X, Z) < rad; X, Z = X[inside], Z[inside]; h = high(X, Z)
    j = ((L['north'] - (la0 - Z / KY)) * L['mlat'] / L['cellM']).astype(int).clip(0, L['ny'] - 1); i = ((lo0 + X / kx - L['west']) * L['mlon'] / L['cellM']).astype(int).clip(0, L['nx'] - 1); built = A[j, i] == 10
    dry = h > LAKE + 1.5; water = np.stack([X[~dry], Z[~dry]], 1); assert len(water), name; shore = ndimage.distance_transform_edt(np.where((np.hypot(*np.meshgrid(g, g)) < 9e9), high(*[q.ravel() for q in np.meshgrid(g, g)]).reshape(len(g), -1) > LAKE + 1.5, 0)) * 10; off = shore[inside]
    # the nearer the water and the denser the map's houses, the sooner a house stands there
    want = np.where(dry, off * .55 + np.where(built, 0, 260) + R.uniform(0, 210, len(X)) + np.maximum(h - 330, 0) * 2, 1e9); T = Tris(); put = []; base = 189.
    free = lambda x, z, r: all((x - a) ** 2 + (z - b) ** 2 > (r + q) ** 2 for a, b, q in put)
    def turn(x, z): gx, gz = slope(x, z); return math.atan2(gx, gz) if math.hypot(gx, gz) > .02 else R.uniform(-.4, .4)      # its front (−z) to the falling side: the lake
    order = np.argsort(want); first = [k for k in order if off[k] > 14 and off[k] < 46 and want[k] < 1e8]
    # the church's tower on the shore, its nave beside it
    for t in range(towers):
        k = next((k for k in first[t * 40:] if free(X[k], Z[k], 24) and (not put or math.hypot(X[k] - put[0][0], Z[k] - put[0][1]) > 300)), first[0]); x, z = X[k], Z[k]; y = float(high(x, z)[0]) - base; yaw = turn(x, z); tall = 66 + 10 * R.random(); wall = rgb('#d9cdb4')
        house(T, x, z, y, y - 14, 11.4, 11.4, tall, yaw, wall, rgb('#8a5a44'), 17); c_, s_ = math.cos(yaw), math.sin(yaw)
        for v, w in ((1, 0), (-1, 0), (0, 1), (0, -1)):      # the bell chamber's openings
            u0, v0 = v * 5.8, w * 5.8; p = lambda a, t, u0=u0, v0=v0, v=v, w=w: (x + (u0 + w * a) * c_ + (v0 + v * a) * s_, y + t, z - (u0 + w * a) * s_ + (v0 + v * a) * c_); T.quad(p(2.6, tall - 14), p(-2.6, tall - 14), p(-2.6, tall - 3.5), p(2.6, tall - 3.5), rgb('#3a3732')); T.quad(p(-2.6, tall - 14), p(2.6, tall - 14), p(2.6, tall - 3.5), p(-2.6, tall - 3.5), rgb('#3a3732'))
        nx, nz = x + 29 * c_, z - 29 * s_; house(T, nx, nz, y, y - 14, 46, 24, 21, yaw, rgb('#efe3c8'), rgb(ROOFS[0]), 11); put += [(x, z, 11), (nx, nz, 25)]
    if hotel:
        k = next((k for k in first if free(X[k], Z[k], 42)), None)
        if k is not None: x, z = X[k], Z[k]; y = float(high(x, z)[0]) - base; house(T, x, z, y, y - 14, 104, 28, 34, turn(x, z), rgb('#f2e2bc'), rgb('#8f7a68'), 7, rows=5); put.append((x, z, 54))
    n = 0
    for k in order:
        if n >= count or want[k] > 1e8: break
        if off[k] < 9: continue
        w, d, h_ = R.uniform(15, 25) * BIG, R.uniform(12, 16) * BIG, R.uniform(9, 17) * BIG * (1.15 if off[k] < 60 else .85); x, z = X[k] + R.uniform(-4, 4), Z[k] + R.uniform(-4, 4)
        if not free(x, z, w * .52): continue
        y = float(high(x, z)[0]) - base; house(T, x, z, y, y - 13, w, d, h_, turn(x, z) + R.uniform(-.12, .12), rgb(WALLS[R.integers(len(WALLS))]) * R.uniform(.92, 1.05), rgb(ROOFS[R.integers(len(ROOFS))]) * R.uniform(.88, 1.1), R.uniform(3, 4.6) * BIG, rows=3 if off[k] < 90 else 0); put.append((x, z, w * .52)); n += 1
    return T, base, n


if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/ghisallo-terrain.grid.bin.gz')); _, H, b = read(os.path.join(ROOT, 'routes/scenes/ghisallo-places.bin.gz')); L = H['landcover']; cover = (L, np.frombuffer(b, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx'])); A, at = {}, []
    for name, la, lo, *q in VILLAGES: T, y, n = village(G, cover, name, la, lo, *q); A[f'gh_{name}'] = T.pack(); at.append([f'gh_{name}', la, lo, y]); print(name, n, 'houses', A[f'gh_{name}']['triangles'], 'triangles', round(float(np.abs(np.array(T.P)).max())))
    os.makedirs(os.path.join(ROOT, 'models/ghisallo'), exist_ok=True); p = os.path.join(ROOT, 'models/ghisallo/shore.json')
    json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': SCALE, 'note': 'Ghisallo: the villages across the lake — tools/ghisallo/shore.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(at, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shore-at.json'), 'w')); print(os.path.getsize(p) // 1024, 'KB')
