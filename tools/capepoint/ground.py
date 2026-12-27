#!/usr/bin/env python3
"""[capepoint treatment, 26 Dec 2026] The land by the road to Cape Point shaped by hand in the baked ground (plan.py): the penguins' cove, level places, knolls under the rocks and the Dias Cross, dark water in the heath, the wreck's beach, a calm verge.
It starts from main's own grid each time, so it can be run again:   python3 tools/capepoint/ground.py && python3 tools/southafrica_scenes.py capepoint"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza.ground import noise
from capepoint import plan as P, way as W
S, NOTE = W.S, 'tools/capepoint/ground.py'; REL = 'routes/scenes/capepoint-terrain.grid.bin.gz'; PATH = os.path.join(W.ROOT, REL); BASE = '21511e9'      # (the commit whose grid is untouched: main of v1.144.0)


def pool(x, y, r, m, sd):
    q = np.hypot((m - P.VLEI['m']) / P.VLEI['along'], (r - P.VLEI['r']) / P.VLEI['out']) + .16 * noise(x, y, 46, 11); return q, (sd > 0) & (np.abs(m - P.VLEI['m']) < 420) & (r < 190)
LEVEL = round(min(W.ele(m) for m in range(P.VLEI['m'] - 210, P.VLEI['m'] + 211, 10)) - P.VLEI['drop'], 2)


def shape(h, la, lo):
    x, y = W.xy(la, lo); r, m, sd, road = W.near(x, y); out = np.asarray(h, float).copy()
    # a calm verge everywhere: no bank against the road, and by the sea the land falls away so that the water shows
    k = S(34, 12, r); cap = road + .25 + .20 * np.maximum(0, r - 7) + .25 * noise(x, y, 24, 3) + 40 * S(8100, 8300, m) * S(10600, 10400, m); out = out + (np.minimum(out, cap) - out) * k * .9
    sea = (sd < 0) * S(3950, 4150, m) * S(10500, 10300, m); fall = road - .3 - .42 * np.maximum(0, r - 7.5); out = out + (np.minimum(out, fall) - out) * sea * S(5.5, 9, r) * S(70, 40, r) * (out > 3)
    k = (sd > 0) * S(8080, 8220, m) * S(10520, 10380, m) * S(150, 85, r); lim = road + .3 + .60 * np.maximum(0, r - 7.5) + 1.2 * noise(x, y, 26, 5) * S(12, 24, r); out = out + (np.minimum(out, lim) - out) * k      # (steeper than this the hill's side is drawn in broken facets)
    # the penguins' cove
    k = (sd < 0) * S(P.COVE[0] - 70, P.COVE[0] + 30, m) * S(P.COVE[1] + 70, P.COVE[1] - 30, m) * S(5, 7.5, r) * S(150, 105, r); lay = P.cove_to_sea(r + 5 * noise(x, y, 60, 21) * S(26, 44, r), road) + .35 * noise(x, y, 13, 22) * S(14, 22, r) * S(48, 38, r); out = out + (lay - out) * k
    # knolls under the rocks and the cross
    for q, lat, s, kind in P.TOWERS:
        if np.abs(m - q).min() > 60: continue
        cx, cy = W.pos(q, lat); d = np.hypot(x - cx, y - cy) + 2.4 * noise(x, y, 14, 31); g = W.ele(q); R = 15 * s; out = out + np.maximum(0, np.minimum(out, g + .4) + 1.5 * s - out) * S(R, R * .35, d) * S(8.5, 12, r)
    cx, cy = W.pos(*P.CROSS); d = np.hypot(x - cx, y - cy) + 3 * noise(x, y, 25, 33); out = out + (np.maximum(out, W.ele(P.CROSS[0]) + 6.5) - out) * S(33, 9, d) * S(9, 22, r)
    # dark water
    q, on = pool(x, y, r, m, sd); bed = np.where(q < 1, LEVEL - .35 - 2.4 * np.clip((1 - q) * 2.4, 0, 1), LEVEL + .45 + 1.0 * np.clip(q - 1, 0, 1)); out = np.where(on, out + (bed - out) * S(1.9, 1.25, q) * S(8, 22, r), out)
    # the wreck's beach
    cx, cy = W.pos(*P.WRECK); d = np.hypot((x - cx) / 1.35, y - cy) + 9 * noise(x, y, 60, 41); down = W.near(x, y)[0] - P.WRECK[1]; lay = 1.7 - .040 * down + .25 * noise(x, y, 30, 42); out = out + (lay - out) * S(105, 62, d) * S(130, 170, r)
    # level places
    for a, b, s, r1, u in P.BENCHES:
        e = 24; k = S(a - e, a + 2, m) * S(b + e, b - 2, m) * S(r1 + 15, r1, r) * S(2.6, 4.4, r) * (sd == (1 if s == 'right' else -1)); out = out + (road + u - out) * k
    return out + (road - .12 - out) * S(9.2, 5.2, r)


def main():
    open(PATH, 'wb').write(subprocess.check_output(['git', '-C', W.ROOT, 'show', f'{BASE}:{REL}'])); G = Grid(PATH); H = G.H; big = [np.broadcast_to(q, G.coarse.shape) for q in (0,)]
    G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo))))
    lk = H['lakes']; v = lk['rle']; a = np.concatenate([np.full(v[k + 1], v[k], np.int32) for k in range(0, len(v), 2)]).reshape(lk['ny'], lk['nx']); J, I = np.mgrid[0:lk['ny'], 0:lk['nx']]; la = H['north'] - J / (lk['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + I / (lk['nx'] - 1) * (H['east'] - H['west'])
    x, y = W.xy(la, lo); r, m, sd, _ = W.near(x, y); q, on = pool(x, y, r, m, sd); wet = on & (q < 1.02); new = max(int(a.max()), *[l['id'] for l in lk['list']], 0) + 1; a[wet] = new; c = W.at(P.VLEI['m'], P.VLEI['r']); lk['list'].append({'id': new, 'level': LEVEL, 'areaHa': round(float(wet.sum()) * lk['cellM'] ** 2 / 1e4, 1), 'lat': c[0], 'lon': c[1]})
    f = a.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; lk['rle'] = [int(q) for p, e in zip(cut[:-1], cut[1:]) for q in (f[p], e - p)]; print('lakes', [(l['id'], l.get('level'), l.get('areaHa')) for l in lk['list']][-4:], 'cell', lk['cellM']); G.save(NOTE)


if __name__ == '__main__': main()
