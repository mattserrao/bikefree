"""The Italy slice's Blender kit (models/italia/kit.json). [italy, 15 Dec 2026]

Built with kitlib (tools/blender/osnabrueck/kitlib.py: Z up, metres, real scale, vertex colours, three explicit LODs) and
placed by the scenes ("kits", "place": tools/italy_scenes.py). Origin: the foot's centre on the ground; the front faces +Y.

  Landmarks    it_mangia     Siena's Palazzo Pubblico and the Torre del Mangia (brick; the travertine crown; 87 m to the top)
               it_porta      a city gate after the Porta Fontebranda: a brick arch over the road (8 m clear), merlons
               it_ghisallo   the Madonna del Ghisallo: the three-arched porch, the small stone church, its square bell tower
               it_ciclista   a monument to the cyclists beside it: two riders in bronze on a granite plinth (an invented composition)
               it_rifugio    a Dolomite refuge after the Rifugio Auronzo's type: stone base, white walls, red shutters, steel roof
               it_chiesa     a Riviera church: a painted Baroque front, a tall campanile with a tiled cupola
               it_villa      a Lario villa: three storeys in ochre, a loggia, a hip roof, a balustraded terrace
  Country      it_serra      a flower grower's glasshouse (the Sanremo hills)
               it_vigna      12 × 12 m of vineyard: five rows on posts and wires
               it_muretto    6 m of dry-stone wall           it_staccionata  6 m of split-larch fence
               it_edicola    a wayside shrine                it_croce        a wooden crucifix under its little roof
               it_malga      a larch hay barn                it_fontana      a stone trough with a spout
  Street       it_vespa, it_ape (a three-wheeled van), it_utilitaria (a small parked car), it_tavolini (a bar's tables and
               umbrellas), it_vaso (terracotta lemon pots), it_panchina, it_lampione (a cast-iron street lamp)
  The shore    it_gozzo (a wooden fishing boat), it_ombrelloni (two rows of beach umbrellas and loungers), it_cabine

    python3 tools/blender/italia/italia.py        (a Python with the Blender module: pip install bpy)
"""
import random
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'osnabrueck'))
import kitlib as K

K.reset(2026)
BRICK, BRICK_D, TRAV, TRAV_D, TILE, TILE_D = '#a8705a', '#8f5c48', '#ddd2bb', '#c5b89e', '#a95f45', '#93503a'
STONE, STONE_D, GLASS, DARK, IRON = '#b3ab9b', '#98907f', '#34454f', '#26221f', '#2a2c2e'
LARCH, LARCH_D, WHITE, RED, GREEN, BRONZE = '#7c5436', '#5f3f29', '#f1ede2', '#9a2f27', '#2f5a43', '#5d5338'


def bx(M, x0, x1, y0, y1, z0, z1, col, skip=()):
    a, b = min(x0, x1), max(x0, x1); c, d = min(y0, y1), max(y0, y1); e, f = min(z0, z1), max(z0, z1)
    if 'b' not in skip: M.quad((a, c, e), (a, d, e), (b, d, e), (b, c, e), col)
    if 't' not in skip: M.quad((a, c, f), (b, c, f), (b, d, f), (a, d, f), col)
    if 's' not in skip: M.quad((a, c, e), (b, c, e), (b, c, f), (a, c, f), col)
    if 'n' not in skip: M.quad((b, d, e), (a, d, e), (a, d, f), (b, d, f), col)
    if 'w' not in skip: M.quad((a, d, e), (a, c, e), (a, c, f), (a, d, f), col)
    if 'e' not in skip: M.quad((b, c, e), (b, d, e), (b, d, f), (b, c, f), col)


def cyl(M, x, y, z0, z1, r, col, seg=8, r1=None):
    r1 = r if r1 is None else r1
    p = [(math.cos(k / seg * math.tau), math.sin(k / seg * math.tau)) for k in range(seg)]
    for k in range(seg):
        (a, b), (c, d) = p[k], p[(k + 1) % seg]
        if r1 > .001: M.quad((x + a * r, y + b * r, z0), (x + c * r, y + d * r, z0), (x + c * r1, y + d * r1, z1), (x + a * r1, y + b * r1, z1), col)
        else: M.face([(x + a * r, y + b * r, z0), (x + c * r, y + d * r, z0), (x, y, z1)], col)
    if r1 > .001: M.face([(x + a * r1, y + b * r1, z1) for a, b in p], col)


def bar(M, a, b, r, col, seg=5):
    """A round bar between two points."""
    ax, ay, az = a; d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)) or 1; d = [v / L for v in d]
    u = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
    e1 = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); n = math.sqrt(sum(v * v for v in e1)); e1 = [v / n for v in e1]
    e2 = (d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0])
    P = [[c + (math.cos(k / seg * math.tau) * e1[i] + math.sin(k / seg * math.tau) * e2[i]) * r for i, c in enumerate(a)] for k in range(seg)]
    Q = [[p[i] + d[i] * L for i in range(3)] for p in P]
    for k in range(seg): M.quad(P[k], P[(k + 1) % seg], Q[(k + 1) % seg], Q[k], col)


def wheel(M, x, y, z, r, col=DARK, seg=12, w=.05, axis='x'):
    for k in range(seg):
        a, b = k / seg * math.tau, (k + 1) / seg * math.tau
        p = (x, y + math.cos(a) * r, z + math.sin(a) * r) if axis == 'x' else (x + math.cos(a) * r, y, z + math.sin(a) * r)
        q = (x, y + math.cos(b) * r, z + math.sin(b) * r) if axis == 'x' else (x + math.cos(b) * r, y, z + math.sin(b) * r)
        bar(M, p, q, w, col, 4)


def gable(M, x0, x1, y0, y1, z, rise, over, col, wall=None, along='y'):
    """A pitched roof; ridge along y (or x), the gable walls filled in `wall`."""
    t = .18
    if along == 'y':
        m = (x0 + x1) / 2; s = rise / ((x1 - x0) / 2)
        for sx, xe in ((-1, x0 - over), (1, x1 + over)):
            ze = z - over * s
            P = [(xe, y0 - over, ze), (m, y0 - over, z + rise), (m, y1 + over, z + rise), (xe, y1 + over, ze)]
            if sx > 0: P = P[::-1]
            M.face([(a, b, c + t) for a, b, c in P], col); M.face([p for p in reversed(P)], TILE_D if col == TILE else LARCH_D)
        if wall:
            M.face([(x1, y1, z), (x0, y1, z), (m, y1, z + rise)], wall); M.face([(x0, y0, z), (x1, y0, z), (m, y0, z + rise)], wall)
    else:
        m = (y0 + y1) / 2; s = rise / ((y1 - y0) / 2)
        for sy, ye in ((-1, y0 - over), (1, y1 + over)):
            ze = z - over * s
            P = [(x0 - over, ye, ze), (x1 + over, ye, ze), (x1 + over, m, z + rise), (x0 - over, m, z + rise)]
            if sy > 0: P = P[::-1]
            M.face([(a, b, c + t) for a, b, c in P], col); M.face([p for p in reversed(P)], TILE_D if col == TILE else LARCH_D)
        if wall:
            M.face([(x0, y1, z), (x0, y0, z), (x0, m, z + rise)], wall); M.face([(x1, y0, z), (x1, y1, z), (x1, m, z + rise)], wall)


def hip(M, x0, x1, y0, y1, z, rise, over, col):
    a, b, c, d = x0 - over, x1 + over, y0 - over, y1 + over
    w, l = b - a, d - c; k = min(w, l) / 2
    if w >= l: r0, r1 = (a + k, (c + d) / 2, z + rise), (b - k, (c + d) / 2, z + rise)
    else: r0, r1 = ((a + b) / 2, c + k, z + rise), ((a + b) / 2, d - k, z + rise)
    A, B, C, D = (a, c, z), (b, c, z), (b, d, z), (a, d, z)
    if w >= l:
        M.face([A, B, r1, r0], col); M.face([C, D, r0, r1], col); M.face([B, C, r1], col); M.face([D, A, r0], col)
    else:
        M.face([B, C, r1, r0], col); M.face([D, A, r0, r1], col); M.face([A, B, r0], col); M.face([C, D, r1], col)
    M.face([D, C, B, A], TILE_D)


def arch(M, x, Y, z, w, h, col, lod, d=.06, frame=None):
    """A round-headed opening drawn on a wall facing +Y (glass or shade set proud by d), its surround behind it."""
    n = 2 if lod >= 2 else 6; r = w / 2
    ring = lambda rr, hh: [(x + rr, 0, z), *[(x + math.cos(t / n * math.pi) * rr, 0, hh + math.sin(t / n * math.pi) * rr) for t in range(n + 1)], (x - rr, 0, z)]
    if frame and lod < 2: M.face([(a, Y + d * .5, c) for a, _, c in ring(r + .18, z + h - r)][::-1], frame)
    M.face([(a, Y + d, c) for a, _, c in ring(r, z + h - r)][::-1], col)


def window(M, x, Y, z, w, h, lod, shut=None, frame=WHITE):
    bx(M, x - w / 2 - .08, x + w / 2 + .08, Y, Y + .04, z - .08, z + h + .08, frame, skip=('b', 's'))
    bx(M, x - w / 2, x + w / 2, Y + .03, Y + .06, z, z + h, GLASS, skip=('b', 's'))
    if shut and lod < 2:
        for s in (-1, 1): bx(M, x + s * (w / 2 + .05), x + s * (w / 2 + .05 + w * .48), Y, Y + .09, z, z + h, shut, skip=('s',))


def merlons(M, x0, x1, y0, y1, z, col, step=2.0, h=1.3, t=.6):
    for (a, b, horiz, at) in ((x0, x1, 1, y0), (x0, x1, 1, y1), (y0, y1, 0, x0), (y0, y1, 0, x1)):
        n = max(2, round((b - a) / step))
        for k in range(n):
            u = a + (k + .5) * (b - a) / n; w = (b - a) / n * .3
            if horiz: bx(M, u - w, u + w, at - t / 2, at + t / 2, z, z + h, col, skip=('b',))
            else: bx(M, at - t / 2, at + t / 2, u - w, u + w, z, z + h, col, skip=('b',))


# ------------------------------------------------------------------ landmarks
def mangia(lod):
    M = K.Mesh(f'mangia-{lod}'); Y = 9.0
    # the palace: a four-storey middle and two lower wings, stone at street level, brick above
    for x0, x1, H in ((-11, 11, 27), (-29, -11, 20), (11, 29, 20)):
        bx(M, x0, x1, -Y, Y, -4, 6, TRAV, skip=('b',)); bx(M, x0, x1, -Y, Y, 6, H, BRICK, skip=('b',))
        bx(M, x0 - .25, x1 + .25, -Y - .25, Y + .25, H - 1.0, H - .3, TRAV_D)
        if lod < 2: merlons(M, x0, x1, -Y, Y, H, BRICK, 2.2, 1.5)
        n = round((x1 - x0) / 4.6)
        for k in range(n):
            x = x0 + (k + .5) * (x1 - x0) / n
            arch(M, x, Y, .2, 2.5, 4.9, DARK, lod, .05, TRAV_D)
            for z in (8.2, 14.0, *((20.4,) if H > 22 else ())):
                arch(M, x, Y, z, 2.7, 4.0, TRAV, lod, .05)
                if lod < 2:
                    for s in (-.85, 0, .85): arch(M, x + s, Y, z + .1, .62, 2.6, GLASS, lod, .1)
    if lod < 2:
        for s in (-1, 1):
            for k in range(3):
                yy = -Y + (k + .5) * 2 * Y / 3
                for z in (8.2, 14.0): bx(M, s * 29 - .06, s * 29 + .06, yy - 1.15, yy + 1.15, z, z + 3.6, TRAV); bx(M, s * 29 - .1, s * 29 + .1, yy - .8, yy + .8, z + .1, z + 3.0, GLASS)
    # the tower: on the left wing's outer corner seen from the square; a plain brick shaft, the corbelled stone crown, the bell
    tx, ty, r = 25.4, Y - 3.6, 3.5
    bx(M, tx - r, tx + r, ty - r, ty + r, -4, 66, BRICK, skip=('b',))
    if lod < 2:
        for z in (24, 33, 42, 51, 60): bx(M, tx - .35, tx + .35, ty + r, ty + r + .05, z, z + 1.7, DARK)
        for z in (30, 48): bx(M, tx - r - .04, tx + r + .04, ty - r - .04, ty + r + .04, z, z + .3, BRICK_D)
    for k, (z, o) in enumerate(((66, .3), (67, .7), (68, 1.1))): bx(M, tx - r - o, tx + r + o, ty - r - o, ty + r + o, z, z + 1, TRAV)
    bx(M, tx - r - 1.2, tx + r + 1.2, ty - r - 1.2, ty + r + 1.2, 69, 74.5, TRAV)
    for s in (-2.7, 0, 2.7): arch(M, tx + s, ty + r + 1.2, 69.6, 1.7, 3.6, TRAV_D, lod, .04)
    merlons(M, tx - r - 1.2, tx + r + 1.2, ty - r - 1.2, ty + r + 1.2, 74.5, TRAV, 2.2, 1.6)
    bx(M, tx - 2.1, tx + 2.1, ty - 2.1, ty + 2.1, 74.5, 82, TRAV)
    for s in (1,): arch(M, tx, ty + 2.1, 75.2, 2.5, 5.2, DARK, lod, .05)
    merlons(M, tx - 2.1, tx + 2.1, ty - 2.1, ty + 2.1, 82, TRAV, 1.6, 1.2, .4)
    if lod < 2:
        for a in range(4): bar(M, (tx + (1 if a & 1 else -1) * 1.2, ty + (1 if a & 2 else -1) * 1.2, 82), (tx, ty, 86.5), .09, IRON)
        cyl(M, tx, ty, 83.3, 85, .85, BRONZE, 10, .4)
    # the clock on the shaft over the palace, the chapel at the tower's foot
    M.face([(tx + math.cos(k / 14 * math.tau) * 1.7, ty + r + .08, 21.5 + math.sin(k / 14 * math.tau) * 1.7) for k in range(14)], TRAV)
    if lod < 2: bx(M, tx - .06, tx + .06, ty + r + .1, ty + r + .14, 21.5, 22.8, DARK); bx(M, tx, tx + .9, ty + r + .1, ty + r + .14, 21.44, 21.56, DARK)
    for sx in (-3.2, 3.2):
        for yy in (Y + .4, Y + 4.2): bx(M, tx + sx - .45, tx + sx + .45, yy, yy + .9, -2, 7, TRAV)
    bx(M, tx - 3.9, tx + 3.9, Y, Y + 5.4, 7, 8.4, TRAV); hip(M, tx - 3.9, tx + 3.9, Y, Y + 5.4, 8.4, 1.2, .2, TILE)
    return M


def cime(lod):
    """The three towers over the refuge (and the needle between them): sheer pale rock on banded ledges, snow in the cracks. Heights
    are metres above the sea less 2380; the middle tower stands at the origin, north is +Y."""
    M = K.Mesh(f'cime-{lod}'); R = random.Random(2999)
    pale, warm, grey, dark, snow = '#cfc2a8', '#c9ad80', '#b0a794', '#8f8776', '#eef2f3'
    for cx, cy, rx, ry, H in ((0, 0, 150, 118, 619), (-330, -8, 138, 120, 593), (262, -78, 74, 66, 477), (168, -60, 34, 34, 412)):
        n = 16 if rx > 100 else 11; ph = R.random() * 6
        base = [(math.cos(k / n * math.tau + ph) * rx * R.uniform(.84, 1.14), math.sin(k / n * math.tau + ph) * ry * R.uniform(.84, 1.14)) for k in range(n)]
        # (bands: a broad foot, then walls standing nearly straight with narrow ledges; the top breaks up into teeth)
        lv = [(0, 1.5), (H * .16, 1.22), (H * .3, 1.08), (H * .315, 1.0), (H * .52, .93), (H * .535, .84), (H * .72, .78), (H * .735, .68), (H * .88, .6), (H * .89, .48), (H, .26)]
        rings = []
        for i, (z, s) in enumerate(lv):
            j = 9 if i in (3, 5, 7, 9) else 5
            top = i == len(lv) - 1
            rings.append([(cx + x * s + R.uniform(-j, j), cy + y * s + R.uniform(-j, j), z + (R.uniform(-H * .07, H * .02) if top else R.uniform(-5, 5) if i else 0)) for x, y in base])
        for i in range(len(lv) - 1):
            ledge = i in (2, 4, 6, 8)
            for k in range(n):
                a, b, c, d = rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]
                north = (a[1] + b[1]) / 2 - cy > 0
                col = (snow if R.random() < .5 else pale) if ledge else grey if i == 0 else R.choice((warm, warm, pale, grey) if not north else (warm, grey, dark, grey))
                # two columns a face, split by a crack set back into the wall
                if ledge or i == 0: M.quad(a, b, c, d, col); continue
                m0 = [(a[t] + b[t]) / 2 for t in range(3)]; m1 = [(c[t] + d[t]) / 2 for t in range(3)]
                for m in (m0, m1): m[0] += (cx - m[0]) * .07; m[1] += (cy - m[1]) * .07
                M.quad(a, tuple(m0), tuple(m1), d, col); M.quad(tuple(m0), b, c, tuple(m1), R.choice((pale, warm, grey)) if R.random() > .12 else dark)
        M.face(rings[-1], pale)
    return M


def porta(lod):
    M = K.Mesh(f'porta-{lod}'); W, H, D, r = 8.6, 12.5, 4.0, 4.3
    for s in (-1, 1): bx(M, s * r, s * 11, -D / 2, D / 2, -2, H, BRICK, skip=('b',))
    n = 4 if lod == 2 else 10
    spr = 4.4
    pt = [(math.cos(k / n * math.pi) * r, spr + math.sin(k / n * math.pi) * r * .78) for k in range(n + 1)]
    for (a, b), (c, d) in zip(pt, pt[1:]):
        for y, f in ((D / 2, 1), (-D / 2, -1)):
            q = [(a, y, b), (a, y, H), (c, y, H), (c, y, d)]; M.face(q[::-1] if f > 0 else q, BRICK)
        M.quad((a, -D / 2, b), (c, -D / 2, d), (c, D / 2, d), (a, D / 2, b), BRICK_D)
        if lod < 2:
            for y, f in ((D / 2 + .06, 1), (-D / 2 - .06, -1)):
                k2 = 1.1; q = [(a, y, b), (a * k2, y, spr + (b - spr) * k2), (c * k2, y, spr + (d - spr) * k2), (c, y, d)]; M.face(q[::-1] if f > 0 else q, TRAV)
    for s in (-1, 1): bx(M, s * r, s * (r + .05), -D / 2, D / 2, -2, spr, TRAV_D)
    bx(M, -r, r, -D / 2, D / 2, H - .01, H, BRICK_D); bx(M, -11.15, 11.15, -D / 2 - .15, D / 2 + .15, H - 1.1, H - .7, TRAV)
    merlons(M, -11, 11, -D / 2 + .3, D / 2 - .3, H, BRICK, 1.9, 1.4, .55)
    for s in (-1, 1): bx(M, s * 11, s * 26, -.9, .9, -3, 7.5, BRICK, skip=('b',))     # the town wall running off
    if lod < 2: bx(M, -1.0, 1.0, D / 2, D / 2 + .1, 9.1, 11, TRAV); bx(M, -.6, .6, D / 2 + .1, D / 2 + .15, 9.4, 10.7, DARK)
    return M


def ghisallo(lod):
    M = K.Mesh(f'ghisallo-{lod}'); W, D, H = 8.2, 14.0, 6.2
    bx(M, -W / 2 - .3, W / 2 + .3, -D / 2 - .3, D / 2 + 3.6, -2.5, .15, STONE_D)
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .1, H, '#d8ccb2', skip=('b',)); gable(M, -W / 2, W / 2, -D / 2, D / 2, H, 2.7, .5, '#8d7a69', '#d8ccb2')
    # the porch: three round arches on stone columns under a lean-to roof
    y0, y1 = D / 2, D / 2 + 3.2
    for x in (-3.9, -1.35, 1.35, 3.9): cyl(M, x, y1 - .25, .15, 3.1, .2, STONE, 5 if lod else 10)
    n = 3 if lod else 8
    for x0, x1 in ((-3.9, -1.35), (-1.35, 1.35), (1.35, 3.9)):
        c, r = (x0 + x1) / 2, (x1 - x0) / 2 - .12
        P = [(c + math.cos(k / n * math.pi) * r, 3.1 + math.sin(k / n * math.pi) * r * .85) for k in range(n + 1)]
        for (a, b), (d, e) in zip(P, P[1:]):
            M.face([(d, y1, e), (d, y1, 4.6), (a, y1, 4.6), (a, y1, b)], '#e3d8bf'); M.face([(a, y1 - .4, b), (a, y1 - .4, 4.6), (d, y1 - .4, 4.6), (d, y1 - .4, e)], '#cfc3a8')
            M.quad((a, y1 - .4, b), (d, y1 - .4, e), (d, y1, e), (a, y1, b), '#cfc3a8')
    M.quad((-4.5, y0, 5.7), (4.5, y0, 5.7), (4.5, y1 + .35, 4.55), (-4.5, y1 + .35, 4.55), '#8d7a69'); M.quad((-4.5, y1 + .35, 4.45), (4.5, y1 + .35, 4.45), (4.5, y0, 5.6), (-4.5, y0, 5.6), LARCH_D)
    arch(M, 0, D / 2, .15, 1.6, 3.0, LARCH_D, lod, .05, STONE)
    for s in (-1, 1): bx(M, s * 2.7 - .5, s * 2.7 + .5, D / 2, D / 2 + .05, 1.4, 2.8, GLASS)
    if lod < 2:
        arch(M, 0, D / 2, 6.6, .9, 1.2, GLASS, lod, .05, STONE)
        for k in range(3): bx(M, W / 2, W / 2 + .05, -4.5 + k * 4.2, -3.6 + k * 4.2, 3, 4.6, GLASS); bx(M, -W / 2 - .05, -W / 2, -4.5 + k * 4.2, -3.6 + k * 4.2, 3, 4.6, GLASS)
    # the bell tower at the back right: stone, a belfry, a pyramid roof and the cross
    tx, ty, s, th = W / 2 + 1.5, -D / 2 + 2.6, 1.55, 14.5
    bx(M, tx - s, tx + s, ty - s, ty + s, -2, th, STONE, skip=('b',))
    for sg in (1,): arch(M, tx, ty + s, th - 3.4, 1.3, 2.4, DARK, lod, .05, '#d8ccb2')
    bx(M, tx + s, tx + s + .05, ty - .65, ty + .65, th - 3.4, th - 1.2, DARK); bx(M, tx - s - .05, tx - s, ty - .65, ty + .65, th - 3.4, th - 1.2, DARK); bx(M, tx - s - .2, tx + s + .2, ty - s - .2, ty + s + .2, th, th + .3, '#d8ccb2')
    hip(M, tx - s, tx + s, ty - s, ty + s, th + .3, 2.8, .25, '#8d7a69'); bx(M, tx - .05, tx + .05, ty - .05, ty + .05, th + 3, th + 4.5, IRON); bx(M, tx - .4, tx + .4, ty - .05, ty + .05, th + 3.8, th + 3.92, IRON)
    return M


def rider(M, x, y, z, lod, up=True):
    """A bronze rider on a bicycle heading +X."""
    for d in (-.5, .5): wheel(M, x + d, y, z + .35, .33, BRONZE, 10 if lod else 14, .03, axis='y')
    bar(M, (x - .5, y, z + .35), (x - .18, y, z + .95), .03, BRONZE); bar(M, (x - .15, y, z + .85), (x + .38, y, z + .88), .03, BRONZE); bar(M, (x + .5, y, z + .35), (x + .38, y, z + 1.0), .03, BRONZE); bar(M, (x - .05, y, z + .3), (x + .38, y, z + .85), .03, BRONZE)
    bar(M, (x - .18, y, z + 1.0), (x + .12, y, z + 1.55), .16, BRONZE, 7); cyl(M, x + .26, y, z + 1.58, z + 1.84, .11, BRONZE, 8)
    for s in (-1, 1):
        bar(M, (x - .16, y + s * .1, z + 1.0), (x + .22, y + s * .12, z + .72), .075, BRONZE); bar(M, (x + .22, y + s * .12, z + .72), (x + (.02 if s > 0 else -.1), y + s * .1, z + (.18 if s > 0 else .42)), .055, BRONZE)
        if up and s > 0: bar(M, (x + .12, y + .16, z + 1.5), (x + .3, y + .34, z + 2.15), .05, BRONZE)
        else: bar(M, (x + .12, y + s * .16, z + 1.48), (x + .42, y + s * .18, z + 1.06), .05, BRONZE)


def ciclista(lod):
    M = K.Mesh(f'ciclista-{lod}')
    bx(M, -2.0, 2.0, -.9, .9, -1, .9, STONE, skip=('b',)); bx(M, -1.6, 1.6, -.6, .6, .9, 1.7, STONE_D); bx(M, -2.2, 2.2, -1.1, 1.1, -1, .15, STONE_D)
    rider(M, .35, .28, 1.7, lod, True); rider(M, -.45, -.32, 1.7, lod, False)
    if lod < 2: bx(M, -.9, .9, .9, .93, .25, .7, BRONZE)
    return M


def rifugio(lod):
    M = K.Mesh(f'rifugio-{lod}'); W, D, H = 34.0, 13.0, 11.5
    bx(M, -W / 2 - .2, W / 2 + .2, -D / 2 - .2, D / 2 + .2, -5, 3.1, STONE, skip=('b',)); bx(M, -W / 2, W / 2, -D / 2, D / 2, 3.1, H, WHITE, skip=('b',))
    gable(M, -W / 2, W / 2, -D / 2, D / 2, H, 4.4, 1.0, '#6f7478', LARCH, along='x')
    for r, z in enumerate((.9, 4.3, 7.2, 9.7)):
        for k in range(10):
            x = -W / 2 + 2 + k * (W - 4) / 9
            if r == 0 and k in (4, 5): continue
            hh = 1.5 if r < 3 else 1.1
            window(M, x, D / 2 + (.2 if r == 0 else 0), z, 1.05, hh, lod, RED)
            if lod < 2: bx(M, x - .5, x + .5, -D / 2 - .05, -D / 2, z, z + hh, GLASS)
    bx(M, -1.7, 1.7, D / 2 + .2, D / 2 + .28, 0, 2.5, LARCH_D)
    bx(M, -5, 5, D / 2, D / 2 + 2.2, 3.1, 3.3, LARCH)                     # the porch roof / balcony
    for x in (-4.8, 4.8): bx(M, x - .12, x + .12, D / 2 + 1.9, D / 2 + 2.1, 0, 3.1, LARCH_D)
    if lod < 2:
        for k in range(26): x = -5 + k * .4; bx(M, x - .04, x + .04, D / 2 + 2.1, D / 2 + 2.16, 3.3, 4.2, LARCH)
        bx(M, -5, 5, D / 2 + 2.06, D / 2 + 2.2, 4.2, 4.32, LARCH_D)
    for k in range(5 if lod < 2 else 3): x = -12 + k * (6 if lod < 2 else 12); bx(M, x - .9, x + .9, D / 2 - 3.4, D / 2 - .6, H + .5, H + 2.5, WHITE); M.quad((x - 1.1, D / 2 - .4, H + 2.4), (x + 1.1, D / 2 - .4, H + 2.4), (x + 1.1, D / 2 - 4.2, H + 3.2), (x - 1.1, D / 2 - 4.2, H + 3.2), '#6f7478'); bx(M, x - .45, x + .45, D / 2 - .6, D / 2 - .55, H + .9, H + 2.1, GLASS)
    for x in (-9, 8): bx(M, x - .5, x + .5, -.5, .5, H + 3, H + 6, STONE_D)
    bx(M, W / 2 + .5, W / 2 + 10, -4, 4, -5, 3.4, STONE, skip=('b',)); bx(M, W / 2 + .3, W / 2 + 10.3, -4.3, 4.3, 3.4, 3.7, '#6f7478')    # the annexe
    cyl(M, -W / 2 - 4, D / 2 + 3, -1, 9, .07, '#c9ccd0', 6); bx(M, -W / 2 - 3.95, -W / 2 - 3.2, D / 2 + 2.98, D / 2 + 3.02, 7.3, 8.8, '#2d8a4a'); bx(M, -W / 2 - 3.2, -W / 2 - 2.45, D / 2 + 2.98, D / 2 + 3.02, 7.3, 8.8, WHITE); bx(M, -W / 2 - 2.45, -W / 2 - 1.7, D / 2 + 2.98, D / 2 + 3.02, 7.3, 8.8, '#c8342c')
    return M


def chiesa(lod):
    M = K.Mesh(f'chiesa-{lod}'); W, D, H = 14.0, 28.0, 12.5
    base, cream, pink = STONE, '#f2e2bf', '#e6ab86'
    bx(M, -W / 2 - .3, W / 2 + .3, -D / 2 - .3, D / 2 + .4, -3, .4, base); bx(M, -W / 2, W / 2, -D / 2, D / 2, .4, H, pink, skip=('b',)); gable(M, -W / 2, W / 2, -D / 2, D / 2 - .4, H, 3.4, .4, TILE, pink)
    Y = D / 2
    M.face([(W / 2, Y + .02, H), (W / 2 * .55, Y + .02, H + 3.4), (0, Y + .02, H + 5), (-W / 2 * .55, Y + .02, H + 3.4), (-W / 2, Y + .02, H)][::-1], cream)
    M.face([(-W / 2, Y - .4, H), (-W / 2 * .55, Y - .4, H + 3.4), (0, Y - .4, H + 5), (W / 2 * .55, Y - .4, H + 3.4), (W / 2, Y - .4, H)][::-1], cream)
    for x in (-6.5, -3.3, 3.3, 6.5): bx(M, x - .45, x + .45, Y, Y + .3, .4, H, cream)
    for z in (7.1, H - .2): bx(M, -W / 2 - .2, W / 2 + .2, Y, Y + .5, z, z + .55, cream)
    arch(M, 0, Y, .4, 2.5, 4.9, LARCH_D, lod, .08, cream); arch(M, 0, Y, 8.1, 1.9, 3.1, GLASS, lod, .08, cream)
    for s in (-1, 1): arch(M, s * 4.9, Y, 1.6, 1.3, 3.2, '#d7c49a', lod, .06, cream)
    for k in range(4):
        for s in (-1, 1): bx(M, s * W / 2, s * (W / 2 + .05), -10 + k * 5.6, -8.6 + k * 5.6, 6, 9, GLASS)
    tx, ty, s, th = W / 2 + 2.4, -D / 2 + 5, 2.1, 27.0
    bx(M, tx - s, tx + s, ty - s, ty + s, -3, th, '#efd3a6', skip=('b',))
    for z in (9, 17.5, 25.5): bx(M, tx - s - .22, tx + s + .22, ty - s - .22, ty + s + .22, z, z + .45, cream)
    for f in range(4):
        dx, dy = ((0, 1), (0, -1), (1, 0), (-1, 0))[f]
        if f == 0: arch(M, tx, ty + s, 19.4, 1.9, 4.2, DARK, lod, .05, cream)
        elif dx: bx(M, tx + dx * s, tx + dx * (s + .05), ty - .9, ty + .9, 19.4, 23.4, DARK)
    cyl(M, tx, ty, th, th + 1.6, 1.7, '#efd3a6', 6 if lod else 10); prof = ((1.95, 0), (1.9, .9), (1.4, 1.8), (.55, 2.4), (.35, 3.2))
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): cyl(M, tx, ty, th + 1.6 + z0, th + 1.6 + z1, r0, '#3f7a63', 6 if lod else 10, r1)
    bx(M, tx - .05, tx + .05, ty - .05, ty + .05, th + 4.7, th + 6.4, IRON); bx(M, tx - .45, tx + .45, ty - .05, ty + .05, th + 5.6, th + 5.72, IRON)
    for k in range(3): bx(M, -5 + k * .4, 5 - k * .4, Y + .4, Y + 3 - k * .7, -.6, .05 + k * .14, base)
    return M


def villa(lod):
    M = K.Mesh(f'villa-{lod}'); W, D, H = 20.0, 13.0, 12.6
    col, cream = '#e3bd7c', '#f3e9d2'
    bx(M, -W / 2 - 3, W / 2 + 3, -D / 2 - 1, D / 2 + 6, -5, 0, STONE, skip=('b',)); bx(M, -W / 2, W / 2, -D / 2, D / 2, 0, H, col, skip=('b',)); hip(M, -W / 2, W / 2, -D / 2, D / 2, H, 3.2, 1.0, TILE)
    for z in (4.3, 8.6, H - .5): bx(M, -W / 2 - .12, W / 2 + .12, -D / 2 - .12, D / 2 + .12, z, z + .3, cream)
    for r, z in enumerate((.9, 5.2, 9.4)):
        for k in range(7):
            x = -W / 2 + 1.8 + k * (W - 3.6) / 6
            if r == 0 and 2 <= k <= 4: continue
            window(M, x, D / 2, z, 1.1, (2.3, 2.4, 1.6)[r], lod, GREEN, cream)
            if lod < 2: bx(M, x - .55, x + .55, -D / 2 - .05, -D / 2, z, z + 2, GLASS)
        for k in range(4):
            for s in (-1, 1): bx(M, s * W / 2, s * (W / 2 + .05), -4.6 + k * 3.1, -3.5 + k * 3.1, z, z + 1.9, GLASS)
    for k in (-1, 0, 1): arch(M, k * 2.7, D / 2, 0, 2.0, 3.7, GLASS, lod, .06, cream)
    bx(M, -5, 5, D / 2, D / 2 + 1.6, 4.3, 4.55, cream)
    def balus(x0, x1, y, z):
        bx(M, x0, x1, y - .12, y + .12, z + .82, z + 1.0, cream)
        if lod < 2:
            for k in range(int((x1 - x0) / (.4 if lod == 0 else .9))): x = x0 + .2 + k * (.4 if lod == 0 else .9); cyl(M, x, y, z, z + .82, .08, cream, 5)
    balus(-5, 5, D / 2 + 1.5, 4.55); balus(-W / 2 - 3, W / 2 + 3, D / 2 + 5.9, 0)
    if lod < 2:
        for x in (-11, -5.5, 5.5, 11): bx(M, x - .3, x + .3, D / 2 + 5.6, D / 2 + 6.2, 0, 1.3, cream); cyl(M, x, D / 2 + 5.9, 1.3, 1.9, .28, TILE, 8, .42)
    return M


# ------------------------------------------------------------------ the country
def serra(lod):
    M = K.Mesh(f'serra-{lod}'); W, L, H, n = 8.0, 30.0, 2.6, (12, 6, 1)[lod]
    g, fr = '#b9d0d2', '#e9eceb'
    bx(M, -W / 2, W / 2, -L / 2, L / 2, -2.5, .5, '#cfc9bc', skip=('b',)); bx(M, -W / 2 + .05, W / 2 - .05, -L / 2 + .05, L / 2 - .05, .5, H, g, skip=('b', 't')); gable(M, -W / 2, W / 2, -L / 2, L / 2, H, 1.7, .12, '#c9dcde', g)
    for k in range(n + 1):
        y = -L / 2 + k * L / n
        for s in (-1, 1): bx(M, s * W / 2 - .04, s * W / 2 + .04, y - .04, y + .04, .5, H, fr); bar(M, (s * W / 2, y, H + .2), (0, y, H + 1.92), .04, fr, 4)
    bx(M, -.06, .06, -L / 2, L / 2, H + 1.85, H + 1.98, fr); bx(M, -.7, .7, L / 2, L / 2 + .05, 0, 2.2, fr)
    return M


def vigna(lod):
    M = K.Mesh(f'vigna-{lod}'); R = random.Random(5)
    for r in range(5):
        x = -4.8 + r * 2.4
        for k in range((4, 3, 2)[lod]): y = -6 + k * 12 / ((4, 3, 2)[lod] - 1); bx(M, x - .05, x + .05, y - .05, y + .05, -.4, 1.75, LARCH)
        if lod == 2: bx(M, x - .28, x + .28, -6, 6, .6, 1.55, '#6f8646'); continue
        n = 22 if lod == 0 else 9
        for k in range(n):
            y = -5.8 + (k + .5) * 11.6 / n; w = 11.6 / n * .62; h = .28 + R.random() * .22; c = ('#6f8646', '#7d9350', '#647b3e', '#8a9c54')[R.randrange(4)]
            bx(M, x - .16 - R.random() * .14, x + .16 + R.random() * .14, y - w, y + w, .72 - R.random() * .12, 1.12 + h, c, skip=('b',))
            if lod == 0 and k % 2 == 0: bar(M, (x, y, -.2), (x + (R.random() - .5) * .12, y, .8), .035, '#5a4636', 4)
        if lod == 0:
            for z in (.75, 1.2, 1.6): bx(M, x - .008, x + .008, -6, 6, z, z + .012, IRON)
    return M


def muretto(lod):
    M = K.Mesh(f'muretto-{lod}'); R = random.Random(9)
    cols = ('#a89878', '#9a8a6b', '#b5a585', '#8d7e62')
    if lod == 2: bx(M, -3.02, 3.02, -.25, .25, -.6, .8, cols[0]); return M
    rows, per = ((6, 15), (4, 8))[lod]
    for r in range(rows):
        x = -3.02 - (.2 if r % 2 else 0)
        while x < 3.0:
            w = 6 / per * (.7 + R.random() * .6); z = -.35 + r * 1.15 / rows; j = R.random() * .06
            bx(M, max(-3.02, x), min(3.02, x + w - .03), -.25 - j, .25 + j, z, z + 1.15 / rows - .015, cols[R.randrange(4)], skip=('b',) if r else ()); x += w
    return M


def staccionata(lod):
    M = K.Mesh(f'staccionata-{lod}')
    for k in range(3): bar(M, (-3 + k * 3, -.12, -.4), (-3 + k * 3, .02, 1.15), .07, LARCH_D, 4 if lod else 6)
    for z in (.45, .9): bar(M, (-3.05, 0, z), (3.05, .03, z + .04), .05, LARCH, 3 if lod else 5)
    if lod == 0: bar(M, (-3, .05, .3), (0, .05, .95), .04, LARCH, 5); bar(M, (0, .05, .3), (3, .05, .95), .04, LARCH, 5)
    return M


def edicola(lod):
    M = K.Mesh(f'edicola-{lod}')
    bx(M, -.75, .75, -.55, .55, -.6, 1.0, STONE); bx(M, -.65, .65, -.5, .45, 1.0, 2.6, '#f0e2c6'); arch(M, 0, .45, 1.15, .85, 1.25, '#5d87b0', lod, .03, STONE)
    cyl(M, 0, .52, 1.15, 1.85, .13, '#f4f2ec', 7, .07); cyl(M, 0, .52, 1.85, 2.02, .07, '#e8c9a8', 7); gable(M, -.65, .65, -.5, .45, 2.6, .45, .18, TILE, '#f0e2c6')
    if lod < 2:
        for x, c in ((-.42, '#c8342c'), (.42, '#f0c93a')): cyl(M, x, .5, 1.0, 1.16, .09, TILE, 6); cyl(M, x, .5, 1.16, 1.34, .13, c, 6, .07)
    return M


def croce(lod):
    M = K.Mesh(f'croce-{lod}')
    bx(M, -.08, .08, -.08, .08, -.5, 3.2, LARCH_D); bx(M, -.65, .65, -.06, .06, 2.2, 2.34, LARCH_D)
    M.quad((-.95, -.35, 2.75), (0, -.35, 3.45), (0, .5, 3.45), (-.95, .5, 2.75), LARCH); M.quad((0, -.35, 3.45), (.95, -.35, 2.75), (.95, .5, 2.75), (0, .5, 3.45), LARCH)
    M.quad((-.95, .5, 2.72), (0, .5, 3.42), (0, -.35, 3.42), (-.95, -.35, 2.72), LARCH_D); M.quad((0, .5, 3.42), (.95, .5, 2.72), (.95, -.35, 2.72), (0, -.35, 3.42), LARCH_D)
    if lod < 2: bar(M, (0, .12, 1.55), (0, .12, 2.3), .07, '#d8b894', 6); bar(M, (-.5, .12, 2.28), (.5, .12, 2.28), .035, '#d8b894', 5); cyl(M, 0, .12, 2.32, 2.5, .07, '#d8b894', 6)
    return M


def malga(lod):
    M = K.Mesh(f'malga-{lod}'); W, D = 8.0, 10.0
    bx(M, -W / 2, W / 2, -D / 2, D / 2, -2, 1.4, STONE, skip=('b',)); bx(M, -W / 2, W / 2, -D / 2, D / 2, 1.4, 4.4, LARCH, skip=('b',)); gable(M, -W / 2, W / 2, -D / 2, D / 2, 4.4, 2.3, .9, '#6d655c', LARCH)
    if lod < 2:
        for k in range(13): x = -W / 2 + .3 + k * .61; bx(M, x - .02, x + .02, D / 2, D / 2 + .03, 1.4, 4.4, LARCH_D)
    bx(M, -1.3, 1.3, D / 2, D / 2 + .08, 0, 2.7, LARCH_D)
    return M


def fontana(lod):
    M = K.Mesh(f'fontana-{lod}')
    for a in ((-1.2, 1.2, -.45, -.3), (-1.2, 1.2, .3, .45), (-1.2, -1.05, -.3, .3), (1.05, 1.2, -.3, .3)): bx(M, *a, -.3, .65, STONE)
    bx(M, -1.05, 1.05, -.3, .3, 0, .52, '#5f95a3', skip=('b',)); bx(M, -.2, .2, -.75, -.45, -.3, 1.5, STONE); hip(M, -.2, .2, -.75, -.45, 1.5, .25, .05, STONE_D); bar(M, (0, -.45, 1.05), (0, -.12, 1.0), .03, IRON)
    return M


# ------------------------------------------------------------------ the street
def vespa(lod):
    M = K.Mesh(f'vespa-{lod}'); c = '#9fc5b4'
    for y in (-.6, .62): wheel(M, 0, y, .22, .18, DARK, 8 if lod else 12, .06)
    bx(M, -.17, .17, -.85, -.1, .32, .74, c); bx(M, -.13, .13, -.75, -.05, .74, .84, '#5b3a28'); bx(M, -.16, .16, -.12, .42, .26, .33, c); bx(M, -.22, .22, .42, .48, .28, .95, c)
    bar(M, (0, .62, .25), (0, .46, 1.02), .035, c); bar(M, (-.3, .42, 1.04), (.3, .42, 1.04), .025, DARK); cyl(M, 0, .53, .88, 1.0, .08, WHITE, 8); bx(M, -.07, .07, .52, .78, .38, .46, c)
    return M


def ape(lod):
    M = K.Mesh(f'ape-{lod}'); c = '#7f9f6c'
    wheel(M, 0, 1.05, .24, .2, DARK, 10, .07); [wheel(M, s * .55, -.85, .24, .2, DARK, 10, .07) for s in (-1, 1)]
    bx(M, -.6, .6, .1, 1.1, .3, .95, c); M.quad((-.6, 1.1, .95), (.6, 1.1, .95), (.55, .85, 1.6), (-.55, .85, 1.6), GLASS) if False else None
    bx(M, -.58, .58, .12, .85, .95, 1.6, GLASS); bx(M, -.6, .6, .08, .88, 1.58, 1.66, c); bx(M, -.2, .2, 1.1, 1.3, .3, .8, c)
    bx(M, -.68, .68, -1.4, .05, .42, .5, c); [bx(M, *a, .5, .82, c) for a in ((-.68, -.63, -1.4, .05), (.63, .68, -1.4, .05), (-.63, .63, -1.4, -1.35), (-.63, .63, 0, .05))]
    if lod < 2:
        for k, cc in enumerate(('#e08a2a', '#d8432a', '#7fa042', '#e8c23a')): bx(M, -.58 + (k % 2) * .6, -.02 + (k % 2) * .6, -1.28 + (k // 2) * .64, -.72 + (k // 2) * .64, .5, .9, '#b08a58'); bx(M, -.53 + (k % 2) * .6, -.07 + (k % 2) * .6, -1.23 + (k // 2) * .64, -.77 + (k // 2) * .64, .9, 1.0, cc)
    return M


def utilitaria(lod):
    M = K.Mesh(f'utilitaria-{lod}'); c = '#d9cfb4'
    for x in (-.68, .68):
        for y in (-.95, 1.0): wheel(M, x, y, .28, .2, DARK, 10, .08)
    P = [(-1.5, .3), (-1.55, .75), (-1.2, .95), (-.95, 1.36), (.15, 1.42), (.62, .98), (1.4, .82), (1.52, .55), (1.5, .3)]
    for s in (-1, 1): (lambda L, U: [M.face(q if s < 0 else q[::-1], k) for q, k in ((L, c), (U, c))])([(s * .72, y, z) for y, z in ((-1.5, .3), (-1.55, .75), (-1.2, .95), (.62, .98), (1.4, .82), (1.52, .55), (1.5, .3))], [(s * .72, y, z) for y, z in ((-1.2, .95), (-.95, 1.36), (.15, 1.42), (.62, .98))])
    for k, (a, b) in enumerate(zip(P, P[1:])): M.quad((.72, a[0], a[1]), (.72, b[0], b[1]), (-.72, b[0], b[1]), (-.72, a[0], a[1]), GLASS if k in (2, 4) else c)
    for s in (-1, 1):
        q = [(s * .735, y, z) for y, z in ((-1.0, .98), (-.82, 1.3), (.1, 1.34), (.46, .98))]; M.face(q if s < 0 else q[::-1], GLASS); cyl(M, s * .5, 1.47, .6, .72, .08, WHITE, 8)
    return M


def umbrella(M, x, y, h, r, col, lod, n=8):
    cyl(M, x, y, 0, h, .03, '#d8d2c4', 5); n = 4 if lod == 2 else n
    for k in range(n):
        a, b = k / n * math.tau, (k + 1) / n * math.tau; c = col if isinstance(col, str) else col[k % len(col)]
        p, q, t = (x + math.cos(a) * r, y + math.sin(a) * r, h - .35), (x + math.cos(b) * r, y + math.sin(b) * r, h - .35), (x, y, h + .1)
        M.face([p, q, t], c); M.face([q, p, t], c)


def chair(M, x, y, f, col):
    bx(M, x - .2, x + .2, y - .2, y + .2, .42, .46, col); bx(M, x - .2, x + .2, y - f * .2 - .02, y - f * .2 + .02, .46, .88, col)
    for a in (-.17, .17):
        for b in (-.17, .17): bx(M, x + a - .015, x + a + .015, y + b - .015, y + b + .015, 0, .42, IRON)


def tavolini(lod):
    M = K.Mesh(f'tavolini-{lod}')
    for i, x in enumerate((-2.6, 0, 2.6)):
        cyl(M, x, 0, .7, .74, .38, WHITE, 6 if lod else 10)
        cyl(M, x, 0, 0, .7, .03, IRON, 5)
        if lod < 2: chair(M, x, -.72, 1, GREEN); chair(M, x, .72, -1, GREEN)
        umbrella(M, x, 0, 2.5, 1.35, ('#e9dfc4', '#2f5a43', '#e9dfc4')[i], lod)
    return M


def vaso(lod):
    M = K.Mesh(f'vaso-{lod}'); R = random.Random(3)
    for x in (-1.1, 0, 1.1):
        cyl(M, x, 0, 0, .55, .22, TILE, 6 if lod else 10, .34); bar(M, (x, 0, .5), (x, 0, 1.05), .03, '#6a5440', 4)
        for k in range((7, 4, 1)[lod]):
            a, d, r = R.random() * 6.28, R.random() * .22, (.2, .26, .42)[lod]; z = 1.1 + R.random() * .4
            cyl(M, x + math.cos(a) * d, math.sin(a) * d, z - r * .6, z + r * .6, r, ('#3f6a35', '#4a7a3c')[k % 2], 5, r * .55)
        if lod == 0:
            for k in range(5): a = R.random() * 6.28; cyl(M, x + math.cos(a) * .33, math.sin(a) * .33, 1.0 + R.random() * .4, 1.08 + R.random() * .4, .045, '#f0cf32', 5)
    return M


def panchina(lod):
    M = K.Mesh(f'panchina-{lod}')
    for x in (-.75, .75): bx(M, x - .04, x + .04, -.25, .25, 0, .44, IRON); bx(M, x - .04, x + .04, -.28, -.22, .44, .9, IRON)
    for k in range(4): bx(M, -.95, .95, -.2 + k * .11, -.11 + k * .11, .44, .48, LARCH)
    for k in range(3): bx(M, -.95, .95, -.27, -.23, .55 + k * .13, .65 + k * .13, LARCH)
    return M


def lampione(lod):
    M = K.Mesh(f'lampione-{lod}')
    cyl(M, 0, 0, -.3, .5, .16, GREEN, 8, .1); cyl(M, 0, 0, .5, 3.8, .06, GREEN, 6); cyl(M, 0, 0, 3.8, 3.95, .06, GREEN, 6, .16); cyl(M, 0, 0, 3.95, 4.35, .14, '#f4ecd0', 6, .2); cyl(M, 0, 0, 4.35, 4.6, .26, GREEN, 6, .03)
    return M


# ------------------------------------------------------------------ the shore
def gozzo(lod):
    M = K.Mesh(f'gozzo-{lod}'); hull, rim = '#2f6f9a', WHITE
    n = (8, 5, 3)[lod]
    sec = lambda t: (math.sin(math.pi * min(1, max(0, t))) ** .6 * .95, -2.7 + 5.4 * t, .75 + .35 * (2 * t - 1) ** 2)
    for k in range(n):
        (w0, y0, z0), (w1, y1, z1) = sec(k / n), sec((k + 1) / n)
        for s in (-1, 1):
            q = [(0, y0, .05), (0, y1, .05), (s * w1, y1, z1), (s * w0, y0, z0)]; M.face(q[::-1] if s < 0 else q, hull); M.face(q if s < 0 else q[::-1], '#e6d7b4')
            bar(M, (s * w0, y0, z0), (s * w1, y1, z1), .045, rim, 4)
    for y in (-.9, .6): bx(M, -.6, .6, y - .13, y + .13, .52, .57, LARCH)
    return M


def ombrelloni(lod):
    M = K.Mesh(f'ombrelloni-{lod}')
    for r in range(2):
        for k in range(6):
            x, y = -10 + k * 4, -2 + r * 4; umbrella(M, x, y, 2.3, 1.2, ('#e8e2d0', '#2f7fae') if r else ('#e8e2d0', '#d8a52e'), lod)
            if lod < 2:
                for s in (-.85, .85): bx(M, x + s - .3, x + s + .3, y - .9, y + .5, .28, .33, '#f3efe4'); M.quad((x + s - .3, y + .5, .33), (x + s + .3, y + .5, .33), (x + s + .3, y + .95, .75), (x + s - .3, y + .95, .75), '#f3efe4'); M.quad((x + s - .3, y + .95, .74), (x + s + .3, y + .95, .74), (x + s + .3, y + .5, .32), (x + s - .3, y + .5, .32), '#e0dac8')
    return M


def cabine(lod):
    M = K.Mesh(f'cabine-{lod}')
    for k in range(6):
        x = -5 + k * 2; c = ('#3f8db5', WHITE, '#e0b23a')[k % 3]
        bx(M, x - .9, x + .9, -.9, .9, -.3, 2.2, c, skip=('b',)); gable(M, x - .9, x + .9, -.9, .9, 2.2, .5, .1, '#e9e2d0', c)
        bx(M, x - .4, x + .4, .9, .95, 0, 1.9, WHITE if c != WHITE else '#3f8db5')
    return M


def main():
    fns = [cime, mangia, porta, ghisallo, ciclista, rifugio, chiesa, villa, serra, vigna, muretto, staccionata, edicola, croce, malga, fontana,
           vespa, ape, utilitaria, tavolini, vaso, panchina, lampione, gozzo, ombrelloni, cabine]
    assets = {f'it_{f.__name__}': tuple([f(l).obj()] for l in range(3)) for f in fns}
    K.export_lods('models/italia/kit.json', assets, scale=50, note='The Italy slice: Siena, the Ghisallo, the Dolomite refuge, the Riviera and the country between — tools/blender/italia/italia.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)


if __name__ == '__main__': main()   # (tools/blender/france/france.py builds on the helpers above)
