#!/usr/bin/env python3
"""[hunza treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: the wall behind Passu let down to a low backdrop, so that the Cones (cones.py) stand clear before it with their tips in the picture;
the lake's bank and the gorge's edge let fall, so that the water and the rope bridge show from the saddle; a level strip under Gulmit's street; moraine where the hills were smooth; the flats of the river before the finish.
The coarse land the phones' version draws far off gets the same mountains.
Run once after tools/build_terrain_grid.py hunza, tools/relief.py hunza and tools/far_terrain_route.py hunza (it refuses a second time):   python3 tools/hunza/ground.py"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza import Road, cones, rivers
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/hunza-terrain.grid.bin.gz'); FAR = os.path.join(ROOT, 'routes/scenes/hunza-far.json'); NOTE = 'tools/hunza/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
W = Road()
# from where the Cones shall be seen near by: metres along, the way the picture looks (compass), half its width
EYES = [(24900, 8, 34), (25500, 8, 36), (26300, 14, 42), (27200, 22, 46), (28400, 342, 44), (29000, 345, 46), (29460, 350, 52)]
RISE = ([0, 900, 2300, 3300, 4600, 7000, 14000], [.4, .8, 1.6, 3.6, 7.0, 9.5, 11.])      # (how high the land may stand there, in degrees over the rider, by its distance)
FALLS = [dict(a=40, b=3440, side=-1, r0=7.5, drop=.7, fall=.46, floor=2415.5, reach=330),      # the lake's bank
         dict(a=12060, b=12470, side=1, r0=7, drop=.8, fall=.58, floor=2411.6, reach=300),       # the gorge under the rope bridge
         dict(a=11650, b=12120, side=1, r0=10, drop=.4, fall=.05, floor=2400, reach=420)]      # the knolls before it
BENCHES = [(8004, 8985, sd, 4.4, 27, .12, 15) for sd in (-1, 1)] + [(12442, 12460, 1, 4.6, 20, -.1, 6), (26668, 26742, 1, 6.5, 31, -.25, 14)]      # Gulmit's street; the place before the rope bridge
MORAINE = [(14700, 21300, 1.), (23300, 24700, .5)]
FLATS = [(26850, 29470, 1, 8, 640, 1.2, .25), (27400, 29470, -1, 8, 260, .8, .012)]      # (from, to, side, from, reach, how far under the road, and by the metre out): never below the river's gravel


def noise(x, y, cell, seed):
    i, j = np.floor(x / cell), np.floor(y / cell); u, v = x / cell - i, y / cell - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v


def ceiling(x, y):
    """(how high the land may stand, how much that counts there)"""
    cap, k = np.full(np.shape(x), 1e5), np.zeros(np.shape(x))
    for m, look, half in EYES:
        ex, ey = W.pos(m); d = np.hypot(x - ex, y - ey); b = np.abs((np.degrees(np.arctan2(x - ex, y - ey)) - look + 180) % 360 - 180); w = S(half + 14, half - 4, b); cap = np.minimum(cap, W.ele(m) + 2 + d * np.tan(np.radians(np.interp(d, *RISE))) + (1 - w) * 4000); k = np.maximum(k, w)
    return cap, k


def backdrop(G):
    """The wall as it is, only lower: squeezed towards the valley's floor by one smooth factor, so that its own shape stays."""
    H, c = G.H, G.coarse; j, i = np.mgrid[0:c.shape[0], 0:c.shape[1]]; la = H['north'] - j / (c.shape[0] - 1) * (H['north'] - H['south']); lo = H['west'] + i / (c.shape[1] - 1) * (H['east'] - H['west']); x, y = W.xy(la, lo)
    cell = 40; env = ndimage.gaussian_filter(ndimage.maximum_filter(c, int(1000 / cell)), 520 / cell); cap, k = ceiling(x, y); fac = np.clip((np.minimum(cap, 9000) - 2540) / np.maximum(env - 2540, 1), .02, 1); fac = np.minimum(1, ndimage.gaussian_filter(fac * k + (1 - k), 160 / cell)); near = ndimage.gaussian_filter(k, 200 / cell)
    def f(h, la, lo): q = [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)]; v = ndimage.map_coordinates(fac, q, order=1, mode='nearest'); return np.where(h > 2540, 2540 + (h - 2540) * v, h)
    return f


def shape(h, la, lo, down):
    r, m, side, road = W.near(la, lo); x, y = W.xy(la, lo); out = h + (down(h, la, lo) - h) * S(28, 190, r)
    for q in FALLS:
        k = S(q['a'] - 30, q['a'] + 40, m) * S(q['b'] + 30, q['b'] - 40, m) * S(q['reach'] + 70, q['reach'], r) * S(q['r0'] - 2.5, q['r0'] + 1, r) * (side == q['side']); plane = np.maximum(road - q['drop'] - q['fall'] * np.maximum(r - q['r0'], 0), q['floor']); out = out + (np.minimum(out, plane + .8 * noise(x, y, 23, 4) * S(12, 40, r)) - out) * k
    for a, b, sd, r0, r1, up, soft in BENCHES:
        e_ = 30 if b - a > 60 else 8; k = S(a - e_, a + e_ / 3, m) * S(b + e_, b - e_ / 3, m) * S(r1 + soft, r1, r) * S(r0 - 2.5, r0, r) * (side == sd); out = out + (road + up - out) * k
    for a, b, w in MORAINE:
        k = w * S(a - 200, a + 300, m) * S(b + 200, b - 300, m) * S(13, 60, r) * S(1300, 700, r); wx, wy = x + 40 * noise(x, y, 300, 5), y + 40 * noise(x, y, 300, 6); out = out + k * (5.5 * np.maximum(0, noise(wx / 1.7, wy, 74, 1) + .15) ** 1.2 + 2.6 * noise(wx, wy, 33, 2) - 1.) * S(13, 90, r)
    ex, ey = W.pos(29470); hd = math.radians(W.head(29440)); beyond = S(-60, 60, (x - ex) * math.sin(hd) + (y - ey) * math.cos(hd)) * (np.hypot(x - ex, y - ey) < 3000)
    for a, b, sd, r0, reach, drop, fall in FLATS:
        k = (1 - beyond) * S(a - 60, a + 160, m) * S(b + 60, b, m) * S(reach + 160, reach, r) * S(r0 - 2, r0 + 5, r) * (side == sd); plane = np.maximum(road - drop * S(r0, r0 + 22, r) - fall * np.maximum(r - r0, 0), rivers.near(rivers.BRAID, x, y)[2] + 1.5 if sd > 0 else 0) + 1.1 * noise(x, y, 61, 7) * S(20, 70, r) + .5 * noise(x, y, 19, 8) * S(14, 40, r); out = out + (np.clip(out, plane - 1.2, plane) - out) * k
    # before the finish the land falls away to the river, ahead as well as to the right
    d = np.hypot(x - ex, y - ey); of, al, lv = rivers.near(rivers.BRAID, x, y)
    k = beyond * S(1500, 1100, d) * S(9, 60, r); plane = np.maximum(W.ele(29470) - .4 - .060 * np.maximum(r - 8, 0), np.where(np.abs(of) < 900, lv, 2508) + 1.6) + 1.1 * noise(x, y, 61, 7) * S(20, 90, r); out = out + (np.minimum(out, plane) - out) * k
    # the river's gravel and its braids
    a = np.abs(of); bed = lv + 1.0 + .55 * noise(x, y, 37, 11) + .25 * noise(x, y, 11, 12); k = S(9, 26, r); out = out + (np.minimum(out, bed + np.maximum(0, a - 125) * .24) - out) * k; out = np.where((a < 135) & (r > 26), np.maximum(out, bed - .3), out)
    for o, w in rivers.braids(al): e = np.abs(of - o); out = np.where((a < 1e5) & (r > 22), np.minimum(out, lv - 2.2 + 3.4 * S(w * .72, w * 1.25, e) + np.maximum(0, e - w * 1.25) * 9), out)
    # a ledge in the cliff for the bridge's far end
    from hunza.sights import bridge_ends; (_, (bx, by), top) = bridge_ends(W); e = np.hypot(x - bx, y - by); out = out + (top - .6 - out) * S(26, 11, e)
    # the lake's upper arm under the rope bridge: its bed, and no land lower than its water near by
    of, al, lv = rivers.near(rivers.ARM, x, y); a = np.abs(of); k = S(12, 40, r); out = np.where((a < 420) & (r > 12), np.maximum(out, lv + 1.2 + .4 * noise(x, y, 23, 4)), out); cut = lv - 2.6 + 3.8 * S(48, 66, a) + np.maximum(0, a - 66) * .9; out = out + (np.minimum(out, cut) - out) * k * (a < 240)
    return out


_G = {}
def ground_at(x, y):
    """the baked ground's height at a place (metres east and north), the fine grid where there is one"""
    if not _G:
        G = _G['g'] = Grid(PATH); F = G.H['fine']; _G['at'] = {b: k for k, b in enumerate(F['blocks'])}
    G = _G['g']; H, F = G.H, G.H['fine']; la, lo = W.ll(x, y); j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); B = F['block']; k = _G['at'].get(int(j) // B * F['bnx'] + int(i) // B)
    a, y0, x0 = (G.fine[k], j % B, i % B) if k is not None else (G.coarse, j / H['coarse']['step'], i / H['coarse']['step']); return float(ndimage.map_coordinates(a, [[y0], [x0]], order=1, mode='nearest')[0])


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'; down = backdrop(G); G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)) for q in (la, lo)), down)); G.save(NOTE)
    d = json.load(open(FAR)); assert NOTE not in d.get('edits', []); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] + Z[::-1] / 110540; lo = d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0])))
    x, y = W.xy(la, lo); cap, k = ceiling(x, y); env = ndimage.gaussian_filter(ndimage.maximum_filter(h, 5), 2); fac = np.clip((np.minimum(cap, 9000) - 2540) / np.maximum(env - 2540, 1), .02, 1) * k + (1 - k); low = np.where(h > 2540, 2540 + (h - 2540) * np.minimum(1, ndimage.gaussian_filter(fac, .8)), h) - 40 * k
    d['h'] = base64.b64encode(np.clip(np.round(low - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
