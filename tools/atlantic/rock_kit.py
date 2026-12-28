#!/usr/bin/env python3
"""The coast's rock, sculpted: old grey gneiss. The cliffs along the new shore (edge.py), broken into blocks with a cut foot; the worn slabs that go down into the water round every skerry, black where the swell reaches, orange with lichen above it; sea stacks and one arch. Three levels each.
Plan: x east, z south; every rock's zero is the sea.      python3 tools/atlantic/rock_kit.py      → models/atlantic/rock.bin.gz (after coast.py; the scene's sculptedRock)"""
import math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from atlantic import edge
from atlantic.way import Way
import apostles.rock_kit as A
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'models/atlantic/rock.bin.gz'); GRID = os.path.join(ROOT, 'routes/scenes/atlantic-terrain.grid.bin.gz'); W = Way(); rgb, ST, mix = A.rgb, A.ST, A.mix
GREY, PALE, ROSE, DARK, RUST, WET, WEED, LICHEN, TURF, TURF2 = map(rgb, ('#7d7e7c', '#a3a19a', '#8f8178', '#4d5052', '#7a6552', '#25282a', '#3b3a26', '#b57f35', '#68703a', '#7d7a44'))
# sea stacks: (metre, metres right, height, radius), and the arch: (metre, metres right, half its length, height, turned)
STACKS = [(3310, -152, 27, 13), (4300, -118, 30, 13), (4370, -205, 21, 10), (5120, -128, 33, 14), (5210, -190, 22, 11), (8880, -124, 34, 14), (8950, -196, 25, 12), (9560, -250, 30, 15), (11420, -122, 31, 13), (11500, -184, 20, 10), (12330, -205, 26, 13), (13930, -132, 37, 15), (14010, -196, 26, 12), (14060, -262, 19, 11), (15010, -122, 28, 12), (15080, -178, 18, 10)]
ARCHES = [(13170, -150, 34, 30, 68)]
A.W = W; A.TURF, A.TURF2 = TURF, TURF2


class Land:
    def __init__(s):
        G = Grid(GRID); H, F = G.H, G.H['fine']; st, n = H['coarse']['step'], F['block']; s.H, s.F = H, F; J, I = np.mgrid[0:F['ny'], 0:F['nx']]; s.A = map_coordinates(G.coarse, [J / st, I / st], order=1, mode='nearest').astype(np.float32); s.fine = np.zeros(s.A.shape, bool)
        for k, q in enumerate(F['blocks']): j, i = q // F['bnx'] * n, q % F['bnx'] * n; a = s.A[j:j + n + 1, i:i + n + 1]; a[:] = G.fine[k][:a.shape[0], :a.shape[1]]; s.fine[j:j + n + 1, i:i + n + 1] = True
    def cell(s, x, z): la, lo = W.la0 - np.asarray(z, float) / 111319.49, W.lo0 + np.asarray(x, float) / W.kx; return (s.H['north'] - la) / (s.H['north'] - s.H['south']) * (s.F['ny'] - 1), (lo - s.H['west']) / (s.H['east'] - s.H['west']) * (s.F['nx'] - 1)
    def plan(s, j, i): return W.plan(s.H['north'] - j / (s.F['ny'] - 1) * (s.H['north'] - s.H['south']), s.H['west'] + i / (s.F['nx'] - 1) * (s.H['east'] - s.H['west']))
    def at(s, x, z): j, i = s.cell(x, z); q = map_coordinates(s.A, [np.ravel(j), np.ravel(i)], order=1, mode='nearest'); return q.reshape(np.shape(j)) if np.ndim(j) else float(q[0])


# the same tables the stacks and the arch are cut by: rough level sheets, none of them soft
R0 = np.random.default_rng(12); T = [-6.]
while T[-1] < 90: T.append(T[-1] + R0.uniform(2.6, 7.5))
T = np.array(T); HARD = R0.uniform(-.7, 1., len(T)); TONE = np.array([mix(GREY, (PALE, ROSE, DARK)[i % 3], R0.uniform(.1, .6)) for i in range(len(T))])
def beds(y): i = np.clip(np.searchsorted(T, y), 1, len(T) - 1); u = (y - T[i - 1]) / (T[i] - T[i - 1]); return HARD[i - 1] + (HARD[i] - HARD[i - 1]) * ST(0, .18, u), TONE[i]
def paint(col, y, top, u, g, side=None):
    n1, n2, n3 = noise(u, y * 2.2, 22, 71), noise(u, y * .10, 7, 72), noise(u, y * .5, 70, 73); c = col * (1 + .15 * n1 + .10 * n3)[..., None]; c = mix(c, DARK, ST(.10, .55, n2) * .55 * ST(3, 9, y)); c = mix(c, RUST, ST(.35, .8, n3) * .4); c = c * (1 - .42 * np.clip(g, 0, 1))[..., None]
    c = mix(c, LICHEN, ST(4.6, 6.2, y) * ST(9.5, 7, y) * ST(.0, .6, n1) * .45); return mix(c, WET, ST(5.4 + 1.6 * n1, 1.6, y) * .9)
A.beds, A.paint = beds, paint


def blocks(U, Y, seed):
    """how far each block of the face stands out, and the joints between them (0–1)"""
    tilt = U + .16 * Y + 2.4 * noise(U * .5, Y, 30, seed + 7); b = (Y + 2.6 * noise(U, 0 * Y, 44, seed + 9) + .07 * U) / 5.4; k = np.floor(b); fb = b - k; w = 9 + 2.6 * noise(0 * U + 3, k * 91., 20, seed + 13); q = tilt / w + .5 * noise(0 * U + 9, k * 57., 20, seed + 14); j = np.floor(q); fr = q - j
    one = noise(j * 41.3 + k * 17.7, k * 29.1 - j * 7.9, 9, seed + 8); joint = np.maximum(ST(.15, 0, np.minimum(fr, 1 - fr)), ST(.16, 0, fb)); return one, joint, fb


def walls(F, L_, STEP=3.8, ROWS=20, PIECE=240.):
    L = edge.line(W); on = L['cliff'] > .45; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); tot = 0; near = lambda x, z: W.tree.query(np.c_[x, z])[0]; h = L_.at
    for a, b in zip(e[::2], e[1::2]):
        if L['u'][b - 1] - L['u'][a] < 50: continue
        n = max(1, round((L['u'][b - 1] - L['u'][a]) / PIECE)); cut = np.linspace(L['u'][a], L['u'][b - 1], n + 1); u = np.concatenate([np.linspace(p, q, int(round((q - p) / STEP)) + 1)[:-1] for p, q in zip(cut[:-1], cut[1:])] + [cut[-1:]]); at = lambda k: np.interp(u, L['u'], L[k]); x, z, nx, nz = at('x'), at('z'), at('nx'), at('nz'); q = np.hypot(nx, nz); nx, nz = nx / q, nz / q
        top = gaussian_filter1d(np.maximum(h(x - nx * 12, z - nz * 12), 2.5), 1.6) + .12; back = np.clip(near(x, z) - 6.5, 6, 15.); hb = h(x - nx * back, z - nz * back); endk = ST(0, 26, np.minimum(u - u[0], u[-1] - u)); k = np.linspace(0, 1, ROWS); UU = np.repeat(u[:, None], ROWS, 1); up = top + (1.1 * noise(u, 0 * u, 26, 3) + .9 * noise(u, 0 * u, 9, 4)) * ST(6, 14, top) * endk
        Y = -3. + (up[:, None] + 3.) * k[None, :]; one, joint, fb = blocks(UU, Y, 200); H_ = np.maximum(top, 6)[:, None]; size = ST(5, 20, H_); big = 4.6 * noise(UU, Y * .2, 52, 11) + 2.2 * noise(UU, Y * .5, 19, 12); gully = np.clip(1 - np.abs(noise(UU, Y * .10, 34, 14)) / .15, 0, 1) ** 1.4 * ST(.05, .5, k)[None, :]
        cave = np.exp(-((Y - 2.4) / 2.6) ** 2) * (1.0 + 4.5 * ST(.2, .6, noise(UU, Y * 0, 26, 15))); batter = (1 - k[None, :]) ** 1.3 * (2.0 + .22 * H_); fallen = 6 * ST(.30, .65, noise(UU, Y * 0, 41, 16)) * ST(.32, .04, Y / H_); out = 2.8 + big * (.35 + .65 * size) + (2.6 * one - .8 * joint + .8 * (.5 - fb)) * (.35 + .65 * size) + batter * size - gully * 4.6 * size - cave * size + fallen * size + .35 * noise(UU, Y, 3, 19)
        out = out * endk[:, None] - 5 * (1 - endk[:, None]); out[:, -1] -= 1.4; out[:, -2] -= .4; room = near(x, z)[:, None] - 9; out = np.maximum(out, -np.maximum(room, 0) * .4); base = mix(mix(np.repeat(np.repeat(GREY[None, None], len(u), 0), ROWS, 1), PALE, np.clip(.35 + .8 * one + .4 * noise(UU, Y * .4, 30, 21), 0, 1)), ROSE, ST(.1, .6, noise(UU, Y * .3, 46, 22)) * .5) * (1 + .14 * one)[..., None]
        C = paint(base, Y, top[:, None], UU, .55 * joint + gully * size); tr = mix(np.repeat(TURF[None], len(u), 0), TURF2, np.clip(.5 + noise(u, u * 0, 14, 17), 0, 1)); C[:, -1] = mix(C[:, -1], tr, np.full(len(u), .6)); rim = [(1.6, up + .2), (back * .3, top * .8 + hb * .2 + .2), (back * .6, top * .45 + hb * .55 + .12), (back, hb - 1.1)]; X, Z = x[:, None] + nx[:, None] * out, z[:, None] + nz[:, None] * out
        ins = np.minimum(out[:, -1], 0); PX, PY, PZ, PC = [X], [Y], [Z], [C]
        for ri, (d, y) in enumerate(rim): PX.append((x + nx * (ins - d))[:, None]); PZ.append((z + nz * (ins - d))[:, None]); PY.append(np.broadcast_to(y, u.shape)[:, None]); PC.append(mix(tr, PALE * .92, np.clip(noise(u, u * 0 + ri * 40, 17, 18) * 1.9 - .15, 0, .85))[:, None])      # (bare rock comes through the turf at the rim)
        PX, PY, PZ, PC = (np.concatenate(q, 1) for q in (PX, PY, PZ, PC)); tot += len(u) * PX.shape[1]
        for j in range(n):
            i0, i1 = np.searchsorted(u, cut[j] - .01), np.searchsorted(u, cut[j + 1] - .01) + 1; s = slice(i0, i1); mid = (i0 + i1) // 2; ox, oz = float(x[mid]), float(z[mid]); r = F.rock(f'cliff{len(F.rocks)}_vrachos', ox, oz); P = np.stack([PX[s] - ox, PY[s], PZ[s] - oz], -1)[::-1]; F.level(r, P.reshape(-1, 3), PC[s][::-1].reshape(-1, 3), grid=P.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [4, 4]}]
    print('walls', tot, 'corners')


# how far out from the waterline, and how high, the worn slabs lie: they come out of the turf and go down under the swell
OFF = np.array([-11.5, -9, -6.6, -4.4, -2.4, -.4, 1.8, 4.2, 7.5]); RISE = np.array([0, 2.75, 2.7, 2.3, 1.75, 1.15, .45, -.4, -1.8])


def slabs(F, L_, STEP=4.2, PIECE=210.):
    """round every low shore the ride passes: the ground's own waterline, laid with rock"""
    from skimage.measure import find_contours
    E = edge.line(W); from scipy.spatial import cKDTree; T_ = cKDTree(np.c_[E['x'], E['z']]); mask = L_.fine; tot = 0; ku = 0.
    for c in find_contours(np.where(mask, L_.A, np.nan), .45):
        x, z = L_.plan(c[:, 0], c[:, 1]); q = np.c_[x, z]; closed = np.hypot(*(q[0] - q[-1])) < 1; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        if d[-1] < 70: continue
        r, m, sd, road = W.near(x, z); t, i = T_.query(q); mine = (r < 150) & ((m > 16800) | (sd < 0) & (t < 60) & (E['slab'][i] > .4)) | (r < 120) & (m > 12600) & (sd > 0); mine |= np.hypot(x - W.xz(W.END)[0], z - W.xz(W.END)[1]) < 330
        n = max(8, int(d[-1] / STEP)); u = np.linspace(0, d[-1], n + 1); g = lambda v, s=2.: gaussian_filter1d(np.interp(u, d, v), s, mode='wrap' if closed else 'nearest'); X, Z = g(x), g(z)
        if closed: X[-1], Z[-1] = X[0], Z[0]
        tx, tz = np.gradient(gaussian_filter1d(X, 1.5, mode='wrap' if closed else 'nearest')), np.gradient(gaussian_filter1d(Z, 1.5, mode='wrap' if closed else 'nearest')); l = np.hypot(tx, tz) + 1e-9; nx, nz = tz / l, -tx / l
        if np.median(L_.at(X + nx * 9, Z + nz * 9) - L_.at(X - nx * 9, Z - nz * 9)) > 0: X, Z, nx, nz = X[::-1], Z[::-1], nx[::-1], nz[::-1]; nx, nz = -nx, -nz; flip = True
        else: flip = False
        keep = np.interp(u, d, mine * 1.) > .5; keep = keep[::-1] if flip else keep; e = np.flatnonzero(np.diff(np.r_[0, keep.astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]):
            if (b - a) * STEP < 40: continue
            v = u[a:b] + ku; x_, z_, ax, az = X[a:b], Z[a:b], nx[a:b], nz[a:b]; endk = np.ones(b - a) if closed and b - a >= n else ST(0, 14, np.minimum(v - v[0], v[-1] - v)); m_ = len(OFF); UU = np.repeat(v[:, None], m_, 1); OO = np.repeat(OFF[None], b - a, 0); jag = (2.6 * noise(v, 0 * v, 17, 31) + 1.8 * noise(v, 0 * v, 7, 32))[:, None]; far = ST(-7, 2, OO)
            P = OO + jag * far; near = W.tree.query(np.c_[x_, z_])[0][:, None]; P = np.maximum(P, -(near - 7.6)); PX, PZ = x_[:, None] + ax[:, None] * P, z_[:, None] + az[:, None] * P; gr = L_.at(PX, PZ); lie = (OO * .8 + UU * .45) / 6.5; one = noise(np.floor(lie) * 37., np.floor(UU / 11 + .3 * np.floor(lie)) * 23., 9, 33); fr = lie - np.floor(lie)
            Y = RISE[None] + (.75 * one + .5 * noise(UU, OO, 13, 34) + .45 * (.5 - fr) + .25 * noise(UU, OO, 4.5, 35)) * ST(-10, -5, OO) * ST(9, 3, OO) + .15; Y = np.where(OO < 1, np.maximum(Y, gr + .16), Y); Y[:, 0] = gr[:, 0] - .5; Y[:, 1] = np.minimum(Y[:, 1], gr[:, 1] + .45); Y = Y * endk[:, None] + (gr - .8) * (1 - endk[:, None])
            n1, n2 = noise(UU, OO, 8, 36), noise(UU, OO, 26, 37); C = mix(mix(np.broadcast_to(GREY, Y.shape + (3,)), PALE, np.clip(.45 + .7 * n2 + .5 * one, 0, 1)), ROSE, ST(.2, .7, n1) * .4) * (1 + .12 * one - .16 * ST(.16, 0, fr))[..., None]; C = mix(C, LICHEN, ST(1.55, 1.95, Y) * ST(2.75, 2.3, Y) * ST(-.15, .5, n1) * .6); C = mix(C, WET, ST(1.75 + .4 * n1, 1.1, Y) * .88); C = mix(C, WEED, ST(.75, .2, Y) * .7); C[:, 0] = TURF; C[:, 1] = mix(C[:, 1], TURF, np.full(b - a, .5))
            pieces = max(1, round((b - a) * STEP / PIECE)); tot += (b - a) * m_
            for j in range(pieces):
                i0, i1 = round(j * (b - a - 1) / pieces), round((j + 1) * (b - a - 1) / pieces) + 1; s = slice(i0, i1); mid = (i0 + i1) // 2; ox, oz = float(x_[mid]), float(z_[mid]); r_ = F.rock(f'slab{len(F.rocks)}_vrachos', ox, oz, reach=2600); Q = np.stack([PX[s] - ox, Y[s], PZ[s] - oz], -1); cc = C[s]; f = np.cross(Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1])[..., 1].sum()
                if f < 0: Q, cc = Q[::-1], cc[::-1]
                F.level(r_, Q.reshape(-1, 3), cc.reshape(-1, 3), grid=Q.shape[:2]); r_['levels'] += [{'thin': [2, 1]}, {'thin': [4, 2]}]
        ku += d[-1] + 50
    print('slabs', tot, 'corners')


def stacks(F):
    for i, (m, right, H, R) in enumerate(STACKS):
        x, z = W.xz(m, right); v, c = A.stack(700 + i, H, R, n=40, m=30); n, k = v.shape[:2]; r = F.rock(f'stack{i}_vrachos', x, z, reach=5000); F.level(r, v.reshape(-1, 3), c.reshape(-1, 3), I=A.around(n, k, 1, 1)); F.faces(r, A.around(n, k, 2, 2)); F.faces(r, A.around(n, k, 4, 4))
    for i, q in enumerate(ARCHES): A.arch(F, i, *q, cells=(2.2, 3.4, 6.)); F.rocks[-1]['name'] = f'arch{i}_vrachos'


if __name__ == '__main__': F = A.File(); L_ = Land(); walls(F, L_); slabs(F, L_); stacks(F); F.save(OUT)
