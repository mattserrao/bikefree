"""The land as ground.py left it: height(metres along, metres right) in m over the sea; shore(m, side) → metres off the road where the land first goes under `level`."""
import os
import numpy as np
from scipy.ndimage import map_coordinates
from sea_slope import Way, ROOT
from citylib.grid_edit import Grid


class Land:
    def __init__(s, way=None):
        s.W = way or Way('atlantic'); G = Grid(os.path.join(ROOT, 'routes/scenes/atlantic-terrain.grid.bin.gz')); H, F = G.H, G.H['fine']; ny, nx, b = F['ny'], F['nx'], F['block']; s.box = (H['north'], H['south'], H['west'], H['east'], ny, nx); st = H['coarse']['step']; J, I = np.mgrid[0:ny, 0:nx]; A = np.zeros((ny + b, nx + b)); A[:ny, :nx] = map_coordinates(G.coarse, [J / st, I / st], order=1, mode='nearest')
        for k, q in enumerate(F['blocks']): j, i = q // F['bnx'] * b, q % F['bnx'] * b; A[j:j + b + 1, i:i + b + 1] = G.fine[k]
        s.A = A
    def at(s, la, lo): n, so, w, e, ny, nx = s.box; return float(map_coordinates(s.A, [[(n - la) / (n - so) * (ny - 1)], [(lo - w) / (e - w) * (nx - 1)]], order=1, mode='nearest')[0])
    def height(s, m, right): return s.at(*s.W.at(m, right))
    def shore(s, m, side, level=.3, start=8, reach=500):
        for r in np.arange(start, reach, 1.5):
            if s.height(m, r * side) < level: return float(r)
