#!/usr/bin/env python3
"""[crownrange treatment, 26 Dec 2026] The land of the ride shaped by hand in the baked ground (plan.py):
  shoulder  the hill about a kilometre before the saddle let down (the owner's choice), so that the Wakatipu basin shows from the finish
  zigzag    on its falling side every leg of the Zig Zag stands on a wall, the land down right behind it; on the other the hill comes to the road
  cuts      a steep face behind every rock cutting (rock_kit.py stands the schist before it)
  benches   level ground where one stops and looks; seats for the farm
  banks     nothing over the road's edge
Run once after  python3 tools/build_terrain_grid.py crownrange  (it refuses a second time; tools/crownrange/build.sh starts from main's own grid):   python3 tools/crownrange/ground.py"""
import math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hardknott.ground import full, noise, S
from crownrange import plan as P, way
PATH = os.path.join(way.ROOT, 'routes/scenes/crownrange-terrain.grid.bin.gz'); NOTE = 'tools/crownrange/ground.py'


class Land:
    """the whole land as one ten-metre sheet, with its places on the plan"""
    def __init__(s, G):
        H = s.H = G.H; s.A = full(G); ny, nx = s.A.shape; s.la, s.lo = np.linspace(H['north'], H['south'], ny), np.linspace(H['west'], H['east'], nx); s.x, s.z = way.xz(s.la, s.lo)
    def ij(s, x, z): return (np.asarray(z, float) - s.z[0]) / (s.z[-1] - s.z[0]) * (len(s.z) - 1), (np.asarray(x, float) - s.x[0]) / (s.x[-1] - s.x[0]) * (len(s.x) - 1)
    def at(s, x, z): j, i = s.ij(x, z); q = map_coordinates(s.A, [np.atleast_1d(j), np.atleast_1d(i)], order=1, mode='nearest'); return q if np.ndim(j) else q[0]
    def box(s, x0, x1, z0, z1): (j0, j1), (i0, i1) = (np.clip(np.round(v).astype(int), 0, n - 1) for v, n in zip(s.ij(np.array([x0, x1]), np.array([z0, z1])), s.A.shape)); return np.s_[j0:j1 + 1, i0:i1 + 1]


def shoulder(L):
    V = P.VIEW; X, Z = way.plan(V['at']); y = way.ele(V['at']); s = L.box(X - 2900, X + 300, Z - 1500, Z + 2800); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; d = np.hypot(x - X, z - Z); b = np.degrees(np.arctan2(x - X, -(z - Z))) % 360; r = way.near(x, z)[0]
    k = S(V['b0'] - V['soft'], V['b0'] + V['soft'], b) * S(V['b1'] + V['soft'], V['b1'] - V['soft'], b) * S(*V['near'], d) * S(*V['far'], d) * S(60, 170, r); line = y - V['start'] - V['fall'] * d + 9 * noise(A.shape, 26, 3) + 4 * noise(A.shape, 9, 4)      # (lumps of its own: no planed slope)
    over = np.minimum(np.maximum(0, A - line), V['deep']); keep = .06 * over; cut = gaussian_filter((over - keep) * k, 3.2); L.A[s] = A - cut; print('shoulder: at most', round(float(cut.max())), 'm down')


def zigzag(L):
    s = L.box(-2700, -1200, 100, 1800); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r, m, side, e = way.near(x, z); a, b = P.STACK
    ends = np.min([S(10, 32, np.abs(m - t)) for t in P.TIPS], 0) * S(a, a + 60, m) * S(b, b - 90, m); down = P.falls(m, side) * ends; up = (1 - P.falls(m, side)) * ends
    # the falling side: 3 m down behind the wall, then the slope as it was
    B = A - np.maximum(0, A - (e - 3.4 - .10 * np.maximum(0, r - 6))) * down * S(26, 15, r); B = np.maximum(B, e - 4.6 - .72 * np.maximum(0, r - 6)) * down * S(40, 25, r) + B * (1 - down * S(40, 25, r))
    # the hill side holds the road up: never lower than it
    B = B + np.maximum(0, e + .25 + .10 * np.maximum(0, r - 6) - B) * up * S(17, 10, r); L.A[s] = B


def cuts(L):
    """behind each cutting the hill rises steeply to the rock's rim and runs back from there"""
    for a, b, sd, high in P.CUTS:
        q = np.array([way.plan(m) for m in range(a - 30, b + 31, 5)]); s = L.box(q[:, 0].min() - 60, q[:, 0].max() + 60, q[:, 1].min() - 60, q[:, 1].max() + 60); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r, m, side, e = way.near(x, z); g = 1 if sd == 'right' else -1
        k = (side == g) * S(a - 6, a + 34, m) * S(b + 6, b - 34, m); rim = e + .1 + high * .86 * S(8.6, 15, r) + .12 * np.maximum(0, r - 15); w = S(19, 12.5, r); L.A[s] = A + ((rim * w + np.maximum(A, rim) * (1 - w)) - A) * k * S(34, 22, r)      # (and nothing before the rock's foot)


def benches(L):
    for m0, half, sd, deep in P.LOOKOUTS:
        X, Z = way.plan(m0); s = L.box(X - 130, X + 130, Z - 130, Z + 130); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r, m, side, e = way.near(x, z); g = 1 if sd == 'right' else -1; k = (side == g) * S(half + 24, half, np.abs(m - m0)); lev = e - .35 - .012 * r + (.33 + .012 * r) * S(half - 11, half - 3, np.abs(m - m0)) * S(5 + deep + 6, 5 + deep, r)      # (at both ends the ground comes up to the gravel)
        d = np.maximum(0, r - 5 - deep); B = np.maximum(A, lev - .62 * d - 1.2 * S(0, 7, d)); B = np.minimum(B, lev + 60 * S(0, 8, d)); L.A[s] = A + (B - A) * k * S(70, 45, r)
    for _, m0, sd, off, long_, deep in P.FARM:
        g = 1 if sd == 'right' else -1; cx, cz = way.plan(m0, g * off); i = way.idx(m0); fx, fz = way.FX[i], way.FZ[i]; s = L.box(cx - 90, cx + 90, cz - 90, cz + 90); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; u, v = (x - cx) * fx + (z - cz) * fz, -(x - cx) * fz + (z - cz) * fx
        d = np.hypot(np.maximum(0, np.abs(u) - long_), np.maximum(0, np.abs(v) - deep)); y = .6 * float(L.at(cx, cz)) + .4 * way.ele(m0); L.A[s] = A + (y - A) * S(26, 2, d) * S(7, 12, way.near(x, z)[0])


def river(L):
    """the Arrow's floor at the bridge: a wide level of shingle, the stream sunk in it, banks one can see down from the road"""
    q = np.array([way.plan(m, v) for m, v in P.ARROW]); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, d_[-1], 4.); X, Z = np.interp(t, d_, q[:, 0]), np.interp(t, d_, q[:, 1]); s = L.box(X.min() - 130, X.max() + 130, Z.min() - 130, Z.max() + 130); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; dd = np.hypot(x[..., None] - X, z[..., None] - Z); d = dd.min(-1); u = t[dd.argmin(-1)]
    k = S(0, 45, u) * S(t[-1], t[-1] - 45, u); w = P.SHINGLE + 5 * np.sin(u / 23.); floor = P.ARROW_Y + .55 - 1.3 * S(9.5, 4.5, d) + .02 * d - .004 * u; bank = floor + .40 * np.maximum(0, d - w); B = np.where(d < w, floor, np.minimum(A, bank)); r = way.near(x, z)[0]; L.A[s] = A + (B - A) * k * S(125, 85, d) * np.where(d < w + 2, 1, S(5.5, 9, r))


def banks(L):
    s = L.box(way.X.min() - 300, way.X.max() + 300, way.Z.min() - 300, way.Z.max() + 300); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r, m, side, e = way.near(x, z); B = A.copy(); cut = np.zeros_like(A)
    for a, b, sd, _ in P.CUTS: cut = np.maximum(cut, (side == (1 if sd == 'right' else -1)) * S(a - 10, a + 20, m) * S(b + 10, b - 20, m))
    # the hill beside the road rises no steeper than grass can hold, but for the cuttings
    dry = np.where((m > 4640) & (m < 4790), 0, 1); line = e + .2 + .56 * np.maximum(0, r - 6.5) + .006 * np.maximum(0, r - 34) ** 2; B = B - np.maximum(0, B - line) * S(75, 48, r) * (1 - cut)
    # the falling side of the last climb goes down at once, so that one looks out over it
    open_ = np.maximum(S(12700, 12850, m) * S(13180, 13120, m), S(13290, 13400, m) * S(15260, 15120, m)) * (side > 0); B = B - np.maximum(0, B - (e - .5 - .30 * np.maximum(0, r - 6.5))) * open_ * S(80, 45, r)
    B = np.where(r < 110, gaussian_filter(B, .7) * S(9, 18, r) * S(110, 70, r) + B * (1 - S(9, 18, r) * S(110, 70, r)), B); B = np.where((r < 9) & (B > e - .3) & (cut < .3), np.minimum(B, e - .1), B); B = np.where((r < 6.2) & (dry > 0), e - .35, B)
    # behind a wall of the Zig Zag the land falls in one even plane from under the road: a step there came out as teeth, one for every cell
    ends = np.min([S(10, 32, np.abs(m - t)) for t in P.TIPS], 0) * S(P.STACK[0], P.STACK[0] + 40, m) * S(P.STACK[1], P.STACK[1] - 60, m) * S(30, 60, np.abs(m - 8018)); k = P.falls(m, side) * ends * S(16, 9, r); B = B + (e - .3 - 1.02 * np.maximum(0, r - 2.2) + .02 * np.maximum(0, r - 7) ** 2 - B) * k; up = (1 - P.falls(m, side)) * ends * (r < 6.2) * (cut < .3); B = B + (e - .12 - B) * up; L.A[s] = np.where(dry > 0, B, A)


def lake(L, H):
    """the water of the basin: its bed, low shores, and its place in the lakes' own picture"""
    V = P.LAKE; X, Z = way.plan(V['at']); a = math.radians(V['bearing']); fx, fz = math.sin(a), -math.cos(a); cx, cz = X + fx * V['d'], Z + fz * V['d']
    def inside(x, z):      # over 0: water; one arm to the south, a headland on either side
        u, v = ((x - cx) * fx + (z - cz) * fz) / V['long'], (-(x - cx) * fz + (z - cz) * fx) / V['wide']; w = 1 + .22 * np.sin(u * 5.1 + .8) * np.sin(v * 1.3 + 2) + .13 * np.sin(u * 11. + v * 2.) + .06 * np.sin(u * 23. - v * 3.); return w - np.sqrt(u * u + (v + .35 * np.sin(u * 2.4)) ** 2)
    s = L.box(cx - 3400, cx + 3400, cz - 3400, cz + 3400); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; q = inside(x, z) * V['wide']; B = np.where(q > 0, np.minimum(A, V['level'] - 1.5 - 9 * S(0, 130, q)), np.maximum(np.minimum(A, V['level'] + 1.2 + .035 * -q + .0002 * q * q), V['level'] + 1.0 + .01 * np.minimum(-q, 200))); L.A[s] = np.where(q > -1500, B, A)
    K = H['lakes']; r = K['rle']; v = np.repeat(r[0::2], r[1::2]).reshape(K['ny'], K['nx']); lat, lon = np.meshgrid(H['north'] - np.arange(K['ny']) / (K['ny'] - 1) * (H['north'] - H['south']), H['west'] + np.arange(K['nx']) / (K['nx'] - 1) * (H['east'] - H['west']), indexing='ij'); wet = inside((lon - way.LO) * way.KX, -(lat - way.LA) * way.K) > 0
    v[v == V['id']] = 0; v[wet] = V['id']; f = v.ravel(); cut = np.r_[0, np.flatnonzero(np.diff(f)) + 1, len(f)]; K['rle'] = [int(t) for p, e in zip(cut[:-1], cut[1:]) for t in (f[p], e - p)]; left = set(np.unique(v).tolist()); K['list'] = [t for t in K['list'] if t['id'] in left]; me = next(t for t in K['list'] if t['id'] == V['id']); c = way.latlon(cx, cz); me.update(areaHa=round(float(wet.sum()) * K['cellM'] ** 2 / 1e4, 1), lat=round(c[0], 5), lon=round(c[1], 5)); print('lake', me)


def rounded(L):
    """ice went over this country: the combed ribs on its lower slopes (tools/relief.py) worn down"""
    s = L.box(way.X.min() - 2600, way.X.max() + 1200, way.Z.min() - 2200, way.Z.max() + 2200); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; n = 4; near = way.near(x[::n, ::n], z[::n, ::n])[0]; r = np.kron(near, np.ones((n, n)))[:A.shape[0], :A.shape[1]]; r = gaussian_filter(r, 3)
    L.A[s] = A + (gaussian_filter(A, 3.4) - A) * .85 * S(60, 150, r) * S(1150, 950, A)


def shape(L):
    A0 = L.A.copy(); rounded(L); shoulder(L); zigzag(L); cuts(L); river(L); banks(L); benches(L); return A0


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: start from the untouched grid (tools/crownrange/build.sh)'
    L = Land(G); A0 = shape(L); lake(L, G.H); D = np.round(L.A - A0, 2); H = G.H; ny, nx = D.shape
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); print('raised', D.max().round(), 'lowered', D.min().round()); G.save(NOTE)
