#!/usr/bin/env python3
"""[rastro treatment, 26 Dec 2026] The land of the Serra shaped in the baked ground: level streets and yards in the valley, a river brought to the road at km 11.3-12.9, a gate of rock, a bowl for the waterfall, the shoulders let down that hid the folded road from below,
and the edge under the lookout cut to the lines of sight, so that all the bends lie open from above.
Run on the grid as it is in main (it refuses a second time):   git checkout origin/main -- routes/scenes/rastro-terrain.grid.bin.gz && python3 tools/rastro/ground.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza.ground import noise
from rastro import plan as P, way as W
S, NOTE = W.S, 'tools/rastro/ground.py'; PATH = os.path.join(W.ROOT, 'routes/scenes/rastro-terrain.grid.bin.gz')


def fan(out, x, y, r, eye, targets, clear=1.5, wide=.62, soft=5., keep=(9, 17), most=24., past=1.1):
    """nothing stands between an eye (x, y, height) and the points it is to see (after tools/dades/ground.py): the land is let down to the lines of sight, never more than `most`"""
    ex, ey, ez = eye
    if np.hypot(x - ex, y - ey).min() > 2200: return out
    T = np.array([(math.degrees(math.atan2(a - ex, b - ey)) % 360, math.hypot(a - ex, b - ey), (h - ez) / math.hypot(a - ex, b - ey)) for a, b, h in targets]); d = np.hypot(x - ex, y - ey); b = np.degrees(np.arctan2(x - ex, y - ey)) % 360
    # a table of the highest the land may stand, by bearing and distance; bearings without a target take their neighbours', and all of it is smoothed: no spires are left standing between two lines
    B, D = np.arange(T[:, 0].min(), T[:, 0].max() + .8, .8), np.arange(0, T[:, 1].max() + 12, 12.); C = np.full((len(B), len(D)), np.nan)
    for i, q in enumerate(B):
        for _, dist, slope in T[np.abs(T[:, 0] - q) < 1.2]: k = D < dist - 6; C[i, k] = np.fmin(C[i, k], ez + D[k] * slope - clear)
    # (past the last thing to be seen on a bearing the land may rise again, but evenly: no cliff round the edge of the cut)
    X = np.arange(D[-1] + 12, D[-1] + 700, 12.); D = np.r_[D, X]; C = np.c_[C, np.full((len(B), len(X)), np.nan)]
    for c in C:
        if np.isfinite(c).any(): k = int(np.flatnonzero(np.isfinite(c))[-1]); c[k + 1:] = c[k] + past * (D[k + 1:] - D[k])
    for k in range(len(D)):
        ok = np.isfinite(C[:, k])
        if ok.any(): C[:, k] = np.interp(B, B[ok], C[ok, k])
    C = np.where(np.isfinite(C), C, 1e4); far = C > 9e3; C = ndimage.gaussian_filter(np.where(far, ez + 60, C), (1.6, .8), mode='nearest'); lo, hi = B[0], B[-1]; bb = np.clip(b, lo, hi); cap = ndimage.map_coordinates(C, [(bb - lo) / .8, np.clip(d / 12, 0, len(D) - 1)], order=1, mode='nearest'); cap = np.where(d > D[-1], 1e4, cap)
    off = np.radians(np.where(b < lo, lo - b, np.where(b > hi, b - hi, 0.))) * d; off = np.where(np.minimum(np.abs(b - lo), np.abs(b - hi)) > 60, 1e4, off); cap = cap + wide * np.maximum(0, off); over = out - cap
    low = np.where(over > soft, cap, np.where(over > -soft, out - (over + soft) ** 2 / (4 * soft), out)); low = np.maximum(low, out - most); return out + (low - out) * S(*keep, r) * S(4, 18, d)


UNDER = ((18990, 19058, 13.), (19900, 19938, 13.), (20530, 20610, 11.), (20998, 21106, 10.5), (21298, 21338, 9.5), (21558, 21614, 9.5), (21682, 21746, 9.5), (21814, 21862, 9.5))      # where the next leg's wall stands right over the road: level up to its foot


def legs(): return [(*W.pos(q), W.ele(q) + .4) for q in range(P.STACK[0], P.STACK[1], 10)]


def shape(h, la, lo):
    x, y = W.xy(la, lo); r, m, sd, road = W.near(x, y); out = np.asarray(h, float).copy(); right = sd > 0
    # ---- the valley: yards and gardens lie nearly level with the road, the hills begin behind them
    k = S(11180, 11060, m) * S(120, 52, r); up = np.maximum(0, r - 8); hi, low = road + .2 + np.where(r < 34, .10, .26) * up + .5 * noise(x, y, 60, 3), road - .3 - np.where(r < 34, .13, .30) * up; out = out + (np.clip(out, low, np.maximum(low, hi)) - out) * k
    for a, b, far in ((*P.TOWN, 46), (*P.GUATA, 44)): k = S(a - 60, a + 10, m) * S(b + 90, b - 10, m) * S(far + 34, far, r); out = out + (road - .12 - out) * k
    for a, b, s, far, lift in P.BENCHES:
        k = S(a - 26, a + 4, m) * S(b + 26, b - 4, m) * S(far + 26, far, r) * S(4, 7, r) * (sd == (1 if s == 'right' else -1)); out = out + (road + lift - out) * k
    # ---- a wooded hillside that eases into the road all the way up to the foot of the wall (no humps at the asphalt)
    k = S(11100, 11250, m) * S(16500, 16300, m) * S(60, 22, r); cap = road + .4 + .85 * np.maximum(0, r - 7.5); out = out + (np.minimum(out, cap) - out) * k
    # ---- the river: an even bank down to it, a wooded shore on the far side that hides the deep valley behind
    d, lev, t = P.from_river(x, y); on = S(P.RIVER[0][0] - 30, P.RIVER[1][0] + 40, m) * S(P.RIVER[-1][0] + 20, P.RIVER[-3][0], m) * right; b = np.maximum(0, d - P.RIVER_HALF); lat = np.interp(m, *zip(*P.RIVER)); inner = r < lat
    r1 = np.maximum(0, r - 6.5); f = r1 / np.maximum(r1 + b, .01); bank = road - .15 + (lev + .7 - road + .15) * f ** .9; far = lev + .7 + .34 * np.minimum(b, 46) + .10 * np.clip(b - 46, 0, 60) + 1.4 * noise(x, y, 34, 7) * S(3, 20, b)
    out = np.where(inner, out + (bank - out) * on, out + (np.maximum(np.minimum(out, far + .9 * np.maximum(0, b - 30)), far) - out) * on * S(300, 150, r))
    out = out + (lev - 2.2 * S(P.RIVER_HALF, P.RIVER_HALF - 4, d) - .5 - out) * S(P.RIVER_HALF + 2.5, P.RIVER_HALF - .8, d) * S(.0, .03, t) * S(1., .97, t) * S(5.5, 9, r)
    # ---- the gate: a rib of the mountain across the road
    k = np.exp(-((m - P.GATE) / 40.) ** 2); rib = road + (13 + 3 * noise(x, y, 30, 9)) * S(12, 24, r) + .3 * np.clip(r - 24, 0, 40); out = out + (np.maximum(out, rib) - out) * np.where(k > .02, 1, 0) * S(.02, .5, k) * S(110, 60, r) * S(8.6, 11, r)
    # ---- the waterfall's bowl
    k = S(P.FALL - 135, P.FALL - 95, m) * S(P.FALL + 4, P.FALL - 16, m) * (sd < 0); open_ = 9 + 34 * np.clip((m - P.FALL + 120) / 95, 0, 1); cap = road + .1 + .03 * r + 1.05 * np.maximum(0, r - open_)      # (the bank before it let down in a wedge: the fall stands in view from 90 m off)
    out = out + (np.minimum(out, cap) - out) * k * S(7, 10, r) * S(90, 60, r)
    fx, fy = W.pos(P.FALL, -P.FALL_R); bx, by = W.pos(P.FALL, -(P.FALL_R + 39)); e = W.ele(P.FALL); u = np.hypot(x - fx, y - fy); k = S(P.FALL - 48, P.FALL - 28, m) * S(P.FALL + 48, P.FALL + 28, m) * (sd < 0); floor = e - .6 - .05 * r
    out = out + (np.minimum(out, floor) - out) * k * S(6, 10, r) * S(P.FALL_R + 22, P.FALL_R + 10, r); w = np.hypot(x - bx, y - by); out = out + (np.maximum(out, e + P.FALL_H + .25 * np.maximum(0, r - 60)) - out) * S(38, 21, w) * S(P.FALL_R + 10, P.FALL_R + 18, r) * (sd < 0)
    # ---- the lines of sight: from the two bends below up to the folded road, and from the lookout down over it
    L = legs(); ex, ey = W.pos(P.LOOK2, 1); out = fan(out, x, y, r, (ex, ey, W.ele(P.LOOK2) + 6), L, most=20)
    ex, ey = W.pos(P.LOOK1, 1); out = fan(out, x, y, r, (ex, ey, W.ele(P.LOOK1) + 6), [q for q in L if q[2] > 1010], most=16)
    # (the knoll inside the bend at km 17.9 stood right before the camera)
    k = S(17770, 17800, m) * S(18030, 18000, m) * S(84, 58, r); low = np.where(right, road - .2 - .10 * np.maximum(0, r - 8), road + .3 + .16 * np.maximum(0, r - 8)); out = out + (np.minimum(out, low) - out) * k * S(7, 10, r)
    # ---- the plateau: a lawn within the loop, and past the end of the road the edge
    k = S(23330, 23440, m) * S(46, 30, r); out = out + (road - .12 - out) * k * S(2., 5., r) ; ex, ey = W.pos(W.END); q = np.hypot(x - ex, y - ey); hd = math.radians(W.head(W.END - 6)); ahead = (x - ex) * math.sin(hd) + (y - ey) * math.cos(hd); across = (x - ex) * math.cos(hd) - (y - ey) * math.sin(hd)
    pad = S(40, 26, np.hypot(np.maximum(0, np.abs(across) - 14), np.minimum(0, ahead + 10))) * S(17, 14.5, ahead); out = out + (W.ele(W.END) - .12 - out) * pad
    out = out + (np.minimum(out, W.ele(W.END) - 2 - 1.5 * np.clip(ahead - 15, 0, 34) + 1.0 * np.maximum(0, ahead - 60)) - out) * S(15, 19, ahead) * S(150, 90, np.abs(across)) * S(9, 14, r)
    out = fan(out, x, y, r, (ex + 13 * math.sin(hd), ey + 13 * math.cos(hd), W.ele(W.END) + 7), L, clear=1.2, wide=.8, most=40, keep=(10, 19), past=1.2)
    # ---- and last the road's own bed: nothing of the land stands over it or falls away under its edge
    bed = S(15, 8, r); water = S(P.RIVER_HALF, P.RIVER_HALF + 4, d); out = out + (road - .12 - out) * bed * np.where(on > 0, water, 1); lo_, hi_ = road - .15 - 1.0 * np.maximum(0, r - 8.2), road + 1.7 * np.maximum(0, r - 7.5); out = out + (np.clip(out, lo_, np.maximum(lo_, hi_)) - out) * S(20, 12, r) * np.where(on > 0, water, 1)
    # (where two legs of a bend run closer than the grid can tell apart, the land keeps to the lower one: the upper stands on its wall)
    q = np.arange(16400, 22260, 5); Q = np.array([(*W.pos(a), W.ele(a), next((f for p, q_, f in UNDER if p < a < q_), 6.5)) for a in q]); near = (r < 16) & (m > 16380) & (m < 22280); at = np.argwhere(near)
    for c in at: c = tuple(c); out[c] = min(out[c], float((Q[:, 2] - .12 + 2.6 * np.maximum(0, np.hypot(Q[:, 0] - x[c], Q[:, 1] - y[c]) - Q[:, 3])).min()))
    flags = S(15.2, 13.2, np.hypot(ahead - 1.2, across)) * S(1.6, 3., ahead); out = np.where(flags > 0, np.minimum(out, W.ele(W.END) - .12 - 4.2 * flags), out)      # (the land lies under the terrace's flags, not in them)
    return out


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    G.each(lambda h, la, lo: np.round(shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo))), 2)); G.save(NOTE)


if __name__ == '__main__': main()
