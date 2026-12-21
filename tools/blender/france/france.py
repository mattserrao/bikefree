"""The France row's Blender kits (models/france/paris.json, ventoux.json, nord.json: a route loads only its own). [france, 15 Dec 2026]

Built on the Italy kit's helpers (tools/blender/italia/italia.py; kitlib: Z up, metres, real scale, vertex colours, three
explicit LODs) and placed by tools/france_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; the front faces +Y.

  Paris        fr_arc (the Arc de Triomphe: 45 x 22 x 50 m), fr_eiffel (330 m, for the skyline), fr_sacrecoeur, fr_pyramide (the
               Louvre's glass pyramid), fr_carrousel (the small arch beside it), fr_louvre / fr_pavillon / fr_guichet (its wings in 48 m
               lengths, its pavilions, the arched passage the road takes), fr_grandpalais, fr_obelisque, fr_fontaine (the Concorde's
               fountains), fr_moulin (a Montmartre timber windmill), fr_moulinrouge (a cabaret's red windmill on its roof, no name)
  Its streets  fr_metro (a cast-iron entrance), fr_colonne (a poster column), fr_kiosque, fr_reverbere (a street lamp),
               fr_wallace (a drinking fountain), fr_terrasse (a cafe's awning, round tables, cane chairs), fr_balustrade (6 m)
  The Ventoux  fr_observatoire (the summit's white tower and mast), fr_reynard (a timber and stone mountain restaurant),
               fr_borie (a dry-stone hut), fr_lavande (12 x 12 m of lavender rows), fr_stele (a rider's memorial: plain stone, steps),
               fr_jalon (a snow pole), fr_ruches (beehives), fr_mas (a Provencal farmhouse)
  The North    fr_velodrome (the banked concrete bowl round the ridden oval), fr_tribune (its covered stand), fr_cense (a square brick
               farm), fr_eglise (a brick church, slate spire), fr_moulinnord (a post mill), fr_estaminet (the lone brick cafe),
               fr_paveor (a giant cobble on a plinth), fr_betteraves (a beet clamp), fr_ballots (straw bales), fr_tracteur, fr_calvaire
  Parked       fr_voiture (a small rounded 1960s car), fr_fourgon (a corrugated van): both invented

    python3 tools/blender/france/france.py        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'italia'))
from italia import K, arch, bar as _bar, bx, cyl, gable, hip, wheel, window, DARK, GLASS, IRON, BRONZE, WHITE

LIME, LIME_D, LIME_S = '#e2d8cc', '#cbc0b0', '#b5aa98'          # Paris limestone: face, shade, joints
ZINC, SLATE, GILT = '#8a949c', '#4c525b', '#cfa63c'
GREEN, GREEN_D = '#2c4a3a', '#213a2d'                            # the city's cast iron
BRICK, BRICK_D, TILE, STONE, STONE_D = '#8f6353', '#775042', '#8a5746', '#b8ae9a', '#9a907c'
WOOD, WOOD_D, CONC, CONC_D = '#7a5a3c', '#5c422b', '#b5b0a4', '#9c978b'


def bar(M, a, b, r, col, seg=5):
    if math.dist(a, b) > .01: _bar(M, a, b, r, col, seg)


def seg(lod, a=12, b=8, c=5): return (a, b, c)[lod]


def dome(M, x, y, z, prof, col, n, rib=None):
    """Stacked rings: prof = [(radius, height), ...]."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): cyl(M, x, y, z + z0, z + z1, r0, col, n, max(r1, 0))


def oblong(M, x0, x1, y0, y1, z0, z1, col): bx(M, x0, x1, y0, y1, z0, z1, col, skip=('b',))


def spandrel(M, axis, at, face, c, r, spr, top, col, n):
    """The wall over an arch: from the half circle (centre c, radius r, springing spr) up to `top`, on the plane `at`, facing `face` (+1 / -1)."""
    P = [(c + math.cos(k / n * math.pi) * r, spr + math.sin(k / n * math.pi) * r) for k in range(n + 1)]
    for (a, b), (d, e) in zip(P, P[1:]):
        q = [(a, b), (a, top), (d, top), (d, e)]
        if axis == 'y': q = [(u, at, v) for u, v in q]; M.face(q[::-1] if face > 0 else q, col)
        else: q = [(at, u, v) for u, v in q]; M.face(q if face > 0 else q[::-1], col)


def vault(M, axis, c, r, spr, u0, u1, col, n):
    """The underside of a barrel vault running along `axis` from u0 to u1, centred at c."""
    P = [(c + math.cos(k / n * math.pi) * r, spr + math.sin(k / n * math.pi) * r) for k in range(n + 1)]
    for (a, b), (d, e) in zip(P, P[1:]):
        if axis == 'y': M.quad((a, u0, b), (d, u0, e), (d, u1, e), (a, u1, b), col)
        else: M.quad((u0, a, b), (u1, a, b), (u1, d, e), (u0, d, e), col)


# ------------------------------------------------------------------ Paris
def arc(lod):
    M = K.Mesh(f'arc-{lod}'); n = seg(lod, 14, 8, 4); X, Y, mx, sy = 22.4, 11.1, 7.3, 4.2
    M0, S0 = 21.9, 14.5                                           # where the great arch and the side arches spring
    for sx in (-1, 1):
        for s in (-1, 1):
            oblong(M, sx * mx, sx * X, s * sy, s * Y, -2, M0 if 0 else 31, LIME)
            bx(M, sx * (mx - .3), sx * (X + .5), s * sy, s * (Y + .5), -2, 3.2, LIME_D)
            # the groups in high relief on the piers, the panels over them
            cx = sx * (mx + X) / 2
            bx(M, cx - 4.4, cx + 4.4, s * Y, s * (Y + 1.1), 5.2, 6.4, LIME_D)
            if lod < 2:
                R = random.Random(int(7 + sx * 2 + s))
                for k in range(9):
                    a = R.uniform(-3.2, 3.2); h = 9.5 + (3.2 - abs(a)) * 1.5 + R.uniform(-.6, .6)
                    cyl(M, cx + a, s * (Y + .35), 6.4, h, .75, LIME if k % 2 else LIME_D, 6, .38); cyl(M, cx + a, s * (Y + .45), h, h + .95, .42, LIME, 6, .3)
                cyl(M, cx, s * (Y + .5), 13.4, 17.2, .9, LIME, 6, .3); cyl(M, cx, s * (Y + .6), 17.2, 18.2, .5, LIME, 6, .32)
            else: bx(M, cx - 3, cx + 3, s * Y, s * (Y + .8), 6.4, 14, LIME_D)
            bx(M, cx - 4.6, cx + 4.6, s * Y, s * (Y + .22), 20.4, 26.6, LIME_D); bx(M, cx - 4.1, cx + 4.1, s * Y, s * (Y + .34), 20.9, 26.1, LIME)
        # the side arch through the pier
        spandrel(M, 'x', sx * X, sx, 0, sy, S0, 31, LIME, n); spandrel(M, 'x', sx * mx, -sx, 0, sy, S0, M0, LIME, n); vault(M, 'x', 0, sy, S0, min(sx * mx, sx * X), max(sx * mx, sx * X), LIME_D, n)
    for s in (-1, 1): spandrel(M, 'y', s * Y, s, 0, mx, M0, 31, LIME, n)
    vault(M, 'y', 0, mx, M0, -Y, Y, LIME_D, n)
    # archivolts, keystones, the entablature, the attic with its shields
    for s in (-1, 1):
        for k in range(n if lod < 2 else 0):
            a, b = k / n * math.pi, (k + 1) / n * math.pi; q = [(math.cos(t) * r, s * (Y + .14), M0 + math.sin(t) * r) for t, r in ((a, mx), (a, mx + 1.1), (b, mx + 1.1), (b, mx))]; M.face(q[::-1] if s > 0 else q, LIME_D)
        bx(M, -1, 1, s * Y, s * (Y + .7), 28.4, 31, LIME_D)
    for z0, z1, o, c in ((31, 32, .9, LIME_D), (32, 34.8, .25, LIME), (34.8, 36.4, 1.5, LIME_D), (36.4, 44.2, 0, LIME), (44.2, 45.2, .9, LIME_D), (45.2, 49.5, -.3, LIME)): bx(M, -X - o, X + o, -Y - o, Y + o, z0, z1, c)
    if lod < 2:
        R = random.Random(3)
        for s in (-1, 1):
            for k in range(44): x = -21.6 + k; cyl(M, x, s * (Y + .3), 32.1, 34.0 + R.uniform(-.2, .3), .28, LIME_D, 5, .2)
            for k in range(11): x = -20 + k * 4; cyl_shield(M, x, s * (Y + .02), 40.4, s)
            for k in range(22): x = -21.5 + k * 2.05; bx(M, x - .3, x + .3, s * (Y - .4), s * (Y + .1), 49.5, 50.4, LIME_D)
    return M


def cyl_shield(M, x, y, z, s):
    q = [(x + math.cos(k / 10 * math.tau) * 1.2, y + s * .18, z + math.sin(k / 10 * math.tau) * 1.2) for k in range(10)]
    M.face(q[::-1] if s > 0 else q, LIME_D); q = [(a + (x - a) * .25, y + s * .24, c + (z - c) * .25) for a, _, c in q]; M.face(q[::-1] if s > 0 else q, LIME)


def eiffel(lod):
    M = K.Mesh(f'eiffel-{lod}'); C, C2 = '#8a7562', '#77644f'
    half = lambda z: 62.5 * math.exp(-z / 78) + 2.2 * (1 - z / 330) + .8 if z > 0 else 63
    leg = lambda z: max(.1, 12.5 * (1 - z / 118)) if z < 115 else 0
    lv = (0, 14, 28, 42, 57, 72, 86, 101, 115, 135, 155, 178, 202, 228, 254, 276) if lod < 2 else (0, 28, 57, 86, 115, 155, 202, 276)
    for z0, z1 in zip(lv, lv[1:]):
        a0, a1, l0, l1 = half(z0), half(z1), leg(z0), leg(z1); w = 1.5 if z0 < 115 else 1.0
        for sx in (-1, 1):
            for sy in (-1, 1):
                if l0 > 1:                                         # four legs, each a lattice box
                    P = lambda h, l, z: [(sx * h, sy * h, z), (sx * (h - 2 * l), sy * h, z), (sx * (h - 2 * l), sy * (h - 2 * l), z), (sx * h, sy * (h - 2 * l), z)]
                    p, q = P(a0, l0, z0), P(a1, l1, z1)
                    for k in range(4):
                        bar(M, p[k], q[k], w, C, 4); bar(M, p[k], q[(k + 1) % 4], w * .5, C2, 3); bar(M, p[(k + 1) % 4], q[k], w * .5, C2, 3); bar(M, q[k], q[(k + 1) % 4], w * .55, C2, 3)
                else: bar(M, (sx * a0, sy * a0, z0), (sx * a1, sy * a1, z1), w, C, 4)
        if l0 <= 1:
            p = [(a0, a0, z0), (-a0, a0, z0), (-a0, -a0, z0), (a0, -a0, z0)]; q = [(a1, a1, z1), (-a1, a1, z1), (-a1, -a1, z1), (a1, -a1, z1)]
            for k in range(4): bar(M, p[k], q[(k + 1) % 4], .6, C2, 3); bar(M, p[(k + 1) % 4], q[k], .6, C2, 3); bar(M, q[k], q[(k + 1) % 4], .6, C2, 3)
    for z, o, t in ((57, 5, 5), (115, 3, 4), (276, 3.5, 3)): h = half(z) + o; bx(M, -h, h, -h, h, z - t * .4, z + t * .6, C2)
    # the great arches under the first platform
    for ax in range(4):
        P = [(math.cos(k / 8 * math.pi) * 37, 12 + math.sin(k / 8 * math.pi) * 37) for k in range(9)]
        for (a, b), (c, d) in zip(P, P[1:]):
            f = lambda u, z: ((u, half(z), z), (u, -half(z), z), (half(z), u, z), (-half(z), u, z))[ax]
            bar(M, f(a, b), f(c, d), 1.2, C, 4)
    cyl(M, 0, 0, 277, 296, 4.2, C, 6, 2.6); cyl(M, 0, 0, 296, 330, .8, C2, 4, .3)
    return M


def sacrecoeur(lod):
    M = K.Mesh(f'sacrecoeur-{lod}'); n = seg(lod, 16, 10, 6); W, S, D = '#f0ece0', '#d9d3c3', '#c9c2b0'
    oblong(M, -17, 17, -42, 24, -9, 22, W); oblong(M, -26, 26, -14, 10, -9, 22, W); gable(M, -9, 9, -42, 26, 22, 7, .6, S, W)
    for z in (9, 21.4): bx(M, -17.4, 17.4, -42.4, 24.4, z, z + .7, S); bx(M, -26.4, 26.4, -14.4, 10.4, z, z + .7, S)
    # the porch: three round arches, two bronze riders on it, the steps
    oblong(M, -15, 15, 24, 31, -9, 13, W); bx(M, -15.5, 15.5, 23.6, 31.5, 13, 14, S)
    for x in (-9.6, 0, 9.6): arch(M, x, 31, .2, 6, 10.4, '#4a463f', lod, .08, S)
    for x in (-10.5, 10.5): bx(M, x - 1.3, x + 1.3, 26, 30, 14, 15.6, S); bar(M, (x, 25.8, 17.4), (x, 30, 17.6), .95, '#5f8a78', 6); bar(M, (x, 29.6, 17.8), (x, 31, 20), .5, '#5f8a78', 5); bar(M, (x, 28, 18), (x, 28, 21), .55, '#5f8a78', 5)
    arch(M, 0, 26, 15, 7, 11, S, lod, .1, D)
    for k in range(6 if lod < 2 else 2): d = k * (1.6 if lod < 2 else 5); bx(M, -20, 20, 31, 34 + d, -9, -.1 - k * (1.2 if lod < 2 else 3.6), S, skip=('b',))
    def cupola(x, y, z, r, h):
        cyl(M, x, y, z - 4, z + r * .95, r, W, n)
        if lod < 2:
            for k in range(8): a = k / 8 * math.tau + .39; bar(M, (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z + .2), (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z + r * .8), r * .12, '#5a564e', 4)
        cyl(M, x, y, z + r * .95, z + r * 1.05, r * 1.1, S, n)
        dome(M, x, y, z + r * 1.05, [(r * a, h * b) for a, b in ((1.0, 0), (1.02, .18), (.95, .38), (.8, .58), (.58, .76), (.3, .9), (.2, .93))], W, n)
        cyl(M, x, y, z + r * 1.05 + h * .93, z + r * 1.05 + h * 1.12, r * .2, S, 6); cyl(M, x, y, z + r * 1.05 + h * 1.12, z + r * 1.05 + h * 1.32, r * .22, W, 6, .02)
    for x in (-18, 18):
        for y in (-18.5, 13): cupola(x, y, 27, 4.6, 12)
    cyl(M, 0, -3, 22, 34, 10.8, W, n); cyl(M, 0, -3, 34, 35, 11.5, S, n)
    if lod < 2:
        for k in range(16): a = k / 16 * math.tau; bar(M, (math.cos(a) * 10.6, -3 + math.sin(a) * 10.6, 36), (math.cos(a) * 10.6, -3 + math.sin(a) * 10.6, 44), .55, S, 5)
    cupola(0, -3, 37, 9.4, 26)
    bx(M, -4.6, 4.6, -56, -46.8, -9, 58, W, skip=('b',)); bx(M, -5.1, 5.1, -56.5, -46.3, 57, 58.4, S); arch(M, 0, -46.8, 42, 4, 12, '#4a463f', lod, .1, S)
    cyl(M, 0, -51.4, 58, 64, 4.4, W, n); dome(M, 0, -51.4, 64, [(4.7, 0), (4.6, 3), (3.8, 7), (2.4, 11), (.9, 14), (.5, 18), (.05, 20)], W, n)
    return M


def pyramide(lod):
    M = K.Mesh(f'pyramide-{lod}'); R, H, g, g2, f = 17.7, 21.6, '#9fb9c4', '#b6ccd4', '#e4e8ea'
    P = [(R, R, 0), (-R, R, 0), (-R, -R, 0), (R, -R, 0)]; bx(M, -R - .6, R + .6, -R - .6, R + .6, -2, .25, '#b9b2a4', skip=('b',))
    n = (9, 6, 1)[lod]
    for k in range(4):
        a, b = P[k], P[(k + 1) % 4]; at = lambda u, v: tuple((a[i] + (b[i] - a[i]) * u) * (1 - v) + (0, 0, H)[i] * v for i in range(3))
        for j in range(n):
            v0, v1 = j / n, (j + 1) / n
            if j == n - 1: M.face([at(0, v0), at(1, v0), (0, 0, H)], g2)
            else: M.quad(at(0, v0), at(1, v0), at(1, v1), at(0, v1), g if j % 2 else g2)
        if lod < 2:
            for j in range(1, n + 3): u = j / (n + 3); bar(M, at(u, 0), tuple(b[i] + ((0, 0, H)[i] - b[i]) * (1 - u) for i in range(3)), .07, f, 3); bar(M, at(u, 0), tuple(a[i] + ((0, 0, H)[i] - a[i]) * u for i in range(3)), .07, f, 3)
            for j in range(1, n): bar(M, at(0, j / n), at(1, j / n), .05, f, 3)
        bar(M, a, (0, 0, H), .16, f, 4)
    for sx in (-1, 1):
        x = sx * 27; q = [(x + 4, 4, .1), (x - 4, 4, .1), (x - 4, -4, .1), (x + 4, -4, .1)]
        for k in range(4): M.face([q[k], q[(k + 1) % 4], (x, 0, 5)], g2)
    bx(M, -3, 3, R - 2.4, R + .5, .2, 4, g, skip=('b',)); bx(M, -3.2, 3.2, R - 2.4, R + .7, 4, 4.25, f)
    return M


def carrousel(lod):
    M = K.Mesh(f'carrousel-{lod}'); n = seg(lod, 10, 6, 4); X, Y, pink = 11.5, 4.6, '#b98c80'
    for x0, x1 in ((-11.5, -8.9), (-5.3, -3.4), (3.4, 5.3), (8.9, 11.5)): oblong(M, x0, x1, -Y, Y, -2, 12, LIME)
    for c, r, spr in ((0, 3.4, 6.2), (-7.1, 1.8, 4.6), (7.1, 1.8, 4.6)):
        for s in (-1, 1): spandrel(M, 'y', s * Y, s, c, r, spr, 12, LIME, n)
        vault(M, 'y', c, r, spr, -Y, Y, LIME_D, n)
    for s in (-1, 1):
        for x in (-10.2, -4.35, 4.35, 10.2):
            cyl(M, x, s * (Y + .7), .9, 9.4, .42, pink, seg(lod, 10, 6, 4), .36); bx(M, x - .7, x + .7, s * Y, s * (Y + 1.3), -2, .9, LIME_D); bx(M, x - .6, x + .6, s * Y, s * (Y + 1.2), 9.4, 10.1, LIME)
            cyl(M, x, s * (Y + .6), 12, 14.2, .4, LIME, 6, .25)
        if lod < 2:
            for x in (-7.1, 7.1): bx(M, x - 1.6, x + 1.6, s * Y, s * (Y + .15), 7.3, 9.4, LIME_D)
    for z0, z1, o, c in ((10.1, 12, 1.3, LIME_D), (12, 14.6, -.1, LIME), (14.6, 15.2, .4, LIME_D)): bx(M, -X - o * .3, X + o * .3, -Y - o, Y + o, z0, z1, c)
    for x in (-1.5, -.5, .5, 1.5): bar(M, (x, -1, 16.6), (x, 1.3, 16.9), .34, BRONZE, 5); bar(M, (x, 1.2, 17), (x, 1.8, 18.3), .2, BRONZE, 4)
    bx(M, -1, 1, -3, -1.4, 15.2, 17, BRONZE); cyl(M, 0, -2.2, 17, 19, .4, GILT, 6, .2)
    return M


def palace(M, x0, x1, H, lod, D=8.0, pav=False):
    """A run of palace: arcade, two tall storeys with pilasters, a cornice, a steep slate roof with dormers (a pavilion: taller, domed)."""
    bx(M, x0, x1, -D, D, -3, H, LIME, skip=('b',)); n = max(1, round((x1 - x0) / 5.2)); w = (x1 - x0) / n
    for z, o in ((6.6, .3), (13.2, .25), (H - .6, .6)): bx(M, x0 - .02, x1 + .02, -D - o, D + o, z, z + .6, LIME_D)
    for k in range(n):
        x = x0 + (k + .5) * w
        for s in (1, -1):
            f = (lambda a, b, c, d, e, g, col: bx(M, a, b, min(s * c, s * d), max(s * c, s * d), e, g, col))
            if lod < 2: f(x - w / 2 - .35, x - w / 2 + .35, D, D + .28, 0, H - .6, LIME_D)
            f(x - 1.25, x + 1.25, D, D + .06, .4, 5.4, DARK if lod < 2 else GLASS); f(x - .95, x + .95, D, D + .08, 8.0, 12.2, GLASS); f(x - .85, x + .85, D, D + .08, 14.6, H - 1.8, GLASS)
            if lod < 2: f(x - 1.25, x + 1.25, D, D + .3, 12.3, 12.8, LIME_D); f(x - 1.15, x + 1.15, D, D + .12, 5.4, 5.9, LIME_D)
    h = 10.5 if pav else 6.2; t = 3.2 if pav else 3.6
    q0 = [(x1 + .4, D + .4), (x0 - .4, D + .4), (x0 - .4, -D - .4), (x1 + .4, -D - .4)]; q1 = [(x1 - (t if pav else 0), D - t), (x0 + (t if pav else 0), D - t), (x0 + (t if pav else 0), -D + t), (x1 - (t if pav else 0), -D + t)]
    for k in range(4): j = (k + 1) % 4; M.quad((*q0[k], H), (*q0[j], H), (*q1[j], H + h), (*q1[k], H + h), SLATE)
    M.face([(*q, H + h) for q in q1], ZINC); bx(M, x0 + t, x1 - t, -.3, .3, H + h, H + h + .9, GILT if pav else ZINC)
    if lod < 2:
        for k in range(n):
            x = x0 + (k + .5) * w
            for s in (1, -1): bx(M, x - .9, x + .9, min(s * (D - 2.4), s * (D - .1)), max(s * (D - 2.4), s * (D - .1)), H + .3, H + 3.4, LIME); bx(M, x - .5, x + .5, min(s * (D - .1), s * D), max(s * (D - .1), s * D), H + .9, H + 2.8, GLASS); bx(M, x - 1.1, x + 1.1, min(s * (D - 2.4), s * (D + .1)), max(s * (D - 2.4), s * (D + .1)), H + 3.4, H + 3.8, LIME_D)
    for x in (x0 + 2, x1 - 2): bx(M, x - .8, x + .8, -1.2, 1.2, H + h - 1, H + h + 3, LIME_D)


def louvre(lod):
    M = K.Mesh(f'louvre-{lod}'); palace(M, -24, 24, 19.5, lod); return M


def pavillon(lod):
    M = K.Mesh(f'pavillon-{lod}'); palace(M, -10.4, 10.4, 25, lod, 9.6, True); return M


def guichet(lod):
    """The passage under the wing: one broad arch over the road (12 m clear), a smaller one either side; two pavilions flank it."""
    M = K.Mesh(f'guichet-{lod}'); n = seg(lod, 12, 8, 4); D, H = 8.0, 19.5
    for x0, x1 in ((-15, -13), (-8.4, -6), (6, 8.4), (13, 15)): bx(M, x0, x1, -D, D, -3, 13, LIME, skip=('b',))
    for c, r, spr in ((0, 6, 3.6), (-10.7, 2.3, 4.2), (10.7, 2.3, 4.2)):
        for s in (-1, 1): spandrel(M, 'y', s * D, s, c, r, spr, 13, LIME, n)
        vault(M, 'y', c, r, spr, -D, D, LIME_D, n)
        if lod < 2:
            for s in (-1, 1):
                for k in range(n): a, b = k / n * math.pi, (k + 1) / n * math.pi; q = [(c + math.cos(t) * e, s * (D + .12), spr + math.sin(t) * e) for t, e in ((a, r), (a, r + .7), (b, r + .7), (b, r))]; M.face(q[::-1] if s > 0 else q, LIME_D)
    bx(M, -15, 15, -D, D, 13, H, LIME)
    for z, o in ((12.8, .3), (H - .6, .6)): bx(M, -15, 15, -D - o, D + o, z, z + .6, LIME_D)
    for k in range(6):
        x = -12.5 + k * 5
        for s in (-1, 1): bx(M, x - .9, x + .9, min(s * D, s * (D + .08)), max(s * D, s * (D + .08)), 14.4, 18, GLASS)
    for s in (-1, 1): M.quad(*[(x, s * y, z) for x, y, z in ((15, D + .4, H), (-15, D + .4, H), (-15, D - 3.6, H + 6.2), (15, D - 3.6, H + 6.2))][::s], SLATE)
    bx(M, -15, 15, -D + 3.6, D - 3.6, H + 5.9, H + 6.2, ZINC)
    for sx in (-1, 1):
        palace(M, sx * 15 if sx > 0 else -29, 29 if sx > 0 else -15, 23, lod, 9.2, True)
    return M


def grandpalais(lod):
    """The great glass hall between the avenue and the river: a colonnaded stone front, an iron and glass vault, the dome and its flag."""
    M = K.Mesh(f'grandpalais-{lod}'); g, g2, f = '#a9c0bd', '#bccfca', '#6f8f84'; n = seg(lod, 12, 8, 5)
    bx(M, -100, 100, -27, 27, -3, 18, LIME, skip=('b',)); bx(M, -100.6, 100.6, -27.6, 27.6, 17.4, 19, LIME_D); bx(M, -22, 22, 27, 36, -3, 20, LIME, skip=('b',)); bx(M, -23, 23, 27, 37, 20, 21.6, LIME_D)
    for k in range(34 if lod < 2 else 12):
        x = -97 + k * (194 / (33 if lod < 2 else 11))
        if abs(x) > 24: cyl(M, x, 29.4, .8, 14.6, .8, LIME, seg(lod, 8, 6, 4), .7); bx(M, x - 1.6, x + 1.6, 27, 27.1, 2, 12, '#6b6f6c')
    bx(M, -100, -23, 27, 31, -3, .8, LIME_D); bx(M, 23, 100, 27, 31, -3, .8, LIME_D)
    for a, b in ((-100, -23), (23, 100)): bx(M, a, b, 27, 31, 14.6, 17.4, LIME)
    for x in (-13, 0, 13): arch(M, x, 36, 0, 9, 15, '#5a6f6a', lod, .1, LIME_D)
    P = [(math.cos(k / n * math.pi) * 24, 19 + math.sin(k / n * math.pi) * 17) for k in range(n + 1)]; m = (20, 10, 2)[lod]
    for (a, b), (c, d) in zip(P, P[1:]):
        for k in range(m): x0, x1 = -96 + k * 192 / m, -96 + (k + 1) * 192 / m; M.quad((x0, a, b), (x0, c, d), (x1, c, d), (x1, a, b), g if k % 2 else g2)
    for s in (-1, 1): q = [(s * 96, y, z) for y, z in P]; M.face(q if s > 0 else q[::-1], g2)
    if lod < 2:
        for k in range(m + 1):
            x = -96 + k * 192 / m
            for (a, b), (c, d) in zip(P, P[1:]): bar(M, (x, a * 1.006, b + .1), (x, c * 1.006, d + .1), .28, f, 4)
    cyl(M, 0, 0, 34, 37, 17, f, 16 if lod < 2 else 8); dome(M, 0, 0, 37, [(16.4, 0), (14.6, 5), (10.6, 9), (5, 11.6), (1.6, 12.4)], g2, 16 if lod < 2 else 8); cyl(M, 0, 0, 49.4, 53, 1.6, f, 8, 1.2); cyl(M, 0, 0, 53, 64, .18, IRON, 4)
    bx(M, .2, 6.5, -.05, .05, 59.6, 63.6, '#22408c'); bx(M, 2.3, 4.4, -.07, .07, 59.6, 63.6, WHITE); bx(M, 4.4, 6.5, -.08, .08, 59.6, 63.6, '#c8283a'); return M


def obelisque(lod):
    M = K.Mesh(f'obelisque-{lod}'); g = '#c79a7e'
    bx(M, -4.6, 4.6, -4.6, 4.6, -1, .6, STONE_D); bx(M, -2.3, 2.3, -2.3, 2.3, .6, 4.6, STONE); bx(M, -2.6, 2.6, -2.6, 2.6, 4.6, 5.1, STONE_D); bx(M, -1.7, 1.7, -1.7, 1.7, 5.1, 8.8, STONE)
    q0, q1 = [(1.2, 1.2), (-1.2, 1.2), (-1.2, -1.2), (1.2, -1.2)], [(.78, .78), (-.78, .78), (-.78, -.78), (.78, -.78)]
    for k in range(4):
        a, b, c, d = q0[k], q0[(k + 1) % 4], q1[(k + 1) % 4], q1[k]; M.quad((*a, 8.8), (*b, 8.8), (*c, 30), (*d, 30), g); M.face([(*d, 30), (*c, 30), (0, 0, 32.4)], GILT)
        if lod < 2:
            for j in range(16 if lod == 0 else 8):
                t = (j + .5) / (16 if lod == 0 else 8); w = 1.2 - .42 * t + .02; z = 8.8 + 21.2 * t
                for o in (-.45, 0, .45):
                    x, y = ((o, w), (-w, o), (o, -w), (w, o))[k]; bx(M, x - (.13 if k % 2 == 0 else .01), x + (.13 if k % 2 == 0 else .01), y - (.01 if k % 2 == 0 else .13), y + (.01 if k % 2 == 0 else .13), z - .3, z + .3, '#a87c62')
    for k in range(12 if lod < 2 else 0): a = k / 12 * math.tau; cyl(M, math.cos(a) * 6.2, math.sin(a) * 6.2, 0, 1.1, .09, GREEN_D, 5)
    return M


def fontaine(lod):
    M = K.Mesh(f'fontaine-{lod}'); n = seg(lod, 20, 12, 8); w = '#a9c8cf'
    cyl(M, 0, 0, -1, .7, 8.2, STONE, n); cyl(M, 0, 0, .7, .72, 7.6, w, n); cyl(M, 0, 0, .7, 3.2, 1.4, GREEN, 8, .8); cyl(M, 0, 0, 3.2, 3.9, 1.2, GREEN, n, 3.3); cyl(M, 0, 0, 3.9, 4.0, 3.2, w, n); cyl(M, 0, 0, 4, 5.8, .7, GREEN, 8, .5)
    cyl(M, 0, 0, 5.8, 6.3, .6, GILT, n, 1.8); cyl(M, 0, 0, 6.3, 6.4, 1.7, w, n); cyl(M, 0, 0, 6.4, 8, .3, GILT, 6, .12); cyl(M, 0, 0, 8, 9.4, .12, WHITE, 5, .3)
    for k in range(6):
        a = k / 6 * math.tau; x, y = math.cos(a), math.sin(a); cyl(M, x * 1.7, y * 1.7, .7, 2.6, .32, GREEN, 5, .2); cyl(M, x * 1.7, y * 1.7, 2.6, 2.95, .2, GILT, 5)
        if lod < 2:
            for t in range(4): p = lambda q: (x * (7 - q * 1.15), y * (7 - q * 1.15), .8 + math.sin(min(1, q / 4) * math.pi * .62) * 3.6); bar(M, p(t), p(t + 1), .07, WHITE, 3)
    return M


def sails(M, x, y, z, R, col, lod, rot=.5, canvas=None):
    for k in range(4):
        a = rot + k * math.pi / 2; dx, dz = math.cos(a), math.sin(a); px, pz = -dz, dx; w = R * .17
        bar(M, (x, y, z), (x + dx * R, y, z + dz * R), R * .014 + .03, col, 4); bar(M, (x + dx * R * .2 + px * w, y, z + dz * R * .2 + pz * w), (x + dx * R + px * w, y, z + dz * R + pz * w), .04, col, 3)
        if lod < 2:
            for j in range(9): t = .2 + j * .1; bar(M, (x + dx * R * t, y, z + dz * R * t), (x + dx * R * t + px * w, y, z + dz * R * t + pz * w), .035, col, 3)
        if canvas: q = [(x + dx * R * .2, y, z + dz * R * .2), (x + dx * R, y, z + dz * R), (x + dx * R + px * w, y, z + dz * R + pz * w), (x + dx * R * .2 + px * w, y, z + dz * R * .2 + pz * w)]; M.face(q, canvas); M.face([(a, b - .03, c) for a, b, c in q[::-1]], canvas)
    cyl(M, x, y, z - .25, z + .25, .3, col, 6)


def moulin(lod):
    M = K.Mesh(f'moulin-{lod}')                                    # on a one-storey house at the corner of the street, a green gate beside it
    bx(M, -4.5, 4.5, -4, 4, -2, 4.2, '#e6dcc6', skip=('b',)); bx(M, -4.8, 4.8, -4.3, 4.3, 4.2, 4.5, LIME_D)
    for x in (-2.7, 2.7): window(M, x, 4, 1.1, 1.1, 1.9, lod, GREEN)
    arch(M, 0, 4, 0, 1.4, 2.7, GREEN, lod, .08, LIME_D)
    bx(M, -2.4, 2.4, -2.4, 2.4, 4.5, 5.1, WOOD_D)
    q0, q1 = 2.1, 1.6; P = lambda h, z: [(h, h, z), (-h, h, z), (-h, -h, z), (h, -h, z)]; a, b = P(q0, 5.1), P(q1, 10.6)
    for k in range(4): M.quad(a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k], WOOD)
    if lod < 2:
        for k in range(4):
            for j in range(1, 8): t = j / 8; p = [a[k][i] + (b[k][i] - a[k][i]) * t for i in range(3)]; q = [a[(k + 1) % 4][i] + (b[(k + 1) % 4][i] - a[(k + 1) % 4][i]) * t for i in range(3)]; bar(M, p, q, .04, WOOD_D, 3)
    gable(M, -1.7, 1.7, -1.9, 1.9, 10.6, 1.9, .25, WOOD_D, WOOD); sails(M, 0, 2.35, 10.9, 6.2, '#e9e2d2', lod, .62)
    return M


def moulinrouge(lod):
    M = K.Mesh(f'moulinrouge-{lod}'); r, r2 = '#b5271f', '#8f1d18'
    bx(M, -13, 13, -8, 8, -2, 8.4, '#c9382c', skip=('b',)); bx(M, -13.3, 13.3, -8.3, 8.6, 8.4, 9.2, '#e9d9b8')
    for k in range(5): arch(M, -10 + k * 5, 8, .1, 3, 4.6, '#3a2320', lod, .08, '#e9d9b8')
    bx(M, -13.2, 13.2, 8, 10, 5.4, 5.9, GILT); n = seg(lod, 10, 8, 6)
    if lod < 2:
        for k in range(33): cyl(M, -12.8 + k * .8, 10.05, 5.5, 5.8, .12, '#fff0c0', 4)
    cyl(M, 0, 2, 9.2, 19, 4.2, r, n, 2.9); cyl(M, 0, 2, 13.4, 13.9, 4.0, r2, n); cyl(M, 0, 2, 19, 22.4, 3.3, r2, n, .3)
    for x in (0,): window(M, x, 5.75, 10.2, 1.2, 1.9, lod); window(M, x, 5.3, 15.2, 1, 1.6, lod)
    sails(M, 0, 6.2, 17.6, 9.5, r2, lod, .3); return M


def metro(lod):
    M = K.Mesh(f'metro-{lod}')                                     # the stair's rail of cast-iron shields, two stems, amber lamps, the plain sign
    bx(M, -2.2, 2.2, -5, 1.2, -.02, .1, '#8f8a80'); bx(M, -1.7, 1.7, -4.6, 1.0, .1, .12, '#26241f')
    for x in (-2, 2):
        bx(M, x - .06, x + .06, -4.9, 1, .1, 1.1, GREEN)
        if lod < 2:
            for k in range(7): bx(M, x - .1, x + .1, -4.7 + k * .85, -4.2 + k * .85, .3, .95, '#3f6a52')
        P = [(x, 1.1, 0), (x * 1.02, 1.12, 2.0), (x * .98, 1.15, 3.2), (x * .85, 1.3, 4.0), (x * .62, 1.5, 4.25)]
        for a, b in zip(P, P[1:]): bar(M, a, b, .09, GREEN, 6)
        cyl(M, x * .58, 1.55, 3.85, 4.3, .12, '#e8892c', 6, .24)
    bx(M, -2, 2, -4.95, -4.85, .1, 1.1, GREEN); bx(M, -1.25, 1.25, 1.1, 1.2, 3.1, 3.7, '#d8c98a'); bx(M, -1.35, 1.35, 1.05, 1.15, 3.02, 3.78, GREEN); bar(M, (-2, 1.15, 3.3), (2, 1.15, 3.3), .05, GREEN, 4)
    return M


def colonne(lod):
    M = K.Mesh(f'colonne-{lod}'); n = seg(lod, 14, 10, 6)
    cyl(M, 0, 0, -.3, .6, .72, GREEN_D, n); cyl(M, 0, 0, .6, 3.2, .62, '#ddd5c4', n); cyl(M, 0, 0, 3.2, 3.5, .8, GREEN, n); dome(M, 0, 0, 3.5, [(.85, 0), (.75, .35), (.45, .7), (.12, .95), (.04, 1.35)], GREEN, n)
    for k, c in enumerate(('#c94f3a', '#e0b23a', '#2f6f9a', '#2f2a2c', '#d88a9a')):
        a0, a1 = k / 5 * math.tau + .1, (k + 1) / 5 * math.tau - .12; P = [(math.cos(a0 + (a1 - a0) * t / 2) * .645, math.sin(a0 + (a1 - a0) * t / 2) * .645) for t in range(3)]
        for (a, b), (d, e) in zip(P, P[1:]): M.quad((a, b, .95), (d, e, .95), (d, e, 2.9), (a, b, 2.9), c); M.quad((a * 1.01, b * 1.01, 1.9), (d * 1.01, e * 1.01, 1.9), (d * 1.01, e * 1.01, 2.35), (a * 1.01, b * 1.01, 2.35), WHITE)
    return M


def kiosque(lod):
    M = K.Mesh(f'kiosque-{lod}')
    bx(M, -1.8, 1.8, -1, 1, -.2, 2.5, GREEN, skip=('b',)); bx(M, -2.0, 2.0, -1.2, 1.9, 2.5, 2.7, GREEN_D); dome(M, 0, 0, 2.7, [(1.5, 0), (1.2, .4), (.5, .75), (.1, 1.0), (.04, 1.4)], GREEN, 8)
    bx(M, -1.6, 1.6, 1, 1.35, .6, .95, WOOD); R = random.Random(8)
    for k in range(10 if lod < 2 else 4): w = 3.1 / (10 if lod < 2 else 4); x = -1.55 + k * w; [bx(M, x, x + w * .85, 1.0, 1.06, z, z + .42, R.choice(('#d8402e', '#f0e8d8', '#2f6f9a', '#e0b23a', '#f5f1e6', '#5a8a5a'))) for z in (1.05, 1.55, 2.02)]
    return M


def reverbere(lod):
    M = K.Mesh(f'reverbere-{lod}'); n = seg(lod, 8, 6, 4)
    cyl(M, 0, 0, -.3, .7, .2, GREEN_D, n, .13); cyl(M, 0, 0, .7, 4.2, .075, GREEN_D, n, .055); bar(M, (-.4, 0, 3.5), (.4, 0, 3.5), .03, GREEN_D, 4)
    cyl(M, 0, 0, 4.2, 4.85, .13, '#f6ecca', 4, .27); cyl(M, 0, 0, 4.85, 5.15, .33, GREEN_D, 4, .1); cyl(M, 0, 0, 5.15, 5.35, .05, GREEN_D, 4, .02)
    return M


def wallace(lod):
    M = K.Mesh(f'wallace-{lod}'); n = seg(lod, 8, 6, 5)
    cyl(M, 0, 0, -.2, .35, .5, STONE, n); cyl(M, 0, 0, .35, 1.25, .34, GREEN, n, .28); cyl(M, 0, 0, 1.25, 1.35, .42, GREEN, n)
    for k in range(4): a = k * math.pi / 2; bar(M, (math.cos(a) * .24, math.sin(a) * .24, 1.35), (math.cos(a) * .24, math.sin(a) * .24, 2.2), .07, GREEN, 4)
    dome(M, 0, 0, 2.2, [(.46, 0), (.4, .16), (.2, .34), (.05, .45), (.02, .62)], GREEN, n); return M


def terrasse(lod):
    M = K.Mesh(f'terrasse-{lod}'); red = '#8f2f2a'
    M.quad((-4.5, -1.2, 3.1), (-4.5, 1.2, 2.45), (4.5, 1.2, 2.45), (4.5, -1.2, 3.1), red); M.quad((4.5, -1.2, 3.08), (4.5, 1.2, 2.43), (-4.5, 1.2, 2.43), (-4.5, -1.2, 3.08), '#6f2420'); bx(M, -4.5, 4.5, 1.18, 1.22, 2.1, 2.46, red)
    for x in (-4.45, 4.45): bar(M, (x, 1.15, 0), (x, 1.15, 2.4), .03, IRON, 4)
    for k in range(5):
        for r in range(2):
            x, y = -3.6 + k * 1.8, -.6 + r * 1.35; cyl(M, x, y, 0, .72, .04, IRON, 4); cyl(M, x, y, .72, .76, .34, '#e9e4d8', seg(lod, 10, 7, 5))
            if lod < 2:
                for s in (-1, 1): bx(M, x + s * .62 - .2, x + s * .62 + .2, y - .2, y + .2, .42, .46, '#c9a262'); bx(M, x + s * .82 - .02, x + s * .82 + .02, y - .2, y + .2, .46, .88, '#b9874a'); [bar(M, (x + s * .62 + a, y + b, 0), (x + s * .62 + a, y + b, .42), .015, '#8f6a3c', 3) for a in (-.17, .17) for b in (-.17, .17)]
    return M


def balustrade(lod):
    M = K.Mesh(f'balustrade-{lod}'); bx(M, -3, 3, -.18, .18, -1.5, .22, LIME_D, skip=('b',)); bx(M, -3, 3, -.17, .17, .86, 1.04, LIME)
    n = (14, 7, 0)[lod]
    for k in range(n): x = -2.6 + k * 5.2 / max(1, n - 1); cyl(M, x, 0, .22, .54, .07, LIME, 6, .12); cyl(M, x, 0, .54, .86, .12, LIME, 6, .06)
    if not n: bx(M, -2.8, 2.8, -.06, .06, .22, .86, LIME_D)
    for x in (-2.9, 2.9): bx(M, x - .22, x + .22, -.22, .22, -1.5, 1.1, LIME, skip=('b',))
    return M


# ------------------------------------------------------------------ the Ventoux
def observatoire(lod):
    M = K.Mesh(f'observatoire-{lod}'); n = seg(lod, 14, 10, 6); w, w2, red = '#f0efe9', '#d8d6cd', '#c2362b'
    bx(M, -20, 20, -8, 8, -6, 9.5, w, skip=('b',)); bx(M, -20.4, 20.4, -8.4, 8.4, 9.5, 10.2, w2); bx(M, -12, 13, -6, 6, 10.2, 14.5, w, skip=('b',)); bx(M, -12.3, 13.3, -6.3, 6.3, 14.5, 15, w2); bx(M, 20, 33, -6, 7, -6, 5.2, '#cfc8b8', skip=('b',)); bx(M, 19.8, 33.3, -6.3, 7.3, 5.2, 5.6, w2)
    for z in (1.2, 4.2, 7.0):
        for k in range(10): x = -17.5 + k * 3.8; bx(M, x - .7, x + .7, 8, 8.06, z, z + 1.4, GLASS); (bx(M, x - .7, x + .7, -8.06, -8, z, z + 1.4, GLASS) if lod < 2 else None)
    cyl(M, 3, 0, 15, 33, 4.6, w, n, 3.7); cyl(M, 3, 0, 24, 24.8, 4.7, w2, n); cyl(M, 3, 0, 33, 34.2, 5.2, w2, n); cyl(M, 3, 0, 34.2, 37, 3.4, w, n, 3.0)
    for k in range(6):
        z0 = 37 + k * 3.2; cyl(M, 3, 0, z0, z0 + 3.2, 1.35 - k * .17, red if k % 2 == 0 else w, 8, 1.35 - (k + 1) * .17)
    cyl(M, 3, 0, 56.2, 60, .12, IRON, 4)
    for x, y, z in ((8.2, 3, 20), (-1.5, 3.6, 28), (3, 5.2, 30)): cyl(M, x, y, z - .9, z + .9, .9, w, 8)
    cyl(M, -15, -3, 10.2, 13, 2.4, w, n); dome(M, -15, -3, 13, [(2.6, 0), (2.4, 1.1), (1.6, 2.1), (.1, 2.7)], w2, n)
    return M


def reynard(lod):
    M = K.Mesh(f'reynard-{lod}'); W, D = 26, 12
    bx(M, -W / 2, W / 2, -D / 2, D / 2, -3, 3.3, STONE, skip=('b',)); bx(M, -W / 2, W / 2, -D / 2, D / 2, 3.3, 6.2, WOOD, skip=('b',)); gable(M, -W / 2, W / 2, -D / 2, D / 2, 6.2, 4.2, 1.3, '#6d6a66', WOOD, along='x')
    bx(M, -W / 2, W / 2, D / 2, D / 2 + 6, -3, .3, STONE_D, skip=('b',))
    for k in range(7): x = -10.5 + k * 3.5; (window(M, x, D / 2, .9, 1.8, 1.6, lod, None, WOOD_D) if k != 3 else bx(M, x - .8, x + .8, D / 2, D / 2 + .08, .3, 2.6, WOOD_D)); window(M, x, D / 2, 4.1, 1.1, 1.3, lod, '#8f2f2a', WHITE)
    if lod < 2:
        for k in range(5):
            x = -9.6 + k * 4.8; bx(M, x - .9, x + .9, D / 2 + 2.2, D / 2 + 3.0, 1.0, 1.06, WOOD); [bx(M, x - .9, x + .9, D / 2 + y, D / 2 + y + .3, .7, .75, WOOD_D) for y in (1.6, 3.3)]; cyl(M, x, D / 2 + 2.6, .3, 2.9, .04, IRON, 4); cyl(M, x, D / 2 + 2.6, 2.7, 3.2, 1.4, ('#f0e6d0', '#c8342c')[k % 2], 8, .05)
        for k in range(27): x = -13 + k; bar(M, (x, D / 2 + 5.9, .3), (x, D / 2 + 5.9, 1.3), .04, WOOD_D, 3)
        bx(M, -13, 13, D / 2 + 5.84, D / 2 + 5.96, 1.3, 1.4, WOOD)
    bx(M, 6, 7, -1, 0, 8, 11.6, STONE); bx(M, -W / 2 - .3, -W / 2, D / 2 - 1, D / 2 + 1, 3.4, 4.6, WOOD_D); return M


def borie(lod):
    M = K.Mesh(f'borie-{lod}'); n = seg(lod, 14, 10, 7); R = random.Random(4)
    prof = [(2.9, -.6), (2.85, 1.5), (2.5, 2.3), (2.0, 3.0), (1.4, 3.6), (.75, 4.0), (.3, 4.2)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        m = 2 if lod == 0 else 1
        for k in range(m): t0, t1 = k / m, (k + 1) / m; ra, rb = r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1; cyl(M, 0, 0, z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1, ra, R.choice((STONE, '#c4bba6', STONE_D)), n, max(ra * .97, rb)); 
    bx(M, -.55, .55, 2.4, 2.95, -.2, 1.6, DARK); bx(M, -.9, .9, 2.4, 3.02, 1.6, 1.85, '#c4bba6'); return M


def lavande(lod):
    M = K.Mesh(f'lavande-{lod}'); R = random.Random(6); cols = ('#8d7fb4', '#9a8cc0', '#8173a8', '#a698ca', '#8f86ac'); leaf = ('#8a9479', '#7d886d'); n = (16, 8, 3)[lod]
    ring = ((-.62, -.3), (-.6, .2), (-.36, .52), (0, .64), (.36, .52), (.6, .2), (.62, -.3)) if lod < 2 else ((-.6, -.3), (-.4, .5), (.4, .5), (.6, -.3))
    for r in range(8):
        x = -5.25 + r * 1.5
        cut = [[(x + a * R.uniform(.86, 1.1), -6 + k * 12 / n, b * (R.uniform(.84, 1.14) if b > 0 else 1)) for a, b in ring] for k in range(n + 1)]
        for k in range(n):
            for i in range(len(ring) - 1):
                low = i in (0, len(ring) - 2); M.quad(cut[k][i], cut[k + 1][i], cut[k + 1][i + 1], cut[k][i + 1], R.choice(leaf if low else cols))
        for k, f in ((0, 1), (n, -1)): M.face(cut[k][::-1] if f > 0 else cut[k], leaf[0])
        if lod == 0:                                              # the flower spikes standing out of the hump
            for _ in range(58):
                a, y = R.uniform(-1.35, 1.35), R.uniform(-5.9, 5.9); sx, sz = math.sin(a) * .5, .16 + math.cos(a) * .42; tx, tz = math.sin(a) * .34, .2 + math.cos(a) * .24; w = .07; c = R.choice(cols)
                M.face([(x + sx - w, y, sz), (x + sx + w, y + .03, sz), (x + sx + tx, y + R.uniform(-.1, .1), sz + tz)], c); M.face([(x + sx + w, y + .03, sz), (x + sx - w, y, sz), (x + sx + tx, y + R.uniform(-.1, .1), sz + tz)], c)
    return M


def stele(lod):
    M = K.Mesh(f'stele-{lod}')
    for k in range(5): bx(M, -2.2 + k * .12, 2.2 - k * .12, .9 - k * .45, 2.9 - k * .45, -1, .16 * (k + 1), STONE if k % 2 else STONE_D, skip=('b',))
    bx(M, -1.9, 1.9, -1.6, 1, -1, .9, STONE, skip=('b',)); bx(M, -1.5, 1.5, -.9, -.45, .9, 2.9, '#d9d5ca'); bx(M, -1.65, 1.65, -1.05, -.35, .9, 1.1, STONE_D)
    if lod < 2:
        bar(M, (-.5, -.4, 1.75), (.45, -.4, 2.05), .09, '#8d897e', 5); [wheel(M, x, -.4, 1.5, .3, '#8d897e', 10, .025, axis='y') for x in (-.5, .5)]
        for x, c in ((-1.5, '#d8402e'), (-1.1, '#f0e8d8'), (1.2, '#2f6f9a'), (1.55, '#e0b23a'), (.8, '#f5f1e6')): cyl(M, x, .2, .9, 1.1, .045, c, 5)
    return M


def jalon(lod):
    M = K.Mesh(f'jalon-{lod}')
    for k in range(5): cyl(M, 0, 0, -.3 + k * .62, .32 + k * .62, .05, '#e8b92c' if k % 2 == 0 else '#26241f', 5 if lod < 2 else 3)
    return M


def ruches(lod):
    M = K.Mesh(f'ruches-{lod}')
    for k in range(7):
        x, y = -4.2 + k * 1.4, (k % 2) * .5; c = ('#f0e8d6', '#8fb0c4', '#e6cf86', '#a9c19a')[k % 4]; bx(M, x - .28, x + .28, y - .28, y + .28, .18, .85, c); bx(M, x - .33, x + .33, y - .33, y + .33, .85, .93, '#b9bcbc'); [bx(M, x + s * .22 - .04, x + s * .22 + .04, y - .25, y + .25, -.2, .18, WOOD_D) for s in (-1, 1)]
    return M


def mas(lod):
    M = K.Mesh(f'mas-{lod}'); w, t = '#d9bd8f', '#b3694a'
    bx(M, -9, 5, -5, 5, -3, 6.4, w, skip=('b',)); gable(M, -9, 5, -5, 5, 6.4, 1.9, .45, t, w, along='x'); bx(M, 5, 12, -4, 4, -3, 4, '#cfae7d', skip=('b',)); gable(M, 5, 12, -4, 4, 4, 1.4, .4, '#a96247', w, along='x'); bx(M, -14, -9, -3, 4, -3, 3.2, '#cfae7d', skip=('b',)); gable(M, -14, -9, -3, 4, 3.2, 1.2, .35, t, w, along='x')
    for x in (-7, -3.4, 2.6): window(M, x, 5, 3.9, .95, 1.4, lod, '#7d9aa6', '#efe6d2'); window(M, x, 5, .9, 1, 1.6, lod, '#7d9aa6', '#efe6d2')
    bx(M, -.9, .3, 5, 5.07, 0, 2.2, '#7d9aa6'); arch(M, 8.5, 4, 0, 2.8, 3.1, WOOD_D, lod, .06, '#e6d2ac')
    for x in (-8, -4, 0, 4): bar(M, (x, 8.4, 0), (x, 8.4, 2.5), .07, IRON, 4); bar(M, (x, 5, 2.9), (x, 8.6, 2.5), .05, IRON, 4)
    bx(M, -8.4, 4.4, 5.2, 8.7, 2.55, 2.75, '#6f8a48'); bx(M, -6, -5.2, -.5, .5, 7.5, 9.4, w); return M


# ------------------------------------------------------------------ the North
OV = 55.0                                                          # the oval's half straight (tools/catalog: the ridden line runs at r 43-49.5 m)


def oval(r, n):
    """Points and outward normals round the oval, anticlockwise from the home straight's start."""
    out = [(-OV + 2 * OV * k / n, -r, 0, -1) for k in range(n)]
    out += [(OV + r * math.sin(a), -r * math.cos(a), math.sin(a), -math.cos(a)) for a in (math.pi * k / n for k in range(n))]
    out += [(OV - 2 * OV * k / n, r, 0, 1) for k in range(n)]
    return out + [(-OV - r * math.sin(a), r * math.cos(a), -math.sin(a), math.cos(a)) for a in (math.pi * k / n for k in range(n))]


def velodrome(lod):
    M = K.Mesh(f'velodrome-{lod}'); n = (22, 12, 6)[lod]
    open_ = lambda x, y: x < -47 and y < -22                       # (the riders' gate: in from the avenue at the home straight's start)
    lanes = ((52.8, .16), (54.2, .35), (55.8, 1.15), (57.4, 2.1), (58.8, 3.1))
    S = [[(x, y, z) for x, y, *_ in oval(r, n)] for r, z in lanes]; N = len(S[0])
    flat = [[(x, y, z) for x, y, *_ in oval(r, n)] for r, z in ((37.5, -.3), (38, .2), (45.5, .2), (53.2, .2))]     # the concrete floor, just over the road's own ribbon
    for k in range(N):
        j = (k + 1) % N
        for i in range(3): M.quad(flat[i][k], flat[i + 1][k], flat[i + 1][j], flat[i][j], ('#8fa3b4', '#b1ab9f', '#aaa498')[i])
    for k in range(N):
        j = (k + 1) % N; a = S[2][k]; b = S[2][j]
        if open_(a[0], a[1]) or open_(b[0], b[1]): continue
        for i in range(len(S) - 1): M.quad(S[i + 1][k], S[i + 1][j], S[i][j], S[i][k], (CONC, '#bbb6aa', CONC, '#aca79b')[i]) if 0 else M.quad(S[i][k], S[i + 1][k], S[i + 1][j], S[i][j], (CONC, '#bbb6aa', CONC, '#aca79b')[i])
        p, q = S[-1][k], S[-1][j]; out = lambda v: (v[0] * 1.004, v[1] * 1.006)
        M.quad((*out(p), 3.1), (*out(p), -3), (*out(q), -3), (*out(q), 3.1), CONC_D); M.quad(p, (*out(p), 3.1), (*out(q), 3.1), q, WHITE)
        for z in ((3.6, 4.1) if lod < 2 else (4.0,)): bar(M, (p[0], p[1], z), (q[0], q[1], z), .035, '#dfe3e4', 3)
        if lod < 2: bar(M, (p[0], p[1], 3.1), (p[0], p[1], 4.1), .04, '#dfe3e4', 3)
        if lod < 2:                                               # the measuring lines: black, red, blue
            for r, z, c in ((53.3, -.02, '#2a2a2c'), (54.5, .52, '#b8352c'), (56.6, 1.64, '#2f5f9a')):
                o = oval(r, n); o2 = oval(r + .16, n); u, v, s, t = o[k], o2[k], o2[j], o[j]; M.quad((u[0], u[1], z), (v[0], v[1], z + .09), (s[0], s[1], z + .09), (t[0], t[1], z), c)
    for k in range(12):                                           # the mown infield, in stripes
        x0, x1 = -92.6 + k * 185.2 / 12, -92.6 + (k + 1) * 185.2 / 12; e = lambda x: 37.6 if abs(x) < OV else math.sqrt(max(0, 37.6 ** 2 - (abs(x) - OV) ** 2)); M.quad((x0, -e(x0), .02), (x1, -e(x1), .02), (x1, e(x1), .02), (x0, e(x0), .02), ('#66833f', '#6f8d46')[k % 2])
    # the infield: a low rail, the flagpoles, the scoreboard
    for k in range(8): x = -35 + k * 10; cyl(M, x, 0, -.5, 9, .06, '#d8dcde', 5); bx(M, x + .06, x + 1.9, -.02, .02, 7.6, 8.9, ('#2d4f94', WHITE, '#c8342c', '#e8b92c')[k % 4])
    bx(M, 55, 63, -12, -11.4, 3, 8, '#23272b'); bx(M, 55.4, 62.6, -11.4, -11.36, 3.4, 7.6, '#39424a'); [bx(M, x, x + .3, -11.8, -11.5, -1, 3, IRON) for x in (56, 61.7)]
    return M


def tribune(lod):
    M = K.Mesh(f'tribune-{lod}'); W = 41.0
    for k in range(9): bx(M, -W, W, -1.1 - k * 1.1, -k * 1.1, -2, 1.6 + k * .62, CONC if k % 2 else '#b4b0a4', skip=('b',))
    R = random.Random(9)
    if lod < 1:
        for k in range(8):
            for j in range(40): x = -39.5 + j * 2.02; bx(M, x - .8, x + .8, -.75 - k * 1.1, -.4 - k * 1.1, 1.6 + k * .62, 2.0 + k * .62, '#2d4f94' if (j // 8) % 2 else '#d8dcde')
    bx(M, -W, W, -11, -9.9, -2, 11, '#d8d3c6', skip=('b',)); M.quad((-W - 1, 1.5, 11.4), (W + 1, 1.5, 11.4), (W + 1, -11.5, 10.6), (-W - 1, -11.5, 10.6), '#e6e4dc'); M.quad((-W - 1, -11.5, 10.3), (W + 1, -11.5, 10.3), (W + 1, 1.5, 11.1), (-W - 1, 1.5, 11.1), '#b9b5aa'); bx(M, -W - 1, W + 1, 1.4, 1.6, 10.9, 11.7, '#2d4f94')
    for k in range(7): x = -W + 1 + k * (2 * W - 2) / 6; bar(M, (x, -5.5, 4.5), (x, -5.5, 11), .14, '#c9ccd0', 5)
    for x in (-W, W): bx(M, x - .12, x + .12, -11, 0, -2, 5, '#c9c4b7')
    return M


def cense(lod):
    M = K.Mesh(f'cense-{lod}')                                     # the square farm: four brick ranges round a yard, the gate with its arch
    def wing(x0, x1, y0, y1, h, r, al, col=BRICK): bx(M, x0, x1, y0, y1, -2, h, col, skip=('b',)); bx(M, x0 - .04, x1 + .04, y0 - .04, y1 + .04, -2, .9, '#8d8a84', skip=('b',)); gable(M, x0, x1, y0, y1, h, r, .35, TILE, col, along=al)
    wing(-20, -11, -18, 18, 5.2, 4.2, 'y'); wing(11, 20, -18, 18, 4.4, 3.8, 'y'); wing(-11, 11, -18, -9, 6, 4.4, 'x'); wing(-11, -3, 10, 18, 5.4, 3.6, 'x'); wing(3, 11, 10, 18, 5.4, 3.6, 'x')
    bx(M, -3, -2.2, 13, 18, -2, 5.6, BRICK_D); bx(M, 2.2, 3, 13, 18, -2, 5.6, BRICK_D); bx(M, -3, 3, 13, 18, 4.6, 7, BRICK); gable(M, -3, 3, 13, 18, 7, 2.2, .3, TILE, BRICK); bx(M, -2.3, 2.3, 17.9, 18.06, 4.3, 4.7, WHITE)
    for x in (-9, -5.4, 5.4, 9): window(M, x, 18, 1.2, 1.1, 1.7, lod, '#3f6a52'); 
    for x in (-15.5, 15.5): window(M, x, 18, 1.3, 1.1, 1.6, lod, '#3f6a52'); 
    for s in (-1, 1):
        for k in range(5): y = -14 + k * 7; bx(M, s * 20, s * 20.06, y - .6, y + .6, 2.4, 3.3, DARK)
        bx(M, s * 20, s * 20.07, 4, 8, 0, 3.8, '#3f6a52')
    return M


def eglise(lod):
    M = K.Mesh(f'eglise-{lod}'); W, D, H = 13.0, 30.0, 10.5
    bx(M, -W / 2, W / 2, -D / 2, D / 2 - 6, -3, H, BRICK, skip=('b',)); gable(M, -W / 2, W / 2, -D / 2, D / 2 - 6, H, 7.5, .4, SLATE, BRICK)
    s, th, y = 3.3, 22.0, D / 2 - 3.3
    bx(M, -s, s, y - s, y + s, -3, th, BRICK, skip=('b',)); Y = y + s
    for z in (7.4, 14, th - .6): bx(M, -s - .18, s + .18, y - s - .18, y + s + .18, z, z + .5, LIME)
    for a in (-1, 1):
        bx(M, a * (s - .5), a * (s + .3), Y - .5, Y + .5, -3, 14, LIME_D)
        for k in range(4): bx(M, a * W / 2, a * (W / 2 + .05), -11 + k * 5.4, -9.4 + k * 5.4, 3, 8, GLASS); bx(M, a * W / 2, a * (W / 2 + .8), -13.6 + k * 5.4, -12.8 + k * 5.4, -3, 8.4, BRICK_D)
    arch(M, 0, Y, 0, 2.4, 4.6, WOOD_D, lod, .08, LIME); arch(M, 0, Y, 8.6, 1.5, 3.8, GLASS, lod, .08, LIME); arch(M, 0, Y, 15.6, 1.8, 4.8, DARK, lod, .08, LIME)
    for a in (-1, 1): bx(M, a * s, a * (s + .05), y - .9, y + .9, 15.6, 20, DARK)
    P = [(s + .3, y + s + .3), (-s - .3, y + s + .3), (-s - .3, y - s - .3), (s + .3, y - s - .3)]; q = [(1.7, y + 1.7), (-1.7, y + 1.7), (-1.7, y - 1.7), (1.7, y - 1.7)]
    for k in range(4): j = (k + 1) % 4; M.quad((*P[k], th), (*P[j], th), (*q[j], th + 4), (*q[k], th + 4), SLATE); M.face([(*q[k], th + 4), (*q[j], th + 4), (0, y, th + 17)], SLATE)
    cyl(M, 0, y, th + 17, th + 19.4, .06, IRON, 4); bx(M, -.5, .5, y - .04, y + .04, th + 18.3, th + 18.4, IRON); return M


def moulinnord(lod):
    M = K.Mesh(f'moulinnord-{lod}')                                # the post mill: a boarded body on its trestle, the tail ladder
    for a in range(4): x, y = math.cos(a * math.pi / 2 + .78) * 3.4, math.sin(a * math.pi / 2 + .78) * 3.4; bx(M, x - .5, x + .5, y - .5, y + .5, -1, .8, BRICK); bar(M, (x, y, .8), (0, 0, 4.2), .2, WOOD_D, 5)
    cyl(M, 0, 0, .6, 5, .38, WOOD_D, 8); bx(M, -1.9, 1.9, -2.7, 2.7, 4.6, 11, '#8d7355'); gable(M, -1.9, 1.9, -2.7, 2.7, 11, 2.6, .25, '#5c4a38', '#8d7355')
    if lod < 2:
        for k in range(10): x = -1.75 + k * .39; bx(M, x - .015, x + .015, 2.7, 2.73, 4.6, 11, WOOD_D); bx(M, x - .015, x + .015, -2.73, -2.7, 4.6, 11, WOOD_D)
        for k in range(13): y = -2.7 - k * .33; bx(M, -.5, .5, y - .12, y, 4.4 - k * .34, 4.46 - k * .34, WOOD)
    for x in (-.55, .55): bar(M, (x, -2.7, 4.6), (x, -7, 0), .07, WOOD_D, 4)
    sails(M, 0, 3.3, 10.6, 10.5, '#d9cbb0', lod, .5, None); return M


def estaminet(lod):
    M = K.Mesh(f'estaminet-{lod}'); W, D = 17.0, 9.0
    bx(M, -W / 2, W / 2, -D / 2, D / 2, -2, 5.8, BRICK, skip=('b',)); bx(M, -W / 2 - .04, W / 2 + .04, -D / 2 - .04, D / 2 + .04, -2, .7, '#6f6c68', skip=('b',)); gable(M, -W / 2, W / 2, -D / 2, D / 2, 5.8, 4, .35, TILE, BRICK, along='x')
    bx(M, W / 2, W / 2 + 7, -3.5, 4.2, -2, 3.2, WHITE, skip=('b',)); gable(M, W / 2, W / 2 + 7, -3.5, 4.2, 3.2, 2.2, .3, TILE, WHITE, along='x')
    for k in range(5): x = -6.6 + k * 3.3; window(M, x, D / 2, 3.7, .95, 1.4, lod, '#3f6a52'); (window(M, x, D / 2, .9, 1.25, 1.7, lod, '#3f6a52') if k != 2 else bx(M, x - .6, x + .6, D / 2, D / 2 + .07, 0, 2.3, '#3f6a52'))
    bx(M, -4.2, 4.2, D / 2, D / 2 + .1, 2.85, 3.4, '#f0e6d0'); bx(M, -3.4, 3.4, D / 2 + .1, D / 2 + .13, 3.0, 3.25, '#7a2f28'); window(M, 12, 4.2, .9, 1.3, 1.5, lod)
    for x in (-6, 6): bx(M, x - .45, x + .45, -.4, .4, 8.4, 11, BRICK_D)
    if lod < 2:
        for k in (-2, -1, 1, 2): x = k * 2.5; bx(M, x - .8, x + .8, D / 2 + 2, D / 2 + 2.7, .72, .78, WOOD); [bx(M, x - .8, x + .8, D / 2 + y, D / 2 + y + .28, .42, .46, WOOD_D) for y in (1.55, 2.9)]; [bx(M, x + a - .04, x + a + .04, D / 2 + 1.6, D / 2 + 3.1, 0, .42, WOOD_D) for a in (-.6, .6)]
    return M


def paveor(lod):
    M = K.Mesh(f'paveor-{lod}'); R = random.Random(12)
    bx(M, -1.5, 1.5, -1.5, 1.5, -1, .4, STONE_D, skip=('b',)); bx(M, -1.1, 1.1, -1.1, 1.1, .4, 1.5, '#3f4145'); h = 1.05
    P = [[(x * h * R.uniform(.9, 1.03), y * h * R.uniform(.9, 1.03), 2.6 + z * h * R.uniform(.92, 1.03)) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for z in (-1, 0, 1)]; T = [(x * .82, y * .82, 3.82) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; P.append(T)
    for a, b in zip(P, P[1:]):
        for k in range(4): M.quad(a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k], R.choice(('#8f8d88', '#a09d96', '#85837f')))
    M.face(T, '#a9a69f')
    if lod < 2: bx(M, -.7, .7, 1.1, 1.13, .75, 1.2, GILT)
    return M


def champ(name, lod, h, top, side, rows, fleck=None, seed=1):
    """24 x 24 m of a crop standing in its field: a low slab with a worked top, its tramlines, flecks of flower."""
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed); n = (rows, rows // 2, 4)[lod]; w = 24 / n
    for k in range(n):
        x0, x1 = -12 + k * w, -12 + (k + 1) * w; gap = .12 * w; c = R.choice(top); m = 1 if lod else 3
        for j in range(m):
            y0, y1 = -12 + j * 24 / m, -12 + (j + 1) * 24 / m; hh = h * R.uniform(.88, 1.08); xm = (x0 + x1) / 2
            M.quad((x0 + gap, y0, hh * .86), (xm, y0, hh), (xm, y1, hh), (x0 + gap, y1, hh * .86), c); M.quad((xm, y0, hh), (x1 - gap, y0, hh * .86), (x1 - gap, y1, hh * .86), (xm, y1, hh), R.choice(top))
        M.quad((x0, -12, -.1), (x0 + gap, -12, h * .86), (x0 + gap, 12, h * .86), (x0, 12, -.1), side); M.quad((x1 - gap, -12, h * .86), (x1, -12, -.1), (x1, 12, -.1), (x1 - gap, 12, h * .86), side)
    for y, f in ((-12, 1), (12, -1)): q = [(-12.8, y * 1.07, -1.6), (12.8, y * 1.07, -1.6), (12, y, h * .86), (-12, y, h * .86)]; M.face(q if f > 0 else q[::-1], side)
    for x, f in ((-12, -1), (12, 1)): q = [(x * 1.07, -12.8, -1.6), (x * 1.07, 12.8, -1.6), (x, 12, h * .86), (x, -12, h * .86)]; M.face(q if f > 0 else q[::-1], side)
    if fleck and lod == 0:
        for _ in range(420): x, y, r = R.uniform(-11.8, 11.8), R.uniform(-11.8, 11.8), R.uniform(.12, .28); M.face([(x - r, y, h * .9), (x + r, y + .1, h * .95), (x, y + r * .4, h + R.uniform(.08, .3))], R.choice(fleck)); M.face([(x + r, y + .1, h * .95), (x - r, y, h * .9), (x, y - r * .4, h + R.uniform(.08, .3))], R.choice(fleck))
    return M


def champcolza(lod): return champ('champcolza', lod, 1.05, ('#ead22f', '#e2c826', '#efda45', '#d9c436'), '#8ba040', 20, ('#f4e35a', '#e8ce28', '#a9b848'), 21)
def champble(lod): return champ('champble', lod, .38, ('#6f9a42', '#7ba64a', '#66903c'), '#5a7f36', 24, ('#86b054', '#64903c'), 22)
def champlabour(lod): return champ('champlabour', lod, .2, ('#8a6f55', '#7d634b', '#957a5e'), '#6b543f', 28, None, 23)


def betteraves(lod):
    M = K.Mesh(f'betteraves-{lod}'); R = random.Random(13); n = (90, 34, 10)[lod]
    for k in range(n):
        x = R.uniform(-9, 9); h = 2.3 * (1 - (abs(x) / 9.6) ** 4); y = R.uniform(-1, 1); z = h * (1 - abs(y)) ** .8; s = (.62, .95, 1.8)[lod] * R.uniform(.8, 1.2)
        cyl(M, x, y * 3.1, max(-.4, z - s), z + s * .25, s, R.choice(('#b39b80', '#a68d72', '#bda78c', '#97806a')), 5, s * .55)
    gable(M, -8.6, 8.6, -2.7, 2.7, -.2, 2.0, 0, '#9a846b', '#9a846b', along='x'); return M


def ballots(lod):
    M = K.Mesh(f'ballots-{lod}'); c = ('#cfb06a', '#d9bc78', '#c2a35e')
    for r, m in ((0, 5), (1, 4)):
        for k in range(m):
            x = -3.2 + r * .8 + k * 1.6; n = seg(lod, 12, 8, 6); z = .75 + r * 1.35
            P = [(x + math.cos(t / n * math.tau) * .78, z + math.sin(t / n * math.tau) * .78) for t in range(n)]
            for t in range(n): a, b = P[t], P[(t + 1) % n]; M.quad((a[0], .65, a[1]), (b[0], .65, b[1]), (b[0], -.65, b[1]), (a[0], -.65, a[1]), c[t % 2])
            M.face([(a, .65, b) for a, b in P][::-1], c[2]); M.face([(a, -.65, b) for a, b in P], c[2])
    return M


def tracteur(lod):
    M = K.Mesh(f'tracteur-{lod}'); b = '#2f6fae'; n = seg(lod, 12, 9, 6)
    for x, r, w in ((-.75, .78, .2), (.75, .78, .2)): tyre(M, x, -.9, r, r, w, n); 
    for x in (-.62, .62): tyre(M, x, 1.25, .45, .45, .14, n)
    bx(M, -.34, .34, -.2, 1.75, .75, 1.45, b); bx(M, -.3, .3, 1.75, 1.8, .85, 1.35, WHITE); bx(M, -.55, .55, -1.3, -.2, .7, 1.05, b); bx(M, -.28, .28, -1.05, -.6, 1.05, 1.5, DARK); bar(M, (.2, .9, 1.45), (.2, .9, 2.2), .04, DARK, 5); bar(M, (0, -.2, 1.4), (0, -.45, 1.7), .03, DARK, 4)
    for x in (-.72, .72): bar(M, (x * .7, -1.4, 1), (x * .7, -1.4, 2.5), .04, b, 4)
    bx(M, -.7, .7, -1.6, .2, 2.5, 2.57, WHITE); return M


def tyre(M, x, y, z, r, w, n):
    P = [(y + math.cos(t / n * math.tau) * r, z + math.sin(t / n * math.tau) * r) for t in range(n)]
    for t in range(n): a, b = P[t], P[(t + 1) % n]; M.quad((x + w, a[0], a[1]), (x - w, a[0], a[1]), (x - w, b[0], b[1]), (x + w, b[0], b[1]), DARK)
    M.face([(x + w, a, b) for a, b in P], '#3a3836'); M.face([(x - w, a, b) for a, b in P][::-1], '#3a3836')
    for s in (-1, 1): q = [(x + s * (w + .01), y + (a - y) * .5, z + (b - z) * .5) for a, b in P]; M.face(q if s > 0 else q[::-1], '#c9c6bd')


def calvaire(lod):
    M = K.Mesh(f'calvaire-{lod}'); bx(M, -1, 1, -1, 1, -1, .5, STONE_D, skip=('b',)); bx(M, -.6, .6, -.6, .6, .5, 1.4, STONE); bx(M, -.1, .1, -.1, .1, 1.4, 5, '#e6e2d6'); bx(M, -.95, .95, -.09, .09, 3.75, 3.95, '#e6e2d6')
    for x in (-1.7, 1.7): cyl(M, x, 0, -.5, 1.1, .6, '#3f5a35', 6, .45); cyl(M, x, 0, 1.1, 1.7, .45, '#4a6a3f', 6, .1)
    return M


def voiture(lod, col='#a9c4cc'):
    M = K.Mesh(f'voiture-{lod}'); w = .72; n = seg(lod, 12, 8, 6)
    side = [(-1.75, .38), (-1.82, .7), (-1.6, .95), (-1.1, 1.05), (-.72, 1.42), (-.1, 1.5), (.45, 1.42), (.85, 1.02), (1.5, .9), (1.8, .66), (1.78, .38)]
    for s in (-1, 1): q = [(s * w, y, z) for y, z in side]; M.face(q if s < 0 else q[::-1], col)
    for k, ((a, b), (c, d)) in enumerate(zip(side, side[1:])): M.quad((w, a, b), (w, c, d), (-w, c, d), (-w, a, b), GLASS if k in (3, 6) else '#d8d2c4' if k in (4, 5) else col)
    for s in (-1, 1):
        q = [(s * (w + .012), y, z) for y, z in ((-.95, 1.05), (-.62, 1.36), (-.14, 1.42), (-.14, 1.03))]; M.face(q if s < 0 else q[::-1], GLASS); q = [(s * (w + .012), y, z) for y, z in ((-.06, 1.03), (-.06, 1.42), (.4, 1.35), (.7, 1.02))]; M.face(q if s < 0 else q[::-1], GLASS)
        for y in (-1.15, 1.2): tyre(M, s * (w - .06), y, .3, .3, .09, n); (bx(M, s * (w - .02), s * (w + .1), y - .42, y + .42, .52, .74, col) if lod < 2 else None)
        cyl(M, s * .5, 1.74, .72, .88, .1, '#f4efd8', 6)
    bx(M, -w, w, 1.78, 1.9, .36, .48, '#d5d8da'); bx(M, -w, w, -1.92, -1.8, .36, .48, '#d5d8da'); return M


def fourgon(lod):
    M = K.Mesh(f'fourgon-{lod}'); c, c2 = '#b9bfb9', '#a4aba5'; n = seg(lod, 12, 8, 6); w, H = .95, 2.15
    bx(M, -w, w, -2.0, 1.35, .4, H, c); 
    for k in range(14 if lod < 2 else 0):
        y = -1.95 + k * .235
        for s in (-1, 1): bx(M, s * w, s * (w + .025), y, y + .1, .5, H - .08, c2)
    P = [(1.35, H), (1.62, 1.95), (1.85, 1.2), (2.1, 1.05), (2.15, .4)]
    for k, ((a, b), (d, e)) in enumerate(zip(P, P[1:])): M.quad((w, a, b), (w, d, e), (-w, d, e), (-w, a, b), GLASS if k == 1 else c)
    for s in (-1, 1): q = [(s * w, 1.35, .4), (s * w, 1.35, H), *[(s * w, a, b) for a, b in P[1:]]]; M.face(q if s < 0 else q[::-1], c); bx(M, s * w, s * (w + .03), .75, 1.35, 1.2, 1.8, GLASS); [tyre(M, s * (w - .08), y, .34, .34, .1, n) for y in (-1.35, 1.4)]; cyl(M, s * .62, 2.1, .8, 1.0, .12, '#f4efd8', 6)
    bx(M, -w, w, 2.1, 2.2, .38, .5, '#8d9294'); return M


PARKED = [voiture, fourgon]
KITS = {
    'paris': [arc, eiffel, sacrecoeur, pyramide, carrousel, louvre, pavillon, guichet, grandpalais, obelisque, fontaine, moulin, moulinrouge, metro, colonne, kiosque, reverbere, wallace, terrasse, balustrade],
    'ventoux': [observatoire, reynard, borie, lavande, stele, jalon, ruches, mas, terrasse],
    'nord': [velodrome, tribune, cense, eglise, moulinnord, estaminet, paveor, betteraves, ballots, tracteur, calvaire, champcolza, champble, champlabour],
}
FNS = [f for v in KITS.values() for f in v] + PARKED


def main():
    for kit, fns in KITS.items():
        assets = {f'fr_{f.__name__}': tuple([f(l).obj()] for l in range(3)) for f in fns + PARKED}
        K.export_lods(f'models/france/{kit}.json', assets, scale=50, note=f'The France row ({kit}) — tools/blender/france/france.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()
