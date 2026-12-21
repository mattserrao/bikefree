"""The Sahara's own kit for the road to Merzouga (models/maghreb/sahara.json): the Erg Chebbi's dunes, the black stone desert, and Rissani's arcades.
[route polish, 18 Dec 2026] (owner: the route was "poor" twice: flat brown ground, dunes like orange slabs, no town)

  Sand     ma_dunestar, ma_dunestarb (star dunes: three and four arms from one summit, 100 m high at scale 1), ma_duneridge, ma_duneridgeb (long winding crests, 36 m),
           ma_dunebarkhan (a crescent, 7 m, with ripples: by the road, small ones on the verge)
  Stone    ma_pierres (a pavement of dark desert-varnished stones), ma_dalle (a low broken ledge), ma_gara (a table hill), ma_khettara (the spoil rings of an old water gallery)
  Built    ma_souk (24 m of arcades with shops), ma_dar, ma_darh (a low and a tall earth house), ma_mur (12 m of worn earth wall), ma_haima (a white camp under the dunes), ma_ruine (what is left of a ksar),
           ma_chateau (a desert water tower)

The sand and stone are plain numpy meshes with smooth normals on each side of a sharp crest; the buildings use maghreb.py's helpers.
    python3 tools/blender/maghreb/sahara.py        (a Python with the Blender module, as maghreb.py)
"""
import base64, json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = 'models/maghreb/sahara.json'
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
CREAM, GOLD, DEEP, LEE, LEE_D = map(hexc, ('#dba878', '#cb9260', '#b87f52', '#b07848', '#9c683e'))


class Soup:
    """Triangles with a normal and a colour a corner, in Blender's axes (Z up); written as three's (Y up)."""
    def __init__(s): s.P, s.N, s.C = [], [], []
    def tri(s, p, n, c): s.P += list(p); s.N += list(n); s.C += list(c)
    def grid(s, X, C, flip=False):
        """A sheet of (i, j, 3) points, smooth inside."""
        du = np.gradient(X, axis=0); dv = np.gradient(X, axis=1); N = np.cross(du, dv); L = np.linalg.norm(N, axis=2, keepdims=True); N = np.where(L > 1e-9, N / np.maximum(L, 1e-9), [0, 0, 1])
        up = N[..., 2:3] < 0; N = np.where(up, -N, N)
        for i in range(X.shape[0] - 1):
            for j in range(X.shape[1] - 1):
                a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
                for t in ((a, b, c), (a, c, d)):
                    p = [X[q] for q in t]; f = np.cross(p[1] - p[0], p[2] - p[0]); A = np.linalg.norm(f)
                    if A < 1e-6: continue
                    if f[2] < 0: t = (t[0], t[2], t[1])
                    s.tri([X[q] for q in t], [N[q] for q in t], [C[q] for q in t])
    def face(s, pts, c, out=None):
        """A flat polygon (out: the way it has to face)."""
        p = [np.array(q, float) for q in pts]
        if out is not None and np.dot(np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[2] - p[0], p[-1] - p[0]), out) < 0: p = p[::-1]
        for k in range(1, len(p) - 1):
            n = np.cross(p[k] - p[0], p[k + 1] - p[0]); l = np.linalg.norm(n)
            if l > 1e-9: s.tri([p[0], p[k], p[k + 1]], [n / l] * 3, [c] * 3)
    def pack(s, scale=50):
        P, N, C = np.array(s.P), np.array(s.N), np.clip(np.array(s.C), 0, 255); assert np.abs(P).max() * scale < 32767, np.abs(P).max()
        Y = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); b = lambda a: base64.b64encode(a.tobytes()).decode()
        return {'position': b(np.round(Y(P) * scale).astype('<i2')), 'normal': b(np.round(Y(N) * 127).astype('i1')), 'color': b(np.round(C).astype('u1')), 'triangles': len(P) // 3, 'osTrim': b(np.zeros(len(P), 'u1'))}


# ---------------------------------------------------------------- sand
def ridge(S, n, m, crest, height, wind, lee, turn=0., at=(0, 0), ripple=0, base=-3., pale=1., low=False):
    """A dune along a crest: crest(t) -> (x, y), height(t); wind, lee: how many heights wide its gentle and its steep side are. The two sides meet in one sharp line."""
    c, s = math.cos(turn), math.sin(turn); t = np.linspace(0, 1, n + 1); xy = np.array([crest(k) for k in t]); h = np.array([height(k) for k in t])
    for side, wide, p in ((1, wind, 1.5), (-1, lee, 1.12)):
        mm = m if side > 0 else max(2, m // (4 if ripple else 2)); d = np.linspace(0, 1, mm + 1); X = np.zeros((n + 1, mm + 1, 3)); C = np.zeros((n + 1, mm + 1, 3))
        for i in range(n + 1):
            foot = max(wide * h[i], .4) * (1 + .16 * math.sin(i * .9 + side)); y = xy[i, 1] + side * foot * d; x = np.full(mm + 1, xy[i, 0]) + side * foot * d * .12 * math.sin(t[i] * 7)
            z = h[i] * (1 - d) ** p + base * d ** 3; X[i] = np.stack([x * c - y * s + at[0], x * s + y * c + at[1], z], 1)
            q = (h[i] * (1 - d) ** p / max(h.max(), 1e-6))[:, None]
            if side > 0: k = DEEP * (1 - q ** .6) + (GOLD * (1 - q) + CREAM * q) * q ** .6; k = k * (1 + .035 * np.sin(x * .05 + y * .09)[:, None])
            else: k = LEE_D * (1 - q) + LEE * q
            if low: k = (hexc('#d6a884') * (1 - q ** .7) + hexc('#dcac7e') * q ** .7) * (1 if side > 0 else .97)   # (a low dune: the colour of the sand it lies on, its shaded side no darker than the light makes it)
            if ripple: k = k * (1 + (np.arange(mm + 1) % 2 * 2 - 1)[:, None] * (.03 if side > 0 else .02) * np.clip(1.4 - d, 0, 1)[:, None])
            C[i] = k * pale
        S.grid(X, C)


def star(arms, H=100., n=20, m=10, seed=0):
    """A star dune: winding arms down from one summit, hollows between them. arms: (direction, length, bend, waves), by rising direction; each hollow is its own sheet, so every arm is a sharp line."""
    S = Soup(); A = len(arms); aw = lambda q, r: arms[q % A][0] + (math.tau if q >= A else 0) + arms[q % A][2] * math.sin(r / arms[q % A][1] * arms[q % A][3]); Lm = max(a[1] for a in arms)
    def crest(q, r): L = arms[q % A][1]; t = r / L; return H * (max(0, 1 - t) ** 1.15 * (1 + .3 * t * math.sin(t * 9 + q * 2)) - .12 * max(0, t - .85))
    for q in range(A):
        X = np.zeros((n + 1, m + 1, 3)); C = np.zeros((n + 1, m + 1, 3))
        for i in range(n + 1):
            r = Lm * (i / n) ** 1.25; a, b = aw(q, r), aw(q + 1, r)
            for j in range(m + 1):
                f = .5 - .5 * math.cos(math.pi * j / m) if i else j / m; th = a + (b - a) * f; h = -9.
                for w, ar in ((q, a), (q + 1, b)):
                    d = r * abs(math.sin(min(math.pi / 2, abs(th - ar)))); al = r * max(0, math.cos(min(math.pi / 2, abs(th - ar)))); c0 = crest(w, al if abs(th - ar) > 1e-6 else r); W = max(c0, 4) * (2.6 if w == q else 1.75); h = max(h, (c0 + 9) * max(0, 1 - d / W) ** (1.35 if w == q else 1.12) - 9)
                h = H if i == 0 else h; X[i, j] = (r * math.cos(th), r * math.sin(th), h); k = max(0, h / H) ** .7; C[i, j] = (DEEP * (1 - k) + (GOLD * .5 + CREAM * .5) * k) * (1 + .03 * math.sin(r * .05 + th * 9)) * (1 if j < m * .55 else .95) * (1 + .02 * math.sin(r * .06 + th * 7)) * (.975 + .05 * (((i * 7919 + j * 104729 + q * 31) % 97) / 97))
        S.grid(X, C)
    return S
def dunestar(l): return star([(.35, 420, .22, 4.2), (2.5, 330, -.25, 3.6), (4.45, 440, .22, 4.8)], 100, *((34, 18), (18, 10))[l])
def dunestarb(l): return star([(0., 300, .25, 4.4), (1.75, 440, -.2, 5.), (3.3, 280, .22, 3.4), (4.9, 380, -.25, 4.2)], 100, *((34, 14), (18, 8))[l])
def long_ridge(seed, L=560., H=36., n=44, m=6):
    S = Soup(); r = random.Random(seed); a, b, c = r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6); env = lambda t: max(0, math.sin(math.pi * t)) ** .55
    cr = lambda t: (-L + 2 * L * t, 46 * math.sin(t * 11 + a) + 26 * math.sin(t * 21 + b)); hh = lambda t: H * env(t) * (.72 + .3 * math.sin(t * 13 + c) + .16 * math.sin(t * 29 + a)) + .01
    ridge(S, n, m, cr, hh, 4.2, 1.8, base=-8.)
    for k in range(4): t0 = .16 + .2 * k + r.uniform(-.03, .03); x, y = cr(t0); h0 = hh(t0); ridge(S, 9, 4, lambda t: (h0 * 5.2 * t, 14 * math.sin(t * 4 + k)), lambda t: h0 * .93 * (1 - t) ** 1.1 + .01, 2.4, 1.7, math.pi / 2 + r.uniform(-.5, .5), (x, y), base=-6.)   # spurs down its windward side
    return S
def duneridge(l=0): return long_ridge(3, H=48.)
def duneridgeb(l=0): return long_ridge(8, 470., 40.)
def dunebarkhan(l):
    S = Soup(); n, m, r = ((26, 30, 1), (14, 8, 0), (8, 3, 0))[l]
    ridge(S, n, m, lambda t: (-34 + 68 * t, -26 * (2 * t - 1) ** 2 + 1.5 * math.sin(t * 9)), lambda t: 7 * max(0, math.sin(math.pi * t)) ** .7 * (1 + .1 * math.sin(t * 8)) + .01, 4.6, 1.7, ripple=r, base=-1.2, low=True); return S

# ---------------------------------------------------------------- stone
VARNISH = [hexc(c) for c in ('#453c38', '#52473f', '#5f5247', '#75624f', '#947a60', '#39332f')]
def stone(S, r, x, y, w, h, k, c, z0=0.):
    """A weathered stone: a many-sided foot, a smaller shoulder leaning one way, a low peak off its middle; no two faces alike."""
    a0 = r.uniform(0, 6); lx, ly = r.uniform(-.22, .22) * w, r.uniform(-.22, .22) * w; F = [(math.cos(a0 + math.tau * (i + r.uniform(-.25, .25)) / k), math.sin(a0 + math.tau * (i + r.uniform(-.25, .25)) / k), r.uniform(.7, 1.2)) for i in range(k)]; P = [(x + u * w * q, y + v * w * q * .8, z0 - .12) for u, v, q in F]
    T = [(x + lx + u * w * q * .7, y + ly + v * w * q * .55, z0 + h * r.uniform(.45, .95)) for u, v, q in F]; pk = (x + lx * 1.6, y + ly * 1.6, z0 + h * 1.08)
    for i in range(k): j = (i + 1) % k; S.face([P[i], P[j], T[j], T[i]], c * r.uniform(.8, 1.1)); S.face([pk, T[i], T[j]], c * r.uniform(1.1, 1.35))
def pierres(l):
    """24 by 11 m of the hammada's pavement: dark stones of all sizes, closer together in places."""
    S = Soup(); r = random.Random(5); cl = [(r.uniform(-10, 10), r.uniform(-4, 4)) for _ in range(7)]; Q = []
    for k in range(150): cx, cy = r.choice(cl); Q.append((r.gauss(cx, 2.6), r.gauss(cy, 1.7), r.choice((.1, .13, .16, .2, .26, .34, .46, .64)), r.choice(VARNISH)))
    Q.sort(key=lambda q: -q[2]); Q = Q[:(110, 32, 9)[l]]
    for x, y, w, c in Q: stone(S, r, max(-12, min(12, x)), max(-5.5, min(5.5, y)), w, w * .6, (6, 5, 4)[l], c)
    return S
def dalle(l):
    """A ledge of the stone desert breaking out of the gravel, 40 m along x, 2.6 m high, its broken face to +y: black on top, ochre beds below, blocks fallen from it."""
    S = Soup(); r = random.Random(12); n = (26, 14, 7)[l]; B = [(-.8, 2.2, '#97795f'), (.55, 1.25, '#7d6350'), (1.15, .5, '#a98a6c'), (1.75, .15, '#54463c')]; top = 2.5
    e = lambda t: math.sin(math.pi * t) ** .45; jag = [r.uniform(-.9, .9) for _ in range(n + 1)]
    for q, (z, out, c) in enumerate(B):
        z1 = B[q + 1][0] if q < 3 else top; col = hexc(c)
        for i in range(n):
            a, b = i / n, (i + 1) / n; F = lambda t, k: (-20 + 40 * t, 3.2 * e(t) + out + jag[k] * (1 if q != 1 else .4), 0); f0, f1 = F(a, i), F(b, i + 1); k0, k1 = e(a), e(b); S.face([(f0[0], f0[1], z * k0 - .3), (f1[0], f1[1], z * k1 - .3), (f1[0], f1[1], z1 * k1 - .3), (f0[0], f0[1], z1 * k0 - .3)], col * r.uniform(.85, 1.08), (0, 1, .4)); out2 = B[q + 1][1] if q < 3 else None
            if out2 is not None: g = lambda t, k: (-20 + 40 * t, 3.2 * e(t) + out2 + jag[k] * (1 if q != 0 else .4)); S.face([(f0[0], f0[1], z1 * k0 - .3), (f1[0], f1[1], z1 * k1 - .3), (*g(b, i + 1), z1 * k1 - .3), (*g(a, i), z1 * k0 - .3)], col * 1.1, (0, 0, 1))
            else: S.face([(f0[0], f0[1], top * k0 - .3), (f1[0], f1[1], top * k1 - .3), (f1[0] * .98, -3, 2.0 * k1 - .3), (f0[0] * .98, -3, 2.0 * k0 - .3)], hexc('#5d4e42') * r.uniform(.9, 1.1), (0, 0, 1)); S.face([(f0[0] * .98, -3, 2.0 * k0 - .3), (f1[0] * .98, -3, 2.0 * k1 - .3), (f1[0], -13 * k1 - 3, -.6), (f0[0], -13 * k0 - 3, -.6)], hexc('#77614c') * r.uniform(.92, 1.08), (0, 0, 1))
    for _ in range((34, 14, 4)[l]): x = r.uniform(-17, 17); w = r.choice((.3, .45, .7, 1.1)); stone(S, r, x, 3.2 * e((x + 20) / 40) + 2.6 + abs(r.gauss(0, 2.2)), w, w * .75, 5, r.choice(VARNISH))
    return S
def gara(l=0):
    """A table hill, 190 m long, 30 m high: a black cap on an ochre band, gullied slopes."""
    S = Soup(); r = random.Random(4); n = 40; R = [(1 + .16 * math.sin(k * .9) + .1 * math.sin(k * 2.3 + 1), r.uniform(.94, 1.06)) for k in range(n)]; lv = [(95, -4, '#94785f'), (70, 7, '#8d7059'), (52, 17, '#7d6350'), (47, 19, '#a88868'), (45, 25.5, '#4a3f38'), (43.5, 29, '#5a4b40')]
    pt = lambda k, w, z, g: (math.cos(math.tau * k / n) * w * R[k % n][0] * (1 - g * (k % 2) * .1), math.sin(math.tau * k / n) * w * .55 * R[k % n][0] * (1 - g * (k % 2) * .1), z)
    for q in range(5):
        for k in range(n): g0, g1 = (1 if q < 3 else 0), (1 if q + 1 < 3 else 0); S.face([pt(k, *lv[q][:2], g0), pt(k + 1, *lv[q][:2], g0), pt(k + 1, *lv[q + 1][:2], g1), pt(k, *lv[q + 1][:2], g1)], hexc(lv[q][2]) * r.uniform(.84, 1.06))
    [S.face([(0, 0, 29.5), pt(k, 43.5, 29, 0), pt(k + 1, 43.5, 29, 0)], hexc('#63544a')) for k in range(n)]; return S
def khettara(l):
    """Five of the spoil rings that mark an underground water gallery: cones of earth 3 m high, hollow at the top, in a line 80 m long."""
    S = Soup(); r = random.Random(6); n = (16, 10, 6)[l]
    for q in range(5):
        cx, cy, w = -32 + 16 * q, r.uniform(-1, 1), r.uniform(5.6, 7.2); lv = [(w, -.5), (w * .72, 1.0), (w * .42, 2.5), (w * .33, 2.75), (w * .2, 1.6), (0, 1.1)]; X = np.zeros((n + 1, 6, 3)); C = np.zeros((n + 1, 6, 3)); K = [r.uniform(.88, 1.12) for _ in range(n)]
        for k in range(n + 1):
            for j, (rr, z) in enumerate(lv): a = math.tau * k / n; f = K[k % n]; X[k, j] = (cx + math.cos(a) * rr * f, cy + math.sin(a) * rr * f, z * (.8 + .2 * f)); C[k, j] = hexc(('#a08468', '#a88c70', '#b69a7c', '#bda284', '#7c6450', '#4a3a2e')[j])
        S.grid(X, C)
    return S


# ---------------------------------------------------------------- built (Blender)
def built():
    import maghreb as H
    from maghreb import K, bar, bx, cyl, dome, poly, seg, merlons, tiles, arch, horseshoe, DARK, WOOD, WOOD_D, BLUE, GREEN, TEAL, SAF, RED, LYS, WHT
    E, E_L, E_D, E_R = '#c2a082', '#d2b699', '#a58669', '#b58d70'
    def arcwall(M, cs, w, y, zs, top, x0, x1, c, n, deep=.5):
        """A wall on arches you look through: piers, the arches' curves, the wall over them, and the soffits."""
        E_ = sorted(cs); ed = [x0] + [v for cx in E_ for v in (cx - w / 2, cx + w / 2)] + [x1]; [bx(M, ed[i], ed[i + 1], y - deep, y, -1, zs + .2, c) for i in range(0, len(ed), 2)]
        for cx in E_:
            P = [(cx - w / 2 * math.cos(math.pi * k / n), zs + (w / 2) * 1.08 * math.sin(math.pi * k / n) ** .85) for k in range(n + 1)]
            for (a, b), (d, e) in zip(P, P[1:]): poly(M, [(a, y, b), (d, y, e), (d, y, top), (a, y, top)], c); poly(M, [(a, y - deep, b), (d, y - deep, e), (d, y, e), (a, y, b)], E_D)
        for i in range(0, len(ed), 2): bx(M, ed[i], ed[i + 1], y - .02, y, zs, top, c)
    def window(M, x, y, z, w=.9, h=1.25, sh=BLUE, lit=False):
        bx(M, x - w / 2 - .14, x + w / 2 + .14, y, y + .05, z - .14, z + h + .14, '#eadbc0'); (H.glow if lit else lambda *q: bx(M, *q))(x - w / 2, x + w / 2, y + .05, y + .08, z, z + h, LYS if lit else '#2b3036'); [bx(M, *sorted((x + s * w / 2, x + s * (w + .25) / 1)), y + .05, y + .1, z, z + h, sh) for s in (-1, 1)]
    def souk(lod):
        """Two bays of Rissani's main street: shops behind an arcade, rooms over them, awnings and goods out in front."""
        M = K.Mesh(f'souk-{lod}'); n = (12, 7, 4)[lod]; cs = [-9.6 + 4.8 * k for k in range(5)]; r = random.Random(3); bx(M, -12, 12, -9, .6, -1, 7.4, E); bx(M, -12, 12, .6, 4, 4.45, 7.4, E); arcwall(M, cs, 3.5, 4.2, 2.35, 4.5, -12, 12, E, n); bx(M, -12, 12, 4.18, 4.2, 4.45, 7.4, E); bx(M, -12.1, 12.1, 4.1, 4.34, 4.5, 4.72, E_L)
        bx(M, -12.15, 12.15, -9.1, 4.4, 7.4, 7.62, E_L); bx(M, -12, 12, 4.0, 4.3, 7.62, 8.2, E); bx(M, -12, -11.7, -9, 4, 7.62, 8.2, E_D); bx(M, 11.7, 12, -9, 4, 7.62, 8.2, E_D); merlons(M, -12, 12, 3.9, 4.3, 8.2, 1.6, .8, .6, E); bx(M, -12, 12, .6, 4.2, -1, .12, '#b89a7c'); tiles(M, -11.6, 11.6, 4.2, 6.85, 7.3, ('#efe4cc', GREEN, BLUE, TEAL), lod, 1, .8)
        for k, x in enumerate(cs):
            window(M, x, 4.2, 5.15, sh=(BLUE, TEAL, GREEN)[k % 3], lit=k == 3); c = (TEAL, BLUE, GREEN, '#8a3a2c', TEAL)[k]; bx(M, x - 1.5, x + 1.5, .6, .66, .1, 2.6, c)
            if k % 2 == 0: H.glow(x - 1.25, x + 1.25, .66, .7, .5, 2.4, '#f2b866')
            if lod < 2:
                if k in (0, 3): m = 6; [poly(M, [(x - 1.9 + 3.8 * j / m, 4.25, 3.3), (x - 1.9 + 3.8 * (j + 1) / m, 4.25, 3.3), (x - 1.9 + 3.8 * (j + 1) / m, 6.3, 2.6), (x - 1.9 + 3.8 * j / m, 6.3, 2.6)], ((RED, WHT), (GREEN, WHT))[k % 2][j % 2]) for j in range(m)]
                if k % 2 == 0: [dome(M, x - 1.1 + .55 * j, 4.9, 0, [(.22, 0), (.28, .2), (.24, .42)], '#9a7a50', 7) or dome(M, x - 1.1 + .55 * j, 4.9, .42, [(.23, 0), (0, .3)], (SAF, RED, '#8a5a2c', '#6f8a3a', '#c86a2c')[j], 7) for j in range(5)]
                else: [bx(M, x - 1.2 + .8 * j, x - .6 + .8 * j, 1.0, 1.1, .6, 2.2, (RED, SAF, BLUE, '#eadbc0')[(j + k) % 4]) for j in range(4)]
        bx(M, 5, 9, -6, -2, 7.4, 10, E_R); bx(M, 4.9, 9.1, -6.1, -1.9, 10, 10.4, E_L); window(M, 7, -2, 8.2); return M
    def dar(lod, tall=False):
        """An earth house of the edge of the sand: thick walls that lean in, a parapet with horned corners, a courtyard wall, a blue door under an arch, rugs airing on the roof."""
        M = K.Mesh(f'dar-{lod}'); h = 6.6 if tall else 3.7; C = E if tall else E_L
        def block(x0, x1, y0, y1, z, c, t=.22):
            A = [(x0, y0, -1), (x1, y0, -1), (x1, y1, -1), (x0, y1, -1)]; T = [(x0 + t, y0 + t, z), (x1 - t, y0 + t, z), (x1 - t, y1 - t, z), (x0 + t, y1 - t, z)]; [poly(M, [A[i], A[(i + 1) % 4], T[(i + 1) % 4], T[i]], c if i % 2 == 0 else E) for i in range(4)]; I = [(x + (.35 if i in (0, 3) else -.35), y + (.35 if i < 2 else -.35), z) for i, (x, y, _) in enumerate(T)]; D = [(x, y, z - .5) for x, y, _ in I]; [poly(M, [T[i], T[(i + 1) % 4], I[(i + 1) % 4], I[i]], E_L) for i in range(4)]; [poly(M, [I[i], I[(i + 1) % 4], D[(i + 1) % 4], D[i]], E_D) for i in range(4)]; poly(M, D, '#b98c64'); [bx(M, x - .22, x + .22, y - .22, y + .22, z - .1, z + .65, E_L) for x, y, _ in T]
        block(-5.5, 3, -4, 4, h, C); block(2.6, 7, -4, 2.5, 3.1, E_R if tall else E); block(-9, -5.2, -4, 1.5, 2.2, E_D if tall else E_R)
        y = 3.98; arch(M, -1, y + .03, 1.9, -.4, 1.9, '#eadbc0', 8); arch(M, -1, y + .06, 1.4, -.4, 1.75, BLUE if not tall else GREEN, 8); lod < 2 and [bar(M, (x, 3.4, h - .75), (x, 4.35, h - .75), .07, WOOD_D, 4) for x in [-4.9 + .85 * k for k in range(10)]]
        for x, z in ((-4, 1.1), (1.6, 1.1)) + (((-4, 4.1), (-1, 4.1), (1.6, 4.1)) if tall else ()): window(M, x, y - (.22 * z / h), z, .7, .95, TEAL if tall else BLUE, lit=(x, z) in ((1.6, 4.1), (-4, 1.1)))
        if lod < 2: [bx(M, -4.6 + 1.5 * k, -3.3 + 1.5 * k, 3.72, 3.86, h - 1.15, h + .05, c) for k, c in enumerate((RED, SAF) if tall else (RED,))]; bx(M, 3.2, 6.6, 2.5, 5, 2.4, 2.5, '#a98a52'); [bar(M, (x, 4.9, -.2), (x, 4.9, 2.4), .07, WOOD, 4) for x in (3.4, 6.4)]; bx(M, 3.4, 6.4, 3, 4.6, 0, .38, '#b98c64'); dome(M, 4.4, 3.6, .38, [(.2, 0), (.26, .25), (.1, .5)], '#a85a38', 7)
        return M
    def darh(lod): M = dar(lod, True); M.name = f'darh-{lod}'; return M
    def mur(lod):
        """12 m of old earth wall: its top worn into waves, its foot washed out, a breach."""
        M = K.Mesh(f'mur-{lod}'); n = (18, 10, 5)[lod]; r = random.Random(7); hh = [2.1 + .14 * math.sin(k / n * 12.57) + r.uniform(-.1, .1) * (0 < k < n) - (.75 if .6 < k / n < .74 else 0) for k in range(n + 1)]
        mix = lambda q, w: '#%02x%02x%02x' % tuple(int(int(q[i:i + 2], 16) * w) for i in (1, 3, 5)); W = [r.uniform(.94, 1.04) for _ in range(n)]
        for k in range(n):
            a, b = -6.05 + 12.1 * k / n, -6.05 + 12.1 * (k + 1) / n; p, q = hh[k], hh[k + 1]
            # ([route QC, 20 Dec 2026] each side one upright plane (the foot's band painted darker): with the old taper every metre's faces were bent
            #  out of plane and the game's flat shading drew them as hard facets; the waves of the top and its rounded cap stay)
            for s in (1, -1): poly(M, [(a, s * .38, -.6), (b, s * .38, -.6), (b, s * .38, .45), (a, s * .38, .45)], mix(E_D, W[k])); poly(M, [(a, s * .38, .45), (b, s * .38, .45), (b, s * .38, q - .08), (a, s * .38, p - .08)], mix(E, W[k])); poly(M, [(a, s * .38, p - .08), (b, s * .38, q - .08), (b, s * .2, q), (a, s * .2, p)], mix(E, W[k] * .97))
            poly(M, [(a, .2, p), (b, .2, q), (b, -.2, q), (a, -.2, p)], E_L)
        return M
    def haima(lod):
        """A camp under the dunes: three white tents on carpets, lanterns, cushions round a fire."""
        M = K.Mesh(f'haima-{lod}')
        for q, (x, y, f) in enumerate(((-8, -2, .3), (0, -4, 0), (8, -2, -.3))):
            c_, s_ = math.cos(f), math.sin(f); R = lambda u, v, z: (x + u * c_ - v * s_, y + u * s_ + v * c_, z); w = 2.6; B = [(-w, -w), (w, -w), (w, w), (-w, w)]
            for i in range(4): a, b = B[i], B[(i + 1) % 4]; i != 2 and poly(M, [R(*a, -.2), R(*b, -.2), R(*b, 2.1), R(*a, 2.1)], '#eee2ca'); poly(M, [R(a[0] * 1.12, a[1] * 1.12, 2.05), R(b[0] * 1.12, b[1] * 1.12, 2.05), R(0, 0, 3.9)], '#f6eedc' if i % 2 else '#e6d6b8')
            poly(M, [R(-w, w, 0), R(-1, w, 0), R(-1.3, w, 2.1), R(-w, w, 2.1)], '#eee2ca'); poly(M, [R(1, w, 0), R(w, w, 0), R(w, w, 2.1), R(1.3, w, 2.1)], '#eee2ca'); poly(M, [R(-1.4, w, .05), R(1.4, w, .05), R(1.2, w + 3.2, .05), R(-1.2, w + 3.2, .05)], (RED, BLUE, RED)[q]); bx(M, x - .9, x + .9, y - .5, y + .5, 0, .5, SAF)
        [(cyl(M, 2.1 * math.cos(a), 5 + 2.1 * math.sin(a), 0, .3, .38, (RED, SAF, TEAL, BLUE)[k % 4], 7)) for k, a in enumerate([math.tau * k / 7 for k in range(7)])]; H.glow(-.35, .35, 4.65, 5.35, .05, .4, '#ff8a3a'); [(bar(M, (x, 4.5, 0), (x, 4.5, 1.5), .04, WOOD_D, 4), H.glow(x - .13, x + .13, 4.37, 4.63, 1.5, 1.85, '#ffc878')) for x in (-5, 5)]; return M
    def ruine(lod):
        """A ksar given up to the wind: 46 m of broken walls round nothing, a gate with no door, two stumps of towers, heaps of fallen earth."""
        M = K.Mesh(f'ruine-{lod}'); r = random.Random(21); n = (14, 9, 5)[lod]
        def broken(x0, y0, x1, y1, h, t=.55):
            L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; hh = [max(.5, h * (.78 + .22 * math.sin(k / n * 9 + x0)) + r.uniform(-.22, .2) - (1.6 if r.random() < .1 else 0)) for k in range(n + 1)]; P = lambda k, s, z, w: (x0 + ux * L * k / n - uy * s * w, y0 + uy * L * k / n + ux * s * w, z)
            for k in range(n):
                c = r.choice((E, E_D, E, E_L)); [poly(M, [P(k, s, -.6, t), P(k + 1, s, -.6, t), P(k + 1, s, hh[k + 1], t * .55), P(k, s, hh[k], t * .55)], c) for s in (1, -1)]; poly(M, [P(k, 1, hh[k], t * .55), P(k + 1, 1, hh[k + 1], t * .55), P(k + 1, -1, hh[k + 1], t * .55), P(k, -1, hh[k], t * .55)], E_L)
        broken(-23, 8, -3.2, 8, 4.6); broken(3.2, 8, 23, 8, 3.8); broken(-23, 8, -23, -16, 3.6); broken(23, 8, 23, -10, 2.6); broken(-23, -16, 8, -17, 2.8); broken(-12, 8, -12, -8, 3.2); broken(9, 3, 9, -12, 2.4)
        for x, y, w, h in ((-3.9, 8, 1.5, 7.6), (3.9, 8, 1.5, 6.2), (-23, 8, 2.1, 8.6), (23, 8, 2, 4.6)): A = [(x - w, y - w, -1), (x + w, y - w, -1), (x + w, y + w, -1), (x - w, y + w, -1)]; T = [(x + sx * w * .74, y + sy * w * .74, h + r.uniform(-1.7, .4)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [poly(M, [A[i], A[(i + 1) % 4], T[(i + 1) % 4], T[i]], (E, E_D)[i % 2]) for i in range(4)]; poly(M, T, E_L)
        bx(M, -2.6, 2.6, 7.5, 8.5, 3.9, 5.3, E_D); [dome(M, r.uniform(-20, 20), r.uniform(-13, 11), -.3, [(r.uniform(1.6, 3), 0), (1, .7), (0, 1.1)], E_D, 7) for _ in range(9 if lod < 2 else 3)]; return M
    def chateau(lod):
        """A water tower of the south: a drum on eight legs, a painted band, a ladder, a trough with a tap below."""
        M = K.Mesh(f'chateau-{lod}'); n = seg(lod, 16, 10, 7); [bar(M, (2.4 * math.cos(a), 2.4 * math.sin(a), -.5), (2.2 * math.cos(a), 2.2 * math.sin(a), 8), .24, E_L, 5) for a in [math.tau * k / 8 for k in range(8)]]; cyl(M, 0, 0, 4, 4.3, 2.4, E_D, n); dome(M, 0, 0, 7.8, [(2.2, 0), (3.3, 1), (3.3, 3.6), (2.9, 4), (.6, 4.9), (0, 5)], E_L, n); cyl(M, 0, 0, 10.2, 10.9, 3.36, '#2f6f9a', n); cyl(M, 0, 0, -.5, 8, .4, E_D, 6); [bar(M, (3.45, s * .25, 0), (3.45, s * .25, 11.6), .04, DARK, 4) for s in (-1, 1)]; lod < 2 and [bar(M, (3.45, -.25, .5 * k), (3.45, .25, .5 * k), .03, DARK, 3) for k in range(1, 23)]; bx(M, -2, 2, 3.4, 4.4, -.2, .6, E_D); bx(M, -1.85, 1.85, 3.55, 4.25, .6, .62, '#4a8a94'); return M
    KO = sys.modules[K.export_lods.__module__]; assets = {}
    for f in (souk, dar, darh, mur, haima, ruine, chateau):
        lods = []
        for l in range(3):
            H.G = K.Mesh('g'); lods.append([f(l).obj()])
            if l == 0: g = H.G
        assets[f'ma_{f.__name__}'] = tuple(lods); KO.TRIM_OVERRIDE[f'ma_{f.__name__}'] = 'none' if f in (haima, mur, ruine, chateau) else 'plaster'
        if g.f: assets[f'ma_{f.__name__}-glow'] = ([g.obj()],)
    H.G = None; K.export_lods('models/maghreb/_built.json', assets, scale=50); p = 'models/maghreb/_built.json'; d = json.load(open(p))['assets']; os.remove(p); return d


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); A = {}
    for f in (duneridge, duneridgeb, gara): A[f'ma_{f.__name__}'] = f().pack()   # (one level: seen from kilometres off, cheap as they are)
    for f in (dunestar, dunestarb):
        for l in (0, 1): A[f'ma_{f.__name__}' + ('-lod1' if l else '')] = f(l).pack()
    for f in (dunebarkhan, pierres, dalle, khettara):
        for l in range(3): A[f'ma_{f.__name__}' + (f'-lod{l}' if l else '')] = f(l).pack()
    A.update(built()); json.dump({'format': 'bikefree-scenery-1', 'positionScale': 50, 'note': 'The Sahara of the road to Merzouga: tools/blender/maghreb/sahara.py', 'assets': A}, open(OUT, 'w'), separators=(',', ':'))
    print({k: v['triangles'] for k, v in A.items()}, round(os.path.getsize(OUT) / 1e6, 2), 'MB')


if __name__ == '__main__': main()
