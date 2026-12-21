"""Chapman's Peak's own kit (models/kaap/chapdrive.json): the cliff road, the Sentinel, and the sea fronts from Hout Bay to Sea Point. [route polish, 18 Dec 2026]

  Cliff      za_rockkransa, b (14 m of layered sandstone over grey granite, beside the road), za_rockgala, b (8.2 m of the concrete half-tunnel, its back wall raw rock),
             za_rockhanga (8.2 m of road under an overhang of rock), za_rockbank (ledges and fynbos on a steep bank), za_rockgranietb (granite whalebacks by the road), za_rockstacksee (a granite cove with foam),
             za_peakrock (the Sentinel: 331 m; one level, it is never near), za_tolhekarch (the toll gate over the road), za_rockfort (the East Fort's blockhouse), za_rockluiperd (the bronze leopard)
  Built      za_havenpier (the harbour's mole, sheds and masts), za_villaa, b, c (glass and white terraces), za_tuinmuur, b, c (12 m of garden wall with a gate), za_strook, b, c (the palm strip's
             restaurants), za_hotela (a seaside hotel with a veranda), za_hotelb (a long white hotel under the mountain), za_kramat (a white shrine with a green dome), za_palmrock (a tall full palm),
             za_paviljoen (the promenade's sea-water pool)
Plain numpy meshes; Z up, metres, the front faces +Y, the origin on the ground. x runs along the road for what spans or lines it.
    python3 tools/blender/kaap/chapdrive.py
"""
import base64, json, math, random, sys
import numpy as np
OUT = 'models/kaap/chapdrive.json'; PLASTER, TIMBER, PANTILE, SLATE, SLABS, RUBBLE = 3, 4, 5, 6, 11, 15
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) if isinstance(h, str) else np.asarray(h, float)
BEDS = [hexc(c) for c in ('#9b9a93', '#85857f', '#b0ada0', '#74726c', '#979690', '#a58e74', '#7f7e79', '#b6b2a4', '#7b7670', '#8f8e88', '#a39f94')]; GRAN = [hexc(c) for c in ('#97958f', '#a5a299', '#87857f', '#9c9991')]
WIT, WIT_D, GLASS, DARK, GREEN, GREEN_D, LIT = '#f3f0e8', '#d9d5ca', '#3d5560', '#33383b', '#66794a', '#4f6140', '#ffd9a0'


class Soup:
    def __init__(s): s.P, s.N, s.C, s.T = [], [], [], []
    def tri(s, p, n, c, t=0): s.P += list(p); s.N += list(n); s.C += list(c); s.T += [t] * 3
    def face(s, pts, c, cell=0, out=None):
        p = [np.array(q, float) for q in pts]; c = hexc(c)
        if out is not None and np.dot(np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[2] - p[0], p[-1] - p[0]), out) < 0: p = p[::-1]
        for k in range(1, len(p) - 1):
            n = np.cross(p[k] - p[0], p[k + 1] - p[0]); l = np.linalg.norm(n)
            if l > 1e-7: s.tri([p[0], p[k], p[k + 1]], [n / l] * 3, [c] * 3, cell | (2 << 4 if cell else 0))
    def both(s, pts, c): s.face(pts, c); s.face(pts[::-1], c)
    def box(s, x0, x1, y0, y1, z0, z1, c, cell=0, top=None, skip=''):
        a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for k, w in enumerate('blfr'.replace('l', 'r', 1) if 0 else ('b', 'r', 'f', 'l')):
            if w in skip: continue
            p, q = a[k], a[(k + 1) % 4]; s.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], c, cell)
        't' in skip or s.face([(*p, z1) for p in a], top or c); 'u' in skip or s.face([(*p, z0) for p in a[::-1]], c)
    def cyl(s, x, y, z0, z1, r0, r1, c, n=8, cap=True):
        A = [math.tau * k / n for k in range(n)]
        for a, b in zip(A, A[1:] + A[:1]): s.face([(x + math.cos(a) * r0, y + math.sin(a) * r0, z0), (x + math.cos(b) * r0, y + math.sin(b) * r0, z0), (x + math.cos(b) * r1, y + math.sin(b) * r1, z1), (x + math.cos(a) * r1, y + math.sin(a) * r1, z1)], c)
        cap and r1 > .02 and s.face([(x + math.cos(a) * r1, y + math.sin(a) * r1, z1) for a in A], c)
    def grid(s, X, C, flat=True):
        """A sheet of points seen from +Y / +Z when i runs along x and j up."""
        C = np.asarray(C); du = np.gradient(X, axis=0); dv = np.gradient(X, axis=1); N = np.cross(du, dv); N = -N if 0 else N; N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        for i in range(X.shape[0] - 1):
            for j in range(X.shape[1] - 1):
                a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
                for t in ((a, b, c), (a, c, d)):
                    f = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]]); l = np.linalg.norm(f)
                    if l < 1e-6: continue
                    s.tri([X[q] for q in t], [f / l] * 3 if flat else [N[q] * .75 + f / l * .25 for q in t], [C[q] for q in t])
    def blob(s, at, r, c, n=9, m=5, sd=0, rough=.16, foot=None, fleck=None):
        """A rounded lump (a boulder, a bush): r = (rx, ry, rz); smooth, its colour broken up."""
        R = random.Random(sd); rx, ry, rz = r if isinstance(r, (tuple, list)) else (r, r, r); ph = [R.uniform(0, 6.28) for _ in range(6)]; X = np.zeros((n + 1, m + 1, 3)); C = np.zeros_like(X); c = hexc(c)
        for j in range(m + 1):
            e = -1.0 + (math.pi / 2 + 1.0) * j / m
            for i in range(n + 1):
                a = -math.tau * i / n; k = 1 + rough * (math.sin(2 * a + ph[0]) * .5 + math.sin(3 * a + ph[1] + e * 2) * .4 + math.sin(e * 4 + ph[2] + a) * .35) * (1 if j < m else 0)
                X[i, j] = (at[0] + math.cos(a) * math.cos(e) * rx * k, at[1] + math.sin(a) * math.cos(e) * ry * k, at[2] + math.sin(e) * rz * (k if j < m else 1))
                q = 1 + .09 * math.sin(a * 3 + ph[3] + e * 5) + .07 * math.sin(a * 5 + ph[4]); C[i, j] = c * q * (.86 + .16 * max(0, math.sin(e)))
                if foot is not None and j <= 1: C[i, j] = C[i, j] * .55 + hexc(foot) * .45
                if fleck is not None and math.sin(a * 4 + ph[5] + j * 2.1) > .72: C[i, j] = C[i, j] * .6 + hexc(fleck) * .4
        s.grid(X[::-1], C[::-1], False)
    def pack(s, scale=50):
        P, N, C = np.array(s.P), np.array(s.N), np.clip(np.array(s.C), 0, 255); assert np.abs(P).max() * scale < 32767, np.abs(P).max()
        Y = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); b = lambda a: base64.b64encode(a.tobytes()).decode()
        return {'position': b(np.round(Y(P) * scale).astype('<i2')), 'normal': b(np.round(Y(N) * 127).astype('i1')), 'color': b(np.round(C).astype('u1')), 'triangles': len(P) // 3, 'osTrim': b(np.array(s.T, 'u1'))}


def noise(sd, n=7):
    R = np.random.RandomState(sd); f = R.uniform(.25, 1.5, (n, 2)); p = R.uniform(0, 6.28, n); a = 1 / (1 + np.linalg.norm(f, axis=1)); a /= a.sum(); return lambda x, z: float(sum(a[k] * math.sin(f[k, 0] * x + f[k, 1] * z + p[k]) for k in range(n)))


# ---------------------------------------------------------------- the cliff
def beds(z, sd=0, z0=1.6):
    """The colour of the rock z m above the road: granite at the foot, sandstone in beds over it."""
    if z < z0: return GRAN[int((z + 9) * 1.3 + sd) % 4]
    return BEDS[int((z - z0) * 1.7 + sd) % len(BEDS)]
def krans(lod, H, sd, W=14.):
    S = Soup(); R = random.Random(sd); f = noise(sd); n = (18, 8, 3)[lod]; zs = [-2.2, 0., 1.5]; z = 1.5
    while z < H: z += R.choice((.3, .45, .6, .9, 1.5)) * (1, 1.8, 3.4)[lod]; zs.append(min(z, H))
    X, C = [], []; off = [R.uniform(-.12, .16) for _ in zs]; cr = [R.uniform(-.25, .25) if k % 3 else R.uniform(-.5, -.2) for k in range(60)]   # ([visual review, round 3] smaller steps between the beds and between the columns: it read as a staircase of boxes)
    for i in range(n + 1):
        u = i / n; x = (u - .5) * W; e = max(0, abs(u - .5) * 2 - .7) / .3; top = H * (1 + .2 * f(x * .5, 3)); dip = .35 * math.sin(x * .33 + sd) + .25 * math.sin(x * .9 + sd * 2); row, col = [], []; bu = u * 9.99; b0 = int(bu); bt = (bu - b0) ** 2 * (3 - 2 * (bu - b0)); block = cr[b0] * (1 - bt) + cr[b0 + 1] * bt   # (the columns ease into each other)
        for k, z in enumerate(zs):
            zz = min(z + dip * .8 * min(1, max(0, z - 1.5) / 3), top); lean = .8 - max(0, zz) * .16 - .9 * e ** 2.2 + .5 * f(x, zz * .8) + .22 * f(x * 2.1 + 4, zz * 1.9) + (block if zz > 1.4 else block * .4)
            o = off[k] if zz > 1.4 else .25
            if k and k < len(zs) - 1 and zz > 1.4: row.append((x, lean + o, zz)); row.append((x, lean + off[k + 1 if k + 1 < len(off) else k] - .12, zz + (.12 if z < top else 0)))
            else: row.append((x, lean + o, zz))
            c = beds(z - .3, sd) * (1 + .14 * f(x * 1.7, zz * 1.3 + 5)) * (1 - .2 * (f(x * 2.3, zz * .12 + 7) > .22)) * (1 - .1 * (block < -.35)); n2 = 2 if k and k < len(zs) - 1 and zz > 1.4 else 1; col += [c * (.8 if n2 == 2 else 1)] + [beds(z + .5, sd) * 1.14] * (n2 - 1)
        row.append((x, row[-1][1] - 2.4, row[-1][2] + .35)); col.append(hexc('#7f8660') * (1 + .1 * f(x, 9))); row.append((x, row[-1][1] - 3, row[-1][2] - .6)); col.append(hexc('#78805a')); X.append(row); C.append(col)
    m = min(map(len, X)); X = np.array([r[:m - 2] + r[-2:] for r in X], float); C = np.array([r[:m - 2] + r[-2:] for r in C]); S.grid(X[::-1], C[::-1])
    if lod < 2:
        for k in range((9, 3)[lod]):   # fynbos rooted on the ledges
            x = R.uniform(-.36, .36) * W; z = R.uniform(.35, .95) * H; y = .8 - z * .16 + .3; r = R.uniform(.35, .7); S.blob((x, y - .4, z - .15), (r * 1.7, r * .8, r * .6), R.choice(('#6f7758', '#7c8162', '#8a8868')), (7, 5)[lod], 3, k, .3)
        for k in range((6, 0)[lod]): x = R.uniform(-.45, .45) * W; r = R.uniform(.25, .6); S.blob((x, 1.1 + R.uniform(0, .3), 0), (r * 1.3, r, r * .9), R.choice(GRAN + BEDS[:3]), 7, 4, k + 30, .25)
    return S
def rockkransa(l): return krans(l, 10.5, 3)
def rockkransb(l): return krans(l, 12.6, 11)


def hang(lod, sd, concrete):
    """8.2 m of half-tunnel (x along the road, +y the cliff): a raw rock wall; over the road a concrete slab with a deep outer beam, or the rock itself."""
    S = Soup(); f = noise(sd); n = (8, 5, 2)[lod]; w = 4.5; ends = lambda u: .55 + .45 * math.sin(math.pi * max(0, min(1, u)))
    if concrete: prof = [(5.3, -1.2), (5.5, .5), (5.4, 1.1), (5.75, 1.2), (5.6, 1.9), (5.9, 2.0), (5.65, 2.6), (5.8, 2.7), (5.5, 3.5), (5.95, 3.65), (5.75, 4.4), (6.0, 4.5), (5.8, 5.7)]
    else: prof = [(5.3, -1.2), (5.5, .6), (5.4, 1.3), (5.75, 1.4), (5.6, 2.1), (5.9, 2.2), (5.6, 3.0), (5.75, 3.1), (5.3, 3.9), (5.4, 4.0), (4.6, 4.9), (3.6, 5.5), (2.0, 6.1), (.2, 6.3), (-1.6, 6.5), (-3.2, 6.35), (-4.0, 6.9), (-3.5, 7.9), (-2.4, 8.2), (-2.0, 9.6), (-.6, 9.9), (.4, 11.6), (2.4, 12), (4, 14), (8, 15.6)]
    if lod == 2: prof = prof[::2] + [prof[-1]]
    X = np.zeros((n + 1, len(prof), 3)); C = np.zeros_like(X)
    for i in range(n + 1):
        u = i / n; x = -w + 2 * w * u
        for j, (y, z) in enumerate(prof): k = ends(u) * .75; q = f(x * 1.1, z * 1.2 + y); X[i, j] = (x, y + q * k * (.9 if y > 3 else .5), z + f(x * 1.3 + 9, y) * k * (.7 if z > 4 else .15) if z > -1 else z); C[i, j] = (beds(z + y * .12, sd, 1.2) if z < 8.4 or j % 2 else hexc('#7f8660')) * (1 + .14 * q) * (.92 if not concrete and 4.5 < z < 6.6 else 1)
    S.grid(X, C)   # (seen from the road: facing -y)
    if concrete:
        K, D = '#b4aea2', '#989286'
        S.box(-w, w, -5.3, 6.3, 5.6, 6.2, K, SLABS, skip='lr' if lod else ''); S.box(-w, w, -5.75, -5.1, 5.1, 6.75, D, SLABS)
        for x in (-2.75, 0, 2.75): lod < 2 and S.box(x - .2, x + .2, -5.2, 5.6, 5.2, 5.6, D, 0, skip='t')
        for k in range((9, 5, 2)[lod]): R = random.Random(sd * 50 + k); r = R.uniform(.5, 1.3); S.blob((R.uniform(-3.6, 3.6), R.uniform(-3.6, 5), 6.2), (r * 1.2, r, r * .7), R.choice(BEDS + GRAN) if k % 3 else GREEN, (8, 6, 5)[lod], (4, 3, 2)[lod], k, .25)
        Z = np.array([[(x, 6.0 + j * 2.1 + f(x, j) * .8 * ends(i / n), 6.1 + j * 2.6) for j in range(4)] for i, x in enumerate(np.linspace(-w, w, n + 1))]); S.grid(Z, np.array([[beds(p[2], sd) for p in r] for r in Z]))
    return S
def rockgala(l): return hang(l, 4, True)
def rockgalb(l): return hang(l, 19, True)
def rockhanga(l): return hang(l, 7, False)


def boulders(S, L, lod, sd, foot='#6f6a60'):
    for k, (x, y, r, h) in enumerate(L): S.blob((x, y, h * .25), (r * 1.15, r * .9, h), GRAN[(k + sd) % 4] * (1 + .03 * (k % 3)), (13, 9, 6)[lod], (7, 5, 3)[lod], sd * 20 + k, .13, foot, '#b09a78' if k % 2 == 0 else '#74777a')
def rockbank(lod):
    """Sandstone showing through a steep bank: three low broken ledges, each behind and above the last (the slope runs up to -y), tall fynbos and proteas on and between them. 24 m along x."""
    S = Soup(); R = random.Random(14); f = noise(61); n = (14, 7, 3)[lod]
    for k, (cx, w, y, z, h) in enumerate(((-3, 8, 3.2, -1.9, 1.7), (3.5, 8.5, -1.2, .6, 2.1), (-2, 7, -6, 3.5, 1.8))):
        X, C = [], []
        for i in range(n + 1):
            u = i / n; x = cx + (u - .5) * 2 * w; t = math.sin(math.pi * u) ** .45 if 0 < u < 1 else 0; H = h * t * (1 + .5 * f(x * .9, k * 5)); q = 1.1 * f(x * .6, k * 3 + 1); row = [(y + .9 + q, z - 2.6), (y + .55 + q + .2 * f(x * 2, 8), z - 1.5), (y + .25 + q, z - 1.42), (y + .3 + q + .2 * f(x * 2, 9), z - .7), (y + .02 + q, z - .62)]
            for j in range(1, 5): row += [(y + q - .3 * j + .18 * f(x * 2, j), z + H * j / 4 - .02), (y + q - .3 * j - .22, z + H * j / 4 + .05)]
            row += [(y + q - 3.4, z + H + .5)]; X.append([(x, a, b) for a, b in row]); C.append([beds(b * 1.2, k * 3, -99) * (1 + .18 * f(x * 1.6, b * 2)) * (1.08 if m % 2 == 0 else .92) if m < len(row) - 1 else hexc('#7f8660') for m, (a, b) in enumerate(row)])
        S.grid(np.array(X)[::-1], np.array(C)[::-1])
    for k in range((16, 8, 4)[lod]):
        y = R.uniform(-9, 5); x = R.uniform(-11, 11); r = R.uniform(.6, 1.15) * (1, 1.1, 1.4)[lod]; z = -(y - 1) * .6; S.blob((x, y, z + r * .35), (r * 1.1, r, r * 1.05), R.choice(('#6c7a55', '#7d8a64', '#8a9474', '#5f6e4c')), (8, 6, 5)[lod], (4, 3, 2)[lod], k, .28)
        if lod == 0 and k % 2: [S.blob((x + r * .7 * math.cos(a), y + r * .65 * math.sin(a), z + r * 1.15), .15, ('#d98fa2', '#e0b0a0', '#d8934a')[k % 3], 5, 3, 1, .1) for a in (.4, 1.7, 2.9, 4.6)]
    return S
def rockgranietb(lod): S = Soup(); boulders(S, [(0, -1, 4.2, 4.6), (4.8, 0, 2.6, 2.6), (-4.6, -.4, 3, 3.1), (2.4, 2.6, 1.3, 1), (-2.2, 2.9, 1.6, 1.2), (7.6, 1, 1.2, .9)], lod, 2); return S
def rockstacksee(lod):
    """A granite cove: great rounded boulders in the sea, white water round their feet. 46 m along x; stands at sea level."""
    S = Soup(); L = [(0, 0, 8, 9), (12, 3, 6, 6), (-12, 2, 6.5, 7), (19, -2, 4, 3.6), (-20, 4, 4.5, 4), (6, 9, 3.6, 3), (-5, 10, 3, 2.4), (25, 6, 2.4, 1.6)]; n = (16, 12, 8)[lod]; f = noise(5)
    for x, y, r, h in L:
        A = [math.tau * k / n for k in range(n + 1)]; q = lambda a, t: (x + math.cos(a) * r * t * 1.15, y + math.sin(a) * r * t * .95, .16)
        for a, b in zip(A, A[1:]): S.face([q(a, .8), q(a, 1.25 + .22 * f(a * 3 + x, 1) + .0), q(b, 1.25 + .22 * f(b * 3 + x, 1)), q(b, .8)], '#eef4f2', out=(0, 0, 1))
    boulders(S, L, lod, 3, '#4f4d48'); return S


def peakrock(lod):
    """The Sentinel: a steep horn of layered rock on an apron of fynbos, 331 m, its sheer side to the sea (+y)."""
    S = Soup(); f, g = noise(41, 9), noise(42, 9); n, m = 44, 20; X = np.zeros((n + 1, m + 1, 3)); C = np.zeros_like(X); T = [0, .03, .08, .13, .17, .2, .24, .27, .31, .34, .38, .42, .47, .53, .6, .67, .74, .81, .88, .94, 1]
    def prof(t, sea): P = [(0, 331), (.07, 325), (.14, 305), (.22, 262 if sea else 268), (.3, 186 if sea else 214), (.38, 108 if sea else 160), (.5, 70 if sea else 112), (.66, 38 if sea else 66), (.84, 12 if sea else 26), (1, -22)]; return float(np.interp(t, *zip(*P)))
    for i in range(n + 1):
        a = -math.tau * (i % n) / n; s = .5 + .5 * math.sin(a); R_ = 430 + 60 * math.cos(2 * a) + 90 * f(math.cos(a) * 2.2, math.sin(a) * 2.2)
        for j, t in enumerate(T):
            rib = f(math.cos(a) * 7, math.sin(a) * 7 + t * 2); z = prof(t, True) * s + prof(t, False) * (1 - s); z += 26 * rib * math.sin(math.pi * min(1, t * 1.15)); z = z + 7 * math.sin(z * .16) * (1 - min(1, t * 1.6)); r = R_ * t * (1 + .1 * rib)
            X[i, j] = (math.cos(a) * r + 55 * (1 - t) ** 2, math.sin(a) * r * .86, z); steep = 1 - min(1, max(0, (t - .38 - .2 * rib - .08 * s) / .12)); rock = beds(z * .075, 2, 0) * (1 + .22 * rib); veg = hexc('#7d8a62') * (1 + .2 * g(math.cos(a) * 5, t * 9))
            C[i, j] = rock * steep + veg * (1 - steep) if t < .93 else GRAN[i % 4]
            if .02 < t < .12: C[i, j] = C[i, j] * .6 + hexc('#8a9068') * .4
    S.grid(X[::-1], C[::-1], False); return S


def apostel(sd, W, H):
    """A buttress of the Twelve Apostles: cliffs in steps with green ledges between, a blunt summit, gullies either side; +y its prow."""
    S = Soup(); f = noise(sd, 9); n = 40; T = [0, .18, .3, .34, .38, .41, .46, .5, .54, .57, .62, .66, .7, .74, .8, .9, 1]; P = [(0, 1), (.34, .95), (.41, .72), (.5, .66), (.57, .4), (.66, .33), (.74, .12), (.86, .02), (1, -.4)]; X = np.zeros((n + 1, len(T), 3)); C = np.zeros_like(X)
    for i in range(n + 1):
        a = -math.tau * (i % n) / n; c, q = math.cos(a), math.sin(a); R_ = W * (1 + .22 * f(c * 2.6, q * 2.6) + .16 * math.cos(3 * a + sd))
        for j, t in enumerate(T):
            g = f(c * 8, q * 8 + t * 2); z = H * float(np.interp(t + .05 * g, *zip(*P))) + 10 * f(c * 4 * t, q * 4 * t + 3); r = R_ * t * (1 + .12 * g); X[i, j] = (c * r, q * r * (1.25 if q > 0 else 1.7), z); k = float(np.interp(t + .05 * g, (0, .3, .35, .42, .45, .49, .52, .58, .61, .65, .68, .75, .8, 1), (.2, .3, 1, 1, .3, .25, 1, 1, .2, .2, 1, 1, .1, 0)))
            C[i, j] = beds(z * .06, sd, -99) * (1 + .25 * g) * k + hexc('#7c8568') * (1 + .12 * f(c * 5, t * 9)) * (1 - k)
    S.grid(X[::-1], C[::-1], False); return S
def apostelpeaka(l): return apostel(52, 265, 300)
def apostelpeakb(l): return apostel(67, 235, 330)


def speelplek(lod):
    """The playground on the promenade: swings, a slide from a little tower, a climbing dome, children, 14 m along x."""
    S = Soup(); R, B, Y = '#c8503e', '#3f7f9a', '#e0b24a'; S.box(-7, 7, -2.6, 2.6, -.8, .05, '#a8a088', 0, '#c0a88e')
    def rod(a, b, r, c):
        d = np.array(b, float) - a; l = np.linalg.norm(d); d /= l; u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); A = [math.tau * k / 4 for k in range(5)]; o = lambda p, q: np.array(p, float) + (u * math.cos(q) + v * math.sin(q)) * r
        [S.both([o(a, p), o(a, q), o(b, q), o(b, p)], c) for p, q in zip(A, A[1:])]
    for x in (-6.2, -2.6): [rod((x, s * .9, 0), (x, 0, 2.5), .06, B) for s in (-1, 1)]
    rod((-6.2, 0, 2.5), (-2.6, 0, 2.5), .06, B); [(rod((x + t, k, .6), (x + t, 0, 2.5), .02, '#55585a'), S.box(x - .25, x + .25, k - .1, k + .1, .55, .62, R)) for x, k in ((-5.3, .5), (-3.6, -.4)) for t in (-.22, .22)]
    for x in (-.6, .6): [rod((x, y, 0), (x, y, 3), .07, Y) for y in (-.6, .6)]
    S.box(-.7, .7, -.7, .7, 1.4, 1.5, B); [S.face(p, R, 0, (0, 0, 1)) for p in ([(-.9, -.9, 2.9), (.9, -.9, 2.9), (0, 0, 3.9)], [(.9, -.9, 2.9), (.9, .9, 2.9), (0, 0, 3.9)], [(.9, .9, 2.9), (-.9, .9, 2.9), (0, 0, 3.9)], [(-.9, .9, 2.9), (-.9, -.9, 2.9), (0, 0, 3.9)])]; S.both([(.7, -.35, 1.5), (.7, .35, 1.5), (3.0, .35, .25), (3.0, -.35, .25)], Y)
    A = [math.tau * k / 8 for k in range(8)]; Z = lambda a, e: (5 + 1.7 * math.cos(a) * math.cos(e), 1.7 * math.sin(a) * math.cos(e), 1.8 * math.sin(e) + .05)
    if lod < 2: [(rod(Z(a, e0), Z(a, e1), .035, R), rod(Z(a, e1), Z(a + math.tau / 8, e1), .035, R)) for a in A for e0, e1 in ((0, .6), (.6, 1.15))]
    [person(S, x, y, z, c, 5, True) for x, y, z, c in ((1.6, 1.6, 0, '#e8e2d4'), (-1.6, 1.5, 0, R), (5, .3, .9, B), (-5.3, .5, .45, Y), (0, 0, 1.5, '#6f9a7a'), (3.6, -1.6, 0, '#d0708a'))]; return S


def tolhekarch(lod):
    """The toll gate (x along the road, the road 7.6 m clear): a low curved roof on stone piers over the road, a cabin each side, the booms up."""
    S = Soup(); n = (10, 6, 3)[lod]; W = [(y, 6.6 + .9 * math.cos(y / 8.2 * 1.35)) for y in np.linspace(-8.2, 8.2, n + 1)]
    for (a, za), (b, zb) in zip(W, W[1:]): S.face([(-5.5, a, za), (5.5, a, za), (5.5, b, zb), (-5.5, b, zb)], '#8f9a98', SLATE, (0, 0, 1)); S.face([(-5.5, a, za - .35), (5.5, a, za - .35), (5.5, b, zb - .35), (-5.5, b, zb - .35)], '#c9b28c', TIMBER, (0, 0, -1)); [S.face([(x, a, za - .35), (x, b, zb - .35), (x, b, zb), (x, a, za)], WIT, 0, (x, 0, 0)) for x in (-5.5, 5.5)]
    for s in (-1, 1):
        S.box(-5.5, 5.5, *sorted((s * 8.2, s * 8.05)), 6.6, 7, WIT)
        for x in (-4.2, 4.2): S.box(x - .5, x + .5, *sorted((s * 5.3, s * 6.5)), -1.2, 3.2, '#a39a88', RUBBLE); S.box(x - .16, x + .16, *sorted((s * 5.7, s * 6.1)), 3.2, 7.1, '#6f5a44', TIMBER)
        S.box(-2, 2, *sorted((s * 5.3, s * 7.4)), -1.2, 1.05, '#a39a88', RUBBLE); S.box(-1.95, 1.95, *sorted((s * 5.36, s * 7.35)), 1.05, 2.5, GLASS); S.box(-2.15, 2.15, *sorted((s * 5.1, s * 7.6)), 2.5, 2.75, WIT)
        for x in (-1.95, -.65, .65, 1.9): S.box(x - .05, x + .05, *sorted((s * 5.3, s * 5.36)), 1.05, 2.5, WIT)
        S.box(2.6, 2.9, *sorted((s * 5.2, s * 5.5)), 0, 1.1, '#e0b22e')
        for k in range(6): S.box(2.7, 2.82, *sorted((s * (5.3 - .12 * k), s * (5.42 - .12 * k))), 1.1 + .62 * k, 1.1 + .62 * (k + 1), ('#c23a2a', WIT)[k % 2])
    return S


def rockfort(lod):
    """The blockhouse of the East Fort: thick rubble walls without a roof, loopholes, one corner fallen; a gun on its carriage before it."""
    S = Soup(); C = ['#a89d8a', '#9a8f7c', '#b5aa96']; R = random.Random(4); h = lambda t: 4.2 - 2.2 * max(0, math.sin(t * 1.1 + .6)) ** 6 + R.uniform(-.08, .08); Q = [(-4.5, -4), (4.5, -4), (4.5, 4), (-4.5, 4)]; n = (7, 5, 2)[lod]; t = 0
    for k, (a, b) in enumerate(zip(Q, Q[1:] + Q[:1])):
        for i in range(n):
            p = [a[d] + (b[d] - a[d]) * i / n for d in (0, 1)]; q = [a[d] + (b[d] - a[d]) * (i + 1) / n for d in (0, 1)]; H = h(t); t += .28; lo = (2.4 if k == 2 and i == n // 2 else -1.5); x = sorted((p[0], q[0])); y = sorted((p[1], q[1]))
            S.box(x[0] - .45 * (x[1] - x[0] < .1), x[1] + .45 * (x[1] - x[0] < .1), y[0] - .45 * (y[1] - y[0] < .1), y[1] + .45 * (y[1] - y[0] < .1), lo, max(H, lo + .8), C[0], RUBBLE)
            if i % 2 == 0 and lo < 0 and lod < 2: m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); ox, oy = (0, math.copysign(.46, m[1])) if abs(x[1] - x[0]) > .1 else (math.copysign(.46, m[0]), 0); S.box(m[0] + ox - (.14 if oy else .02), m[0] + ox + (.14 if oy else .02), m[1] + oy - (.02 if oy else .14), m[1] + oy + (.02 if oy else .14), 1.2, 2.2, DARK)
    for x in (6.5,):   # the gun
        S.box(x - .45, x + .45, 2.4, 4.4, .2, .75, '#5e4a38', TIMBER)
        for k in range(5): S.cyl(x, 0, 0, .01, .01, .01, DARK, 3)
        for a, b, r0, r1 in ((2.2, 3.6, .3, .24), (3.6, 5.2, .22, .16)):
            A = [math.tau * k / 8 for k in range(9)]; [S.face([(x + math.cos(p) * r0, a, 1.05 + math.sin(p) * r0), (x + math.cos(q) * r0, a, 1.05 + math.sin(q) * r0), (x + math.cos(q) * r1, b, 1.15 + math.sin(q) * r1), (x + math.cos(p) * r1, b, 1.15 + math.sin(p) * r1)], '#3c4242', 0, (math.cos((p + q) / 2), 0, math.sin((p + q) / 2))) for p, q in zip(A, A[1:])]
    for k in range((8, 4, 2)[lod]): S.blob((R.uniform(-5, 6), 4.8 + R.uniform(0, 1.6), 0), R.uniform(.25, .6), C[k % 3], 6, 3, k, .3)
    return S


def rockluiperd(lod):
    """The bronze leopard, crouched on its boulder and looking out over the bay (+x its head)."""
    S = Soup(); boulders(S, [(0, 0, 3.7, 2.55), (3.4, .8, 1.5, 1), (-3.2, .9, 1.4, .8)], lod, 5); B = '#948a62'; D = '#7a7252'; z = 3.0; q = 1.7; n, m = (8, 6, 5)[lod], (4, 3, 2)[lod]; b = lambda x, y, h, r, c=B: S.blob((x * q, y * q, z + h * q), tuple(v * q for v in r), c, n, m, 1, .03)
    b(0, 0, .35, (.95, .3, .33)); b(.75, 0, .5, (.42, .28, .36)); b(-.75, 0, .4, (.45, .33, .4)); b(1.35, 0, .78, (.28, .22, .23)); b(1.58, 0, .7, (.15, .13, .11), D); [b(1.25, s * .15, 1.0, (.06, .05, .09), D) for s in (-1, 1)]
    for s in (-1, 1): b(1.1, s * .2, .05, (.5, .1, .12), D); b(-.6, s * .32, .12, (.36, .12, .2), D)
    for k in range(6): b(-1.15 - .16 * k, .03 * k, .25 - .09 * k, (.14, .07, .07), D)
    return S


# ---------------------------------------------------------------- built
def person(S, x, y, z, c, n=5, sit=False): h = -.35 if sit else 0; S.cyl(x, y, z, z + .8 + h, .16, .15, '#3a3f46', n); S.cyl(x, y, z + .8 + h, z + 1.4 + h, .22, .17, c, n); S.blob((x, y, z + 1.58 + h), .13, ('#7a4f34', '#c99a78', '#a8744f')[int(abs(x * 7)) % 3], n, 3, 1, 0)
def brolly(S, x, y, z, c, r=1.35, n=8):
    S.cyl(x, y, z, z + 2.4, .035, .035, WIT, 4, False); A = [math.tau * (k + .5) / n for k in range(n + 1)]
    for a, b in zip(A, A[1:]): p = [(x + math.cos(q) * r, y + math.sin(q) * r, z + 2.15) for q in (a, b)]; S.both([p[0], p[1], (x, y, z + 2.7)], c)
def panes(S, G, x0, x1, y, z0, z1, k, sd=0, frame=DARK, s=1):
    """A wall of glass, k panes; every third one lit."""
    for i in range(k):
        a, b = x0 + (x1 - x0) * i / k + .05, x0 + (x1 - x0) * (i + 1) / k - .05; lit = G is not None and (i * 5 + sd) % 4 == 0
        (G if lit else S).face([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], LIT if lit else ('#48626c', GLASS, '#567480')[(i + sd) % 3], 0, (0, s, 0))
    S.box(x0 - .06, x1 + .06, *sorted((y - s * .02, y - s * .12)), z0 - .08, z1 + .08, frame, 0, skip='u')


def drive(S, x0, x1, y0, y1): z = -.55; S.face([(x0, y0, .03), (x1, y0, .03), (x1, y1, z), (x0, y1, z)], '#a39d90', SLABS, (0, 0, 1)); [S.face([(x, y0, .03), (x, y1, z), (x, y1, z - .8), (x, y0, -1.4)], '#8a8a6a', 0, (x - (x0 + x1) / 2, 0, 0)) for x in (x0, x1)]   # (down to the verge)
def villa(lod, sd, W, C, T, slat):
    """A house on the Atlantic slope: garage and gate at the street, terraces of glass stepped back above it, a pool's edge, plants spilling over."""
    S, G = Soup(), (Soup() if lod == 0 else None); R = random.Random(sd); k = (5, 4, 2)[lod]; L = []
    S.box(-W / 2, W / 2, -7, 5, -3, 3, C, PLASTER, '#b9b2a4'); S.box(-W / 2 - .2, W / 2 + .2, 4.9, 5.25, -3, 3.9, T, RUBBLE); gx = -W / 2 + 3.2; S.box(gx - 2.6, gx + 2.6, 5.25, 5.3, 0, 2.7, WIT_D); gate(S, gx - 2.4, gx + 2.4, .03, 2.5, 5.33, slat, (12, 8, 1)[lod], lod < 2); gate(S, W / 2 - 3, W / 2 - 1.9, .03, 2.35, 5.3, slat, (4, 2, 1)[lod], False); S.box(W / 2 - 3.6, W / 2 - 1.3, 5.2, 6.1, 2.6, 2.75, WIT)
    drive(S, gx - 2.7, gx + 2.7, 5.2, 10); drive(S, W / 2 - 3.1, W / 2 - 1.8, 5.2, 10)   # the drive and the path to the road
    for f, (a, b, y) in enumerate(((-W / 2 + .6, W / 2 - 2.4, 2.4), (-W / 2 + 3.2, W / 2 - .4, .2))[:2]):
        z = 3 + 3.2 * f; S.box(a, b, -7, y, z, z + 3.1, (C, WIT)[f], PLASTER); S.box(a - .5, b + .5, -7, y + 2.1, z + 3.1, z + 3.35, WIT, PLASTER); q = a + (b - a) * (.3 if f else .0); panes(S, G, q + .4, b - .4, y + .06, z + .15, z + 2.75, k, sd + f)
        f and S.box(a + .2, q + .1, y, y + .1, z, z + 3.1, slat, TIMBER); S.box(a - .2, b + .2, y + 1.95, y + 2.0, z + 3.35 if f else z, z + (4.3 if f else .95), '#b9d0d2'); S.box(a, a + .25, y, y + 2, z, z + 3.1, C)
    S.box(W / 2 - 6.4, W / 2 - .6, 3.1, 4.8, 3, 3.15, '#57aeb8') if sd % 2 else [brolly(S, -W / 2 + 3 + 3 * i, 3.9, 3, (WIT, '#e0b25a')[i % 2]) for i in range(2)]
    for i in range((9, 5, 2)[lod]): x = -W / 2 + .5 + W * i / (9, 5, 2)[lod]; S.blob((x, 4.95, 3.7), (.8, .45, .5), R.choice((GREEN, '#7a8a54', '#b8487c' if sd % 2 == 0 else GREEN_D, GREEN)), 6, 3, i, .3)
    return S, G
def villaa(l): return villa(l, 1, 15, '#efebe2', '#a59c8c', '#7a6c5c')
def villab(l): return villa(l, 2, 13, '#d9d4c8', '#8f887a', '#625a52')
def villac(l): return villa(l, 3, 17, '#f4f1ea', '#b9ae9a', '#8c7d6a')


def tree(S, x, y, h, r, c, lod, sd): S.cyl(x, y, -1, h * .6, .16, .11, '#6f5f50', (6, 4, 3)[lod], False); [S.blob((x + r * .5 * math.cos(k * 2.1 + sd), y + r * .4 * math.sin(k * 2.1 + sd), h * .72 + .35 * r * (k == 2)), (r * .8, r * .8, r * .62), hexc(c) * (1 + .07 * (k - 1)), (8, 6, 5)[lod], (4, 3, 2)[lod], k + sd, .22) for k in range((3, 2, 1)[lod])]
def gate(S, x0, x1, z0, z1, y, c, n, rail=True):
    """Upright boards between posts, two rails across them."""
    w = (x1 - x0) / n; [S.box(x0 + w * k + .02, x0 + w * (k + 1) - .02, y - .04, y + .04, z0, z1 + .1 * math.sin(math.pi * (k + .5) / n), hexc(c) * (1, .88, .95)[k % 3]) for k in range(n)]
    if rail: [S.box(x0, x1, y + .04, y + .09, z, z + .13, hexc(c) * .72) for z in (z0 + .35, z1 - .45)]
def tuinmuur(lod, b=0):
    """12 m of garden front at the road: a gate and its drive, lamps, a wall with a creeper in many small tufts (or a low stone wall under a hedge), trees and shrubs behind."""
    S, G = Soup(), (Soup() if lod == 0 else None); C, K = (('#e6e0d4', PLASTER), ('#a39d90', RUBBLE), ('#cdb594', PLASTER))[b]; H = (1.75, 1.0, 1.35)[b]; R = random.Random(8 + b)
    for x0, x1 in ((-6.05, 1.1), (4.9, 6.05)): S.box(x0, x1, -.2, .2, -1.6, H, C, K); S.box(x0, x1, -.27, .27, H, H + .1, WIT_D if not b else '#b5afa2')
    for x in (1.1, 4.9): S.box(x - .28, x + .28, -.3, .3, -1.6, 2.2, C, K); S.box(x - .34, x + .34, -.36, .36, 2.2, 2.32, WIT_D); (G or S).box(x - .1, x + .1, -.1, .1, 2.32, 2.55, LIT)
    gate(S, 1.4, 4.6, .08, 1.75, 0, ('#85705a', '#56605c', '#5f7f80')[b], (11, 4, 1)[lod], lod < 1); drive(S, 1.3, 4.7, .1, 2.3)
    if b == 2:   # (a low ochre wall, a screen of grey slats on it, two thin cypresses)
        for k in range((14, 7, 1)[lod]): n = (14, 7, 1)[lod]; S.box(-5.9 + 6.9 * k / n, -5.9 + 6.9 * (k + .7) / n, -.05, .05, H + .1, H + .95, '#8d8a80')
        for x, h in ((-4.9, 5.4), (-1.6, 4.6)): S.blob((x, -1.5, 1.4), (.62, .62, h - 1.4), '#4f6148', (8, 6, 5)[lod], (5, 3, 2)[lod], 4, .08)
    elif b:
        for k in range((9, 4, 2)[lod]): n = (9, 4, 2)[lod]; x = -5.9 + 6.8 * (k + .5) / n; S.blob((x, -.45, 1.15), (4.2 / n * 1.15, .55, .95 + R.uniform(-.08, .08)), R.choice(('#5f7050', '#6a7b59', '#566649')), (7, 5, 5)[lod], (4, 2, 2)[lod], k, .1)
    else:
        for k in range((24, 7, 3)[lod]):   # (it climbs over the wall in places and hangs down its face)
            x = min(.5, max(-5.4, R.choice((-4.6, -4.2, -1.2, -.6)) + R.gauss(0, .62))); r = R.uniform(.2, .4) * (1, 1.3, 1.8)[lod]; S.blob((x, .12 + R.uniform(-.15, .18), H - abs(R.gauss(0, .42)) + .2), (r * 1.3, r * .8, r), R.choice(('#a8587e', '#b97292', '#93476c', '#c796a6', '#6a7a54', '#5f7050', '#748460')), (6, 4, 4)[lod], (3, 2, 1)[lod], k, .35)
    b < 2 and tree(S, -3.6 if b else -2.2, -3.4, 5.4 if b else 4.4, 1.9, '#62714c' if b else '#73805a', lod, 2 + b); b != 1 and tree(S, 5.3, -5.5, 6.4 if b else 5.6, 2.1 if b else 1.6, '#566549', lod, 5 + b)
    for k in range((5, 0, 0)[lod]): S.blob((-5.2 + 2.6 * k, -1.6 - (k % 2) * .8, .5), (.9, .8, .9 + .3 * (k % 2)), R.choice(('#66764f', '#7c8660', '#8a9070')), 7, 3, k + 9, .25)
    return S, G


def strook(lod, C, T, A, sd):
    """A restaurant on the palm strip: an open front under an awning, a terrace above with umbrellas and people, glass on top."""
    S, G = Soup(), (Soup() if lod == 0 else None); W = 7; k = (6, 5, 3)[lod]; R = random.Random(sd)
    S.box(-W, W, -7, 3.2, -1.5, 4.1, C, PLASTER); S.box(-W, W, 3.2, 6.2, -1.5, .16, '#b3a48e', SLABS); panes(S, G, -W + .5, W - .5, 3.26, .2, 3.2, k, sd, WIT)
    for i in range(6):
        a, b = -W + 14 * i / 6, -W + 14 * (i + 1) / 6; S.face([(a, 3.3, 3.75), (b, 3.3, 3.75), (b, 5.5, 3.0), (a, 5.5, 3.0)], (A, WIT)[i % 2], 0, (0, 0, 1)); S.face([(a, 3.3, 3.72), (b, 3.3, 3.72), (b, 5.5, 2.97), (a, 5.5, 2.97)], WIT_D, 0, (0, 0, -1)); S.both([(a, 5.5, 2.65), (b, 5.5, 2.65), (b, 5.5, 3.0), (a, 5.5, 3.0)], (A, WIT)[i % 2])
    S.box(-W - .1, W + .1, 3.0, 3.35, 4.0, 4.9, WIT, PLASTER); S.box(-W, W, -7, -.6, 4.1, 7.5, (WIT, C)[sd % 2], PLASTER); panes(S, G, -W + .6, W - .6, -.54, 4.2, 7, k, sd + 1); S.box(-W - .3, W + .3, -7, .6, 7.5, 7.8, WIT)
    if sd % 3: S.box(-W + 1, W - (1 if sd % 2 else 5), -7, -2.4, 7.8, 10.9, T, PLASTER); panes(S, G, -W + 1.5, W - (1.5 if sd % 2 else 5.5), -2.34, 8, 10.4, k - 1, sd + 2); S.box(-W + .7, W - (.7 if sd % 2 else 4.7), -7, -1.4, 10.9, 11.15, WIT)
    [brolly(S, -5 + 3.3 * i, 1.4, 4.1, (A, WIT, '#e6c36a')[(i + sd) % 3], 1.4, 8 if lod == 0 else 5) for i in range(4)]; S.box(-3, 3, 3.36, 3.42, 4.15, 4.75, T)
    for i in range((10, 3, 0)[lod]): person(S, -6 + 1.35 * i, 4.4 + .5 * (i % 3), .16, R.choice(('#e8e2d4', '#c25a48', '#4f7f9a', '#e0b84a', '#6f9a7a')), 5, i % 3 > 0); i < 5 and person(S, -5.6 + 2.6 * i, 2.5, 4.1, R.choice(('#f0ece2', '#d0708a', '#3f6f8a')), 5)
    for i in range((5, 3, 0)[lod]): S.cyl(-5.4 + 2.7 * i, 5.1, .16, .9, .4, .4, '#8a6a4a', 6)
    for x in (-6.5, 6.5): S.cyl(x, 5.9, 0, .7, .3, .38, '#b9ae9a', 6); S.blob((x, 5.9, .95), (.5, .5, .6), GREEN, 7, 4, 3, .25)
    return S, G
def strooka(l): return strook(l, '#f0ece2', '#d9c9ae', '#3f7f8f', 1)
def strookb(l): return strook(l, '#e6cfae', '#f0ece2', '#c8604a', 2)
def strookc(l): return strook(l, '#cfdad8', '#f0ece2', '#5f8a5a', 3)


def hiproof(S, x0, x1, y0, y1, z, h, c, o=.6):
    x0 -= o; x1 += o; y0 -= o; y1 += o; d = min(x1 - x0, y1 - y0) / 2; a, b = ((x0 + d, (y0 + y1) / 2, z + h), (x1 - d, (y0 + y1) / 2, z + h)) if x1 - x0 > y1 - y0 else (((x0 + x1) / 2, y0 + d, z + h), ((x0 + x1) / 2, y1 - d, z + h)); P = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    if x1 - x0 > y1 - y0: F = ([P[0], P[1], b, a], [P[1], P[2], b], [P[2], P[3], a, b], [P[3], P[0], a])
    else: F = ([P[0], P[1], a], [P[1], P[2], b, a], [P[2], P[3], b], [P[3], P[0], a, b])
    [S.face(f, c, SLATE) for f in F]; S.face(P[::-1], WIT_D)
def wins(S, G, xs, y, z, w, h, sh=None, sd=0):
    for i, x in enumerate(xs): lit = G is not None and (i + sd) % 3 == 0; S.box(x - w / 2 - .1, x + w / 2 + .1, y, y + .06, z - .1, z + h + .1, WIT); (G if lit else S).face([(x - w / 2, y + .07, z), (x + w / 2, y + .07, z), (x + w / 2, y + .07, z + h), (x - w / 2, y + .07, z + h)], LIT if lit else GLASS, 0, (0, 1, 0)); sh and [S.box(x + s * (w / 2 + .35) - .22, x + s * (w / 2 + .35) + .22, y, y + .08, z, z + h, sh) for s in (-1, 1)]
def hotel(lod, W, F, C, T, V, wings):
    S, G = Soup(), (Soup() if lod == 0 else None); H = 3.3 * F + .6; n = int(W / (3.1 if lod < 2 else 6)); X = lambda a, b, m: [a + (b - a) * (i + .5) / m for i in range(m)]; S.box(-W / 2, W / 2, -6, 5, -2, H, C, PLASTER); hiproof(S, -W / 2, W / 2, -6, 5, H, 3, T)
    for f in range(F): wins(S, G, X(-W / 2 + .5, W / 2 - .5, n), 5, 1 + 3.3 * f, 1.2, 1.7, V if f and not wings else None, f)
    if wings:
        for s in (-1, 0, 1): x = s * (W / 2 - 4); S.box(x - 4, x + 4, 3, 7.4, -2, H + 1, WIT, PLASTER); hiproof(S, x - 4, x + 4, 2, 7.4, H + 1, 2.6, T); [wins(S, G, (x - 2, x + 2) if f else (), 7.4, 1 + 3.3 * f, 1.5, 1.9, None, f + s) for f in range(F)]; S.box(x - 1.7, x + 1.7, 7.4, 7.46, 0, 2.7, GLASS); S.box(x - 2.3, x + 2.3, 7.4, 9, 2.8, 3, WIT)
    S.box(-W / 2, W / 2, 5, 8.2, -2, .25, '#a8734f' if not wings else '#c9beab', SLABS); S.face([(-W / 2 - .2, 5, 3.9), (W / 2 + .2, 5, 3.9), (W / 2 + .2, 8.4, 3.1), (-W / 2 - .2, 8.4, 3.1)], V, 0, (0, 0, 1)); S.face([(-W / 2 - .2, 5, 3.85), (W / 2 + .2, 5, 3.85), (W / 2 + .2, 8.4, 3.05), (-W / 2 - .2, 8.4, 3.05)], WIT_D, 0, (0, 0, -1)); S.box(-W / 2 - .2, W / 2 + .2, 8.35, 8.45, 2.85, 3.15, WIT)
    for x in X(-W / 2, W / 2, (9, 7, 4)[lod]): S.box(x - .08, x + .08, 8.1, 8.26, .2, 3.1, WIT)
    for i, x in enumerate(X(-W / 2 + 1, W / 2 - 1, (6, 4, 0)[lod])): S.cyl(x, 6.6, .25, 1, .45, .45, WIT_D, 6); person(S, x + .8, 6.7, .25, ('#c25a48', '#e8e2d4', '#4f7f9a')[i % 3], 5, True)
    for i in range((10, 6, 3)[lod]): S.blob((-W / 2 + W * (i + .5) / (10, 6, 3)[lod], 8.9, .1), (1.1, .5, .6), (GREEN, '#7a8a54', '#c24a82')[i % 3], 6, 3, i, .3)
    return S, G
def hotela(l): return hotel(l, 24, 2, '#efe6d2', '#7a6a5c', '#4f7f8c', False)
def hotelb(l): return hotel(l, 44, 3, '#f3f0e8', '#75828a', '#dfe2dc', True)


def horse(S, x, y, c, f, down, n):
    ca, sa = math.cos(f), math.sin(f); b = lambda u, v, h, r: S.blob((x + u * ca - v * sa, y + u * sa + v * ca, h), r, c, n, 4, 1, .04); b(0, 0, 1.2, (.75, .75, .36) if abs(sa) < .4 < 0 else (.72, .42, .38)); b(.5, 0, 1.25, (.36, .33, .36)); b(-.5, 0, 1.25, (.38, .34, .38))
    for u in (-.55, .5):
        for v in (-.16, .16): S.cyl(x + u * ca - v * sa, y + u * sa + v * ca, -.1, 1.1, .05, .1, c, 4, False)
    P = ((.75, 1.35), (1.0, 1.05), (1.2, .6), (1.35, .25)) if down else ((.75, 1.5), (.9, 1.75), (1.02, 1.98), (1.25, 1.95)); [b(u, 0, h, (r, r * .7, r * 1.2)) for (u, h), r in zip(P, (.24, .2, .17, .15))]; S.cyl(x - .9 * ca, y - .9 * sa, .6, 1.35, .05, .07, '#3a3230', 4, False)
def perdekamp(lod, horses=True):
    """12 m of white paddock fence; two horses behind it."""
    S = Soup(); [S.box(x - .07, x + .07, -.07, .07, -.6, 1.4, WIT, skip='u') for x in ((-6, -3, 0, 3) if lod < 2 else (-6, 0))]; [S.box(-6.05, 6.05, -.03, .03, z, z + .14, WIT, skip='lr') for z in ((.4, .8, 1.2) if lod < 2 else (.8, 1.2))]
    if horses and lod < 2: n = (8, 6)[lod]; horse(S, -2, -3.2, '#7a5238', .3, True, n); horse(S, 2.4, -5, '#b8ab98', 2.6, False, n)
    return S
def perdekampb(l): return perdekamp(l, False)


def kramat(lod):
    S = Soup(); S.box(-4, 4, -4, 4, -2.5, 4.2, WIT, PLASTER); S.box(-4.3, 4.3, -4.3, 4.3, 4.2, 4.6, WIT_D); [S.box(x - .3, x + .3, y - .3, y + .3, 4.6, 5.5, WIT) for x in (-4, 4) for y in (-4, 4)]; n = (14, 10, 7)[lod]; S.cyl(0, 0, 4.6, 5.3, 2.9, 2.9, WIT, n); S.blob((0, 0, 5.3), (2.9, 2.9, 2.9), '#4f8a68', n, 6 if lod < 2 else 3, 1, 0); S.cyl(0, 0, 8, 9.4, .08, .03, '#c9a64a', 4)
    for x in (-2.4, 0, 2.4): z = 0 if x == 0 else 1; S.box(x - .6, x + .6, 4, 4.06, z, 3, '#4f7a62' if x == 0 else GLASS)
    for s in (-1, 1): S.box(*sorted((s * 1.4, s * 8)), 7.4, 7.7, -2.5, 1.1, WIT, PLASTER); S.box(s * 1.4 - .25, s * 1.4 + .25, 7.2, 7.9, -2.5, 1.7, WIT)
    return S


def palmrock(lod):
    """A tall full palm: a thick ringed trunk with its skirt, long arching fronds."""
    S = Soup(); H = 11; n = (7, 5, 4)[lod]; m = (4, 2, 1)[lod]; [S.cyl(0, 0, H * k / m - .4 * (k == 0), H * (k + 1) / m, .36 - .025 * k, .33 - .025 * k, ('#8d7a64', '#7f6d58')[k % 2], n, False) for k in range(m)]; S.blob((0, 0, H + .05), (.75, .75, .95), '#8f7a4c', n + 1, 3, 2, .12); F = (24, 15, 9)[lod]; sg = (4, 3, 2)[lod]
    for k in range(F):
        a = k * 2.399; lift = 1.25 - 1.75 * ((k + .5) / F); R_ = 3.9; P = []
        for j in range(sg + 1): t = j / sg; r = R_ * (t * math.cos(lift * .75)); P.append((r, H + .6 + R_ * t * math.sin(lift) - 1.9 * t * t * (1.15 - .35 * lift)))
        c = [hexc(q) for q in ('#6d8a4a', '#7c9855', '#5d7a42')][k % 3]; ca, sa = math.cos(a), math.sin(a); w = [.12, .52, .5, .34, .05] if sg == 4 else [.14, .6, .45, .05] if sg == 3 else [.2, .8, .1]
        for j in range(sg):
            for s in (-1, 1): q = [(P[j][0], 0, P[j][1]), (P[j + 1][0], 0, P[j + 1][1]), (P[j + 1][0], s * w[j + 1], P[j + 1][1] - w[j + 1] * .55), (P[j][0], s * w[j], P[j][1] - w[j] * .55)]; S.both([(x * ca - y * sa, x * sa + y * ca, z) for x, y, z in q], c * (1.05 if s > 0 else .93))
    return S


def paviljoen(lod):
    """The sea-water pool on the promenade: blue water in white surrounds, a white tiered pavilion with blue doors, umbrellas."""
    S = Soup(); S.box(-24, 24, -12, 10, -4, .5, '#d9d3c4', SLABS, '#cfc8b8'); S.box(-20, 8, -9, 4, .5, .56, '#4fb3c4'); [S.box(-20, 8, y - .05, y + .05, .56, .58, '#e8f2f0') for y in (-6.4, -3.8, -1.2, 1.4)]; S.box(11, 21, -8, 2, .5, .56, '#6cc3cc')
    for i in range(3): S.box(-24, 24, 5 + 1.2 * i, 10, .5 + .5 * i, 1.0 + .5 * i, WIT_D)
    S.box(-12, 12, 10, 15, -4, 5, WIT, PLASTER); S.box(-13, 13, 9, 15.6, 5, 5.35, WIT); [S.box(x - .9, x + .9, 15, 15.06, 0, 2.6, ('#3f8fa8', '#e0b25a')[k % 2]) for k, x in enumerate((-10, -6, -2, 2, 6, 10))]; S.box(-12, 12, 15.0, 15.05, 3.3, 4.3, '#58a6b8')
    for s in (-1, 1): S.box(*sorted((s * 12, s * 24)), 14.6, 15, -4, 2, WIT, PLASTER)
    [brolly(S, x, 6.2, 1, c, 1.5, 6) for x, c in ((-18, '#e0b25a'), (-14, WIT), (-10, '#4f93a8'), (14, '#d0604a'), (18, WIT))]; [person(S, x, 4.6, .5, c) for x, c in ((-16, '#d0604a'), (-9, '#3f6f8a'), (-3, '#e0b84a'), (3, '#f0ece2'), (9.6, '#5f9a7a'))] if lod < 2 else None
    return S


def havenpier(lod):
    """The harbour under the Sentinel: a rock mole, a quay with sheds in faded colours, a wood of masts. One level; 300 m along x, at sea level."""
    S = Soup(); R = random.Random(6); S.box(-150, 110, -9, 9, -6, 3.2, '#a39c8f', 0, '#b3ab9c'); S.box(96, 112, -9, 70, -6, 3, '#a39c8f', 0, '#b3ab9c')
    for k in range(44): x = -150 + 6 * k; S.blob((x, -10 + R.uniform(-1, 1), 0), (4.2, 4, 3.4), R.choice(GRAN), 7, 3, k, .2)
    for k, (x, w, h, c, t) in enumerate(((-130, 24, 9, '#e6e0d2', '#8a4f3e'), (-98, 30, 11, '#9fb8bd', '#75828a'), (-62, 22, 8, '#e0c48e', '#7a6a5c'), (-30, 34, 12, '#f0ece2', '#4f7f8c'), (14, 24, 9, '#c98f74', '#8f9896'), (52, 20, 8, '#e6e0d2', '#8a4f3e'))): S.box(x - w / 2, x + w / 2, -5, 7, 3, 3 + h * .7, c); hiproof(S, x - w / 2, x + w / 2, -5, 7, 3 + h * .7, h * .45, t); [S.box(u - 1.6, u + 1.6, 7, 7.1, 3.2, 6.8, '#4a5a60') for u in np.arange(x - w / 2 + 3, x + w / 2 - 2, 6)]
    for k in range(26):
        x = -140 + 9.2 * k; y = 18 + (k % 3) * 11; c = ('#b9432e', '#2f7a86', WIT, '#e0b22e', '#3a5f86')[k % 5]; L = R.uniform(5, 8); S.box(x - 1.7, x + 1.7, y - L, y + L * .6, -1, 1.5, c, 0, WIT_D); S.face([(x - 1.7, y + L * .6, 1.5), (x + 1.7, y + L * .6, 1.5), (x, y + L, 2.1)], WIT_D, 0, (0, 0, 1)); [S.face([(x + s * 1.7, y + L * .6, -1), (x, y + L, -1), (x, y + L, 2.1), (x + s * 1.7, y + L * .6, 1.5)], c, 0, (s, .5, 0)) for s in (-1, 1)]; S.box(x - 1.1, x + 1.1, y - L * .6, y, 1.5, 3.8, WIT); S.box(x - .14, x + .14, y - .1, y + .18, 1.5, R.uniform(9, 14), '#d8d4c8')
    return S


ONE = {'apostelpeaka', 'apostelpeakb', 'peakrock', 'havenpier'}
TWO = {'rockstacksee', 'speelplek', 'tolhekarch', 'rockfort', 'rockluiperd', 'strooka', 'strookb', 'strookc', 'hotela', 'hotelb', 'kramat', 'paviljoen'}   # (one near level, one far)
MODELS = [rockkransa, rockkransb, rockgala, rockgalb, rockhanga, rockbank, rockgranietb, rockstacksee, peakrock, apostelpeaka, apostelpeakb, speelplek, tolhekarch, rockfort, rockluiperd, perdekamp, perdekampb, villaa, villab, villac, tuinmuur, strooka, strookb, strookc, hotela, hotelb, kramat, palmrock, paviljoen, havenpier]
def tuinmuurb(l): return tuinmuur(l, 1)
def tuinmuurc(l): return tuinmuur(l, 2)
MODELS += [tuinmuurb, tuinmuurc]


def main():
    out = {'format': 'bikefree-scenery-1', 'positionScale': 50, 'note': "Chapman's Peak — tools/blender/kaap/chapdrive.py", 'assets': {}}; A = out['assets']
    for f in MODELS:
        n = f'za_{f.__name__}'; row = []
        for l, want in enumerate((0,) if f.__name__ in ONE else (0, 2) if f.__name__ in TWO else (0, 1, 2)):
            r = f(want); s, g = r if isinstance(r, tuple) else (r, None); A[n if l == 0 else f'{n}-lod{l}'] = s.pack(); row.append(len(s.P) // 3)
            if g is not None and g.P: A[f'{n}-glow'] = g.pack(); row.append(f'glow {len(g.P) // 3}')
        print(n, *row)
    json.dump(out, open(OUT, 'w'), separators=(',', ':'))
    import os; print(os.path.getsize(OUT) / 1e6, 'MB')


if __name__ == '__main__': main()
