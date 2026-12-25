#!/usr/bin/env python3
"""[skaneateles treatment, 24 Dec 2026] The land shaped by hand in the baked ground: no hump or rise between the saddle and the lake on its side of the road, no raw bank at the road's edge, a level seat under each large house and barn, a terrace at
the overlook and at the finish, a rock glen for the brook on Nunnery Road. Run once after tools/build_terrain_grid.py skaneateles (it refuses a second time):   python3 tools/skaneateles/ground.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from skaneateles import LAKE, way
from skaneateles.layout import BIG, FALLS, HOMES, SHOPS, VIEW, YARD
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/skaneateles/ground.py'; P = os.path.join(ROOT, 'routes/scenes/skaneateles-terrain.grid.bin.gz')
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); bay = lambda m, a, b, e=40: S(a - e, a + 3, m) * S(b + e, b - 3, m); W = way()
KEEP = [(9560, 10220)]      # the gully keeps its banks


def seats(z):
    """(x, y, unit along, unit out, half along, half out, height): the ground's own height there, near the road's"""
    out = []; sg = lambda sd: 1 if sd == 'right' else -1
    def seat(m, sd, lat, a, b, turn=0, lo=-3.2, hi=2.4): la, lo_ = W.at(m, sg(sd) * lat); g = float(z(la, lo_)); r = W.ele(m); h = np.radians(W.head(m) + turn); out.append((*W.xy(m, sg(sd) * lat), np.sin(h), np.cos(h), a, b, float(np.clip(g, r + lo, r + hi))))
    for n, m, sd, lat, a, b, t, k in BIG: seat(m, sd, lat, a * k + 1.5, b * k + 1.5, -t if sd == 'left' else t, *((-60, 0) if lat > 100 else (-.9, 2.4) if sd == 'right' else ()))
    for m, sd, n, o in HOMES: seat(m, sd, o + 6.5, 8.5, 9, 0, -1.6, 1.2)
    for n, m, sd in SHOPS: seat(m, sd, 15.5, 6, 9.5, 0, -.25, -.15)
    for (x, y, h), a, b in zip(YARD()['xy'], (17, 9), (20, 7)): r = W.ele(21788); out.append((x, y, np.sin(h), np.cos(h), b, a, r + .1))
    return out


def main():
    G = Grid(P); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    from scipy.ndimage import map_coordinates
    H, C = G.H, G.coarse.copy(); z = lambda la, lo: map_coordinates(C, [np.atleast_1d((H['north'] - la) / (H['north'] - H['south']) * (C.shape[0] - 1)), np.atleast_1d((lo - H['west']) / (H['east'] - H['west']) * (C.shape[1] - 1))], order=1)[0]
    SE = seats(z); FX = W.xy(FALLS[0], -FALLS[2])

    def shape(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); out = np.array(h, float); out[np.abs(out - LAKE) < .32] = LAKE - 2.4; h = out.copy();      # (the lake's bed well under its water: it came through it in flat green patches)
        r, m, lat, road = (np.asarray(q).reshape(h.shape) for q in W.near(la, lo)); near = (r < 620) | (r < 1500) & (lat > 0) & ((m > VIEW - 400) & (m < VIEW + 900) | (m > 17300) & (m < 18900))
        if not near.any(): return out
        o, r, m, lat, road = out[near], r[near], m[near], lat[near], road[near]; x, y = W.local(la[near], lo[near]); wet = o < LAKE + .35; was = o.copy(); inland = 1 - S(9500, 9700, m) * 0
        free = 1 - np.max([bay(m, a, b, 60) for a, b in KEEP], axis=0)
        # toward the lake nothing stands higher than the line from the road's edge down
        fall = np.where(m < 1450, .03, np.where(m < 9500, .055, .05)); cap = road - .25 - fall * np.maximum(r - 7, 0); k = (lat > 0) * free * S(4.5, 9, r) * S(600, 420, r); o = o + (np.minimum(o, np.maximum(cap, LAKE + .5)) - o) * k * ~wet
        # below the overlook, and below the sunflowers, the hill falls away at one in eight, or its own brow hid the lake
        k = bay(m, VIEW - 170, VIEW + 640, 180) * (lat > 0) * S(12, 34, r) * S(1450, 1000, r); o = o + (np.minimum(o, np.maximum(road - .4 - .122 * np.maximum(r - 12, 0), LAKE + 2.5)) - o) * k * ~wet
        k = bay(m, 17620, 18420, 220) * (lat > 0) * S(12, 40, r) * S(1450, 1000, r); o = o + (np.minimum(o, np.maximum(road - .4 - .115 * np.maximum(r - 12, 0), LAKE + 2.5)) - o) * k * ~wet
        # the banks beside the road: never steeper than one in three close by, both sides
        d = np.maximum(r - 5.0, 0); lim = .22 + .10 * np.minimum(d, 7) + .36 * np.maximum(d - 7, 0); lo_, hi_ = road - lim, road + lim * .9; q = S(46, 24, r) * ~wet; o = o + (np.clip(o, np.where(lat > 0, np.maximum(lo_, LAKE - .2), lo_), hi_) - o) * q
        # terraces: the overlook, the finish
        for a, b, wide, dy in ((VIEW - 34, VIEW + 40, 15, -.12), (21560, 21798, 15, -.15)): k = bay(m, a, b, 30) * (lat > 0) * S(wide + 17, wide, r); o = o + (road + dy - o) * k
        k = bay(m, 21500, 21798, 40) * (lat < 0) * S(26, 13, r); o = o + (road - .15 - o) * k
        k = (m >= 21790) * S(260, 200, r); o = o + (np.minimum(o, road - .15 + .20 * np.maximum(r - 16, 0)) - o) * k; k = (m >= 21796) * S(34, 14, r); o = o + (road - .15 - o) * k
        k = S(21480, 21620, m) * (lat < 0) * S(240, 190, r); o = o + (np.minimum(o, road - .15 + .24 * np.maximum(r - 14, 0)) - o) * k      # (and the hill behind it no steeper than a meadow)
        # past the finish line the land turns evenly from the open side to the hill's, with no step on the road's own line
        e = W.xy(21788, 0); hh = np.radians(W.head(21786)); al = (x - e[0]) * np.sin(hh) + (y - e[1]) * np.cos(hh); ac = (x - e[0]) * np.cos(hh) - (y - e[1]) * np.sin(hh); t = np.clip(-ac / np.maximum(r, 1) / .95, 0, 1); t = t * t * (3 - 2 * t)
        k = S(-4, 14, al) * (ac < 0) * S(600, 420, r) * ~wet; o = o + (np.minimum(o, road - .2 + (.25 * t - .05) * np.maximum(r - 10, 0)) - o) * k
        # the village street and its lake front: a lawn that falls evenly to the water
        k = bay(m, 0, 470, 20) * (lat > 0) * S(12, 20, r) * (~wet); o = o + (np.minimum(o, road - .3 - .055 * np.maximum(r - 12, 0)) - o) * k; k = S(1500, 1420, m) * S(11, 7.5, r) * ~wet; o = o + (road - .17 - o) * k
        # the brook's glen: a rock step across the uphill bank, a notch down its middle
        dm, u = np.abs(m - FALLS[0]), -lat; hill = road + (12.8 + 2.2 * bay(m, FALLS[0] - 26, FALLS[0] - 7, 14)) * np.clip((u - 14.5) / 13.6, 0, 1) + 1.5 * S(28, 60, u); k = S(58, 18, dm) * S(8, 12, u) * S(120, 60, u); o = o + (np.maximum(o, hill) - o) * k; notch = road + np.interp(u, [13, 20, 23.5, 28.5, 31.5, 42], [-2.4, -2.4, 3.2, 3.9, 9.3, 10.6]); k = S(11, 5.5, np.abs(m - FALLS[0] - 3)) * S(8, 12, u) * S(60, 38, u); o = o + (notch - o) * k
        for sx, sy, ax, ay, a, b, t in SE:
            dx, dy = x - sx, y - sy; c = np.abs(dx) + np.abs(dy) < 90
            if c.any(): u, v = np.abs(dx[c] * ax + dy[c] * ay), np.abs(dx[c] * ay - dy[c] * ax); e = np.hypot(np.maximum(u - a, 0), np.maximum(v - b, 0)); k = S(13, 1, e) * S(4.6, 7.5, r[c]); o[c] += (t - o[c]) * k
        out[near] = np.where(wet, was, o); return out
    G.each(shape); G.save(NOTE)


def measure():      # shore.json, from the grid's own lake cells
    G = Grid(P); H, L, F = G.H, G.H['lakes'], G.H['fine']; v = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); out = []
    lake = lambda la, lo: v[int(round((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1) / 2)), int(round((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1) / 2))]
    for m in range(0, 9701, 20): out.append(next((r for r in range(4, 1200, 2) if lake(*W.at(m, r)) == 1), 1200))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shore.json'), 'w')); print(out[::10])
    e = np.argwhere((v == 1) & ~((np.roll(v, 1, 0) == 1) & (np.roll(v, -1, 0) == 1) & (np.roll(v, 1, 1) == 1) & (np.roll(v, -1, 1) == 1))); la = H['north'] - e[:, 0] * 2 / (F['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + e[:, 1] * 2 / (F['nx'] - 1) * (H['east'] - H['west']); x, y = W.local(la, lo); keep = []      # fires round the shore, about every 230 m
    for i in range(len(e)):
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > 230 ** 2 for j in keep): keep.append(i)
    json.dump([[round(float(la[i]), 5), round(float(lo[i]), 5)] for i in keep], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fires.json'), 'w')); print(len(keep), 'fires')


if __name__ == '__main__': measure() if '--shore' in sys.argv else main()
