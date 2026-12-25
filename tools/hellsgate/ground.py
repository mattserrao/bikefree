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


def apron(L, line):
    """no knoll stands between the road and a wall that is seen from it"""
    x, z, h, rx, rz = walk(line); q, i = cKDTree(np.c_[x, z]).query(np.c_[L.x.ravel(), L.z.ravel()]); q, i = q.reshape(L.x.shape), i.reshape(L.x.shape); d = np.where((L.x - x[i]) * rx[i] + (L.z - z[i]) * rz[i] >= 0, q, -q); k = S(-95, -60, d) * S(16, 11, d) * S(9, 17, L.r) * S(5, 14, h[i]) * S(170, 130, L.r); L.A = L.A + (np.minimum(L.A, L.e - .3 + .015 * L.r) - L.A) * k


def gorge(L):
    P = np.array(plan.AXIS, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.arange(0, d[-1], 3.); x, z = np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1]); q, i = cKDTree(np.c_[x, z]).query(np.c_[L.x.ravel(), L.z.ravel()]); q, i = q.reshape(L.x.shape), i.reshape(L.x.shape); y0 = way.ele(8180) - 3.2
    floor = y0 - 34 * (u[i] / u[-1]) ** 1.15 + .010 * q ** 2 * (q < 14); k = S(30, 17, q) * S(9, 17, L.r); L.A = L.A + (floor - L.A) * k


LONGONOT = (-.9145, 36.4565); LAKE = 1881.0; RIM = (14560, 2214.)


def longonot(h, la, lo):
    """Mount Longonot, ten kilometres off, twice as high over the plain as in life (the owner: larger than life): a broad cone, cut by gullies, its top a torn crater rim        pure, for the near land and the far"""
    n, e = (np.asarray(la) - LONGONOT[0]) * way.K, (np.asarray(lo) - LONGONOT[1]) * way.KX; r = np.hypot(n, e); a = np.arctan2(n, e); foot = 2030.; R = 1550.
    rim = 3820 + 130 * np.sin(a + 2.6) + 75 * np.sin(3 * a + .4) + 48 * np.sin(5 * a + 2) + 30 * np.sin(11 * a); out = np.maximum(0, r - R); gully = 62 * np.sin(a * 17 + r / 900) + 38 * np.sin(a * 31 - r / 1500); cone = foot + (rim - foot) * np.exp(-(out / 2250) ** 1.12) + gully * S(0, 700, out) * S(5200, 2200, out)
    inside = rim - 420 * S(R, R - 620, r); up = np.where(r < R, inside, cone); return h + np.maximum(0, up - h) * S(8600, 6200, r)


def rim_view(L):
    """From the rim the land falls away to Lake Naivasha: the low shoulders that hid it come down to a line from the rim to the shore; and the lake's bay reaches some kilometres nearer."""
    X, Z = way.plan(RIM[0]); d = np.hypot(L.x - X, L.z - Z); b = (np.degrees(np.arctan2(L.x - X, -(L.z - Z))) + 180) % 360 - 180; cap = RIM[1] - 6 - .050 * d; k = S(-78, -60, b) * S(52, 34, b) * S(16, 60, L.r) * S(7600, 6400, d) * S(60, 200, d); over = np.maximum(0, L.A - cap); print('rim: cut at most', (over * k).max().round(1)); L.A = L.A - over * k
    n = (way.LA - L.z / way.K + .8395) * way.K; shore = 420 * np.sin(L.x / 900 + 1) + 240 * np.sin(L.x / 370) + 110 * np.sin(L.x / 140 + 2); inn = n - shore; w = S(-900, 250, inn); bed = np.where(inn > 0, LAKE - 1.2 - np.minimum(6, inn / 90), LAKE + .004 * -inn); L.A = L.A + (np.minimum(L.A, bed + 60 * (1 - w)) - L.A) * S(-1000, -300, inn) * S(500, 900, L.r)
    return (L.A < LAKE - .2) & (n > -700)


def brink(L):
    """the rim is a brink: on the left of the road the ground breaks away twelve metres from the wheels, forty metres down, and goes on falling to the plain"""
    k = S(14420, 14620, L.m) * S(15420, 15240, L.m) + S(15500, 15680, L.m) * S(16420, 16260, L.m); drop = 42 * S(11.5, 40, L.r) + .10 * np.maximum(0, L.r - 40); L.A = L.A + (np.minimum(L.A, L.e - .3 - drop) - L.A) * k * (L.side < 0) * S(1250, 850, L.r)


def banks(L, D):
    """how high the land stands 13 m beside the road, left and right, every 10 metres (bank.json: places.py asks it, so that the scene builds without the ground's file)"""
    import json
    A = L.A; L.A = A if D is None else D; h = [np.round(L.at(way.X - way.FZ * q, way.Z + way.FX * q) - way.Y, 1) for q in (-13, 13)]; L.A = A; json.dump([[float(a), float(b)] for a, b in zip(*(q[::10] for q in h))], open(os.path.join(way.ROOT, 'tools/hellsgate/bank.json'), 'w'), separators=(',', ':'))


def lakes(G, wet):
    """the lake's picture for the water: cells of 40 m, run lengths"""
    H = G.H; ny, nx = wet.shape; q = 4; a = wet[::q, ::q].astype(int); v = a.ravel(); cut = np.flatnonzero(np.diff(v)) + 1; s = np.r_[0, cut]; e = np.r_[cut, len(v)]; rle = [int(x) for i, j in zip(s, e) for x in (v[i], j - i)]; cell = (H['north'] - H['south']) * way.K / (a.shape[0] - 1)
    H['lakes'] = {'cellM': round(cell, 3), 'nx': a.shape[1], 'ny': a.shape[0], 'rle': rle, 'list': [{'id': 1, 'level': LAKE, 'areaHa': round(float(a.sum()) * cell * cell / 1e4, 1), 'lat': -.80, 'lon': 36.35}]}; print('lake', H['lakes']['list'][0]['areaHa'], 'ha')


def far():
    import base64, json, subprocess
    f = 'routes/scenes/hellsgate-far.json'; d = json.loads(subprocess.check_output(['git', '-C', way.ROOT, 'show', f'origin/main:{f}'])) if 'raised' in json.load(open(os.path.join(way.ROOT, f))) else json.load(open(os.path.join(way.ROOT, f))); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; x, z = np.meshgrid(q, q); la, lo = d['center'][0] - z / way.K, d['center'][1] + x / way.KX
    h = longonot(h, la, lo); d['h'] = base64.b64encode(np.clip(np.round(h - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d['raised'] = 'Mount Longonot (tools/hellsgate/ground.py)'; json.dump(d, open(os.path.join(way.ROOT, f), 'w'), separators=(',', ':')); print('Longonot', h[118:130, 136:150].max())


def shape(G):
    L = Land(G); A0 = L.A.copy(); F, C = plan.FISCHER, plan.CENTRAL; L.A = longonot(L.A, way.LA - L.z / way.K, way.LO + L.x / way.KX); wet = rim_view(L); lakes(G, wet)
    brink(L); pad(L, 14350, -13, 13, 27, .0); pad(L, F['m'], F['right'], 34, 95); pad(L, C['m'], C['right'], 44, 130); pad(L, 10175, -25, 26, 78, .012); pad(L, 19060, 22, 30, 95, -.034); pad(L, 3012, 12, 16, 48, .01)
    for m, r, h, w, d in plan.KOPJES: pad(L, m, r, w * .6, w * 1.6, .012)
    for name, a, b, s, f, h in plan.ROADSIDE: wall(L, plan.roadside(a, b, s, f, h))
    gorge(L)
    for name, line in plan.GORGE: apron(L, line); wall(L, line, front=False, back=280.)
    gorge(L)
    D = L.A - A0; D = np.where(L.r < 9, 0, D); banks(L, A0 + D); return A0, D


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    A, D = shape(G); H = G.H; ny, nx = A.shape
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); G.save(NOTE); far(); print('raised', D.max().round(1), 'cut', D.min().round(1), 'cells changed', int((np.abs(D) > 1).sum()))
