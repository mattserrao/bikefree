"""Sydney's own models [route polish, 18 Dec 2026], built by southern.py into models/southern/sydney.json (same helpers, same conventions: Z up, metres,
origin at the foot's centre, the front faces +Y, lit parts in `<name>-glow`).

  au_opera     the Opera House, its shells painted in the light they stand in (the sun low in the west, lamps at their feet)
  au_bridge    the Harbour Bridge: arch, hangers with their lacing, pylons in courses of stone, the deck with its lanes, track and footways
  au_brfence   12 m of the footway's steel fence
  au_store     a row of gabled sandstone and brick stores by the water (The Rocks)          au_bond      a brick bond store of four floors, hoists, a cart door
  au_tavern    a corner pub of The Rocks: sandstone, iron-lace balcony on three sides       au_terr      four terrace houses with iron-lace balconies
  au_pier      the shore end of a Walsh Bay finger wharf                                    au_arcade    the long Victorian market hall of York Street, copper domes
  au_civic     a sandstone public building with a portico (gallery, library)                au_parkwall  8 m of park railing on a sandstone foot
  au_wheel     a lit ferris wheel and its fairground gate across the water
"""
import math, random
from france import K, bar, bx, cyl, gable, hip, dome, seg, DARK, IRON
from kaap import poly
G = None
ST, ST_D, ST_L, BRK, BRK_D, CRM, IRN, SLT, COP, LYS, LYS2, WTR = '#c9b491', '#a8937a', '#ddd0b8', '#9c5f4c', '#7f4a3c', '#efe4cc', '#2f4a42', '#66707a', '#6fa08a', '#ffdca6', '#f5bd78', '#4c6070'
CO = (ST, '#c1ab88', '#d1bd9b', '#c6b08f', '#bba582')
Mk = lambda n, l: K.Mesh(f'{n}-{l}')


def lit(M): return G if G is not None else M
def ro(s, Y, d): return sorted((Y, Y + s * d))
def wall(M, x0, x1, y0, y1, z0, z1, cols=CO, h=1.7, lod=0, r=None):
    """A stone box in courses of slightly different stone."""
    r = r or random.Random(int(x0 * 7 + z1 * 13 + y1)); n = max(1, round((z1 - z0) / (h * (1, 2, 99)[lod])))
    for k in range(n): bx(M, x0, x1, y0, y1, z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n, r.choice(cols), skip=('b', 't') if k < n - 1 else ('b',))
def pane(M, axis, at, s, u, z, w, h, on, frame=CRM, rnd=False, lod=0, cols=(LYS, LYS2)):
    """A window as flat faces: frame, glass (lit or the evening's blue), a cross bar, a sill. On the plane x or y = at, facing s."""
    def q(N, u0, u1, z0, z1, d, c):
        a = at + s * d; p = [(a, u0, z0), (a, u1, z0), (a, u1, z1), (a, u0, z1)] if axis == 'x' else [(u0, a, z0), (u1, a, z0), (u1, a, z1), (u0, a, z1)]
        N.face(p if (s > 0) == (axis == 'x') else p[::-1], c)
    g = lit(M) if on else M; c = cols[int(abs(u * 3 + z)) % len(cols)] if on else WTR
    lod < 2 and q(M, u - w / 2 - .14, u + w / 2 + .14, z - .16, z + h + .14, .05, frame)
    if rnd and lod < 2:
        n = 5; P = [(u - w / 2, z), (u + w / 2, z)] + [(u + math.cos(math.pi * k / n) * w / 2, z + h + math.sin(math.pi * k / n) * w / 2) for k in range(n + 1)]
        f = lambda e, d: [((at + s * d, u + (a - u) * e, z + (b - z) * (1 + (e - 1) * .5)) if axis == 'x' else (u + (a - u) * e, at + s * d, z + (b - z) * (1 + (e - 1) * .5))) for a, b in P]
        o = 1 if (s > 0) == (axis == 'x') else -1; M.face(f(1.24, .04)[::o], frame); g.face(f(1, .09)[::o], c)
    else: q(g, u - w / 2, u + w / 2, z, z + h, .08, c)
    if lod == 0: q(M, u - .04, u + .04, z, z + h, .1, frame); q(M, u - w / 2, u + w / 2, z + h * .5 - .04, z + h * .5 + .04, .1, frame)
def lace(M, axis, at, u0, u1, z, h, col, lod, up=False, step=.36):
    """Iron lace: a fringe of points under a verandah (or standing as a rail), a bar along it."""
    n = max(2, int((u1 - u0) / (step if up else step * .8))) if lod == 0 else 0; P = lambda u, v: (at, u, v) if axis == 'x' else (u, at, v); d = 1 if up else -1; q = .07 if up else (u1 - u0) / max(n, 1) / 2
    for k in range(n): m = u0 + (u1 - u0) * (k + .5) / n; poly(M, [P(m - q, z), P(m + q, z), P(m + .035, z + d * h), P(m - .035, z + d * h)], col)
    not up and lod < 2 and poly(M, [P(u0, z), P(u1, z), P(u1, z - h * .45), P(u0, z - h * .45)], col)
    b = .05; (bx(M, at - b, at + b, u0, u1, z - b, z + b, col) if axis == 'x' else bx(M, u0, u1, at - b, at + b, z - b, z + b, col)); up and (bx(M, at - b, at + b, u0, u1, z + h, z + h + .08, col) if axis == 'x' else bx(M, u0, u1, at - b, at + b, z + h, z + h + .08, col))
def mix(a, b, t): t = max(0, min(1, t)); A, B = K.rgb(a), K.rgb(b); return tuple(x + (y - x) * t for x, y in zip(A, B))


# ---------------------------------------------------------------- the Opera House
def shell(M, c, yaw, H, W, L, back, lod):
    """One shell: two curved halves meeting at a ridge that leans out over the mouth; ribs fan from the foot; bronze glass inside the mouth."""
    ca, sa = math.cos(yaw), math.sin(yaw); Q = lambda u, v, z: (c[0] + ca * u - sa * v, c[1] + sa * u + ca * v, c[2] + z); N = lit(M); n, m = (14, 7) if G is not None else ((14, 8), (8, 5), (5, 3))[lod]
    ridge = lambda t: (-back + (L + back) * t, 0, H * math.sin(t * math.pi * .5) ** .82)
    def light(q, i, j):
        u = [q[1][k] - q[0][k] for k in range(3)]; v = [q[-1][k] - q[0][k] for k in range(3)]; x = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); d = math.sqrt(sum(e * e for e in x)) or 1; x = [e / d for e in x]
        s = max(0, -.93 * x[0] + .12 * x[1] + .3 * x[2]); f = max(0, -.55 * x[1] - .2 * x[0] + .25); low = 1 - min(1, (q[0][2] - 11) / 46)
        a = mix('#929dc6', '#fff8ea', .2 + .9 * s + .5 * f + .2 * low); rib = (1., .925)[i % 2] * (1., .975)[j % 2]; return tuple(min(1, e * rib) for e in a)
    for s in (-1, 1):
        g = lambda t, u: (lambda r: Q(r[0] * u, s * W * (1 - u) + s * W * .34 * math.sin(math.pi * u) * (.55 + .45 * t), r[2] * u + H * .05 * math.sin(math.pi * u)))(ridge(t))
        for i in range(n):
            for j in range(m):
                q = [g(i / n, j / m), g((i + 1) / n, j / m), g((i + 1) / n, (j + 1) / m), g(i / n, (j + 1) / m)]; q = q if j else q[1:]; q = q if s < 0 else q[::-1]; k = light(q, i, j); N.face(q, k); i > n * .42 and N.face(q[::-1], mix('#cfc3bd', '#ffe4bd', 1 - j / m))
    E = [(lambda r: (r[0] * u * .5, W * (1 - u) * .95 + W * .27 * math.sin(math.pi * u), r[2] * u * .84))(ridge(1)) for u in [j / m for j in range(m + 1)]]; b = 6 if lod == 0 else 2
    for j in range(m):
        for k in range(b): e, f = -1 + 2 * k / b, -1 + 2 * (k + 1) / b; poly(N, [Q(E[j][0], E[j][1] * e, E[j][2]), Q(E[j + 1][0], E[j + 1][1] * e, E[j + 1][2]), Q(E[j + 1][0], E[j + 1][1] * f, E[j + 1][2]), Q(E[j][0], E[j][1] * f, E[j][2])], mix('#ffd9a0', '#7a5540', j / m * .85 + .16 * (k % 2)))
def opera(lod):
    """The Opera House: a broad podium of pink granite, two processions of shells and the little pair on the south-west; its bows face +y."""
    M = Mk('opera', lod); P = [(-58, -92), (58, -92), (60, 40), (46, 88), (12, 94), (-14, 94), (-48, 84), (-60, 36)]
    for z0, z1, k, c in ((-6, 2.4, 1.06, '#a98a78'), (2.4, 7.6, .985, '#c09a88'), (7.6, 12.5, .9, '#cba794')):
        R = [(x * k, y * k) for x, y in P]
        for (x0, y0), (x1, y1) in zip(R, R[1:] + R[:1]):
            n = 1 if lod == 2 else max(1, int(math.dist((x0, y0), (x1, y1)) / 9))
            for j in range(n):
                a, b = j / n, (j + 1) / n; p = lambda t, z, o=1.: ((x0 + (x1 - x0) * t) * o, (y0 + (y1 - y0) * t) * o, z); M.face([p(a, z0), p(b, z0), p(b, z1), p(a, z1)], mix(c, '#9f8476', .0 if j % 2 else .16))
                if z0 > 0 and y0 + y1 > -170: e = (b - a) * .12; lit(M).face([p(a + e, z0 + .9, 1.004), p(b - e, z0 + .9, 1.004), p(b - e, z0 + 3.1, 1.004), p(a + e, z0 + 3.1, 1.004)], ('#ffcf84', '#ffbd68')[j % 2])
        M.face([(x, y, z1) for x, y in R], '#c9a894')
    n = (14, 8, 4)[lod]; [bx(M, -44, 44, -92 - 26 + 26 * k / n, -92 + 4, -6, -5 + 17 * (k + 1) / n - 1, ('#cbaa96', '#bb9a86')[k % 2], skip=('b',)) for k in range(n)]
    up = math.pi / 2
    for x, tw, s in ((-21, .09, 1.0), (23, -.1, .86)):
        d = up + tw
        for y, H, W, L, bk, f in ((-18, 40, 17, 14, 17, 0), (12, 55, 21, 21, 23, 0), (42, 45, 17, 17, 19, 0), (64, 27, 12, 13, 13, 0), (-46, 30, 14, 12, 14, 1)): shell(M, (x + (y - 12) * -tw, y, 11.5), d + (math.pi if f else 0), H * s, W * s, L * s, bk * s, lod)
    shell(M, (-44, -62, 11), up + .12, 13, 8, 8, 8, lod); shell(M, (-43, -74, 11), up + .12 + math.pi, 10, 6, 6, 6, lod)
    if G is not None:
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): L = math.dist((x0, y0), (x1, y1)); n = int(L / 13); [(lambda x, y: bx(G, x - .4, x + .4, y - .4, y + .4, 5.4, 6.2, '#fff0c8'))(1.05 * (x0 + (x1 - x0) * k / n), 1.05 * (y0 + (y1 - y0) * k / n)) for k in range(n)]
    return M


# ---------------------------------------------------------------- the Harbour Bridge
ROAD = ((-900, 47.6), (-855, 48.7), (-795, 50.3), (-735, 51.2), (-675, 51.75), (-615, 52.25), (-555, 52.7), (-495, 53.15), (-435, 53.6), (-375, 54.1), (-315, 54.55), (-255, 55.0), (-195, 55.5), (-135, 56.0), (-75, 56.4), (-15, 56.65), (46, 56.5), (106, 55.8), (166, 55.1), (226, 54.45), (286, 53.75), (346, 53.0), (404, 52.4))
def deck(x): a, b = next((p, q) for p, q in zip(ROAD, ROAD[1:]) if p[0] <= x <= q[0]); return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) - .1
def bridge(lod):
    """The Harbour Bridge, 990 m along x, its origin at sea level under the crown; the ridden lanes lie 9.6 m each side of the middle."""
    M = Mk('bridge', lod); r = random.Random(32); C, D, S = '#7f8c92', '#67757c', '#cdb893'; A = 251.5; w = 15.2; n = 28 if lod < 2 else 14
    lo = lambda x: 9 + 107 * (1 - (x / A) ** 2); hi = lambda x: 66 + 68 * (1 - (x / A) ** 2); X = [-A + 2 * A * k / n for k in range(n + 1)]
    # the deck: footway | lanes | the arch's foot | road | road | the arch's foot | the railway | cycleway  (east to west: -y is the Opera House's side)
    asph, conc, ball, walk, cyc, plate = ('#857a68', '#7f7463', '#8b806d', '#82776a'), ('#a09a90', '#989288', '#a7a196'), ('#83786a', '#7a6f62', '#8c8172'), ('#b8ad9c', '#ada28f', '#c1b7a6'), ('#7f8a7c', '#778274', '#88937f'), ('#7c7263', '#766c5e', '#837969')
    BAND = ((-24.5, -21.9, walk, .26), (-21.9, -17, asph, 0), (-17, -13.5, plate, .16), (-13.5, 0, asph, 0), (0, 13.5, asph, 0), (13.5, 17, plate, .16), (17, 21.9, ball, .05), (21.9, 24.5, cyc, .26)); m = (110, 110, 22)[lod]
    for k in range(m):
        a, b = -640 + 990 * k / m, -640 + 990 * (k + 1) / m; za, zb = deck(a), deck(b)
        for y0, y1, c, h in BAND: M.face([(a, y0, za + h), (b, y0, zb + h), (b, y1, zb + h), (a, y1, za + h)], r.choice(c) if lod < 2 else c[0])
        for y, h, f in ((-21.9, .26, 1), (-17, .16, -1), (-13.5, .16, 1), (13.5, .16, -1), (17, .16, 1), (21.9, .26, -1)): M.face([(a, y, za - .02), (b, y, zb - .02), (b, y, zb + h), (a, y, za + h)][::-f], '#b3aa9a')   # (the kerbs)
        for s in (-1, 1): M.face([(a, s * 24.5, za + .26), (b, s * 24.5, zb + .26), (b, s * 24.5, zb - 3.2), (a, s * 24.5, za - 3.2)][::-s], (C, D)[k % 2])
        M.face([(a, -24.5, za - 3.2), (b, -24.5, zb - 3.2), (b, 24.5, zb - 3.2), (a, 24.5, za - 3.2)][::-1], ('#59666d', '#4f5c63')[k % 2])
        if lod < 2:
            k % 2 == 0 and [bx(M, a - .4, a + .4, -23.5, 23.5, za - 4.4, za - 3.2, D, skip=('t',))]
            for y, c in ((-.22, '#f0c860'), (.22, '#f0c860'), (5.7, '#f2efe6'), (-5.7, '#f2efe6')): M.face([(a, y - .08, za + .06), (b, y - .08, zb + .06), (b, y + .08, zb + .06), (a, y + .08, za + .06)], c)   # (a pale line each side, the yellow pair between the two ways)
            for y in (-2.95, 2.95, -19.4): M.face([(a, y - .08, za + .06), (a + 3.4, y - .08, deck(a + 3.4) + .06), (a + 3.4, y + .08, deck(a + 3.4) + .06), (a, y + .08, za + .06)], '#f2efe6')
            for e in range(6): u = a + e * 1.5; z = deck(u) + .13; M.face([(u, 18.1, z), (u + .34, 18.1, z), (u + .34, 20.8, z), (u, 20.8, z)], ('#6a5848', '#5e4e40', '#74614f')[(e + k) % 3])
            for y in (18.72, 20.18): M.face([(a, y - .05, za + .25), (b, y - .05, zb + .25), (b, y + .05, zb + .25), (a, y + .05, za + .25)], '#c2bcb2'); M.face([(b, y - .05, zb + .12), (a, y - .05, za + .12), (a, y - .05, za + .25), (b, y - .05, zb + .25)][::-1], '#6b5a50')
            for s in (-1, 1):   # the road's steel parapet: posts, three rails, a riveted foot plate
                y = s * 14.2; [bar(M, (a, y, za + z), (b, y, zb + z), q, '#93a0a4', 3) for z, q in ((.5, .04), (.82, .04), (1.14, .07))]; [(poly(M, [(a + e - .07, y, za + .1), (a + e + .07, y, za + .1), (a + e + .07, y, za + 1.18), (a + e - .07, y, za + 1.18)], '#7a878c'), poly(M, [(a + e, y - .1, za + .1), (a + e, y + .1, za + .1), (a + e, y + .1, za + 1.18), (a + e, y - .1, za + 1.18)], '#869398')) for e in (0, 3, 6)]
                [M.face([(a + e, s * 15.1 - .9, deck(a + e) + .18), (a + e + .12, s * 15.1 - .9, deck(a + e) + .18), (a + e + .12, s * 15.1 + 1.8, deck(a + e) + .18), (a + e, s * 15.1 + 1.8, deck(a + e) + .18)], '#4f4c48') for e in (2, 6.5)]
    for s in (-1, 1):   # the two arches
        y = s * w
        for a, b in zip(X, X[1:]): bar(M, (a, y, lo(a)), (b, y, lo(b)), 1.2, C, 4); bar(M, (a, y, hi(a)), (b, y, hi(b)), .95, C, 4)
        for k, a in enumerate(X):
            bar(M, (a, y, lo(a)), (a, y, hi(a)), .6, C, 4); k < n and bar(M, (a, y, hi(a) if a < -1 else lo(a)), (X[k + 1], y, lo(X[k + 1]) if a < -1 else hi(X[k + 1])), .5, C, 4)
            z = deck(a)
            if lo(a) > z + 2:   # a hanger: two flanges and the lacing between them
                if lod == 2: bar(M, (a, y, lo(a)), (a, y, z), .3, D, 4); continue
                [bx(M, a + e - .07, a + e + .07, y - .34, y + .34, z, lo(a), C, skip=('b', 't')) for e in (-.42, .42)]; t = int((min(lo(a) - z, 17)) / 1.5)
                for q in range(t): u = -1 if q % 2 else 1; poly(M, [(a - .42 * u, y, z + .6 + q * 1.5), (a - .42 * u, y, z + .82 + q * 1.5), (a + .42 * u, y, z + 2.3 + q * 1.5), (a + .42 * u, y, z + 2.08 + q * 1.5)], '#93a0a5')
                bx(M, a - .7, a + .7, y - .5, y + .5, z, z + .75, D, skip=('b',))
        if lod < 2:   # where the arch comes down through the deck: plates over the opening
            for a in (-206, 206): bx(M, a - 9, a + 9, y - .9, y + .9, deck(a), deck(a) + 1.5, D, skip=('b',))
    for k, a in enumerate(X):
        k % (2 if lod == 2 else 1) == 0 and bar(M, (a, -w, hi(a)), (a, w, hi(a)), .5, D, 4)
        if lod < 2 and k < n: bar(M, (a, -w, hi(a)), (X[k + 1], w, hi(X[k + 1])), .3, D, 4); lo(a) > deck(a) + 9 and (bar(M, (a, -w, lo(a)), (X[k + 1], w, lo(X[k + 1])), .35, D, 4), bar(M, (a, w, lo(a)), (X[k + 1], -w, lo(X[k + 1])), .35, D, 4))
    gr = ('#cdc0a8', '#c3b59c', '#d4c8b2', '#bbad94')
    for sx in (-1, 1):   # the pylons: courses of granite, a doorway through, a stepped top
        for sy in (-1, 1):
            x, y = sx * 268, sy * 29.5; t = lambda a, b, h0, h1, f=1.: wall(M, x - a, x + a, y - b, y + b, h0, h1, gr, 4.2, lod, r)
            t(8.6, 5.6, -4, 50); t(9.2, 6.2, 50, 52.4); t(8, 5, 52.4, 78); t(8.6, 5.6, 78, 79.6); t(6.8, 4.2, 79.6, 85); t(5, 3, 85, 88.6)
            for f in (-1, 1):
                for u in (-4, 0, 4): pane(M, 'y', y + f * 5, f, x + u, 62, 1.3, 12, False, '#8a7a5e', lod=2)
                pane(M, 'x', x + f * 8, f, y, 58, 3.2, 13, True, '#8a7a5e', True, 1, ('#e8a860',))
        wall(M, sx * 268 - 8.6, sx * 268 + 8.6, -24, 24, -4, 34, gr, 4.2, lod, r)
        for j in range(1, 7 if sx < 0 else 2):
            x = sx * (268 + 55 * j); [wall(M, x - 2.4, x + 2.4, y - 4, y + 4, -4, deck(x) - 3.2, gr, 5, lod, r) for y in (-16, 16)]; z = deck(x)
            for y in (-20, 20) if lod < 2 else (): bar(M, (x, y, z - 3), (x - sx * 27, y, z - 10), .5, C, 4); bar(M, (x - sx * 27, y, z - 10), (x - sx * 55, y, z - 3), .5, C, 4); [bar(M, (x - sx * 9 * q, y, z - 3), (x - sx * 9 * q, y, z - 3 - 7 * min(q, 6 - q) / 3), .25, C, 4) for q in range(1, 6)]
    for x in (-560, -330, -120, 90, 250):   # gantries with the lanes' lights
        z = deck(x); [bx(M, x - .2, x + .2, y - .2, y + .2, z, z + 7.2, D, skip=('b',)) for y in (-13.9, 13.9)]; bx(M, x - .35, x + .35, -14.1, 14.1, z + 6.6, z + 7.5, D)
        for y, c in ((-11.3, '#8ff0a0'), (-7.9, '#8ff0a0'), (-3, '#ff8a70'), (3, '#ff8a70'), (7.9, '#8ff0a0'), (11.3, '#8ff0a0')): bx(M, x - .5, x + .5, y - .65, y + .65, z + 5.3, z + 6.6, '#3a444a'); [lit(M).face([(x + e * .52, y - .4, z + 5.6), (x + e * .52, y + .4, z + 5.6), (x + e * .52, y + .4, z + 6.3), (x + e * .52, y - .4, z + 6.3)][::e], c) for e in (-1, 1)]
    for x in range(-620, 345, 40):   # lamps on the arch's line, leaning over the road
        z = deck(x)
        for s in (-1, 1): lod < 2 and (bar(M, (x, s * 14.3, z), (x, s * 14.3, z + 7.4), .11, D, 4), bar(M, (x, s * 14.3, z + 7.4), (x, s * 11.6, z + 8), .08, D, 4)); G is not None and bx(G, x - .5, x + .5, s * 11.6 - .22, s * 11.6 + .22, z + 7.75, z + 8.02, '#ffedb8')
    if G is not None: [bx(G, x - .45, x + .45, s * w - .45, s * w + .45, hi(x) + 1, hi(x) + 1.9, '#ffd48a') for x in X for s in (-1, 1)]; [bx(G, x - .4, x + .4, s * 24.6 - .1, s * 24.6 + .1, deck(x) - 1.6, deck(x) - 1, '#ffd48a') for x in range(-630, 345, 30) for s in (-1, 1)]
    return M
def brfence(lod):
    """12 m of the bridge's footway fence: slim pickets, low enough to look over."""
    M = Mk('brfence', lod); c = '#6d7a80'; n = (26, 0)[lod > 0]; [poly(M, [(x, 0, .2), (x + .05, 0, .2), (x + .05, 0, 1.3), (x, 0, 1.3)], c) for x in [-6 + 12 * (k + .5) / n for k in range(n)]]
    for x in (-6, -2, 2, 6) if lod == 0 else (-6, 6): bx(M, x - .08, x + .08, -.08, .08, 0, 1.42, '#59666c', skip=('b',))
    [bx(M, -6, 6, -.06, .06, z, z + .1, '#7d8a90', skip=('w', 'e')) for z in ((.22, 1.32) if lod == 0 else (.7, 1.32))]; return M

# ---------------------------------------------------------------- The Rocks and Walsh Bay
def store(lod, n=5, w=7.2):
    """A row of gabled stores on the cove: sandstone below, brick above, an arched cart door and a hoist to each, tables under lamps in front."""
    M = Mk('store', lod); r = random.Random(5); d = 9; x0 = -n * w / 2
    for k in range(n):
        a, b = x0 + k * w, x0 + (k + 1) * w; m = (a + b) / 2; wall(M, a, b, -d, d, -1.5, 4, CO, 1, lod, r); wall(M, a, b, -d, d, 4, 9.6, (BRK, '#a36855', '#945a48', '#aa6f5a'), 1.4, lod, r); gable(M, a, b, -d, d, 9.6, 3.4, .12, SLT, BRK, 'y'); bx(M, a - .25, a + .25, d, d + .22, -1.5, 9.8, ST_D, skip=('b',)); bx(M, a, b, d, d + .12, 3.85, 4.15, ST_L)
        for s, Y in ((1, d), (-1, -d)):
            pane(M, 'y', Y, s, m, .1, 2, 2.2, True, ST_L, True, lod); [pane(M, 'y', Y, s, m + e, .9, .95, 1.5, (k + i) % 3 > 0, ST_L, True, lod) for i, e in enumerate((-2.3, 2.3))]
            for i, z in enumerate((4.7, 7.5)): bx(M, m - .85, m + .85, *ro(s, Y, .12), z, z + 2, '#3f5a50', skip=('b',)); [pane(M, 'y', Y, s, m + e, z + .2, .95, 1.3, (k * 2 + i + int(e)) % 3 == 0, ST_L, True, lod) for e in (-2.3, 2.3)]
            bar(M, (m, Y, 11.2), (m, Y + s * 1.5, 11.2), .12, DARK, 4); lod < 2 and bar(M, (m, Y + s * 1.4, 11.2), (m, Y + s * 1.4, 9.7), .03, DARK, 3); pane(M, 'y', Y, s, m, 10.1, .8, .5, k % 2 == 0, ST_L, True, lod)
    e = -x0
    for s in (-1, 1): [pane(M, 'x', s * e, s, y, z, 1, 1.6, (int(y) + int(z)) % 4 == 0, ST_L, True, lod) for y in (-6, -2, 2, 6) for z in (1, 5, 7.6)]; [bx(M, s * e * .55 - .5, s * e * .55 + .5, y - .5, y + .5, 10, 14.4, BRK_D) for y in (-5,)]
    bx(M, x0, e, d, d + 5, -1.5, .12, '#a8977c'); [poly(M, [(x0 + k * w + .3, d + .2, 3.5), (x0 + (k + 1) * w - .3, d + .2, 3.5), (x0 + (k + 1) * w - .3, d + 3.6, 2.8), (x0 + k * w + .3, d + 3.6, 2.8)], ('#f1e6cf', '#b5493a', '#f1e6cf', '#2f6b58', '#f1e6cf')[k % 5]) for k in range(n)]
    if lod < 2:
        for k in range(n * 2): x = x0 + (k + .5) * w / 2; cyl(M, x, d + 2.4 + (k % 2) * 1.2, .12, .85, .55, ('#e8dcc4', '#c98d56')[k % 2], 7); [bx(M, x + u - .2, x + u + .2, d + 2.2 + (k % 2) * 1.2, d + 2.6 + (k % 2) * 1.2, .12, .6, '#5a4636') for u in (-.95, .95)]
        for k in range(26): x = x0 + (k + .5) * (2 * e) / 26; bx(lit(M), x - .1, x + .1, d + 4.4, d + 4.6, 3.0 + .25 * abs(math.sin(k * .6)), 3.2 + .25 * abs(math.sin(k * .6)), '#ffe6a8')
        [bar(M, (x, d + 4.5, 0), (x, d + 4.5, 3.4), .05, IRN, 4) for x in (x0 + .2, 0, e - .2)]
    return M
def bond(lod):
    """A bond store: four brick floors over a sandstone foot, a loading bay up the middle, iron shutters, a parapet."""
    M = Mk('bond', lod); r = random.Random(8); X, Y = 13, 8; wall(M, -X, X, -Y, Y, -2, 3.8, CO, 1, lod, r); wall(M, -X, X, -Y, Y, 3.8, 15.4, (BRK, '#a36855', '#945a48', '#a06250'), 1.6, lod, r); bx(M, -X - .25, X + .25, -Y - .25, Y + .25, 15.4, 16.1, ST_L); bx(M, -X - .12, X + .12, -Y - .12, Y + .12, 3.6, 4, ST_L); bx(M, -2.6, 2.6, Y - .4, Y + .25, 16.1, 18, BRK); gable(M, -2.6, 2.6, Y - .4, Y + .25, 18, 1.3, .15, ST_L, BRK, 'y'); hip(M, -X + 1, X - 1, -Y + 1, Y - 1, 16.1, 2.4, 0, SLT)
    for s, q in ((1, Y), (-1, -Y)):
        pane(M, 'y', q, s, 0, .1, 3, 2.3, True, ST_L, True, lod); [bx(M, -1.1, 1.1, *ro(s, q, .12), z, z + 2.2, '#37524a', skip=('b',)) for z in (4.4, 7.2, 10, 12.8)]; bar(M, (0, q, 17), (0, q + s * 2, 17), .16, DARK, 4)
        for i, x in enumerate((-11, -8.2, -5.4, 5.4, 8.2, 11)): [pane(M, 'y', q, s, x, z, 1.25, 1.6, (i * 2 + j) % 3 != 1, ST_L, True, lod) for j, z in enumerate((1, 4.6, 7.4, 10.2, 12.9))]
    for s in (-1, 1): [pane(M, 'x', s * X, s, y, z, 1.2, 1.6, (int(y) + j) % 3 == 0, ST_L, True, lod) for y in (-5.4, -1.8, 1.8, 5.4) for j, z in enumerate((1, 4.6, 7.4, 10.2, 12.9))]
    return M
def tavern(lod):
    """A pub of The Rocks: three floors of sandstone on a corner, an iron-lace balcony on its front and both sides, the bar's windows alight."""
    M = Mk('tavern', lod); r = random.Random(3); X, Y = 9, 7; wall(M, -X, X, -Y, Y, -2, 11.2, CO, 1.1, lod, r); bx(M, -X - .3, X + .3, -Y - .3, Y + .3, 11.2, 11.8, ST_L); bx(M, -X, X, -Y, Y, 11.8, 12.7, ST); bx(M, -3, 3, Y - .5, Y + .1, 12.7, 13.9, ST); gable(M, -3, 3, Y - .5, Y + .1, 13.9, 1, .1, ST_L, ST, 'y'); hip(M, -X + .6, X - .6, -Y + .6, Y - .6, 12.3, 2, 0, SLT); [bx(M, x - .6, x + .6, -4.6, -3.4, 12, 15.6, BRK) for x in (-6, 6)]
    d = 2.6; W = X + d; F = Y + d; bx(M, -W, W, -4, F, 3.6, 3.84, '#8f7352'); roof = '#8fa098'
    for p in ([(-W, F, 7), (W, F, 7), (X, Y, 7.7), (-X, Y, 7.7)], [(W, F, 7), (W, -4, 7), (X, -4, 7.7), (X, Y, 7.7)], [(-W, -4, 7), (-W, F, 7), (-X, Y, 7.7), (-X, -4, 7.7)]): poly(M, p, roof)
    lace(M, 'y', F - .06, -W, W, 6.95, .6, CRM, lod); lace(M, 'y', F - .06, -W, W, 3.95, .9, IRN, lod, True); lace(M, 'y', F - .06, -W, W, 3.5, .5, CRM, lod)
    for s in (-1, 1): at = s * (W - .06); lace(M, 'x', at, -4, F, 6.95, .6, CRM, lod); lace(M, 'x', at, -4, F, 3.95, .9, IRN, lod, True); lace(M, 'x', at, -4, F, 3.5, .5, CRM, lod)
    for x, y in [(-W + .15 + (2 * W - .3) * k / 6, F - .12) for k in range(7)] + [(s * (W - .12), y) for s in (-1, 1) for y in (-3.8, 1.2, 5.6)]: bx(M, x - .07, x + .07, y - .07, y + .07, -1, 7, IRN, skip=('b', 't'))
    for i, x in enumerate((-7.2, -4.6, 4.6, 7.2)): pane(M, 'y', Y, 1, x, .8, 1.6, 2, True, CRM, True, lod); [pane(M, 'y', Y, 1, x, z, 1.2, 1.9, (i + int(z)) % 2 == 0, CRM, False, lod) for z in (4.4, 8.4)]
    [pane(M, 'y', Y, 1, x, z, 1.3, 2.2, True, CRM, False, lod) for x, z in ((-1.6, 4.2), (1.6, 4.2), (0, 8.3))]; pane(M, 'y', Y, 1, 0, .1, 1.8, 2.5, True, '#8e3a2e', True, lod)
    for s in (-1, 1): [pane(M, 'x', s * X, s, y, z, 1.2, 1.9, (j + int(y)) % 3 != 1, CRM, j == 0, lod) for y in (-5, -1.8, 1.4, 4.8) for j, z in enumerate((.9, 4.3, 8.4))]
    [pane(M, 'y', -Y, -1, x, z, 1.1, 1.7, j == 1, CRM, False, lod) for x in (-6, -2, 2, 6) for j, z in enumerate((1, 4.5, 8.4))]; bx(M, -3.4, 3.4, F, F + .12, 2.35, 3.15, '#7a2f26'); bx(lit(M), -3.1, 3.1, F + .12, F + .15, 2.5, 3.0, '#ffdf9a'); [bx(lit(M), x - .16, x + .16, F - 1.2, F - .9, 2.9, 3.25, '#ffe6a8') for x in (-8, -5.5, 5.5, 8)]
    return M
def terr(lod, n=4, w=5.4):
    """Four terrace houses: painted render and stone, a two-storey verandah of iron lace to each, party walls, chimneys, little front gardens."""
    M = Mk('terr', lod); x0 = -n * w / 2; Y = 4; T = ((CRM, '#2f5a4a'), ('#c08a74', CRM), ('#a9bcc0', '#22404e'), ('#d9c7a6', '#7a2f26'), ('#e9cf9c', '#2c4a66'))
    for k in range(n):
        a, b = x0 + k * w, x0 + (k + 1) * w; m = (a + b) / 2; c, t = T[k % 5]; h = 7.2 + .5 * (k % 2); bx(M, a, b, -6, Y, -2, h, c, skip=('b',)); bx(M, a - .1, a + .1, -6.1, Y + 2.1, -2, h + .9, CRM, skip=('b',)); bx(M, a, b, Y - .3, Y, h, h + 1, c, skip=('b',)); bx(M, a, b, Y - .35, Y + .12, h + .9, h + 1.1, CRM); poly(M, [(a, Y - .3, h + .5), (b, Y - .3, h + .5), (b, -6, h - .6), (a, -6, h - .6)], SLT); bx(M, a + .3, a + 1.3, -2.6, -1.8, h, h + 2.4, BRK)
        poly(M, [(a, Y, 6.7), (b, Y, 6.7), (b, Y + 2.1, 6.1), (a, Y + 2.1, 6.1)], ('#8fa098', '#9db0a8')[k % 2]); bx(M, a, b, Y, Y + 2.1, 3.2, 3.4, '#8f7352'); lace(M, 'y', Y + 2, a + .2, b - .2, 6.08, .5, t if k % 2 else CRM, lod); lace(M, 'y', Y + 2, a + .2, b - .2, 3.5, .85, t, lod, True); lace(M, 'y', Y + 2, a + .2, b - .2, 3.15, .45, t if k % 2 else CRM, lod)
        pane(M, 'y', Y, 1, m - .9, .5, 1.5, 1.9, k % 3 != 1, CRM, False, lod); bx(M, m + 1, m + 2, Y, Y + .1, 0, 2.2, t); pane(M, 'y', Y, 1, m + 1.5, 2.3, .9, .4, True, CRM, False, 1); [pane(M, 'y', Y, 1, m + e, 3.5, 1.1, 2.2, (k + i) % 2 == 0, CRM, False, lod) for i, e in enumerate((-1.2, 1.2))]; [pane(M, 'y', -6, -1, m + e, z, 1, 1.5, (k + z) % 3 < 1, CRM, False, lod) for e in (-1.2, 1.2) for z in (.8, 4)]
        bx(M, a, b, Y + 3.8, Y + 4, -1.5, .5, ST_D, skip=('b',)); lod < 2 and lace(M, 'y', Y + 3.9, a, b, .5, .6, IRN, lod, True, .3)
    e = -x0; bx(M, e - .1, e + .1, -6.1, Y + 2.1, -2, 8.2, CRM); [pane(M, 'x', s * (e + .1), s, y, z, 1, 1.5, z > 3, CRM, False, lod) for s in (-1, 1) for y in (-4, 0) for z in (1, 4.4)]; return M
def pier(lod):
    """The shore end of a finger wharf: two long floors of painted boards on a brick foot, big sliding doors, a broad gable with the pier's clock."""
    M = Mk('pier', lod); X, L = 13, 26; C, D, t = '#e2d3ae', '#d4c398', '#3f6a60'; bx(M, -X, X, -L, L, -6, 1, '#8c7c66', skip=('b',)); n = 13 if lod == 0 else 1
    for z0, z1, c in ((1, 5, D), (5, 9.6, C)):
        bx(M, -X, X, -L, L, z0, z1, c, skip=('b', 't')); lod == 0 and [bx(M, -X - .05, X + .05, -L - .05, L + .05, z0 + (z1 - z0) * k / 5, z0 + (z1 - z0) * k / 5 + .08, '#c9b88c', skip=('b', 't')) for k in range(1, 5)]
    bx(M, -X - .2, X + .2, -L - .2, L + .2, 4.85, 5.2, t); gable(M, -X, X, -L, L, 9.6, 4.4, .6, '#7d8a8c', C, 'y'); [bx(M, x - .22, x + .22, L, L + .25, -6, 9.6, t, skip=('b',)) for x in (-X + .2, -7, 7, X - .2)]
    for x in (-10, 0, 10): bx(M, x - 2.1, x + 2.1, L, L + .14, 1, 4.6, t); pane(M, 'y', L + .14, 1, x, 1.4, 3, 2.4, True, t, False, lod)
    [pane(M, 'y', L, 1, x, 5.9, 1.7, 2.2, (int(x) + 20) % 3 != 1, CRM, False, lod) for x in (-11, -8.6, -5, -2.5, 0, 2.5, 5, 8.6, 11)]; cyl_ = [(math.cos(math.tau * k / 14) * 1.35, L + .1, 11.6 + math.sin(math.tau * k / 14) * 1.35) for k in range(14)]; poly(lit(M), cyl_, '#ffe9b4'); lod < 2 and (bar(M, (0, L + .2, 11.6), (0, L + .2, 12.6), .07, DARK, 4), bar(M, (0, L + .2, 11.6), (.7, L + .2, 11.3), .07, DARK, 4))
    for s in (-1, 1): [pane(M, 'x', s * X, s, y, z, 1.8, 2, (j + int(z)) % 3 != 1, CRM, False, lod) for j, y in enumerate(range(-21, 25, 4)) for z in (1.9, 6.2)]
    return M


# ---------------------------------------------------------------- the city
def arcade(lod):
    """York Street's Victorian market hall: 184 m of sandstone arches, an awning over lit shops, copper domes along its roof and the great one in the middle."""
    M = Mk('arcade', lod); r = random.Random(98); X, Y = 92, 14; wall(M, -X, X, -Y, Y, -3, 16.4, CO, 2, lod, r); bx(M, -X - .5, X + .5, -Y - .5, Y + .5, 16.4, 17.4, ST_L); bx(M, -X, X, -Y, Y, 17.4, 18.4, ST); bx(M, -X + 2, X - 2, -8, 8, 18, 20.6, '#8fb0a0'); b = 40; step = 2 * X / b
    for s in (1, -1):
        for k in range(b):
            x = -X + (k + .5) * step; e = (k * 7) % 5; big = k in (0, b // 2 - 1, b // 2, b - 1)
            bx(M, x - step / 2 - .28, x - step / 2 + .28, *ro(s, s * Y, .5), -3, 16.4, ST_L if k % 2 else ST, skip=('b', 't')); pane(M, 'y', s * Y, s, x, .6, 3.3, 2.7, True, '#4a3a2e', False, lod, ('#ffdca6', '#f2c48c', '#ffe8c4')); lod == 0 and [bx(M, x + u - w, x + u + w, *ro(s, s * Y, .14), .6, h, c, skip=('b',)) for u, w, h, c in ((-1.1, .3, 1.5, '#7a4a48'), (-.2, .22, 1.2, '#48626e'), (.9, .4, 1.35 + .1 * e, ('#5f6b4a', '#8a5a3c')[k % 2]))]
            if lod < 2: pane(M, 'y', s * Y, s, x, 5.7, 2.4, 3.6, e > 1, ST_L, True, lod); [pane(M, 'y', s * Y, s, x + u, 12.2, .95, 2, (e + int(u)) % 2 == 0, ST_L, True, max(lod, 1)) for u in (-1, 1)]
            else: pane(M, 'y', s * Y, s, x, 5.7, 2.4, 4.4, e > 1, lod=2)
            k % 2 == 0 and bx(M, x - step / 2 - .4, x - step / 2 + .4, *ro(s, s * Y, .6), 17.4, 19.8, ST_L, skip=('b',))
        poly(M, [(-X, s * Y, 4.9), (X, s * Y, 4.9), (X, s * (Y + 3), 4.3), (-X, s * (Y + 3), 4.3)], '#4a6a5c'); bx(M, -X, X, *ro(s, s * (Y + 2.95), .12), 4.1, 4.55, '#2f4a42')
    for s in (-1, 1): [pane(M, 'x', s * X, s, y, z, 2.2, h, True, ST_L, True, lod) for y in (-9, -3, 3, 9) for z, h in ((.3, 2.6), (5.7, 3.6), (11.8, 2))]
    n = seg(lod, 16, 12, 8); P = lambda R: [(R, 0), (R * .98, R * .35), (R * .84, R * .72), (R * .55, R * 1.04), (R * .2, R * 1.2), (R * .16, R * 1.55), (R * .02, R * 2.1)]
    cyl(M, 0, 0, 18, 25, 10.4, ST, n); cyl(M, 0, 0, 25, 25.8, 11, ST_L, n); dome(M, 0, 0, 25.8, P(9.8), COP, n); [bx(lit(M), math.cos(a) * 10.45 - .7, math.cos(a) * 10.45 + .7, math.sin(a) * 10.45 - .7, math.sin(a) * 10.45 + .7, 20, 23.6, LYS) for a in [math.tau * (k + .5) / 10 for k in range(10)]]
    for x in (-88, -60, -32, 32, 60, 88):
        for y in (-10, 10): cyl(M, x, y, 17.4, 21.6, 2.7, ST, 8); dome(M, x, y, 21.6, P(2.9), ('#7aab95', COP)[int(x) % 3 == 0], seg(lod, 10, 8, 5)); lod < 2 and [bx(lit(M), x + u * 2.5 - .35, x + u * 2.5 + .35, y + v * 2.5 - .35, y + v * 2.5 + .35, 18.6, 20.6, LYS2) for u, v in ((0, 1), (0, -1), (1, 0), (-1, 0))]
    return M
def civic(lod):
    """A sandstone public building: six great columns under a pediment, long wings with tall windows, lamps behind the columns."""
    M = Mk('civic', lod); r = random.Random(12); X, Y = 27, 10; wall(M, -X, X, -Y, Y, -2, 11.5, CO, 1.5, lod, r); bx(M, -X - .4, X + .4, -Y - .4, Y + .4, 11.5, 12.4, ST_L); bx(M, -X, X, -Y, Y, 12.4, 13.4, ST); hip(M, -X + 2, X - 2, -Y + 2, Y - 2, 13, 2.6, 0, SLT)
    for s in (1, -1):
        q = s * Y; y0, y1 = ro(s, q, 5.2); [bx(M, -10 - .5 * k, 10 + .5 * k, *ro(s, q, 5.8 + .5 * k), -2, .9 - .3 * k, ('#cfc0a4', '#beae92')[k % 2], skip=('b',)) for k in range(4)]; n = seg(lod, 12, 8, 5)
        for k in range(6): x = -8.5 + 3.4 * k; cyl(M, x, s * (Y + 4.6), 1.2, 10.2, .74, ('#ddd0b8', '#d2c4aa')[k % 2], n, .62); bx(M, x - .95, x + .95, *ro(s, s * (Y + 3.65), 1.9), .9, 1.25, ST_D); bx(M, x - .95, x + .95, *ro(s, s * (Y + 3.65), 1.9), 10.2, 10.7, ST_L)
        bx(M, -10, 10, y0, y1, 10.7, 12.6, ST_L); gable(M, -10, 10, y0, y1, 12.6, 3.4, .5, SLT, ST, 'y')
        [pane(M, 'y', q, s, x, 1.6, 1.8, 5, True, ST_L, True, lod, ('#ffcf86', '#ffbd6c')) for x in (-6.8, -3.4, 0, 3.4, 6.8)]
        for x in (-24, -20.5, -17, -13.5, 13.5, 17, 20.5, 24): pane(M, 'y', q, s, x, 1.2, 1.5, 3, int(x) % 3 != 0, ST_L, False, lod); pane(M, 'y', q, s, x, 6.8, 1.4, 2.4, int(x) % 3 == 1, ST_L, True, lod); bx(M, x + 1.55, x + 1.95, *ro(s, q, .3), -2, 11.5, ST_L, skip=('b', 't'))
    for s in (-1, 1): [pane(M, 'x', s * X, s, y, z, 1.5, 2.6, z < 3, ST_L, True, lod) for y in (-6, -2, 2, 6) for z in (1.2, 6.8)]
    return M
def parkwall(lod):
    """8 m of the gardens' railing: spears on a sandstone foot between two piers, a lamp on one."""
    M = Mk('parkwall', lod); wall(M, -4, 4, -.3, .3, -1.6, .95, CO, .5, lod); bx(M, -4, 4, -.38, .38, .95, 1.1, ST_L); n = (26, 9, 0)[lod]; [poly(M, [(x - .035, 0, 1.1), (x + .035, 0, 1.1), (x + .035, 0, 2.5), (x, 0, 2.75), (x - .035, 0, 2.5)], IRN) for x in [-3.4 + 6.8 * k / (n - 1) for k in range(n)]]; [bx(M, -3.6, 3.6, -.04, .04, z, z + .07, IRN) for z in (1.35, 2.35)]
    wall(M, -4.5, -3.5, -.5, .5, -1.6, 2.7, CO, .7, lod); bx(M, -4.65, -3.35, -.65, .65, 2.7, 2.95, ST_L); hip(M, -4.5, -3.5, -.5, .5, 2.95, .4, 0, ST_D); bx(lit(M), -4.2, -3.8, -.2, .2, 3.3, 3.8, '#ffe6a8'); bx(M, -4.3, -3.7, -.3, .3, 3.8, 3.92, IRN); return M
def wheel(lod):
    """The fairground on the far shore: a big wheel in lights, twin towers with a rising sun between them, a striped top."""
    M = Mk('wheel', lod); R, H = 19, 22; n = (20, 20, 10)[lod]; P = lambda r, k, y=0: (math.cos(math.tau * k / n) * r, y, H + math.sin(math.tau * k / n) * r)
    for y in (-1, 1): [bar(M, P(R, k, y), P(R, k + 1, y), .14, CRM, 3) for k in range(n)]; [bar(M, (0, y, H), P(R, k, y), .06, CRM, 3) for k in range(0, n, 2)]; [bar(M, (s * 9, y * 3, 0), (0, y * 1.4, H), .35, '#c94f3e', 4) for s in (-1, 1)]
    col = ('#ff9a7a', '#ffe08a', '#8fe0c8', '#ffb0c8', '#9ac4ff')
    for k in range(n): a = P(R + 1.1, k); bx(M, a[0] - .9, a[0] + .9, -.9, .9, a[2] - 1.1, a[2] + .6, ('#d8604a', '#f2b92e', '#3f8a78', '#4a78b0')[k % 4])
    if G is not None:
        for k in range(n * 2): a = math.pi * k / n; [bx(G, math.cos(a) * q - .25, math.cos(a) * q + .25, -1.25, 1.25, H + math.sin(a) * q - .25, H + math.sin(a) * q + .25, col[(k + int(q)) % 5]) for q in (R, 12, 6)]
    for s in (-1, 1): x = 34 + s * 8; wall(M, x - 2.6, x + 2.6, -2.6, 2.6, -2, 19, ('#f0dcae', '#e8cf98'), 2.4, lod); dome(M, x, 0, 19, [(2.9, 0), (2.4, 2), (1, 4), (.2, 8)], '#3f8a9a', 8); [bx(lit(M), x - 1.6, x + 1.6, -2.7, 2.7, z, z + .5, col[int(z) % 5]) for z in (4, 7, 10, 13, 16)]
    bx(M, 28, 40, -1, 1, 9, 12, '#d8604a'); m = 11
    for k in range(m): a, b = math.pi * k / m, math.pi * (k + 1) / m; poly(lit(M), [(34, 1.1, 12), (34 + math.cos(a) * 6.5, 1.1, 12 + math.sin(a) * 6.5), (34 + math.cos(b) * 6.5, 1.1, 12 + math.sin(b) * 6.5)], ('#ffd86a', '#ff8a5a')[k % 2])
    for x, r in ((-34, 11), (58, 9)): cyl(M, x, 0, -2, 5, r, '#f0e2c0', 12); [(lambda a, b: M.face([(x + math.cos(a) * (r + 1), math.sin(a) * (r + 1), 5), (x + math.cos(b) * (r + 1), math.sin(b) * (r + 1), 5), (x, 0, 12)], ('#d8604a', '#f4ead0')[k % 2]))(math.tau * k / 12, math.tau * (k + 1) / 12) for k in range(12)]; [bx(lit(M), x + math.cos(a) * (r + 1) - .3, x + math.cos(a) * (r + 1) + .3, math.sin(a) * (r + 1) - .3, math.sin(a) * (r + 1) + .3, 4.5, 5.1, '#ffe08a') for a in [math.tau * k / 12 for k in range(12)]]
    return M
def cathedral(lod):
    """The sandstone cathedral by the park: a long Gothic nave between buttresses, twin spired towers at its south front (+y), a crossing tower."""
    M = Mk('cathedral', lod); r = random.Random(21); R = '#6f767a'; W = lambda *a, h=2.6: wall(M, *a, CO, h, lod, r); W(-9, 9, -70, 24, -2, 17); gable(M, -9, 9, -70, 24, 17, 10, .4, R, ST, 'y')
    for s in (-1, 1):
        W(*sorted((s * 9, s * 14)), -68, 20, -2, 9); poly(M, [(s * 9, -68, 13), (s * 9, 20, 13), (s * 14.3, 20, 9), (s * 14.3, -68, 9)], R)
        for y in range(-68, 21, 8):
            if -38 < y < -20: continue
            bx(M, *sorted((s * 14, s * 16.2)), y - .6, y + .6, -2, 8, ST_L, skip=('b',)); lod < 2 and (poly(M, [(s * 14.4, y, 10.5), (s * 16, y, 8), (s * 16, y, 9.6), (s * 9, y, 15.5), (s * 9, y, 13.6)], ST_D), cyl(M, s * 15.6, y, 8, 11.5, .6, ST_L, 4, .05))
        for y in range(-64, 18, 8):
            if not -40 < y < -18: pane(M, 'x', s * 14, s, y, 1.6, 1.9, 4, True, ST_L, True, lod, ('#ffc070', '#ffd48a')); pane(M, 'x', s * 9, s, y, 13.4, 1.4, 1.8, True, ST_L, True, lod, ('#e89a6a', '#ffd08a', '#9ab0e0'))
    W(-22, 22, -38, -22, -2, 16); gable(M, -22, 22, -38, -22, 16, 9, .3, R, ST, 'x'); W(-6, 6, -36, -24, 16, 44); [cyl(M, x, y, 44, 52, .9, ST_L, 4, .05) for x in (-5.4, 5.4) for y in (-35.4, -24.6)]; n = seg(lod, 8, 8, 6)
    for s in (-1, 1): [pane(M, 'x', s * 22, s, -30 + e, 4, 1.5, 7, True, ST_L, True, lod) for e in (-4, 0, 4)]; [pane(M, 'x', s * 6, s, -30 + e, 32, 1.6, 7, True, ST_L, True, lod) for e in (-2.2, 2.2)]; [pane(M, 'y', (-24, -36)[s < 0], s, e, 32, 1.6, 7, True, ST_L, True, lod) for e in (-2.2, 2.2)]
    for s in (-1, 1):
        x = s * 12; W(x - 5, x + 5, 22, 32, -2, 44); cyl(M, x, 27, 44, 75, 4.7, '#a8957a', n, .1); [bx(M, x - 5.4, x + 5.4, 21.6, 32.4, z, z + .9, ST_L) for z in (14, 28, 43)]; [cyl(M, x + a, y, 44, 52, .9, ST_L, 4, .05) for a in (-4.4, 4.4) for y in (22.6, 31.4)]; [bx(M, x + a - .8, x + a + .8, 31.6, 33, -2, 30, ST_L, skip=('b',)) for a in (-4.6, 4.6)]
        for z, h in ((4, 6), (17, 7), (31, 8)): [pane(M, 'y', 32, 1, x + a, z, 1.5, h, True, ST_L, True, lod) for a in (-1.7, 1.7)]; [pane(M, 'x', x + s * 5, s, 27 + a, z, 1.5, h, True, ST_L, True, lod) for a in (-1.9, 1.9)]
    W(-7, 7, 24, 28, -2, 24); gable(M, -7, 7, 24, 28, 24, 8, .2, R, ST, 'y'); q = 16; ring = lambda a, b, y, c, N: [N.face([(math.cos(math.tau * (k + 1) / q) * b, y, 17 + math.sin(math.tau * (k + 1) / q) * b), (math.cos(math.tau * k / q) * b, y, 17 + math.sin(math.tau * k / q) * b), (math.cos(math.tau * k / q) * a, y, 17 + math.sin(math.tau * k / q) * a), (math.cos(math.tau * (k + 1) / q) * a, y, 17 + math.sin(math.tau * (k + 1) / q) * a)], c[k % len(c)]) for k in range(q)]; ring(3.3, 4.2, 28.1, (ST_L,), M); ring(1.6, 3.3, 28.12, ('#ffb060', '#e87a6a', '#8aa4e8', '#ffd88a'), lit(M)); ring(0.02, 1.6, 28.12, ('#ffe6a8',), lit(M))
    [pane(M, 'y', 28, 1, x, .2, w, h, x != 0, ST_L, True, lod) for x, w, h in ((-4.6, 1.8, 4), (4.6, 1.8, 4))]; pane(M, 'y', 28, 1, 0, .2, 3.4, 5.4, True, ST_L, True, lod, ('#d88a4a',)); [bx(M, -9 - k, 9 + k, 28, 31 + k * .8, -2, .2 - .35 * k, ('#cfc0a4', '#beae92')[k % 2]) for k in range(4)]; return M
def townhall(lod):
    """The Town Hall: a layered sandstone pile, paired columns, a mansarded porch, a clock tower in four stages under a lantern."""
    M = Mk('townhall', lod); r = random.Random(17); X = 17; wall(M, -X, X, -24, 8, -1, 15, CO, 1.5, lod, r); [bx(M, -X - e, X + e, -24 - e, 8 + e, z, z + .7, ST_L) for z, e in ((5.2, .3), (14.6, .7))]; hip(M, -15, 15, -22, 6, 15.3, 5, .2, SLT); wall(M, -7, 7, 8, 13, -1, 12, CO, 1.5, lod, r); bx(M, -7.4, 7.4, 8, 13.4, 11.6, 12.4, ST_L); gable(M, -6, 6, 8, 13, 12.4, 3.4, .3, ST_D, ST, 'y')
    n = seg(lod, 8, 6, 4); [cyl(M, x, 13.8, .4, 10.8, .55, ST_L, n) for x in (-6, -4.6, -1.7, 1.7, 4.6, 6)]; bx(M, -7.2, 7.2, 13, 14.6, 10.8, 11.8, ST_L); [bx(M, -8 - .5 * k, 8 + .5 * k, 13, 15 + .6 * k, -1, .4 - .3 * k, ('#cfc0a4', '#beae92')[k % 2]) for k in range(5)]; [pane(M, 'y', 13, 1, x, .6, 1.9, 3.4, True, ST_L, True, lod) for x in (-3.1, 0, 3.1)]; [pane(M, 'y', 13, 1, x, 6.6, 1.6, 2.4, True, ST_L, True, lod) for x in (-3.1, 0, 3.1)]
    for s in (-1, 1):
        for x in (8.9, 11.7, 14.6): pane(M, 'y', 8, 1, s * x, 1, 1.4, 2.6, int(x) % 2 == 0, ST_L, True, lod); pane(M, 'y', 8, 1, s * x, 7, 1.5, 4, True, ST_L, True, lod); bx(M, s * x + 1.2, s * x + 1.6, 8, 8.5, -1, 14.6, ST_L, skip=('b', 't'))
        for y in range(-21, 7, 4): pane(M, 'x', s * X, s, y, 1, 1.5, 2.6, y % 3 == 0, ST_L, True, lod); pane(M, 'x', s * X, s, y, 7, 1.6, 4, y % 3 != 0, ST_L, True, lod); bx(M, *sorted((s * X, s * (X + .4))), y + 1.6, y + 2.2, -1, 14.6, ST_L, skip=('b', 't'))
        for y in (-22, 6): bx(M, s * 14.4 - 2.4, s * 14.4 + 2.4, y - 2, y + 2, 15, 18, ST); dome(M, s * 14.4, y, 18, [(2.6, 0), (2.3, 1.6), (1, 3), (.1, 5)], COP, n)
    for z0, z1, a in ((15, 26, 4.2), (26, 34.6, 3.8), (34.6, 42, 3.1)): wall(M, -a, a, 2 - a, 2 + a, z0, z1, CO, 1.5, lod, r); bx(M, -a - .45, a + .45, 2 - a - .45, 2 + a + .45, z1 - .5, z1 + .3, ST_L); [cyl(M, sx * a, 2 + sy * a, z1, z1 + 2.6, .5, ST_L, 4, .05) for sx in (-1, 1) for sy in (-1, 1)]
    for s in (-1, 1):
        for z, w, h, a in ((18, 1.4, 5, 4.2), (36, 1.1, 3.4, 3.1)): [pane(M, 'y', 2 + s * a, s, e, z, w, h, True, ST_L, True, lod) for e in (-1.4, 1.4)]; [pane(M, 'x', s * a, s, 2 + e, z, w, h, True, ST_L, True, lod) for e in (-1.4, 1.4)]
        c = [(math.cos(math.tau * k / 14) * 2, math.sin(math.tau * k / 14) * 2) for k in range(14)]; poly(lit(M), [(a, 2 + s * 3.9, 30.2 + b) for a, b in c], '#fff0c8'); poly(lit(M), [(s * 3.9, 2 + a, 30.2 + b) for a, b in c], '#fff0c8')
    dome(M, 0, 2, 42.2, [(3.2, 0), (3, 2.5), (1.9, 5), (.9, 6.4), (.8, 9), (.05, 14)], COP, seg(lod, 12, 8, 6)); return M


# (near and far only: every level is a draw call and a download; the bridge has one, since its ends are 600 m from its middle)
LEVELS = {f'au_{k}': 2 for k in ('store', 'bond', 'tavern', 'terr', 'pier', 'arcade', 'civic', 'parkwall', 'wheel', 'cathedral', 'townhall', 'brfence', 'stall', 'ferry', 'tower', 'office', 'officeb', 'officec', 'rail', 'yacht', 'liner', 'bus', 'ibis', 'cockatoo', 'kar', 'karb', 'lamp')}; LEVELS.update(au_bridge=1, au_opera=1, au_flag=1, au_bench=1, au_wharf=1)


def levels(path):
    """Also: the bridge's deck and steel carry no building surface (its greys were read as roof slates); its pylons keep their stone."""
    import base64, json
    d = json.load(open(path)); a = d['assets']['au_bridge']; t = bytearray(base64.b64decode(a['osTrim'])); t = bytes(x if x & 15 == 2 else 0 for x in t); a['osTrim'] = base64.b64encode(t).decode(); [d['assets'].pop(f'{k}-lod{i}', None) for k, n in LEVELS.items() for i in ((1, 2) if n == 1 else (1,))]; json.dump(d, open(path, 'w'), separators=(',', ':'))


ALL = [opera, bridge, brfence, store, bond, tavern, terr, pier, arcade, civic, parkwall, wheel, cathedral, townhall]
