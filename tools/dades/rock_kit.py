#!/usr/bin/env python3
"""[dades treatment, 26 Dec 2026] The Dadès's great rock, sculpted: the fingers of Tamellalt (rounded pillars pressed close, deep clefts between them, soft level beds all through) and the two walls of the gorge, one unbroken face each on the road's own line.
Three levels each; packed for the scene's "sculptedRock" (js/world/toolbox/landscape/sculpted-rock.js); their skin: js/engine/weathered-rock.js ("…_vrachos").
   python3 tools/dades/rock_kit.py [fingers|walls]      → models/dades/rock.bin.gz (after ground.py)"""
import gzip, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from meteora.rock_kit import noise
from dades import plan as P, way as W
S = W.S; OUT = os.path.join(W.ROOT, 'models/dades/rock.bin.gz'); SCALE = .04
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
RED, ROSE, SAND, DEEP, STAIN = map(rgb, ('#c06a50', '#d58a6c', '#e8b492', '#8e4c3c', '#6b463e'))


class File:
    """corners and colours of every rock in one run of bytes (as tools/vik/rock_kit.py writes them)"""
    def __init__(s): s.rocks, s.b = [], bytearray()
    def put(s, a): s.b += b'\0' * (-len(s.b) % 4); o = len(s.b); s.b += a.tobytes(); return o
    def rock(s, name, x, y, z): la, lo = W.ll7(x, y); s.rocks.append({'name': name, 'at': [la, lo], 'y': round(float(z), 2), 'levels': []}); return s.rocks[-1]
    def level(s, r, V, C, grid=None, I=None):
        d = np.diff(np.round(np.asarray(V, float) / SCALE).astype(np.int64), axis=0, prepend=0); p = ((d + 32768) % 65536 - 32768).astype('<i2').T; c = (np.diff(np.clip(np.round(C), 0, 255).astype(np.int64), axis=0, prepend=0) % 256).astype(np.uint8).T; q = {'v': [s.put(p.copy()), len(V)], 'c': s.put(c.copy())}
        if grid: q['grid'] = [int(v) for v in grid]
        else: I = np.ravel(I).astype(np.int64); D = np.diff(I, prepend=0); wide = len(V) > 65000; q['i'] = [s.put(D.astype('<i4') if wide else ((D + 32768) % 65536 - 32768).astype('<i2')), len(I), 4 if wide else 2]
        r['levels'].append(q)
    def save(s, path): j = json.dumps({'scale': SCALE, 'rocks': s.rocks}, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(gzip.compress(len(j).to_bytes(4, 'little') + j + bytes(s.b), 9, mtime=0)); print(len(s.rocks), 'rocks', os.path.getsize(path) // 1024, 'KB')


# ---------------------------------------------------------------------------------------------------------------- the fingers
def pillars(n, half, deep, high, seed, r=(6.2, 9.4)):
    """a field of n rows of fingers: [(along, out, r, height, lean along, lean out, turn, longer way, phase)], tallest in the middle, lower to the front and the ends"""
    R = np.random.default_rng(seed); out = []
    for k in range(n):
        v = -deep / 2 + deep * (k + .5) / n; u = -half * (1 - .10 * abs(k - n / 2)) + R.uniform(0, 8)
        while u < half * (1 - .06 * abs(k - n / 2)):
            q = R.uniform(*r) * (1.12 if k else .92); mid = 1 - (abs(u + 12 * math.sin(k)) / half) ** 2.1 * .62; row = (.50, .78, .96, 1.0, .92)[min(k, 4)]; h = high * mid * row * R.uniform(.74, 1.07); u += q
            out.append((u, v + R.uniform(-5, 5), q, h, R.uniform(-.05, .05) - u / half * .035, R.uniform(-.05, .04), R.uniform(-.35, .35), R.uniform(1.25, 1.75), R.uniform(0, 6.3))); u += q * R.uniform(.80, 1.02)
    return out


def field(X, Y, Z, L):
    """X along the road, Y up, Z out from it; under 0: rock"""
    D = np.full(X.shape, 1e3); wob = 1.5 * noise(X + Y * .05, Z, 34, 21); fine = .8 * noise(X * 1.0 + 7, Y * .55 + Z, 11, 22) + .45 * noise(X + Z, Y, 5.5, 23)
    for u, v, r, h, a, b, t, long_, ph in L:
        k = np.clip(Y / h, 0, 1.4); x, z = X - u - a * Y - wob, Z - v - b * Y; c, s = math.cos(t), math.sin(t); p, q = x * c + z * s, (-x * s + z * c) / long_; bulge = 1 + .075 * np.sin(Y / 5.6 + ph) + .05 * np.sin(Y / 11.7 + 2 * ph)
        prof = r * (1.0 - .24 * k + .20 * S(.30, 0, k)) * bulge; dome = np.clip((k - .80) / .20, 0, None); prof = prof * np.sqrt(np.clip(1 - dome ** 2.2, 0, 1)); d = np.hypot(p, q) - prof; d = np.where(k > 1, np.maximum(d, Y - h), d)
        g = np.clip(.5 + .5 * (D - d) / (1.1 + 5.5 * S(.34, .02, k)), 0, 1); w = 1.1 + 5.5 * S(.34, .02, k); D = D * (1 - g) + d * g - w * g * (1 - g)      # (grown together at the foot, clefts to the ground above it)
    bed = (Y + 2.2 * noise(X, Z, 60, 24)) / 7.4; f = bed - np.floor(bed); return D + fine + .85 * S(.20, .0, np.abs(f - .5)) * S(4, 14, Y)


def fingers(F):
    from skimage.measure import marching_cubes
    m0, o0 = P.FINGERS; hd = math.radians(W.head(m0)); fx, fy = math.sin(hd), math.cos(hd); rx, ry = fy, -fx; cx, cy = W.pos(m0, o0); base = 1616.
    # (name, along, out, rows, half its length, its depth, its height, seed)
    GROUPS = (('doigts_vrachos', 0, 6, 5, 132, 88, 112, 5), ('doigtsa_vrachos', -196, 22, 3, 44, 50, 66, 12), ('doigtsb_vrachos', 196, 12, 4, 66, 60, 84, 19), ('doigtsc_vrachos', -128, -20, 2, 18, 24, 34, 31), ('doigtsd_vrachos', 92, -36, 2, 15, 22, 28, 44))
    for name, du, dv, rows, half, deep, high, seed in GROUPS:
        L = pillars(rows, half, deep, high, seed, (6.4, 9.6) if high > 60 else (4.4, 6.8)); x0, y0 = cx + fx * du + rx * dv, cy + fy * du + ry * dv; r = F.rock(name, x0, y0, base); top = max(q[3] for q in L) + 6
        for c in ((2.7, 4.0, 6.8) if high > 60 else (1.5, 2.6, 5.0)):
            gx, gy, gz = np.arange(-half - 26, half + 27, c), np.arange(-16, top, c), np.arange(-deep / 2 - 26, deep / 2 + 27, c); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); D = field(X, Y, Z, L); shell = D.copy()
            for q in (0, -1): D[q] = np.maximum(D[q], .5); D[:, q] = np.maximum(D[:, q], .5); D[:, :, q] = np.maximum(D[:, :, q], .5)
            V, I, N, _ = marching_cubes(D, 0., spacing=(c, c, c), gradient_direction='ascent'); V += [gx[0], gy[0], gz[0]]; u, h, v = V.T; f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); n = np.zeros_like(V); [np.add.at(n, I[:, k], f) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            s = np.sign((n * -N).sum(1).mean()); s = 1 if s == 0 else s; probe = lambda d: ndimage.map_coordinates(shell, [(u + n[:, 0] * d - gx[0]) / c, (h + n[:, 1] * d - gy[0]) / c, (v + n[:, 2] * d - gz[0]) / c], order=1, mode='nearest')
            if probe(3.).mean() < 0: n = -n
            open_ = np.clip(probe(4.) / 4, 0, 1) * .5 + np.clip(probe(9.) / 9, 0, 1) * .5; C = paint(u, h, v, n[:, 1], high) * (.40 + .60 * open_)[:, None] * (.86 + .14 * S(0, 12, h))[:, None]
            east, north = u * fx + v * rx, u * fy + v * ry; Q = np.stack([east, h, -north], -1); g = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]]); nn = np.stack([n[:, 0] * fx + n[:, 2] * rx, n[:, 1], -(n[:, 0] * fy + n[:, 2] * ry)], -1); I = I if (g * nn[I[:, 0]]).sum() > 0 else I[:, [0, 2, 1]]      # (faces out)
            keep = V[:, 1][I].max(1) > -9; F.level(r, Q, C, I=I[keep]); print(name, c, len(V), keep.sum())


def paint(u, h, v, up, high):
    n1, n2 = noise(u, v + h * .3, 44, 41), noise(u + v, h * .5, 13, 42); band = noise(0 * u + 3, h + 3 * noise(u, v, 70, 43), 9, 44); C = RED + (ROSE - RED) * np.clip(.5 + .7 * n1 + .35 * band, 0, 1)[:, None]; C = C + (SAND - C) * (np.clip(band * 1.3 - .15, 0, 1) * .55)[:, None]; C = C + (DEEP - C) * (np.clip(-band * 1.3 - .2, 0, 1) * .55)[:, None]
    st = S(.18, .5, noise(u * 1.3 + v, h * .10, 8, 45)) * S(.6, .2, np.abs(up)) * .42; C = C + (STAIN * 1.25 - C) * st[:, None]; return (C + (SAND - C) * (S(.55, .9, up) * .55)[:, None]) * (1 + .06 * n2)[:, None]


# ---------------------------------------------------------------------------------------------------------------- the gorge
def wall(F, name, table, sd, seed):
    a, z = table[0][0], table[-1][0]; step = 1.85; m = np.arange(a, z + .1, step); g = lambda q, s: ndimage.gaussian_filter1d(q, s, mode='nearest'); foot, high = g(P.side(m, table, 1), 7), g(P.side(m, table, 2), 9); i = np.arange(len(W.M)); k = np.clip(m / W.STEP, 0, len(i) - 1); f = lambda q: np.interp(k, i, q)
    rx, ry = g(f(W.RX), 9), g(f(W.RY), 9); q = np.hypot(rx, ry); rx, ry = sd * rx / q, sd * ry / q; X, Y, H = f(W.X) + rx * foot, f(W.Y) + ry * foot, f(W.H); ref = f(ndimage.gaussian_filter1d(W.H, 26, mode='nearest'))
    rows = 58; v = np.linspace(0, 1, rows) ** 1.22; U = np.repeat(m[:, None], rows, 1); V = np.repeat(v[None], len(m), 0); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); A = np.repeat(s[:, None], rows, 1)
    low = np.minimum(H, W.ground(X - rx * 1.5, Y - ry * 1.5)) - 3.2; d, half, lev = P.river(X, Y); low = np.where(d < 30, np.minimum(low, lev - 2.5), low); low = g(ndimage.minimum_filter1d(low, 7), 3); rim = np.maximum(ref, H - 4) + high * (1 + .10 * noise(s, 0 * s, 58, seed) + .05 * noise(s, 0 * s, 17, seed + 1)); land = g(np.maximum(W.ground(X + rx * 20, Y + ry * 20), W.ground(X + rx * 27, Y + ry * 27)), 5); rim = np.minimum(rim, g(land, 7) + 1.2 + 1.8 * noise(s, 0 * s, 52, seed + 40))      # (no higher than the land behind it)
    Z = low[:, None] + np.maximum(rim - low, 1)[:, None] * V; t = Z - H[:, None]      # (t: over the road)
    big = S(6, 40, high)[:, None]; bz = Z + 3.5 * noise(A, 0 * A, 130, seed + 2)
    out = 2.4 * noise(A, Z * .25, 46, seed + 3) + 1.5 * noise(A, Z * .5, 19, seed + 4) + .7 * noise(A, Z, 7.5, seed + 5) + .32 * noise(A, Z * 1.4, 3.4, seed + 6)      # (+: towards the road)
    for thick, k_, dep, sh in ((8.6, 1.35, .9, 31), (3.1, .42, .40, 47)):      # beds: each with a face of its own, a shadowed line between two
        b = bz / thick + .35 * noise(A, 0 * A, 90, seed + sh); j = np.floor(b); fr = b - j; out += k_ * noise(A * .6, j * 71., 26, seed + sh + 1) - dep * S(.13, .0, np.minimum(fr, 1 - fr))
    cr = np.zeros_like(A)      # upright clefts that lean and die away
    R = np.random.default_rng(seed + 9); at_ = 6.
    while at_ < s[-1]:
        w, dp, le, lo, hi = R.uniform(2.6, 5.6), R.uniform(1.0, 3.6), R.uniform(-.07, .07), R.choice((-.1, -.1, .15, .3)), R.choice((.75, 1.2, 1.2)); c = at_ + le * (Z - low[:, None]) + .7 * noise(Z, 0 * Z + at_, 24, seed + 10); cr = np.maximum(cr, dp * np.exp(-np.abs((A - c) / w) ** 1.5) * S(lo - .08, lo + .1, V) * S(hi + .08, hi - .12, V)); at_ += R.uniform(24, 52)
    out -= cr; belly = 2.6 * S(.10, .42, V) * S(.95, .60, V) * (.6 + .6 * noise(A, 0 * A, 80, seed + 11)) * big; hollow = -2.0 * S(7, 2, np.abs(t - 3.5)) * S(.0, .45, noise(A, 0 * A, 30, seed + 12)); out = (out + hollow) * (.35 + .65 * big) + belly - 5.5 * S(.80, 1, V) ** 2 - .035 * np.maximum(0, t)
    F_ = foot[:, None] - out; least = np.where(t < 7.5, 5.35, 5.35 - 1.7 * S(8, 26, t)); F_ = np.maximum(F_, least + .5 * noise(A, Z, 6, seed + 13) * (t > 0)); PX, PY = f(W.X)[:, None] + rx[:, None] * F_, f(W.Y)[:, None] + ry[:, None] * F_
    # the ends run back into the hill
    n1, n2, band = noise(A, Z * .4, 40, seed + 20), noise(A, Z, 9, seed + 21), noise(0 * A + 5, bz, 7.5, 44); C = RED + (ROSE - RED) * np.clip(.5 + .6 * n1 + .35 * band, 0, 1)[..., None]; C = C + (SAND - C) * (np.clip(band * 1.35 - .15, 0, 1) * .55)[..., None]; C = C + (DEEP - C) * (np.clip(-band * 1.3 - .2, 0, 1) * .5)[..., None]
    st = S(.10, .42, noise(A, Z * .06, 9, seed + 22)) * S(.12, .5, V) * .55; C = C + (STAIN - C) * st[..., None]; hol = np.clip((ndimage.gaussian_filter(F_, (3.5, 2.5)) - F_) * -.35, 0, 1); C = C * (1 - .36 * hol - .22 * np.clip(cr / 4, 0, 1))[..., None] * (1 + .07 * n2)[..., None]; C = C * (.90 + .10 * S(0, 6, t))[..., None]
    fine = noise(0 * A + 9, bz + .5 * noise(A, 0 * A, 40, seed + 50), 3.4, 51); C = C * (1 + .33 * np.clip(fine * 1.6, -1, 1) + .10 * n1)[..., None]      # (thin beds in the corners' own colours too: phones have no other skin)
    behind = {b_: g(np.minimum(W.ground(PX[:, -1] + rx * b_, PY[:, -1] + ry * b_), Z[:, -1] + .4), 6) for b_ in (4, 11, 19)}      # (smooth along the rim: the land's own squares would show as teeth)
    PIECE = 104; n = max(1, round((z - a) / PIECE))
    for j in range(n):
        i0, i1 = round(j * (len(m) - 1) / n), round((j + 1) * (len(m) - 1) / n); c = (i0 + i1) // 2; ox, oy, oz = float(X[c]), float(Y[c]), float(H[c]); r = F.rock(f'{name}{j}_vrachosbeds', ox, oy, oz); q = slice(i0, i1 + 1); Q = np.stack([PX[q] - ox, Z[q] - oz, -(PY[q] - oy)], -1); ext = [Q]; cc = [C[q]]
        ex_, ey_, ez_ = PX[q, -1], PY[q, -1], Z[q, -1]; tone = C[q][:, -3:].mean(1)      # (its top: a worn shoulder that goes down into the land behind it)
        for back, dip in ((4, .15), (11, .6), (19, 1.0)):
            bx, by = ex_ + rx[q] * back, ey_ + ry[q] * back; gr = behind[back][q] - (.3 + 3.2 * (dip == 1.0)); hz = ez_ + (gr - ez_) * dip + (1 - dip) * .7 * noise(s[q], 0 * s[q] + back, 9, seed + 30)
            ext.append(np.stack([bx - ox, hz - oz, -(by - oy)], -1)[:, None]); cc.append((tone * (1.0 - .06 * back / 15))[:, None])
        Q, c_ = np.concatenate(ext, 1), np.concatenate(cc, 1)
        if sd > 0: Q, c_ = Q[::-1], c_[::-1]      # (so that its faces look at the road)
        F.level(r, Q.reshape(-1, 3), c_.reshape(-1, 3), grid=Q.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]
    print(name, n, 'pieces, nearest to the road under 5 m:', round(float(F_[(t > 0) & (t < 5)].min()), 2))


if __name__ == '__main__':
    F = File(); what = sys.argv[1:] or ('fingers', 'walls')
    if 'fingers' in what: fingers(F)
    if 'walls' in what: wall(F, 'gorged', P.RIGHT, 1, 100); wall(F, 'gorgeg', P.LEFT, -1, 300)
    F.save(OUT)
