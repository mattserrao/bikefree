#!/usr/bin/env python3
"""[big sur treatment, 24 Dec 2026] The land shaped by hand. The survey gives this coast a smooth green shelf between the road and the sea: here coves bite in to the road's edge between points of rock, south of Rocky Creek the hillside goes down in one steep brown
slope with a dark cliff at its foot, the grass spur and the knoll that hid Bixby Bridge are lower (the owner's choice), the Little Sur has its lagoon, and houses have level ground.
Always starts from the grid as built (git: BASE), so it can be run again:      python3 tools/bigsur/ground.py && python3 tools/bigsur/cover.py && python3 tools/bigsur_scenes.py"""
import json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from amalfi.ground import sampler
from bigsur import way as W
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BASE = 'adb247f56b12e93a1aa4657158f76e2abdab79df'; GRID = 'routes/scenes/bigsur-terrain.grid.bin.gz'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
noise = lambda x, y, w, seed=0: np.sin(x / w + seed + 1.7 * np.sin(y / w * .7 + seed * 2)) * .5 + np.sin(y / w * 1.3 + 2 * np.sin(x / w * .6 + seed)) * .5

# the coves: metre, half its width along the road, how near its rim comes to the road's middle
COVES = [(60, 90, 24), (250, 60, 34), (2150, 45, 26), (2330, 70, 22), (2960, 80, 46), (3350, 110, 24), (3650, 80, 15), (4060, 60, 26), (4330, 75, 14), (4900, 70, 34), (5210, 60, 24), (5470, 70, 24), (6180, 90, 18), (6480, 70, 26), (6760, 80, 15), (6960, 55, 26), (7270, 80, 17), (7680, 90, 14), (7960, 100, 14), (8160, 60, 24), (8720, 90, 40),
         (10560, 110, 13), (11050, 90, 20), (11240, 70, 15), (11950, 110, 44), (12380, 90, 34), (12930, 100, 13)]
SHELF = (330, 13080)      # where there is a shelf to cut into
# the great slope: from, to, how far out it begins, how steep it goes down (m per m)
SLOPES = [(2230, 2560, 8.4, .40), (2820, 4420, 8.4, .44), (6120, 7640, 8.4, .46), (8080, 8560, 8.4, .5), (8660, 9120, 8.4, .42), (9480, 9870, 8.4, .30), (10380, 11240, 8.4, .5), (11560, 12280, 8.4, .44), (12680, 13080, 9, .6), (13080, 14480, 9, .80), (14740, 15120, 9, .95), (15120, 15588, 7.6, 1.45), (15836, 16150, 9, .95), (16150, 17120, 9, .62), (17120, 17420, 9, .85), (17420, 18420, 9, 1.0), (18420, 20360, 9, .95), (22060, 23360, 10, .72)]
# lines kept open: from (metre, right, how high over the road), to (lat, lon, height above the sea), half the width at the far end
BIXBY = W.at(15714); ROCKY = W.at(14612)
SEEN = [((m, -1.5, 2.4), (*W.at(15690, 0), 34), 40) for m in range(15400, 15480, 35)] + [((m, 1.5, 3.2), (*W.at(15730, 0), 44), 80) for m in (17330, 17380, 17430, 17470)] + [((m, 0, 2.6), (*ROCKY, 14), 55) for m in (13250, 13450, 13650, 13850, 13950)]
# level ground: from, to, side, nearest and farthest from the road's middle, how high over the road
BENCHES = [(17394, 17446, 1, 4, 15.5, -.25), (18910, 18950, 1, 4, 14.5, -.25), (300, 365, 1, 9, 31, -.5), (3452, 3484, 1, 6, 15.5, -.25), (40, 190, -1, 9, 44, .5), (430, 520, -1, 9, 30, .3), (760, 840, -1, 9, 30, .3), (2655, 2745, 1, 9, 31, -.5), (6205, 6295, -1, 9, 31, .5), (7260, 7350, -1, 9, 32, .3), (26440, 26520, -1, 9, 42, .3), (27130, 27230, -1, 9, 38, .3), (4110, 4190, -1, 9, 32, .3), (8500, 8580, -1, 9, 32, .3), (10960, 11040, -1, 9, 32, .3), (21940, 22020, -1, 9, 42, .3), (4975, 5065, -1, 9, 38, .2), (12340, 12440, -1, 6, 18, .1), (12560, 12640, -1, 9, 32, .3), (15545, 15584, -1, 5, 11.5, .05), (24170, 24250, 1, 9, 42, -.4), (24860, 25060, -1, 9, 44, .3), (30440, 30500, -1, 9, 26, .2), (30930, 30990, 1, 9, 26, -.3), (31340, 31400, -1, 9, 26, .2), (31900, 31960, -1, 9, 26, .2), (32300, 32420, 1, 8, 28, -.4), (32470, 32990, 1, 7, 29, -.4), (32500, 32990, -1, 7, 26, .2)]
LIGHT = (36.3064 - 75 / 111320, -121.9014 + 95 / 89600, 132., 54)      # Point Sur's top, level for the lighthouse and its houses: where, how high, how wide
EASE = ((0, 1500, .55), (2050, 3300, .6), (3300, 9000, .6), (10050, 12500, .6), (12650, 15080, .66), (15840, 17150, .66), (17600, 20700, .72), (21200, 24000, .6), (25900, 29700, .55), (29700, 32990, .7))


def original(): p = '/dev/shm/bigsur-before.gz'; open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{GRID}'], cwd=ROOT, capture_output=True, check=True).stdout); G = Grid(p); os.remove(p); return G


def rims(h):
    """Every 10 m along the road: how far out the shelf ends (the coves' rims, the natural edge elsewhere), and how much of it to cut."""
    ms = np.arange(0, W.END + 1, 10.); D = np.array([next((r for r in range(6, 640, 6) if h(*W.at(m, r)) < .5), 640) for m in ms], float); D = ndimage.gaussian_filter1d(ndimage.median_filter(D, 7), 3); rim = np.clip(D - 34, 30, 420)
    for m0, w, r0 in COVES: k = np.exp(-((ms - m0) / w) ** 4); rim = np.minimum(rim, r0 + (rim - r0) * (1 - k) if np.ndim(rim) else rim)
    on = S(SHELF[0] - 330, SHELF[0], ms) * S(SHELF[1] + 60, SHELF[1] - 60, ms) * S(430, 330, D); return ms, rim, np.maximum(on, S(300, 200, ms))


def river():
    """The Big Sur River as it runs here: beside the road from the village down, near enough to be seen."""
    pts = [(32985, 47), (32900, 41), (32800, 37), (32700, 34), (32600, 38), (32500, 44), (32400, 41), (32280, 36), (32150, 40), (32000, 46), (31850, 40), (31700, 36), (31560, 40), (31400, 50), (31200, 64), (31000, 58), (30850, 74), (30650, 88), (30450, 66), (30250, 52), (30080, 58), (29900, 90), (29700, 118), (29500, 122), (29300, 100), (29100, 84), (28900, 92), (28700, 104), (28500, 128), (28300, 170), (28100, 230)]
    out = []
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        for k in range(8): t = k / 8; m = a + (b - a) * t; out.append((m, ra + (rb - ra) * t))
    return out


def shape(h0, la, lo, ms, rim, on, riv):
    shp = np.shape(h0); h = np.array(h0, float).ravel(); la, lo = np.broadcast_to(la, shp).ravel(), np.broadcast_to(lo, shp).ravel(); r, m, side, road = W.near(la, lo); near = r < 1700
    if not near.any(): return h.reshape(shp)
    x, y = W.xy(la, lo); sea = side > 0; old = h.copy()
    # the shelf: down gently from the road, broken off at its rim; dark rock below it, and the water in the coves
    k = np.interp(m, ms, on) * sea * (r < 640); R = np.interp(m, ms, rim) * (1 + .10 * noise(x, y, 19, 1)) + 3.5 * noise(x, y, 11, 4); R = np.maximum(R, 11); st = 1.75 + .5 * noise(x, y, 27, 3) + .3 * noise(x, y, 12, 5)
    top = road - .5 - .075 * np.maximum(r - 9, 0); foot = -4.5 + 6.5 * np.clip(noise(x, y, 14, 8), 0, 1) ** 2 - .06 * np.maximum(r - R - 46, 0); face = np.where(r < R, top, np.maximum(road - .5 - .075 * np.maximum(R - 9, 0) - st * (r - R), foot)); h = np.where(k > 0, h + (np.minimum(h, face) - h) * k, h)
    # the great slope: steep brown hillside, gullies down it, a cliff of dark rock at the foot
    for a, b, r0, q in SLOPES:
        w = S(a - 60, a + 60, m) * S(b + 60, b - 60, m) * sea * (r < 900)
        if not (w > 0).any(): continue
        gully = np.clip(noise(m, r * .22, 23, a % 7), 0, 1); s = q * (1 + .16 * noise(x, y, 47, 2) + .10 * noise(x, y, 17, 6)); out = np.maximum(r - r0 - 2.2 * noise(x, y, 21, 9), 0); up = road - .5 - s * out - 5.5 * gully * S(6, 40, out); cliff = (24 if q > .6 else 16) + 9 * noise(x, y, 63, 5)
        up = np.where(up < cliff, cliff - (cliff - up) * 2.3, up); up = np.maximum(up, -5 + 7 * np.clip(noise(x, y, 15, 8), 0, 1) ** 2); h = h + (np.minimum(h, up) - h) * w
    # the lines of sight
    for (m0, r1, dy), (tla, tlo, ty), half in SEEN:
        ex, ey = W.xy(*W.at(m0, r1)); tx, ty2 = W.xy(tla, tlo); dx, dy2 = tx - ex, ty2 - ey; L = math.hypot(dx, dy2); u = ((x - ex) * dx + (y - ey) * dy2) / L; v = np.abs((x - ex) * dy2 - (y - ey) * dx) / L; z = W.ele(m0) + dy; line = z + (ty - z) * u / L - 2.5; wide = 12 + half * np.clip(u / L, 0, 1); q = S(wide + 45, wide, v) * S(4, 16, u) * S(L - 4, L - 40, u) * S(8, 26, r) * sea; h = np.where((q > 0) & (h > line), h + (line - h) * q, h)
    # the inland bank outside the rock: no steeper than a hillside (steeper ground is shaded in flat facets)
    for a, b, q in EASE: w = S(a - 40, a + 30, m) * S(b + 40, b - 30, m) * (~sea) * (r > 6) * S(120, 60, r); cap = road + np.maximum(r - 8, 0) * q + .4; h = np.where(h > cap, h + (cap - h) * w, h)
    # Bixby's canyon keeps its walls clear of the road; the beach at its mouth and the Little Sur's lagoon
    for (bm, br), rad, z in (((15705, 150), 62, 1.6), ((15690, 235), 55, -1.2), ((7690, 95), 45, 1.5), ((9700, 190), 60, 1.4), ((9500, 205), 60, 1.4), ((9900, 180), 60, 1.4)):
        a, b = W.xy(*W.at(bm, br)); d = np.hypot(x - a, y - b); h = np.where(d < rad + 40, h + (np.minimum(h, z + .03 * d) - h) * S(rad + 40, rad * .6, d), h)
    lag = [(20930, 60, 34, -1.6), (20900, 130, 46, -1.8), (20860, 215, 55, -1.8), (20820, 300, 60, -1.6), (20800, 390, 48, -1.4)]
    for bm, br, rad, z in lag: a, b = W.xy(*W.at(bm, br)); d = np.hypot(x - a, y - b) * (1 + .12 * noise(x, y, 23, 3)); h = np.where(d < rad + 60, h + (np.minimum(h, z + np.maximum(d - rad, 0) * .09) - h) * S(rad + 60, rad + 14, d) * np.maximum(S(21170, 21110, m), S(150, 210, r)), h)      # (never under the road where it climbs out of the valley)
    # level ground for houses
    a, b = W.xy(LIGHT[0], LIGHT[1]); d = np.hypot(x - a, y - b); h = np.where(h > 1.5, 1.5 + (h - 1.5) * (1 + .34 * S(460, 260, d)), h); h = h + (LIGHT[2] - h) * S(LIGHT[3] + 95, LIGHT[3], d)      # (the rock a third higher than life: it stands 1.3 km from the road)
    for a, b, sd, r0, r1, dy in BENCHES: lat = r * side * sd; w = S(a - 16, a + 4, m) * S(b + 16, b - 4, m) * S(r0 - 4, r0, lat) * S(r1 + 16, r1, lat); h = h + (road + dy - h) * w
    # the river's bed in the valley, its banks low enough to see the water over them
    from scipy.spatial import cKDTree; P = np.array([(*W.xy(*W.at(a, b)), W.ele(a)) for a, b in riv]); q = (m > 27900) & (r < 330); 
    if q.any():
        d, i = cKDTree(P[:, :2]).query(np.c_[x[q], y[q]]); lv = LEVEL[i]; hh = h[q]; bed = lv - .9 + np.maximum(d - 5.5, 0) * .16; bank = np.minimum(hh, bed); w = S(46, 24, d) * S(8, 13, r[q]); hh = hh + (bank - hh) * w; hh = np.where(d < 9, np.minimum(hh, lv - .5), hh); h[q] = hh
        clear = (r[q] > 6.5) & (side[q] > 0) & (m[q] > 31500); cap = road[q] - .5 - .05 * np.maximum(r[q] - 8, 0); near2 = S(40, 26, r[q]); h[q] = np.where(clear & (h[q] > cap), h[q] + (cap - h[q]) * near2, h[q])
    return h.reshape(shp)


LEVEL = None
def main():
    global LEVEL
    G = original(); h = sampler(G); riv = river(); lv = np.array([W.ele(a) - np.interp(b, [30, 60, 120, 230], [3.0, 5, 11, 17]) for a, b in riv]); LEVEL = np.minimum.accumulate(ndimage.gaussian_filter1d(lv, 4)); q = rims(h); G.each(lambda a, la, lo: shape(a, la, lo, *q, riv)); G.path = os.path.join(ROOT, GRID); G.save('tools/bigsur/ground.py'); new = sampler(G)
    # what lies beside the road, for the parts that stand things there: how high the ground lies over the road, every 10 m; where it falls away; the river
    rel = {n: [[round(new(*W.at(m, k * r)) - W.ele(m), 1) for r in (6.5, 9, 13, 20, 28, 40, 55, 70, 90, 130)] for m in range(0, W.END + 1, 10)] for n, k in (('left', -1), ('right', 1))}
    sea = [next((r for r in range(8, 700, 4) if new(*W.at(m, r)) < .4), 0) for m in range(0, W.END + 1, 10)]
    json.dump({'rel': rel, 'sea': sea, 'river': [[*W.at(a, b), round(float(z), 1)] for (a, b), z in zip(riv, LEVEL)][::3]}, open(os.path.join(HERE, 'land.json'), 'w'), separators=(',', ':')); print('sea within 60 m of the road on', sum(0 < s < 60 for s in sea) / len(sea), 'of the way out')


if __name__ == '__main__': main()
