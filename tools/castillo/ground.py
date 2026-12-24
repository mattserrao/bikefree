#!/usr/bin/env python3
"""[castillo treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: the mountain under the crown drawn up (massif.py shoulders), the spurs between it and the road let down to the line of sight
(their own shape kept, only lower), a tame bank where the road is cut in. The coarse land the phones' version draws far off gets the same mountain.
Run once after tools/build_terrain_grid.py castillo, tools/relief.py castillo and tools/far_terrain_route.py castillo (it refuses a second time):   python3 tools/castillo/ground.py"""
import base64, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from castillo import massif, way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/castillo-terrain.grid.bin.gz'); FAR = os.path.join(ROOT, 'routes/scenes/castillo-far.json'); NOTE = 'tools/castillo/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# from where the crown shall be seen: metres along, and the height on it that must stay clear
EYES = [(m, 1580) for m in range(1100, 4300, 160)] + [(m, 1640) for m in range(4300, 9200, 350)] + [(m, 1600) for m in range(11300, 14700, 130)] + [(m, 1620) for m in range(14700, 15650, 120)]


def sight(x, y, h, r, W):
    cut = np.zeros(np.shape(h))
    for m, clear in EYES:
        ex, ey = massif.xy(*W.at(m)); eye = W.ele(m) + 3; D = math.hypot(ex, ey); ux, uy = -ex / D, -ey / D; dx, dy = x - ex, y - ey; along = dx * ux + dy * uy; off = np.abs(dy * ux - dx * uy); wide = 260 + 1150 * np.clip(along / D, 0, 1)
        k = S(wide + 420, wide, off) * S(60, 330, along) * S(D - 1000, D - 1900, along); plane = eye + (clear - eye) * along / D; cut = np.maximum(cut, np.maximum(0, h - plane) * k)
    return h - cut * .93 * S(35, 190, r)


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'; W = way()
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = massif.xy(la, lo); r = W.near(la, lo)[0].reshape(h.shape); k = S(260, 980, r); up = massif.shoulders(x, y, h); return sight(x, y, h + (up - h) * k, r, W)
    G.each(fn); G.save(NOTE)
    d = json.load(open(FAR)); assert NOTE not in d.get('edits', []); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] + Z[::-1] / 110540; lo = d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0])))
    x, y = massif.xy(la, lo); up = massif.shoulders(x, y, h); h = np.where(np.hypot(x, y) < 6500, up - 90 * np.exp(-(np.hypot(x, y) / 2600) ** 2), h); d['h'] = base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
