"""The Spain row's Blender kits (models/espana/vasco.json, calobra.json, angliru.json, madrid.json: a route loads only its own).
[spain, 16 Dec 2026]

Built on the France kit's helpers (tools/blender/france/france.py, italia.py; kitlib: Z up, metres, real scale, vertex colours,
three explicit LODs) and placed by tools/spain_scenes.py ("kits", "place"). Origin: the foot's centre on the ground; front faces +Y.

  Basque coast  es_caserio (a farmhouse: white walls, red timber, a broad low gable), es_iglesia (a stone church, its Baroque bell
                tower), es_guadalupe (the white sanctuary on the climb), es_torreon (a ruined hill fort's tower), es_almiar (a haycock
                round its pole), es_pescador (a fishermen's house, painted balconies), es_fronton (a pelota wall), es_traineras
                (rowing boats on a rack), es_pintxos (a bar's terrace), es_barandilla (6 m of the bay's white railing),
                es_farola (its lamp post), es_kursaal (the two glass cubes by the river), es_ovejas, es_pottokas
  Sa Calobra    es_lapiaz, es_aguja (fluted limestone), es_llaut (a Mallorcan boat), es_chiringuito, es_torre (a coastal watchtower),
                es_cabras, es_bar (the pass's stone bar), es_autocar (a coach), es_nus (the knot's bridge: its parapets and arch)
  The Angliru   es_horreo (a granary on stone legs), es_cabana (a shepherd's stone hut), es_caseria, es_sidreria, es_fuente,
                es_vacas, es_capilla
  Madrid        es_cibeles, es_neptuno (the two fountains), es_palacio (the white palace on the square), es_puerta (the triumphal
                gate), es_metropolis (the domed corner), es_telefonica (the stepped tower), es_capitol (the rounded prow on Callao),
                es_prado (the museum's long front), es_atocha (the iron and glass station), es_colon (the column), es_bandera,
                es_biblioteca, es_banco, es_quiosco, es_farolam, es_metro, es_terraza, es_taxi, es_taxis
  Parked        es_coche, es_furgo (both invented)

    python3 tools/blender/espana/espana.py        (a Python with the Blender module: pip install bpy)
"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'france'))
from france import K, arch, bar, bx, cyl, gable, hip, wheel, window, dome, oblong, spandrel, vault, seg, tyre, DARK, GLASS, IRON, BRONZE, WHITE
from italia import umbrella, chair

LIMEW, LIMEW_D, SAND, SAND_D, TEJA, TEJA_D = '#f1ece0', '#d8d0bf', '#c8b48e', '#ad9872', '#a95f45', '#93503a'
PALE, PALE_D, PALE_S = '#e9e3d5', '#d0c8b6', '#b7ae9b'               # Colmenar stone: Madrid's white fronts
GRAN, GRAN_D, ROJO, VERDE = '#a9a7a0', '#8e8c86', '#9c2f2a', '#2f5a43'
KARST, KARST_D, KARST_L = '#c6bca6', '#a89e89', '#d9d0bd'
WOOD, WOOD_D, SLATE, ZINC, GILT, WATER = '#7a5a3c', '#5c422b', '#4c525b', '#8a949c', '#cfa63c', '#a9c8cf'
BRICKM, BRICKM_D = '#a86a50', '#8f573f'


def mirror(M, pts, col, s):
    M.face(pts if s > 0 else pts[::-1], col)


def balcony(M, x, Y, z, w, col=IRON, lod=0, d=.75):
    bx(M, x - w / 2, x + w / 2, Y, Y + d, z - .12, z, PALE_D)
    bx(M, x - w / 2, x + w / 2, Y + d - .05, Y + d, z + .88, z + .95, col)
    for k in range(int(w / .22) if lod == 0 else 3 if lod == 1 else 0):
        u = x - w / 2 + (k + .5) * w / (int(w / .22) if lod == 0 else 3); bx(M, u - .015, u + .015, Y + d - .04, Y + d - .01, z, z + .9, col, skip=('b', 't'))
    for s in (-1, 1): bx(M, x + s * w / 2 - .03, x + s * w / 2 + .03, Y, Y + d, z + .88, z + .95, col)


def front(M, x0, x1, Y, floors, z0, lod, bays, shut=None, w=1.1, h=2.0, fh=3.2, balc=0, frame=WHITE, col=IRON, s=1):
    """A grid of windows on the +Y wall."""
    b = (x1 - x0) / bays
    for f in range(floors):
        for k in range(bays):
            x = x0 + (k + .5) * b; z = z0 + f * fh
            window(M, x, Y, z, w, h, lod, shut, frame)
            if balc and f < balc and lod < 2: balcony(M, x, Y, z, w + .7, col, lod)


def animal(M, x, y, a, s, col, lod, head='#2a2622', horns=False, down=False):
    """A grazing beast: body, neck, head, four legs (s = shoulder height)."""
    c, d = math.cos(a), math.sin(a); P = lambda u, v, z: (x + u * c - v * d, y + u * d + v * c, z)
    z = s * (.42 if down else .72); n = seg(lod, 7, 5, 4)
    bar(M, P(-s * .62, 0, z), P(s * .5, 0, z * 1.02), s * .27, col, n)
    bar(M, P(s * .45, 0, z * 1.05), P(s * .85, 0, z * (1.35 if down else .72)), s * .13, col, n); bar(M, P(s * .8, 0, z * (1.4 if down else .72)), P(s * 1.1, 0, z * (1.25 if down else .42)), s * .1, head, 4)
    if horns and lod < 2:
        for e in (-1, 1): bar(M, P(s * .82, e * s * .06, z * (1.5 if down else .8)), P(s * .74, e * s * .26, z * (1.7 if down else 1.0)), s * .03, '#d8d0bf', 3)
    if not down:
        for u in (-.5, .38):
            for e in (-1, 1): bar(M, P(u * s, e * s * .15, z), P(u * s, e * s * .15, 0), s * .06, head if lod else col, 3)


def herd(name, lod, n, size, cols, spread, seed, head, horns=False, lying=.3):
    M = K.Mesh(f'{name}-{lod}'); R = random.Random(seed)
    for k in range(n):
        a = k / n * math.tau; r = spread * R.uniform(.35, 1)
        animal(M, math.cos(a) * r, math.sin(a) * r * .7, R.uniform(0, math.tau), size * R.uniform(.82, 1.06), R.choice(cols), lod, head, horns, R.random() < lying)
    return M


# ------------------------------------------------------------------ the Basque coast
def caserio(lod):
    """Broad two-storey farmhouse: whitewash over a stone ground floor, oxblood timbers, one low gable over all of it."""
    M = K.Mesh(f'caserio-{lod}'); X, Y, H = 8.5, 8, 6.2; R = '#7c2a26'
    bx(M, -X, X, -Y, Y, -2, 2.9, GRAN, skip=('b',)); bx(M, -X, X, -Y, Y, 2.9, H, LIMEW, skip=('b',)); gable(M, -X, X, -Y, Y, H, 3.4, 1.15, TEJA, LIMEW)
    for x in (-X, X): bx(M, x - .28, x + .28, Y, Y + .06, 0, H, GRAN_D, skip=('b',))
    arch(M, 0, Y, 0, 3.6, 3.0, '#3a2a20', lod, .07, GRAN_D)
    for x in (-5.4, 5.4): window(M, x, Y, 1.0, 1.0, 1.2, lod, R, GRAN_D)
    for x in (-6, -2, 2, 6): window(M, x, Y, 3.7, 1.1, 1.5, lod, R, WHITE)
    if lod < 2:
        for z in (3.0, 5.75): bx(M, -X, X, Y + .01, Y + .1, z, z + .24, R)
        for x in (-7.6, -4, 0, 4, 7.6): bx(M, x - .11, x + .11, Y + .01, Y + .09, 3.0, H + (3.4 * (1 - abs(x) / X)) * .9, R)
        bx(M, -5.2, 5.2, Y + .01, Y + .09, 7.35, 7.55, R); window(M, 0, Y, 7.0 - .1, .9, 1.0, lod, R, WHITE)
        balcony(M, 0, Y + .05, 3.5, 3.4, R, lod)
        for k in range(3): bx(M, -X - 1.4, -X - .2, -4 + k * 1.1, -3.1 + k * 1.1, 0, 1.3, WOOD if k % 2 else WOOD_D)
    bx(M, 3.4, 4.5, -3, -2, H + 1, H + 3.9, LIMEW_D); return M


def iglesia(lod):
    M = K.Mesh(f'iglesia-{lod}'); n = seg(lod, 12, 8, 6)
    bx(M, -8, 8, -30, 4, -3, 13, SAND, skip=('b',)); gable(M, -8, 8, -30, 4, 13, 3.6, .7, TEJA, SAND)
    for y in (-26, -19, -12, -5):
        for s in (-1, 1): bx(M, s * 8, s * 9.6, y - .8, y + .8, -3, 10.5, SAND_D, skip=('b',)); bx(M, s * 8, s * 8.08, y + 2.2, y + 4.4, 5, 10.4, GLASS)
    bx(M, -4.2, 4.2, 4, 11.5, -3, 23, SAND, skip=('b',))
    for z in (8, 15.4, 22.6): bx(M, -4.7, 4.7, 3.6, 12, z, z + .7, SAND_D)
    arch(M, 0, 11.5, 0, 3.2, 5.6, '#4a3526', lod, .1, SAND_D); cyl(M, 0, 11.45, 11, 11.6, 1.3, GLASS, n)
    cyl(M, 0, 7.75, 23.3, 30.5, 3.7, SAND, 8)
    for k in range(8):
        a = k / 8 * math.tau + math.pi / 8; x, y = math.cos(a), math.sin(a); bar(M, (x * 3.5, 7.75 + y * 3.5, 24.6), (x * 3.5, 7.75 + y * 3.5, 28.6), .75, '#3d362c', 4)
    cyl(M, 0, 7.75, 30.5, 31.2, 4.3, SAND_D, 8); dome(M, 0, 7.75, 31.2, [(3.6, 0), (3.4, 1.4), (2.4, 2.8), (1.1, 3.7), (.9, 5), (.9, 6)], SLATE, 8); cyl(M, 0, 7.75, 37.2, 39.4, .9, SLATE, 8, .05); bar(M, (0, 7.75, 39), (0, 7.75, 41.4), .08, IRON, 4); bar(M, (-.6, 7.75, 40.6), (.6, 7.75, 40.6), .07, IRON, 4)
    return M


def guadalupe(lod):
    """The sanctuary half way up: a plain stone chapel, a square belfry, the arcaded porch that looks over the bay."""
    M = K.Mesh(f'guadalupe-{lod}')
    bx(M, -6, 6, -18, 6, -3, 8.4, LIMEW, skip=('b',)); gable(M, -6, 6, -18, 6, 8.4, 3, .6, TEJA, LIMEW)
    for x in (-6, 6): bx(M, x - .45, x + .45, 6, 6.1, -3, 8.4, SAND_D, skip=('b',))
    for y in (-15, -10.5, -6, -1.5):                                                  # buttresses, tall windows, the apse's round light
        for s in (-1, 1): bx(M, s * 6, s * 6.07, y - .55, y + .55, 3.6, 6.8, GLASS); bx(M, s * 6, s * 6.05, y - .8, y + .8, 3.3, 7.1, SAND_D); bx(M, s * 6, s * 6.9, y - 2.6, y - 1.9, -3, 6, SAND_D, skip=('b',))
    bx(M, -6.05, 6.05, -18.08, -17.9, -3, 1.1, SAND_D, skip=('b',)); [bx(M, s * 6.1, s * 5.4, -18.1, -17.8, -3, 8.4, SAND_D, skip=('b',)) for s in (-1, 1)]
    q = [(math.cos(k / 12 * math.tau), -18.12, 6 + math.sin(k / 12 * math.tau)) for k in range(12)]; M.face(q, GLASS); M.face([(a * 1.35, -18.09, 6 + (c - 6) * 1.35) for a, _, c in q], SAND_D)
    bx(M, -7, 7, 6, 10, -3, 3.9, SAND, skip=('b',)); M.quad((-7.4, 10.5, 3.7), (7.4, 10.5, 3.7), (7.4, 6, 5.2), (-7.4, 6, 5.2), TEJA)
    for x in (-4.6, 0, 4.6): arch(M, x, 10, 0, 3.2, 3.3, '#453a2e', lod, .07, SAND_D)
    bx(M, 6, 10.4, 1, 6, -3, 14.5, SAND, skip=('b',)); bx(M, 5.7, 10.7, .7, 6.3, 14.2, 14.8, SAND_D)
    for x in (7.2, 9.2): arch(M, x, 6, 10.2, 1.3, 2.8, '#3d362c', lod, .07, SAND_D)
    hip(M, 6, 10.4, 1, 6, 14.8, 2.2, .3, TEJA); bar(M, (8.2, 3.5, 17), (8.2, 3.5, 18.8), .06, IRON, 4); bar(M, (7.8, 3.5, 18.2), (8.6, 3.5, 18.2), .05, IRON, 4)
    return M


def torreon(lod):
    """A round hill tower of the old wars, its top fallen in."""
    M = K.Mesh(f'torreon-{lod}'); n = seg(lod, 18, 12, 8); R = random.Random(4)
    for c in range(9 if lod < 2 else 3):
        hh = 7.2 / (9 if lod < 2 else 3); cyl(M, 0, 0, c * hh - (1.5 if c == 0 else 0), (c + 1) * hh, 4.6 - c * .06, '#a0957f' if c % 2 else '#93886f', n)
    for k in range(n):
        a = k / n * math.tau; h = max(.1, 1.9 * math.sin(a * 1.0 + .6) + R.uniform(0, .9)); x, y = math.cos(a) * 3.9, math.sin(a) * 3.9; cyl(M, x, y, 7.1, 7.1 + h, .95, '#9a8f78', 5, .7)
    arch(M, 0, 4.45, .2, 1.1, 2.2, '#2f2a22', lod, .12, '#7f755f')
    for a in (.5, 2.2, 3.8, 5.3): x, y = math.cos(a) * 4.4, math.sin(a) * 4.4; bar(M, (x, y, 4), (x * 1.03, y * 1.03, 5.1), .16, '#2f2a22', 4)
    for k in range(16 if lod < 2 else 5): a = R.uniform(0, math.tau); r = R.uniform(5, 7.4); s = R.uniform(.25, .65); cyl(M, math.cos(a) * r, math.sin(a) * r, -.3, s, s, '#8f846d', 5, s * .6)
    return M


def almiar(lod):
    M = K.Mesh(f'almiar-{lod}'); n = seg(lod, 12, 8, 6)
    for x, y, s in ((0, 0, 1), (5.2, 1.2, .86)):
        dome(M, x, y, 0, [(a * s, b * s) for a, b in ((1.6, 0), (1.9, .7), (1.75, 1.6), (1.2, 2.6), (.5, 3.4), (.12, 3.8))], '#b09a58' if s == 1 else '#a58f50', n); bar(M, (x, y, 3), (x, y, 4.7 * s), .06, WOOD_D, 4)
    return M


def pescador(lod, wall='#f3efe4', tim='#2f6fa0'):
    """A fishermen's house: three narrow storeys, each with a timber balcony the width of the front, paint and geraniums."""
    M = K.Mesh(f'pescador-{lod}'); X, Y, H = 4, 5, 9.2
    bx(M, -X, X, -Y, Y, -1.5, H, wall, skip=('b',)); gable(M, -X, X, -Y, Y, H, 1.7, .9, TEJA, wall); bx(M, -X, X, Y, Y + .05, -1.5, 2.7, SAND, skip=('b',))
    arch(M, -1.9, Y, 0, 1.4, 2.4, tim, lod, .1, SAND_D); window(M, 1.5, Y + .03, .9, 2.0, 1.4, lod, None, tim)
    for z in (3.2, 6.2):
        for x in (-2.4, 0, 2.4): window(M, x, Y, z, 1.0, 2.1, lod, tim, tim)
        bx(M, -X + .1, X - .1, Y, Y + 1.0, z - .2, z - .05, tim); bx(M, -X + .1, X - .1, Y + .94, Y + 1.0, z + .85, z + .95, tim)
        for k in range(22 if lod == 0 else 9 if lod == 1 else 0): u = -X + .2 + k * (2 * X - .4) / (21 if lod == 0 else 8); bx(M, u - .035, u + .035, Y + .95, Y + .99, z - .05, z + .86, tim, skip=('b', 't'))
        if lod < 2:
            R = random.Random(int(z))
            for k in range(7): x = -3.3 + k * 1.1; bx(M, x - .35, x + .35, Y + 1.0, Y + 1.2, z + .55, z + .75, '#8a4a34'); cyl(M, x, Y + 1.12, z + .72, z + 1.1, .34, R.choice(('#c8323a', '#d8485a', '#4f7a3a', '#c8323a')), 6, .2)
    return M


def pescadorb(lod): M = pescador(lod, '#f3efe4', '#2f6a44'); M.name = f'pescadorb-{lod}'; return M
def pescadorc(lod): M = pescador(lod, '#efe6cf', '#8c2c28'); M.name = f'pescadorc-{lod}'; return M


def fronton(lod):
    M = K.Mesh(f'fronton-{lod}'); g = '#4f7058'
    bx(M, -5.2, 5.2, -14, -13.4, -.5, 9, SAND, skip=('b',)); bx(M, -5, 5, -13.4, -13.34, 0, 8.6, g); bx(M, -5, 5, -13.34, -13.3, .95, 1.07, '#d8402e'); bx(M, -5.9, -5.2, -14, 12, -.5, 7, SAND, skip=('b',)); bx(M, -5.2, -5.14, -13.4, 11.8, 0, 6.7, g)
    bx(M, -5.2, 5.2, -13.4, 12, -.1, .05, '#a8a294'); M.face([(-3.2, -13.7, 9), (3.2, -13.7, 9), (0, -13.7, 10.6)][::-1], SAND); M.face([(-3.2, -13.4, 9), (3.2, -13.4, 9), (0, -13.4, 10.6)][::-1], SAND)
    for k in range(5 if lod < 2 else 0): y = -8 + k * 4; bx(M, -5.14, -5.1, y, y + .08, 0, 6.6, WHITE)
    for k in range(3): bx(M, 6 + k * .8, 6.8 + k * .8, -10, 10, -.3, .4 + k * .4, SAND_D, skip=('b',))
    return M


def hull(M, x, y, z, L, w, h, col, inn, n=9, flat=.55):
    """An open boat along y."""
    P = []
    for k in range(n):
        t = k / (n - 1) * 2 - 1; b = max(.03, (1 - abs(t) ** 2.4)) * w / 2; s = h * (.35 * t * t)
        P.append((y + t * L / 2, b, z + h + s, b * flat, z + s * .9))
    for (a, b, c, d, e), (a2, b2, c2, d2, e2) in zip(P, P[1:]):
        for s in (-1, 1):
            q = [(x + s * b, a, c), (x + s * d, a, e), (x + s * d2, a2, e2), (x + s * b2, a2, c2)]; mirror(M, q, col, -s); mirror(M, q, inn, s)
        M.quad((x - d, a, e), (x - d2, a2, e2), (x + d2, a2, e2), (x + d, a, e), col); M.quad((x + d, a, e + .06), (x + d2, a2, e2 + .06), (x - d2, a2, e2 + .06), (x - d, a, e + .06), inn)


def traineras(lod):
    M = K.Mesh(f'traineras-{lod}')
    for k, c in enumerate(('#c8305a', '#2f5fa0', '#e2b92c')):
        y = k * 2.0 - 2.0
        for x in (-3.4, 3.4): bar(M, (x, y - .7, 0), (x, y, .75), .05, WOOD_D, 4); bar(M, (x, y + .7, 0), (x, y, .75), .05, WOOD_D, 4)
    S = K.Mesh('t'); 
    for k, c in enumerate(('#c8305a', '#2f5fa0', '#e2b92c')): hull(M, k * 2.2 - 2.2, 0, .7, 11.6 if lod < 3 else 11, 1.5, .55, c, '#d9c49a', 13 if lod == 0 else 7 if lod == 1 else 5)
    return M


def pintxos(lod):
    M = K.Mesh(f'pintxos-{lod}'); g = '#2f5a43'
    for x in (-3, 3):
        umbrella(M, x, 0, 2.7, 1.7, g, lod)
    for x, y in ((-3.6, .7), (-2.2, -.6), (2.3, .6), (3.7, -.5), (0, 0)):
        cyl(M, x, y, 0, .95, .28, '#7a4f30', seg(lod, 9, 6, 5)); cyl(M, x, y, .95, 1.0, .36, '#5c3a22', seg(lod, 9, 6, 5))
        if lod < 2: cyl(M, x + .1, y, 1.0, 1.16, .05, '#4f7a3a', 5, .03); cyl(M, x - .14, y + .05, 1.0, 1.1, .05, '#e6d9a8', 5); cyl(M, x, y - .16, 1.0, 1.04, .12, WHITE, 6)
    return M


def barandilla(lod):
    """Six metres of the bay's white iron railing on its stone kerb."""
    M = K.Mesh(f'barandilla-{lod}'); bx(M, -3, 3, -.2, .2, -.8, .16, SAND, skip=('b',)); bx(M, -3, 3, -.05, .05, 1.0, 1.1, WHITE); bx(M, -3, 3, -.03, .03, .24, .3, WHITE)
    for x in (-3, -1, 1): bx(M, x, x + .12, -.07, .07, .16, 1.16, WHITE); cyl(M, x + .06, 0, 1.16, 1.32, .09, WHITE, 6, .04)
    if lod == 2: return M
    for k in range(3):
        x = -1.94 + k * 2
        for a, b in (((-.9, .3), (0, .95)), ((0, .95), (.9, .3)), ((-.9, .98), (0, .34)), ((0, .34), (.9, .98))): bar(M, (x + a[0], 0, a[1]), (x + b[0], 0, b[1]), .022, WHITE, 4)
        if lod == 0: wheel(M, x, 0, .65, .24, WHITE, 12, .025, 'y'); wheel(M, x, 0, .65, .1, WHITE, 8, .02, 'y')
    return M


def farola(lod):
    M = K.Mesh(f'farola-{lod}'); n = seg(lod, 8, 6, 4)
    bx(M, -.32, .32, -.32, .32, -.2, .7, SAND); cyl(M, 0, 0, .7, 4.6, .11, WHITE, n, .07); bar(M, (-.75, 0, 4.2), (.75, 0, 4.2), .04, WHITE, 4)
    for x, z in ((-.75, 4.2), (.75, 4.2), (0, 4.6)): cyl(M, x, 0, z, z + .12, .1, WHITE, 6); cyl(M, x, 0, z + .12, z + .52, .12, '#f6ecca', 6, .2); cyl(M, x, 0, z + .52, z + .66, .22, WHITE, 6, .03)
    return M


def kursaal(lod):
    """Two leaning cubes of ribbed glass on their terrace by the river mouth."""
    M = K.Mesh(f'kursaal-{lod}'); g, g2 = '#b9ccc8', '#a3bab6'
    bx(M, -62, 62, -30, 30, -3, 3.4, '#b8aea0', skip=('b',)); bx(M, -62, 62, 30, 31, -3, 1.2, '#8f877b', skip=('b',))
    for cx, w, d, h, ln in ((-28, 24, 19, 27, 3.0), (30, 17, 15, 21, -2.4)):
        P = lambda z: [(cx - w + ln * z / h, -d, z + 3.4), (cx + w + ln * z / h, -d, z + 3.4), (cx + w + ln * z / h, d, z + 3.4), (cx - w + ln * z / h, d, z + 3.4)]
        m = (18, 9, 3)[lod]
        for k in range(m):
            a, b = P(h * k / m), P(h * (k + .86) / m); c = P(h * (k + 1) / m)
            for i in range(4): j = (i + 1) % 4; M.quad(a[i], a[j], b[j], b[i], g if k % 2 else '#c4d5d0'); M.quad(b[i], b[j], c[j], c[i], g2)
        M.face(P(h), '#8fa5a2')
    return M


def ovejas(lod): return herd('ovejas', lod, 9, .95, ('#eee6d2', '#e3d9c2', '#f2ecdc'), 7, 11, '#3a2f28', False, .3)
def pottokas(lod): return herd('pottokas', lod, 5, 1.35, ('#4a3426', '#2f2620', '#5f4430'), 6, 12, '#241c17', False, 0)


# ------------------------------------------------------------------ Sa Calobra
def flute(M, x, y, r, h, R, lod, lean=(0, 0)):
    """One blade of karst: an irregular prism, its sides fluted by the rain, sharp at the top."""
    n = seg(lod, 9, 6, 5); A = [R.uniform(.72, 1.12) for _ in range(n)]; lv = (0, .35, .7, .92) if lod < 2 else (0, .7)
    f = lambda t: (1 - t * .38) if t < .8 else (1 - t * .38) * .72
    ring = lambda t: [(x + lean[0] * t * h + math.cos(k / n * math.tau) * r * f(t) * (A[k] + .1 * math.sin(k * 2.6 + t * 5)), y + lean[1] * t * h + math.sin(k / n * math.tau) * r * f(t) * (A[k] + .1 * math.cos(k * 1.9 + t * 4)), t * h - .8) for k in range(n)]
    L = [ring(t) for t in lv]
    for a, b in zip(L, L[1:]):
        for k in range(n): M.quad(a[k], a[(k + 1) % n], b[(k + 1) % n], b[k], (KARST, KARST_D, KARST_L, KARST)[(k + int(x * 3)) % 4])
    top = (x + lean[0] * h + R.uniform(-.2, .2) * r, y + lean[1] * h + R.uniform(-.2, .2) * r, h - .4)
    for k in range(n): M.face([L[-1][k], L[-1][(k + 1) % n], top], KARST_L if k % 2 else KARST)


def lapiaz(lod):
    M = K.Mesh(f'lapiaz-{lod}'); R = random.Random(21)
    for k in range(13 if lod < 2 else 6): a = R.uniform(0, math.tau); d = R.uniform(0, 4.2); flute(M, math.cos(a) * d * 1.3, math.sin(a) * d * .8, R.uniform(.8, 1.7), R.uniform(1.2, 3.6) * (1.15 - d / 7), R, lod, (R.uniform(-.12, .12), R.uniform(-.12, .12)))
    return M


def aguja(lod):
    M = K.Mesh(f'aguja-{lod}'); R = random.Random(22)
    for x, y, r, h in ((0, 0, 4.2, 15), (4.6, 1.2, 3.1, 10.5), (-4.4, -.8, 3.4, 11.5), (1.8, 4, 2.6, 6.5), (-2.6, 3.8, 2.2, 5), (7.4, -1.4, 2.2, 5.5), (-7, 1.6, 2.1, 4.6)): flute(M, x, y, r, h, R, lod, (R.uniform(-.06, .06), R.uniform(-.06, .06)))
    return M


def llaut(lod):
    M = K.Mesh(f'llaut-{lod}'); hull(M, 0, 0, .35, 6.8, 2.3, 1.1, WHITE, '#c9a878', 13 if lod == 0 else 8 if lod == 1 else 5)
    bx(M, -.75, .75, -1.6, .9, 1.2, 2.1, '#2f6fa0'); bx(M, -.85, .85, -1.7, 1.0, 2.1, 2.2, WHITE); cyl(M, 0, 1.7, 1.2, 5.2, .06, WOOD, 5); bar(M, (0, 1.7, 5.0), (0, -2.4, 3.1), .04, WOOD, 4)
    for y in (-2, 2): bar(M, (-1, y, .05), (1, y, .05), .12, WOOD_D, 4); bar(M, (-.8, y, 0), (-.5, y, .6), .06, WOOD_D, 4); bar(M, (.8, y, 0), (.5, y, .6), .06, WOOD_D, 4)
    return M


def chiringuito(lod):
    M = K.Mesh(f'chiringuito-{lod}'); R = random.Random(5)
    for x in (-5, -1.7, 1.7, 5):
        for y in (-2.4, 2.4): bar(M, (x, y, -.5), (x, y, 2.7), .09, WOOD, 5)
    for y in (-2.4, 2.4): bar(M, (-5.3, y, 2.75), (5.3, y, 2.75), .1, WOOD_D, 4)
    for k in range(27 if lod < 2 else 9): x = -5.3 + k * (10.6 / (26 if lod < 2 else 8)); bar(M, (x, -2.9, 2.9), (x, 2.9, 2.9), .07 if lod < 2 else .2, R.choice(('#b89a68', '#a88a58', '#c6aa78')), 3)
    for k in range(4):
        x = -3.9 + k * 2.6; bx(M, x - .5, x + .5, -.5, .5, .7, .76, '#f1ece0'); bx(M, x - .05, x + .05, -.05, .05, 0, .7, IRON)
        if lod < 2: [chair(M, x + s * .85, 0, s, '#2f6fa0') for s in (-1, 1)]
    return M


def torre(lod):
    M = K.Mesh(f'torre-{lod}'); n = seg(lod, 18, 12, 8); cyl(M, 0, 0, -2, 8.2, 4.4, '#bfae8c', n, 3.7); cyl(M, 0, 0, 8.2, 8.8, 4.1, '#a6956f', n); cyl(M, 0, 0, 8.8, 10.4, 3.9, '#bfae8c', n)
    for k in range(n if lod < 2 else 0):
        if k % 2: a = k / n * math.tau; bar(M, (math.cos(a) * 3.7, math.sin(a) * 3.7, 10.4), (math.cos(a) * 3.7, math.sin(a) * 3.7, 11.1), .4, '#bfae8c', 4)
    bx(M, -.5, .5, 3.6, 4.2, 4.2, 5.9, '#3d362c'); return M


def cabras(lod): return herd('cabras', lod, 6, .78, ('#5a4330', '#2f2823', '#8a6f52', '#4a3a2c'), 4.5, 13, '#2a221c', True, .3)


def barcoll(lod):
    """The pass's stone bar: one storey, green shutters, a vine pergola over its tables."""
    M = K.Mesh(f'barcoll-{lod}'); bx(M, -7, 7, -4, 4, -2, 3.4, '#c2b48f', skip=('b',)); hip(M, -7, 7, -4, 4, 3.4, 1.9, .5, TEJA); arch(M, 0, 4, 0, 1.5, 2.4, '#4a3526', lod, .07, '#a6956f')
    for x in (-4.8, -2.6, 2.6, 4.8): window(M, x, 4, 1, .95, 1.3, lod, VERDE, '#a6956f')
    for x in (-5, 0, 5): bar(M, (x, 7.6, -.5), (x, 7.6, 2.6), .09, WOOD, 5); bar(M, (x, 7.8, 2.6), (x, 4, 2.9), .06, WOOD, 4)
    for k in range(9 if lod < 2 else 3): x = -5.6 + k * (11.2 / (8 if lod < 2 else 2)); bar(M, (x, 4.2, 2.95), (x, 7.9, 2.7), .28, '#5f7a3a', 5)
    for x in (-3.4, 0, 3.4): cyl(M, x, 6, 0, .74, .05, IRON, 4); cyl(M, x, 6, .74, .78, .42, '#f1ece0', 8)
    return M


def autocar(lod):
    M = K.Mesh(f'autocar-{lod}'); w, L, H = 1.25, 5.6, 3.2; n = seg(lod, 12, 8, 6)
    bx(M, -w, w, -L, L, .45, 1.5, '#f2efe6'); bx(M, -w, w, -L, L, 1.0, 1.28, '#2f8f9a'); bx(M, -w + .03, w - .03, -L + .05, L - .05, 1.5, 2.75, GLASS); bx(M, -w, w, -L, L, 2.75, H, '#f2efe6')
    for k in range(7 if lod < 2 else 0): y = -L + .05 + k * (2 * L - .1) / 6; [bx(M, s * w - .04, s * w + .01, y - .06, y + .06, 1.5, 2.75, '#f2efe6') for s in (-1, 1)]
    for s in (-1, 1): [tyre(M, s * (w - .1), y, .48, .48, .14, n) for y in (-3.2, 3.6)]; cyl(M, s * .9, L, .8, 1.0, .12, '#f4efd8', 6)
    return M


def nus(lod):
    """The knot's bridge: X along the upper road (rising 6 %), the lower road passing through along Y; 8.4 m between the two."""
    M = K.Mesh(f'nus-{lod}'); n = seg(lod, 14, 9, 5); G = .06; W, L, r, spr = 4.7, 15, 5.4, 1.1; A, B, C = '#c2b494', '#b3a584', '#cfc2a4'
    top = lambda x: 8.3 + G * x
    mirror = lambda M, q, c, s: (M.face(q, c), M.face(q[::-1], c))
    for s in (-1, 1):
        y = s * W
        P = [(math.cos(k / n * math.pi) * r, spr + math.sin(k / n * math.pi) * r) for k in range(n + 1)]
        for (a, b), (c, d) in zip(P, P[1:]): mirror(M, [(a, y, b), (c, y, d), (c, y, top(c)), (a, y, top(a))], A, -s)
        for x0, x1 in ((r, L), (-L, -r)):
            m = 5 if lod < 2 else 1
            for k in range(m):
                z0, z1 = -2 + k * 10.3 / m, -2 + (k + 1) * 10.3 / m; f = lambda x, z: min(z, top(x)) if k < m - 1 else (z if z < 8 else top(x))
                mirror(M, [(x0, y, f(x0, z0)), (x0, y, f(x0, z1)), (x1, y, f(x1, z1)), (x1, y, f(x1, z0))], (A, B, A, C, A)[k], -s if True else s)
        for k in range(n if lod < 2 else 0):
            a, b = k / n * math.pi, (k + 1) / n * math.pi; q = [(math.cos(t) * e, y + s * .1, spr + math.sin(t) * e) for t, e in ((a, r), (a, r + .75), (b, r + .75), (b, r))]; mirror(M, q, C if k % 2 else B, -s)
        for k in range(10 if lod < 2 else 2):                                          # the parapet, notched like the rest of the road's
            w = 2 * L / (10 if lod < 2 else 2); x0, x1 = -L + k * w + .12, -L + (k + 1) * w - .12; i, o = s * (W - .42), s * (W + .05); z0, z1 = top(x0), top(x1); h = .75
            mirror(M, [(x0, o, z0 - .3), (x1, o, z1 - .3), (x1, o, z1 + h), (x0, o, z0 + h)], C, -s); mirror(M, [(x0, i, z0 - .3), (x1, i, z1 - .3), (x1, i, z1 + h), (x0, i, z0 + h)], B, s); mirror(M, [(x0, i, z0 + h), (x1, i, z1 + h), (x1, o, z1 + h), (x0, o, z0 + h)], C, s); mirror(M, [(x0, i, z0 - .3), (x0, i, z0 + h), (x0, o, z0 + h), (x0, o, z0 - .3)], B, -s); mirror(M, [(x1, i, z1 - .3), (x1, i, z1 + h), (x1, o, z1 + h), (x1, o, z1 - .3)], B, s)
    vault(M, 'y', 0, r, spr, -W, W, B, n)
    for s in (-1, 1): mirror(M, [(s * r, -W, -2), (s * r, W, -2), (s * r, W, spr), (s * r, -W, spr)], B, -s)
    M.quad((-L, -W, top(-L) - .25), (L, -W, top(L) - .25), (L, W, top(L) - .25), (-L, W, top(-L) - .25), '#8f8776'); return M


def mojon(lod):
    M = K.Mesh(f'mojon-{lod}'); bx(M, -.3, .3, -.15, .15, -.2, .75, WHITE); arch(M, 0, .15, .45, .6, .6, '#e2b92c', lod, .02); cyl(M, 0, 0, .75, .85, .3, '#e2b92c', 8, .16); return M


# ------------------------------------------------------------------ the Angliru
def horreo(lod):
    """The Asturian granary: a timber box on four stone legs, flat stones against the rats, a tiled pyramid roof, a gallery."""
    M = K.Mesh(f'horreo-{lod}'); C, C2 = '#6f4a30', '#553621'
    for x in (-2.6, 2.6):
        for y in (-2.6, 2.6): bx(M, x - .32, x + .32, y - .32, y + .32, -.8, .25, GRAN_D); cyl(M, x, y, .25, 2.1, .3, GRAN, 4, .19); bx(M, x - .5, x + .5, y - .5, y + .5, 2.1, 2.24, GRAN_D)
    for s in (-1, 1): bx(M, -3.5, 3.5, s * 2.6 - .17, s * 2.6 + .17, 2.24, 2.6, C2); bx(M, s * 2.6 - .17, s * 2.6 + .17, -3.5, 3.5, 2.5, 2.8, C2)
    bx(M, -3.6, 3.6, -3.6, 3.6, 2.8, 2.9, C2); bx(M, -2.75, 2.75, -2.75, 2.75, 2.9, 5.0, C)
    for k in range(12 if lod < 2 else 0):
        u = -2.6 + k * .473
        for s in (-1, 1): bx(M, u - .02, u + .02, s * 2.75, s * 2.78, 2.9, 5.0, C2); bx(M, s * 2.75, s * 2.78, u - .02, u + .02, 2.9, 5.0, C2)
    bx(M, -.5, .5, 2.75, 2.82, 2.9, 4.7, C2)
    for s in (-1, 1): bx(M, -3.6, 3.6, s * 3.55 - .04, s * 3.55 + .04, 3.75, 3.85, C); bx(M, s * 3.55 - .04, s * 3.55 + .04, -3.6, 3.6, 3.75, 3.85, C)
    for k in range(19 if lod == 0 else 7 if lod == 1 else 0):
        u = -3.5 + k * 7 / (18 if lod == 0 else 6)
        for s in (-1, 1): bx(M, u - .035, u + .035, s * 3.55 - .025, s * 3.55 + .025, 2.9, 3.75, C); bx(M, s * 3.55 - .025, s * 3.55 + .025, u - .035, u + .035, 2.9, 3.75, C)
    hip(M, -3.5, 3.5, -3.5, 3.5, 5.0, 2.1, .75, TEJA); cyl(M, 0, 0, 7.0, 7.5, .18, GRAN, 5, .05)
    for k in range(6): bx(M, -.7, .7, 3.75 + k * .34, 4.1 + k * .34, -.5, 2.35 - k * .42, GRAN, skip=('b',))
    if lod < 2:
        for k in range(8): bar(M, (-2.3 + k * .62, 3.62, 4.6), (-2.3 + k * .62, 3.62, 3.95), .1, '#d8a03a', 4)      # (maize hung to dry)
    return M


def cabana(lod):
    M = K.Mesh(f'cabana-{lod}'); R = random.Random(31); X, Y = 3.2, 2.6
    for c in range(6 if lod < 2 else 2):
        hh = 2.2 / (6 if lod < 2 else 2); o = R.uniform(-.05, .05); bx(M, -X - o, X + o, -Y - o, Y + o, (c * hh if c else -1), (c + 1) * hh, ('#98938a', '#87837a', '#a39e94')[c % 3], skip=('b',))
    gable(M, -X, X, -Y, Y, 2.2, 1.5, .3, '#7f6250', '#98938a', along='x'); bx(M, -.5, .5, Y, Y + .06, 0, 1.75, '#3a2c20'); bx(M, 1.6, 2.1, Y, Y + .06, 1.0, 1.4, '#2a2622')
    for k in range(9 if lod < 2 else 0): x = -5.6 - (k // 3) * .3; cyl(M, x, -2 + k * .55, -.3, .75, .42, '#8f8a80', 5, .32)
    return M


def caseria(lod):
    """An Asturian farm: stone below, a glazed timber corridor along the upper floor."""
    M = K.Mesh(f'caseria-{lod}'); X, Y, H = 7.5, 5, 5.8; C = '#6f4a30'
    bx(M, -X, X, -Y, Y, -2, H, '#e9e0cc', skip=('b',)); bx(M, -X, X, Y, Y + .06, -2, 2.6, GRAN, skip=('b',)); gable(M, -X, X, -Y, Y + 1.5, H, 2.5, .6, TEJA, '#e9e0cc', along='x')
    arch(M, -1.4, Y + .06, 0, 1.6, 2.4, '#4a3526', lod, .07, GRAN_D)
    for x in (-5, 2.2, 5.2): window(M, x, Y + .06, .9, 1.1, 1.2, lod, VERDE, GRAN_D)
    bx(M, -X, X, Y, Y + 1.5, 2.75, 2.95, C); bx(M, -X, X, Y + 1.42, Y + 1.5, 2.95, 3.85, C)
    for k in range(12 if lod < 2 else 4): x = -X + .1 + k * (2 * X - .2) / (11 if lod < 2 else 3); bx(M, x - .07, x + .07, Y + 1.38, Y + 1.5, 2.95, H, C)
    bx(M, -X, X, Y + 1.4, Y + 1.44, 3.85, H - .1, GLASS); return M


def sidreria(lod):
    M = K.Mesh(f'sidreria-{lod}')
    for k in range(3):
        x = -3 + k * 3; bx(M, x - .9, x + .9, -.4, .4, .72, .8, WOOD); bx(M, x - .9, x + .9, .7, 1.0, .42, .48, WOOD_D); bx(M, x - .9, x + .9, -1.0, -.7, .42, .48, WOOD_D)
        for s in (-1, 1): bar(M, (x + s * .7, -.9, 0), (x + s * .7, .3, .72), .05, WOOD_D, 4); bar(M, (x + s * .7, .9, 0), (x + s * .7, -.3, .72), .05, WOOD_D, 4)
        if lod < 2: [cyl(M, x + u, v, .8, 1.08, .05, '#2f5a2f', 5, .025) for u, v in ((-.5, .1), (-.2, -.15), (.3, .12), (.55, -.1))]
    for x in (4.9, 5.9): cyl(M, x, -.2, 0, 1.1, .45, '#7a4f30', seg(lod, 10, 7, 5)); [cyl(M, x, -.2, z, z + .07, .47, IRON, seg(lod, 10, 7, 5)) for z in (.2, .8)]
    return M


def fuente(lod):
    M = K.Mesh(f'fuente-{lod}'); bx(M, -1.5, 1.5, -1, -.5, -.6, 2, GRAN); M.face([(-1.5, -.5, 2), (1.5, -.5, 2), (0, -.5, 2.7)][::-1], GRAN); M.face([(-1.5, -1, 2), (1.5, -1, 2), (0, -1, 2.7)], GRAN)
    bx(M, -1.7, 1.7, -.5, 1, -.6, .55, GRAN_D, skip=('b', 't')); bx(M, -1.5, 1.5, -.4, .85, .4, .42, WATER); [bx(M, a, b, c, d, .3, .6, GRAN) for a, b, c, d in ((-1.75, -1.45, -.5, 1.05), (1.45, 1.75, -.5, 1.05), (-1.75, 1.75, .8, 1.05))]
    bar(M, (0, -.5, 1.2), (0, 0, 1.15), .05, IRON, 4); bar(M, (0, 0, 1.15), (0, .08, .42), .03, '#cfe2e6', 4); return M


def vacas(lod): return herd('vacas', lod, 6, 1.4, ('#a8703f', '#96602f', '#b57f4c', '#8a5a30'), 7.5, 14, '#5c3a20', True, .45)


def capilla(lod):
    M = K.Mesh(f'capilla-{lod}'); bx(M, -3, 3, -5, 4, -1.5, 4, '#e9e0cc', skip=('b',)); gable(M, -3, 3, -5, 4, 4, 1.9, .5, TEJA, '#e9e0cc'); arch(M, 0, 4, 0, 1.5, 2.5, '#4a3526', lod, .07, GRAN)
    for s in (-1, 1): bx(M, s * 3 - .3, s * 3 + .3, 3.9, 4.08, -1.5, 4, GRAN, skip=('b',))
    bx(M, -.9, .9, 3.2, 4.1, 5.6, 7.4, GRAN); arch(M, 0, 4.1, 5.9, .8, 1.2, '#2a2622', lod, .04); gable(M, -.9, .9, 3.2, 4.1, 7.4, .6, .15, TEJA, GRAN); return M


def salto(lod):
    """A painted steel arch for the steepest ramp's foot: no words on it."""
    M = K.Mesh(f'salto-{lod}')
    for s in (-1, 1): bx(M, s * 5.2 - .25, s * 5.2 + .25, -.25, .25, -.5, 5.4, ROJO)
    bx(M, -5.45, 5.45, -.25, .25, 5.4, 6.5, ROJO); bx(M, -5.0, 5.0, .25, .28, 5.55, 6.35, '#f4f1e8'); R = random.Random(2)
    P = [(-4.8, 5.7), (-3, 5.8), (-1.6, 6.0), (0, 6.05), (1.4, 6.2), (2.6, 5.95), (4.8, 6.28)]
    for (a, b), (c, d) in zip(P, P[1:]): bar(M, (a, .3, b), (c, .3, d), .05, ROJO, 4)
    return M


# ------------------------------------------------------------------ Madrid
def statue(M, x, y, z, h, col, lod, seat=False):
    n = seg(lod, 8, 6, 5); cyl(M, x, y, z, z + h * (.42 if seat else .55), h * .2, col, n, h * .13); cyl(M, x, y, z + h * (.42 if seat else .55), z + h * .84, h * .15, col, n, h * .1); cyl(M, x, y, z + h * .84, z + h, h * .075, col, n, h * .05)
    if seat: bar(M, (x, y, z + h * .42), (x, y + h * .28, z + h * .38), h * .1, col, 5); bar(M, (x, y + h * .28, z + h * .38), (x, y + h * .32, z), h * .08, col, 5)
    for s in (-1, 1): bar(M, (x + s * h * .13, y, z + h * .78), (x + s * h * .25, y + h * .12, z + h * .56), h * .04, col, 4)


def lion(M, x, y, z, L, col, lod, f=1):
    bar(M, (x, y - L * .4, z + L * .5), (x, y + L * .3, z + L * .52), L * .15, col, seg(lod, 8, 6, 4)); cyl(M, x, y + L * .42, z + L * .42, z + L * .82, L * .21, col, seg(lod, 8, 6, 5), L * .13); bar(M, (x, y + L * .45, z + L * .62), (x, y + L * .66, z + L * .58), L * .1, col, 5)
    for u, e in ((-.36, 1), (-.36, -1), (.28, 1), (.28, -1)): bar(M, (x + e * L * .1, y + u * L, z + L * .45), (x + e * L * .1, y + (u + .08 * e * f) * L, z), L * .05, col, 4)


def basin(M, r, lod, jets, jr, h, col=GRAN, lip=.75):
    n = seg(lod, 28, 18, 10); cyl(M, 0, 0, -.6, lip, r, col, n); cyl(M, 0, 0, lip, lip + .02, r - .5, '#8fb3ba', n)
    for k in range(jets if lod < 2 else jets // 3):
        a = k / (jets if lod < 2 else jets // 3) * math.tau; x, y = math.cos(a), math.sin(a); p = lambda q: (x * (jr - q * jr * .13), y * (jr - q * jr * .13), lip + math.sin(q / 4 * math.pi * .72) * h)
        for q in range(4): bar(M, p(q), p(q + 1), .07, '#f4f8f8', 3)


def cibeles(lod):
    """The goddess in her chariot behind two lions, on a rock in the round basin."""
    M = K.Mesh(f'cibeles-{lod}'); basin(M, 16, lod, 24, 14, 4.2); R = random.Random(9)
    cyl(M, 0, 0, .5, 1.5, 9, GRAN, seg(lod, 20, 12, 8), 8.4); cyl(M, 0, 0, 1.5, 1.52, 7.6, '#8fb3ba', 12); oblong(M, -2.4, 2.4, -4, 4.4, .6, 2.3, GRAN_D)
    for k in range(9 if lod < 2 else 3): a = R.uniform(0, 6.28); cyl(M, math.cos(a) * 2.2, math.sin(a) * 3.8, .8, 2.3, .9, GRAN_D, 5, .5)
    oblong(M, -1.1, 1.1, -3.0, .4, 2.6, 4.0, PALE); bx(M, -1.25, 1.25, -3.3, -2.6, 2.6, 5.6, PALE)
    for s in (-1, 1): wheel(M, s * 1.45, -1.3, 3.2, 1.05, PALE, 14 if lod < 2 else 8, .12); [bar(M, (s * 1.45, -1.3, 3.2), (s * 1.45, -1.3 + math.cos(k * .785) * 1.0, 3.2 + math.sin(k * .785) * 1.0), .05, PALE, 3) for k in range(8 if lod < 2 else 4)]; lion(M, s * .95, 2.6, 2.3, 2.3, PALE, lod, s)
    statue(M, 0, -1.3, 3.9, 3.3, PALE, lod, True); cyl(M, 0, -1.3, 7.1, 7.6, .26, PALE, 8, .32); return M


def neptuno(lod):
    M = K.Mesh(f'neptuno-{lod}'); basin(M, 15, lod, 18, 13, 3.4); cyl(M, 0, 0, .5, 1.6, 5.4, GRAN, seg(lod, 16, 10, 7), 4.8); M2 = PALE
    M.quad((-1.9, -1.2, 1.7), (1.9, -1.2, 1.7), (1.9, 1.6, 1.7), (-1.9, 1.6, 1.7), M2); dome(M, 0, 0, 1.4, [(1.7, 0), (2.2, .8), (1.9, 1.4)], M2, seg(lod, 12, 8, 6)); statue(M, 0, 0, 2.7, 3.9, M2, lod); bar(M, (.95, .5, 2.8), (1.05, .5, 7.2), .06, IRON, 4); bar(M, (.75, .5, 6.8), (1.35, .5, 6.8), .05, IRON, 4)
    for s in (-1, 1): bar(M, (s * 1.5, 2.0, 2.2), (s * 1.9, 3.9, 3.2), .45, M2, 6); bar(M, (s * 1.9, 3.8, 3.1), (s * 2.0, 4.3, 4.3), .3, M2, 6); bar(M, (s * 2.0, 4.2, 4.3), (s * 2.05, 4.9, 4.0), .2, M2, 5)
    return M


def spire(M, x, y, z, r, h, lod, col=PALE):
    n = 8; cyl(M, x, y, z, z + h * .42, r, col, n); cyl(M, x, y, z + h * .42, z + h * .47, r * 1.18, PALE_D, n)
    if lod < 2: [cyl(M, x + math.cos(k / 8 * math.tau) * r * .95, y + math.sin(k / 8 * math.tau) * r * .95, z + h * .47, z + h * .62, r * .12, PALE_D, 4, .03) for k in range(8)]
    cyl(M, x, y, z + h * .47, z + h * .64, r * .74, col, n); cyl(M, x, y, z + h * .64, z + h, r * .72, PALE_D, n, .05)


def palacio(lod):
    """The white palace on the square: a concave front, its central tower of pinnacles, two lesser ones each side, glazed arcades."""
    M = K.Mesh(f'palacio-{lod}'); n = seg(lod, 1, 1, 1)
    def block(x0, x1, y0, y1, h, bays, fl, front_=True):
        bx(M, x0, x1, y0, y1, -3, h, PALE, skip=('b',)); bx(M, x0 - .4, x1 + .4, y0 - .4, y1 + .4, h - .7, h, PALE_D)
        b = (x1 - x0) / bays
        for k in range(bays):
            x = x0 + (k + .5) * b
            for f in range(fl):
                z = 2 + f * (h - 4) / fl; hh = (h - 4) / fl * .66
                if lod < 2: arch(M, x, y1, z, b * .56, hh, GLASS, 1 if lod else 0, .08, PALE_D)
                else: bx(M, x - b * .28, x + b * .28, y1, y1 + .06, z, z + hh, GLASS)
            if lod < 2: bx(M, x - b / 2 - .28, x - b / 2 + .28, y1, y1 + .4, -1, h, PALE_D); cyl(M, x - b / 2, y1 - .2, h, h + 2.6, .42, PALE_D, 4, .05)
    block(-58, -30, -34, 12, 24, 7, 4); block(30, 58, -34, 12, 24, 7, 4); block(-30, 30, -38, 0, 29, 11, 4); block(-13, 13, -30, 6, 40, 5, 5)
    for x, y, z, r, h in ((-30, 8, 20, 4.4, 31), (30, 8, 20, 4.4, 31), (-58, 10, 18, 3.6, 22), (58, 10, 18, 3.6, 22), (-12, 5, 36, 3.2, 24), (12, 5, 36, 3.2, 24)): spire(M, x, y, z, r, h, lod)
    cyl(M, 0, -10, 40, 52, 9.5, PALE, 8); cyl(M, 0, -10, 52, 53.4, 10.6, PALE_D, 8)
    if lod < 2: [arch_at(M, 0, -10, 9.4, k, 43, 4.2, 7) for k in range(8)]; [cyl(M, math.cos(k / 8 * math.tau) * 10, -10 + math.sin(k / 8 * math.tau) * 10, 53.4, 58, .7, PALE_D, 4, .05) for k in range(8)]
    cyl(M, 0, -10, 53.4, 60, 6.4, PALE, 8); cyl(M, 0, -10, 60, 61, 7.2, PALE_D, 8); cyl(M, 0, -10, 61, 73, 4.6, PALE_D, 8, .2)
    for k in range(5): bx(M, -12 - k, 12 + k, 6, 10 + k * 1.1, -3, 1.4 - k * .35, PALE_D, skip=('b',))
    bar(M, (0, -10, 72), (0, -10, 80), .12, IRON, 4); return M


def arch_at(M, cx, cy, r, k, z, w, h, n=8, col=GLASS):
    """A dark opening on face k of an octagonal drum."""
    a = (k + .5) / n * math.tau; R_ = r * math.cos(math.pi / n) + .08; c, s = math.cos(a), math.sin(a); P = [(-w / 2, z), (w / 2, z), (w / 2, z + h * .75), (0, z + h), (-w / 2, z + h * .75)]
    M.face([(cx + c * R_ - s * u, cy + s * R_ + c * u, v) for u, v in P], col)


def puerta(lod):
    """The triumphal gate east of the square: three round arches between two square ones, the attic and its trophies."""
    M = K.Mesh(f'puerta-{lod}'); n = seg(lod, 12, 8, 5); D, H = 5, 13.6; G = '#cfc8b8'; Gd = '#b5ad9b'
    op = ((-18, 2.1, 6.4, 0), (-9.4, 2.6, 7.2, 1), (0, 2.6, 7.2, 1), (9.4, 2.6, 7.2, 1), (18, 2.1, 6.4, 0)); edges = [-22.6]
    for c, r, spr, rd in op: edges += [c - r, c + r]
    edges.append(22.6)
    for a, b in zip(edges[::2], edges[1::2]): bx(M, a, b, -D, D, -1, H, G, skip=('b',))
    for c, r, spr, rd in op:
        if rd:
            for s in (-1, 1): spandrel(M, 'y', s * D, s, c, r, spr, H, G, n)
            vault(M, 'y', c, r, spr, -D, D, Gd, n)
        else: bx(M, c - r, c + r, -D, D, spr, H, G)
    for s in (-1, 1):
        for x in ((-21.5, -14.6, -5.4, -4, 4, 5.4, 14.6, 21.5, -12.9, 12.9) if lod < 2 else (-14, -4.6, 4.6, 14)): cyl(M, x, s * (D + .4), .4, 11.6, .62, Gd, seg(lod, 8, 6, 4), .54); bx(M, x - .8, x + .8, s * D, s * (D + 1.1), 11.6, 12.4, Gd)
    bx(M, -23.4, 23.4, -D - 1, D + 1, 12.4, 13.9, Gd); bx(M, -8, 8, -3.4, 3.4, 13.9, 18.2, G); bx(M, -8.6, 8.6, -3.9, 3.9, 18.2, 18.9, Gd); M.face([(-5, 3.4, 18.9), (5, 3.4, 18.9), (0, 3.4, 21)][::-1], G); M.face([(-5, -3.4, 18.9), (5, -3.4, 18.9), (0, -3.4, 21)], G); M.quad((-5, 3.4, 18.9), (0, 3.4, 21), (0, -3.4, 21), (-5, -3.4, 18.9), Gd); M.quad((0, 3.4, 21), (5, 3.4, 18.9), (5, -3.4, 18.9), (0, -3.4, 21), Gd)
    for x in (-20, -13.8, 13.8, 20): cyl(M, x, 3.6, 13.9, 16.4, .9, G, 6, .25)
    return M


def metropolis(lod):
    """The flatiron at the fork: a rounded corner of columns, a slate dome banded in gold, a winged figure on top."""
    M = K.Mesh(f'metropolis-{lod}'); n = seg(lod, 18, 12, 8); H = 27
    for s in (-1, 1):                                                                 # two wings behind the round corner, opening to the rear
        q = [(0, 4), (s * 7.5, 1), (s * 17, -26), (s * 3, -30)]; P = q if s < 0 else q[::-1]
        for k in range(4): a, b = P[k], P[(k + 1) % 4]; M.quad((*a, -2), (*b, -2), (*b, H), (*a, H), PALE)
        M.face([(*p, H) for p in P], ZINC)
        for f in range(6):
            for k in range(8 if lod < 2 else 4):
                t = (k + .6) / (8.4 if lod < 2 else 4.4); x, y = s * (7.5 + 9.5 * t), 1 - 27 * t; nx, ny = s * .943, .333; z = 1.2 + f * 4.3; u = .7 if lod < 2 else 1.2
                c = [(x + nx * .07 + ny * -s * e * u, y + ny * .07 + nx * s * e * u * 1.0, zz) for e, zz in ((-1, z), (1, z), (1, z + 2.6), (-1, z + 2.6))]; M.face(c, GLASS); M.face(c[::-1], GLASS)
    cyl(M, 0, 0, -2, H, 7.9, PALE, n); cyl(M, 0, 0, 6, 6.8, 8.5, PALE_D, n); cyl(M, 0, 0, 22, 23, 8.8, PALE_D, n); cyl(M, 0, 0, H, H + 1, 8.9, PALE_D, n)
    for k in range(n):
        a = (k + .5) / n * math.tau
        if math.sin(a) < -.35: continue
        x, y = math.cos(a), math.sin(a); cyl(M, x * 8.2, y * 8.2, 7, 21.6, .42, PALE, 6, .36) if lod < 2 else None
        for z, h in ((1, 4), (8, 4), (13, 3.4), (17.6, 3)): arch_at(M, 0, 0, 7.9, k, z, 1.5, h, n)
    cyl(M, 0, 0, H + 1, H + 6, 6.8, PALE, n)
    if lod < 2: [cyl(M, math.cos(k / 8 * math.tau) * 7, math.sin(k / 8 * math.tau) * 7, H + 1, H + 5.4, .35, PALE_D, 5) for k in range(8)]
    cyl(M, 0, 0, H + 6, H + 6.8, 7.5, GILT, n); dome(M, 0, 0, H + 6.8, [(6.6, 0), (6.5, 2), (5.6, 4.6), (4, 6.8), (2, 8.2), (1.4, 8.6)], '#3f454e', n)
    for k in range(8 if lod < 2 else 0):
        a = k / 8 * math.tau; P = [(6.66, 0), (6.56, 2), (5.66, 4.6), (4.06, 6.8), (2.06, 8.2)]; [bar(M, (math.cos(a) * p, math.sin(a) * p, H + 6.8 + q), (math.cos(a) * r, math.sin(a) * r, H + 6.8 + t), .13, GILT, 4) for (p, q), (r, t) in zip(P, P[1:])]
    cyl(M, 0, 0, H + 15.4, H + 17.6, 1.1, PALE, 8); statue(M, 0, 0, H + 17.6, 4.2, '#4a4f4a', lod); [M.face([(0, -.2, H + 21), (s * 3.2, -.8, H + 23.4), (s * 2.4, -.6, H + 20.4)][::o], '#4a4f4a') for s in (-1, 1) for o in (1, -1)]
    return M


def telefonica(lod):
    """The stepped tower on the ridge of the street, a clock at the top."""
    M = K.Mesh(f'telefonica-{lod}'); C, Cd = '#dcd0b6', '#c2b596'
    for x0, x1, y0, y1, h in ((-20, 20, -24, 14, 46), (-15, 15, -18, 12.6, 59), (-9.5, 9.5, -13, 11.4, 73), (-6, 6, -9, 8, 81)):
        bx(M, x0, x1, y0, y1, -3, h, C, skip=('b',)); bx(M, x0 - .4, x1 + .4, y0 - .4, y1 + .4, h - 1, h, Cd)
        m = max(3, int((x1 - x0) / 3.6)); w = (x1 - x0) / m
        for k in range(m):
            x = x0 + (k + .5) * w
            if lod < 2: bx(M, x - w / 2 - .2, x - w / 2 + .2, y1, y1 + .25, 0, h - 1, Cd)
            zz = 2.5 if h == 46 else h - 13
            while zz < h - 3: bx(M, x - .75, x + .75, y1, y1 + .07, zz, zz + 2.1, GLASS); [bx(M, *(sorted((sx * x1 if sx > 0 else x0, (x1 + .07) if sx > 0 else x0 - .07))), y0 + (k + .3) * (y1 - y0) / m, y0 + (k + .7) * (y1 - y0) / m, zz, zz + 2.1, GLASS) for sx in (-1, 1)]; zz += 3.9 if lod < 2 else 7.8
    for k in range(4): cyl(M, *((-8, 10), (8, 10), (-13, 11), (13, 11))[k], (73, 73, 59, 59)[k], (79, 79, 65, 65)[k], .9, Cd, 4, .1)
    cyl(M, 0, 8.02, 75, 79.4, .1, Cd, 4); n = 16 if lod < 2 else 8; M.face([(math.cos(k / n * math.tau) * 2.2, 8.2, 76.4 + math.sin(k / n * math.tau) * 2.2) for k in range(n)][::-1], '#f4efe0'); bar(M, (0, 8.3, 76.4), (0, 8.3, 78), .09, '#b3262e', 4); bar(M, (0, 8.3, 76.4), (1.1, 8.3, 76.9), .09, '#b3262e', 4)
    cyl(M, 0, -1, 81, 85, 3, Cd, 8, 2.4); bar(M, (0, -1, 85), (0, -1, 92), .15, IRON, 4); return M


def capitol(lod):
    """The Deco prow on Callao: long curved bands of window, a blank tower at the bow with its lit sign (an invented one)."""
    M = K.Mesh(f'capitol-{lod}'); n = seg(lod, 10, 7, 4); C, Cd = '#e2dac6', '#b9ac90'; X, B = 10, 40
    prow = [(math.cos(k / n * math.pi) * X, math.sin(k / n * math.pi) * X) for k in range(n + 1)]; out = [(X + 4, -B), *prow, (-X - 4, -B)]
    def wall(z0, z1, col, o=0):
        P = [(x * (1 + o / X), y + (o if y > 0 else 0)) for x, y in out]
        for a, b in zip(P, P[1:]): M.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), col)
    fl = 11
    for f in range(fl): z = f * 3.7; wall(z - (2 if f == 0 else 0), z + 1.3, C, .25); wall(z + 1.3, z + 3.7, GLASS); (wall(z + 1.25, z + 1.4, Cd, .4) if lod < 2 else None)
    wall(fl * 3.7, fl * 3.7 + 1.4, C, .25); M.face([(x, y, fl * 3.7 + 1.2) for x, y in out], ZINC); M.quad((-X - 4, -B, -2), (X + 4, -B, -2), (X + 4, -B, 41), (-X - 4, -B, 41), Cd)
    for f in range(4): r = 7.6 - f * .25; z = 41 + f * 3.4; cyl(M, 0, 0, z, z + 1.4, r, C, n * 2); cyl(M, 0, 0, z + 1.4, z + 3.4, r - .35, GLASS if f < 3 else C, n * 2)
    cyl(M, 0, 0, 54.6, 55.4, 7.4, Cd, n * 2); cyl(M, 0, 0, 55.4, 60, 4.6, C, n * 2)
    R = random.Random(6)                                                               # the sign: plain bands of light, no words
    for k, c in enumerate(('#e8443a', '#f2c83a', '#39a56a', '#3f7fd0', '#e8443a', '#f2c83a')): cyl(M, 0, 0, 46.2 + k * 1.25, 47.2 + k * 1.25, 7.95, c, n * 2)
    return M


def prado(lod):
    """The museum's long front: two storeys of pale stone and brick, a hexastyle portico, an arcade below and a gallery above, end rotundas."""
    M = K.Mesh(f'prado-{lod}'); n = seg(lod, 10, 7, 5); B, S, Sd = '#b5826a', '#ddd3bd', '#c3b89f'
    bx(M, -95, 95, -14, 8, -2, 15, B, skip=('b',)); bx(M, -95.6, 95.6, -14.6, 8.6, 14, 15.4, Sd); hip(M, -95, 95, -14, 8, 15.4, 3.4, .2, SLATE)
    for s in (-1, 1): bx(M, s * 76, s * 104, -20, 14, -2, 17, S, skip=('b',)); bx(M, s * 75.4, s * 104.6, -20.6, 14.6, 16, 17.4, Sd); hip(M, min(s * 76, s * 104), max(s * 76, s * 104), -20, 14, 17.4, 4, .2, SLATE)
    m = 14 if lod < 2 else 7
    for s in (-1, 1):
        for k in range(m):
            x = s * (15 + (k + .5) * 60 / m); arch(M, x, 8, 0, 60 / m * .5, 6.2, '#4a4238', lod, .1, S)
            if lod < 2: cyl(M, x - 30 / m, 8.6, 7.6, 13.6, .42, S, 6, .36)
            bx(M, x - 60 / m * .25, x + 60 / m * .25, 8, 8.07, 8.4, 12.6, GLASS)
        for k in range(4): bx(M, s * (80 + k * 6.6) - 1.1, s * (80 + k * 6.6) + 1.1, 14, 14.08, 8, 13, GLASS); arch(M, s * (80 + k * 6.6), 14, 0, 2.4, 5, '#4a4238', lod, .08, Sd)
    bx(M, -75, 75, 8, 9.4, 6.9, 7.6, Sd); bx(M, -75, 75, 8, 9.4, 13.6, 15.2, S)
    bx(M, -13, 13, 8, 14, -2, 17.5, S, skip=('b',)); bx(M, -14, 14, 14, 19, -2, .5, Sd, skip=('b',))
    for k in range(6): x = -11.5 + k * 4.6; cyl(M, x, 16.8, .5, 14, 1.0, S, n, .85); bx(M, x - 1.2, x + 1.2, 15.6, 18, 14, 14.8, Sd)
    bx(M, -14, 14, 13, 18.6, 14.8, 17.6, S); bx(M, -14.5, 14.5, 12.6, 19, 17.6, 18.4, Sd); bx(M, -11, 11, 8, 17.5, 18.4, 22, S); bx(M, -3, 3, 17.5, 17.6, 19, 21.4, Sd)
    return M


def atocha(lod):
    """The station's iron hall: a great glazed pointed vault between brick pavilions."""
    M = K.Mesh(f'atocha-{lod}'); n = seg(lod, 12, 8, 5); B, Bd, S = BRICKM, BRICKM_D, '#d9cfba'; D0, D1 = -70, 0
    P = [(math.cos(k / n * math.pi) * 24, 7 + math.sin(k / n * math.pi) ** .85 * 20) for k in range(n + 1)]
    for (a, b), (c, d) in zip(P, P[1:]): M.quad((a, D1, b), (c, D1, d), (c, D0, d), (a, D0, b), '#7d8890' if abs(a + c) > 22 else '#9db0b5')
    M.face([(a, D1 - .4, b) for a, b in P][::-1], '#5f7a82'); M.quad((24, D1 - .4, 0), (-24, D1 - .4, 0), (-24, D1 - .4, 7.2), (24, D1 - .4, 7.2), '#5f7a82')
    for (a, b), (c, d) in zip(P, P[1:]): bar(M, (a, D1, b), (c, D1, d), .75, Bd, 4)
    if lod < 2:
        for k in range(-5, 6): x = k * 4; h = 7 + (1 - (x / 24) ** 2) ** .5 * 19.6; bar(M, (x, D1 - .2, 0), (x, D1 - .2, h), .2, '#3f4a50', 4)
        for z in (7, 12, 17, 22): w = 24 * max(.1, 1 - ((z - 7) / 20) ** 2.3) ** .5; bar(M, (-w, D1 - .2, z), (w, D1 - .2, z), .2, '#3f4a50', 4)
        for k in range(1, 8): y = D0 + k * 8.75; [bar(M, (a * 1.005, y, b + .1), (c * 1.005, y, d + .1), .2, '#4f5a60', 4) for (a, b), (c, d) in zip(P, P[1:])]
    for s in (-1, 1):
        bx(M, s * 24, s * 32, -70, 2, -2, 15, B, skip=('b',)); bx(M, min(s * 23.6, s * 32.4), max(s * 23.6, s * 32.4), -70.4, 2.4, 14, 15.2, S); hip(M, min(s * 24, s * 32), max(s * 24, s * 32), -70, 2, 15.2, 2.6, .3, SLATE)
        for z in (0, 7.4): [arch(M, s * x, 2, z + .4, 2.2, 5.4, GLASS, lod, .08, S) for x in (26.2, 29.8)]
        for k in range(8 if lod < 2 else 4):
            y = -66 + k * (64 / (7.5 if lod < 2 else 3.5))
            for z in (.6, 8): bx(M, min(s * 32, s * 32.07), max(s * 32, s * 32.07), y - 1.2, y + 1.2, z, z + 4.6, GLASS)
    cyl(M, 0, .4, 23.5, 24, 1.8, S, 10); n2 = 12; M.face([(math.cos(k / n2 * math.tau) * 1.7, .5, 25 + math.sin(k / n2 * math.tau) * 1.7) for k in range(n2)][::-1], '#f4efe0'); bar(M, (0, .6, 25), (0, .6, 26.2), .08, IRON, 4); bar(M, (0, .6, 25), (.8, .6, 25.2), .08, IRON, 4)
    return M


def colon(lod):
    M = K.Mesh(f'colon-{lod}'); n = seg(lod, 12, 8, 6); basin(M, 9, lod, 10, 7.6, 1.8, PALE_D, .6)
    bx(M, -2.6, 2.6, -2.6, 2.6, 0, 3, PALE); bx(M, -1.9, 1.9, -1.9, 1.9, 3, 6.6, PALE); [cyl(M, sx * 1.7, sy * 1.7, 3, 7.4, .35, PALE_D, 5, .1) for sx in (-1, 1) for sy in (-1, 1)]; cyl(M, 0, 0, 6.6, 13.8, .95, PALE, n, .75); bx(M, -1.1, 1.1, -1.1, 1.1, 13.8, 14.5, PALE_D); statue(M, 0, 0, 14.5, 3, PALE, lod); bar(M, (.9, .2, 14.6), (.9, .2, 18.4), .05, GILT, 4)
    return M


def bandera(lod):
    """The square's great flag on its 50 m pole, full in an evening breeze."""
    M = K.Mesh(f'bandera-{lod}'); cyl(M, 0, 0, -1, 50, .42, '#d8dadb', 8, .16); cyl(M, 0, 0, 50, 50.5, .3, GILT, 6); n = (12, 8, 4)[lod]; L, Hh = 20, 13.4
    w = lambda t: math.sin(t * 7.2) * 1.15 * t; dr = lambda t: -1.6 * t * t
    for k in range(n):
        a, b = k / n, (k + 1) / n
        for z0, z1, c in ((0, .25, '#b8202c'), (.25, .75, '#f0b81e'), (.75, 1, '#b8202c')):
            q = [(.3 + a * L, w(a), 36 + z0 * Hh + dr(a)), (.3 + b * L, w(b), 36 + z0 * Hh + dr(b)), (.3 + b * L, w(b), 36 + z1 * Hh + dr(b)), (.3 + a * L, w(a), 36 + z1 * Hh + dr(a))]; M.face(q, c); M.face(q[::-1], c)
    return M


def biblioteca(lod):
    M = K.Mesh(f'biblioteca-{lod}'); n = seg(lod, 10, 7, 5); C, Cd = '#dfd6c2', '#c3b9a2'
    bx(M, -55, 55, -40, 0, -2, 21, C, skip=('b',)); bx(M, -55.6, 55.6, -40.6, .6, 20, 21.6, Cd); bx(M, -55, 55, 0, .4, 5.4, 6.4, Cd)
    for k in range(18 if lod < 2 else 10):
        x = -52 + k * 104 / (17 if lod < 2 else 9)
        if abs(x) > 14: arch(M, x, 0, 8, 2.6, 5.4, GLASS, lod, .08, Cd); bx(M, x - 1.1, x + 1.1, 0, .07, 1, 4.2, GLASS); bx(M, x - 1, x + 1, 0, .07, 15.4, 18.4, GLASS)
    bx(M, -13.5, 13.5, 0, 5, -2, 6, C, skip=('b',))
    for k in range(8): x = -11.9 + k * 3.4; cyl(M, x, 4, 6, 17, .68, C, n, .58)
    bx(M, -13.5, 13.5, 0, 5, 17, 20, C); gable(M, -13.5, 13.5, 0, 5, 20, 4.6, .4, Cd, C)
    for k in range(7): bx(M, -12 - k * .3, 12 + k * .3, 5, 6 + k * 1.1, -2, 5.2 - k * .8, Cd, skip=('b',))
    return M


def banco(lod):
    """The bank on the corner: a chamfered, rusticated front, giant orders, the clock over it."""
    M = K.Mesh(f'banco-{lod}'); C, Cd = '#d8d0c0', '#bdb4a2'
    for s in (-1, 1):
        P = [(0, -2), (s * 6, 0), (s * 46, -42), (s * 30, -56), (0, -30)]; q = P if s < 0 else P[::-1]
        for k in range(5): a, b = q[k], q[(k + 1) % 5]; M.quad((*a, -2), (*b, -2), (*b, 23), (*a, 23), C)
        M.face([(*p, 23) for p in q], SLATE); ux, uy = s * 40 / 58, -42 / 58; nx, ny = s * 42 / 58, 40 / 58
        for k in range(11 if lod < 2 else 5):
            t = (k + .5) * 58 / (11 if lod < 2 else 5); x, y = s * 6 + ux * t, uy * t
            for z, h in ((1.5, 3.4), (7.2, 5), (15, 4)): c = [(x + nx * .08 + ux * e * 1.15, y + ny * .08 + uy * e * 1.15, zz) for e, zz in ((-1, z), (1, z), (1, z + h), (-1, z + h))]; M.face(c, GLASS); M.face(c[::-1], GLASS)
        for z in (6, 13.6, 22): c = [(s * 6, 0), (s * 6 + nx * .6, ny * .6), (s * 46 + nx * .6, -42 + ny * .6), (s * 46, -42)]; [M.face([(*p, zz) for p in (c if o else c[::-1])], Cd) for zz, o in ((z, 1), (z + .9, 0), (z, 0), (z + .9, 1))]; M.face([(*c[1], z), (*c[2], z), (*c[2], z + .9), (*c[1], z + .9)][::1 if s < 0 else -1], Cd)
    bx(M, -6, 6, -4, 1.4, -2, 25, C, skip=('b',)); bx(M, -6.6, 6.6, -4.6, 2, 24, 25.4, Cd); arch(M, 0, 1.4, 0, 3.6, 6.4, '#4a4238', lod, .1, Cd)
    for x in (-4.6, 4.6): cyl(M, x, 1.9, 7, 21, .6, Cd, 7, .52)
    window(M, 0, 1.4, 9, 2.6, 5, lod, None, Cd); bx(M, -2.6, 2.6, -2, 1.4, 25.4, 30, C); n = 12; M.face([(math.cos(k / n * math.tau) * 1.6, 1.5, 27.7 + math.sin(k / n * math.tau) * 1.6) for k in range(n)][::-1], '#f4efe0'); cyl(M, 0, -.4, 30, 33, 1.2, GILT, 8, .6); return M


def quiosco(lod):
    M = K.Mesh(f'quiosco-{lod}'); g, gd = '#31463c', '#22332b'; R = random.Random(18); cyl(M, 0, 0, -.2, 2.5, 1.5, g, 8); cyl(M, 0, 0, 2.5, 2.7, 2.05, gd, 8); dome(M, 0, 0, 2.7, [(1.75, 0), (1.3, .5), (.5, .95), (.1, 1.2), (.04, 1.6)], g, 8)
    bx(M, -1.2, 1.2, 1.35, 1.75, .6, .9, gd)
    for k in range(8 if lod < 2 else 3): x = -1.15 + k * (2.3 / (8 if lod < 2 else 3)); [bx(M, x, x + .24, 1.4, 1.46, z, z + .36, R.choice(('#d8402e', '#f0e8d8', '#2f6f9a', '#e0b23a', '#f5f1e6'))) for z in (.95, 1.38, 1.8)]
    return M


def farolam(lod):
    """A Fernandina lamp post: a fluted iron foot, one square lantern."""
    M = K.Mesh(f'farolam-{lod}'); n = seg(lod, 8, 6, 4); g = '#26302c'; cyl(M, 0, 0, -.3, .9, .26, g, n, .16); cyl(M, 0, 0, .9, 1.05, .22, GILT if lod < 2 else g, n); cyl(M, 0, 0, 1.05, 4.0, .085, g, n, .06); bar(M, (-.35, 0, 3.4), (.35, 0, 3.4), .03, g, 4)
    cyl(M, 0, 0, 4.0, 4.7, .14, '#f8e3ac', 4, .3); cyl(M, 0, 0, 4.7, 5.05, .36, g, 4, .1); cyl(M, 0, 0, 5.05, 5.3, .05, GILT, 4, .02); return M


def metro(lod):
    M = K.Mesh(f'metro-{lod}'); g = GRAN
    for s in (-1, 1): bx(M, s * 1.9 - .15, s * 1.9 + .15, -2.6, 2.4, -.3, 1.05, g, skip=('b',)); bx(M, s * 1.9 - .2, s * 1.9 + .2, -2.65, 2.45, 1.05, 1.15, GRAN_D)
    bx(M, -1.9, 1.9, -2.75, -2.45, -.3, 1.05, g, skip=('b',)); M.quad((-1.75, -2.4, .03), (1.75, -2.4, .03), (1.75, 2.3, .03), (-1.75, 2.3, .03), '#2a2c2e')
    bar(M, (-1.9, 2.4, 0), (-1.9, 2.4, 3.6), .06, IRON, 5); bar(M, (1.9, 2.4, 0), (1.9, 2.4, 3.6), .06, IRON, 5); bar(M, (-1.9, 2.4, 3.5), (1.9, 2.4, 3.5), .06, IRON, 5)
    for r, c, y in ((1.0, '#c8283a', 2.44), (.72, WHITE, 2.47), ): q = [(0, y, 3.5 - r * .62), (r, y, 3.5), (0, y, 3.5 + r * .62), (-r, y, 3.5)]; M.face(q[::-1], c); M.face([(a, 4.8 - b, c_) for a, b, c_ in q], c)
    bx(M, -.62, .62, 2.48, 2.5, 3.38, 3.62, '#2f5fa0'); return M


def terraza(lod):
    M = K.Mesh(f'terraza-{lod}')
    for x in (-3.2, 3.2): umbrella(M, x, 0, 2.6, 1.8, '#e9dcc0', lod)
    for x, y in ((-4, .6), (-2.4, -.6), (2.4, .6), (4, -.6), (0, .1)):
        cyl(M, x, y, 0, .72, .04, IRON, 4); bx(M, x - .36, x + .36, y - .36, y + .36, .72, .76, '#c9cdcf')
        if lod < 2: [chair(M, x + s * .68, y, s, '#b8bcbe') for s in (-1, 1)]
    return M


def taxi(lod):
    """A white city cab, one diagonal red band on the door."""
    M = coche(lod, '#f2f1ec'); M.name = f'taxi-{lod}'; w = .8
    for s in (-1, 1): q = [(s * (w + .02), y, z) for y, z in ((.0, .45), (.3, .45), (.06, .98), (-.24, .98))]; M.face(q, '#c8283a'); M.face(q[::-1], '#c8283a')
    bx(M, -.22, .22, -.3, -.1, 1.47, 1.6, '#3f9a5a'); return M


def coche(lod, col='#c9b184'):
    M = K.Mesh(f'coche-{lod}'); w = .8; n = seg(lod, 12, 8, 6)
    side = [(-2.0, .4), (-2.05, .78), (-1.95, .95), (-1.25, 1.02), (-.85, 1.42), (.2, 1.47), (.75, 1.03), (1.85, .92), (2.05, .7), (2.02, .4)]
    for s in (-1, 1): q = [(s * w, y, z) for y, z in side]; M.face(q if s < 0 else q[::-1], col)
    for k, ((a, b), (c, d)) in enumerate(zip(side, side[1:])): M.quad((w, a, b), (w, c, d), (-w, c, d), (-w, a, b), GLASS if k in (3, 5) else col)
    for s in (-1, 1):
        for P in ((( -1.12, 1.03), (-.78, 1.36), (-.35, 1.39), (-.35, 1.02)), ((-.27, 1.02), (-.27, 1.39), (.17, 1.41), (.6, 1.03))): q = [(s * (w + .012), y, z) for y, z in P]; M.face(q if s < 0 else q[::-1], GLASS)
        for y in (-1.3, 1.35): tyre(M, s * (w - .06), y, .31, .31, .1, n)
        cyl(M, s * .58, 2.02, .66, .84, .1, '#f4efd8', 6)
    bx(M, -w, w, 2.0, 2.12, .36, .5, '#d5d8da'); bx(M, -w, w, -2.12, -2.0, .36, .5, '#d5d8da'); return M


def cocheb(lod): M = coche(lod, '#5f7f8c'); M.name = f'cocheb-{lod}'; return M


def furgo(lod):
    M = K.Mesh(f'furgo-{lod}'); c = '#e6e1d4'; n = seg(lod, 12, 8, 6); w, H = .95, 2.05; P = [(1.5, H), (1.95, 1.3), (2.2, 1.12), (2.25, .42)]
    bx(M, -w, w, -2.2, 1.5, .42, H, c); bx(M, -w - .01, w + .01, -2.21, 1.5, .42, .85, '#8c3a30')
    for k, ((a, b), (d, e)) in enumerate(zip(P, P[1:])): M.quad((w, a, b), (w, d, e), (-w, d, e), (-w, a, b), GLASS if k == 0 else c)
    for s in (-1, 1): q = [(s * w, 1.5, .42), *[(s * w, a, b) for a, b in P]]; M.face(q if s < 0 else q[::-1], c); bx(M, s * w, s * (w + .03), .7, 1.5, 1.2, 1.8, GLASS); [tyre(M, s * (w - .08), y, .34, .34, .1, n) for y in (-1.45, 1.5)]; cyl(M, s * .62, 2.2, .8, 1.0, .12, '#f4efd8', 6)
    bx(M, -w, w, 2.2, 2.3, .38, .5, '#8d9294'); return M


PARKED = [coche, cocheb, furgo]
KITS = {
    'vasco': [caserio, iglesia, guadalupe, torreon, almiar, pescador, pescadorb, pescadorc, fronton, traineras, pintxos, barandilla, farola, kursaal, ovejas, pottokas],
    'calobra': [lapiaz, aguja, llaut, chiringuito, torre, cabras, barcoll, autocar, mojon, nus],
    'angliru': [horreo, cabana, caseria, sidreria, fuente, vacas, capilla, salto, torreon],
    'madrid': [cibeles, neptuno, palacio, puerta, metropolis, telefonica, capitol, prado, atocha, colon, bandera, biblioteca, quiosco, farolam, metro, terraza, taxi],
}


def main():
    for kit, fns in KITS.items():
        if sys.argv[1:] and kit not in sys.argv[1:]: continue
        assets = {f'es_{f.__name__}': tuple([f(l).obj()] for l in range(3)) for f in fns + PARKED}
        K.export_lods(f'models/espana/{kit}.json', assets, scale=50, note=f'The Spain row ({kit}) — tools/blender/espana/espana.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()
