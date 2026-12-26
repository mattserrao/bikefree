"""The baked ground's height at a place, for what must sit on a slope: at(m, right) → metres above the sea at metre m of the ride, so far right of the road's middle."""
import functools, math, os
from scipy.ndimage import map_coordinates
from citylib.grid_edit import Grid
from dynjandi import way as W
from dynjandi.squeeze import ROOT


@functools.lru_cache(1)
def _grid(): G = Grid(os.path.join(ROOT, 'routes/scenes/dynjandi-terrain.grid.bin.gz')); return G, {b: k for k, b in enumerate(G.H['fine']['blocks'])}


def ll(la, lo):
    G, ix = _grid(); H = G.H; F = H['fine']; y, x = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); j, i = int(y // F['block']), int(x // F['block'])
    return float(map_coordinates(G.fine[ix[j * F['bnx'] + i]], [[y - j * F['block']], [x - i * F['block']]], order=1)[0])


def at(m, right): return ll(*W.at(m, right))
def sink(m, right, along, across):
    """how far a thing that long and that wide must go down so that no end of it hangs in the air (0 or less)"""
    q = [at(m + a, right + b) for a in (-along, 0, along) for b in (-across, 0, across)]; return round(max(-3., min(0., min(q) - q[4] + .08)), 2)
