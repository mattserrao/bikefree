#!/usr/bin/env python3
"""[dades treatment, 26 Dec 2026] The land of the Dadès shaped by hand in the baked ground (plan.py): the river's bed and its level green strip beside the road, banks on the hill's side that lean back calmly, level places, steps for fields,
the gorge (the land behind its walls raised to their rims), a foot for the rock fingers, and the hill cut away that stood between the finish and the hairpins.
Run once after tools/relief.py dades (it refuses a second time):   python3 tools/dades/ground.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza.ground import noise
from dades import plan as P, way as W
S, NOTE = W.S, 'tools/dades/ground.py'; PATH = os.path.join(W.ROOT, 'routes/scenes/dades-terrain.grid.bin.gz')
SMOOTH = ndimage.gaussian_filter1d(W.H, 26, mode='nearest')      # (the road's height without its small humps: what the gorge's rims go by)
LAT = [(q[0, 0], q[-1, 0], q) for q in (np.array(r, float) for r in P.RUNS)]


def bank(r): return np.interp(r, [0, 7, 11, 28, 70, 160, 320], [0, .3, 1.9, 10.5, 37, 104, 250])


def valley(out, x, y, r, m, sd, road):
    """the river, its flat strip on the far bank, and an even fall from the road to the water"""
    d, half, lev = P.river(x, y); b = np.maximum(0, d - half); near = np.zeros(np.shape(r), bool); mine = near.copy(); K = np.zeros(np.shape(r)); FL = np.full(np.shape(r), 60.)
    for a, z, q in LAT:
        lat = np.interp(m, q[:, 0], q[:, 1]); on = (m > a - 40) & (m < z + 40); near |= on & (sd == np.sign(lat)) & (r < np.abs(lat)); mine |= on & ((sd == np.sign(lat)) | (np.abs(lat) < 14)); K = np.maximum(K, S(a - 60, a + 90, m) * S(z + 60, z - 30, m)); 
        if q[0, 0] > 27000: FL = np.where(on, 14., FL)
        elif z > 26000: FL = np.where(on, np.where(m < 24900, np.where((m > 17100) & (m < 18050), 24., 66.), 9.), FL)
        else: FL = np.where(on, 84., FL)
    r1 = np.maximum(0, r - 6.2); t = r1 / np.maximum(r1 + b, .01); even = road - .15 + (lev + .9 - road + .15) * t ** .92; far = lev + .9 + .022 * b + .35 * noise(x, y, 38, 71)
    # near bank: all the way; far bank: level for FL metres, then the hills as they are, drawn in softly
    out = np.where(near, out + (even - out) * K, out); up = np.maximum(0, b - FL); cap = far + .20 * np.minimum(up, 40) + .62 * np.maximum(0, up - 40); low = np.minimum(out, cap); low = np.maximum(low, far - 1.5 * S(FL + 60, FL, b) - 60 * S(FL, FL + 90, b)); k = K * S(320, 200, b) * (~near) * mine * S(8, 16, r); out = out + (low - out) * k
    ex, ey = W.pos(W.END); up_ = (np.hypot(x - ex + 215, (y - ey - 50) * .45) < 170) & (r > 60); fl = lev + .9 + .30 * np.maximum(0, b - 3); out = np.where(up_, np.minimum(out, fl + 3 * noise(x, y, 40, 77)), out); K = np.where(up_, 1., K)      # (its valley under the finish)
    c = S(half + 4.5, half - 1.5, d) * np.maximum(K, .0) * S(5.5, 9, r + 99 * (np.abs(m - P.BRIDGE) < 26)); return out + (lev - .25 - out) * c


def gorge(out, x, y, r, m, sd, road):
    """behind each wall's foot the land goes up at once to its rim, and back into the mountain"""
    ref = np.interp(m, W.M, SMOOTH)
    for table, s in ((P.LEFT, -1), (P.RIGHT, 1)):
        f, g = P.side(m, table, 1), np.maximum(0, P.side(m, table, 2)); on = (sd == s) & (m > table[0][0]) & (m < table[-1][0]); k = S(4, 26, g) * on; top = np.maximum(ref, road - 4) + g * (1 + .08 * noise(x, y, 70, 5)) + .20 * np.maximum(0, r - f - 28) + 5 * noise(x, y, 44, 6)
        d, half, lev = P.river(x, y); floor = np.where(np.minimum(road, out) < road - 1, np.minimum(road, out), road - .1); floor = np.where((s < 0) & (d < 26), np.minimum(floor, np.maximum(lev + .9, floor)), floor)
        up = S(f + 10, f + 24, r); h = floor + (top - floor) * up; k = k * S(300, 170, r) * S(3.5, 5.5, r); out = out + (np.where(r < f + 24, h, np.maximum(out, top)) - out) * k
    return out


def fingers(out, x, y, r, m, sd):
    """a low foot of rubble under the fingers, the plain behind them drawn down so that they stand free against the sky"""
    fx, fy = W.pos(*P.FINGERS); h0 = math.radians(W.head(P.FINGERS[0])); u, v = (x - fx) * math.sin(h0) + (y - fy) * math.cos(h0), (x - fx) * math.cos(h0) - (y - fy) * math.sin(h0)      # (along the road, out from it)
    lev = 1615.; d = P.river(x, y)[0]; away = np.hypot(u / 330, (v - 60) / 190); low = lev + 9 + .10 * np.maximum(0, v + 40); out = out + (np.minimum(out, low) - out) * S(1.0, .72, away) * S(12, 24, d) * (sd > 0)
    e = np.hypot(u / 300, v / 64); foot = lev + 3 + 13 * S(1.12, .55, e) + 1.5 * noise(x, y, 26, 8); return out + (np.maximum(out, foot) - out) * S(1.2, 1.0, e) * S(11, 20, d) * (sd > 0)


def fan(out, x, y, r, eye, targets, clear=1.2, wide=.62, soft=5., keep=(8, 13)):
    """nothing stands between an eye (x, y, height) and the points it is to see: the land is let down to the lines of sight, its sides sloping away from them"""
    ex, ey, ez = eye
    if np.hypot(x - ex, y - ey).min() > 1500: return out
    T = np.array([(math.degrees(math.atan2(a - ex, b - ey)) % 360, math.hypot(a - ex, b - ey), (h - ez) / math.hypot(a - ex, b - ey)) for a, b, h in targets]); d = np.hypot(x - ex, y - ey); b = np.degrees(np.arctan2(x - ex, y - ey)) % 360; cap = np.full(np.shape(x), 1e5)
    B = np.arange(T[:, 0].min(), T[:, 0].max() + 1, 1.5); lo, hi = B[0], B[-1]; bb = np.clip(b, lo, hi)
    for q in B:
        t = T[np.abs(T[:, 0] - q) < 5]
        if not len(t): continue
        near = np.abs(bb - q) <= .8; 
        for _, dist, slope in t[np.argsort(-t[:, 1])]: c = ez + d * slope - clear; cap = np.where(near & (d < dist - 5), np.minimum(cap, c), cap)
    off = np.radians(np.where(b < lo, lo - b, np.where(b > hi, b - hi, 0.))) * d; off = np.where(np.minimum(np.abs(b - lo), np.abs(b - hi)) > 75, 1e4, off); cap = cap + wide * np.maximum(0, off); over = out - cap
    low = np.where(over > soft, cap, np.where(over > -soft, out - (over + soft) ** 2 / (4 * soft), out)); return out + (low - out) * S(*keep, r) * S(3, 14, d)


def shape(h, la, lo):
    x, y = W.xy(la, lo); r, m, sd, road = W.near(x, y); out = np.asarray(h, float).copy(); left = sd < 0; hill = np.where(left & (m < P.BRIDGE) | ~left & (m > P.BRIDGE), 1., 0.)
    # ---- the hill's side: a calm slope over the road, uneven along it, steeper where rock is cut
    rock = np.zeros(np.shape(r))
    for a, b, s in P.ROCK: rock = np.maximum(rock, S(a - 25, a + 20, m) * S(b + 25, b - 20, m) * (sd == (1 if s == 'right' else -1)))
    uneven = 1 + .28 * noise(x, y, 95, 3) + .13 * noise(x, y, 38, 4); cap = road + bank(r) * uneven * (1 + .8 * rock); k = S(340, 190, r) * S(26150, 25900, m); t = 3 + .10 * r; over = out - cap; low = np.where(over > t, cap + t * .5 + .18 * (over - t), np.where(over > -t, out - (over + t) ** 2 / (4 * t), out)); out = out + (low - out) * k
    rise = road + .5 * bank(r) * uneven; k = rock * S(60, 34, r) * S(5, 9, r); out = out + (np.maximum(out, rise) - out) * k      # (and where rock is cut there is a hill to cut)
    fall = road - np.interp(r, [0, 6.5, 12, 30, 80, 200], [0, .5, 4.2, 18, 60, 175]); out = out + (np.maximum(out, fall) - out) * S(200, 90, r) * S(28260, 28100, m)
    # ---- fields in steps below the road where the river is far
    for a, b, s, r0, r1, drop, slope in P.STEPS:
        k = S(a - 50, a + 30, m) * S(b + 50, b - 30, m) * S(r1 + 45, r1, r) * S(r0 - 3, r0 + 5, r) * (sd == (1 if s == 'right' else -1)); plane = road - drop - slope * (r - r0) + .5 * noise(x, y, 60, 9); out = out + (np.clip(out, plane - 2.5, plane + .8) - out) * k
    out = valley(out, x, y, r, m, sd, road); out = fingers(out, x, y, r, m, sd); out = gorge(out, x, y, r, m, sd, road)
    # ---- the view out of the gorge up to the hairpins, and back over them from the finish
    legs = [(*W.pos(q), W.ele(q) + .3) for q in range(P.STACK[0], P.STACK[1], 10)]; q = 27235; out = fan(out, x, y, r, (*W.pos(q), W.ele(q) + 2.6), [p for p in legs if p[2] < 1796], clear=1.0, wide=.7, keep=(34, 62))
    down = [(a, b, c) for a, b, c in legs if c < 1799] + [(*W.pos(q), W.ele(q)) for q in range(27960, 28290, 20)]; ex, ey = W.pos(W.END - 34); out = fan(out, x, y, r, (ex, ey, W.ele(W.END - 34) + 2.7), down, clear=1.6, wide=.60)
    q = 27880; out = fan(out, x, y, r, (*W.pos(q), W.ele(q) + 11), [p for p in legs if p[2] < 1798], clear=1.2, wide=.62, keep=(7, 15))      # (and from the foot of them)
    # ---- a shelf for the café beside the last bend
    cx, cy = W.pos(P.CAFE[0], -17); d = np.hypot(x - cx, y - cy); out = out + (W.ele(P.CAFE[0]) - out) * S(24, 13, d) * S(4, 6, r)
    # ---- level places
    for a, b, s, r1, up in P.BENCHES:
        e = 24 if b - a > 60 else 12; soft = 16 if r1 < 30 else 30; k = S(a - e, a + 2, m) * S(b + e, b - 2, m) * S(r1 + soft, r1, r) * S(2.6, 4.4, r) * (sd == (1 if s == 'right' else -1)); w = P.river(x, y); k = k * S(w[1] + 4, w[1] + 12, w[0]); out = out + (road + up - out) * k
    # ---- and last the road's own bed: nothing of the land stands over it or falls away under its edge
    d, half, _ = P.river(x, y); free = (np.abs(m - P.BRIDGE) > 30); bed = S(16, 8, r) * S(half + .5, half + 5, d) * free; out = out + (road - .12 - out) * bed; walls = (m > 26060) & (m < 27440)
    lo, hi = road - .15 - .95 * np.maximum(0, r - 8.4), road + np.where(walls, 1e3, 1.35 * np.maximum(0, r - 7.5)); return out + (np.clip(out, lo, np.maximum(lo, hi)) - out) * S(27, 17, r) * S(half + .5, half + 5, d) * free


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: run tools/relief.py dades first'
    G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo)))); G.save(NOTE)


if __name__ == '__main__': main()
