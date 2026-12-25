#!/usr/bin/env python3
"""[big sur treatment, 24 Dec 2026] What grows where. The satellite's cover calls this coast half meadow and puts woods on open ridges; here the seaward slopes are coastal scrub with grass between, rock where it is steep, redwoods stand in the canyons and in the Big Sur valley, live oaks in the hollows, and the ranch is grass.
Starts from the places file as build_places.py and far_cover.py made it (kept beside this file), so it can be run again after ground.py:      python3 tools/bigsur/cover.py"""
import os, shutil, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import read, write
from citylib.grid_edit import Grid
from bigsur import way as W
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); KEPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places-built.bin.gz'); OUT = os.path.join(ROOT, 'routes/scenes/bigsur-places.bin.gz'); GRID = os.path.join(ROOT, 'routes/scenes/bigsur-terrain.grid.bin.gz')
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
OAK, REDWOOD, MIXED, GRASS, SCRUB, ROCK, PASTURE = 1, 2, 3, 4, 6, 7, 13


def heights():
    """The whole box on one 40 m raster"""
    G = Grid(GRID); return G.H, G.coarse


if __name__ == '__main__':
    magic, H, body = read(KEPT); L = H['landcover']; o, n = L['h']['$bin']; C = np.frombuffer(body, np.uint8, n, o).copy().reshape(L['ny'], L['nx']); J, I = np.mgrid[0:L['ny'], 0:L['nx']]; la = L['north'] - (J + .5) * L['cellM'] / L['mlat']; lo = L['west'] + (I + .5) * L['cellM'] / L['mlon']
    G, z = heights(); v = (G['north'] - la) / (G['north'] - G['south']) * (z.shape[0] - 1); u = (lo - G['west']) / (G['east'] - G['west']) * (z.shape[1] - 1); h = ndimage.map_coordinates(z, [v, u], order=1, mode='nearest'); c = L['cellM']; gy, gx = np.gradient(ndimage.gaussian_filter(h, 1), c); sl = np.hypot(gx, gy)
    hollow = np.clip((ndimage.uniform_filter(h, 11) - h) / 16, -1, 1); deep = np.clip((ndimage.uniform_filter(h, 25) - h) / 40, -1, 1); shade = np.clip(gy / .4, 0, 1); r, m, side, road = (np.asarray(q).reshape(la.shape) for q in W.near(la, lo)); shore = ndimage.distance_transform_edt(h > .5) * c; rnd = ndimage.gaussian_filter(np.random.default_rng(7).random(C.shape), 2.2); rnd = (rnd - rnd.mean()) / rnd.std()
    wood = np.isin(C, (1, 2, 3)); valley = S(29000, 29800, m) * (r < 2600); damp = np.maximum(hollow * .8 + deep * .7 + shade * .35, 0) + wood * .18 + .10 * rnd; inland = S(120, 420, shore)
    out = np.where(rnd + .8 * shade + .5 * sl > .15, SCRUB, GRASS); out = np.where((sl > .95) | (sl > .72) & (rnd > .3), ROCK, out)
    canyon = (damp * inland > .78) & (h > 1); out = np.where(canyon, REDWOOD, out); out = np.where(~canyon & (damp * inland > .56) & (h > 1), OAK, out)
    high = h > 420; out = np.where(high & wood & (rnd > .1), OAK, out); out = np.where(high & ~wood & (rnd > .9), OAK, out)
    ranch = (m > 23300) & (m < 28500) & (r < 1500) & (sl < .30); out = np.where(ranch, np.where((rnd > 1.5) & (r > 200), OAK, PASTURE), out); out = np.where((m > 28500) & (m < 30000) & (r < 260) & (sl < .3), np.where(rnd > .9, OAK, GRASS), out)
    sun = (sl > .42) & (gy < -.16); out = np.where((valley > .5) & (r > 14) & (wood | (deep > .0) | (r < 1100)), np.where(sun & (rnd > -.2) & (r > 90), np.where(rnd > .8, OAK, SCRUB), REDWOOD), out)
    bixby = (m > 14900) & (m < 16600) & (r < 900) & ~((deep > .55) & (side < 0) & (r > 120)); out = np.where(bixby & np.isin(out, (OAK, REDWOOD, MIXED)), SCRUB, out)      # (the bridge stands between bare slopes)
    coast = (m < 24500) & (side > 0) & np.isin(out, (OAK, REDWOOD, MIXED)); out = np.where(coast, SCRUB, out); out = np.where(h < .5, 11, out)
    for a, z, far in ((18190, 18370, 130), (19235, 19390, 120)): out = np.where((m > a) & (m < z) & (side < 0) & (r > 10) & (r < far) & (h > 1), REDWOOD, out)      # (redwoods in the two ravines the road bends into)
    b = bytearray(body); b[o:o + n] = out.astype(np.uint8).tobytes(); write(OUT, magic, H, bytes(b), 'tools/bigsur/cover.py'); K = ['?', 'oak', 'redwood', 'mixed', 'grass', 'farm', 'scrub', 'rock', 'scree', 'ice', 'built', 'water', 'orchard', 'pasture']; q = h > .5; print({K[k]: round(float((out[q] == k).mean()), 3) for k in np.unique(out[q])})
