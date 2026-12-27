#!/usr/bin/env python3
"""[swartberg treatment, 26 Dec 2026] The land of the Swartberg Pass shaped by hand in the baked ground (plan.py): the gorge (its floor laid level, the land behind its walls raised to their rims), the stream's bed in the pocket, level places for the village,
farms and lay-bys, the ground beside the walls let down so that they show, clear lines to the bends from below and from Die Top.
Run once after tools/relief.py swartberg (it refuses a second time):   python3 tools/swartberg/ground.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza.ground import noise
from dades.ground import fan
from swartberg import plan as P, way as W
S, NOTE = W.S, 'tools/swartberg/ground.py'; PATH = os.path.join(W.ROOT, 'routes/scenes/swartberg-terrain.grid.bin.gz')
SMOOTH = ndimage.gaussian_filter1d(W.H, 26, mode='nearest')      # (the road's height without its small humps: what the rims go by)


def gorge(out, x, y, r, m, sd, road):
    """level between the walls; behind each wall's foot the land goes up at once to its rim, and back into the mountain"""
    ref = np.interp(m, W.M, SMOOTH)
    for i, N in enumerate(P.NARROWS):
        o = P.outside(x, y, i)
        if o.min() > 320: continue
        g = np.where(sd < 0, P.side(m, N['left'], 2), P.side(m, N['right'], 2)); a, z = min(N['left'][0][0], N['right'][0][0]), max(N['left'][-1][0], N['right'][-1][0]); on = (m > a) & (m < z); high = np.maximum(0, g)
        top = np.maximum(ref, road - 4) + high * (1 + .09 * noise(x, y, 70, 5)) + .16 * np.maximum(0, o - 26) + 6 * noise(x, y, 48, 6); k = S(2, 22, g) * on * S(300, 150, o)
        # the floor
        fl = road - .15 + .10 * np.maximum(0, r - 7); q = S(1.5, -2.5, o) * on * S(5, 14, g); out = out + (np.clip(out, road - .6, fl) - out) * q
        h = road - .1 + (top - road + .1) * S(12, 23, o); out = np.where(on, out + (np.where(o < 25, h, np.maximum(out, top)) - out) * k * S(-1, 2, o), out)
    return out


def water(out, x, y, r, m, sd, road):
    d, half, lev = P.river(x, y); on = (m > 8610) & (m < 9480); b = np.maximum(0, d - half)
    bank = lev + .5 + .10 * np.minimum(b, 9) + .55 * np.maximum(0, b - 9) + .25 * noise(x, y, 17, 71); near = S(30, 12, d) * on * (sd > 0); t = np.clip((r - 6.0) / np.maximum(r - 6.0 + b, .01), 0, 1); fall = road - .15 + (lev + .5 - road + .15) * t ** .85
    here = (r < 40) & (b < 40); out = np.where(here, out + (np.minimum(fall, np.maximum(bank, fall - 3)) - out) * near * S(5.5, 8, r), out); out = out + (np.minimum(out, np.maximum(bank, lev + .5)) - out) * near * S(6, 9, r)
    c = S(half + 2.2, half - .8, d) * on * S(6, 8.5, r); return out + (lev - 1.1 - out) * c


def pocket(out, x, y, r, m, sd, road):
    """between the two narrows the sides stand back: a bowl of open slopes, let down to a calm rise"""
    k = S(8980, 9080, m) * S(9480, 9400, m) * S(170, 90, r); cap = road + 1.0 + np.interp(r, [0, 12, 30, 60, 110, 180], [0, .4, 4.5, 20, 54, 110]) * (1 + .3 * noise(x, y, 60, 12)); return out + (np.minimum(out, cap) - out) * k


def shape(h, la, lo):
    x, y = W.xy(la, lo); r, m, sd, road = W.near(x, y); out = np.asarray(h, float).copy()
    # ---- the plain and the foot of the mountain: a calm verge, no bank against the road
    k = S(60, 26, r) * S(7900, 7700, m); cap = road + .4 + .16 * np.maximum(0, r - 8) + .4 * noise(x, y, 30, 3); floor_ = road - .5 - .16 * np.maximum(0, r - 8); out = out + (np.clip(out, floor_, cap) - out) * k * .85
    # ---- by the climb: the hill's side cut back a little, and where the road stands on a wall the land falls away behind it
    up = S(10650, 10800, m); cap = road + np.interp(r, [0, 6.5, 10, 20, 45, 90], [0, .2, 2.6, 9.5, 30, 72]) * (1 + .22 * noise(x, y, 44, 8)); out = out + (np.minimum(out, np.maximum(cap, road)) - out) * up * S(95, 45, r)
    low = out < road - .55 * np.maximum(0, r - 5) + 1.2; drop = road - np.interp(r, [0, 5.2, 7.2, 12, 24, 44], [0, .1, 3.4, 5.6, 10.5, 18]); st = np.zeros(np.shape(r))
    for a, b in P.STACKS: st = np.maximum(st, S(a - 30, a + 30, m) * S(b + 30, b - 30, m))
    fall = (out < road - .9) & (r > 5); out = np.where(fall, out + (np.minimum(out, np.maximum(drop, out - 2.6)) - out) * up * S(34, 16, r) * (.35 + .65 * st), out)
    out = pocket(out, x, y, r, m, sd, road); out = gorge(out, x, y, r, m, sd, road); out = water(out, x, y, r, m, sd, road)
    # ---- clear lines to the bends
    for q, right, up_, (a, b) in P.EYES:
        ex, ey = W.pos(q, right); out = fan(out, x, y, r, (ex, ey, W.ele(q) + up_), [(*W.pos(s), W.ele(s) + .4) for s in range(a, b, 12)], clear=1.0, wide=.66, soft=4., keep=(9, 18))
    # ---- level places
    for a, b, s, r1, u in P.BENCHES:
        e = 26 if b - a > 90 else 12; soft = 16; k = S(a - e, a + 2, m) * S(b + e, b - 2, m) * S(r1 + soft, r1, r) * S(2.6, 4.4, r) * (sd == (1 if s == 'right' else -1)); d, half, _ = P.river(x, y); out = out + (road + u - out) * k * S(half + 2, half + 7, d)
    # ---- and last the road's own bed
    d, half, _ = P.river(x, y); free = S(half + 1, half + 4.5, d); walled = (m > P.WALLS[0]) & (m < P.WALLS[1]) & (out < road - .8); bed = np.where(walled, S(6.0, 4.0, r), S(9.5, 5.4, r)) * free; out = out + (road - .12 - out) * bed; return out


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: run tools/relief.py swartberg first'
    G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo)))); G.save(NOTE)


if __name__ == '__main__': main()
