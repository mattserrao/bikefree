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
MANOR = (5830, -74); ROAD = []
SEATS = [(13560, 18, 8, 17, .35), (5150, 36, 14, 34, .8), (6770, -36, 13, 30, -1.2), (8632, -24, 8, 20, -5.5), (13535, 9.6, 5, 11, -.15), (13716, 27, 9, 20, -.3), (7690, -24, 9, 22, .2), (2957, 14.5, 6, 12, -.2), (18235, 25, 6, 15, 7), (2946, -21, 15, 26, -.15)] + [(m, s * 15, 9, 17, -.15) for m in range(2816, 3090, 14) for s in (-1, 1)]      # level ground for the cabin, the barn: metre, right of the road, radius level, radius to where it ends, height over the road


def higher(h, la, lo, k=MORE):
    on = S(36.066, 36.078, la) * S(36.150, 36.136, la) * S(-81.880, -81.866, lo) * S(-81.772, -81.786, lo); over = np.maximum(h - FOOT, 0); return h + over * k * on * S(0, 60, over)


def cove(h, x, y, q):
    """A ravine from the slope above the road down across it, its floor falling more gently than the hillside until the two meet: open below, so that the piers show their whole height."""
    m, deep, half, way = q; cx, cy = w.xy(m); a = np.radians((w.head(m) - 90) if way is None else way); dx, dy = np.sin(a), np.cos(a); u = (x - cx) * dx + (y - cy) * dy; v = np.abs(-(x - cx) * dy + (y - cy) * dx + 7 * np.sin(u / 31 + m)); road = w.ele(m)
    floor = road - deep * np.interp(-u, [-1, 9, 26, 42], [1, .94, .58, .10]) + 1.5 * np.maximum(-u - 42, 0) - .15 * np.maximum(u, 0); wall = floor + np.maximum(v - half * np.interp(u, [-60, 0, 220], [.55, 1, 2.1]), 0) * .85; k = 3.; over = h - wall; soft = np.where(over > -k, np.where(over < k, (over + k) ** 2 / (4 * k), over), 0); at_ends = 1. if abs(m - 23097) > 120 else 1 - S(46, 26, np.abs(ROAD[2])) * (1 - S(22884, 22912, ROAD[1]) * S(23306, 23280, ROAD[1]))      # (at the viaduct's ends the road keeps its own ground to the last metre)
    return h - soft * S(420, 330, np.hypot(u, v)) * at_ends


def shape(h, la, lo):
    out = higher(np.array(h, float), la, lo); x, y = w.local(la, lo)
    ROAD[:] = w.near(la, lo)
    for q in COVES: out = cove(out, x, y, q)
    sx, sy = w.xy(22775, -205); out = out - 38 * np.exp(-(((x - sx) / 150) ** 2 + ((y - sy) / 150) ** 2)) * S(.0, 40, np.hypot(x - w.xy(22700)[0], y - w.xy(22700)[1]) - 40)      # the spur before the viaduct, seen from km 21-21.7, let down
    r, m, lat, road = ROAD; near = r < 420
    if near.any():
        o, rr, mm, ll, rd = out[near], r[near], m[near], lat[near], road[near]
        # the manor's lawn: nothing higher than the road between km 5.05 and the house, then a level seat for it
        on = S(5000, 5080, mm) * S(6040, 5960, mm) * S(-8, -16, ll) * S(-260, -190, ll); cap = rd - .5 - .012 * np.maximum(-ll - 10, 0); o = o + (np.minimum(o, cap) - o) * on
        mx, my = w.xy(*MANOR); d = np.hypot(x[near] - mx, y[near] - my); top = w.ele(MANOR[0]) - 1.0; o = o + (top - o) * S(110, 58, d)
        # Price Lake reaches the road's foot: the marsh between them under water, an even bank down to it
        on = S(10110, 10190, mm) * S(11110, 11030, mm) * S(-5, -9, ll) * S(-440, -400, ll); edge = np.where(rd > 1038, 31, 26); o = o - np.maximum(o - 1028.6, 0) * S(1047, 1043, o) * on * S(edge - 4, edge + 10, -ll)
        bank = np.maximum(1031.0, rd - .5 - (rd - 1031.5) * S(8, edge, -ll)); o = o + (np.minimum(o, bank) - o) * on * (-ll < edge + 6)
        for m0, l0, r0, r1, dy in SEATS: sx, sy = w.xy(m0, l0); d = np.hypot(x[near] - sx, y[near] - sy); o = o + (w.ele(m0) + dy - o) * S(r1, r0, d)
        out[near] = o
    return out


def main():
    p = os.path.join(ROOT, 'routes/scenes/linncove-terrain.grid.bin.gz'); G = Grid(p)
    if NOTE in G.H.get('provenance', {}).get('edits', []): sys.exit('already shaped: build the grid and the far land again first')
    G.each(shape)
    # the lake's own cells (20 m): Price Lake is number 2 in the grid's list
    L = G.H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); H = G.H; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = H['north'] - (J + .5) / L['ny'] * (H['north'] - H['south']); lo = H['west'] + (I + .5) / L['nx'] * (H['east'] - H['west'])
    price = next(q['id'] for q in L['list'] if abs(q['lat'] - 36.13615) < .001 and abs(q['lon'] + 81.73447) < .001); r, m, lat, road = w.near(la, lo); box = (r < 440) & (lat < -24) & (m > 10120) & (m < 11100)
    F = H['fine']; h = np.full(ids.shape, 9e3); jf, jg = la * 0, 0; jf = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); iF = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); B = F['block']; where = {k: n for n, k in enumerate(F['blocks'])}
    for j, i in zip(*np.nonzero(box)):
        a, b = int(jf[j, i]), int(iF[j, i]); k = where.get(a // B * F['bnx'] + b // B); h[j, i] = G.fine[k][a % B, b % B] if k is not None else 9e3
    ids[box & (h < 1031.1)] = price; f = ids.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; L['rle'] = [int(v) for a, b in zip(cut, cut[1:]) for v in (f[a], b - a)]; print('Price Lake', int((ids == price).sum() * .04), 'ha')
    G.save(NOTE)
    p = os.path.join(ROOT, 'routes/scenes/linncove-far.json'); F = json.load(open(p)); n, c = F['n'], F['cellM']; q = np.frombuffer(base64.b64decode(F['h']), '<u2').astype(float).reshape(n, n); k = w.kx / np.cos(np.radians((w.P[:, 0].min() + w.P[:, 0].max()) / 2)); J, I = np.mgrid[0:n, 0:n]; half = (n - 1) / 2
    la = F['center'][0] - (J - half) * c / k; lo = F['center'][1] + (I - half) * c / (k * np.cos(np.radians(F['center'][0]))); h = q + F['base']; new = higher(h, la, lo, .62); print('far land', round(h[(la > 36.07) & (la < 36.14) & (lo > -81.87) & (lo < -81.78)].max()), '→', round(new.max()))
    F['h'] = base64.b64encode(np.clip(np.round(new - F['base']), 0, 65535).astype('<u2').tobytes()).decode(); F['note'] += ' · ' + NOTE; json.dump(F, open(p, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
