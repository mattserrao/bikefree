#!/usr/bin/env python3
"""[ventoux treatment, 23 Dec 2026] How the ground lies beside any route's road, from its baked terrain: metres above (+) or below (−) the road at 8, 14, 22, 40 and 120 m to the left and right. For putting a thing on the uphill side, or finding a view.
  python3 tools/polish/banks.py <id> [every m = 100] [from] [to]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import ROOT, Way
D = (8, 14, 22, 40, 120)


class Banks:
    def __init__(s, rid):
        s.W = Way(rid); G = s.G = Grid(os.path.join(ROOT, 'routes/scenes', f'{rid}-terrain.grid.bin.gz')); s.F, s.C = G.H['fine'], G.H['coarse']; s.at = {b: k for k, b in enumerate(s.F['blocks'])}
    def h(s, la, lo):
        H, F, G = s.G.H, s.F, s.G; j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); B = F['block']; k = s.at.get(int(j // B) * F['bnx'] + int(i // B))
        a, y, x = (G.fine[k], j % B, i % B) if k is not None else (G.coarse, j / s.C['step'], i / s.C['step']); y0, x0 = min(int(y), a.shape[0] - 2), min(int(x), a.shape[1] - 2); u, v = x - x0, y - y0
        return (a[y0, x0] * (1 - u) + a[y0, x0 + 1] * u) * (1 - v) + (a[y0 + 1, x0] * (1 - u) + a[y0 + 1, x0 + 1] * u) * v
    def off(s, m, right): return s.h(*s.W.at(m, right)) - s.W.ele(m)
    def up(s, m, d=14): return 'left' if s.off(m, -d) > s.off(m, d) else 'right'


if __name__ == '__main__':
    a = sys.argv[1:]; B = Banks(a[0]); step, m0, m1 = (int(a[1]) if len(a) > 1 else 100), int(a[2]) if len(a) > 2 else 0, int(a[3]) if len(a) > 3 else int(B.W.total)
    print('     m  ' + ' '.join(f'L{d:<4}' for d in D[::-1]) + ' | ' + ' '.join(f'R{d:<4}' for d in D))
    for m in range(m0, m1, step): print(f'{m:6d}  ' + ' '.join(f'{B.off(m, -d):5.1f}' for d in D[::-1]) + ' | ' + ' '.join(f'{B.off(m, d):5.1f}' for d in D))
