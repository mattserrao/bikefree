#!/usr/bin/env python3
"""The land shaped by hand, in the baked ground: the crater's floor let down and set with cinder cones larger than life, the rim cut open towards them in three places (Leleiwi, the rim road, the visitor centre) and before the finish,
a red cone beside the road at km 8.7, the young lava flow raised over the slope at km 3.5–5.1. The coarse land the phones' version draws far off gets the same.
Run once after tools/build_terrain_grid.py haleakala and tools/relief.py haleakala (it refuses a second time: git checkout the two files first):   python3 tools/haleakala/ground.py"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from haleakala import way
from haleakala.land import BENCH, CONES, KX, KY, LAT0, LON0, PADS, ROADCONE, S, cone, flow, inside, latlon, noise, xy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/haleakala-terrain.grid.bin.gz'); FAR = os.path.join(ROOT, 'routes/scenes/haleakala-far.json'); NOTE = 'tools/haleakala/ground.py'
# from where, to where, and how high on it must stay clear: (metres along, cone or place, height), and how the opening widens
EYES = [(m, (20.7384, -156.2076), 2215, 70, .42) for m in range(11500, 11640, 20)] + [(m, (20.7420, -156.2790), 2230, 60, .30) for m in range(12480, 13180, 50)] + [(m, (20.7150, -156.2262), 2520, 90, .40) for m in range(14620, 15300, 60)] + [(m, (20.7165, -156.2235), 2480, 120, .55) for m in range(15300, 16420, 60)] + [(m, (20.7180, -156.2190), 2440, 110, .55) for m in range(16420, 16900, 40)] + [(m, (20.7170, -156.2200), 2420, 140, .60) for m in range(16900, 17557, 60)]


def shape(W, floor, coarse=None):
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = xy(la, lo); r, m, side, _ = (np.asarray(q).reshape(h.shape) for q in W.near(la, lo)); far = S(120, 420, r)
        ins = inside(x, y); h = h - 120 * S(40, 620, ins) * S(2680, 2380, h) * far
        # the crater's wall brought up to the rim road: from a lip a few metres off the asphalt down to the floor, in buttresses
        wm = m + 420 * (noise(x, y, 340, 64) - .5) * S(60, 420, r) + 190 * (noise(x, y, 130, 65) - .5) * S(40, 200, r); on = S(14560, 14960, wm) * S(17330, 16960, wm) * (side < 0); w = r * (1 + .50 * (noise(x, y, 150, 60) - .5) + .34 * (noise(x, y, 58, 61) - .5) * S(40, 160, r)); road = np.asarray(W.near(la, lo)[3]).reshape(h.shape); low = 2395 + 70 * (noise(x, y, 330, 62) - .5) + 45 * (noise(x, y, 120, 63) - .5)
        cap = np.maximum(road - .4 - .52 * np.clip(w - 7, 0, 9) - 1.02 * np.clip(w - 16, 0, None), low + .06 * np.clip(1500 - r, 0, None)); h = np.where((h > cap) & (r > 6), h - (h - cap) * on * S(6, 14, r), h)
        for i, (_, a, b, H, *_c) in enumerate(CONES):
            cx, cy = xy(a, b); q, u = cone(x, y, cx, cy, H, seed=i); k = S(1.18, .9, u); h = np.where(u < 1.18, np.maximum(h * (1 - .0 * k), floor[i] + q) * k + h * (1 - k), h)
        cx, cy = xy(*W.at(ROADCONE[1], ROADCONE[2])); q, u = cone(x, y, cx, cy, ROADCONE[3], k=.58, seed=20); h = h + np.where(u < 1.18, np.maximum(q, 0), 0) * S(24, 62, r)
        k, _, rough = flow(W, la, lo); h = h + k * S(7.5, 17, r) * (.8 + 4.6 * rough) + k * S(20, 60, r) * 2.4
        road = np.asarray(W.near(la, lo)[3]).reshape(h.shape)
        for a, b, sd, wide in BENCH: k = S(a - 20, a + 5, m) * S(b + 20, b - 5, m) * (side == sd) * S(wide + 11, wide + 3, r); h = h + (np.clip(h, road - .5, road + .25) - h) * k * (r > 4)
        for a, right, R, up in PADS: cx, cy = xy(*W.at(a, right)); k = S(R + 11, R + 1, np.hypot(x - cx, y - cy)) * (r > 5); h = h + (W.ele(a) + up - h) * k
        cut = np.zeros(h.shape)
        for m0, to, clear, w0, w1 in EYES:
            ex, ey = xy(*W.at(m0)); eye = W.ele(m0) + 2.0; tx, ty = xy(*to); D = math.hypot(tx - ex, ty - ey); ux, uy = (tx - ex) / D, (ty - ey) / D; dx, dy = x - ex, y - ey; along = dx * ux + dy * uy; off = np.abs(dy * ux - dx * uy); wide = w0 + w1 * np.clip(along, 0, None)
            c = S(wide * 1.7 + 60, wide, off) * S(10, 60, along) * S(D - 500, D - 900, along); plane = eye + (clear - eye) * along / D - 2.5; cut = np.maximum(cut, np.maximum(0, h - plane) * c)
        h = h - cut * S(6.5, 24, r) * (.97 - .05 * noise(x, y, 90, 8))
        # the road's own bed: no hillside over it when it is seen from a bend above
        rim = 26 if h.shape == coarse else 7.5; bed = road - (1.4 if h.shape == coarse else .5) + 1.05 * np.clip(r - rim, 0, None); return np.where(r < rim + 45, np.minimum(h, bed), h)
    return fn


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'; W = way()
    from scipy import ndimage
    H = G.H; c = G.coarse; at = lambda la, lo: float(ndimage.map_coordinates(c, [[(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1)], [(lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)]], order=1)[0])
    floor = [min(at(a, b), *(at(*latlon(xy(a, b)[0] + math.cos(t) * 420, xy(a, b)[1] + math.sin(t) * 420)) + 30 for t in np.arange(0, 6.2, .8))) - 120 for _, a, b, *_ in CONES]; floor[0], floor[1] = 2375, 2270; print([round(q) for q in floor])
    fn = shape(W, floor, G.coarse.shape); G.each(fn); G.save(NOTE)
    d = json.load(open(FAR)); assert NOTE not in d.get('edits', []); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] - Z / 110540; lo = d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0])))
    # (which way its rows run: the summit must come out high)
    hi = lambda la: h[np.unravel_index(np.argmin((la - 20.7097) ** 2 + (lo + 156.2535) ** 2), h.shape)]
    if hi(la) < hi(la[::-1]): la = la[::-1]
    near = np.hypot(*xy(la, lo)) < 9000; g = h.copy(); g[near] = fn(h[near][None], la[near][None], lo[near][None])[0]; h = g - 25 * near; d['h'] = base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
