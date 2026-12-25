#!/usr/bin/env python3
"""[hellsgate treatment, 25 Dec 2026] The land of Hell's Gate with its cliffs. The survey's 30 m heights had smoothed the red walls into grass hills: here the hills are brought to the road, level ground in front of each wall and the land
behind it as high as its rock (plan.py), falling back into the real hill; the ground under the two towers is made even, and the gorge's mouth is cut where the road turns away from it.
Run on the committed grid of main (it refuses a second time):   git show origin/main:routes/scenes/hellsgate-terrain.grid.bin.gz > routes/scenes/hellsgate-terrain.grid.bin.gz && python3 tools/hellsgate/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from hellsgate import plan, way
PATH = os.path.join(way.ROOT, 'routes/scenes/hellsgate-terrain.grid.bin.gz'); NOTE = 'tools/hellsgate/ground.py'


def S(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


class Land:
    def __init__(s, G):
        H = s.H = G.H; s.A = full(G); s.ny, s.nx = s.A.shape; la = np.linspace(H['north'], H['south'], s.ny)[:, None]; lo = np.linspace(H['west'], H['east'], s.nx)[None]; s.x, s.z = way.xz(np.broadcast_to(la, s.A.shape), np.broadcast_to(lo, s.A.shape)); s.r, s.m, s.side, s.e = way.near(s.x, s.z)
    def at(s, x, z): H = s.H; return map_coordinates(s.A, [(H['north'] - (way.LA - np.asarray(z) / way.K)) / (H['north'] - H['south']) * (s.ny - 1), (way.LO + np.asarray(x) / way.KX - H['west']) / (H['east'] - H['west']) * (s.nx - 1)], order=1, mode='nearest')


def walk(line, step=3.):
    """a wall's line in even steps: x, z, height, and the way into the rock (its right hand)        pure"""
    P = np.array(line, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.arange(0, d[-1], step); x, z, h = (np.interp(u, d, P[:, i]) for i in range(3)); fx, fz = np.gradient(gaussian_filter(x, 3)), np.gradient(gaussian_filter(z, 3)); n = np.hypot(fx, fz); return x, z, h, -fz / n, fx / n


def wall(L, line, front=True, back=230.):
    x, z, h, rx, rz = walk(line); box = (L.x > x.min() - 420) & (L.x < x.max() + 420) & (L.z > z.min() - 420) & (L.z < z.max() + 420); X, Z, A = L.x[box], L.z[box], L.A[box]; T = cKDTree(np.c_[x, z]); q, i = T.query(np.c_[X, Z]); d = np.where((X - x[i]) * rx[i] + (Z - z[i]) * rz[i] >= 0, q, -q); ends = (i > 1) & (i < len(x) - 2); r, e = L.r[box], L.e[box]
    k = np.minimum(1, gaussian_filter(h, 5) / 9)[i]      # (how much of a wall there is: nothing changes beyond its ends)
    if front:      # level ground from the road to its foot and some way under it, rising a little
        lie = e - .35 + .022 * r; f = k * S(8, 15, r) * S(17, 11, d) * S(-150, -90, d) * np.where((d < 0) & (r > np.abs(d) + 75), 0, 1); A = A + (np.where(A > lie, lie, np.maximum(A, lie)) - A) * f
        L.A[box] = A
    ref = gaussian_filter(L.at(x + rx * 2, z + rz * 2), 5)
    top = ref[i] + h[i] * .90 + .045 * np.maximum(0, d - 16); w = np.where(ends | (q < 30), 1, 0) * S(10, 17, d) * (1 - S(back * .30, back, d)); up = A + (np.maximum(A, top) - A) * w * np.minimum(1, k * 3); keep = S(11, 17, r); L.A[box] = A + (up - A) * keep


def pad(L, m, right, inner, outer, rise=.02):
    """even ground round a place beside the road and between it and the road"""
    cx, cz = way.plan(m, right); d = np.hypot(L.x - cx, L.z - cz); rx, rz = way.plan(m, 0); t = np.clip(((L.x - rx) * (cx - rx) + (L.z - rz) * (cz - rz)) / (right * right), 0, 1); g = np.hypot(L.x - rx - t * (cx - rx), L.z - rz - t * (cz - rz)); lie = L.e - .3 + rise * L.r; k = S(outer, inner, np.minimum(d, g + 6)) * S(8, 15, L.r); L.A = L.A + (lie - L.A) * k


def gorge(L):
    P = np.array(plan.AXIS, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, d[-1], 3.); x, z = np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1]); q, i = cKDTree(np.c_[x, z]).query(np.c_[L.x.ravel(), L.z.ravel()]); q, i = q.reshape(L.x.shape), i.reshape(L.x.shape); y0 = way.ele(8180) - 3.2
    floor = y0 - 34 * (u[i] / u[-1]) ** 1.15 + .010 * q ** 2 * (q < 14); k = S(30, 17, q) * S(9, 17, L.r); L.A = L.A + (floor - L.A) * k


def shape(G):
    L = Land(G); A0 = L.A.copy(); F, C = plan.FISCHER, plan.CENTRAL
    pad(L, F['m'], F['right'], 34, 95); pad(L, C['m'], C['right'], 44, 130)
    for name, a, b, s, f, h in plan.ROADSIDE: wall(L, plan.roadside(a, b, s, f, h))
    gorge(L)
    for name, line in plan.GORGE: wall(L, line, front=False, back=160.)
    gorge(L)
    D = L.A - A0; D = np.where(L.r < 9, 0, D); return A0, D


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    A, D = shape(G); H = G.H; ny, nx = A.shape
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); G.save(NOTE); print('raised', D.max().round(1), 'cut', D.min().round(1), 'cells changed', int((np.abs(D) > 1).sum()))
