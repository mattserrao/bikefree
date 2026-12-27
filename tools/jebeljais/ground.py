#!/usr/bin/env python3
"""[jebeljais treatment, 26 Dec 2026] The land of Jebel Jais shaped by hand in the baked ground (plan.py), each time from main's own file: the stream's bed and green banks, calm slopes on the mountain's side, the falling side of every leg cut back to its wall's foot,
the great walls' backs, level places, the lines of sight to the stacked bends, and the crown of the hill taken off round the finish.      python3 tools/jebeljais/ground.py"""
import math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hunza.ground import noise
from dades.ground import fan
from jebeljais import plan as P, way as W
S, NOTE, RAW = W.S, 'tools/jebeljais/ground.py', 'd062636'      # (RAW: main before the treatment)
FILE = 'routes/scenes/jebeljais-terrain.grid.bin.gz'; PATH = os.path.join(W.ROOT, FILE)
UP = np.array([1 if W.uphill(m) == 'right' else -1 for m in W.M])
if __name__ == '__main__': open(PATH, 'wb').write(subprocess.check_output(['git', '-C', W.ROOT, 'show', f'{RAW}:{FILE}'])); W.land.cache_clear()
sg = lambda s: 1 if s == 'right' else -1


def rock(m, sd, r=None):
    k = np.zeros(np.shape(m))
    for a, b, s in P.CUTS: k = np.maximum(k, S(a - 25, a + 20, m) * S(b + 25, b - 20, m) * (sd == sg(s)))
    return k


def walls(out, x, y, r, m, sd, road):
    """behind each great wall's foot the land goes up at once to its rim, and back into the mountain"""
    for name, s, kind, t in P.WALLS:
        f, g = P.side(m, t, 1), np.maximum(0, P.side(m, t, 2)); on = (sd == sg(s)) & (m > t[0][0]) & (m < t[-1][0]); k = S(3, 16, g) * on; top = road + g * (1 + .07 * noise(x, y, 70, 5)) + .24 * np.maximum(0, r - f - 24)
        up = S(f + 8, f + 20, r); h = road - .3 + (top - road) * up; out = out + (np.where(r < f + 20, h, np.maximum(out, top)) - out) * k * S(200, 110, r) * S(4, 6, r)
    return out


def stream(out, x, y, r, m, sd, road):
    """the water's bed, a level green strip on both its banks, the hill behind it drawn in softly"""
    d, half, lev = P.river(x, y); b = np.maximum(0, d - half); K = np.zeros(np.shape(r))
    for q in P.RUNS: K = np.maximum(K, S(q[0][0] - 60, q[0][0] + 40, m) * S(q[-1][0] + 60, q[-1][0] - 10, m))
    strip = lev + .55 + .035 * b + .22 * noise(x, y, 24, 71); up = np.maximum(0, b - 20); cap = strip + .32 * np.minimum(up, 30) + .7 * np.maximum(0, up - 30); near_ = (sd > 0) & (r < 60)
    even = road - .3 + (lev + .7 - road) * np.clip((r - 6.5) / np.maximum(r - 6.5 + b, .01), 0, 1) ** .9; inner = near_ & (r < np.maximum(8, d + r) * .62) & (b < 30)
    low = np.minimum(out, cap); low = np.maximum(low, strip - .8 - 40 * S(12, 60, b)); out = out + (low - out) * K * S(95, 50, d) * S(7, 10, r) * (sd > 0)
    bed = np.where(d < half + 5, lev - 1.0 + np.maximum(0, d - half + .6) * .34, 1e9); return np.minimum(out, np.where((K > .3) & (r > 7), bed, 1e9)) + 0 * even * inner


def top(out, x, y, r, m, road):
    """the end of the road stands in the open: the crown of the hill comes off, the land falls away from the rim on the side of the valleys, the banks of the last bends lie low"""
    ex, ey = W.pos(W.END - 20); lev = W.ele(W.END); d = np.hypot(x - ex, y - ey); b = np.degrees(np.arctan2(x - ex, y - ey)) % 360; ahead = np.clip(1 - np.abs((b - 35 + 180) % 360 - 180) / 60, 0, 1); ahead = ahead * ahead * (3 - 2 * ahead)
    cap = lev - .4 - .36 * np.maximum(0, d - 71); hill = lev + .05 * np.maximum(0, d - 60) + .10 * np.maximum(0, d - 220); cap = cap + (hill - cap) * ahead + 1.6 * noise(x, y, 60, 13) * S(60, 140, d)
    out = out + (np.minimum(out, np.maximum(cap, lev - 150)) - out) * S(900, 560, d)
    k = S(26080, 26180, m) * S(140, 80, r); low = road + np.interp(r, [0, 8, 20, 60, 120], [0, -.1, 1.4, 5, 14]) * (1 + .3 * noise(x, y, 50, 14)); out = out + (np.minimum(out, low) - out) * k
    fill = road - np.interp(r, [0, 8, 16, 40, 90], [0, .2, 2.4, 11, 34]); return out + (np.maximum(out, fill) - out) * S(25960, 26080, m) * S(100, 60, r) * S(420, 40, 0 * d)


def slopes(out, x, y, r, m, sd, road):
    up = UP[np.clip((m / W.STEP).astype(int), 0, len(UP) - 1)]; hill = sd == up; k0 = rock(m, sd); un = 1 + .30 * noise(x, y, 95, 3) + .14 * noise(x, y, 38, 4)
    calm = road + np.interp(r, [0, 7, 10, 26, 60, 140], [0, .2, 1.1, 7.5, 24, 66]) * un * (1 + .7 * k0); t = 2.5 + .1 * r; over = out - calm; low = np.where(over > t, calm + t * .5 + .30 * (over - t), np.where(over > -t, calm + (over + t) ** 2 / (4 * t) * .5 + np.minimum(0, over) * .5, out))
    k = S(120, 60, r) * hill; out = out + (np.minimum(out, low) - out) * k; cutup = road + np.interp(r, [0, 7, 9, 13, 26, 60], [0, .2, 2.6, 8, 12, 20]) * un; out = out + (np.maximum(out, cutup) - out) * k0 * S(70, 40, r) * S(5, 7, r)
    # the falling side: nothing between the saddle and the depth
    f = road - np.interp(r, [0, 7, 12, 30, 60], [0, .3, 1.6, 7, 15]); open_ = np.minimum(out, f); w = ~hill & (m > 5350) & (m < 25950); out = out + (open_ - out) * S(75, 40, r) * w; keep = road - np.interp(r, [0, 7, 14, 40, 110], [0, .4, 4, 19, 62]); return out + (np.maximum(out, keep) - out) * S(130, 70, r) * w


T = W.TREE; XY = np.c_[W.X, W.Y]; DEEP = P.deep(W.M)
def terraces(h, x, y, r, m, road):
    """the falling side of every leg cut back to its wall's foot, never lower than the leg below's own bank (as tools/transfagarasan/ground.py)"""
    out = h.copy(); near_ = (r < 46) & (P.deep(m) > .3); p = np.c_[x[near_], y[near_]]
    if not len(p): return out
    d, i = T.query(p, k=64, distance_upper_bound=44, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); v = p[:, None] - XY[i]; right = v[..., 0] * W.RX[i] + v[..., 1] * W.RY[i]; fall = (right * UP[i] < 0) & ok & (np.abs(right) > d * .82) & (DEEP[i] > .5)
    want = np.where(fall, W.H[i] - DEEP[i] - .30 * np.maximum(0, d - 8), 1e9); k = S(.4, 3.6, d) * S(44, 26, d); g = h[near_]; low = np.min(np.where(fall, g[:, None] + (np.minimum(g[:, None], want) - g[:, None]) * k, 1e9), 1); floor = road[near_] + .10 * np.maximum(0, r[near_] - 7); own = np.take_along_axis(fall, np.zeros((len(p), 1), int), 1)[:, 0]
    out[near_] = np.where(low < 1e8, np.minimum(g, np.where(own, low, np.maximum(low, np.minimum(g, floor)))), g); return out


def pads(out, r, m, sd, road):
    for a, b, s, r1, up in P.BENCHES:
        e, soft = 16 if up > -1 else 5, 14 if s == W.uphill((a + b) / 2) else 5; k = S(a - e, a + 2, m) * S(b + e, b - 2, m) * S(r1 + soft, r1, r) * (S(2.6, 4.4, r) if up > -1 else S(8, 11, r)) * (sd == sg(s)); out = out + (road + up - out) * k
    return out


def on_pad(m, sd):
    k = np.zeros(np.shape(m))
    for a, b, s, r1, up in P.BENCHES: k = np.maximum(k, S(a - 16, a, m) * S(b + 16, b, m) * (sd == sg(s)))
    return k


def eyes():
    """each eye with those points of the legs that the mountain hardly hides: under 9 m of land in the line"""
    out = []; f = np.linspace(0, 1, 200)
    for m, up, (a, b) in P.EYES:
        ex, ey, ez = (*W.pos(m), W.ele(m) + up); legs = []
        for q in range(a, b, 10):
            tx, ty = W.pos(q, 5 if W.fall(q) == 'right' else -5); tz = W.ele(q) - 5.5; d = math.hypot(tx - ex, ty - ey); s = d * f; h = W.ground(ex + (tx - ex) * f, ey + (ty - ey) * f) - (ez + (tz - ez) * f)
            if d > 60 and np.where((s > 14) & (d - s > 22), h, -9).max() < 9: legs.append((tx, ty, tz))
        print('km', m / 1000, len(legs) * 10, 'm of road to be seen'); out.append(((ex, ey, ez), legs, m))
    return out


EYE = eyes()
def shape(h, la, lo):
    x, y = W.xy(la, lo); r, m, sd, road = W.near(x, y); raw = np.asarray(h, float); out = raw.copy()
    out = slopes(out, x, y, r, m, sd, road); out = top(out, x, y, r, m, road); out = stream(out, x, y, r, m, sd, road)
    for eye, legs, q in EYE:      # (only legs that the mountain itself does not hide: no more than 14 m may be taken for a view)
        up = UP[np.clip((m / W.STEP).astype(int), 0, len(UP) - 1)]; cut = fan(out, x, y, r, eye, legs, clear=1.5, wide=.55, keep=(9, 20)); deep = out - cut; out = out - np.minimum(deep, 12) * S(24, 13, deep) * np.where((sd == up) & (np.abs(m - q) > 60), S(24, 60, r), 1)
    out = walls(out, x, y, r, m, sd, road); out = pads(out, r, m, sd, road)
    d, half, _ = P.river(x, y); bed = S(16.5, 9, r) * S(half + .5, half + 4, d); out = out + (road - .14 - out) * bed; hi = road + 1.5 * np.maximum(0, r - 7.5); w = np.zeros(np.shape(r))
    for n, s, kd, t in P.WALLS: w = np.maximum(w, (sd == sg(s)) & (m > t[0][0]) & (m < t[-1][0]))
    out = np.where(w > 0, out, out + (np.minimum(out, hi) - out) * S(27, 17, r)); lo_ = road - .15 - .9 * np.maximum(0, r - 8.4); out = out + (np.maximum(out, lo_) - out) * S(27, 17, r) * S(half + .5, half + 5, d)
    out = out + S(2300, 3800, r) * S(60, 300, raw) * (95 * np.abs(noise(x, y, 640, 201)) + 24 * noise(x, y, 260, 202) - 30)      # (spurs and gullies on the far slopes: a smooth one in the shade read as a lake)
    cut = terraces(out, x, y, r, m, road); return out + (cut - out) * (1 - on_pad(m, sd) * S(32, 28, r))


def main():
    G = Grid(PATH); G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo)))); G.save(NOTE)


if __name__ == '__main__': main()
