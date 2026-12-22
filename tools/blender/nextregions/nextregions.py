"""The next regions' landmarks, first batch. [new regions, 22 Dec 2026] → models/nextregions/{canarias,vietnam,lemmon,patios}.json
Built on the other rows' helpers (kitlib: Z up, metres, real scale, vertex colours). Origin: the foot's centre on the ground; the front faces +Y (a piece along the road runs along x).
Two levels of detail. From general knowledge of the places, not from a survey. Nothing here is on a route yet. Lettering is left blank.

  canarias  gk_cinchado (Teide's top-heavy rock, 27 m), gk_catedralroca (the tall cluster beside it), gk_roques (a wall of fins), gk_dedo (one pinnacle), gk_cono (a cinder cone with its crater, 330 m across),
            gk_conoroto (a smaller one, breached), gk_teleferico (the cable car's lower station), gk_pilona (a pylon), gk_domos (the observatory's white domes), gk_mirador (a lava-stone viewpoint), gk_salinas (salt pans)
  vietnam   vk_haivan (the pass's brick gate), vk_bunker (a pillbox), vk_tranquoc (the eleven-storey brick stupa), vk_thaprua (the turtle tower), vk_thehuc (the red bridge, 45 m along x), vk_cotco (the flag tower),
            vk_xemay, vk_xemayhang (a scooter; one loaded high), vk_xemay5 (five parked), vk_thuyen (a sampan), vk_cotdien (a power pole and its tangle), vk_moc (a kilometre stone), vk_ganh (shoulder baskets), vk_denlong (lanterns over the street)
  lemmon    lm_hoodoos (Windy Point's spires), lm_hoodoo1, lm_hoodoo2, lm_roca (a balanced boulder), lm_pretil (8 m of stone guard wall), lm_mirador (the overlook), lm_torre (a stone fire lookout), lm_domos (the sky centre), lm_silla (the ski lift's top)
  patios    pk_peaje (the toll plaza: the road runs through under its roof; place it with lateralM 0, facing 'along', overRoad), pk_torre1 … 4 (brick towers), pk_ciudad1 … 3 (800 m squares of the far city, for the plain below; many, by lat and lon), pk_arepas, pk_jugos (stalls), pk_baranda (6 m of viewpoint rail), pk_bicis (a rack of bikes)

    python3 tools/blender/nextregions/nextregions.py [kit]        (pip install bpy)        look: python3 tools/polish/models.py models/nextregions/canarias.json out.jpg gk_cinchado,40,10 …
"""
import math, os, random, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ('italia', 'france', ''): sys.path.insert(0, os.path.join(B, d))
from france import K, bar, bx, cyl, dome, gable, hip, seg
from italia import wheel
rgb = K.rgb
WHITE, OFF, STONE, STONE_D, IRON, GLASS, BRICK, BRICK_D, TILE, RED, WOOD, WOOD_D, CONC = '#f3f0e8', '#dcd6c8', '#9a9284', '#7a7468', '#34383a', '#2c3a44', '#a8644a', '#8a4e3a', '#8a4636', '#b8322a', '#8a6440', '#5a4030', '#b4b0a6'
tau = math.tau


def new(n, lod): return K.Mesh(f'{n}-{lod}')
def mix(a, b, t): a, b = (rgb(c) if isinstance(c, str) else c for c in (a, b)); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def dim(c, k): c = rgb(c) if isinstance(c, str) else c; return tuple(min(1, v * k) for v in c)


def rock(M, x, y, prof, bands, sd, n=26, sub=3, rough=.10, squash=1., turn=0., lean=(0, 0), beds=.05, joints=5, joint=.14, z0=0, ragged=.0, sides=6, off=None):
    """a rock turned from its outline [(height, radius) …], then broken: a many-sided plan with flat faces, vertical joints, thin beds that stand out or in, a ragged top.
    bands: [(height, colour) …], each up to that height, their edges uneven and dipping; ragged: how far the top breaks up (a share of the height); off(h): sideways, m"""
    R = random.Random(sd); ph = [R.uniform(0, tau) for _ in range(6)]; J = sorted(R.uniform(0, tau) for _ in range(joints)); Zs = []; F = sorted((i + R.uniform(-.3, .3)) / sides * tau for i in range(sides)); D = [R.uniform(.86, 1.06) for _ in F]
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]): Zs += [(h0 + (h1 - h0) * i / sub, r0 + (r1 - r0) * (i / sub)) for i in range(sub)]
    Zs.append(prof[-1]); H = prof[-1][0]; bed = [R.uniform(-1, 1) for _ in Zs]; P = []; T = [1 - ragged * (.5 + .5 * math.sin(2 * k / n * tau + ph[4]) * math.cos(k / n * tau + ph[5])) * R.uniform(.55, 1.3) for k in range(n)]; T = [(T[i - 1] + 3 * T[i]) / 4 for i in range(n)]
    plane = lambda a: min(1.22, min(d / max(.2, math.cos(a - f)) for f, d in zip(F, D) if math.cos(a - f) > .2))
    for j, (h, r) in enumerate(Zs):
        row = []; up = max(0, (h / H - .55) / .45) if H else 0; ox, oy = off(h) if off else (0, 0)
        for k in range(n):
            a = k / n * tau; lump = .55 * math.sin(2 * a + ph[0] + h / H * 2.2) + .45 * math.sin(3 * a + ph[1] - h / H * 3.4); cut = sum(max(0, 1 - abs((a - q + math.pi) % tau - math.pi) / .2) for q in J)
            q = r * plane(a + .35 * math.sin(h / H * 3 + ph[2])) * (1 + rough * lump + beds * bed[j] + rough * .4 * R.uniform(-1, 1) - joint * min(1, cut)); c, s = math.cos(a + turn), math.sin(a + turn) * squash
            hh = h * (1 - (1 - T[k]) * up ** 1.5) if h > 0 else h; row.append((x + ox + lean[0] * h + c * q, y + oy + lean[1] * h + s * q, z0 + hh + (R.uniform(-.25, .25) * (H / len(Zs)) if 0 < j < len(Zs) - 1 else 0)))
        P.append(row)
    def colour(h, a):
        h = h + H * (.045 * math.sin(a + ph[3]) + .03 * math.sin(4 * a + ph[4]) + R.uniform(-.02, .02)); i = next((i for i, b in enumerate(bands) if h <= b[0]), len(bands) - 1); lo = bands[i - 1][0] if i else -9; t = min(1, max(0, (h - lo) / max(.01, min(bands[i][0], H) - lo) * 2.2))
        c = mix(bands[i - 1][1], bands[i][1], .35 + .65 * t) if i else bands[0][1]; return dim(c, R.uniform(.9, 1.08) * (.93 + .07 * math.sin(a * 3 + ph[3])))
    for j in range(len(P) - 1):
        for k in range(n):
            q = (k + 1) % n; c = colour((Zs[j][0] + Zs[j + 1][0]) / 2, k / n * tau); M.face([P[j][k], P[j][q], P[j + 1][q]], c); M.face([P[j][k], P[j + 1][q], P[j + 1][k]], dim(c, R.uniform(.95, 1.05)))
    t = P[-1]; m = tuple(sum(p[i] for p in t) / n for i in range(3)); [M.face([t[k], t[(k + 1) % n], (m[0], m[1], m[2] + prof[-1][1] * .12)], colour(H, 0)) for k in range(n)]


def boulders(M, spots, cols, sd, lod, z=0):
    R = random.Random(sd)
    for x, y, r in spots: rock(M, x, y, [(-r * .3, r * .9), (r * .25, r), (r * .7, r * .8), (r * 1.05, r * .35)], [(9, R.choice(cols))], R.random(), 9 if lod < 2 else 6, 1, .16, R.uniform(.7, 1), R.uniform(0, 6), joints=2, z0=z)


# ------------------------------------------------------------------ the Canary Islands
PALE, TAN, RUST, DARKR = '#c9b08c', '#b8946a', '#9a6a48', '#6e4c3a'
def cinchado(lod):
    M = new('cinchado', lod); n, s = (30, 3) if lod < 2 else (18, 2)      # a slim pale foot, eaten away, under a dark heavy head
    rock(M, 0, 0, [(-3, 7.6), (0, 6.6), (2.5, 4.8), (5, 3.5), (8, 3.1), (10, 4.2), (12.5, 5.9), (16, 6.9), (19.5, 7.0), (23, 6.0), (26, 4.6), (28, 3.0)], [(5.5, PALE), (9, '#d2bc98'), (12, TAN), (16, RUST), (18.5, '#8a5c42'), (23, DARKR), (30, '#7a5642')], 11, n, s, .13, .72, .4, beds=.06, joints=7, joint=.2, ragged=.22, sides=5, off=lambda h: (.9 * math.sin(h / 28 * 3.4), .3 * h / 28))
    boulders(M, [(8, 3, 1.6), (-7, 5, 1.2), (6, -6, 2.0), (10, -1, .9), (-9, -3, 1.5)], (TAN, RUST, DARKR), 4, lod); return M
def catedral(lod):
    M = new('catedral', lod); n, s = (24, 3) if lod < 2 else (14, 2); C = [(30, TAN), (55, RUST), (75, '#a87a54'), (120, DARKR)]
    for i, (x, y, h, r) in enumerate(((0, 0, 96, 17), (-19, 5, 72, 14), (18, -4, 78, 13), (-32, -3, 44, 12), (33, 6, 50, 12), (4, 14, 54, 11), (-10, 16, 34, 9), (16, 15, 30, 9))): rock(M, x, y, [(-6, r * 1.35), (h * .12, r * 1.1), (h * .35, r * .92), (h * .6, r * .74), (h * .8, r * .56), (h * .92, r * .42), (h, r * .26)], C, 20 + i, n, s, .13, .8, i, (0, 0), .03, 8, .26, ragged=.2, sides=5)
    return M
def roques(lod):
    M = new('roques', lod); n, s = (20, 3) if lod < 2 else (12, 2)
    for i, (x, y, h, r) in enumerate(((-34, 0, 22, 8), (-22, 3, 34, 9), (-9, -1, 29, 8), (4, 2, 40, 10), (18, -2, 26, 8), (30, 1, 18, 8), (41, -2, 11, 6))): rock(M, x, y, [(-4, r * 1.4), (h * .1, r * 1.15), (h * .4, r * .9), (h * .7, r * .7), (h * .9, r * .54), (h, r * .34)], [(h * .3, PALE), (h * .5, TAN), (h * .75, RUST), (99, DARKR)], 40 + i, n, s, .15, .5, .5 * i, ((i % 3 - 1) * .07, 0), .05, 6, .24, ragged=.34, sides=4 + i % 2)
    return M
def dedo(lod):
    M = new('dedo', lod); n, s = (16, 3) if lod < 2 else (11, 2)      # two broken blocks on one foot
    for x, y, h, r, sd, ln in ((-1.6, 0, 15, 3.3, 61, (.06, 0)), (2.6, .8, 8.5, 2.7, 62, (.1, .02)), (-4.6, 1, 4.5, 2.0, 63, (-.05, 0))): rock(M, x, y, [(-2, r * 1.4), (h * .1, r * 1.15), (h * .35, r * .85), (h * .6, r * .95), (h * .85, r * .8), (h, r * .5)], [(h * .3, PALE), (h * .6, TAN), (h * .85, RUST), (99, DARKR)], sd, n, s, .15, .62, sd, ln, .07, 5, .24, ragged=.3, sides=5)
    boulders(M, [(6, 2, 1.0), (-6.5, -2, .8), (3, -4, 1.3)], (TAN, RUST), 6, lod); return M
def cone(M, lod, R0, H, crater, sd, breach=None, cols=('#2c2624', '#4a2f28', '#7a3f2c', '#96543a')):
    """cinder: an even slope with ash streaks, redder towards the rim, a bowl on top; breach: the direction its wall broke, and how deep"""
    R = random.Random(sd); n = 56 if lod < 2 else 30; G = [R.uniform(-1, 1) for _ in range(n)]; G = [(G[i - 1] + 2 * G[i] + G[(i + 1) % n]) / 4 for i in range(n)]; ph = R.uniform(0, tau)
    rows = [(1.0, -.05), (.86, .10), (.7, .30), (.56, .53), (.44, .76), (.36, .93), (.31, 1.0), (.27, .95), (.2, .78), (.12, .64), (.04, .60)]; rows = [q for a, b in zip(rows, rows[1:]) for q in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + (.02 if .3 < b[0] < .4 else 0)))] + rows[-1:]; P = []
    for j, (r, h) in enumerate(rows):
        row = []
        for k in range(n):
            a = k / n * tau; w = 1 + .05 * math.sin(2 * a + ph) + .03 * math.sin(3 * a - ph); rim = 1 + .10 * math.sin(a + ph) + .04 * math.sin(3 * a); g = 1 + .035 * G[k] * min(1, j) * (r > .31); hh = h * (1 + (rim - 1) * min(1, h))
            if breach: d = abs((a - breach[0] + math.pi) % tau - math.pi); hh = min(hh, h * (1 - breach[1] * math.exp(-(d / .42) ** 2))) if r <= .5 else hh * (1 - breach[1] * .35 * math.exp(-(d / .42) ** 2))
            row.append((math.cos(a) * r * R0 * w * g, math.sin(a) * r * R0 * w * g, hh * H))
        P.append(row)
    for j in range(len(P) - 1):
        for k in range(n):
            q = (k + 1) % n; t = max(0, min(1, (P[j][k][2] + P[j + 1][k][2]) / 2 / H + .13 * G[k] + .03 * R.uniform(-1, 1) + .05 * math.sin(k / n * tau * 2 + ph))); inside = rows[j][0] <= .31; c = mix(cols[0], cols[1], min(1, t * 1.6)) if t < .62 else mix(cols[1], cols[2], (t - .62) / .38); c = mix(c, cols[3], .55 * max(0, G[k]) * t) if not inside else mix(cols[2], cols[1], (1 - t) * 1.6 if t > .4 else 1)
            M.face([P[j][k], P[j][q], P[j + 1][q], P[j + 1][k]], dim(c, R.uniform(.93, 1.07)))
    M.face(P[-1], cols[1]); return M
def cono(lod): return cone(new('cono', lod), lod, 165, 88, 1, 7)
def conoroto(lod): return cone(new('conoroto', lod), lod, 95, 46, 1, 9, (math.pi / 2, .62), ('#262221', '#3a2c28', '#5e3a2c', '#7a4a36'))
def teleferico(lod):
    M = new('teleferico', lod); bx(M, -11, 11, -7, 5, -1.5, 5, '#8a7f72'); bx(M, -11.2, 11.2, -7.2, 5.6, 5, 5.5, OFF); [bx(M, x - 1.5, x + 1.5, 5, 5.06, 1.2, 4.0, GLASS) for x in (-8.6, -5, 5, 8.6)]; bx(M, -2.2, 2.2, 5, 5.08, 0, 3.4, '#23282c')
    bx(M, -5, 5, -15, -7, -1.5, 9.5, CONC); bx(M, -5.4, 5.4, -15.8, -6.4, 9.5, 10.1, OFF); bx(M, -3.8, 3.8, -15.06, -15, 3.2, 8.6, '#1c2226'); bx(M, -11, 11, 5, 9, -1.5, .15, STONE_D)
    for s in (-1, 1): bar(M, (s * 1.7, -14, 8.4), (s * 1.7, -70, 25), .07, IRON, 4)
    bx(M, .5, 2.9, -26.4, -22.4, 7.6, 10.2, '#c9382c'); bx(M, .46, 2.94, -26.0, -22.8, 8.5, 9.7, GLASS); bar(M, (1.7, -24.4, 10.2), (1.7, -24.4, 11.6), .1, IRON, 5); return M
def pilona(lod):
    M = new('pilona', lod); T = lambda s, t, h: (s * (3.4 - 2.4 * h / 26), t * (3.4 - 2.4 * h / 26), h); L = [T(s, t, 0) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); [bar(M, (*T(s, t, 0)[:2], -2), T(s, t, 26), .17, '#a8acac', 5) for s, t in C]
    for i in range(6 if lod < 2 else 3):
        a, b = 26 * i / (6 if lod < 2 else 3), 26 * (i + 1) / (6 if lod < 2 else 3)
        for (s, t), (u, v) in zip(C, C[1:] + C[:1]): bar(M, T(s, t, a), T(u, v, b), .08, '#a8acac', 4); bar(M, T(s, t, b), T(u, v, b), .07, '#a8acac', 4)
    bx(M, -3.6, 3.6, -.35, .35, 26, 26.6, '#8f9494'); [bx(M, s * 2.8 - .25, s * 2.8 + .25, -2, 2, 25.4, 26, IRON) for s in (-1, 1)]; return M
def telescope(M, x, y, r, h, lod, slit=0.): n = seg(lod, 22, 14, 9); cyl(M, x, y, -2, h, r * .96, WHITE, n); cyl(M, x, y, h, h + .35, r * 1.04, OFF, n); dome(M, x, y, h + .35, [(r, 0), (r * .97, r * .28), (r * .82, r * .57), (r * .55, r * .83), (r * .2, r * .97), (0, r)], WHITE, n); lod < 2 and bx(M, x - r * .13, x + r * .13, y + r * .5, y + r * .99, h + .8, h + r * .55, '#c8ccd0')
def domos(lod):
    M = new('domos', lod); telescope(M, -17, 0, 5.4, 6, lod); telescope(M, 1, -6, 3.8, 9, lod); telescope(M, 15, 3, 4.4, 4, lod); bx(M, 24, 28, -3, 1, -2, 24, WHITE); bx(M, 23.6, 28.4, -3.4, 1.4, 24, 24.6, OFF); bx(M, 24.5, 27.5, -2.5, .5, 24.6, 27, '#d8dcde'); bx(M, -9, 9, 4, 11, -2, 3.4, WHITE); bx(M, -9.2, 9.2, 3.8, 11.2, 3.4, 3.7, OFF)
    [bx(M, x - .7, x + .7, 11, 11.06, 1.1, 2.4, GLASS) for x in (-7, -4, 4, 7)]; bx(M, -.8, .8, 11, 11.07, 0, 2.3, '#4a5a64'); return M
def wall(M, x0, x1, y0, y1, z0, z1, cols, sd, step=.55, courses=2):
    """dry or mortared stones in courses, each its own colour, tops uneven"""
    R = random.Random(sd); X = abs(x1 - x0) > abs(y1 - y0); L = abs(x1 - x0) if X else abs(y1 - y0); n = max(1, round(L / step))
    for j in range(courses):
        a, b = z0 + (z1 - z0) * j / courses, z0 + (z1 - z0) * (j + 1) / courses
        for i in range(n):
            u, v = (i + (.5 if j % 2 else 0)) / n, min(1, (i + 1 + (.5 if j % 2 else 0)) / n); t = b + (R.uniform(-.06, .08) if j == courses - 1 else 0); g = R.uniform(0, .05)
            if u >= 1: continue
            if j % 2 and i == 0: u = 0
            if X: bx(M, x0 + (x1 - x0) * u, x0 + (x1 - x0) * v, y0 - g, y1 + g, a, t, R.choice(cols))
            else: bx(M, x0 - g, x1 + g, y0 + (y1 - y0) * u, y0 + (y1 - y0) * v, a, t, R.choice(cols))
LAVA = ('#4a4340', '#554d49', '#3f3936', '#5f5651')
def mirador(lod):
    M = new('mirador', lod); st, c = (.6, 2) if lod < 2 else (3, 1); n = 14 if lod < 2 else 6; bx(M, -9, 9, 0, 4, -1.5, .12, '#8a7f76'); M.face([(-9, 0, .12)] + [(-9 * math.cos(math.pi * i / n), -7 * math.sin(math.pi * i / n), .12) for i in range(1, n)] + [(9, 0, .12)], '#8a7f76'); R = random.Random(5)
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n; p, q = (-9 * math.cos(a), -7 * math.sin(a)), (-9 * math.cos(b), -7 * math.sin(b)); f = .93
        for z0, z1 in ((-1.5, .5), (.5, .95)): k = R.choice(LAVA); M.quad((*p, z0), (*q, z0), (*q, z1), (*p, z1), k); M.quad((q[0] * f, q[1] * f, z0), (p[0] * f, p[1] * f, z0), (p[0] * f, p[1] * f, z1), (q[0] * f, q[1] * f, z1), k)
        M.quad((*p, .95), (*q, .95), (q[0] * f, q[1] * f, .95), (p[0] * f, p[1] * f, .95), '#6a605a')
    for s in (-1, 1): wall(M, s * 9 - .3, s * 9 + .3, 0, 3.6, -.5, .95, LAVA, s, st, c)
    bx(M, -.9, .9, -4.3, -3.7, .12, .95, '#5f5651'); M.quad((-1, -4.4, .95), (1, -4.4, .95), (1, -3.5, 1.25), (-1, -3.5, 1.25), '#c8d0cc'); [bx(M, s * 5 - 1, s * 5 + 1, 1.2, 1.7, .12, .55, '#6a605a') for s in (-1, 1)]; return M
def salinas(lod):
    M = new('salinas', lod); R = random.Random(8); nx, ny = 8, 5; w, d = 7.4, 7.0; bx(M, -30, 30, -18, 18, -.6, .02, '#6a5c50')
    for i in range(nx):
        for j in range(ny):
            x, y = -29.6 + i * w, -17.5 + j * d; c = R.choice(('#b8c8cc', '#c8b8b0', '#a8bcc4', '#d8d4cc', '#c09a94')); M.quad((x + .4, y + .4, .06), (x + w - .4, y + .4, .06), (x + w - .4, y + d - .4, .06), (x + .4, y + d - .4, .06), c)
            for a, b, e, f in ((x, x + w, y, y + .35), (x, x + .35, y, y + d)): bx(M, a, b, e, f, 0, .28, '#e4ddd0')
            if R.random() < .5: n = 8 if lod < 2 else 5; [cyl(M, x + 1.4 + 1.7 * q, y + d - 1.3, .06, .85, .75, '#f6f4ee', n, .02) for q in range(R.randint(1, 3))]
    return M

# ------------------------------------------------------------------ Vietnam
def archwall(M, x0, x1, y0, y1, z0, z1, w, spring, col, lod, inner=None, x=0):
    """a wall with a round arch right through it along y"""
    n = 12 if lod < 2 else 5; r = w / 2; A = [(x + r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)]; inner = inner or dim(col, .8); bx(M, x0, x - r, y0, y1, z0, z1, col); bx(M, x + r, x1, y0, y1, z0, z1, col)
    for (a, z), (b, q) in zip(A, A[1:]): M.quad((a, y1, z), (b, y1, q), (b, y1, z1), (a, y1, z1), col); M.quad((b, y0, q), (a, y0, z), (a, y0, z1), (b, y0, z1), col); M.quad((a, y0, z), (b, y0, q), (b, y1, q), (a, y1, z), inner)
    M.quad((x - r, y0, z1), (x + r, y0, z1), (x + r, y1, z1), (x - r, y1, z1), col)
def courses(M, x0, x1, Y, z0, z1, col, lod, step=.9, s=1):
    if lod < 2: [bx(M, x0, x1, min(Y, Y + s * .03), max(Y, Y + s * .03), z, z + .07, col) for z in [z0 + step * i for i in range(int((z1 - z0) / step) + 1)]]
def haivan(lod):
    M = new('haivan', lod); b, d = '#a87058', '#8c5a46'      # the gate on the saddle: a brick block with one deep arch, a low parapet walk, stairs, walls running off
    bx(M, -7.5, 7.5, -4.5, 4.5, -2, .5, STONE); archwall(M, -6.5, 6.5, -3.6, 3.6, .3, 7.2, 3.2, 2.7, b, lod, '#8a6a58'); bx(M, -6.8, 6.8, -3.9, 3.9, 7.2, 7.6, OFF); [bx(M, a, c, e, f, 7.6, 8.7, b) for a, c, e, f in ((-6.6, 6.6, 3.3, 3.7), (-6.6, 6.6, -3.7, -3.3), (-6.6, -6.2, -3.3, 3.3), (6.2, 6.6, -3.3, 3.3))]
    for s, Y in ((1, 3.6), (-1, -3.6)):
        n = 12 if lod < 2 else 5; [M.quad(*[(rr * math.cos(t), Y + s * .08, 2.7 + rr * math.sin(t)) for rr, t in ((1.6, u), (2.0, u), (2.0, v), (1.6, v))][::-s], OFF) for u, v in [(math.pi * i / n, math.pi * (i + 1) / n) for i in range(n)]]; bx(M, -1.5, 1.5, min(Y, Y + s * .1), max(Y, Y + s * .1), 5.3, 6.3, OFF); bx(M, -1.35, 1.35, min(Y, Y + s * .13), max(Y, Y + s * .13), 5.43, 6.17, '#6a5a4c'); courses(M, -6.5, -2.2, Y, 1, 7, d, lod, 1.0, s); courses(M, 2.2, 6.5, Y, 1, 7, d, lod, 1.0, s)
    for s in (-1, 1): wall(M, s * 7.5, s * 17, -1, 0, -2, 2.6, ('#8f7a68', '#9a8472', '#857060', '#a08c7a'), s + 3, .9 if lod < 2 else 4, 4 if lod < 2 else 1)
    [bx(M, -1.8, 1.8, 4.5 + .35 * i, 4.85 + .35 * i, -2, .5 - .17 * (i + 1), STONE) for i in range(6 if lod < 2 else 2)]; return M
def bunker(lod):
    M = new('bunker', lod); n = 8; C = [(3.4 * math.cos(tau * (i + .5) / n), 3.4 * math.sin(tau * (i + .5) / n)) for i in range(n)]
    for (a, b), (c, d) in zip(C, C[1:] + C[:1]): M.quad((a, b, -1), (c, d, -1), (c, d, 4.6), (a, b, 4.6), '#9a9184'); p = lambda t, k: ((a + (c - a) * t) * k, (b + (d - b) * t) * k); M.quad((*p(.3, 1.012), 2.6), (*p(.7, 1.012), 2.6), (*p(.7, 1.012), 3.0), (*p(.3, 1.012), 3.0), '#22201c'); M.quad((*p(0, 1.01), -1), (*p(1, 1.01), -1), (*p(1, 1.01), .7), (*p(0, 1.01), .5), '#7d7a68')
    cyl(M, 0, 0, 4.6, 5.1, 3.9, '#8a8274', n); cyl(M, 0, 0, 5.1, 6.2, 1.9, '#9a9184', n); return M
def tranquoc(lod):
    M = new('tranquoc', lod); n = 6; b, d, wh = '#b0563c', '#8e402c', '#f0ebe0'; ring = lambda r, z: [(r * math.cos(tau * (i + .5) / n), r * math.sin(tau * (i + .5) / n), z) for i in range(n)]
    cyl(M, 0, 0, -.6, .5, 3.6, STONE, n); z = .5; r = 2.5
    for i in range(11):
        h = 1.55 - .062 * i; A, C = ring(r, z), ring(r * .985, z + h)
        for k in range(n):
            q = (k + 1) % n; M.quad(A[k], A[q], C[q], C[k], b); f = lambda t, zz, e=1.012: tuple((A[k][j] + (A[q][j] - A[k][j]) * t) * e for j in (0, 1)) + (zz,)
            if lod < 2:
                M.face([f(.28, z + .18), f(.72, z + .18), f(.72, z + h * .55), f(.62, z + h * .75), f(.5, z + h * .82), f(.38, z + h * .75), f(.28, z + h * .55)], '#3a1e18'); M.face([f(.4, z + .2, 1.02), f(.6, z + .2, 1.02), f(.57, z + h * .5, 1.02), f(.5, z + h * .68, 1.02), f(.43, z + h * .5, 1.02)], wh)
            else: M.quad(f(.3, z + .2), f(.7, z + .2), f(.7, z + h * .7), f(.3, z + h * .7), '#5a2c22')
        E, F, G = ring(r * 1.2, z + h - .02), ring(r * 1.16, z + h + .12), ring(r * .9, z + h + .34)
        for k in range(n): q = (k + 1) % n; M.quad(C[k], C[q], E[q], E[k], d); M.quad(E[k], E[q], F[q], F[k], d); M.quad((F[k][0], F[k][1], F[k][2]), (F[q][0], F[q][1], F[q][2]), G[q], G[k], '#9a4a34')
        z += h + .3; r *= .945
    cyl(M, 0, 0, z, z + .5, r * .7, d, n); dome(M, 0, 0, z + .5, [(.55, 0), (.7, .35), (.5, .8), (.18, 1.15), (.12, 1.6), (.2, 1.9), (0, 2.6)], '#b89a5a', 8 if lod < 2 else 5); return M
def thaprua(lod):
    M = new('thaprua', lod); c, d = '#a8a08c', '#8a8270'; cyl(M, 0, 0, -1.5, .35, 10.5, '#6f8048', seg(lod, 16, 10, 8), 9.6); z = .35
    for w, dp, h, n in ((6.3, 4.6, 3.0, 3), (4.8, 3.6, 2.5, 3), (3.2, 2.7, 2.3, 1)):
        x, y = w / 2, dp / 2; bx(M, -x, x, -y, y, z, z + h, c); bx(M, -x - .25, x + .25, -y - .25, y + .25, z + h - .22, z + h, d)
        for s in (-1, 1):
            for i in range(n): u = -x + w * (i + .5) / n; q = .42; P = [(u - q, z + .3), (u + q, z + .3), (u + q, z + h * .52), (u + q * .6, z + h * .66), (u, z + h * .76), (u - q * .6, z + h * .66), (u - q, z + h * .52)]; M.face([(a, s * (y + .02), b) for a, b in (P if s < 0 else P[::-1])], '#3a362e')
        for s in (-1, 1): M.quad(*[(s * (x + .02), a, b) for a, b in ((-.4, z + .3), (.4, z + .3), (.4, z + h * .7), (-.4, z + h * .7))][::s], '#3a362e')
        z += h
    hip(M, -1.7, 1.7, -1.45, 1.45, z, 1.1, .4, '#6a5a4a'); [bar(M, (s * 1.9, t * 1.7, z), (s * 2.4, t * 2.1, z + .5), .07, '#6a5a4a', 4) for s in (-1, 1) for t in (-1, 1)]; return M
def thehuc(lod):
    M = new('thehuc', lod); L = 45.; f = lambda x: 1.1 + 1.9 * math.cos(x / L * math.pi); n = 24 if lod < 2 else 10; R_, D = '#c8301f', '#a02418'
    for i in range(n):
        a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; za, zb = f(a), f(b); M.quad((a, -1.3, za), (b, -1.3, zb), (b, 1.3, zb), (a, 1.3, za), '#9a4a34'); M.quad((a, 1.3, za - .3), (b, 1.3, zb - .3), (b, -1.3, zb - .3), (a, -1.3, za - .3), D)
        for s in (-1, 1):
            M.quad(*[(x, s * 1.32, z) for x, z in ((a, za - .35), (b, zb - .35), (b, zb), (a, za))][::-s], R_); bar(M, (a, s * 1.25, za + .95), (b, s * 1.25, zb + .95), .06, R_, 4); bar(M, (a, s * 1.25, za + .5), (b, s * 1.25, zb + .5), .04, R_, 4)
            bar(M, (a, s * 1.25, za), (a, s * 1.25, za + 1.12), .07, R_, 5); i % 2 == 0 and bar(M, (a, s * 1.15, -2.5), (a, s * 1.15, za - .25), .14, D, 5); i % 2 == 0 and s > 0 and bar(M, (a, -1.2, za - .5), (a, 1.2, za - .5), .1, D, 4)
    return M
def flag(M, x, y, z, w, h, lod):
    p = lambda u, v: (x + w * u, y + .12 * w * math.sin(u * 5), z + h * v); n = 6 if lod < 2 else 2
    for i in range(n): a, b = i / n, (i + 1) / n; q = [p(a, 0), p(b, 0), p(b, 1), p(a, 1)]; M.face(q, '#c8281e'); M.face(q[::-1], '#c8281e')
    if lod < 2:
        for s in (-1, 1): S = [(.5 + (.27 if i % 2 == 0 else .105) * math.sin(math.pi * i / 5) * h / w, .5 + (.27 if i % 2 == 0 else .105) * math.cos(math.pi * i / 5)) for i in range(10)]; c = p(.5, .5); T = [tuple(v + (s * .03 if j == 1 else 0) for j, v in enumerate(p(*q))) for q in S]; o = (c[0], c[1] + s * .03, c[2]); [M.face([o, T[i], T[(i + 1) % 10]][::s], '#f2c820') for i in range(10)]
def cotco(lod):
    M = new('cotco', lod); b, d = '#9c7a62', '#80624e'; z = 0
    for w, h in ((42, 3.1), (27, 3.7), (13, 5.1)):
        x = w / 2; M_ = .94; A, C = [(-x, -x), (x, -x), (x, x), (-x, x)], [(-x * M_, -x * M_), (x * M_, -x * M_), (x * M_, x * M_), (-x * M_, x * M_)]; [M.quad((*A[i], z - (2 if z == 0 else 0)), (*A[(i + 1) % 4], z - (2 if z == 0 else 0)), (*C[(i + 1) % 4], z + h), (*C[i], z + h), b) for i in range(4)]; M.face([(*c, z + h) for c in C], '#a89480')
        for a0, a1, b0, b1 in ((-x * M_, x * M_, x * M_ - .4, x * M_), (-x * M_, x * M_, -x * M_, -x * M_ + .4), (-x * M_, -x * M_ + .4, -x * M_, x * M_), (x * M_ - .4, x * M_, -x * M_, x * M_)): bx(M, a0, a1, b0, b1, z + h, z + h + .8, d)
        z += h
    n = 8; cyl(M, 0, 0, z, z + 14, 2.6, b, n, 2.1); 
    for i in range(5):
        for k in range(n): a = tau * (k + .5) / n; r = (2.6 - .5 * (i * 2.6 + 1.5) / 14) * math.cos(math.pi / n) + .02; c, s = math.cos(a), math.sin(a); lod < 2 and M.quad(*[(c * r - s * u, s * r + c * u, z + 1.5 + i * 2.6 + v) for u, v in ((-.28, 0), (.28, 0), (.28, .6), (-.28, .6))], '#3a2c24')
    cyl(M, 0, 0, z + 14, z + 14.5, 2.9, d, n); cyl(M, 0, 0, z + 14.5, z + 17.6, 1.9, b, n); cyl(M, 0, 0, z + 17.6, z + 18.8, 2.4, d, n, .3); bar(M, (0, 0, z + 18.6), (0, 0, z + 27), .09, '#d8dadc', 6); flag(M, .1, 0, z + 22.6, 6, 4, lod); bx(M, -2, 2, 19.5, 21.3, -2, 2.6, d); return M
SCOOT = ('#b8322a', '#22405f', '#e8e4da', '#2a2c2e', '#3f7a6a')
def scooter(M, x, y, col, lod, yaw=0., load=None):
    """a step-through scooter, 1.85 m, its nose to +Y"""
    q = K.Mesh('s'); n = seg(lod, 12, 9, 6)
    for yy in (-.62, .63): wheel(q, 0, yy, .27, .24, '#1c1c1e', n, .05); lod < 2 and bar(q, (-.05, yy, .27), (.05, yy, .27), .13, '#a8acb0', 8)
    P = lambda pts, c, w: [q.quad((-w, *a), (-w, *b), (w, *b), (w, *a), c) for a, b in zip(pts, pts[1:] + pts[:1])] and [q.face([(s * w, *p) for p in (pts if s > 0 else pts[::-1])], c) for s in (-1, 1)]
    P([(-.86, .55), (-.2, .38), (-.12, .74), (-.8, .8)], col, .15); P([(-.8, .8), (-.1, .74), (-.12, .86), (-.76, .93)], '#26282a', .13); P([(-.22, .3), (.34, .3), (.34, .37), (-.22, .37)], '#3a3c3e', .15); P([(.3, .3), (.42, .36), (.56, .98), (.48, 1.02)], col, .17); P([(.46, .5), (.82, .52), (.72, .6), (.5, .62)], col, .07)
    bar(q, (0, .5, .95), (0, .63, .3), .035, '#8a8e92', 5); bar(q, (-.33, .42, 1.04), (.33, .42, 1.04), .022, '#26282a', 5); q.quad((-.07, .562, .86), (-.07, .575, .96), (.07, .575, .96), (.07, .562, .86), '#f2ecd8'); q.quad((-.09, -.865, .66), (.09, -.865, .66), (.09, -.865, .74), (-.09, -.865, .74), '#d83a2a')
    if lod < 2: [(bar(q, (s * .28, .43, 1.04), (s * .33, .45, 1.24), .012, '#26282a', 4), bx(q, s * .33 - .055, s * .33 + .055, .44, .46, 1.2, 1.3, '#26282a')) for s in (-1, 1)]; bar(q, (.14, -.2, .28), (.16, -.85, .36), .045, '#6a6e72', 6); bar(q, (-.05, -.1, .3), (-.2, -.1, .02), .015, '#6a6e72', 4)
    if load == 'cargo':
        R = random.Random(3); bx(q, -.42, .42, -.98, -.3, .92, .97, WOOD)
        for z, w, c in ((.97, .5, '#c9a05a'), (1.3, .46, '#8aa04a'), (1.62, .4, '#c9a05a')): bx(q, -w, w, -1.0, -.28, z, z + .3, c)
        [(cyl(q, s * .55, -.6, .35, .95, .2, '#b8925a', 8 if lod < 2 else 5, .27), dome(q, s * .55, -.6, .95, [(.26, 0), (.2, .14), (0, .2)], c, 7 if lod < 2 else 5)) for s, c in ((-1, '#d9622f'), (1, '#5f8a3a'))]; [bar(q, (s * .5, -1.0, 1.92), (s * .5, -.28, 1.92), .015, '#c8302a', 3) for s in (-.6, .6)]
    c, s = math.cos(yaw), math.sin(yaw)
    for f, cc in zip(q.f, q.c): M.face([(x + q.v[i][0] * c - q.v[i][1] * s, y + q.v[i][0] * s + q.v[i][1] * c, q.v[i][2]) for i in f], cc)
def xemay(lod): M = new('xemay', lod); scooter(M, 0, 0, SCOOT[0], lod); return M
def xemayhang(lod): M = new('xemayhang', lod); scooter(M, 0, 0, SCOOT[1], lod, 0, 'cargo'); return M
def xemay5(lod): M = new('xemay5', lod); [scooter(M, -1.7 + .85 * i, 0, SCOOT[(i * 2 + 1) % 5], lod, .18 + .05 * (i % 2)) for i in range(5)]; return M
def thuyen(lod):
    M = new('thuyen', lod); n = 14 if lod < 2 else 7; L = 5.6; W = lambda t: .72 * max(.04, 1 - abs(t) ** 2.6); Z = lambda t: .42 + .42 * abs(t) ** 3
    for i in range(n):
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; A, B_ = a * L / 2, b * L / 2
        for s in (-1, 1): o = [(s * W(a), A, Z(a)), (s * W(b), B_, Z(b)), (s * W(b) * .6, B_, -.12 + .4 * abs(b) ** 4), (s * W(a) * .6, A, -.12 + .4 * abs(a) ** 4)]; M.face(o[::-1] if s > 0 else o, '#5a6a52'); i_ = [(s * W(a) * .94, A, Z(a) - .01), (s * W(b) * .94, B_, Z(b) - .01), (s * W(b) * .58, B_, .02), (s * W(a) * .58, A, .02)]; M.face(i_ if s > 0 else i_[::-1], '#8a7a5a'); bar(M, (s * W(a), A, Z(a)), (s * W(b), B_, Z(b)), .03, '#c8b890', 4)
        M.quad((-W(a) * .6, A, .03), (W(a) * .6, A, .03), (W(b) * .6, B_, .03), (-W(b) * .6, B_, .03), '#7a6a4a')
    [bx(M, -W(y / 2.8) * .9, W(y / 2.8) * .9, y - .14, y + .14, .3, .35, WOOD) for y in (-1.5, -.3, .9)]; [bar(M, (s * .5, -1.2, .5), (s * 1.9, -.6, .0), .03, '#a8845a', 5) for s in (-1, 1)]; [M.quad(*[(s * x, y, z) for x, y, z in ((1.75, -.72, .06), (2.25, -.5, -.02), (2.2, -.34, -.02), (1.7, -.56, .06))][::s], '#a8845a') for s in (-1, 1)]; return M
def cotdien(lod):
    M = new('cotdien', lod); R = random.Random(4); cyl(M, 0, 0, -.5, 8.6, .17, CONC, 8 if lod < 2 else 5, .11); [bar(M, (-1.1, .1, z), (1.1, .1, z), .05, '#7a7e80', 4) for z in (7.9, 7.2)]; bx(M, .12, .62, -.2, .2, 5.4, 6.2, '#a8acae'); bx(M, -.6, -.14, -.16, .16, 4.7, 5.3, '#8f9496')
    for i in range(22 if lod < 2 else 6):      # the famous tangle: bundles sagging both ways along the street, coils at the pole
        z = R.uniform(5.6, 7.9); y = R.uniform(-.15, .3); s = 1 if i % 2 else -1; sag = R.uniform(.5, 1.1); P = [(s * 12.5 * t, y + .1 * math.sin(t * 5 + i), z - 4 * sag * t * (1 - t)) for t in ((0, .15, .35, .6, .85, 1) if lod < 2 else (0, .4, 1))]; [bar(M, a, b, .022 if i % 5 else .045, '#1e1f21', 3) for a, b in zip(P, P[1:])]
    if lod < 2:
        for j in range(4): zc, r = 6.0 + j * .35, R.uniform(.22, .36); P = [(r * math.cos(t), .2 + .03 * j, zc + r * math.sin(t)) for t in [tau * k / 9 for k in range(10)]]; [bar(M, a, b, .03, '#1e1f21', 3) for a, b in zip(P, P[1:])]
    return M
def moc(lod):
    M = new('moc', lod); bx(M, -.2, .2, -.1, .1, -.3, .5, WHITE); n = 8 if lod < 2 else 4; A = [(.2 * math.cos(math.pi * i / n), .5 + .2 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for s in (-1, 1): M.face([(a, s * .1, z) for a, z in (A if s < 0 else A[::-1])], '#c23a2a')
    [M.quad((a, .1, z), (a, -.1, z), (b, -.1, q), (b, .1, q), '#c23a2a') for (a, z), (b, q) in zip(A, A[1:])]; bx(M, -.32, .32, -.2, .2, -.3, .04, CONC); return M
def ganh(lod):
    M = new('ganh', lod); R = random.Random(2)
    for s, cs in ((-1, ('#d9622f', '#e8a02f')), (1, ('#5f8a3a', '#8aa84a'))):
        cyl(M, s * .72, 0, 0, .24, .2, '#b8925a', 10 if lod < 2 else 6, .32); [dome(M, s * .72 + R.uniform(-.2, .2), R.uniform(-.2, .2), .22, [(.09, 0), (.08, .08), (0, .13)], R.choice(cs), 6 if lod < 2 else 4) for _ in range(12 if lod < 2 else 4)]
    bar(M, (-.75, .42, .03), (.75, .42, .03), .025, '#a8845a', 5); dome(M, .05, .75, 0, [(.26, 0), (.12, .11), (0, .2)], '#e4d3a0', 12 if lod < 2 else 6); return M
def denlong(lod):
    M = new('denlong', lod); [cyl(M, s * 4.2, 0, 0, 5.4, .06, IRON, 6) for s in (-1, 1)]
    for y, z in ((-.15, 5.3), (.15, 5.0)):
        P = [(-4.2 + 8.4 * i / 8, y, z - .5 * (1 - (i / 4 - 1) ** 2)) for i in range(9)]; [bar(M, a, b, .015, '#2a2c2e', 3) for a, b in zip(P, P[1:])]
        for i, (x, yy, zz) in enumerate(P[1:-1]): c = ('#c8301f', '#e8a02f', '#c8301f', '#3f7a6a')[(i + (y > 0)) % 4]; dome(M, x, yy, zz - .62, [(.1, 0), (.23, .12), (.27, .27), (.23, .42), (.1, .54), (0, .55)], c, 10 if lod < 2 else 5); bar(M, (x, yy, zz - .62), (x, yy, zz - .86), .02, '#d9a632', 3)
    return M

# ------------------------------------------------------------------ Mount Lemmon
GN = [(3, '#b89a7e'), (5.5, '#a88668'), (8, '#c4a88a'), (11, '#9a7c62'), (14, '#bfa284'), (17, '#a88a6e'), (40, '#b4967a')]
def hoodoo(M, x, y, h, r, sd, lod, cap=1.15):
    """banded gneiss: stacked blocks of uneven height, some seams deep and some hardly there, each pushed a little aside; a broad flat cap"""
    R = random.Random(sd); H = [R.uniform(.6, 1.7) for _ in range(max(3, round(h / 3.2)))]; t = sum(H); H = [q * h / t for q in H]; prof, z, O = [(-1.5, r * 1.3)], 0, []
    for i, q in enumerate(H):
        last = i == len(H) - 1; b = r * (1.08 - .46 * z / h) * R.uniform(.9, 1.1) * (cap if last else 1); w = R.choice((.62, .78, .9, .95)); O.append((z, R.uniform(-.13, .13) * r, R.uniform(-.13, .13) * r)); prof += [(z + q * .06, b * w), (z + q * .2, b), (z + q * .82, b * R.uniform(.92, 1.02))]; z += q
    prof.append((h, r * .42 * cap)); off = lambda zz: next(((a, b) for q, a, b in reversed(O) if zz >= q), (0, 0)); rock(M, x, y, prof, GN, sd, 16 if lod < 2 else 8, 1, .1, R.uniform(.7, .95), R.uniform(0, 6), (R.uniform(-.03, .03), R.uniform(-.03, .03)), .02, 4, .16, ragged=.05, sides=R.choice((4, 5)), off=off)
LICH = ('#b89a7e', '#a88668', '#c4a88a', '#9a8a6a')
def hoodoos(lod):
    M = new('hoodoos', lod); [hoodoo(M, x, y, h, r, 70 + i, lod) for i, (x, y, h, r) in enumerate(((0, 0, 21, 3.6), (-6.5, 2, 15, 3.2), (6.2, -1, 17, 3.0), (-12, -1.5, 10, 3.2), (12, 2, 11.5, 3.0), (3, 5.5, 9, 2.4), (-3.5, 6, 6.5, 2.2), (17, -2, 6, 2.6)))]; boulders(M, [(-15, 5, 2), (9, 7, 1.6), (0, 10, 1.4), (20, 3, 1.8), (-8, 8, 1.2)], LICH, 3, lod); return M
def hoodoo1(lod): M = new('hoodoo1', lod); hoodoo(M, 0, 0, 13, 2.6, 81, lod, 1.35); boulders(M, [(3.4, 1.5, 1.1), (-3, 2, .9)], LICH, 5, lod); return M
def hoodoo2(lod): M = new('hoodoo2', lod); hoodoo(M, -1.8, 0, 8.5, 2.1, 84, lod); hoodoo(M, 2.0, .6, 6.2, 1.9, 87, lod, 1.3); boulders(M, [(0, 3.2, 1.0), (4.6, -1, .8)], LICH, 6, lod); return M
def roca(lod): M = new('roca', lod); rock(M, 0, 0, [(-1, 2.6), (.6, 2.3), (1.4, 1.5), (1.7, .9)], GN, 91, 14 if lod < 2 else 7, 2, .12, .85); rock(M, .2, .1, [(0, .8), (.5, 1.7), (1.6, 2.2), (2.7, 1.8), (3.4, .7)], [(9, '#c4a88a')], 92, 14 if lod < 2 else 7, 2, .12, .8, 1, (.05, 0), .03, 3, .1, 1.6); return M
def pretil(lod): M = new('pretil', lod); wall(M, -4, 4, -.25, .25, -.6, .62, ('#a89078', '#b89e84', '#94806a', '#c0a88e', '#8a7a68'), 12, .6 if lod < 2 else 4, 3 if lod < 2 else 1); bx(M, -4.05, 4.05, -.3, .3, .62, .74, '#b0a08c'); return M
def lmirador(lod):
    M = new('mirador', lod); S = ('#a89078', '#b89e84', '#94806a', '#c0a88e', '#8a7a68'); st, c = (.7, 3) if lod < 2 else (4, 1); bx(M, -11, 11, -6, 3, -3, .1, '#b0a290')
    for a in ((-11, 11, -6.4, -5.9), (-11.4, -10.9, -6, 3), (10.9, 11.4, -6, 3)): wall(M, *a, -3, .85, S, 9, st, c)
    bx(M, -11.1, 11.1, -6.45, -5.85, .85, .97, '#b8aa96'); [bx(M, -1.6, 1.6, 3 + .4 * i, 3.4 + .4 * i, -2, .1 - .16 * (i + 1), '#a89a88') for i in range(3)]
    for x in (-6, 6): bx(M, x - .1, x + .1, -4.9, -4.7, .1, 1.0, WOOD_D); M.quad((x - .8, -5.0, .95), (x + .8, -5.0, .95), (x + .8, -4.4, 1.2), (x - .8, -4.4, 1.2), '#5f7a5a'); bx(M, x - 3.4, x - 1.6, -.4, .1, .1, .55, '#a89a88')
    return M
def torre(lod):
    M = new('torre', lod); S = ('#a89078', '#b89e84', '#94806a', '#c0a88e'); w = (.7, 6) if lod < 2 else (5, 1); rock(M, 0, 0, [(-3, 6.5), (0, 5.4), (2.2, 4.4), (3, 3.6)], GN, 95, 16 if lod < 2 else 8, 2, .14, .9)
    for a in ((-2.4, 2.4, -2.4, -2.0), (-2.4, 2.4, 2.0, 2.4), (-2.4, -2.0, -2, 2), (2.0, 2.4, -2, 2)): wall(M, *a, 2.2, 4.4, S, 6, w[0], w[1] // 2 or 1)
    bx(M, -2.1, 2.1, -2.1, 2.1, 4.4, 6.0, GLASS); [bx(M, s * 2.15 - .12, s * 2.15 + .12, t * 2.15 - .12, t * 2.15 + .12, 4.4, 6.0, '#6a7a5a') for s in (-1, 0, 1) for t in (-1, 0, 1) if s or t]; hip(M, -2.4, 2.4, -2.4, 2.4, 6.0, 1.3, .7, '#4a5a4a'); bar(M, (0, 0, 7.2), (0, 0, 8.6), .03, IRON, 4)
    [bx(M, 2.2 + .35 * i, 2.55 + .35 * i, -.6, .6, -.5, 3.3 - .3 * i, STONE) for i in range(9 if lod < 2 else 4)]; return M
def ldomos(lod): M = new('domos', lod); telescope(M, 0, 0, 4.6, 5, lod); telescope(M, 13, -4, 3.4, 3.6, lod); telescope(M, -12, -3, 3.0, 3.2, lod); bx(M, -8, -1, 5, 10, -1.5, 3, '#c8c4b8'); gable(M, -8, -1, 5, 10, 3, 1.4, .5, '#5a6a5a', '#c8c4b8', 'x'); return M
def silla(lod):
    M = new('silla', lod); G = '#4a6a5a'; [cyl(M, 0, y, -1, 7.5, .28, G, 8 if lod < 2 else 5, .22) for y in (0, -34)]; [bx(M, -2.6, 2.6, y - .15, y + .15, 7.4, 7.7, G) for y in (0, -34)]
    n = 16 if lod < 2 else 8; [bar(M, (2.3 * math.cos(a), 2.0 + 2.3 * math.sin(a), 7.2), (2.3 * math.cos(b), 2.0 + 2.3 * math.sin(b), 7.2), .1, '#c8b040', 4) for a, b in [(tau * i / n, tau * (i + 1) / n) for i in range(n)]]; [bar(M, (0, 2, 7.2), (2.2 * math.cos(a), 2 + 2.2 * math.sin(a), 7.2), .06, '#c8b040', 4) for a in (0, tau / 3, 2 * tau / 3)]
    for s in (-1, 1): bar(M, (s * 2.3, 2, 7.2), (s * 2.3, -34, 7.1), .035, IRON, 4); bar(M, (s * 2.3, -34, 7.1), (s * 2.3, -64, 1.5), .035, IRON, 4)
    for s, y in ((-1, -8), (-1, -20), (1, -5), (1, -16), (1, -27), (-1, -31)): x = s * 2.3; bar(M, (x, y, 7.1), (x, y, 5.0), .035, '#8a8e90', 4); bx(M, x - .6, x + .6, y - .25, y + .25, 4.5, 4.58, '#8a4a34'); bx(M, x - .6, x + .6, y - .28, y - .22, 4.6, 5.1, '#8a4a34')
    bx(M, -2.2, 2.2, 5.6, 9, -.5, 2.6, WOOD); gable(M, -2.5, 2.5, 5.3, 9.3, 2.6, 1.3, .4, '#5a6a5a', WOOD, 'x'); bx(M, -1.5, 1.5, 5.54, 5.6, 1.1, 2.1, GLASS); return M

# ------------------------------------------------------------------ Alto de Patios
def peaje(lod):
    M = new('peaje', lod)      # the road's own two lanes (8 m) run through the middle, along y; one lane each side beyond the booths
    for x in (-5.4, 5.4):
        bx(M, x - .8, x + .8, -7.5, 7.5, -.4, .22, '#c8c4b8'); [M.quad((x + s * .82, y, 0), (x + s * .82, y + .75, 0), (x + s * .82, y + .75, .22), (x + s * .82, y, .22), '#e0b020') if s > 0 else M.quad((x + s * .82, y + .75, 0), (x + s * .82, y, 0), (x + s * .82, y, .22), (x + s * .82, y + .75, .22), '#e0b020') for s in (-1, 1) for y in ([-7.5 + 1.5 * i for i in range(10)] if lod < 2 else [])]
        bx(M, x - .7, x + .7, -1.4, 1.4, .22, 1.2, '#2f5a8a'); bx(M, x - .7, x + .7, -1.4, 1.4, 1.2, 2.3, GLASS); bx(M, x - .8, x + .8, -1.5, 1.5, 2.3, 2.6, OFF); [bx(M, x - .22, x + .22, y - .22, y + .22, .22, 5.6, OFF) for y in (-5, 5)]; [cyl(M, x, y, .2, 1.15, .22, '#e0b020', 7) for y in (-7, 7)]
        for s in (-1, 1): bx(M, x + s * .75 - .12, x + s * .75 + .12, 2.6, 2.9, .22, 1.25, '#e0b020')
    for x0, x1 in ((-8.9, -6.3), (6.3, 8.9)): n = 5 if lod < 2 else 1; [bx(M, x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n, 2.7, 2.8, 1.0, 1.12, RED if i % 2 == 0 else WHITE) for i in range(n)]
    bx(M, -11.5, 11.5, -6.5, 6.5, 5.6, 6.7, OFF); bx(M, -11.56, 11.56, -6.56, 6.56, 5.75, 6.15, '#2f5a8a'); bx(M, -11.0, 11.0, -6.0, 6.0, 5.56, 5.6, '#e8e8e4'); [bx(M, x - .5, x + .5, s * 6.58 - .04, s * 6.58 + .04, 5.05, 5.6, '#1e2a22') or bx(M, x - .22, x + .22, s * 6.63 - .02, s * 6.63 + .02, 5.15, 5.5, '#3fd06a') for x in (-7.8, -2.2, 2.2, 7.8) for s in (-1, 1)]
    bx(M, 13, 20, -5, 4, -.5, 3.2, BRICK); bx(M, 12.7, 20.3, -5.3, 4.3, 3.2, 3.5, OFF); [bx(M, 12.94, 13, y - .8, y + .8, 1.1, 2.3, GLASS) for y in (-3, 0)]; bx(M, 12.93, 13, 2, 3, 0, 2.2, '#4a3a30'); return M
def tower(lod, name, W, D, n, col, bands, crown, sd):
    """a brick tower for the far city: floors of windows, slab edges, a set-back top"""
    M = new(name, lod); fh = 3.0; H = n * fh; R = random.Random(sd); bx(M, -W / 2, W / 2, -D / 2, D / 2, -12, H, col); bx(M, -W / 2 - .3, W / 2 + .3, -D / 2 - .3, D / 2 + .3, H, H + .9, bands); w = W * .5; d = D * .5; bx(M, -w / 2, w / 2, -d / 2, d / 2, H, H + crown, col); bx(M, -w / 2 - .2, w / 2 + .2, -d / 2 - .2, d / 2 + .2, H + crown, H + crown + .4, bands)
    for s, half, L, ax in ((1, D / 2, W, 'x'), (-1, D / 2, W, 'x'), (1, W / 2, D, 'y'), (-1, W / 2, D, 'y')):
        nb = max(2, round(L / 4.2)); 
        def Q(u0, u1, z0, z1, c, e): p = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]; P = [(u, s * (half + e), z) if ax == 'x' else (s * (half + e), u, z) for u, z in p]; M.face(P[::-1] if (ax == 'x') == (s > 0) else P, c)
        for i in range(n):
            if lod < 2:
                for b in range(nb): u = -L / 2 + L * (b + .5) / nb; Q(u - 1.25, u + 1.25, i * fh + .9, i * fh + 2.5, R.choice((GLASS, '#3a4a54', '#46545c', '#24303a')) if R.random() > .1 else '#c8bca0', .05)
                Q(-L / 2, L / 2, i * fh - .1, i * fh + .14, bands, .08)
            elif i % 2 == 0: Q(-L / 2 + 1, L / 2 - 1, i * fh + .9, i * fh + 2.5, '#4a4a4c', .06)
    return M
def ciudad(lod, name, sd, tall):
    """a square of the far city, 800 m on a side, for a plain seen from the hill: blocks with streets between, brick and white, some towers, trees along the streets; three faces a box from afar"""
    M = new(name, lod); R = random.Random(sd); st, W = 80, 400; low = ('#b0705a', '#a8644a', '#d8cdb8', '#e8e2d4', '#c49a80', '#9a8a7c', '#c8c2b6', '#8a5a48')
    M.quad((-W, -W, .3), (W, -W, .3), (W, W, .3), (-W, W, .3), '#7d7c74')
    for i in range(10):
        for j in range(10):
            x, y = -W + st * (i + .5), -W + st * (j + .5); w = st / 2 - 7
            if R.random() < .06: M.quad((x - w, y - w, .8), (x + w, y - w, .8), (x + w, y + w, .8), (x - w, y + w, .8), '#4f6a34'); (lod < 2) and [dome(M, x + R.uniform(-26, 26), y + R.uniform(-26, 26), 1, [(4, 0), (6, 4), (4, 9), (0, 11)], '#3f5a2c', 5) for _ in range(3)]; continue
            nx, ny = (3, 2) if lod < 2 else (1, 1)
            for a in range(nx):
                for b in range(ny):
                    x0, x1 = x - w + 2 * w * a / nx, x - w + 2 * w * (a + 1) / nx - 1.5; y0, y1 = y - w + 2 * w * b / ny, y - w + 2 * w * (b + 1) / ny - 1.5; h = R.uniform(5, 13); c = R.choice(low)
                    if R.random() < tall * (1 if nx > 1 else 2.2): h = R.uniform(24, 72); s = R.uniform(.25, .4); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; bx(M, x0, x1, y0, y1, -14, 6, c, skip=('b',)); x0, x1, y0, y1 = mx - w * s, mx + w * s, my - w * s, my + w * s; c = R.choice(('#a8644a', '#9a5a42', '#b87a5a', '#e4ddd0', '#8f9aa0', '#d0c8ba'))
                    bx(M, x0, x1, y0, y1, -14, h, c, skip=('b',)); M.quad((x0, y0, h + .05), (x1, y0, h + .05), (x1, y1, h + .05), (x0, y1, h + .05), R.choice(('#9a9890', '#a89c90', '#8a8680', '#a8705a')))
                    if h > 20 and lod < 2: [bx(M, x0 - .3, x1 + .3, y0 - .3, y1 + .3, z, z + 1.2, '#4a5056', skip=('b', 't')) for z in range(8, int(h) - 2, 40)]
    return M
ciudad1 = lambda l: ciudad(l, 'ciudad1', 11, .04)
ciudad2 = lambda l: ciudad(l, 'ciudad2', 12, .06)
ciudad3 = lambda l: ciudad(l, 'ciudad3', 13, .01)
torre1 = lambda l: tower(l, 'torre1', 20, 18, 22, '#a8644a', '#c8b8a0', 6, 1)
torre2 = lambda l: tower(l, 'torre2', 26, 14, 14, '#b47252', '#d8ccb8', 4, 2)
torre3 = lambda l: tower(l, 'torre3', 18, 18, 30, '#9a5a42', '#b8a890', 9, 3)
torre4 = lambda l: tower(l, 'torre4', 34, 15, 9, '#b87a5a', '#d8ccb8', 3, 4)
def parasol(M, x, y, r, h, cols, lod):
    n = 8; bar(M, (x, y, 0), (x, y, h), .03, '#c8c4b8', 5); [M.face([(x + r * math.cos(tau * k / n), y + r * math.sin(tau * k / n), h - .35), (x + r * math.cos(tau * (k + 1) / n), y + r * math.sin(tau * (k + 1) / n), h - .35), (x, y, h + .12)], cols[k % len(cols)]) for k in range(n)]; [M.face([(x, y, h + .08), (x + r * math.cos(tau * (k + 1) / n), y + r * math.sin(tau * (k + 1) / n), h - .37), (x + r * math.cos(tau * k / n), y + r * math.sin(tau * k / n), h - .37)], dim(cols[k % len(cols)], .7)) for k in range(n)]
def arepas(lod):
    M = new('arepas', lod); bx(M, -1.1, 1.1, -.45, .45, .35, .95, '#c23a2a'); bx(M, -1.2, 1.2, -.55, .55, .95, 1.02, '#c8ccce'); [wheel(M, s * 1.0, .5, .25, .24, '#26282a', seg(lod, 10, 8, 6), .04, 'y') for s in (-1, 1)]; bx(M, -.9, .1, -.35, .35, 1.02, 1.1, '#2a2a2a'); n = 9 if lod < 2 else 5
    [cyl(M, -.75 + .27 * i, -.18 + .33 * j, 1.1, 1.14, .11, '#e4c878' if (i + j) % 3 else '#c99a4a', n) for i in range(4) for j in range(2)]; bx(M, .4, 1.0, -.3, .3, 1.02, 1.5, '#d8e4e8'); parasol(M, 0, -.1, 1.7, 2.6, ('#e0b020', '#22408a', '#c23a2a', '#e0b020'), lod); return M
def jugos(lod):
    M = new('jugos', lod); bx(M, -1.0, 1.0, -.4, .4, 0, .9, '#e88a2a'); bx(M, -1.1, 1.1, -.5, .5, .9, .96, WHITE); R = random.Random(6)
    [dome(M, -.8 + .2 * (i % 6) + .1 * (i // 12), -.25 + .2 * ((i // 6) % 3), .94 + .14 * (i // 12), [(.07, 0), (.095, .08), (.07, .16), (0, .19)], '#f08a1e', 7 if lod < 2 else 4) for i in range(18 if lod < 2 else 8)]; cyl(M, .75, 0, .96, 1.4, .1, '#c8ccce', 8); [cyl(M, .5, -.25 + .2 * k, .96, 1.2, .05, '#f2a83a', 6) for k in range(3)]; parasol(M, 0, -.2, 1.6, 2.5, (WHITE, '#e88a2a'), lod); return M
def baranda(lod): M = new('baranda', lod); bx(M, -3, 3, -.2, .2, -.8, .35, BRICK); bx(M, -3.02, 3.02, -.24, .24, .35, .43, OFF); [bar(M, (x, 0, .4), (x, 0, 1.15), .035, '#2f4a3a', 5) for x in (-2.9, -1.45, 0, 1.45, 2.9)]; [bar(M, (-3, 0, z), (3, 0, z), .03, '#2f4a3a', 5) for z in (.75, 1.12)]; return M
def bicis(lod):
    M = new('bicis', lod); bar(M, (-2.4, 0, .95), (2.4, 0, .95), .035, '#8a8e90', 6); [bar(M, (s * 2.4, t * .35, 0), (s * 2.4, 0, .95), .03, '#8a8e90', 5) for s in (-1, 1) for t in (-1, 1)]; C = ('#c23a2a', '#22408a', '#e8e4da', '#e0b020', '#2a2c2e', '#3f8a7a'); n = seg(lod, 18, 11, 7)
    for i in range(6):      # hung by the saddle's nose, noses in turn left and right
        x = -2.0 + .8 * i; s = 1 if i % 2 else -1; c = C[i]; y = lambda v: s * v; rr, fr = (x, y(-.5), .34), (x, y(.5), .34); [wheel(M, x, p[1], .34, .33, '#1e1f21', n, .016) for p in (rr, fr)]; bb, st, hd = (x, y(-.08), .3), (x, y(-.2), .84), (x, y(.36), .84); [bar(M, a, b, .02, c, 5) for a, b in ((rr, bb), (rr, st), (bb, st), (bb, hd), (st, hd), (hd, fr))]
        bar(M, (x, y(-.21), .84), (x, y(-.23), .97), .014, '#2a2c2e', 4); bx(M, x - .06, x + .06, *sorted((y(-.34), y(-.1))), .96, 1.0, '#1e1f21'); bar(M, (x - .2, y(.42), .95), (x + .2, y(.42), .95), .016, '#1e1f21', 4); bar(M, (x, y(.36), .84), (x, y(.42), .95), .016, '#2a2c2e', 4); [bar(M, (x + q, y(.42), .95), (x + q, y(.55), .84), .015, '#1e1f21', 4) for q in (-.2, .2)]
    return M


KITS = {'canarias': ('gk', dict(cinchado=cinchado, catedralroca=catedral, roques=roques, dedo=dedo, cono=cono, conoroto=conoroto, teleferico=teleferico, pilona=pilona, domos=domos, mirador=mirador, salinas=salinas)),
        'vietnam': ('vk', dict(haivan=haivan, bunker=bunker, tranquoc=tranquoc, thaprua=thaprua, thehuc=thehuc, cotco=cotco, xemay=xemay, xemayhang=xemayhang, xemay5=xemay5, thuyen=thuyen, cotdien=cotdien, moc=moc, ganh=ganh, denlong=denlong)),
        'lemmon': ('lm', dict(hoodoos=hoodoos, hoodoo1=hoodoo1, hoodoo2=hoodoo2, roca=roca, pretil=pretil, mirador=lmirador, torre=torre, domos=ldomos, silla=silla)),
        'patios': ('pk', dict(peaje=peaje, torre1=torre1, torre2=torre2, torre3=torre3, torre4=torre4, ciudad1=ciudad1, ciudad2=ciudad2, ciudad3=ciudad3, arepas=arepas, jugos=jugos, baranda=baranda, bicis=bicis))}


def main():
    for kit, (pre, fns) in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        K.export_lods(f'models/nextregions/{kit}.json', {f'{pre}_{n}': tuple([f(l).obj()] for l in (0, 2)) for n, f in fns.items()}, scale=50, note=f'The next regions ({kit}) — tools/blender/nextregions/nextregions.py')


if __name__ == '__main__': main()
