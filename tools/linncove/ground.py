#!/usr/bin/env python3
"""The land shaped by hand in the baked ground (owner, 24 Dec 2026: viaduct, mountain and manor may be larger): Grandfather Mountain two fifths higher above 1,420 m, near and far; a cove cut under the
Linn Cove Viaduct so that it stands on tall piers, and smaller ones under its neighbours; a lawn and a level seat for the manor beside the road; Price Lake's bank let down so that the lake is seen from the saddle.
Run once after tools/build_terrain_grid.py and tools/far_terrain_route.py (it refuses a second time):   python3 tools/linncove/ground.py"""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from linncove.way import Way, ROOT
NOTE = 'tools/linncove/ground.py'; w = Way()
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
FOOT, MORE = 1420., .42                        # Grandfather: from this height up, this much more of what stands above it
COVES = [(22982, 31, 40, 86), (23097, 27, 46, 98), (23208, 31, 40, 106), (22212, 18, 26, None), (21168, 16, 20, None), (21955, 14, 20, None), (20366, 13, 26, None), (20085, 11, 16, None)]      # ravines under the bridges: metre, how deep below the deck, half the width of its floor, the compass way it falls (None: square to the road)
MANOR = (5830, -74)


def higher(h, la, lo, k=MORE):
    on = S(36.066, 36.078, la) * S(36.150, 36.136, la) * S(-81.880, -81.866, lo) * S(-81.772, -81.786, lo); over = np.maximum(h - FOOT, 0); return h + over * k * on * S(0, 60, over)


def cove(h, x, y, q):
    """A ravine from the slope above the road down across it, its floor falling more gently than the hillside until the two meet: open below, so that the piers show their whole height."""
    m, deep, half, way = q; cx, cy = w.xy(m); a = np.radians((w.head(m) - 90) if way is None else way); dx, dy = np.sin(a), np.cos(a); u = (x - cx) * dx + (y - cy) * dy; v = np.abs(-(x - cx) * dy + (y - cy) * dx + 7 * np.sin(u / 31 + m)); road = w.ele(m)
    floor = road - deep * np.interp(-u, [-1, 9, 26, 42], [1, .94, .58, .10]) + 1.5 * np.maximum(-u - 42, 0) - .15 * np.maximum(u, 0); wall = floor + np.maximum(v - half * np.interp(u, [-60, 0, 220], [.55, 1, 2.1]), 0) * .85; k = 3.; over = h - wall; soft = np.where(over > -k, np.where(over < k, (over + k) ** 2 / (4 * k), over), 0); return h - soft * S(420, 330, np.hypot(u, v))


def shape(h, la, lo):
    out = higher(np.array(h, float), la, lo); x, y = w.local(la, lo)
    for q in COVES: out = cove(out, x, y, q)
    sx, sy = w.xy(22775, -205); out = out - 24 * np.exp(-(((x - sx) / 150) ** 2 + ((y - sy) / 150) ** 2)) * S(.0, 40, np.hypot(x - w.xy(22700)[0], y - w.xy(22700)[1]) - 40)      # the spur before the viaduct, seen from km 21-21.7, let down
    r, m, lat, road = w.near(la, lo); near = r < 420
    if near.any():
        o, rr, mm, ll, rd = out[near], r[near], m[near], lat[near], road[near]
        # the manor's lawn: nothing higher than the road between km 5.05 and the house, then a level seat for it
        on = S(5000, 5080, mm) * S(6040, 5960, mm) * S(-8, -16, ll) * S(-260, -190, ll); cap = rd - .5 - .012 * np.maximum(-ll - 10, 0); o = o + (np.minimum(o, cap) - o) * on
        mx, my = w.xy(*MANOR); d = np.hypot(x[near] - mx, y[near] - my); top = w.ele(MANOR[0]) - 1.0; o = o + (top - o) * S(105, 52, d)
        # Price Lake: the bank falls evenly from the road to just above the water
        on = S(10140, 10230, mm) * S(11150, 11060, mm) * S(-5, -9, ll) * S(-210, -170, ll); bank = np.maximum(1031.5, rd - .5 - .20 * np.maximum(-ll - 6, 0)); o = o + (np.minimum(o, bank) - o) * on
        out[near] = o
    return out


def main():
    p = os.path.join(ROOT, 'routes/scenes/linncove-terrain.grid.bin.gz'); G = Grid(p)
    if NOTE in G.H.get('provenance', {}).get('edits', []): sys.exit('already shaped: build the grid and the far land again first')
    G.each(shape); G.save(NOTE)
    p = os.path.join(ROOT, 'routes/scenes/linncove-far.json'); F = json.load(open(p)); n, c = F['n'], F['cellM']; q = np.frombuffer(base64.b64decode(F['h']), '<u2').astype(float).reshape(n, n); k = w.kx / np.cos(np.radians((w.P[:, 0].min() + w.P[:, 0].max()) / 2)); J, I = np.mgrid[0:n, 0:n]; half = (n - 1) / 2
    la = F['center'][0] - (J - half) * c / k; lo = F['center'][1] + (I - half) * c / (k * np.cos(np.radians(F['center'][0]))); h = q + F['base']; new = higher(h, la, lo, .62); print('far land', round(h[(la > 36.07) & (la < 36.14) & (lo > -81.87) & (lo < -81.78)].max()), '→', round(new.max()))
    F['h'] = base64.b64encode(np.clip(np.round(new - F['base']), 0, 65535).astype('<u2').tobytes()).decode(); F['note'] += ' · ' + NOTE; json.dump(F, open(p, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
