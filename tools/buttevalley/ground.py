#!/usr/bin/env python3
"""[buttevalley treatment, 26 Dec 2026] The land of Butte Valley shaped by hand in the ground that came with it (invented country: no real heights). The bank behind the finish line taken away and a level way out towards the great butte, the land raised to the rims of the rock walls (plan.WALLS),
level seats under things, the road's own bed.      python3 tools/buttevalley/ground.py      (always from the untreated ground in the commit BASE)"""
import math, os, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from meteora.rock_kit import noise
from buttevalley import plan as P, way as W
S, NOTE, BASE = W.S, 'tools/buttevalley/ground.py', '21511e9'; REL = 'routes/scenes/buttevalley-terrain.grid.bin.gz'; PATH = os.path.join(W.ROOT, REL)
SMOOTH = ndimage.gaussian_filter1d(W.H, 26, mode='nearest')
SEATS = [(2500, 46, 30, 0), (5750, -46, 30, 0), (11500, 46, 30, 0), (15650, -46, 30, 0), (8450, -26, 26, 0), (6350, 26, 24, 0), (18930, 26, 20, .2)]      # metre, metres right, radius, over the road


def shape(h, la, lo):
    x, y = W.xy(la, lo); r, m, sd, road = W.near(x, y); out = np.asarray(h, float).copy(); ex, ey = W.pos(W.END); b = math.radians(P.HERO[1]); u = (x - ex) * math.sin(b) + (y - ey) * math.cos(b); v = (x - ex) * math.cos(b) - (y - ey) * math.sin(b)      # (u: on from the line towards the butte, v: right of that way)
    # ---- walls: behind each foot the land goes up to its rim and stays there, then sinks back into the land there was
    ref = np.interp(m, W.M, SMOOTH)
    for name, s, T, seed in P.WALLS:
        on = (sd == (-1 if s == 'left' else 1)) & (m > T[0][0]) & (m < T[-1][0]); f, g = P.side(m, T, 1), P.side(m, T, 2); k = S(.5, 5, g) * on; floor = np.minimum(out, road + .3 + .03 * np.maximum(0, r - 8)); top = ref + g * (1 + .08 * noise(x, y, 46, seed)) - .10 * np.maximum(0, r - f - 30)
        q = floor + (np.maximum(top, out) - floor) * S(f + 7, f + 17, r); low = r < f + 17; q = np.where(low, q, np.maximum(out, top - (r - f - 17) * .22 * S(10, 60, r - f))); out = out + (q - out) * k * S(4.5, 7.5, r) * S(260, 150, r)
    # ---- the way out past the line: level, a shallow dish towards the butte's foot
    e = W.ele(W.END); lane = e - .12 - .9 * S(20, 260, u) + .035 * np.maximum(0, np.abs(v) - 26) + .35 * noise(x, y, 34, 5) * S(14, 40, np.abs(v)); k = S(-14, 6, u) * S(620, 420, u) * S(150, 84, np.abs(v)) * np.where(r < 7, S(-2, 3, u), 1); out = out + (np.minimum(out, lane) - out) * k; out = np.where((k > .5) & (out < lane - 1.2), lane - 1.2, out)
    # ---- the ground beside the last street is level: shops, crowd and tents stand on it
    k = S(19560, 19640, m) * S(30, 20, r) * (u < 6); out = out + (road - .08 + .02 * np.maximum(0, r - 10) - out) * k * S(3.5, 6, r)
    for a, o, rad, up in SEATS: cx, cy = W.pos(a, o); d = np.hypot(x - cx, y - cy); out = out + (W.ele(a) + up - out) * S(rad + 22, rad, d) * S(5, 9, r)
    # ---- last the road's own bed
    past = (m > W.END - 1); lo, hi = road - .16 - .55 * np.maximum(0, r - 11.4), road - .04 + .9 * np.maximum(0, r - 11.4)      # (11.4 m: a cell's own diagonal)
    past = m > W.END - 1; return np.where(past, out, out + (np.clip(out, lo, np.maximum(lo, hi)) - out) * S(22, 13, r))


def main():
    raw = subprocess.run(['git', 'show', f'{BASE}:{REL}'], cwd=W.ROOT, capture_output=True, check=True).stdout; open(PATH, 'wb').write(raw); G = Grid(PATH)
    G.each(lambda h, la, lo: shape(np.asarray(h, float), *(np.broadcast_to(q, np.shape(h)).copy() for q in (la, lo)))); G.save(NOTE)


if __name__ == '__main__': main()
