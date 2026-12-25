#!/usr/bin/env python3
"""[central park treatment, 24 Dec 2026] The beds of the park's waters: the survey stands above the water's level in places (an old wall under the Reservoir, the Lake's shallows) and showed as strips of lawn on it.
Inside each mapped shore the ground now falls away below the level the scene gives that water. Run once after tools/build_terrain_grid.py centralpark (it refuses a second time):   python3 tools/centralpark/ground.py"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/centralpark/ground.py'; KX, KY = 111320 * math.cos(math.radians(40.782)), 111320


def main():
    from newyork_scenes import LEVEL
    G = Grid(os.path.join(ROOT, 'routes/scenes/centralpark-terrain.grid.bin.gz'))
    if NOTE in G.H.get('provenance', {}).get('edits', []): sys.exit('done already: build the grid again first')
    P = [(np.array([((lo + 73.966) * KX, (la - 40.782) * KY) for la, lo in p['ring']]), LEVEL[p['name']]) for p in json.load(open(os.path.join(ROOT, 'tools/sources/centralpark-landmarks.json')))['pools'] if p['name'] in LEVEL]; n = [0]
    def fn(h, la, lo):
        x, y = np.broadcast_to((lo + 73.966) * KX, h.shape), np.broadcast_to((la - 40.782) * KY, h.shape); h = np.array(h, float)
        for r, level in P:
            box = (x > r[:, 0].min()) & (x < r[:, 0].max()) & (y > r[:, 1].min()) & (y < r[:, 1].max())
            if not box.any(): continue
            px, py = x[box], y[box]; inn = np.zeros(len(px), bool); d = np.full(len(px), 1e9)
            for (a, b), (c, e) in zip(r, np.roll(r, -1, 0)):
                hit = (b > py) != (e > py); t = np.where(hit, (c - a) * (py - b) / np.where(e == b, 1e-9, e - b) + a, 0); inn ^= hit & (px < t); L = (c - a) ** 2 + (e - b) ** 2 or 1e-9; u = np.clip(((px - a) * (c - a) + (py - b) * (e - b)) / L, 0, 1); d = np.minimum(d, np.hypot(px - a - u * (c - a), py - b - u * (e - b)))
            low = level - .25 - np.minimum(2.2, d * .13); cur = h[box]; new = np.where(inn, np.minimum(cur, low), cur); n[0] += int((new < cur - .2).sum()); h[box] = new
        return h
    G.each(fn); G.save(NOTE); print(n[0], 'points lowered')


if __name__ == '__main__': main()
