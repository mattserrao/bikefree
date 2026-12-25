#!/usr/bin/env python3
"""[deathroad treatment, 24 Dec 2026] The land below the ledge falls the way one fears it does. The survey's 30 m heights lay a slope there: here the slope is pushed together towards the road, so that it drops
twice as steeply (three times at SHEER) and meets the real mountain again 230 m out. Nothing is raised, no hollow is dug: every place takes the height of one further out on the same line, and only where that is lower.
Run once on the committed grid (it refuses a second time):   git checkout origin/main -- routes/scenes/deathroad-terrain.grid.bin.gz && python3 tools/deathroad/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter, map_coordinates
from deathroad import way
PATH = os.path.join(way.ROOT, 'routes/scenes/deathroad-terrain.grid.bin.gz'); NOTE = 'tools/deathroad/ground.py'
# where nothing is left under the edge: the bends that look at the ledge ahead, and the great wall
SHEER = [(3180, 3680), (6180, 6620), (8780, 9340), (9860, 10200), (11850, 12620), (13880, 14200), (15050, 16360), (17180, 19300), (21350, 22050), (23900, 25260), (25880, 26360)]
KEEP = [(0, 2000), (4040, 4160), (5370, 5740), (8230, 8480), (11590, 11770), (19890, 20370), (20750, 20880), (22560, 22900), (26700, way.END)]      # the villages at both ends, the level wood in the cloud, the Río Carmen bridge
REACH = 230.
NEEDLES = [(18235, 18420), (25225, 25440)]      # thin spikes of the survey on the valley side


def S(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def pull(m):
    """how strongly the slope is pushed together at each metre, 1 = not at all; eased over 90 m        pure"""
    k = np.full(len(m), 2.0)
    for a, b in SHEER: k = np.maximum(k, 2.0 + 1.1 * np.minimum(S(a - 90, a, m), S(b + 90, b, m)))
    for a, b in KEEP: k = 1 + (k - 1) * (1 - np.minimum(S(a - 160, a, m) if a > 0 else 1, S(b + 160, b, m) if b < way.END else 1))
    return k


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def opened(A, r, m, side, e, h):
    """Where the survey leaves the road in a slot (it lies some 20 m beside its own shelf there) the rock on the valley side is taken off, so that the drop begins at the road's edge."""
    i = np.arange(len(way.M)); R = np.array([h(way.X - way.FZ * q, way.Z + way.FX * q) - way.Y for q in (45, 60, 80, 105)]); deep = gaussian_filter(np.min(R, 0), 14); spike = np.any([(i > a) & (i < b) for a, b in NEEDLES], 0); deep = np.where(spike, np.minimum(deep, -30), deep); on = gaussian_filter((((deep < -24) & (i > 2100) & (i < 26700)) | spike).astype(float), 9)
    j = np.clip(np.round(m).astype(int), 0, len(way.M) - 1); line = e - np.minimum(1.55 * np.maximum(0, r - 5), np.maximum(8, -deep[j])); k = on[j] * (side > 0) * (r < 100) * S(100, 70, r); return np.where(k > 0, A + (np.minimum(A, line) - A) * k, A)


def ribs(m, r, side):
    """how deep the fall lines are cut into the valley side: spurs and gullies that run down the wall, none within 14 m of the road        pure"""
    w = lambda l, q: .5 + .5 * np.sin(m / l * 2 * np.pi + q + 1.3 * np.sin(m / (l * 2.7) * 2 * np.pi + q * 2)); return (17 * w(47, .4) + 9 * w(19, 2.1)) * S(14, 34, r) * S(230, 130, r) * (side > 0)


def notch(A, x, z, end):
    """The road ends on a pass: the hill beyond the finish opens toward the valley and the cloud in it."""
    j = len(way.M) - 11; a = np.radians(258); u, v = (x - way.X[j]) * np.sin(a) - (z - way.Z[j]) * np.cos(a), (x - way.X[j]) * np.cos(a) + (z - way.Z[j]) * np.sin(a)
    line = way.Y[j] - .6 - .24 * np.maximum(0, u - 18) + .9 * np.maximum(0, np.abs(v) - 14 - .50 * u); k = S(7, 17, u) * S(900, 650, u); return np.where(k > 0, A + (np.minimum(A, line) - A) * k, A)


def shape(G):
    H = G.H; A0 = A = full(G); ny, nx = A.shape; la = np.linspace(H['north'], H['south'], ny)[:, None]; lo = np.linspace(H['west'], H['east'], nx)[None]; x, z = way.xz(np.broadcast_to(la, A.shape), np.broadcast_to(lo, A.shape)); r, m, side, e = way.near(x, z)
    P = pull(way.M); k = P[np.clip(np.round(m).astype(int), 0, len(P) - 1)]; at = lambda X, Z: map_coordinates(A, [(H['north'] - (way.LA - Z / way.K)) / (H['north'] - H['south']) * (ny - 1), (way.LO + X / way.KX - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest'); A = gaussian_filter(opened(A, r, m, side, e, at), .6); at = lambda X, Z: map_coordinates(A, [(H['north'] - (way.LA - Z / way.K)) / (H['north'] - H['south']) * (ny - 1), (way.LO + X / way.KX - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')
    i = np.clip(np.round(m).astype(int), 0, len(way.M) - 1); ux, uz = (x - way.X[i]) / np.maximum(r, 1), (z - way.Z[i]) / np.maximum(r, 1); far = r * (1 + (k - 1) * (1 - S(.25 * REACH, REACH, r)))      # (the place whose height it takes)
    low = at(way.X[i] + ux * far, way.Z[i] + uz * far); drop = np.minimum(0, low - A) * (r < REACH) * (r > 1); drop *= S(3, 11, r)
    # the hill's side stays: only ground that lies under the road goes down
    drop *= S(3, -5, np.minimum(A, low) - e); K = np.zeros(len(way.M))
    for a, b in SHEER: K = np.maximum(K, np.minimum(S(a - 60, a, way.M), S(b + 60, b, way.M)))
    B = A0 + gaussian_filter(drop, .8) + np.where(r < 110, A - A0, 0); B = B - ribs(m, r, side) * K[i] * S(-6, -22, B - e)
    # the spine between the two legs at the river stood in teeth, half of each cut from either side: a round shoulder instead
    cx, cz = way.plan(22775, 40); q = S(200, 140, np.hypot(x - cx, z - cz)) * S(9, 20, r); T = np.minimum(B, e + 3 + .75 * np.maximum(0, r - 9)); B = B + (gaussian_filter(T, 2.2) - B) * q; return A0, gaussian_filter(notch(B, x, z, way.END), .5) - A0


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    A, D = shape(G); H = G.H; ny, nx = A.shape
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); G.save(NOTE); print('lowest', D.min().round(1), 'cells changed', int((D < -1).sum()))
