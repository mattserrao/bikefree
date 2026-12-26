#!/usr/bin/env python3
"""From where on the road Teide's top is seen, from the shaped ground: degrees right of ahead, how high it stands, how much of it is free over whatever comes before its flank.      python3 tools/teide/seen.py"""
import math, os, sys
import numpy as np
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from teide import land, way as W


def ground():
    G = Grid(os.path.join(W.ROOT, 'routes/scenes/teide-terrain.grid.bin.gz')); H, F = G.H, G.H['fine']; A = map_coordinates(G.coarse, np.mgrid[0:F['ny'], 0:F['nx']] / H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): B = F['block']; j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return lambda x, z: map_coordinates(A, [(H['north'] - (W.LA - np.asarray(z) / W.K)) / (H['north'] - H['south']) * (F['ny'] - 1), (W.LO + np.asarray(x) / W.KX - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1)], order=1, mode='nearest')


if __name__ == '__main__':
    at = ground(); tx, tz = land.TOP; top = float(at(np.array([tx + 75 * math.cos(a) for a in np.arange(0, 6.3, .3)]), np.array([tz + 75 * math.sin(a) for a in np.arange(0, 6.3, .3)])).max()); print('top', round(top))
    for m in [*range(13900, 15000, 50), *range(15000, int(W.END) + 1, 300), int(W.END)]:
        x, z = W.plan(m); y = W.ele(m) + 2.6; D = math.hypot(tx - x, tz - z); s = np.arange(10, D - 90, 10.); an = np.degrees(np.arctan2(at(x + (tx - x) * s / D, z + (tz - z) * s / D) - y, s)); t = math.degrees(math.atan2(top - y, D)); an = np.where(s < D - 500, an, -90); i = int(an.argmax()); far = an[s < max(D - 2600, 200)].max(); rel = (math.degrees(math.atan2(tx - x, z - tz)) - W.head(m) + 180) % 360 - 180
        print(f'{m / 1000:6.2f}  {rel:+5.0f}°  {D / 1000:4.1f} km  stands {t:4.1f}°  highest before it {an[i]:5.1f}° at {s[i]:5.0f} m   free of what lies nearer {t - far:5.1f}°', '' if an[i] < t else 'HIDDEN')
