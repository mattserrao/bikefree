#!/usr/bin/env python3
"""[skaneateles treatment, 24 Dec 2026] What grows where, and the map's own houses. The map's cover hides the lake behind trees and draws every garden as a paved plot; here each stretch gets its own: lawns open to the water, vineyards, the hemlock
gully, pasture and corn, an orchard, sunflowers, the maple wood. The map's houses near the road make room for whole groups (layout.py). Run it again whenever the places file was taken from main (after tools/far_cover.py skaneateles):
    python3 tools/skaneateles/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from skaneateles import shore, way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/skaneateles/cover.py'; P = os.path.join(ROOT, 'routes/scenes/skaneateles-places.bin.gz'); W = way()
# from, to, side (1 right, −1 left), nearest, farthest metre from the road, what grows
WOOD, GRASS, FARM = 'broadleaf', 'meadow', 'farmland'
PLAN = [(0, 1500, 1, 0, 900, GRASS), (0, 1500, -1, 0, 95, GRASS), (1500, 9480, 1, 0, 1200, GRASS), (1500, 4500, -1, 0, 130, GRASS), (4500, 6600, -1, 0, 70, GRASS), (6600, 9480, -1, 0, 260, GRASS),
        (9480, 10330, 1, 6, 260, WOOD), (9480, 10330, -1, 6, 300, WOOD),
        (10330, 13000, 1, 0, 700, FARM), (10330, 13000, -1, 0, 230, FARM), (13000, 13480, -1, 0, 120, GRASS), (13000, 13480, 1, 0, 200, GRASS), (13480, 15620, 1, 0, 900, GRASS), (13480, 15620, -1, 0, 260, GRASS),
        (15620, 16420, 1, 7, 160, WOOD), (15620, 16420, -1, 7, 260, WOOD), (16420, 17620, 1, 0, 500, GRASS), (16420, 17620, -1, 0, 200, GRASS), (17620, 18330, 1, 0, 800, GRASS), (17620, 18330, -1, 0, 190, GRASS),
        (18330, 19560, 1, 7, 190, WOOD), (18330, 19560, -1, 7, 300, WOOD), (19560, 21900, 1, 0, 1300, GRASS), (19560, 21900, -1, 0, 210, GRASS)]
# from where, degrees right of the way ridden, half as wide, how far: no wood in the way of the lake
CONES = [(15010, 95, 42, 3200), (14950, 60, 24, 3200), (17700, 32, 24, 2600), (18900, 95, 16, 2400), (20300, 34, 30, 3000), (20700, 60, 40, 2600), (21780, 150, 34, 3000), (11000, 70, 45, 1500), (13900, 40, 34, 1500)]
HOUSES = [(0, 1500, -1, 78), (0, 1500, 1, 260), (1500, 9480, 1, 1200), (1500, 9480, -1, 95), (9480, 10330, 1, 200), (9480, 10330, -1, 200), (10330, 21900, 1, 330), (10330, 21900, -1, 130)]      # none of the map's houses nearer than this


def main():
    magic, H, body = read(P); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses'].index; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (J + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (I + .5) * L['cellM'] / L['mlon']
    x, y = W.local(la, lo); box = (x > W.q[:, 0].min() - 3300) & (x < W.q[:, 0].max() + 3300) & (y > W.q[:, 1].min() - 3300) & (y < W.q[:, 1].max() + 3300); c = C[box]; r, m, lat, road = W.near(la[box], lo[box]); was = c.copy(); wet = c == K('water')
    c[(c == K('built')) & (r < 900) & ~((m < 1500) & (lat < -95))] = K(GRASS)
    for a, b, sd, r0, r1, k in PLAN: c[(m >= a) & (m < b) & (np.sign(lat) == sd) & (r >= r0) & (r < r1) & ~wet] = K(k)
    for m0, turn, half, far in CONES:
        ex, ey = W.xy(m0); dx, dy = x[box] - ex, y[box] - ey; d = np.hypot(dx, dy); b = (np.degrees(np.arctan2(dx, dy)) - W.head(m0) - turn + 180) % 360 - 180; c[(np.abs(b) < half) & (d < far) & (r > 9) & np.isin(c, [K(q) for q in ('broadleaf', 'conifer', 'mixed', 'scrub')]) & ~((m > 9480) & (m < 10330) | (m > 18330) & (m < 19560) & (r < 190) | (m > 15620) & (m < 16420) & (r < 160))] = K(FARM)
    C[box] = c; print(int((c != was).sum()), 'cells changed'); out = bytearray(body); out[o:o + n] = C.tobytes()
    B = H['buildings']; r, m, lat, road = W.near(np.array([b[0] for b in B]), np.array([b[1] for b in B])); gone = np.zeros(len(B), bool)
    for a, b, sd, far in HOUSES: gone |= (m >= a) & (m < b) & (np.sign(lat) == sd) & (r < far)
    H['buildings'] = [b for b, g in zip(B, gone) if not g]; print(int(gone.sum()), 'of', len(B), 'houses gone'); H['streets'] = []
    if (c != was).any() or gone.any(): write(P, magic, H, bytes(out), NOTE)


if __name__ == '__main__': main()
