#!/usr/bin/env python3
"""[patios treatment, 23 Dec 2026] How the land lies beside the climb, written down so that the scene script needs neither the grid nor the map's cache: metres over (+) or under (−) the road at 9, 15, 25 and 40 m, every 10 m, left and right.
  python3 tools/patios/ground.py          → tools/patios/ground.json   (again after a change to the terrain grid or the line)
  python3 tools/patios/ground.py --edge   first, once after tools/build_terrain_grid.py patios: along the balcony the land falls away from the railing at once, so that the city shows (tools/sea_slope.py, which refuses to do it twice)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); OUT = (9, 15, 25, 40)


def edge():
    from sea_slope import run
    run('patios', slopes=[dict(fromM=2625, toM=2835, side='left', startM=8, fall=.46, floorM=2400, reachM=330, easeM=25), dict(fromM=2850, toM=3040, side='left', startM=14, fall=.46, floorM=2400, reachM=330, easeM=30), dict(fromM=3150, toM=3326, side='left', startM=8, fall=.50, floorM=2400, reachM=330, easeM=30), dict(fromM=3300, toM=3445, side='left', startM=14, fall=.50, floorM=2400, reachM=330, easeM=25)])


def main():
    from sea_slope import Way
    from citylib.grid_edit import Grid
    W = Way('patios'); G = Grid(os.path.join(HERE, '../../routes/scenes/patios-terrain.grid.bin.gz')); H, F = G.H, G.H['fine']; T = {b: G.fine[k] for k, b in enumerate(F['blocks'])}
    def h(a, b):
        j = (H['north'] - a) / (H['north'] - H['south']) * (F['ny'] - 1); i = (b - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); B = F['block']; q = T[int(j // B) * F['bnx'] + int(i // B)]; y, x = j % B, i % B; y0, x0 = int(y), int(x); u, v = y - y0, x - x0
        return float(q[y0, x0] * (1 - u) * (1 - v) + q[y0 + 1, x0] * u * (1 - v) + q[y0, x0 + 1] * (1 - u) * v + q[y0 + 1, x0 + 1] * u * v)
    row = lambda m, sd: [round(h(*W.at(m, sd * d)) - W.ele(m), 1) for d in OUT]
    d = {'note': 'tools/patios/ground.py', 'out': OUT, 'every': 10, 'left': [row(m, -1) for m in range(0, int(W.total), 10)], 'right': [row(m, 1) for m in range(0, int(W.total), 10)]}; json.dump(d, open(os.path.join(HERE, 'ground.json'), 'w'), separators=(',', ':')); print(len(d['left']), 'metres of ten')


_D = {}
def rise(m, sd, out=15):
    """metres the land stands over the road, `out` metres from its middle (sd −1 left, 1 right)"""
    if not _D: _D.update(json.load(open(os.path.join(HERE, 'ground.json'))))
    L = _D['left' if sd < 0 else 'right']; return L[max(0, min(len(L) - 1, round(m / 10)))][OUT.index(out)]


if __name__ == '__main__':
    if '--edge' in sys.argv: edge()
    main()
