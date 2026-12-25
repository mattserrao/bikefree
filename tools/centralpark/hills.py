#!/usr/bin/env python3
"""[central park, third round, 24 Dec 2026] Low hills off the drive on the open lawns of km 4–5 (owner: "low hills and tree groups"): they give the meadows depth and hide the flat far edge. Smooth domes, none nearer the drive than 22 m, so the road, its banks and its metres stay.
Run once after tools/centralpark/ground.py (it refuses a second time):   python3 tools/centralpark/hills.py        The groups of trees on them: groups(), used by woods.py"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/centralpark/hills.py'; KY = 111320; KX = KY * math.cos(math.radians(40.79))

# (metre, m from the drive: + right, half length along it, half width, height, what grows on top, how much of the top is wooded)
HILLS = [(4085, 74, 62, 40, 6.5, ('sugar0', 'linden0', 'scarlet0'), .55), (4215, 80, 58, 40, 6.0, ('scarlet0', 'sugar0', 'linden1'), .5), (4325, 92, 52, 44, 7.0, ('linden0', 'sugar0', 'elm0'), .6), (4530, 84, 62, 44, 6.0, ('sugar0', 'scarlet0', 'linden0'), .55), (4655, 88, 52, 40, 8.0, ('linden1', 'sugar1', 'scarlet0'), .55),
         (4300, -142, 72, 46, 8.0, ('linden0', 'sugar0', 'scarlet0'), .6), (4448, -74, 40, 34, 5.5, ('sugar0', 'scarlet0', 'linden0'), .45), (4440, -168, 70, 44, 9.0, ('elm0', 'linden1', 'sugar0'), .6), (4585, -150, 74, 48, 9.0, ('scarlet0', 'linden0', 'sugar1'), .6), (4700, -96, 46, 40, 6.0, ('linden0', 'sugar0', 'scarlet0'), .5)]


def groups(W):
    """A ring of ground on the top of each hill for its trees."""
    out = []
    for i, (m, lat, a, b, _, sp, k) in enumerate(HILLS):
        out.append({'ring': [list(W.at(m + a * k * math.cos(t) * (1 + .22 * math.sin(3 * t + i)), lat + b * k * math.sin(t) * (1 + .18 * math.cos(2 * t + i)))) for t in (j * math.tau / 10 for j in range(10))], 'species': list(sp), 'spacingM': 11.5, 'scale': round(.9 + .08 * (i % 3), 2)})
    return out


def main():
    from centralpark import W
    from citylib.grid_edit import Grid
    G = Grid(os.path.join(ROOT, 'routes/scenes/centralpark-terrain.grid.bin.gz'))
    if NOTE in G.H.get('provenance', {}).get('edits', []): sys.exit('done already: build the grid again first')
    line = np.array([W.at(m, 0) for m in np.arange(3900, 5000, 5)]); X, Y = line[:, 1] * KX, line[:, 0] * KY; D = []
    for m, lat, a, b, h, *_ in HILLS: (p, q), t = W.at(m, lat), math.radians(W.head(m)); D.append((q * KX, p * KY, math.sin(t), math.cos(t), a, b, h))
    n = [0]
    def fn(h, la, lo):
        x, y = np.broadcast_to(lo * KX, h.shape), np.broadcast_to(la * KY, h.shape); add = np.zeros(h.shape)
        for cx, cy, s, c, a, b, H in D:
            u, v = (x - cx) * s + (y - cy) * c, (x - cx) * c - (y - cy) * s; r = np.clip(1 - (u / a) ** 2 - (v / b) ** 2, 0, 1); add = np.maximum(add, H * r * r * (3 - 2 * r))
        on = add > .02
        if not on.any(): return h
        d = np.min(np.hypot(x[on][:, None] - X, y[on][:, None] - Y), 1); k = np.clip((d - 22) / 20, 0, 1); out = np.array(h, float); out[on] += add[on] * k * k * (3 - 2 * k); n[0] += int(on.sum()); return out
    G.each(fn); G.save(NOTE); print(n[0], 'points raised')


if __name__ == '__main__': main()
