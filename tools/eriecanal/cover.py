#!/usr/bin/env python3
"""[eriecanal treatment, 25 Dec 2026] What grows where, and the map's own houses. The map lays one maple wood along nearly the whole canal and paves every garden; here each stretch gets its own openness. The map's houses near the road make room for whole groups (layout.py).
Run it again whenever the places file was taken from main:   python3 tools/eriecanal/cover.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from eriecanal import AQ, frame, way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/eriecanal/cover.py'; P = os.path.join(ROOT, 'routes/scenes/eriecanal-places.bin.gz'); W = way()
WOOD, GRASS, FARM = 'broadleaf', 'meadow', 'farmland'; FAR = 99999
# from, to, side (1 right, −1 left), nearest, farthest metre from the road, what grows
PLAN = [(0, 1500, 1, 0, 170, GRASS), (0, 1500, -1, 0, 130, GRASS), (1500, 1940, 1, 0, 260, GRASS), (1500, 1940, -1, 0, 60, GRASS),
        # the towpath: meadow, willows by open fields, a dark wood, the lock's green, wide water
        (1940, 2480, 1, 0, 110, GRASS), (1940, 2480, -1, 0, 34, GRASS), (1940, 2480, -1, 34, 200, WOOD), (2480, 3420, 1, 0, 300, FARM), (2480, 3420, -1, 26, 180, WOOD), (3420, 3960, 1, 7, 220, WOOD), (3420, 3960, -1, 24, 200, WOOD), (3960, 4200, 1, 0, 60, GRASS), (3960, 4200, 1, 60, 240, WOOD), (3960, 4420, -1, 24, 200, WOOD), (4200, 4420, 1, 7, 200, WOOD), (4420, 5290, 1, 0, 160, GRASS), (4420, 5200, -1, 0, 130, GRASS), (4420, 5200, -1, 130, 330, WOOD),
        (5290, 6600, 1, 0, 120, GRASS), (5290, 6600, -1, 0, 120, GRASS), (6600, 8400, 1, 0, 340, FARM), (6600, 8400, -1, 0, 240, FARM), (8400, 9250, 1, 0, 300, GRASS), (8400, 9250, -1, 0, 200, FARM), (9250, 10450, -1, 7, 150, WOOD), (9250, 9900, 1, 0, 150, GRASS), (9900, 10450, 1, 7, 140, WOOD),
        (10450, 12000, 1, 0, 500, FARM), (10450, 12000, -1, 0, 260, FARM), (12000, 12440, 1, 7, 160, WOOD), (12000, 12440, -1, 7, 160, WOOD), (12440, 13680, 1, 0, 340, FARM), (13680, 14560, 1, 0, 340, GRASS), (12440, 14560, -1, 0, 260, FARM), (14560, 15780, 1, 0, 110, GRASS), (14560, 15780, -1, 0, 110, GRASS),
        (15780, 16780, 1, 7, 170, WOOD), (15780, 16780, -1, 24, 190, WOOD), (16780, 17420, 1, 0, 160, GRASS), (16780, 17420, -1, 0, 120, GRASS), (17420, 18640, 1, 8, 170, WOOD), (17420, 18640, -1, 24, 60, GRASS), (18640, 19060, 1, 0, 130, GRASS), (18640, 19060, -1, 0, 90, GRASS),
        (19060, 19520, 1, 7, 90, WOOD), (19060, 19520, -1, 7, 160, WOOD), (19520, 20980, 1, 0, 230, GRASS), (19520, 20390, -1, 9, 170, WOOD), (20390, 20980, -1, 0, 330, GRASS), (20980, 21200, 1, 7, 150, WOOD), (20980, 21300, -1, 7, 200, WOOD), (21200, 21640, 1, 0, 260, FARM), (21300, 21640, -1, 0, 90, GRASS), (21640, 22080, 1, 7, 160, WOOD), (21640, 22080, -1, 7, 200, WOOD),
        (22080, 23380, 1, 6, 260, WOOD), (22080, 23380, -1, 6, 260, WOOD), (23380, FAR, 1, 0, 130, GRASS), (23380, FAR, -1, 0, 130, GRASS)]
HOUSES = [(0, 1940, 1, 230), (0, 1940, -1, 150), (1940, 5400, 1, 340), (1940, 5400, -1, 260), (5400, 6600, 1, 90), (5400, 6600, -1, 90), (6600, 14560, 1, 150), (6600, 14560, -1, 150), (14560, 15780, 1, 90), (14560, 15780, -1, 90), (15780, 19060, 1, 300), (15780, 19060, -1, 260), (19060, FAR, 1, 420), (19060, FAR, -1, 340)]      # none of the map's houses nearer than this


def main():
    magic, H, body = read(P); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); K = H['landcoverClasses'].index; J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (J + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (I + .5) * L['cellM'] / L['mlon']
    x, y = W.local(la, lo); r, m, lat, road = W.near(la, lo); was = C.copy(); wet = C == K('water')
    C[(C == K('built')) & (r < 900)] = K(GRASS)
    for a, b, sd, r0, r1, k in PLAN: C[(m >= a) & (m < b) & (np.sign(lat) == sd) & (r >= r0) & (r < r1) & ~wet] = K(k)
    # round the aqueduct, and down the hill from the finish to it: open grass, a wood on each side of the view
    (ox, oy), (ux, uy), (vx, vy) = frame(); u, v = (x - ox) * ux + (y - oy) * uy, (x - ox) * vx + (y - oy) * vy; C[(np.hypot(u + 10, v - 40) < 230) & (v > -110) & ~wet] = K(GRASS); C[(np.hypot(u, v) < 330) & (v < -110)] = K(WOOD); C[(u < -230) & (u > -760) & (v > 12) & (v < 330) & (r > 24)] = K(WOOD)
    ex, ey = W.xy(W.END - 4); L_ = np.hypot(ox - ex, oy - ey); ax, ay = (ox - ex) / L_, (oy - ey) / L_; a, b = (x - ex) * ax + (y - ey) * ay, (x - ex) * ay - (y - ey) * ax
    C[(a > -60) & (a < 860) & (np.abs(b) < 70 + .16 * np.maximum(a, 0)) & ~wet] = K(GRASS)
    brg = (np.degrees(np.arctan2(x - ex, y - ey)) % 360); d = np.hypot(x - ex, y - ey); C[(brg > 84) & (brg < 150) & (d < 620) & (r > 6) & ~wet] = K(GRASS); C[(brg > 84) & (brg < 128) & (d >= 620) & (d < 1150) & (r > 9) & ~wet & (((x // 170 + y // 210) % 2) < 1)] = K(FARM)
    print(int((C != was).sum()), 'cells changed'); out = bytearray(body); out[o:o + n] = C.tobytes()
    B = H['buildings']; r, m, lat, road = W.near(np.array([q[0] for q in B]), np.array([q[1] for q in B])); bx, by = W.local(np.array([q[0] for q in B]), np.array([q[1] for q in B])); gone = np.hypot(bx - ox, by - oy) < 520
    for a, b, sd, far in HOUSES: gone |= (m >= a) & (m < b) & (np.sign(lat) == sd) & (r < far)
    H['buildings'] = [q for q, g in zip(B, gone) if not g]; print(int(gone.sum()), 'of', len(B), 'houses gone'); H['streets'] = []
    if (C != was).any() or gone.any(): write(P, magic, H, bytes(out), NOTE)


if __name__ == '__main__': main()
