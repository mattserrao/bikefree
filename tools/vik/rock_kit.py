#!/usr/bin/env python3
"""Vík's great rock, sculpted: the old sea cliffs in terraces with moss on every ledge, the bay of Skógafoss among them; Dyrhólaey's arch; the sea stacks of Reynisdrangar. Three levels each.
Local axes: x east, y up, z south, metres; a cliff piece counts from the middle of its own stretch.      python3 tools/vik/rock_kit.py      → models/vik/rock.bin.gz (after land.py; the scene's sculptedRock)"""
import gzip, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from vik import land, plan
from vik.squeeze import ll, ROOT
S = land.S; OUT = os.path.join(ROOT, 'models/vik/rock.bin.gz'); SCALE = .02
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
DARK, MID, WARM, MOSS, MOSS2, WET = map(rgb, ('#151512', '#33312b', '#453d30', '#3c4f1e', '#5d7030', '#0c0d0c'))


def heights():
    """the baked ground as f(x, y): the fine blocks where there are any"""
    G = Grid(os.path.join(ROOT, 'routes/scenes/vik-terrain.grid.bin.gz')); H, F = G.H, G.H['fine']; B = {b: k for k, b in enumerate(F['blocks'])}; st = H['coarse']['step']
    def f(x, y):
        la, lo = ll(x, y); j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); out = ndimage.map_coordinates(G.coarse, [j / st, i / st], order=1, mode='nearest'); a, b = (j // F['block']).astype(int), (i // F['block']).astype(int); k = a * F['bnx'] + b
        for q in np.unique(k):
            if q in B: m = k == q; out[m] = ndimage.map_coordinates(G.fine[B[q]], [(j - a * F['block'])[m], (i - b * F['block'])[m]], order=1)
        return out
    return f


class File:
    """corners and colours of every rock in one run of bytes (js/world/toolbox/landscape/sculpted-rock.js reads it)"""
    def __init__(s): s.rocks, s.b = [], bytearray()
    def put(s, a): s.b += b'\0' * (-len(s.b) % 4); o = len(s.b); s.b += a.tobytes(); return o
    def rock(s, name, x, y, z): la, lo = ll(x, y); s.rocks.append({'name': name, 'at': [round(float(la), 6), round(float(lo), 6)], 'y': round(float(z), 2), 'levels': []}); return s.rocks[-1]
    def level(s, r, V, C, grid=None, I=None):
        d = np.diff(np.round(np.asarray(V, float) / SCALE).astype(np.int64), axis=0, prepend=0); P = ((d + 32768) % 65536 - 32768).astype('<i2').T; c = (np.diff(np.clip(np.round(C), 0, 255).astype(np.int64), axis=0, prepend=0) % 256).astype(np.uint8).T; q = {'v': [s.put(P.copy()), len(V)], 'c': s.put(c.copy())}
        if grid: q['grid'] = [int(v) for v in grid]
        else: I = np.ravel(I).astype(np.int64); D = np.diff(I, prepend=0); wide = len(V) > 65000; q['i'] = [s.put(D.astype('<i4') if wide else ((D + 32768) % 65536 - 32768).astype('<i2')), len(I), 4 if wide else 2]
        r['levels'].append(q)
    def save(s, path): j = json.dumps({'scale': SCALE, 'rocks': s.rocks}, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(gzip.compress(len(j).to_bytes(4, 'little') + j + bytes(s.b), 9, mtime=0)); print(len(s.rocks), 'rocks', os.path.getsize(path) // 1024, 'KB')




def brooks(X, ix, iy, at, lev, PX, PY, rows):
    # where the brooks come down it: the wall as a run of [metres out from the hill, height] at each of plan.BROOKS
    out_ = []
    for bx, w0 in plan.BROOKS:
        i = int(np.argmin(np.abs(X - bx))); d = (at[i].max() - at[i]); line = [[round(float(d[k_] - d[-1]) + 1.1, 1), round(float(lev[i, k_]), 1)] for k_ in range(rows - 1, -1, -3)]; la, lo = ll(PX[i, -1], PY[i, -1]); fx_, fy_ = -ix[i], -iy[i]; out_.append({'at': [round(float(la), 6), round(float(lo), 6)], 'bearing': round(math.degrees(math.atan2(fx_, fy_)) % 360, 1), 'line': line, 'half': w0})
    json.dump(out_, open(os.path.join(ROOT, 'tools/vik/brooks.json'), 'w'), separators=(',', ':'))


def sheet(h, F, name, pts, x0=None, x1=None, STEP=2.6, rows=54, PIECE=150., back=130, ahead=60, foss=False, bed=7.6, bold=1., grains=((1, 1), (2, 2), (5, 5))):
    """a wall of rock along a line (its foot, how high it stands): the baked land behind it, dressed in beds, cracks, ledges and moss, in pieces"""
    L = land.Line(land.soft(pts, 25)); a = next((d for d, p in zip(L.d, L.P) if p[0] > x0), 0) if x0 else 0; b = next((d for d, p in zip(L.d, L.P) if p[0] > x1), L.d[-1]) if x1 else L.d[-1]; n = max(1, int(round((b - a) / PIECE))); fx, fy = plan.FOSS['at']
    u = np.arange(a, b + STEP * .5, STEP); X, Y, high = (np.interp(u, L.d, L.P[:, i]) for i in range(3)); g = np.stack([np.interp(u, L.d, ndimage.gaussian_filter1d(L.g[:, i], 6)) for i in (0, 1)], 1); g /= np.hypot(*g.T)[:, None]; ix, iy = -g[:, 1], g[:, 0]      # (into the hill)
    t = np.arange(-ahead, back, 2.); T = h(X[:, None] + ix[:, None] * t, Y[:, None] + iy[:, None] * t); T = np.maximum.accumulate(T, 1); foot = T[:, max(0, ahead // 2 - 24)]; top = np.minimum(T[:, -14], foot + high * 1.04) ; k = np.linspace(0, 1, rows) ** 1.0
    lev = foot[:, None] - 1.5 + (top - foot + 1.5)[:, None] * k; at = np.stack([np.interp(lev[i], T[i] + np.arange(len(t)) * 1e-4, t) for i in range(len(u))])      # (how far in the land has each height)
    at = ndimage.gaussian_filter(at, (1.1, .6)); near = S(60, 26, np.hypot(X - fx, Y - fy - 14))[:, None] * foss; U = np.repeat(u[:, None], rows, 1)
    # beds of lava, each with its own face, cracked upright into columns, broken at the edges
    beds = (lev + 3.5 * noise(U, U * 0, 160, 5) + 1.2 * noise(U, lev, 34, 6)); q = beds / bed; i0 = np.floor(q); fr = q - i0; own = noise(U, i0 * 97., 46, 7) * 4.2 + noise(U, i0 * 31., 17, 8) * 2.6; col = np.abs(((U + 6 * noise(U, i0 * 53, 40, 9)) / 5.2) % 1 - .5) * 2; crack = S(.30, .0, np.abs(noise(U, lev * .22, 21, 11))) * 2.2; out = 3.4 + own + 1.5 * col * S(.05, .3, fr) * S(1, .8, fr) - 2.6 * S(.18, 0, fr) - crack + 1.2 * noise(U, lev, 9, 10)
    fall = near * S(.80, .93, k)[None, :]; out = np.clip(out, 1.5, 10.5) * bold; at = at - out; lip = (fy + 10.5) - Y[:, None]; at = at + (np.where(np.abs(iy[:, None]) > .3, lip / np.maximum(iy[:, None], .3), at) - at) * fall * .96; back = 0 * near * S(.90, .70, k)[None, :] * S(0, .06, k)[None, :]; at = at + 5 * back
    PX, PY = X[:, None] + ix[:, None] * at, Y[:, None] + iy[:, None] * at
    # nowhere near the road: there the road's own hewn rock takes over
    R = land.road_line(); r, _, sd, _ = R.near(PX, PY); m0, m1 = plan.BEHIND; rm = R.near(PX, PY)[1]; push = np.maximum(0, 11.5 + 30 * S(m0 - 50, m0 + 10, rm) * S(m1 + 50, m1 - 10, rm) - np.where(sd < 0, r, -r)) * foss; PX, PY = PX + ix[:, None] * push, PY + iy[:, None] * push
    dn = np.gradient(at, axis=1) / np.maximum(np.gradient(lev, axis=1), .3); flat = S(.55, 1.5, ndimage.gaussian_filter(dn, (.8, .5)))      # (how level the rock lies there: a ledge)
    n1, n2, n3 = noise(PX, lev * 3, 60, 21), noise(U, lev * 2, 15, 22), noise(U, lev, 200, 23); C = DARK + (MID - DARK) * np.clip(.5 + .7 * n2 + .3 * (own / 3), 0, 1)[..., None]; C = C + (WARM - C) * (np.clip(n3 * 1.2 + .1, 0, 1) * .5)[..., None]; C = C * ((.45 + .55 * S(-.02, .22, fr)) * (1 - .45 * np.clip(crack / 2.2, 0, 1)))[..., None]
    C = C + (WET - C) * (S(.12, .4, noise(U, lev * .16, 13, 24)) * .55)[..., None]; moss = np.clip(flat + S(.05, .35, n1 * .6 + n2 * .4 + .34 * S(.36, 0, k) + .25 * S(.88, 1, k)) * .85, 0, 1) * (1 - .8 * near * S(24, 12, np.abs(X - fx))[:, None]); C = C + ((MOSS + (MOSS2 - MOSS) * np.clip(.5 + n2, 0, 1)[..., None]) - C) * moss[..., None]
    if foss: brooks(X, ix, iy, at, lev, PX, PY, rows)
    for j in range(n):
        s0, s1 = a + (b - a) * j / n, a + (b - a) * (j + 1) / n; i0_, i1_ = int(round((s0 - a) / STEP)), int(round((s1 - a) / STEP)); mid = (i0_ + i1_) // 2; ox, oy, oz = float(X[mid]), float(Y[mid]), float(foot[mid]); r = F.rock(f'{name}{j}' + SKIN[j % len(SKIN)], ox, oy, oz)
        for k_, (si, sk) in enumerate(grains):
            if k_: r['levels'].append({'thin': [si, sk]}); continue
            I = sorted({*range(i0_, i1_ + 1, si), i1_}); I = [i for i in I if i < len(u)]; K = sorted({*range(0, rows, sk), rows - 1}); m = np.ix_(I, K); V = np.stack([PX[m] - ox, lev[m] - oz, -(PY[m] - oy)], -1); c = C[m]
            # over the rim, and down into the hill
            r1 = V[:, -1] + np.stack([ix[I] * 5, 0 * ix[I] + .5, -iy[I] * 5], -1); r2 = V[:, -1] + np.stack([ix[I] * 16, 0 * ix[I] - 3, -iy[I] * 16], -1); V = np.concatenate([V, r1[:, None], r2[:, None]], 1); green = np.repeat((MOSS2 * .9)[None, None], len(I), 0); c = np.concatenate([c, green, green], 1)
            F.level(r, V.reshape(-1, 3), c.reshape(-1, 3), grid=V.shape[:2])


def cliffs(F):
    h = heights(); sheet(h, F, 'hamar', plan.CLIFFS[0], -15900, -10470, foss=True); sheet(h, F, 'dalur', plan.CLIFFS[1], STEP=6.0, rows=26, PIECE=330., back=150, bed=11., bold=1.7, grains=((1, 1), (2, 1), (3, 2)))
    sheet(h, F, 'reynisfjall', plan.SEAWALL[1:-1], STEP=7.0, rows=30, PIECE=440., back=150, ahead=50, bed=13., bold=1.7, grains=((1, 1), (2, 1), (3, 2)))
    cx, cy, up, ra, rb = plan.PETURSEY; T = np.linspace(0, math.tau, 40)[::-1] + math.pi / 2; e = [(cx + (ra * .96 * math.cos(t) * .94 - rb * .96 * math.sin(t) * .34), cy + (ra * .96 * math.cos(t) * .34 + rb * .96 * math.sin(t) * .94), up) for t in T]; sheet(h, F, 'petursey', e[::-1], STEP=5.0, rows=34, PIECE=360., back=170, ahead=40, bed=12., bold=1.6, grains=((1, 1), (2, 1), (4, 2)))


# across the road behind the fall, from the foot of the wall on its left over the rider's head to the lip and on up to the turf: metres right of the road's middle, height; first where the vault is whole, then where it has died away into the cliff
VAULT = [(-5.9, -.9), (-6.4, .8), (-7.4, 2.4), (-7.6, 4.0), (-6.6, 5.6), (-4.9, 6.9), (-2.8, 7.9), (-.4, 8.7), (2.4, 9.3), (4.9, 9.9), (6.7, 10.9), (7.5, 12.8), (7.4, 16), (7.0, 19), (7.6, 23), (8.0, 27.5), (7.4, 31.5), (8.2, 35), (8.4, 37.4), (7.6, 38.9), (3, 40.4), (-5, 42), (-16, 43.6), (-34, 45)]
WALL = [(-9.5, -.9), (-9.7, .8), (-10.4, 2.6), (-11, 4.6), (-11.8, 6.6), (-12.4, 8.6), (-13.2, 10.6), (-14, 12.6), (-14.6, 14.6), (-15.4, 16.6), (-16, 18.6), (-17, 20.6), (-18, 22.6), (-18.6, 24.6), (-19.6, 27), (-20.6, 29.4), (-22, 31.6), (-23.6, 33.8), (-25.6, 36), (-28, 38), (-31, 40), (-35, 42), (-40, 44), (-50, 46)]


def vault(F):
    """the road behind the fall: hewn by water, not by men"""
    from vik import way as W
    m0, m1 = plan.BEHIND; s = np.arange(m0 - 52, m1 + 52.1, 1.9); A, B = (np.array(q, float) for q in (VAULT, WALL)); n = 58; v = np.linspace(0, len(A) - 1, n); cut = lambda Q: np.stack([np.interp(v, np.arange(len(Q)), Q[:, i]) for i in (0, 1)], 1); A, B = ndimage.gaussian_filter1d(cut(A), 1.0, axis=0, mode='nearest'), cut(B)
    wob = 7 * noise(s, 0 * s, 60, 51); e = (S(m0 - 30, m0 + 26, s + wob) * S(m1 + 34, m1 - 22, s + wob))[:, None]; P = B[None] + (A - B)[None] * e[..., None]; lat, up = P[..., 0].copy(), P[..., 1].copy(); up[:, 1:] *= 1 + .06 * noise(s, 0 * s, 70, 52)[:, None]
    U = np.repeat(s[:, None], n, 1); V = np.repeat(v[None], len(s), 0); d = np.gradient(P, axis=1); nx, ny = d[..., 1], -d[..., 0]; q = np.hypot(nx, ny) + 1e-6; nx, ny = nx / q, ny / q      # (outward: towards the road and the open air)
    beds = up / 3.4 + .5 * noise(U, up * 0, 40, 53); fr = beds - np.floor(beds); out = 1.0 * noise(U, up * 1.5, 13, 54) + .8 * noise(U, up * 2, 5.5, 55) - .9 * S(.22, 0, fr) + 1.6 * noise(U, up, 34, 56) * S(6, 14, up); inside = S(16, 12, up); out = np.where(inside > 0, out * (1 - .35 * inside), out); lat, up2 = lat + nx * out, up + ny * out * (V > .5); lat = np.where(up2 < 5.2, np.minimum(lat, -5.4), lat); up2 = np.where((np.abs(lat) < 5.2) & (V < 12), np.maximum(up2, 6.4), up2)
    sink = np.maximum(S(s[0] + 34, s[0], s), S(s[-1] - 40, s[-1], s))[:, None]; lat = lat - 38 * sink * S(0, 9, V) - 7 * sink; up2 = up2 - 16 * sink * S(8, 23, V)      # (both ends go into the hill, well behind the cliff's own face)
    pos = np.array([W.at(float(np.clip(m, 0, W.END)), 0) for m in s]); H = np.array([W.ele(float(m)) for m in s]); hd = np.radians([W.head(float(m)) for m in s]); hd = ndimage.gaussian_filter1d(np.unwrap(hd), 3); from vik.squeeze import LAT0, LON0, KX, KY
    x0, y0 = (pos[:, 1] - LON0) * KX, (pos[:, 0] - LAT0) * KY; X, Y, Z = x0[:, None] + np.cos(hd)[:, None] * lat, y0[:, None] - np.sin(hd)[:, None] * lat, H[:, None] + up2
    n1, n2 = noise(U, up2 * 2, 24, 57), noise(U, up2 * 3, 8, 58); C = DARK + (MID * 1.15 - DARK) * np.clip(.5 + .8 * n2, 0, 1)[..., None]; C = C + (WARM - C) * (np.clip(n1 * 1.6, 0, 1) * .6)[..., None]; C = C * (.55 + .45 * S(0, .25, fr))[..., None]
    dark = e * S(4, 9, V) * S(11, 9, V); C = C * (1 - .45 * dark)[..., None]; streak = S(.12, .34, noise(U, up2 * .12, 11, 59)); C = C + (WET - C) * (streak * .6)[..., None]; moss = np.clip(S(18, 22.5, V) + .8 * S(.10, .30, noise(U, up2 * .2, 19, 60)) * S(9, 2, V) + S(.02, .30, n1) * (.35 + .5 * S(10, 12, V)) , 0, 1) * (1 - .75 * dark); moss = np.maximum(moss, (1 - e) * S(.05, .3, n1 + .25 * S(9, 15, V)) * .8); C = C + ((MOSS * .9 + (MOSS2 * .8 - MOSS * .9) * np.clip(.5 + n2, 0, 1)[..., None]) - C) * (moss * (.55 + .45 * S(-.1, .15, n2)))[..., None]
    top_ = S(20.5, 22.5, V) * S(-.35, -.05, n1); C = C + ((MOSS2 * 1.05 * (.8 + .4 * np.clip(.5 + n2, 0, 1))[..., None]) - C) * top_[..., None]; k = len(s) // 2; ox, oy, oz = x0[k], y0[k], H[k]; r = F.rock('vault_wornrock', ox, oy, oz); C = C * [.74, .77, .84]; Q = np.stack([X - ox, Z - oz, -(Y - oy)], -1)
    F.level(r, Q.reshape(-1, 3), C.reshape(-1, 3), grid=(len(s), n)); r['levels'] += [{'thin': [2, 2]}, {'thin': [5, 4]}]


def solid(F, name, x, y, turn, field, box, cells=(3.2, 4.8, 8.5), top=.80, paint=None):
    """a rock given as a field (under 0: inside) over local metres east, up, north, cut out in three grains; turn: degrees clockwise"""
    from skimage.measure import marching_cubes
    r = F.rock(name, x, y, 0); (x0, x1), (y0, y1), (z0, z1) = box; a = math.radians(turn); ca, sa = math.cos(a), math.sin(a)
    for c in cells:
        gx, gy, gz = np.arange(x0, x1 + c, c), np.arange(y0, y1 + c, c), np.arange(z0, z1 + c, c); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); D = field(X, Y, Z); D[[0, -1]] = np.maximum(D[[0, -1]], .5); D[:, -1] = np.maximum(D[:, -1], .5); D[:, :, [0, -1]] = np.maximum(D[:, :, [0, -1]], .5)
        V, I, N, _ = marching_cubes(D, 0., spacing=(c, c, c), gradient_direction='ascent'); V += [x0, y0, z0]; e, u, n = V.T; f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); m = np.zeros_like(V); [np.add.at(m, I[:, k], f) for k in range(3)]; m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9
        t1, t2, t3 = noise(e + 31 * n, u * 3, 40, 61), noise(e * 1.3 - n, u * 5, 12, 62), noise(e + n, u * .14, 9, 63); C = DARK + (MID - DARK) * np.clip(.5 + .8 * t2, 0, 1)[:, None]; C = C + (WARM - C) * (np.clip(t1 * 1.5, 0, 1) * .5)[:, None]; C = C * (.72 + .28 * S(-.1, .2, t3))[:, None]; C = C + (WET - C) * (S(9, 1.5, u + 2.5 * t2) * .8)[:, None]      # (black where the swell reaches)
        C = C + (rgb('#b9b6a8') - C) * (S(.16, .42, t1 * .4 + t3) * S(16, 34, u) * S(.7, .3, np.abs(m[:, 1])) * .30)[:, None]; g = S(top, top + .16, m[:, 1] + .12 * t2) * S(18, 30, u); C = C + (MOSS2 * .85 - C) * g[:, None]; W_ = np.stack([e * ca + n * sa, u, -(n * ca - e * sa)], -1); F.level(r, W_, C, I=I[:, [0, 1, 2]])


def rough(X, Y, Z, seed, k=1.):
    """what weather and swell take off a rock face: buttresses, beds, cracks"""
    q = X * 1.0 + Z * .83; return k * (3.4 * noise(q, Y * .5, 46, seed) + 2.0 * noise(q, Y * 1.3, 17, seed + 1) + 1.0 * noise(X - Z, Y * 2, 7.5, seed + 2) + 1.3 * (np.abs(((Y + 3 * noise(X, Z, 60, seed + 3)) / 8.5) % 1 - .5) - .25) * 2 - 2.4 * S(.22, 0, np.abs(noise(q, Y * .18, 24, seed + 4))))


def arch(F):
    """Dyrhólaey's great arch: the headland's last wall, turf on its back, a gate for ships through it, a stack left standing before it"""
    def f(X, Y, Z):
        half = 34 - 11 * S(20, 120, -X) + 5 * noise(X, X * 0, 60, 71); high = 97 - 9 * S(-60, -170, X) + 3 * noise(X, X * 0, 45, 72) - 26 * S(-150, -176, X); wall = np.maximum(np.abs(Z) - half + .17 * Y - 9 * S(14, 0, Y), Y - high); wall = np.maximum(wall, -(X + 178 - .10 * Y)); wall = wall + rough(X, Y, Z, 73) * .9
        w = 29 + 3 * noise(X * 0 + Z, Y, 30, 74); gate = np.maximum(np.where(Y < 44, np.abs(X + 108) - w - .03 * (44 - Y), np.hypot(X + 108, (Y - 44) * 1.05) - w), -1e3) + rough(Z, Y, X, 75) * .55; body = np.maximum(wall, -gate)
        s = np.hypot((X + 238) / 1.25, Z - 8) - (17 - .19 * Y) + rough(X, Y, Z, 76) * .8; s = np.maximum(s, Y - 52 - 5 * noise(X, Z, 14, 77)); s2 = np.hypot(X + 276, Z + 22) - (9 - .22 * Y) + rough(X, Y, Z, 78) * .5; return np.minimum(np.minimum(body, s), np.maximum(s2, Y - 27))
    q = plan.ARCH; solid(F, 'dyrholaey_crag', *q['at'], q['turn'], f, ((-300, 40), (-9, 108), (-62, 62)))


def stacks(F):
    """Reynisdrangar: trolls that dawn caught, so they say, dragging a ship to land: one broad with two heads, one tall, one leaning, and what is left of a fourth"""
    def f(X, Y, Z):
        def spire(x, z, r, h, lean=0., flat=1.0, sharp=1.25, seed=0): t = np.clip(Y / h, 0, 1.2); R = r * np.maximum(1 - t ** sharp, -.2) + r * .32 * S(.12, 0, t); return np.hypot((X - x - lean * Y) / flat, Z - z) - R + rough(X, Y, Z, 80 + seed, .85) * np.clip(1.15 - t * .6, .3, 1)
        a = spire(0, 0, 33, 112, .05, 1.15, 1.35, 0); b = spire(34, 7, 20, 74, -.02, 1.1, 1.2, 1); c = spire(-104, 20, 25, 88, .10, 1.0, 1.15, 2); d = spire(124, -26, 22, 70, -.10, 1.25, 1.3, 3); e = spire(-58, -8, 10, 26, 0, 1.4, 1.6, 4); g = spire(170, -10, 9, 22, 0, 1.6, 1.6, 5); return np.minimum.reduce([a, b, c, d, e, g])
    q = plan.STACKS; solid(F, 'reynisdrangar_wornrock', *q['at'], q['turn'], f, ((-150, 200), (-9, 118), (-62, 62)), cells=(2.8, 4.2, 7.5), top=2.)


def skerries(F):
    """a handful of black needles close under the shore road, in the surf"""
    ox, oy = plan.SKERRIES[0][:2]
    for i, (x, y, r, high) in enumerate(plan.SKERRIES):
        def f(X, Y, Z, r=r, high=high, i=i): t = np.clip(Y / high, 0, 1.2); return np.hypot((X + .06 * Y * (-1) ** i) / 1.2, Z) - (r * np.maximum(1 - t ** 1.7, -.2) + r * .3 * S(.14, 0, t)) + rough(X, Y, Z, 130 + i, .42)
        solid(F, f'sker{i}_wornrock', x, y, 20 * i, f, ((-r * 2, r * 2), (-6, high + 4), (-r * 1.7, r * 1.7)), cells=(1.7, 2.4, 4.0), top=2.)


SKIN = ['_crag'] if '--try' not in sys.argv else ['_crag', '_wornrock', '_vrachos']
if __name__ == '__main__': F = File(); cliffs(F); vault(F); arch(F); stacks(F); skerries(F); F.save(OUT)
