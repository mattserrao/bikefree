#!/usr/bin/env python3
"""From where can the road see a place? Walks the line of sight over the shaped land and through the towers.      python3 tools/ninhbinh/sight.py x y height_over_sea [width]   → the metres of the plan, how far off, how many degrees from straight ahead, how large"""
import os, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ninhbinh import land, plan, towers
CELL = 20.


def field():
    x, y = np.meshgrid(np.arange(-5000, 2400, CELL), np.arange(9000, -1200, -CELL)); h, _ = land.shape(x, y); return h
def seen(px, py, top, h, step=20):
    """[(metre, distance, degrees off straight ahead)] where nothing hides the place's top"""
    out = []; T = towers.LIST
    for m in np.arange(0, plan.END, step):
        x, y = plan.at(m); z = float(plan.height(m)) + 2.4; d = float(np.hypot(px - x, py - y))
        if d < 30 or d > 4200: continue
        t = np.arange(12, d - 14, 12.) / d; X, Y, Z = x + (px - x) * t, y + (py - y) * t, z + (top - z) * t; g = map_coordinates(h, [(9000 - Y) / CELL, (X + 5000) / CELL], order=1)
        if (g > Z).any(): continue
        hid = False
        for q in T:
            u = np.clip(((q['x'] - x) * (px - x) + (q['y'] - y) * (py - y)) / d ** 2, 0, 1); r = np.hypot(x + (px - x) * u - q['x'], y + (py - y) * u - q['y'])
            if r < q['w'] * .46 and u * d > 5 and u < .98 and z + (top - z) * u < plan.WATER + q['h'] * .85: hid = True; break
        if hid: continue
        b = (np.degrees(np.arctan2(px - x, py - y)) - plan.head(m) + 180) % 360 - 180; out.append((float(m), d, float(b)))
    return out
def runs(S, most=30, step=20):
    out = []
    for m, d, b in S:
        if abs(b) > most: continue
        if out and m - out[-1][1] <= step * 1.5: out[-1][1] = m; out[-1][2] = min(out[-1][2], d); out[-1][3].append(round(b))
        else: out.append([m, m, d, [round(b)]])
    return [(round(a), round(b), round(d), q[0], q[-1]) for a, b, d, q in out]


if __name__ == '__main__':
    H = field(); A = [float(v) for v in sys.argv[1:]]
    for name, (x, y, top) in ({'place': A[:3]} if A else {'dragon': (*plan.DRAGON, 132), 'peak': (*plan.PEAK, 130), 'temple': (*plan.TEMPLE, 26), 'gate 1': (*plan.at(plan.GATE1), 15), 'gate 2': (*plan.at(plan.GATE2), 15), 'three towers': (-2990, 3190, 170), 'citadel tower': (-960, 8010, 150), 'cave mouth': (*plan.at(plan.CAVE[0]), 12)}).items(): print(name, runs(seen(x, y, top, H)))
