#!/usr/bin/env python3
"""The coast's rock, sculpted: old grey gneiss. The cliffs along the new shore (edge.py), broken into blocks with a cut foot; the worn slabs that go down into the water round every skerry, black where the swell reaches, orange with lichen above it; steep bare holms before the coves. Three levels each.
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
A.W = W


class Land:
    def __init__(s):
        G = Grid(GRID); H, F = G.H, G.H['fine']; st, n = H['coarse']['step'], F['block']; s.H, s.F = H, F; J, I = np.mgrid[0:F['ny'], 0:F['nx']]; s.A = map_coordinates(G.coarse, [J / st, I / st], order=1, mode='nearest').astype(np.float32); s.fine = np.zeros(s.A.shape, bool)
        for k, q in enumerate(F['blocks']): j, i = q // F['bnx'] * n, q % F['bnx'] * n; a = s.A[j:j + n + 1, i:i + n + 1]; a[:] = G.fine[k][:a.shape[0], :a.shape[1]]; s.fine[j:j + n + 1, i:i + n + 1] = True
    def cell(s, x, z): la, lo = W.la0 - np.asarray(z, float) / 111319.49, W.lo0 + np.asarray(x, float) / W.kx; return (s.H['north'] - la) / (s.H['north'] - s.H['south']) * (s.F['ny'] - 1), (lo - s.H['west']) / (s.H['east'] - s.H['west']) * (s.F['nx'] - 1)
    def plan(s, j, i): return W.plan(s.H['north'] - j / (s.F['ny'] - 1) * (s.H['north'] - s.H['south']), s.H['west'] + i / (s.F['nx'] - 1) * (s.H['east'] - s.H['west']))
    def at(s, x, z): j, i = s.cell(x, z); q = map_coordinates(s.A, [np.ravel(j), np.ravel(i)], order=1, mode='nearest'); return q.reshape(np.shape(j)) if np.ndim(j) else float(q[0])


def paint(col, y, top, u, g):
    n1, n2, n3 = noise(u, y * 2.2, 22, 71), noise(u, y * .10, 7, 72), noise(u, y * .5, 70, 73); c = col * (1 + .15 * n1 + .10 * n3)[..., None]; c = mix(c, DARK, ST(.10, .55, n2) * .55 * ST(3, 9, y)); c = mix(c, RUST, ST(.35, .8, n3) * .4); c = c * (1 - .42 * np.clip(g, 0, 1))[..., None]
    c = mix(c, LICHEN, ST(4.6, 6.2, y) * ST(9.5, 7, y) * ST(.0, .6, n1) * .45); return mix(c, WET, ST(5.4 + 1.6 * n1, 1.6, y) * .9)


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
        C = paint(base, Y, top[:, None], UU, .55 * joint + gully * size); tr = mix(np.repeat(TURF[None], len(u), 0), TURF2, np.clip(.5 + noise(u, u * 0, 14, 17), 0, 1)); step_ = lambda k: .55 * noise(np.floor(u / 7.) * 31., u * 0 + k * 57., 9, 24) * endk; rim = [(1.6, up + .2), (back * .3, top * .8 + hb * .2 + .3 + step_(0)), (back * .6, top * .45 + hb * .55 + .2 + step_(1)), (back, hb - 1.1)]; X, Z = x[:, None] + nx[:, None] * out, z[:, None] + nz[:, None] * out
        sink = 2.2 * (1 - ST(0, 16, np.minimum(u - u[0], u[-1] - u))); rim = [(d, y - sink) for d, y in rim]; Y = Y - sink[:, None] * k[None, :]      # (each end goes down into the turf, not off in a square corner)
        ins = np.minimum(out[:, -1], 0); PX, PY, PZ, PC = [X], [Y], [Z], [C]
        for ri, (d, y) in enumerate(rim): PX.append((x + nx * (ins - d))[:, None]); PZ.append((z + nz * (ins - d))[:, None]); PY.append(np.broadcast_to(y, u.shape)[:, None]); PC.append(mix(mix(mix(np.repeat(GREY[None], len(u), 0), PALE, np.clip(.5 + .8 * noise(np.floor(u / 7.) * 31., u * 0 + ri * 17., 9, 23), 0, 1)), ROSE, ST(.1, .6, noise(u, u * 0 + ri * 40, 17, 18)) * .4), tr, np.full(len(u), (.0, .06, .22, .8)[ri]))[:, None])      # (the lip is bare rock: the salt keeps the turf back)
        PX, PY, PZ, PC = (np.concatenate(q, 1) for q in (PX, PY, PZ, PC)); tot += len(u) * PX.shape[1]
        for j in range(n):
            i0, i1 = np.searchsorted(u, cut[j] - .01), np.searchsorted(u, cut[j + 1] - .01) + 1; s = slice(i0, i1); mid = (i0 + i1) // 2; ox, oz = float(x[mid]), float(z[mid]); r = F.rock(f'cliff{len(F.rocks)}_wornslab', ox, oz); P = np.stack([PX[s] - ox, PY[s], PZ[s] - oz], -1)[::-1]; F.level(r, P.reshape(-1, 3), PC[s][::-1].reshape(-1, 3), grid=P.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [4, 4]}]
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
        r, m, sd, road = W.near(x, z); t, i = T_.query(q); mine = (r < 280) & (m < 16500) & (sd < 0) & (t > 30) | (r < 150) & ((m > 16800) | (sd < 0) & (t < 60) & (E['slab'][i] > .4)) | (r < 120) & (m > 12600) & (sd > 0); mine |= np.hypot(x - W.xz(W.END)[0], z - W.xz(W.END)[1]) < 330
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
                i0, i1 = round(j * (b - a - 1) / pieces), round((j + 1) * (b - a - 1) / pieces) + 1; s = slice(i0, i1); mid = (i0 + i1) // 2; ox, oz = float(x_[mid]), float(z_[mid]); r_ = F.rock(f'slab{len(F.rocks)}_wornslab', ox, oz, reach=2600); Q = np.stack([PX[s] - ox, Y[s], PZ[s] - oz], -1); cc = C[s]; f = np.cross(Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1])[..., 1].sum()
                if f < 0: Q, cc = Q[::-1], cc[::-1]
                F.level(r_, Q.reshape(-1, 3), cc.reshape(-1, 3), grid=Q.shape[:2]); r_['levels'] += [{'thin': [2, 1]}, {'thin': [4, 2]}]
        ku += d[-1] + 50
    print('slabs', tot, 'corners')



# whalebacks of bare rock right beside the road: (metre, metres right of it to their near foot, length, height)
BACKS = [(3010, 10, 44, 5), (3125, -11, 34, 4), (4420, 11, 52, 6.5), (4640, -11, 40, 4.5), (5480, 11, 46, 6), (6180, -10, 40, 4.5), (8290, 11, 58, 7), (8420, -11, 40, 4.5), (8980, 10, 46, 6), (9560, -11, 38, 4), (10180, 11, 50, 7), (10930, -11, 36, 4), (11580, 11, 44, 6), (11900, -11, 44, 5), (12140, 10, 60, 8), (12420, 11, 46, 6.5), (12660, -11, 52, 5.5), (12780, 10, 42, 6), (13080, 11, 50, 7), (13420, 10, 58, 7.5), (13560, -11, 46, 5), (13800, 11, 44, 6), (14160, 10, 56, 8), (14420, -11, 48, 5), (14640, 11, 60, 8.5), (14980, 10, 44, 6), (15300, 11, 46, 6), (16560, 10, 54, 7), (16700, 11, 40, 5),
         (17240, 10, 44, 5), (17880, 10, 50, 6), (18180, 10, 40, 4.5), (20120, -10, 50, 6), (20540, -10, 44, 5), (20790, -10, 56, 7), (21120, -11, 46, 5.5), (21520, -10, 50, 6), (21860, -11, 56, 7), (22260, -11, 50, 6), (22640, 11, 46, 4.5)]


RIMS = [(2860, 60, 8), (3720, 60, 7), (4060, 56, 8), (5060, 64, 9), (5830, 74, 10), (6260, 52, 8), (11160, 56, 8), (12040, 60, 9), (12480, 72, 10), (13120, 66, 9), (13420, 58, 8), (13960, 74, 10), (14420, 60, 9), (14900, 56, 8)]


def rims(L_):
    """bare rock along the lip of the heads: each lies with its outer side over the edge, so the land ends in a dark face and not in a green mound"""
    out = []
    for m, LEN, H in RIMS:
        wide = 8.5 + H * 1.1; D = next((d for d in range(12, 150, 2) if float(L_.at(*W.xz(m, -d))) < 2.), 0)
        if D > 2 * wide + 6: out.append((m, -(D - 2 * wide + 5), LEN, H))
    return out


def backs(F, L_):
    for i, (m, near, LEN, H) in enumerate(BACKS + rims(L_)):
        sd = 1 if near > 0 else -1; wide = 8.5 + H * 1.1; n, k = int(LEN / 1.7), 15; a = np.linspace(-1, 1, n); a = .5 * a + .5 * np.sin(a * np.pi / 2); b = np.sin(np.linspace(-1, 1, k) * np.pi / 2); mid = abs(near) + wide; A_, B_ = np.meshgrid(a, b, indexing='ij'); rad = np.maximum(np.abs(A_), np.abs(B_)); way = np.arctan2(B_, A_); wob = 1 + rad ** 3 * (.13 * noise(np.cos(way) * 9 + i * 7, np.sin(way) * 9, 5, 50) + .05 * noise(np.cos(way) * 9 + i * 7, np.sin(way) * 9, 1.7, 51)); u, v = A_ * LEN / 2 * np.sqrt(1 - .40 * B_ * B_) * wob, B_ * wide * np.sqrt(1 - .40 * A_ * A_) * wob; edge_ = rad ** 2.4; P = np.array([[W.xz(m + p, sd * (mid + q)) for p, q in zip(pu, pv)] for pu, pv in zip(u, v)]);      # (the rows run round with the edge, so its foot is a line of its own and not a row of steps)
        X, Z = P[..., 0], P[..., 1]; X = X + 1.2 * noise(u, v, 9, 60 + i) * (1 - .5 * np.abs(A_)); g = L_.at(X, Z); lee = .82 + .28 * A_      # (the ice came one way: a smooth back, a plucked lee)
        lie = (v * .75 + u * .28) / 4.6 + .4 * noise(u, v, 21, 70 + i); fr = lie - np.floor(lie); one = noise(np.floor(lie) * 31. + i, np.floor(u / 9 + .4 * np.floor(lie)) * 17., 9, 80 + i); shape = np.where(rad > .999, 0, np.clip(1 - edge_, 0, 1)); h = H * np.sign(shape) * np.abs(shape) ** .52 * lee + (.75 * one - .55 * ST(.16, 0, fr) + .5 * noise(u, v, 11, 90 + i) + .22 * noise(u, v, 3.4, 91 + i)) * ST(0, .25, shape); Y = g + np.where(shape <= .02, -2.6, h)
        n1, n2 = noise(u, v, 8, 92), noise(u, v, 23, 93 + i); C = mix(mix(np.broadcast_to(GREY, Y.shape + (3,)), PALE, np.clip(.42 + .7 * n2 + .5 * one, 0, 1)), ROSE, ST(.15, .6, n1) * .5) * (1 + .13 * one - .30 * ST(.16, 0, fr))[..., None]; C = mix(C, DARK, ST(.1, .5, noise(u, v * .3, 7, 94)) * .45); C = mix(C, TURF2, ST(.55, .8, fr) * ST(0, .35, n1) * .75); C = mix(C, TURF, ST(.16, .02, shape))
        ox, oz = float(X[n // 2, k // 2]), float(Z[n // 2, k // 2]); r_ = F.rock(f'back{i}_wornslab', ox, oz, reach=3200); Q = np.stack([X - ox, Y, Z - oz], -1); f = np.cross(Q[1:, :-1] - Q[:-1, :-1], Q[:-1, 1:] - Q[:-1, :-1])[..., 1].sum()
        if f < 0: Q, C = Q[::-1], C[::-1]
        F.level(r_, Q.reshape(-1, 3), C.reshape(-1, 3), grid=Q.shape[:2]); r_['levels'] += [{'thin': [2, 2]}, {'thin': [4, 4]}]



def blowhole(F, L_, m=12352, right=-13.5):
    """a chimney the sea has worn up through the rock beside the road: a low collar of wet slabs round a black hole four metres wide"""
    x, z = W.xz(m, right); n, rows = 44, [0, 1.5, 2.0, 2.5, 3.2, 4.2, 5.4, 6.4, 7.4]; a = np.linspace(0, math.tau, n); A_, R_ = np.meshgrid(a, rows, indexing='ij'); q = R_ * (1 + .16 * np.sin(A_ * 2 + 1) + .10 * np.sin(A_ * 5)); X, Z = np.cos(A_) * q * 1.25, np.sin(A_) * q; g = L_.at(x + X, z + Z); g0 = float(L_.at(x, z)); rise = np.interp(R_, [0, 1.5, 2.0, 2.5, 3.2, 4.2, 5.4, 6.4, 7.4], [-5, -5, -2.2, .9, 1.7, 1.5, .8, .2, -2.]); one = noise(np.floor(A_ * 2.6) * 31., np.floor(R_ / 1.5) * 17., 9, 5); one[-1] = one[0]
    Y = np.where(R_ < 2.2, g0, g) + rise + (.45 * one + .25 * np.sin(A_ * 7)) * ST(2.2, 3, R_) * ST(7.4, 6, R_); C = mix(np.broadcast_to(GREY, Y.shape + (3,)), PALE, np.clip(.4 + .6 * one, 0, 1)); C = mix(C, WET, ST(5, 2.6, R_) * .85); C = mix(C, np.array([4., 5., 6.]), ST(2.4, 1.9, R_)); C[:, -1] = TURF; r_ = F.rock('blow_wornslab', x, z, reach=900); Q = np.stack([X, Y, Z], -1); f = np.cross(Q[1:, 3:-1] - Q[:-1, 3:-1], Q[:-1, 4:] - Q[:-1, 3:-1])[..., 1].sum()
    if f < 0: Q, C = Q[::-1], C[::-1]
    F.level(r_, Q.reshape(-1, 3), C.reshape(-1, 3), grid=Q.shape[:2]); r_['levels'] += [{'thin': [1, 1]}, {'thin': [2, 1]}]


if __name__ == '__main__': F = A.File(); L_ = Land(); walls(F, L_); slabs(F, L_); backs(F, L_); blowhole(F, L_); F.save(OUT)
