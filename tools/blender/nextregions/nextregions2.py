"""The next regions' landmarks, second batch. [new regions, 22 Dec 2026] → models/nextregions/{island,afrika,redwoods}.json
Same helpers, axes and rules as nextregions.py beside it: +Y is the front, a piece along the road runs along x; lettering is left blank; from general knowledge, not a survey.

  island    il_skogafoss (a 60 m fall over an old sea cliff), il_dynjandi (a 100 m fan down its steps): the engine moves their water, see js/engine/falls.js; il_drangar (sea stacks), il_gatklettur (a sea arch),
            il_studlaberg (24 m of basalt columns), il_viti (a lighthouse), il_hengibru (the lagoon's suspension bridge, 108 m along y: the road runs through), il_bru (a one-lane bridge's rails, 24 m along y), il_tunga (a glacier's tongue: place with scale 10),
            il_rett (a round sheepfold), il_hjolabatur (a boat on wheels), il_varda (a cairn), il_stika (the yellow road post), il_skilti (a yellow sign, blank)
  afrika    af_fischer (the volcanic plug, 25 m), af_kati (the bigger tower), af_genge (60 m of red columned cliff), af_mvuke (30 m of steam pipe), af_kisima (a steam well), af_lango (the park gate), af_tao (an arch over the road, blank), af_kilele (the Rift viewpoint),
            af_boda (a motorcycle taxi), af_matatu (a minibus), af_kichuguu (a termite mound), af_tangi (a water tank on its tower), af_kuba (Kigali's ribbed dome), af_uruziga (a roundabout's garden), af_bendera (six flagpoles, plain colours)
  redwoods  rw_hoehle (a giant's hollow foot, 22 m of trunk), rw_tor (the tree you drive through), rw_stamm (a fallen giant, 52 m along x), rw_wurzel (its root plate), rw_stumpf (a stump with the loggers' notches), rw_scheibe (a slice with its rings),
            rw_steg (a boardwalk ring round a living tree), rw_baer (a carved bear), rw_schild (a park sign, blank), rw_laster (a log truck), rw_picknick

    python3 tools/blender/nextregions/nextregions2.py [kit]
"""
import json, math, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nextregions import *
from nextregions import K, tau, new, mix, dim, rock, boulders, wall, scooter, flag, parasol
ROOT = os.path.dirname(B if os.path.basename(B) == 'tools' else os.path.dirname(B))
FALLS = json.loads(re.search(r'export const FALLS = (\{.*?\});', open(os.path.join(ROOT, 'js/engine/falls.js')).read()).group(1))
L2 = lambda lod, a, b: a if lod < 2 else b


# ------------------------------------------------------------------ Iceland
MOSS, MOSS2, BAS, BAS2, BAS3 = '#5f7434', '#74863c', '#4c4744', '#5e5853', '#3c3937'
def at_prof(O, h):
    for (a, o0, w0), (b, o1, w1) in zip(O, O[1:]):
        if h <= b: t = (h - a) / max(1e-6, b - a); return o0 + (o1 - o0) * t, w0 + (w1 - w0) * t
    return O[-1][1], O[-1][2]
def cliff(M, lod, kind, X, sd, bowl, cheek, back):
    """the rock a fall comes over, for the Classic world (js/engine/falls.js headland() is the engine's own): a rounded headland with ledges, mossed where it is level"""
    O = FALLS[kind]; H = O[-1][0]; R = random.Random(sd); nx, nz, nb = L2(lod, (56, 26, 5), (24, 11, 3)); ph = [R.uniform(0, 6) for _ in range(8)]; S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); P = []
    wob = lambda x, k: .5 * math.sin(x * .21 + ph[k]) + .3 * math.sin(x * .53 + ph[k + 1]) + .2 * math.sin(x * 1.31 + ph[k + 2])
    for j in range(nz + nb + 1):
        row = []
        for i in range(nx + 1):
            u = i / nx * 2 - 1; x = math.copysign(abs(u) ** 1.25, u) * X; t = min(1, j / nz); z = H * t; out, half = at_prof(O, z); e = max(0, (abs(x) - half - .6) / (X - half - .6)); off = S(0, .06, e); end = S(.62, 1, e); q = z / 6.5 + wob(x, 4) * .35; f = q - math.floor(q); led = S(.6, .98, f)
            h = z * (1 - cheek * e ** 1.5 + .05 * wob(x, 3) * off) * (1 - .93 * end); y = out - .6 + bowl * S(0, .5, e) * (1 - .4 * t) - 58 * end * end + off * (2.6 * wob(x * 1.4 + z * .1, 1) - 1.9 * led); h = -7 if j == 0 else h; b = max(0, j - nz) / nb
            if b: y -= back * b ** 1.4; h = h + 1.2 * math.sin(b * 3.14) - (h + 5) * S(.35, 1, b)
            row.append(((x, y, h), off, t if not b else 1.2))
        P.append(row)
    for j in range(nz + nb):
        for i in range(nx):
            (a, o, t), (b, _, _), (c, _, _), (d, _, _) = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]; lev = min(1, abs(d[1] - a[1]) / max(.3, abs(d[2] - a[2]))); n = .5 + .5 * wob(a[0] * .5 + a[2] * .11, 2) * math.cos(a[2] * .16 + ph[6]); g = max(0, min(1, (.55 * lev + .75 * n + .35 * t - .42) * 1.7)) if t < 1.1 else 1; g *= o
            k = mix(mix(BAS, BAS2, n), mix('#56682f', '#78893f', .5 + .5 * math.sin(a[0] * .07 + a[2] * .09)), g); k = dim(k, (.62 + .38 * o) * R.uniform(.97, 1.03)); M.face([a, c, b], k); M.face([a, d, c], dim(k, R.uniform(.98, 1.02)))
    # still water for the Classic world, streaked; the engine's moving sheet lies just before it
    n = L2(lod, 13, 5); W = ('#e9eff1', '#d5e0e4', '#f4f7f8', '#c2d1d7')
    for (h0, o0, w0), (h1, o1, w1) in zip(O, O[1:]):
        for i in range(n): u, v = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; M.quad((v * w0, o0, h0), (u * w0, o0, h0), (u * w1, o1, h1), (v * w1, o1, h1), W[(i * 7) % 4])
    w, o = O[0][2], O[0][1]; n = L2(lod, 16, 8); pool = [(w * 1.5 * math.cos(math.pi * i / n), o - 1 + w * .55 * math.sin(math.pi * i / n), .12) for i in range(n + 1)]; M.face(pool, '#8fa8ac'); return M
def sk(lod): M = cliff(new('skogafoss', lod), lod, 'skogafoss', 92, 3, 15, .22, 90); boulders(M, [(-19, 9, 1.6), (18, 11, 2.1), (-26, 14, 1.3), (27, 8, 1.4), (15, 16, 1.0)], (BAS2, BAS, MOSS), 4, lod); return M
def dy(lod): M = cliff(new('dynjandi', lod), lod, 'dynjandi', 118, 5, 8, .55, 110); boulders(M, [(-36, 25, 2.2), (34, 27, 1.8), (-44, 22, 1.5), (42, 21, 2.4), (24, 33, 1.3), (-20, 34, 1.6)], (BAS2, BAS, MOSS), 6, lod); return M
STACK = [(6, BAS3), (30, BAS), (52, BAS2), (90, '#565a3a')]
def drangar(lod):
    M = new('drangar', lod); n, s = L2(lod, (20, 3), (11, 2))
    for i, (x, y, h, r, sq) in enumerate(((0, 0, 64, 13, .7), (-34, 6, 48, 10, .6), (27, -4, 34, 8, .65), (-52, 10, 16, 7, .8), (44, 3, 12, 6, .8))): rock(M, x, y, [(-8, r * 1.25), (h * .1, r * 1.05), (h * .35, r * .85), (h * .62, r * .62), (h * .85, r * .38), (h, r * .14)], STACK, 120 + i, n, s, .16, sq, i * .7, (.02 * (i % 3 - 1), 0), .05, 7, .25, ragged=.26, sides=4 + i % 2)
    return M
def gatklettur(lod):
    M = new('gatklettur', lod); n = L2(lod, 24, 10); R = random.Random(8); m = L2(lod, 6, 3); d = 11      # a headland pierced: an arch along y, its top flat and green
    A = lambda t: (15 * math.cos(math.pi * t), 24 * math.sin(math.pi * t) ** .85); T = [(A(i / n)) for i in range(n + 1)]; J = [R.uniform(-1.2, 1.2) for _ in range(n + 1)]
    def outer(t): return (34 * math.cos(math.pi * t) * (1 if t < .5 else 1.35) + 0, 39 + 3 * math.sin(t * 9) if .2 < t < .85 else 39 * min(1, (t if t <= .2 else 1 - t) / (.2 if t <= .2 else .15)))
    for s in (1, -1):
        for i in range(n):
            for j in range(m):
                P = [];
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): (x0, z0), (x1, z1) = T[a], outer(a / n); q = b / m; P.append((x0 + (x1 - x0) * q, s * (d + J[a] * (.4 + q) + 1.4 * math.sin(a * 1.9 + b)), z0 + (z1 - z0) * q - (4 if a in (0, n) else 0)))
                k = R.choice((BAS, BAS2, BAS3)) if (P[0][2] + P[2][2]) / 2 < 33 else R.choice((BAS2, '#565a3a')); M.face(P[::-1] if s > 0 else P, k)
    for i in range(n):
        a, b = T[i], T[i + 1]; o, q = outer(i / n), outer((i + 1) / n); y0, y1 = d + J[i] * .4, d + J[i + 1] * .4; dz = lambda k: 4 if k in (0, n) else 0; M.quad((a[0], y0, a[1] - dz(i)), (b[0], y1, b[1] - dz(i + 1)), (b[0], -y1, b[1] - dz(i + 1)), (a[0], -y0, a[1] - dz(i)), dim(BAS3, .85))
        w0, w1 = d + J[i] * 1.4, d + J[i + 1] * 1.4; M.quad((o[0], w0 + 1.4 * math.sin(i * 1.9 + m), o[1] - dz(i)), (o[0], -w0 - 1.4 * math.sin(i * 1.9 + m), o[1] - dz(i)), (q[0], -w1 - 1.4 * math.sin((i + 1) * 1.9 + m), q[1] - dz(i + 1)), (q[0], w1 + 1.4 * math.sin((i + 1) * 1.9 + m), q[1] - dz(i + 1)), R.choice(('#6f7f3c', '#7d8a44')) if o[1] > 30 else BAS)
    return M
def columns(M, x0, x1, H, sd, lod, cols, r=.75, depth=3, y0=0, top=None, fan=0.):
    """hexagonal columns shoulder to shoulder, broken off at different heights, stepping forward at the foot"""
    R = random.Random(sd); r = r * L2(lod, 1, 1.9); n = max(2, int((x1 - x0) / (r * 1.62)))
    for row in range(L2(lod, depth, max(1, depth - 1))):
        for i in range(n):
            x = x0 + (i + .5 * (row % 2) + .25) * r * 1.62; y = y0 + row * r * 1.4; u = (x - x0) / (x1 - x0); h = H(u) * (1 - .34 * row ** 1.2 * (.6 + .6 * R.random())) * R.uniform(.93, 1.04)
            if h < .4: continue
            c = R.choice(cols); q = [(x + r * math.cos(tau * (k + .5) / 6), y + r * math.sin(tau * (k + .5) / 6)) for k in range(6)]; ln = fan * (u - .5) * h; t = [(a + ln, b, h) for a, b in q]
            for k in (0, 1, 2, 3, 4, 5):
                if k == 4 and row: continue
                M.quad((*q[k], -2), (*q[(k + 1) % 6], -2), t[(k + 1) % 6], t[k], dim(c, .86 + .1 * (k % 3)))
            M.face(t, top or dim(c, 1.12))
def studlaberg(lod): M = new('studlaberg', lod); columns(M, -12, 12, lambda u: 7 + 6 * math.sin(math.pi * min(1, max(0, u))) ** .8, 5, lod, (BAS2, BAS, '#565049', '#4f4a46'), .62, 4, -2); bx(M, -12.5, 12.5, -6, -1.6, -2, 7.4, BAS); bx(M, -9, 9, -6.5, -2, 7.4, 11.6, BAS); bx(M, -10, 10, -7, -1.8, 11.6, 12.4, MOSS); return M
def viti(lod):
    M = new('viti', lod); bx(M, -5.5, 5.5, -4, 4, -1, 5, WHITE); bx(M, -5.7, 5.7, -4.2, 4.2, 5, 5.6, '#e4e0d6'); bx(M, -2.2, 2.2, -2.2, 2.2, 5, 12.5, WHITE); bx(M, -2.6, 2.6, -2.6, 2.6, 12.5, 13.1, '#e4e0d6')
    for a, b in (((-2.5, -2.5), (2.5, -2.5)), ((2.5, -2.5), (2.5, 2.5)), ((2.5, 2.5), (-2.5, 2.5)), ((-2.5, 2.5), (-2.5, -2.5))): [bar(M, (*a, z), (*b, z), .05, RED, 4) for z in (13.6, 14.1)]
    n = seg(lod, 12, 8, 6); cyl(M, 0, 0, 13.1, 14.2, 1.5, RED, n); cyl(M, 0, 0, 14.2, 16.1, 1.35, '#c8d8dc', n); dome(M, 0, 0, 16.1, [(1.65, 0), (1.3, .7), (.5, 1.2), (.12, 1.5), (0, 2.3)], RED, n); [bx(M, s * 3.6 - .5, s * 3.6 + .5, 4, 4.05, 1.4, 3.2, GLASS) for s in (-1, 1)]; bx(M, -.7, .7, 4, 4.06, -.2, 2.6, RED); [bx(M, -.4, .4, 2.2, 2.25, z, z + 1.2, GLASS) for z in (7, 10)]; return M
def hengibru(lod):
    M = new('hengibru', lod); L, S, H, W = 108, 74, 10.5, 2.55; G = '#8f979a'; n = L2(lod, 22, 10)      # one lane between two towers; no deck: the road itself is the deck
    for y in (-S / 2, S / 2):
        [bx(M, s * W - .35, s * W + .35, y - .45, y + .45, -6, H, '#b8b4aa') for s in (-1, 1)]; bx(M, -W - .35, W + .35, y - .35, y + .35, H - 1.1, H - .2, '#b8b4aa'); bx(M, -W - .9, W + .9, y - 1.1, y + 1.1, -7, -.7, '#a8a49a')
    cab = lambda y: 1.4 + (H - 1.6) * (2 * y / S) ** 2 if abs(y) <= S / 2 else H - .2 - (H - .6) * (abs(y) - S / 2) / (L / 2 - S / 2)
    ys = [-L / 2 + L * i / (n * 2) for i in range(n * 2 + 1)]
    for s in (-1, 1):
        x = s * W; [bar(M, (x, a, cab(a)), (x, b, cab(b)), .08, '#5f676a', 5) for a, b in zip(ys, ys[1:])]; [bar(M, (x, y, .3), (x, y, cab(y)), .022, '#6f777a', 3) for y in ys if abs(y) < S / 2 - .5]
        [bar(M, (x, -L / 2, z), (x, L / 2, z), .045, G, 4) for z in (.35, .75, 1.15)]; [bar(M, (x, y, -.3), (x, y, 1.18), .045, G, 4) for y in [-L / 2 + L * i / (n * 2) for i in range(n * 2 + 1)]]; bx(M, x - .12, x + .12, -L / 2, L / 2, -1.1, -.15, '#7f878a')
        if lod < 2: [bar(M, (x, a, -1.0 if i % 2 else -.2), (x, b, -.2 if i % 2 else -1.0), .035, '#6f777a', 3) for i, (a, b) in enumerate(zip(ys, ys[1:]))]
    [bx(M, -W, W, y - .1, y + .1, -.9, -.6, '#7f878a') for y in ys[::2]]; [bx(M, -W - 1.2, W + 1.2, s * L / 2 - (0 if s < 0 else 3), s * L / 2 + (3 if s < 0 else 0), -4, -.65, '#a8a49a') for s in (-1, 1)]; return M
def bru(lod):
    M = new('bru', lod)
    for s in (-1, 1):
        bx(M, s * 2.4 - .16, s * 2.4 + .16, -12, 12, -.6, .24, CONC); [bar(M, (s * 2.4, y, .2), (s * 2.4, y, 1.1), .05, '#d9b52a', 5) for y in [-12 + 24 * i / L2(lod, 12, 6) for i in range(L2(lod, 12, 6) + 1)]]; [bar(M, (s * 2.4, -12, z), (s * 2.4, 12, z), .05, '#d9b52a', 5) for z in (.65, 1.08)]
        [bx(M, s * 2.55 - .06, s * 2.55 + .06, e - .02, e + .02, .5, 1.5, '#e0b820') for e in (-12.2, 12.2)]
    [bx(M, -2.7, 2.7, y - .4, y + .4, -5, -.55, CONC) for y in (-11.6, 0, 11.6)]; return M
def tunga(lod):
    """a glacier's tongue at a tenth of its size: 900 m long, 420 wide, 330 high; the snout is the front"""
    M = new('tunga', lod); nx, ny = L2(lod, (34, 52), (16, 22)); R = random.Random(4); ph = [R.uniform(0, 6) for _ in range(8)]; P = []
    for j in range(ny + 1):
        v = j / ny; y = 45 - 90 * v; w = 21 * (.62 + .30 * math.sin(math.pi * min(1, v * .8 + .1)) + .25 * v * v) * min(1, .45 + v * 5) ** .5; row = []
        for i in range(nx + 1):
            u = -1 + 2 * i / nx; ice = max(0, 1 - abs(u) ** 2.6) ** .6; zc = 33 * v ** 1.25 + 3.4 * min(1, v * 16) ** .7; step = 1.4 * math.exp(-((v - .56) / .05) ** 2); cr = (.55 + step) * (abs(math.sin(v * 95 + 2.6 * u * u * 3 + math.sin(u * 5 + ph[0]))) - .5) * ice * min(1, v * 9)
            row.append((u * w + 2.4 * math.sin(v * 3 + ph[1]), y + 3.0 * (1 - u * u) * (1 - v) ** 3, (33 * v ** 1.25 - 1.6) + (zc - 33 * v ** 1.25 + 1.6) * ice + cr + R.uniform(-.16, .16) * ice))
        P.append(row)
    for j in range(ny):
        for i in range(nx):
            u, v = -1 + 2 * (i + .5) / nx, (j + .5) / ny; a, b, c, d = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]; ash = max(math.exp(-((u - .28 - .06 * math.sin(v * 7)) / .045) ** 2), math.exp(-((u + .42 + .05 * math.sin(v * 9)) / .04) ** 2), max(0, 1 - v * 13), max(0, (abs(u) - .82) * 6)); up = d[2] - a[2]
            k = mix('#cfe0e8', '#8fb6cc', max(0, min(1, .5 - up * .5 + R.uniform(-.2, .2)))); k = mix(k, '#eef3f5', min(1, v * 1.1) * .7); k = mix(k, '#4a4a4b', min(.85, ash * .9)); M.face([a, c, b], k); M.face([a, d, c], dim(k, R.uniform(.96, 1.04)))
    return M
def rett(lod):
    M = new('rett', lod); n = 14; st = L2(lod, 1.1, 4); C = ('#6a655d', '#5a564f', '#77716a', '#6f7a44')
    def seg_wall(a, b, h=1.25, w=.32, sd=1):
        R = random.Random(sd); d = [b[0] - a[0], b[1] - a[1]]; Ln = math.hypot(*d); d = [d[0] / Ln, d[1] / Ln]; q = (-d[1] * w, d[0] * w); k = max(1, round(Ln / st))
        for i in range(k): p0, p1 = [(a[0] + d[0] * Ln * t, a[1] + d[1] * Ln * t) for t in (i / k, (i + 1) / k)]; hh = h * R.uniform(.88, 1.08); c = R.choice(C); A = [(p0[0] - q[0], p0[1] - q[1]), (p1[0] - q[0], p1[1] - q[1]), (p1[0] + q[0], p1[1] + q[1]), (p0[0] + q[0], p0[1] + q[1])]; [M.quad((*A[j], -.3), (*A[(j + 1) % 4], -.3), (*A[(j + 1) % 4], hh), (*A[j], hh), c) for j in range(4)]; M.face([(*p, hh) for p in A], R.choice(('#74833f', '#6a655d', '#7d8a48')))
    p = lambda r, a: (r * math.cos(a), r * math.sin(a))
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n; seg_wall(p(7, a), p(21, a), sd=i); m = (a + b) / 2; seg_wall(p(21, a), p(21, m), sd=50 + i); seg_wall(p(21, m), p(21, b), sd=70 + i); g = .09; seg_wall(p(7, a), p(7, m - g), sd=90 + i); seg_wall(p(7, m + g), p(7, b), sd=110 + i)
        [bar(M, (*p(7, m - g), z), (*p(7, m + g), z), .05, WOOD, 4) for z in (.4, .8, 1.15)]
    return M
def hjolabatur(lod):
    M = new('hjolabatur', lod); O_, Y = '#d9742a', '#e8e4da'; n = L2(lod, 8, 4); w = lambda t: 1.45 * (1 if t < .62 else max(.25, 1 - ((t - .62) / .38) ** 2 * .8)); P = [(w(i / n), -4.8 + 9.6 * i / n, .3 * max(0, i / n - .6)) for i in range(n + 1)]
    for (a, y0, z0), (b, y1, z1) in zip(P, P[1:]):
        for s in (-1, 1): q = [(s * a, y0, 2.2 + z0), (s * b, y1, 2.2 + z1), (s * b * .8, y1, .85 + z1 * 2.5), (s * a * .8, y0, .85 + z0 * 2.5)]; M.face(q[::-1] if s > 0 else q, O_); r_ = [(s * a, y0, 2.2 + z0), (s * b, y1, 2.2 + z1), (s * b, y1, 2.45 + z1), (s * a, y0, 2.45 + z0)]; M.face(r_ if s > 0 else r_[::-1], Y)
        M.quad((-a, y0, 2.2 + z0), (a, y0, 2.2 + z0), (b, y1, 2.2 + z1), (-b, y1, 2.2 + z1), '#a8a49a'); M.quad((-a * .8, y0, .85 + z0 * 2.5), (-b * .8, y1, .85 + z1 * 2.5), (b * .8, y1, .85 + z1 * 2.5), (a * .8, y0, .85 + z0 * 2.5), dim(O_, .6))
    a = P[0]; M.quad((-a[0] * .8, -4.8, .85), (a[0] * .8, -4.8, .85), (a[0], -4.8, 2.45), (-a[0], -4.8, 2.45), O_); a = P[-1]; M.quad((a[0] * .8, 4.8, .85 + a[2] * 2.5), (-a[0] * .8, 4.8, .85 + a[2] * 2.5), (-a[0], 4.8, 2.45 + a[2]), (a[0], 4.8, 2.45 + a[2]), O_)
    [(wheel(M, s * 1.35, y, .62, .5, '#1e1f21', seg(lod, 12, 9, 6), .13), cyl(M, s * 1.35, y, .5, .7, .16, '#8a8e90', 6)) for s in (-1, 1) for y in (-2.9, 2.0)]; bx(M, -1.0, 1.0, 1.6, 3.2, 2.2, 4.0, Y); bx(M, -1.02, 1.02, 1.9, 3.23, 3.0, 3.7, GLASS); bx(M, -1.1, 1.1, 1.5, 3.3, 4.0, 4.1, O_); [bar(M, (s * 1.35, y, 2.4), (s * 1.35, y, 3.3), .03, '#c8ccce', 4) for s in (-1, 1) for y in (-4.6, -3, -1.4, .2)]; [bar(M, (s * 1.35, -4.6, 3.3), (s * 1.35, 1.4, 3.3), .03, '#c8ccce', 4) for s in (-1, 1)]; [bx(M, -1.1, 1.1, y - .2, y + .2, 2.2, 2.65, '#3a4a5a') for y in (-3.8, -2.6, -1.4, -.2)]; return M
def varda(lod):
    M = new('varda', lod); R = random.Random(6); z = 0
    for i in range(L2(lod, 7, 4)): h = 1.9 / L2(lod, 7, 4); r = .75 * (1 - z / 2.6); n = L2(lod, 6, 4); [boulder_box(M, r * .55 * math.cos(tau * k / n + i), r * .55 * math.sin(tau * k / n + i), z, r * .62, h * 1.1, R) for k in range(n)]; z += h
    boulder_box(M, 0, 0, z, .3, .3, R); return M
def boulder_box(M, x, y, z, r, h, R): a = R.uniform(0, 1.5); q = [(x + r * R.uniform(.8, 1.1) * math.cos(a + tau * k / 5), y + r * R.uniform(.8, 1.1) * math.sin(a + tau * k / 5)) for k in range(5)]; c = R.choice(('#5f5b55', '#6e6961', '#4f4c48', '#77805a')); [M.quad((*q[k], z), (*q[(k + 1) % 5], z), (*q[(k + 1) % 5], z + h), (*q[k], z + h), dim(c, .9 + .04 * k)) for k in range(5)]; M.face([(*p, z + h) for p in q], c)
def stika(lod): M = new('stika', lod); bx(M, -.05, .05, -.03, .03, -.3, .95, '#e8c21e'); bx(M, -.05, .05, .03, .035, .68, .84, WHITE); return M
def skilti(lod): M = new('skilti', lod); [bar(M, (x, 0, -.3), (x, 0, 2.5), .05, '#a8acae', 6) for x in (-.8, .8)]; [(bx(M, -1.3, 1.3, .03, .07, z, z + .48, '#e8c21e'), bx(M, -1.24, 1.24, .07, .1, z + .05, z + .43, '#efce3a'), bx(M, -1.0, .5, .1, .13, z + .2, z + .28, '#2a2c2e')) for z in (1.4, 1.95)]; return M

# ------------------------------------------------------------------ East Africa
RK = ('#8d6550', '#7c5443', '#9b7560', '#6f4c3e', '#936e5b')
def plug(M, x, y, h, r, sd, lod, cols=RK, rings=3):
    """a volcanic plug: a bundle of columns, tallest in the heart, rubble round its foot"""
    R = random.Random(sd); q = r / (rings + .5) * L2(lod, 1, 1.0); S = [(0, 0)] + [(k * q * 1.55 * math.cos(tau * i / (6 * k) + .3 * k), k * q * 1.55 * math.sin(tau * i / (6 * k) + .3 * k)) for k in range(1, L2(lod, rings, max(2, rings - 1)) + 1) for i in range(6 * k)]; q *= L2(lod, 1, 1.2)
    for a, b in S:
        d = min(1, math.hypot(a, b) / (r * 1.5)); H = h * (1 - .80 * d ** 1.7 * R.uniform(.6, 1.1)); c = R.choice(cols); lean = .05 * d; P = [(x + a + q * math.cos(tau * (k + .5) / 6), y + b + q * math.sin(tau * (k + .5) / 6)) for k in range(6)]; br = L2(lod, R.choice((2, 3, 3)), 1); zs = [-1.5] + [H * (i + 1) / br * (R.uniform(.92, 1.05) if i < br - 1 else 1) for i in range(br)]; A = P
        for z0, z1 in zip(zs, zs[1:]):
            s = R.uniform(.88, .99); cx, cy = x + a, y + b; T = [(cx + (p[0] - cx) * s - a * lean, cy + (p[1] - cy) * s - b * lean) for p in A]; [M.quad((*A[k], z0), (*A[(k + 1) % 6], z0), (*T[(k + 1) % 6], z1), (*T[k], z1), dim(c, (.86 + .07 * (k % 3)) * (.92 + .12 * z1 / h))) for k in range(6)]; A = T; c = dim(c, R.uniform(.94, 1.07))
        M.face([(*p, H) for p in A], dim(c, 1.15))
    boulders(M, [(x + r * R.uniform(1.0, 1.7) * math.cos(t), y + r * R.uniform(1.0, 1.7) * math.sin(t), R.uniform(.5, 1.5) * r / 5) for t in [tau * i / 11 for i in range(11)]], cols, sd, lod)
def fischer(lod): M = new('fischer', lod); plug(M, 0, 0, 25, 5.2, 11, lod); return M
def kati(lod): M = new('kati', lod); plug(M, 0, 0, 44, 10, 13, lod, rings=4); plug(M, 13, 4, 22, 5, 14, lod, rings=2); return M
def genge(lod):
    M = new('genge', lod); R = random.Random(3); H = lambda u: 27 + 3 * math.sin(u * 7) + 2 * math.sin(u * 17); columns(M, -30, 30, H, 9, lod, RK, 1.25, 4, -3); bx(M, -30.5, 30.5, -12, -2.5, -2, 25.5, '#7c5443'); bx(M, -31, 31, -14, -3.5, 25.5, 28.5, '#8a7a4a')
    n = L2(lod, 24, 10); f = [(-31 + 62 * i / n, R.uniform(2.4, 5.6)) for i in range(n + 1)]; [M.quad((a, 11 + R.uniform(-1, 1), -1), (b, 11, -1), (b, 2.5, q), (a, 2.5, p), R.choice(('#a8764e', '#9a6a44', '#8f7a48'))) for (a, p), (b, q) in zip(f, f[1:])]; boulders(M, [(-22, 12, 1.4), (-8, 13, 1.0), (6, 12, 1.8), (19, 13, 1.2)], RK, 2, lod); return M
def mvuke(lod):
    M = new('mvuke', lod); C = '#c4c9cb'; n = seg(lod, 10, 7, 5)
    for y, r in ((-.7, .38), (.5, .28)): P = [(-15, y, 1.1), (-4, y, 1.1), (-4, y, 4.6), (4, y, 4.6), (4, y, 1.1), (15, y, 1.1)]; [bar(M, a, b, r, C, n) for a, b in zip(P, P[1:])]; [dome(M, *p, [(r * 1.02, -r * .5), (r * 1.1, 0), (r * .7, r * .7), (0, r * 1.02)], C, n) for p in P[1:-1]]
    [(bx(M, x - .12, x + .12, -1.3, 1.0, -.3, .72, CONC)) for x in (-13, -9, -5.4, 5.4, 9, 13)]; [bar(M, (x, y, -.3), (x, y, 4.2), .1, '#8a8e90', 5) for x in (-3.2, 3.2) for y in (-1.2, .9)]; [bx(M, x - .1, x + .1, -1.3, 1.0, 4.05, 4.22, '#8a8e90') for x in (-3.2, 3.2)]; return M
def kisima(lod):
    M = new('kisima', lod); n = seg(lod, 14, 9, 6); C = '#c4c9cb'; [(cyl(M, x, 0, -.3, 7.5, 1.3, '#d0d4d5', n), dome(M, x, 0, 7.5, [(1.3, 0), (1.1, .5), (.5, .85), (0, .95)], '#d0d4d5', n)) for x in (-4.5, 4.5)]; cyl(M, 0, -4, -.3, 2.4, 1.6, CONC, n); bar(M, (-4.5, 0, 5.5), (4.5, 0, 5.5), .3, C, 8); bar(M, (0, 0, 5.5), (0, -4, 5.5), .3, C, 8); bar(M, (0, -4, 5.5), (0, -4, 2.2), .3, C, 8)
    cyl(M, 0, 3.2, -.3, .5, 1.0, CONC, 8); cyl(M, 0, 3.2, .5, 2.6, .22, '#8a3a2a', 8); [cyl(M, 0, 3.2, z, z + .15, .42, '#8a3a2a', 8) for z in (.6, 1.3, 2.1)]; wheel(M, .35, 3.2, 1.7, .32, '#c8a02a', 8, .04); bar(M, (0, 3.2, 1.9), (4.5, 1.2, 1.9), .16, C, 6); [bar(M, (x, y, 0), (x, y, 1.6), .04, '#8a8e90', 4) for x in (-8, -4, 0, 4, 8) for y in (-7, 6)]; [bar(M, (-8, y, z), (8, y, z), .02, '#8a8e90', 3) for y in (-7, 6) for z in (.5, 1.0, 1.5)]; return M
def thatch_hut(M, x, y, r, h, lod, wallc='#a8764e'):
    n = seg(lod, 16, 10, 7); cyl(M, x, y, -.3, h, r, wallc, n); [cyl(M, x, y, h - .25 + i * r * .42, h + (i + 1) * r * .42, r * (1.38 - .42 * i), ('#94804e', '#a48e5a', '#8a7446')[i], n, r * (1.38 - .42 * (i + 1)) if i < 2 else .05) for i in range(3)]
def lango(lod):
    M = new('lango', lod); S = ('#94765c', '#a5846a', '#836650', '#b0927a'); st, c = L2(lod, (.7, 6), (4, 1))      # the road (8 m) runs through along y
    for s in (-1, 1): wall(M, s * 5.6 - .8, s * 5.6 + .8, -.8, .8, -.3, 3.6, S, 5 + s, st * .8, c); bx(M, s * 5.6 - .95, s * 5.6 + .95, -.95, .95, 3.6, 3.85, '#8a7a64'); wall(M, s * 6.4, s * 13, -.35, .35, -.3, 1.4, S, 9 + s, st, max(1, c // 2))
    bar(M, (-5, 1.3, 1.05), (-.3, 1.3, 1.05), .06, WHITE, 5); [bar(M, (-4.4 + i * 1.1, 1.3, 1.05), (-3.9 + i * 1.1, 1.3, 1.05), .065, RED, 5) for i in range(4)]; bx(M, -5.2, -4.9, 1.1, 1.5, 0, 1.2, '#4a5a44'); thatch_hut(M, 10.2, 4.2, 2.0, 2.4, lod); bx(M, 9.4, 11.0, 6.15, 6.25, .95, 1.9, '#3a2a1e'); bx(M, -11.5, -7.5, 1.4, 1.6, 1.0, 2.6, '#4a5a34'); bx(M, -11.3, -7.7, 1.6, 1.63, 1.15, 2.45, '#5f7040'); [bx(M, x - .1, x + .1, 1.4, 1.6, -.3, 2.8, WOOD_D) for x in (-11.4, -7.6)]; return M
def tao(lod):
    M = new('tao', lod); G_, Y_ = '#2a5a86', '#e0b52a'      # (no green: the engine takes a kit's green for leaves) an arch over the whole road, along y; blank
    for s in (-1, 1): bx(M, s * 6.4 - .55, s * 6.4 + .55, -.55, .55, -.5, 6.3, WHITE); bx(M, s * 6.4 - .7, s * 6.4 + .7, -.7, .7, -.5, .9, G_); [bx(M, s * 6.4 - .61, s * 6.4 + .61, -.61, .61, z, z + .5, c) for z, c in ((2.4, RED), (3.4, Y_), (4.4, G_))]
    n = L2(lod, 12, 6); f = lambda x: 6.3 + 1.7 * (1 - (x / 7) ** 2)
    for i in range(n):
        a, b = -7 + 14 * i / n, -7 + 14 * (i + 1) / n
        for y, s in ((.3, 1), (-.3, -1)): q = [(a, y, 5.6), (b, y, 5.6), (b, y, f(b)), (a, y, f(a))]; M.face(q[::-1] if s > 0 else q, Y_); q = [(a * .95, y * 1.05, 5.8), (b * .95, y * 1.05, 5.8), (b * .95, y * 1.05, f(b) - .3), (a * .95, y * 1.05, f(a) - .3)]; M.face(q[::-1] if s > 0 else q, G_)
        M.quad((a, -.3, f(a)), (b, -.3, f(b)), (b, .3, f(b)), (a, .3, f(a)), Y_); M.quad((a, .3, 5.6), (b, .3, 5.6), (b, -.3, 5.6), (a, -.3, 5.6), Y_)
    return M
def kilele(lod):
    M = new('kilele', lod); bx(M, -8, 8, -5, 3, -2.5, .1, '#a8866a'); wall(M, -8.2, 8.2, -5.4, -5.0, -2.5, .75, ('#94765c', '#a5846a', '#836650'), 5, *L2(lod, (.7, 3), (4, 1))); [bar(M, (x, -5.2, .7), (x, -5.2, 1.25), .04, '#3f6a4a', 4) for x in range(-8, 9, 2)]; bar(M, (-8, -5.2, 1.25), (8, -5.2, 1.25), .045, '#3f6a4a', 5)
    n = seg(lod, 14, 9, 6); [bar(M, (4 + 2.3 * math.cos(tau * i / 6), -1.4 + 2.3 * math.sin(tau * i / 6), 0), (4 + 2.3 * math.cos(tau * i / 6), -1.4 + 2.3 * math.sin(tau * i / 6), 2.5), .09, WOOD_D, 5) for i in range(6)]; [cyl(M, 4, -1.4, 2.3 + i * 1.0, 3.4 + i * 1.0, 3.2 - i * 1.15, ('#94804e', '#a48e5a', '#8a7446')[i], n, 3.2 - (i + 1) * 1.15 if i < 2 else .05) for i in range(3)]; cyl(M, 4, -1.4, .1, .8, .9, '#8a6a48', n); [bx(M, x - 1, x + 1, -3.4, -3.0, .1, .55, WOOD) for x in (-5, -2)]; return M
def boda(lod):
    M = new('boda', lod); n = seg(lod, 14, 10, 6); [wheel(M, 0, y, .31, .28, '#1c1c1e', n, .045) for y in (-.66, .68)]; [cyl(M, 0, y, .25, .37, .06, '#8a8e92', 6) for y in (-.66, .68)]
    [bar(M, (s * .07, .68, .31), (s * .07, .42, .98), .025, '#b8bcbe', 5) for s in (-1, 1)]; bar(M, (0, .42, .95), (0, -.1, .45), .035, '#26282a', 5); bar(M, (0, -.1, .45), (0, -.62, .36), .03, '#26282a', 5); bx(M, -.13, .13, -.15, .22, .28, .58, '#6a6e72'); bx(M, -.16, .16, -.02, .4, .74, .96, '#a82a22'); bx(M, -.13, .13, -.9, .0, .76, .86, '#1e1f21'); bx(M, -.1, .1, -1.0, -.55, .62, .76, '#a82a22'); bx(M, -.2, .2, -1.08, -.8, .86, .9, '#8a8e92'); bar(M, (-.36, .38, 1.06), (.36, .38, 1.06), .018, '#26282a', 5); cyl(M, 0, .54, .84, 1.0, .09, '#e8e4d4', 8); bx(M, -.12, .12, .58, .82, .6, .64, '#a82a22'); bar(M, (.13, .05, .3), (.15, -.85, .34), .04, '#9a9ea0', 6); bar(M, (-.05, -.1, .3), (-.24, -.1, 0), .015, '#6a6e72', 4)
    if lod < 2: [(bar(M, (s * .28, .39, 1.06), (s * .32, .4, 1.24), .01, '#26282a', 3), bx(M, s * .32 - .05, s * .32 + .05, .39, .41, 1.2, 1.29, '#26282a')) for s in (-1, 1)]; bar(M, (0, .52, 1.05), (0, .3, 1.5), .012, '#8a8e92', 4); M.quad((-.24, .5, 1.05), (.24, .5, 1.05), (.2, .36, 1.45), (-.2, .36, 1.45), '#c8d8dc'); M.quad((.24, .5, 1.05), (-.24, .5, 1.05), (-.2, .36, 1.45), (.2, .36, 1.45), '#c8d8dc')
    return M
def matatu(lod):
    M = new('matatu', lod); W_, Y_ = '#ece8de', '#e0b52a'; [cyl_x(M, s * .78, y, .34, .34, .2, '#1e1f21', seg(lod, 14, 10, 6)) for s in (-1, 1) for y in (-1.5, 1.45)]
    P = [(-2.35, .35), (2.3, .35), (2.35, .95), (1.55, 1.15), (1.05, 1.95), (-2.2, 2.0), (-2.38, 1.1)]
    for s in (-1, 1): q = [(s * .84, y, z) for y, z in P]; M.face(q if s > 0 else q[::-1], W_); bxs = [(-2.36, 2.33, .86, 1.0, Y_)]; [bx(M, *sorted((s * .84, s * .855)), a, b, c, d, k) for a, b, c, d, k in bxs]; [bx(M, *sorted((s * .84, s * .857)), a, b, 1.2, 1.75, GLASS) for a, b in ((-2.05, -1.2), (-1.1, -.25), (-.15, .75))]; M.face((lambda t: t if s > 0 else t[::-1])([(s * .858, .82, 1.2), (s * .858, 1.4, 1.2), (s * .858, 1.02, 1.75), (s * .858, .82, 1.75)]), GLASS)
    for (a, z), (b, w) in zip(P, P[1:] + P[:1]): M.quad((-.84, b, w), (.84, b, w), (.84, a, z), (-.84, a, z), W_ if z < 1.9 or w < 1.9 else '#dcd8ce')
    M.quad((.74, 1.52, 1.24), (-.74, 1.52, 1.24), (-.68, 1.12, 1.86), (.68, 1.12, 1.86), GLASS); bx(M, -.7, .7, -2.41, -2.33, 1.25, 1.8, GLASS); [bx(M, s * .6 - .14, s * .6 + .14, 2.33, 2.38, .62, .82, '#f2efe0') for s in (-1, 1)]; [bx(M, s * .72 - .08, s * .72 + .08, -2.43, -2.36, .8, 1.1, RED) for s in (-1, 1)]; bx(M, -.8, .8, 2.32, 2.42, .32, .52, '#5a5e60'); bx(M, -.7, .7, -1.9, .6, 2.0, 2.06, '#5a5e60'); R = random.Random(1); [bx(M, x - .28, x + .28, y - .3, y + .3, 2.06, 2.06 + h, c) for x, y, h, c in ((-.35, -1.4, .4, '#3a6a9a'), (.32, -1.3, .3, '#b8925a'), (-.3, -.6, .28, '#8a3a2a'), (.3, -.5, .45, '#5f7a3a'))]; return M
def cyl_x(M, x, y, z, r, w, c, n):
    P = lambda q: [(y + q * math.cos(tau * k / n), z + q * math.sin(tau * k / n)) for k in range(n)]; A, H = P(r), P(r * .58); a, b = x - w / 2, x + w / 2; [M.quad((a, *A[k]), (b, *A[k]), (b, *A[(k + 1) % n]), (a, *A[(k + 1) % n]), c) for k in range(n)]
    M.face([(b, *p) for p in A], c); M.face([(a, *p) for p in A[::-1]], c); M.face([(b + .02, *p) for p in H], '#a8acae'); M.face([(a - .02, *p) for p in H[::-1]], '#a8acae')
def kichuguu(lod): M = new('kichuguu', lod); n = L2(lod, 11, 7); [rock(M, x, y, [(-.3, r * 1.5), (h * .15, r * 1.1), (h * .5, r * .75), (h * .85, r * .45), (h, r * .15)], [(9, '#a8623e')], sd, n, 2, .16, 1, 0, (ln, 0), .06, 3, .1, sides=7) for x, y, h, r, sd, ln in ((0, 0, 2.6, .8, 31, .06), (.8, .3, 1.5, .55, 32, .1), (-.7, .2, 1.2, .5, 33, -.12))]; return M
def tangi(lod):
    M = new('tangi', lod); n = seg(lod, 14, 9, 6); [bar(M, (sx * 1.5, sy * 1.5, -.3), (sx * 1.2, sy * 1.2, 6), .09, '#6a7a7e', 5) for sx in (-1, 1) for sy in (-1, 1)]; [bar(M, (a * 1.45, b * 1.45, z0), (c * 1.3, d * 1.3, z1), .04, '#6a7a7e', 4) for z0, z1 in ((.6, 3), (3.2, 5.7)) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; bx(M, -1.5, 1.5, -1.5, 1.5, 6, 6.15, '#7a5a3a'); cyl(M, 0, 0, 6.15, 8.4, 1.3, '#26282a', n); [cyl(M, 0, 0, z, z + .12, 1.34, '#2f3234', n) for z in (6.6, 7.2, 7.8)] if lod < 2 else None; dome(M, 0, 0, 8.4, [(1.3, 0), (.8, .4), (.35, .5), (.35, .65), (0, .7)], '#26282a', n); return M
def kuba(lod):
    """Kigali's convention dome: a great low egg of white ribs round a coloured core, on its terraces"""
    M = new('kuba', lod); n = L2(lod, 40, 18); prof = [(33, 0), (33.6, 5), (32.4, 12), (29, 20), (23, 28), (14, 34.5), (5, 37.6), (0, 38)]; cyl(M, 0, 0, -3, .6, 44, '#b8b0a2', n); cyl(M, 0, 0, .6, 1.6, 38, '#c8c0b2', n); C = ('#2f6a8a', '#3f8a6a', '#c8a83a', '#2f6a8a', '#3a7a9a')
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        for k in range(n):
            a, b = tau * k / n, tau * (k + 1) / n; q = [(r * .97 * math.cos(t), r * .97 * math.sin(t), z + 1.6) for r, z, t in ((r0, z0, a), (r0, z0, b), (r1, z1, b), (r1, z1, a))]; M.face(q if r1 > .01 else q[:3], C[(k // L2(lod, 4, 2) + j) % 5] if j < 6 else '#dce4e6')
    m = L2(lod, 11, 6); dens = [(r0 + (r1 - r0) * t, z0 + (z1 - z0) * t) for (r0, z0), (r1, z1) in zip(prof, prof[1:]) for t in (0, .5)]
    for i in range(m):      # the ribs climb in a slant, in one long spiral
        for w in (0, 1):
            P = [(r * math.cos(tau * i / m + w * .28 + .055 * z), r * math.sin(tau * i / m + w * .28 + .055 * z), z + 1.6) for r, z in dens[:-1]]; [bar(M, a, b, .32, '#f2f0ea', 4) for a, b in zip(P, P[1:])]
    [cyl(M, 0, 0, z + 1.4, z + 2.0, r * 1.012, '#f2f0ea', n) for r, z in ((33.5, 4.5), (31, 16))]; [bx(M, 46, 74, -13, 13, -3, 24, '#c8d0d2'), bx(M, 45.6, 74.4, -13.4, 13.4, 24, 25, WHITE)]; [bx(M, 45.8, 74.2, -13.2, 13.2, z, z + .8, WHITE) for z in range(3, 24, 4)]; [bx(M, 46 + 28 * i / 8 - .15, 46 + 28 * i / 8 + .15, 13, 13.3, -3, 24, WHITE) for i in range(9)] if lod < 2 else None; return M
def uruziga(lod):
    M = new('uruziga', lod); n = seg(lod, 28, 18, 10); cyl(M, 0, 0, -.5, .18, 11, '#e4e0d6', n); cyl(M, 0, 0, .18, .4, 10.6, '#5f8a3a', n); R = random.Random(2)
    for r, c in ((8.6, '#c23a5a'), (6.6, '#e0b52a'), (4.8, '#7a3a8a')): [dome(M, r * math.cos(tau * i / (n * 2)), r * math.sin(tau * i / (n * 2)), .38, [(.42, 0), (.36, .28), (0, .45)], dim(c, R.uniform(.85, 1.1)), 5) for i in range(n * L2(lod, 2, 1))]
    cyl(M, 0, 0, .4, 1.0, 3.0, '#c8c0b2', n); cyl(M, 0, 0, 1.0, 1.05, 2.7, '#7fb0bc', n); cyl(M, 0, 0, 1.0, 2.4, .35, '#c8c0b2', 8); cyl(M, 0, 0, 2.4, 2.6, 1.2, '#c8c0b2', n, 1.35); [bar(M, (0, 0, 2.6), (.75 * math.cos(tau * i / 8), .75 * math.sin(tau * i / 8), 3.6), .035, '#dfeaee', 4) for i in range(8)]; [bar(M, (.75 * math.cos(tau * i / 8), .75 * math.sin(tau * i / 8), 3.6), (1.5 * math.cos(tau * i / 8), 1.5 * math.sin(tau * i / 8), 2.6), .03, '#dfeaee', 4) for i in range(8)]; return M
def bendera(lod):
    M = new('bendera', lod); n = L2(lod, 6, 2); C = ('#2f6a42', '#e0b52a', '#2f5a9a', '#c0392b', '#e8e4da', '#2f8a9a')
    for i in range(6):
        x = -7.5 + 3 * i; bx(M, x - .25, x + .25, -.25, .25, -.3, .3, CONC); bar(M, (x, 0, .3), (x, 0, 8), .05, '#d8dcde', 6); p = lambda u, v: (x + .05 + 1.9 * u, .22 * math.sin(u * 5 + i), 6.6 + 1.25 * v - .25 * u * u)
        for k in range(n): a, b = k / n, (k + 1) / n; q = [p(a, 0), p(b, 0), p(b, 1), p(a, 1)]; M.face(q, C[i]); M.face(q[::-1], C[i])
    return M

# ------------------------------------------------------------------ the redwoods
BK, BK2, BK3, HEART, HEART2, CHAR = '#6d4d3c', '#7c5b48', '#594030', '#b0673f', '#c98a5c', '#211b18'
def trunk(M, h, r0, r1, sd, lod, hole=None, flute=.09, top=True, base=1.55, x=0, y=0):
    """a redwood's trunk: flutes that deepen towards a spreading foot, long fibrous strips of bark. hole(a, z) → true where it is open"""
    R = random.Random(sd); n = L2(lod, 40, 16); m = L2(lod, 22, 9); ph = [R.uniform(0, 6) for _ in range(4)]; Zs = [-1.2] + [h * (j / m) ** 1.5 for j in range(m + 1)]; rad = lambda z: (r1 + (r0 - r1) * (1 - max(0, z) / h)) * (1 + (base - 1) * math.exp(-max(0, z) / (r0 * .75)))
    def p(k, j): a = tau * k / n; z = Zs[j]; f = 1 + flute * (.4 + 1.1 * math.exp(-max(0, z) / (r0 * 1.2))) * (abs(math.sin(a * 5 + ph[0] + .02 * z)) * 1.3 - .7 + .5 * math.sin(a * 3 + ph[1])); r = rad(z) * f; return (x + r * math.cos(a), y + r * math.sin(a), z), a
    strip = [mix(BK, R.choice((BK2, BK3)), R.uniform(0, .75)) for _ in range(n)]      # bark in long strips, not bricks
    for j in range(len(Zs) - 1):
        for k in range(n):
            (a, t), (b, _), (c, _), (d, _) = p(k, j), p(k + 1, j), p(k + 1, j + 1), p(k, j + 1); mid = (Zs[j] + Zs[j + 1]) / 2
            if hole and hole((t + math.pi / n + math.pi) % tau - math.pi, mid): continue
            q = mix(dim(strip[k], R.uniform(.96, 1.04)), '#5f6a38', .45 * max(0, 1 - mid / 4.5) * (.5 + .5 * math.sin(k * 1.3 + ph[2]))); M.face([a, b, c], q); M.face([a, c, d], dim(q, R.uniform(.98, 1.02)))
    if top: t = [p(k, len(Zs) - 1)[0] for k in range(n)]; t = [(q[0], q[1], q[2] + (R.uniform(-1.2, 1.8) if lod < 2 else 0)) for q in t]; o = [p(k, len(Zs) - 1)[0] for k in range(n)]; [M.quad(o[k], o[(k + 1) % n], t[(k + 1) % n], t[k], BK3) for k in range(n)]; [M.face([t[k], t[(k + 1) % n], (x, y, h - .8)], HEART if k % 2 else HEART2) for k in range(n)]
    return rad
def hoehle(lod):
    M = new('hoehle', lod); op = lambda a, z: abs(a - math.pi / 2) < .34 * max(0, 1 - z / 5.2) ** .6 and z < 5.2; rad = trunk(M, 22, 3.6, 2.9, 5, lod, op, top=True); n = 10      # the burnt room inside
    for k in range(n): a, b = tau * k / n, tau * (k + 1) / n; r = 2.5; q = [(r * math.cos(a), r * math.sin(a), -.2), (r * math.cos(b), r * math.sin(b), -.2), (r * .5 * math.cos(b), r * .5 * math.sin(b), 6), (r * .5 * math.cos(a), r * .5 * math.sin(a), 6)]; M.face(q[::-1], CHAR); M.face([(0, 0, .02), q[0], q[1]], '#3a2a20')
    R = random.Random(3); [bar(M, (s * 1.3 * (1 - i / 7) * 1.25, 4.6 - i * .16, .2 + i * .75), (s * 1.3 * (1 - (i + 1) / 7) * 1.25, 4.6 - (i + 1) * .16, .2 + (i + 1) * .75), .34, CHAR, 5) for s in (-1, 1) for i in range(6)]; return M
def tor(lod):
    M = new('tor', lod); w, h = 1.45, 2.9; r_ = 3.5      # the opening runs along y: 2.4 m clear, wide enough for a car, just
    op = lambda a, z: z < h + .4 and min(abs(a - math.pi / 2), abs(a + math.pi / 2)) < .30 * (1 if z < h - .5 else .6); trunk(M, 26, r_, 2.7, 8, lod, op); [bx(M, *sorted((s * 1.2, s * 1.9)), -4.6, 4.6, -.3, h, HEART if s < 0 else HEART2) for s in (-1, 1)]; bx(M, -1.9, 1.9, -4.3, 4.3, h, h + .6, HEART); return M
def lyingtrunk(M, L, r0, r1, sd, lod):
    R = random.Random(sd); n = L2(lod, 20, 10); m = L2(lod, 26, 10); ph = R.uniform(0, 6); lay = [mix(BK, R.choice((BK2, BK3)), R.uniform(0, .75)) for _ in range(n)]
    def p(k, j): a = tau * k / n; t = j / m; r = r0 + (r1 - r0) * t; f = 1 + .06 * math.sin(a * 6 + ph) + .03 * math.sin(a * 11 + t * 4); return (-L / 2 + L * t, r * f * math.cos(a) + .5 * math.sin(t * 3), r * f * math.sin(a) + r * .72 - .02 * L * t * 0), a
    for j in range(m):
        for k in range(n):
            (a, t), (b, _), (c, _), (d, _) = p(k, j), p(k + 1, j), p(k + 1, j + 1), p(k, j + 1); up = max(0, math.sin(t)); q = mix(dim(lay[k], R.uniform(.96, 1.04)), mix('#566f30', '#6f8a3c', .5 + .5 * math.sin(j * .9 + k)), min(.95, max(0, up - .35 + .3 * math.sin(j * .55 + k * .8)) * 2.4)); M.face([a, b, c][::-1], q); M.face([a, c, d][::-1], dim(q, R.uniform(.93, 1.07)))
    return p, n, m
def fern(M, x, y, z, s, lod, R):
    for k in range(L2(lod, 8, 4)): a = tau * k / L2(lod, 8, 4) + R.random(); c, q = math.cos(a), math.sin(a); w = .16 * s; A = [(x, y, z), (x + c * s * .5, y + q * s * .5, z + s * .55), (x + c * s, y + q * s, z + s * .3)]; g = R.choice(('#4f7a34', '#5f8a3c', '#44692c')); P = [A[0], (A[1][0] - q * w, A[1][1] + c * w, A[1][2]), A[2], (A[1][0] + q * w, A[1][1] - c * w, A[1][2])]; M.face(P, g); M.face(P[::-1], dim(g, .8))
def stamm(lod):
    M = new('stamm', lod); p, n, m = lyingtrunk(M, 52, 2.3, 1.1, 4, lod); e = [p(k, m)[0] for k in range(n)]; c = tuple(sum(q[i] for q in e) / n for i in range(3)); [M.face([e[k], e[(k + 1) % n], c][::-1], HEART2 if k % 2 else HEART) for k in range(n)]; roots(M, -26, 1.65, 4.3, lod, 7); R = random.Random(9); [fern(M, R.uniform(-22, 24), R.choice((-1, 1)) * R.uniform(2.0, 3.2), 0, R.uniform(.7, 1.2), lod, R) for _ in range(L2(lod, 18, 7))]; [fern(M, x, R.uniform(-.4, .4), 1.65 + (2.3 - 1.2 * (x + 26) / 52) * .93, .6, lod, R) for x in (-15, -6, 3, 12)]; return M
def roots(M, x, zc, r, lod, sd):
    """the plate a tree tears up as it falls, standing on edge, facing −x"""
    R = random.Random(sd); n = L2(lod, 18, 9); P = [(r * R.uniform(.78, 1.12) * math.cos(tau * k / n), r * R.uniform(.78, 1.12) * math.sin(tau * k / n)) for k in range(n)]; f = lambda q, d, s=1.: (x + d, q[0] * s, max(-.4, zc + q[1] * s))
    for k in range(n): a, b = P[k], P[(k + 1) % n]; M.face([f(a, -.5), f(b, -.5), (x - 1.3, 0, zc)][::-1], R.choice(('#5a4030', '#6a4a34', '#4a3426'))); M.quad(f(a, .5), f(b, .5), f(b, -.5), f(a, -.5), '#4a3426'); M.face([f(a, .5), f(b, .5), (x + 1.6, 0, zc)], R.choice(('#6a4a34', '#5a4030')))
    for k in range(L2(lod, 26, 9)): t = R.uniform(0, tau); q = (math.cos(t), math.sin(t)); a, b = r * R.uniform(.2, .8), r * R.uniform(1.0, 1.35); bar(M, f(q, -.9, a), (x - R.uniform(.8, 2.0), q[0] * b, max(-.2, zc + q[1] * b)), R.uniform(.12, .3), R.choice((BK3, BK)), 5)
def wurzel(lod): M = new('wurzel', lod); roots(M, 0, 2.6, 3.9, lod, 12); bar(M, (.6, 0, 2.5), (5.5, 0, 2.0), 1.25, BK, L2(lod, 14, 8)); cap = [(5.5, 1.25 * math.cos(tau * k / 12), 2.0 + 1.25 * math.sin(tau * k / 12)) for k in range(12)]; M.face(cap, HEART2); return M
def rings(M, c, r, n, axis, lod, cols=('#b9744a', '#ad6843'), q=13):
    q = L2(lod, q, 3)
    for i in range(q):
        a, b = r * i / q, r * (i + 1) / q
        for k in range(n):
            s, t = tau * k / n, tau * (k + 1) / n; F = (lambda v, u: (c[0] + v * math.cos(u), c[1] + v * math.sin(u), c[2])) if axis == 'z' else (lambda v, u: (c[0] - v * math.cos(u), c[1], c[2] + v * math.sin(u))); P = [F(a, s), F(b, s), F(b, t), F(a, t)]; M.face(P if i else P[1:], dim(cols[i % 2] if i < q - 1 else BK3, 1 - .02 * i))
def stumpf(lod):
    M = new('stumpf', lod); trunk(M, 3.1, 2.5, 2.3, 21, lod, top=False, base=1.5); rings(M, (0, 0, 2.98), 2.9, L2(lod, 26, 12), 'z', lod, ('#8f7a62', '#7d6a54')); [bx(M, x - .35, x + .35, y, y + .28, 1.7, 1.95, CHAR) for x, y in ((-.9, 2.35), (1.0, 2.3))]; R = random.Random(5); [fern(M, 3.6 * math.cos(t), 3.6 * math.sin(t), 0, .9, lod, R) for t in (0, 1.2, 2.6, 3.9, 5.2)]; [fern(M, x, y, 3.1, .7, lod, R) for x, y in ((.8, .9), (-1.1, -.4))]; return M
def scheibe(lod):
    M = new('scheibe', lod); n = L2(lod, 30, 14); r = 1.6; c = (0, .24, 2.05); [M.quad((r * math.cos(a), .24, 2.05 + r * math.sin(a)), (r * math.cos(b), .24, 2.05 + r * math.sin(b)), (r * math.cos(b), -.24, 2.05 + r * math.sin(b)), (r * math.cos(a), -.24, 2.05 + r * math.sin(a)), BK) for a, b in [(tau * (k + 1) / n, tau * k / n) for k in range(n)]]; rings(M, c, r, n, 'y', lod); M.face([(r * math.cos(tau * k / n), -.24, 2.05 + r * math.sin(tau * k / n)) for k in range(n)], HEART)
    [bx(M, s * 1.25 - .14, s * 1.25 + .14, -.4, .4, -.3, 1.15, WOOD_D) for s in (-1, 1)]; bx(M, -1.5, 1.5, -.35, .35, .32, .5, WOOD_D); [bx(M, .25 + .28 * i, .31 + .28 * i, .25, .29, 2.0, 2.1, WHITE) for i in range(4)]; bx(M, 1.95, 2.9, -.05, .05, .9, 1.5, '#5a3a26'); bx(M, 2.35, 2.5, -.05, .05, -.3, .9, WOOD_D); return M
def steg(lod):
    M = new('steg', lod); n = L2(lod, 26, 14); p = lambda r, k: (r * math.cos(tau * k / n), r * math.sin(tau * k / n))
    for k in range(n):
        if k == n // 4: a, b = p(6.4, k), p(9.5, k + .5); continue
        A, C, D, E = p(4.6, k), p(6.4, k), p(6.4, k + 1), p(4.6, k + 1); M.quad((*A, .4), (*C, .4), (*D, .4), (*E, .4), '#a8805a' if k % 2 else '#9a7450'); M.quad((*C, -.3), (*D, -.3), (*D, .4), (*C, .4), WOOD_D); M.quad((*E, -.3), (*A, -.3), (*A, .4), (*E, .4), WOOD_D)
        for r in (4.65, 6.35): q, w = p(r, k), p(r, k + 1); bar(M, (*q, .4), (*q, 1.4), .06, WOOD, 4); [bar(M, (*q, z), (*w, z), .045, WOOD, 4) for z in (.9, 1.38)]
    a = tau * (n // 4 + .5) / n; c, s = math.cos(a), math.sin(a); Q = lambda u, v, z: (c * v - s * u, s * v + c * u, z); M.quad(Q(-.8, 9, .02), Q(-.8, 4.7, .4), Q(.8, 4.7, .4), Q(.8, 9, .02), '#a8805a'); M.quad(Q(.8, 9, .02), Q(.8, 4.7, .4), Q(-.8, 4.7, .4), Q(-.8, 9, .02), '#a8805a'); return M
def baer(lod):
    M = new('baer', lod); n = L2(lod, 11, 7); F, D = '#6a4228', '#8a5a38'; cyl(M, 0, 0, -.2, .55, .85, BK, n, .8); cyl(M, 0, 0, .55, .58, .78, HEART2, n); dome(M, 0, 0, .55, [(.5, 0), (.66, .35), (.68, .8), (.56, 1.25), (.42, 1.5), (.3, 1.62)], F, n); dome(M, 0, .05, 2.02, [(.26, 0), (.4, .2), (.42, .42), (.32, .65), (0, .78)], F, n); [dome(M, s * .3, 0, 2.62, [(.1, 0), (.13, .1), (0, .22)], F, 6) for s in (-1, 1)]; bar(M, (0, .35, 2.32), (0, .66, 2.27), .16, D, 7, ) ; dome(M, 0, .66, 2.24, [(.07, 0), (.08, .06), (0, .12)], CHAR, 5); [dome(M, s * .15, .4, 2.46, [(.035, 0), (.04, .03), (0, .07)], CHAR, 4) for s in (-1, 1)]
    [(bar(M, (s * .55, .1, 1.75), (s * .5, .62, 1.35), .15, F, 6), dome(M, s * .5, .64, 1.22, [(.1, 0), (.19, .1), (.16, .24), (0, .32)], D, 7), dome(M, s * .42, .84, .56, [(.14, 0), (.24, .12), (.2, .3), (0, .38)], D, 7), bar(M, (s * .35, .35, .8), (s * .42, .85, .72), .2, F, 6)) for s in (-1, 1)]; return M
def schild(lod): M = new('schild', lod); [cyl(M, s * 1.9, 0, -.3, 2.3, .2, BK, 9) for s in (-1, 1)]; bx(M, -1.75, 1.75, -.1, .1, .8, 2.05, '#54422e'); bx(M, -1.6, 1.6, .1, .13, .92, 1.93, '#665239'); [bx(M, -1.1, 1.1 - .5 * i, .13, .145, 1.55 - .32 * i, 1.63 - .32 * i, '#d8b45a') for i in range(2)]; return M
def laster(lod):
    M = new('laster', lod); C = '#2f5a42'; n = seg(lod, 12, 9, 6); [cyl_x(M, s * .98, y, .5, .5, .3, '#1e1f21', n) for s in (-1, 1) for y in (5.6, 2.2, .9, -5.4, -6.7)]; [bx(M, s * .45 - .08, s * .45 + .08, -7.4, 6.2, .75, .95, '#2a2c2e') for s in (-1, 1)]; bx(M, -.75, .75, 4.7, 6.5, .9, 1.95, C); bx(M, -1.15, 1.15, 3.1, 4.7, .9, 2.95, C); bx(M, -1.0, 1.0, 4.68, 4.74, 2.05, 2.8, GLASS); [bx(M, *sorted((s * 1.15, s * 1.17)), 3.4, 4.5, 2.0, 2.75, GLASS) for s in (-1, 1)]; bx(M, -1.2, 1.2, 6.5, 6.7, .55, .95, '#c8ccce'); bx(M, -.55, .55, 6.5, 6.55, 1.0, 1.85, '#c8ccce'); [bx(M, s * .72 - .13, s * .72 + .13, 6.4, 6.54, 1.15, 1.4, '#f2efe0') for s in (-1, 1)]; [cyl(M, s * 1.0, 2.95, 1.0, 3.7, .09, '#c8ccce', 6) for s in (-1, 1)]
    for y in (1.5, -6.0): bx(M, -1.25, 1.25, y - .15, y + .15, .95, 1.2, '#8a3a2a'); [bx(M, s * 1.2 - .06, s * 1.2 + .06, y - .1, y + .1, 1.2, 2.9, '#8a3a2a') for s in (-1, 1)]
    for x, z, r in ((0, 2.15, .95),) if False else ((-.55, 1.75, .55), (.58, 1.72, .52), (0, 2.6, .5)): bar(M, (x, -7.6, z), (x, 2.7, z), r, BK2 if x else BK, L2(lod, 12, 7)); [M.face([(x + r * .98 * math.cos(t), y, z + r * .98 * math.sin(t)) for t in ([tau * k / 12 for k in range(12)] if y < 0 else [-tau * k / 12 for k in range(12)])], HEART2) for y in (-7.61, 2.71)]
    return M
def picknick(lod): M = new('picknick', lod); bx(M, -1.1, 1.1, -.42, .42, .72, .8, HEART); [bx(M, -1.1, 1.1, *sorted((s * .62, s * .95)), .42, .5, HEART) for s in (-1, 1)]; [(bx(M, x - .05, x + .05, -.9, .9, .34, .42, WOOD_D), bar(M, (x, -.7, 0), (x, -.25, .74), .05, WOOD_D, 4), bar(M, (x, .7, 0), (x, .25, .74), .05, WOOD_D, 4)) for x in (-.75, .75)]; return M


KITS = {'island': ('il', dict(skogafoss=sk, dynjandi=dy, drangar=drangar, gatklettur=gatklettur, studlaberg=studlaberg, viti=viti, hengibru=hengibru, bru=bru, tunga=tunga, rett=rett, hjolabatur=hjolabatur, varda=varda, stika=stika, skilti=skilti)),
        'afrika': ('af', dict(fischer=fischer, kati=kati, genge=genge, mvuke=mvuke, kisima=kisima, lango=lango, tao=tao, kilele=kilele, boda=boda, matatu=matatu, kichuguu=kichuguu, tangi=tangi, kuba=kuba, uruziga=uruziga, bendera=bendera)),
        'redwoods': ('rw', dict(hoehle=hoehle, tor=tor, stamm=stamm, wurzel=wurzel, stumpf=stumpf, scheibe=scheibe, steg=steg, baer=baer, schild=schild, laster=laster, picknick=picknick))}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.export_lods(f'models/nextregions/{kit}.json', {f'{pre}_{n}': tuple([f(l).obj()] for l in (0, 2)) for n, f in fns.items()}, scale=50, note=f'The next regions ({kit}) — tools/blender/nextregions/nextregions2.py')


if __name__ == '__main__': main()
