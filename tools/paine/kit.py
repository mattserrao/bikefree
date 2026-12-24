#!/usr/bin/env python3
"""[paine treatment, 24 Dec 2026] Torres del Paine's own models in the scenery kits' form (js/world/toolbox/city/kit-loader.js; y up, the front −z): the Towers and the Horns as one closed rock (massif.py).
  python3 tools/paine/kit.py      → models/paine/paine.json"""
import base64, gzip, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from silverton.kit import M, SCALE, rgb
from paine import massif
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = 20      # (the mountains are kept at a twentieth of their size: a kit holds 655 m)


def packed(V, N, C): e = lambda a, t: base64.b64encode(a.astype(t).tobytes()).decode(); return {'position': e(np.round(V * SCALE), np.int16), 'normal': e(np.round(N * 127), np.int8), 'color': e(np.round(np.clip(C, 0, 255)), np.uint8), 'triangles': len(V) // 3, 'osTrim': base64.b64encode(bytes(len(V))).decode()}


def crag(cell=46, tall=230):
    """Sheer walls want more than one face from foot to head: long ones are halved until none is more than `tall` metres high."""
    from citylib.grid_edit import Grid
    from scipy import ndimage
    G = Grid(os.path.join(ROOT, 'routes/scenes/paine-terrain.grid.bin.gz')); H = G.H; assert 'tools/paine/ground.py' in H['provenance'].get('edits', []), 'shape the ground first: tools/paine/ground.py'; c = G.coarse
    def land(x, y): la, lo = massif.latlon(x, y); return ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1, mode='nearest')
    R = np.random.default_rng(9); gx, gy = np.meshgrid(np.arange(-3400, 5400, cell), np.arange(-3200, 5600, cell), indexing='ij'); gx = gx + R.uniform(-.27, .27, gx.shape) * cell; gy = gy + R.uniform(-.27, .27, gx.shape) * cell
    h, kd, cr, up = massif.rock(gx, gy); g = land(gx, gy); z = np.maximum(h, g - 140); P = np.dstack([gx, gy, z]); T = []
    for i in range(gx.shape[0] - 1):
        for j in range(gx.shape[1] - 1):
            I = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if all(h[q] < g[q] - 25 for q in I): continue
            a, b, d, e = (P[q] for q in I); T += [(a, b, e), (b, d, e)] if abs(a[2] - d[2]) > abs(b[2] - e[2]) else [(a, b, d), (a, d, e)]
    out = []
    while T:
        t = T.pop(); L = [abs(t[k][2] - t[(k + 1) % 3][2]) for k in range(3)]; k = int(np.argmax(L))
        if L[k] < tall: out.append(t); continue
        a, b, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; m = (a + b) / 2; T += [(a, m, d), (m, b, d)]
    A = np.array(out); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; mid = A.mean(1); x, y, zz = mid.T; _, kd, cr, up = massif.rock(x, y); steep = np.hypot(n[:, 0], n[:, 1]) / (np.abs(n[:, 2]) + 1e-6)
    PAL = [[rgb(q) for q in s] for s in (('#a3685c', '#b97a6a', '#cb9080', '#ad7062'), ('#b9a58c', '#cbb89c', '#d9c8ac', '#c2ad92'), ('#33343c', '#3d3d45', '#2b2c33', '#45444a'), ('#6b625d', '#776d66', '#5e5753', '#80756c'))]
    stripe = np.sin(x * .021 + np.sin(y * .013) * 2) * np.cos(y * .024 + 1); w = np.clip(((stripe + 1) * 2 + R.uniform(-.5, .5, len(x))).astype(int), 0, 3)      # (long stains down the walls)
    # the Horns' caps: black slate over pale granite, its foot ragged and dipping to the right
    s = x * massif.A[0] + y * massif.A[1]; line = 2790 - .085 * s + 70 * np.sin(s / 170) + 45 * np.sin(s / 61 + y / 90); kd = np.where((kd == 1) & (zz > line - np.where(np.abs(s) > 1150, 330, 0)), 2, kd)
    C = np.array([PAL[k][q] for k, q in zip(kd, w)]) * (1 - .30 * cr[:, None]) * R.uniform(.95, 1.05, (len(x), 1)); snow = (steep < 1.0) & (zz > 1500) | (steep < 1.7) & (cr > .45) & (zz > 2300); C[snow] = rgb('#eef3f8')
    V = np.dstack([A[..., 0], A[..., 2], -A[..., 1]]).reshape(-1, 3) / S; N = np.repeat(np.c_[n[:, 0], n[:, 2], -n[:, 1]], 3, 0); assert np.abs(V).max() * SCALE < 32767; return packed(V, N, np.repeat(C, 3, 0))


# ------------------------------------------------------------------------------------------------ the open country
GREY, BONE, WHITE, RED, TIMBER, GLASS, STONE, TAWNY = '#6a6157', '#857b6d', '#ece7dc', '#a83a2c', '#8a6f52', '#2f3a44', '#77726a', '#b18c60'
def blob(m, x, y, z, a, b, c, col, nu=12, nv=7, yaw=0., var=.04, seed=0, lump=0.):
    """An egg of half axes a, b, c round (x, y, z), lumpy if asked."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    def f(u, v): t, q = v * math.pi, u * math.tau; k = 1 + lump * (math.sin(q * 3 + seed) * math.sin(t * 2 + seed) + .6 * math.sin(q * 5 + seed * 2 + t * 4)); p, r = a * math.sin(max(.03, min(math.pi - .03, t))) * math.cos(q) * k, c * math.sin(max(.03, min(math.pi - .03, t))) * math.sin(q) * k; return (x + p * ca + r * sa, y - b * math.cos(t) * k, z - p * sa + r * ca)
    m.solid(f, nu, nv, col, var, seed)
def tube(m, a, b, r0, r1, col, n=7):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / (np.linalg.norm(b - a) + 1e-9); s = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s)
    m.solid(lambda u, v: tuple(a + (b - a) * v + (s * math.cos(u * math.tau) + t * math.sin(u * math.tau)) * (r0 + (r1 - r0) * v)), n, 4, col, .03)
def fence(m):      # six metres of sheep wire: a grey post, thin droppers, five wires
    h = 1.18; m.box(-3.02, -.5, 0, .13, h + .62, .13, GREY, yaw=.1)
    if m.l < 2: [m.box(x, .06, 0, .035, h - .1, .035, BONE) for x in (-1.5, 0, 1.5)]
    for y in (.22, .44, .68, .92, 1.12) if m.l < 2 else (.44, 1.12): m.box(0, y, 0, 6.1, .017 if m.l == 0 else .024, .017 if m.l == 0 else .024, '#77746d')
def back(seed, L, H, B):
    """Its height over its own middle: a low long back the ice wore down from the west and broke off on the east, split by joints into slabs."""
    ph = np.random.default_rng(int(seed * 10)).uniform(0, 6.28, 8)
    def h(x, z):
        r = math.hypot(x * (1 + .10 * math.sin(z * 5 + ph[0])), z * (1 + .14 * math.sin(x * 4 + ph[1]))); k = max(0, 1 - r ** 2.4); q = x * 2.3 + z * .7 + ph[2]; slab = (math.floor(q) * .37) % 1; joint = max(0, 1 - abs(q - round(q)) * 7); lee = 1 - .78 * float(np.clip((x - .30) / .62, 0, 1)) ** 1.3 * (.85 + .15 * math.sin(z * 4 + ph[3]))
        return H * k ** .5 * lee * (.74 + .16 * math.sin((x + 1) * 1.2) + .16 * slab) - .08 * H * joint * k + .02 * H * math.sin(x * 9 + ph[4]) * math.sin(z * 7 + ph[5]) * k - (2.8 if r > .96 else .35)
    return h, ph
def whaleback(seed, L, H, B):
    def f(m):
        h, ph = back(seed, L, H, B); n = (15, 9, 5)[m.l]; X = np.linspace(-1, 1, 2 * n + 1); Z = np.linspace(-1, 1, n + 1); V, N, C, I = [], [], [], []; e = .03
        for x in X:
            for z in Z: g = np.array([-(h(x + e, z) - h(x - e, z)) / (2 * e * L), 1, -(h(x, z + e) - h(x, z - e)) / (2 * e * B)]); V.append((x * L, h(x, z), z * B)); N.append(g / np.linalg.norm(g)); C.append(rgb(STONE) * (.86 + .14 * math.sin(math.floor(x * 2.3 + z * .7 + ph[2]) * 2.4) + .07 * math.sin(x * 13 + z * 5) - (.10 if abs(math.sin(z * 9 + x * 2)) > .93 else 0)))
        for i in range(2 * n):
            for j in range(n):
                a, b, c, d = i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j
                if max(V[k][1] for k in (a, b, c, d)) > -2.4: I += [a, b, c, a, c, d]
        m.add(V, N, C, I)
        for i in range((8, 5, 2)[m.l]): a = i * 2.4 + seed; blob(m, L * (.66 + .20 * math.sin(a * 2.3)), .15, B * .8 * math.sin(a * 1.7), .55 + .5 * math.sin(a * 3) ** 2, .42, .5, STONE, 8, 5, a, .10, i, .12)
    return f
def puma(m):      # lying along the top of its boulder (pn_rockc, the same place), head up, watching the road
    h, _ = back(5, 3.8, 1.9, 2.5); at = lambda x, z=0.: h(x / 3.8, z / 2.5); y = max(at(-.5), at(.2), at(.8)) - .06; T, D, L_ = TAWNY, '#5d4030', '#dccab0'
    blob(m, -.05, y + .27, 0, .95, .27, .27, T, 18, 9); blob(m, -.78, y + .33, -.02, .42, .34, .31, T, 14, 8); blob(m, .68, y + .33, 0, .40, .31, .27, T, 14, 8); tube(m, (.86, y + .42, 0), (1.16, y + .74, -.05), .21, .155, T, 10)      # (loin, haunch, chest, neck)
    blob(m, 1.27, y + .85, -.09, .20, .175, .165, T, 14, 8, .4); blob(m, 1.41, y + .80, -.16, .115, .085, .10, L_, 10, 6, .4); blob(m, 1.505, y + .825, -.20, .035, .03, .04, D, 6, 4)      # (its head turned a little to the road)
    for s in (-1, 1): blob(m, 1.19, y + 1.01, -.08 + s * .115, .055, .075, .035, D, 8, 5); blob(m, 1.40, y + .885, -.135 + s * .075, .022, .018, .022, '#1f1712', 6, 4); tube(m, (.80, y + .12, s * .17), (1.45, y + .03, s * .19), .095, .07, T); blob(m, 1.50, y + .04, s * .19, .11, .06, .08, L_, 8, 5)
    tube(m, (-.55, y + .13, -.30), (-.15, y + .05, -.42), .13, .075, T); q = [(-1.12, .26, .02), (-1.48, .10, .16), (-1.80, -.10, .22), (-2.02, -.38, .20), (-2.14, -.42, .10)]; [tube(m, (a[0], y + a[1], a[2]), (b[0], y + b[1], b[2]), .062, .055, T if i < 3 else D) for i, (a, b) in enumerate(zip(q, q[1:]))]
def gate(m):      # a ranch's gate: two trunks, a beam, the three Towers sawn out of a plank, the leaves standing open along the track
    T, D = '#6f5a45', '#4d3e30'
    for s in (-1, 1): tube(m, (s * 3.4, -.6, 0), (s * 3.3, 4.5, 0), .19, .16, T, 8); tube(m, (s * 3.4, -.3, 0), (s * 4.5, 1.5, 0), .09, .08, D, 6)
    tube(m, (-4.1, 4.35, 0), (4.1, 4.45, 0), .16, .15, T, 8); m.box(0, 3.35, 0, 3.6, .62, .07, '#8d7355'); [m.box(x, 3.95, 0, .03, .45, .03, D) for x in (-1.5, 1.5)]
    for x, w, h in ((-.75, .34, .62), (0, .38, .82), (.72, .34, .56)): m.box(x, 3.95, 0, w, h, .07, '#8d7355')
    for s in (-1, 1):
        for y in (.35, .7, 1.05): m.box(s * 3.35, y, 1.55, .06, .11, 3.0, '#8a7a66')
        m.box(s * 3.35, .2, 3.0, .08, 1.1, .1, D)
def reeds(m):      # a stand of rushes in shallow water
    R = np.random.default_rng(4)
    for i in range((150, 60, 24)[m.l]): a, d = R.uniform(0, 6.28), R.uniform(0, 1) ** .6 * 4.6; x, z, h, w = d * math.cos(a), d * .55 * math.sin(a), R.uniform(1.0, 1.9), (.035, .07, .15)[m.l]; q = R.uniform(0, 3.14); dx, dz = w * math.cos(q), w * math.sin(q); m.quad((x - dx, -.6, z - dz), (x + .22 * h - dx * .3, h, z + .16 * h - dz * .3), (x + .22 * h + dx * .3, h, z + .16 * h + dz * .3), (x + dx, -.6, z + dz), ('#8d8350', '#a5965e', '#75703f')[i % 3], both=True)
# ------------------------------------------------------------------------------------------------ the inn on its islet: white walls, long red roofs, a footbridge to the shore (front −z)
def inn(m):
    def isle(u, v): q = u * math.tau; k = (1 - v ** 3.2) ** .5 if v < .995 else .07; w = 1 + .09 * math.sin(q * 3 + 1) + .05 * math.sin(q * 7); return (36 * math.cos(q) * k * w, -5 + 6.2 * math.sin(v * math.pi / 2), 23 * math.sin(q) * k * w)
    m.solid(isle, 44, 10, '#7b7348', .10, 2); [blob(m, 36.5 * math.cos(i * .52 + .1), -.4, 23.6 * math.sin(i * .52 + .1), 2.2 + math.sin(i * 5) * .8, 1.5, 1.7, STONE, 9, 6, i, .08, i, .10) for i in range((12, 12, 7)[m.l])]
    def wing(x, z, w, d, h, rise, dorm=0):
        m.box(x, .6, z, w, h + .6, d, WHITE); m.box(x, .55, z, w + .3, .95, d + .3, '#8b857b'); T = 1.2 + h
        for s in (-1, 1): m.roof(x - w / 2 - .7, x + w / 2 + .7, z + s * (d / 2 + .8), z, T - .25, T + rise, RED, 1.1)
        for s in (-1, 1): X = x + s * w / 2; m.add([(X, T, z - d / 2), (X, T, z + d / 2), (X, T + rise - .1, z)], [(s, 0, 0)] * 3, rgb(WHITE), [0, 1, 2] if s < 0 else [0, 2, 1]); m.add([(X, T, z - d / 2), (X, T, z + d / 2), (X, T + rise - .1, z)], [(s, 0, 0)] * 3, rgb(WHITE), [0, 2, 1] if s < 0 else [0, 1, 2])
        n = int((w - 1.6) / 2.3)
        for i in range(n):
            for s in (-1, 1): X = x - (n - 1) * 1.15 + 2.3 * i; lit = (i * 7 + int(x)) % 3 != 0 and s < 0; m.box(X, 2.35, z + s * (d / 2 + .02), 1.35, 1.55, .10, '#f6e9cc' if lit else GLASS, glow=.9 if lit else 0); m.l < 2 and (m.box(X, 2.22, z + s * (d / 2 + .05), 1.6, .13, .16, TIMBER), m.box(X, 2.35, z + s * (d / 2 + .07), .07, 1.55, .06, WHITE))
        for i in range(dorm): X = x - (dorm - 1) * 2.9 + 5.8 * i; m.box(X, T + .15, z - d / 2 + 1.1, 1.9, 1.7, 2.4, WHITE); m.box(X, T + .5, z - d / 2 - .12, 1.1, 1.0, .08, '#f6e9cc', glow=.9); [m.quad((X, T + 2.6, z - d / 2 - .4), (X + s * 1.25, T + 1.75, z - d / 2 - .4), (X + s * 1.25, T + 1.75, z), (X, T + 2.6, z), RED, both=True) for s in (-1, 1)]
    wing(-9, 1, 26, 9, 4.0, 3.6, 4); wing(13.5, -3, 15, 8.4, 3.4, 3.0, 2); wing(17, 7, 10, 8, 3.2, 2.8); m.box(-1, 5.2, 1, 1.5, 4.6, 1.5, '#8b857b'); m.box(-16, 5.2, 2.2, 1.2, 4.2, 1.2, '#8b857b'); m.box(3.2, .6, -4.6, 5, 3.1, 3.4, TIMBER); m.box(3.2, 3.7, -4.6, 5.8, .22, 4.2, RED); m.box(3.2, 1.0, -6.35, 1.3, 2.2, .08, '#f6e9cc', glow=.9)
    # the footbridge, humped in its middle, on slender piles
    N = (22, 11, 6)[m.l]; D = lambda t: 1.45 + 1.9 * math.sin(t * math.pi) ** 1.5
    for i in range(N):
        a, b = i / N, (i + 1) / N; za, zb = -20 - 66 * a, -20 - 66 * b; m.quad((-1.15 + 3.2, D(a), za), (-1.15 + 3.2, D(b), zb), (1.15 + 3.2, D(b), zb), (1.15 + 3.2, D(a), za), '#a98d6a', both=True)
        for s in (-1, 1): X = 3.2 + s * 1.12; m.quad((X, D(a) + .95, za), (X, D(b) + .95, zb), (X, D(b) + 1.04, zb), (X, D(a) + 1.04, za), WHITE, both=True); m.quad((X, D(a) - .22, za), (X, D(b) - .22, zb), (X, D(b), zb), (X, D(a), za), TIMBER, both=True); m.box(X, D(a), za, .09, 1.0, .09, WHITE); i % 2 == 0 and m.box(X, -4, za, .20, D(a) + 4, .20, TIMBER)
    for i, (x, z, h) in enumerate(((-27, -4, 3.2), (-24, 8, 2.6), (27, 6, 2.8), (25, -9, 2.2), (-6, 11, 2.4), (6, 12, 3.0))): blob(m, x + .5 * h, .9 + h * .52, z + .3 * h, h * .85, h * .42, h * .6, '#4f5a33', 11, 7, -.7, .16, i, .10); tube(m, (x, .3, z), (x + .35 * h, .9 + h * .5, z + .2 * h), .16, .08, BONE)


KIT = {'pn_portal': gate, 'pn_alambrado': fence, 'pn_rock': whaleback(1, 9.5, 2.9, 5.2), 'pn_rockb': whaleback(2.6, 6.2, 2.3, 3.9), 'pn_rockc': whaleback(5, 3.8, 1.9, 2.5), 'pn_puma': puma, 'pn_juncos': reeds, 'pn_hosteria': inn}


def main():
    A = {'pn_crag': crag()}; print('pn_crag', A['pn_crag']['triangles'])
    for n, f in KIT.items():
        T = []
        for l in range(3):
            m = M(7); m.l = l; f(m); q = m.out(); T.append(q['triangles']); A[n + ('' if not l else f'-lod{l}')] = q
            if l == 0 and any(k[0] > 100 for k in m.K):      # (what gives light of its own, drawn apart: kit-place.js "<asset>-glow")
                I = np.array(m.I).reshape(-1, 3); g = np.array([m.K[t[0]][0] for t in I]) > 100; m2 = M(7); m2.V = [np.array(v) + np.array(n_) * .012 for v, n_ in zip(m.V, m.N)]; m2.N, m2.C, m2.K, m2.I = m.N, m.C, m.K, list(I[g].reshape(-1)); A[n + '-glow'] = m2.out()
        print(f'{n:16}', *T)
    out = os.path.join(ROOT, 'models/paine/paine.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': 'bikefree-scenery-1', 'positionScale': SCALE, 'note': 'Torres del Paine (paine treatment, 24 Dec 2026) — tools/paine/kit.py', 'assets': A}, open(out, 'w'), separators=(',', ':'))
    print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
