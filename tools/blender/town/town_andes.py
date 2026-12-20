"""The old towns of Colombia and Peru, with the same depth as the Italian one: town.py's walls, openings and shade, other carpentry. [colombia finish, 19 Dec 2026]
(owner: "Build the Colombian and Peruvian houses … ensure the new blender models are going into the game's toolbox … Choose one, then expand the fixes to the other regional maps")

    python3.11 tools/blender/town/town_andes.py [co|ct|ba|pe …]
        co  the coffee towns (Salento, Padua): white walls, painted doors, frames and bands, long wooden balconies, flower baskets     → models/town/town-co.json
        ct  Cartagena: coloured walls, roofed balconies, barred oriel windows, stone portals, bougainvillea                              → models/town/town-ct.json
        ba  a hillside barrio (Cali, the Sacred Valley's newer streets): hollow clay block, bare concrete, roller doors, iron stairs     → models/town/town-ba.json
        pe  the Sacred Valley: Inca stone at the foot, adobe and limewash above, blue balconies, the two little bulls on the ridge      → models/town/town-pe.json

Paint: 1 the wall's, 2 doors and shutters, 3 frames, rails and bands (scene "oldTown.trims": the pairs). Axes and everything else: town.py.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
from town import AD, BL, BR, DARK, GLASS, GR, HO, IN, IR, IRON, M, O, PL, SL, STONE, STONE2, TI, TILE, WD, Z, ZINC, ZN, arc, awning, body, cables, chimney, downpipe, eaves, flowerbox, glazing, house, ivy, lamp, pot, recess, rows, steps, surround, wall
SETS = {}
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add
W_ = '#ffffff'


def frame(m, o, y, b=.13, p=.05, sill=True, col=W_, paint=3, hood=False):
    """a painted timber frame"""
    if m.l == 2: p = .02
    zt = o.z1 - o.rise
    for x, s in ((o.x0, -1), (o.x1, 1)): m.box(x, x + s * b, y - .03, y + p, o.z, zt if o.rise else o.z1, col, WD, skip='bu', paint=paint)
    if o.rise: surround(m, o, y, b, p, '#e9e2d2', sill=False)
    else: m.box(o.x0 - b - .04, o.x1 + b + .04, y - .03, y + p + .015, o.z1, o.z1 + b * 1.1, col, WD, skip='b', paint=paint); hood and m.l < 2 and m.box(o.x0 - b - .09, o.x1 + b + .09, y - .03, y + p + .1, o.z1 + b * 1.1, o.z1 + b * 1.1 + .05, col, WD, skip='b', paint=paint)
    if sill: m.box(o.x0 - b - .03, o.x1 + b + .03, y - .03, y + p + .07, o.z - .08, o.z, col, WD, skip='b', paint=paint)


def porton(m, o, y, lit=None, half=False, leafs=2, postigo=True):
    """a painted door: two leaves, each with a tall and a square panel picked out in the second colour, little shutters at the top; half: the upper halves stand open on a lit room"""
    d = y - o.d + .03; zt = o.z1 - o.rise; lit = (.8 if m.r.random() < .22 else 0) if lit is None else lit
    if half:
        zm = o.z + (zt - o.z) * .48; m.face([(o.x0, d - .02, zm), (o.x1, d - .02, zm), (o.x1, d - .02, zt), (o.x0, d - .02, zt)], (0, 1, 0), GLASS, IR, 0, 1, .7)
    else: zm = zt
    m.face([(o.x0, d, o.z), (o.x1, d, o.z), (o.x1, d, zm), (o.x0, d, zm)], (0, 1, 0), W_, WD, 2, .25)
    if o.rise: T_ = o.top((10, 6, 4)[m.l]); c = (o.x, d, zt); [m.face([c, (a, d, p), (b, d, q)], (0, 1, 0), GLASS, IR, 0, 1, lit) for (a, p), (b, q) in zip(T_, T_[1:])]
    if m.l == 2: return
    k = .075; w = o.w / leafs
    for i in range(leafs):
        a, b = o.x0 + w * i + k * .7, o.x0 + w * (i + 1) - k * .7; H = zm - o.z; R = [(.10, .34), (.40, .72), (.77, .95)] if not half else [(.12, .52), (.60, .92)]
        for j, (u, v) in enumerate(R):
            z0, z1 = o.z + H * u, o.z + H * v
            if j == 2 and postigo and not half: m.face([(a, d + .006, z0), (b, d + .006, z0), (b, d + .006, z1), (a, d + .006, z1)], (0, 1, 0), GLASS, IR, 0, 1, lit); m.box((a + b) / 2 - .012, (a + b) / 2 + .012, d, d + .02, z0, z1, W_, WD, skip='but', paint=3); continue
            t, e = .03, .045; m.face([(a + e, d + t, z0 + e), (b - e, d + t, z0 + e), (b - e, d + t, z1 - e), (a + e, d + t, z1 - e)], (0, 1, 0), W_, WD, 3, .25)
            if m.l == 0:
                for q, n in (([(a, z0), (b, z0), (b - e, z0 + e), (a + e, z0 + e)], (0, .6, -1)), ([(a, z1), (b, z1), (b - e, z1 - e), (a + e, z1 - e)], (0, .6, 1)), ([(a, z0), (a, z1), (a + e, z1 - e), (a + e, z0 + e)], (-1, .6, 0)), ([(b, z0), (b, z1), (b - e, z1 - e), (b - e, z0 + e)], (1, .6, 0))): m.face([(x, d + (0 if q_ < 2 else t), z) for q_, (x, z) in enumerate(q)], n, W_, WD, 2, .25)
                if j == 1 or half: x = (a + b) / 2; m.face([(x - .07, d + t + .004, (z0 + z1) / 2), (x, d + t + .004, (z0 + z1) / 2 - .13), (x + .07, d + t + .004, (z0 + z1) / 2), (x, d + t + .004, (z0 + z1) / 2 + .13)], (0, 1, 0), W_, WD, 2, .25)
    [m.box(o.x0 + w * i - .015, o.x0 + w * i + .015, d, d + .045, o.z, zm, W_, WD, skip='but', paint=2) for i in range(1, leafs)]; m.ball((o.x + .08, d + .07, o.z + 1.05), .03, '#a5843f', 1, 6, 3, gloss=.6)


def ventana(m, o, y, bars=False, **k): frame(m, o, y, **k); porton(m, o, y, half=m.r.random() < .4); bars and m.l < 2 and reja(m, o, y)


def reja(m, o, y, out=.0, col=IRON, paint=0):
    n = max(3, round(o.w / .14)) if m.l == 0 else 4; [m.bar((o.x0 + o.w * i / n, y + out, o.z), (o.x0 + o.w * i / n, y + out, o.z1), .011 if not paint else .02, col, 4, paint=paint) for i in range(n + 1)]; [m.bar((o.x0, y + out, o.z + o.h * q), (o.x1, y + out, o.z + o.h * q), .011 if not paint else .022, col, 4, paint=paint) for q in (.04, .35, .66, .96)]


def zocalo(m, W, ops, h=.85, line=True, mat=PL, col=W_, paint=3):
    """the painted band at the foot of the wall, a thin line of the other colour on it"""
    X = -W / 2
    for a, b in sorted((o.x0 - .13, o.x1 + .13) for o in ops if o.z < h) + [(W / 2, W / 2)]:
        if a > X + .02:
            m.box(X, a, 0, .035, -1.6, h, col, mat, skip='bu', paint=paint)
            if line: m.box(X, a, 0, .045, h, h + .09, W_, PL, skip='b', paint=2)
        X = max(X, b)


def canasto(m, x, y, z, r=.2, cols=('#c9463a', '#d98aa0', '#e8c23a', '#c04a7a')):
    """a hanging basket running over with flowers"""
    if m.l == 2: m.ball((x, y, z - .3), r * 1.5, '#4f6f38', 1, 5, 3); return
    m.l == 0 and [m.bar((x, y, z), (x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, z - .32), .004, '#2a2623', 3) for a in (0, 2.1, 4.2)]; m.ball((x, y, z - .36), r, '#6b4a30', .7, 7, 4)
    def at(R): a = R.random() * math.tau; q = r * R.uniform(.5, 1.5); h = R.random(); return (x + math.cos(a) * q, y + math.sin(a) * q, z - .26 - h * h * .55 + .12 * R.random())
    m.leaves(64, at, ('#4f7a38', '#3f6a30', '#6a9444', '#5a8440', *cols), .1, (0, .5, .7), 1.1)


def balcon(m, x0, x1, z, dp=1.0, top=None, style='x', post=2.0, roof=False, col=W_, pr=3, pb=2, baskets=True, floor='#7a5638'):
    """a wooden balcony on beams: posts up to the eaves, a rail of crosses, turned balusters or plain bars"""
    W = x1 - x0; m.box(x0, x1, 0, dp, z - .07, z, floor, WD, skip='b'); n = max(2, round(W / .62))
    if m.l < 2:
        for i in range(n + 1 if m.l == 0 else 0): x = x0 + .07 + (W - .14) * i / n; m.box(x - .055, x + .055, 0, dp + .06, z - .22, z - .07, floor, WD, skip='bt')
        m.box(x0, x1, dp - .05, dp, z - .22, z, col, WD, skip='b', paint=pr)
    h = .98; k = max(1, round(W / post)); P = [x0 + .05 + (W - .1) * i / k for i in range(k + 1)]; e = dp - .06
    for x in P: m.box(x - .05, x + .05, e - .05, e + .05, z, top or z + h, col, WD, skip='u', paint=pr)
    if top and m.l == 0: [m.face([(x + s * .05, e, top - .42), (x + s * .36, e, top), (x + s * .05, e, top)], (0, q, 0), col, WD, pr) for x in P for s in (-1, 1) if x0 < x + s * .3 < x1 for q in (-1, 1)]; m.box(x0, x1, e - .05, e + .05, top - .1, top, col, WD, paint=pr)
    seg = [((a + .05, e), (b - .05, e)) for a, b in zip(P, P[1:])] + [((x, 0), (x, e - .05)) for x in (x0 + .05, x1 - .05)]
    for (ax, ay), (bx, by) in seg:
        L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; nx, ny = (0, 1) if abs(ux) > .5 else ((-1 if ax < (x0 + x1) / 2 else 1), 0)
        def rail(z0, z1, w, pt): m.box(min(ax, bx) - (w if abs(uy) > .5 else 0), max(ax, bx) + (w if abs(uy) > .5 else 0), min(ay, by) - (w if abs(ux) > .5 else 0), max(ay, by) + (w if abs(ux) > .5 else 0), z0, z1, col, WD, paint=pt)
        rail(z + h - .07, z + h, .045, pr); rail(z + .1, z + .16, .03, pr)
        if m.l == 2: m.face([(ax, ay, z + .16), (bx, by, z + .16), (bx, by, z + h - .07), (ax, ay, z + h - .07)], (nx, ny, 0), col, WD, pb, ao=.7); continue
        if style == 'x':
            q = max(1, round(L / .85)); rail(z + .5, z + .54, .02, pb) if 0 else None
            for i in range(q):
                a, b = L * i / q, L * (i + 1) / q
                for s0, s1 in ((z + .16, z + h - .07), (z + h - .07, z + .16)): m.bar((ax + ux * a, ay + uy * a, s0), (ax + ux * b, ay + uy * b, s1), .024, col, 4, mat=WD, paint=pb)
                m.bar((ax + ux * b, ay + uy * b, z + .16), (ax + ux * b, ay + uy * b, z + h - .07), .022, col, 4, mat=WD, paint=pb)
        else:
            q = max(2, round(L / (.15 if m.l == 0 else .3)))
            for i in range(1, q):
                px, py = ax + ux * L * i / q, ay + uy * L * i / q
                if style == 'turned' and m.l == 0: V = [(z + .16, .016), (z + .3, .034), (z + .44, .018), (z + .62, .03), (z + h - .07, .015)]; [m.bar((px, py, a), (px, py, b), r, col, 6, r1, mat=WD, paint=pb) for (a, r), (b, r1) in zip(V, V[1:])]
                else: m.bar((px, py, z + .16), (px, py, z + h - .07), .018, col, 4, mat=WD, paint=pb)
    if roof: T_ = top + .12; m.face([(x0 - .2, dp + .25, T_ - .12), (x1 + .2, dp + .25, T_ - .12), (x1 + .2, 0, T_ + .3), (x0 - .2, 0, T_ + .3)], (0, .4, 1), TILE, TI); m.face([(x0 - .2, dp + .25, T_ - .16), (x1 + .2, dp + .25, T_ - .16), (x1 + .2, 0, T_ + .26), (x0 - .2, 0, T_ + .26)], (0, -.4, -1), floor, WD); m.box(x0 - .2, x1 + .2, dp + .22, dp + .25, T_ - .22, T_ - .1, floor, WD)
    if baskets and top: [canasto(m, (a + b) / 2, e + .02, top - .12) for a, b in zip(P, P[1:])]
    elif baskets: [flowerbox(m, (a + b) / 2, dp + .08, z + .55, (b - a) * .6) for a, b in zip(P, P[1:])]


def alero(m, W, H, D, out=1.15, pitch=.42): eaves(m, W, H, D, out, pitch, .55, gutter=False, col='#b0674a')


# ============================================================================================== co: the coffee towns
@kit('co', 9.4, 3.9, 1, rare=.05, things=[['vasi', .46, .4], ['mecedora', -.22, .7]])
def casabaja(m):
    """one floor: three doors and a window, baskets under the eaves"""
    W, H, D = 9.4, 3.9, 9; A = [O(-3.4, .1, 1.15, 2.65, d=.16), O(0, .1, 1.15, 2.65, d=.16), O(3.4, .1, 1.15, 2.65, d=.16)]; V = [O(-1.7, .95, .95, 1.6, d=.14), O(1.7, .95, .95, 1.6, d=.14)]; body(m, W, H, D, A + V); zocalo(m, W, A + V, .8)
    for o in A: frame(m, o, 0, sill=False); porton(m, o, 0)
    for o in V: ventana(m, o, 0)
    alero(m, W, H, D); m.box(-W / 2, W / 2, 0, .3, -.4, .1, '#9a9284', GR, skip='bu'); [canasto(m, x, .75, H - .12) for x in (-2.5, -.85, .85, 2.5)]; lamp(m, 4.35, 2.9, .5)


@kit('co', 11.0, 6.9, 2)
def balconada(m):
    """two floors, the balcony from end to end"""
    W, H, D = 11.0, 6.9, 10; X = (-4.2, -1.4, 1.4, 4.2); A = [O(x, .1, 1.2, 2.6, d=.16) for x in X]; B = [O(x, 3.5, 1.1, 2.35, d=.16) for x in X]; body(m, W, H, D, A + B); zocalo(m, W, A, .85)
    for i, o in enumerate(A): frame(m, o, 0, sill=False); porton(m, o, 0, half=i == 2)
    for o in B: frame(m, o, 0, sill=False); porton(m, o, 0)
    balcon(m, -W / 2 + .05, W / 2 - .05, 3.42, 1.05, H - .12); alero(m, W, H, D, 1.35, .4); m.box(-W / 2, W / 2, 0, .3, -.4, .1, '#9a9284', GR, skip='bu'); lamp(m, 0, 2.9, .5)


@kit('co', 8.4, 6.8, 2, things=[['tavolini', .24, 1.0], ['costales', -.43, .42]])
def cafe(m):
    """a café: wide openings on a lit room, a short balcony over the door"""
    W, H, D = 8.4, 6.8, 9; A = [O(-2.5, .1, 2.2, 2.6, d=.3), O(.6, .1, 1.3, 2.6, d=.3), O(2.9, .1, 1.6, 2.6, d=.3)]; B = [O(x, 3.5, 1.1, 2.3, d=.16) for x in (-1.2, 1.2)] + [O(x, 3.85, .95, 1.5, d=.14) for x in (-3.2, 3.2)]; body(m, W, H, D, A + B); zocalo(m, W, A, .85)
    for i, o in enumerate(A): frame(m, o, 0, sill=False); glazing(m, o, 0, '#6b4630', 2 if i != 1 else 1, 3 if i == 0 else 2, .85, False)
    for o in B[:2]: frame(m, o, 0, sill=False); porton(m, o, 0)
    for o in B[2:]: ventana(m, o, 0)
    balcon(m, -2.4, 2.4, 3.42, 1.0, None, 'turned'); alero(m, W, H, D, 1.2, .42); awning(m, -3.7, -1.3, 3.1, 1.1, .35, 8); m.box(-.5, 1.8, .03, .1, 2.86, 3.25, W_, WD, skip='b', paint=2); m.l == 0 and [m.box(x - .2, x + .2, .1, .106, 2.97, 3.14, '#f2e3b5', glow=.2, skip='b') for x in (-.1, .4, .9, 1.4)]; lamp(m, 3.95, 2.95, .5); [canasto(m, x, .8, H - .12) for x in (-3.3, 3.3)]


@kit('co', 7.6, 4.1, 1, rare=.1, things=[['carreta', .3, 1.0], ['vasi', -.46, .4]])
def tienda(m):
    """a craft shop: everything hangs outside"""
    W, H, D = 7.6, 4.1, 9; A = [O(-2.2, .1, 1.9, 2.6, d=.3), O(1.1, .1, 1.2, 2.6, d=.3)]; V = [O(2.95, .95, .95, 1.6, d=.14)]; body(m, W, H, D, A + V); zocalo(m, W, A + V, .8); R = m.r
    for o in A: frame(m, o, 0, sill=False); m.face([(o.x0, -.28, o.z), (o.x1, -.28, o.z), (o.x1, -.28, o.z1), (o.x0, -.28, o.z1)], (0, 1, 0), GLASS, IR, 0, 1, .8)
    ventana(m, V[0], 0); alero(m, W, H, D, 1.2, .42)
    if m.l < 2:
        C = ('#c9462e', '#e0a52e', '#2f7a6a', '#d9d0b8', '#7a3a6a', '#3a5fa0')
        for i in range(14 if m.l == 0 else 6):      # ponchos, bags and hats on a pole under the eaves
            x = -3.5 + i * (6.9 / (14 if m.l == 0 else 6)); w, h = R.uniform(.28, .5), R.uniform(.45, .85); c = R.choice(C); z = 3.3; [m.face([(x, .62, z), (x + w, .62, z), (x + w * R.uniform(.9, 1.1), .64, z - h), (x + w * .05, .64, z - h)], (0, s, 0), c, IR) for s in (1, -1)]; m.l == 0 and m.face([(x, .63, z - h * .4), (x + w, .63, z - h * .4), (x + w, .635, z - h * .55), (x, .635, z - h * .55)], (0, 1, 0), R.choice(C), IR)
        m.bar((-3.6, .62, 3.31), (3.6, .62, 3.31), .018, '#7a5a3c', 5, mat=WD); m.box(-3.2, -1.2, .12, .55, .1, .5, '#8a6444', WD); [m.ball((-3.0 + .28 * i, .34, .6), .11, R.choice(C), .9, 7, 4) for i in range(7)] if m.l == 0 else None
    m.box(-W / 2, W / 2, 0, .3, -.4, .1, '#9a9284', GR, skip='bu')


@kit('co', 8.8, 6.9, 2)
def ventanales(m):
    """two floors: French windows behind low rails above, doors below"""
    W, H, D = 8.8, 6.9, 10; X = (-3.2, 0, 3.2); A = [O(-3.2, .1, 1.15, 2.6, d=.16), O(0, .95, 1.1, 1.65, d=.14), O(3.2, .1, 1.5, 2.6, d=.16)]; B = [O(x, 3.6, 1.1, 2.25, d=.16) for x in X]; body(m, W, H, D, A + B); zocalo(m, W, A + A[1:2], .85)
    for o in A: frame(m, o, 0, sill=o.z > .5); porton(m, o, 0)
    for o in B: frame(m, o, 0, sill=False, hood=True); porton(m, o, 0); balcon(m, o.x - .95, o.x + .95, 3.52, .55, None, 'bars', floor='#8a6444')
    alero(m, W, H, D, 1.0, .42); m.box(-W / 2, W / 2, .0, .06, 3.2, 3.3, W_, WD, skip='b', paint=3); m.box(-W / 2, W / 2, 0, .3, -.4, .1, '#9a9284', GR, skip='bu'); lamp(m, 1.55, 2.95, .5)


@kit('co', 10.2, 4.2, 1, things=[['mecedora', .3, 1.0]])
def corredor(m):
    """a farmhouse on the street: a porch on posts, doors at the back of it"""
    W, H, D = 10.2, 4.2, 9; g = O(0, .1, 8.6, 3.1, d=1.6); body(m, W, H, D, [g]); recess(m, g, W); X = (-3.2, 0, 3.2); Y = -1.6
    for i, x in enumerate(X): o = O(x, .1, 1.15, 2.5, d=.02); frame(m, o, Y, sill=False); porton(m, o, Y + .03)
    for x in (-1.6, 1.6): o = O(x, .95, .95, 1.5, d=.02); frame(m, o, Y); porton(m, o, Y + .03)
    for x in (-4.22, -2.1, 0, 2.1, 4.22): m.box(x - .08, x + .08, -.16, 0, .1, 3.2, W_, WD, paint=2)
    for a, b in ((-4.14, -2.18), (2.18, 4.14), (-2.02, -.08)): [m.bar((a + (b - a) * i / 10, -.08, .1), (a + (b - a) * i / 10, -.08, .95), .02, W_, 4, mat=WD, paint=3) for i in range(1, 10 if m.l < 2 else 1)]; m.box(a, b, -.12, -.04, .92, 1.0, W_, WD, paint=2)
    alero(m, W, H, D, 1.0, .42); [canasto(m, x, -.1, 3.15) for x in (-3.2, -1.05, 1.05, 3.2)]; m.box(-W / 2, W / 2, 0, .4, -.4, .1, '#9a9284', GR, skip='bu')


@kit('co', 6.4, 7.0, 2, rare=.1)
def estrecha(m):
    W, H, D = 6.4, 7.0, 9; A = [O(-1.6, .1, 1.2, 2.6, d=.16), O(1.4, .1, 1.7, 2.6, d=.16)]; B = [O(x, 3.5, 1.1, 2.35, d=.16) for x in (-1.6, 1.4)]; body(m, W, H, D, A + B); zocalo(m, W, A, .85)
    for o in A + B: frame(m, o, 0, sill=False); porton(m, o, 0)
    balcon(m, -W / 2 + .05, W / 2 - .05, 3.42, 1.0, H - .12, 'turned', 2.1); alero(m, W, H, D, 1.3, .42); m.box(-W / 2, W / 2, 0, .3, -.4, .1, '#9a9284', GR, skip='bu')


@kit('co', 6.6, 3.4, 1, rare=.55)
def solar(m):
    """a garden wall under its own little roof, a gate, what grows over it"""
    W, H = 6.6, 2.9; g = O(-1.2, .1, 2.0, 2.35, d=.25); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], W_, PL, 1); frame(m, g, 0, sill=False); porton(m, g, 0, postigo=False); zocalo(m, W, [g], .8); m.face([(-W / 2, .4, H), (W / 2, .4, H), (W / 2, -.1, H + .28), (-W / 2, -.1, H + .28)], (0, .5, 1), '#b0674a', TI); m.face([(-W / 2, -.6, H), (W / 2, -.6, H), (W / 2, -.1, H + .28), (-W / 2, -.1, H + .28)], (0, -.5, 1), '#b0674a', TI); m.face([(-W / 2, .4, H - .04), (W / 2, .4, H - .04), (W / 2, 0, H - .04), (-W / 2, 0, H - .04)], (0, 0, -1), '#7a5638', WD)
    m.leaves(420, lambda R: (R.uniform(-.4, 3.3), .25 + abs(R.gauss(0, .16)), 3.2 - abs(R.gauss(0, .75))), ('#4f7a38', '#3f6a30', '#c0447a', '#d0568a', '#b03a6a'), .12); R = random.Random(8)
    for x in (-2.2, 1.6): m.bar((x, -3, -.4), (x + .2, -3, 3.4), .12, '#6f7a44', 7, .09); [m.face([(x + .2, -3, 3.4), (x + .2 + math.cos(a) * .7 - math.sin(a) * .28, -3 + math.sin(a) * .7 + math.cos(a) * .28, 4.3), (x + .2 + math.cos(a) * 2.1, -3 + math.sin(a) * 2.1, 4.1 + .6 * math.sin(a * 3)), (x + .2 + math.cos(a) * .7 + math.sin(a) * .28, -3 + math.sin(a) * .7 - math.cos(a) * .28, 4.3)], (0, 0, 1), ('#5f8a3a', '#6f9a44', '#4f7a34')[i % 3], IR) for i, a in enumerate([R.uniform(0, 6.28) for _ in range(11)])]


# ============================================================================================== ct: Cartagena
BOU = ('#c0407a', '#d0508a', '#a8326a', '#4f7a38', '#3f6a30', '#e07a9a')
def enredadera(m, x, z0, z1, n=320, y=.1): m.leaves(n, lambda R: (lambda t: (x + R.gauss(0, .35 + .5 * t), y + abs(R.gauss(0, .12 + .25 * t)), z0 + (z1 - z0) * t))(R.random() ** .6), BOU, .13); m.l == 0 and m.line([(x, .05, 0), (x + .08, .06, z0 + (z1 - z0) * .5), (x - .06, .08, z1)], .03, '#5a4636', 5)
def oriel(m, x, z=.75, w=1.5, h=2.4, dp=.45):
    """the barred window that stands out from the wall on its stone sill, under a little roof"""
    o = O(x, z, w - .3, h, d=.2); m.face([(o.x0, -.18, o.z), (o.x1, -.18, o.z), (o.x1, -.18, o.z1), (o.x0, -.18, o.z1)], (0, 1, 0), GLASS, IR, 0, 1, .5 if m.r.random() < .3 else 0)
    m.box(x - w / 2, x + w / 2, 0, dp, z - .22, z, '#cfc4ae', GR, skip='b'); m.box(x - w / 2 + .12, x + w / 2 - .12, 0, dp - .12, z - .42, z - .22, '#cfc4ae', GR, skip='b'); m.box(x - w / 2, x + w / 2, 0, dp, z + h, z + h + .12, W_, WD, skip='b', paint=3); m.face([(x - w / 2 - .1, dp + .12, z + h + .12), (x + w / 2 + .1, dp + .12, z + h + .12), (x + w / 2 + .1, 0, z + h + .5), (x - w / 2 - .1, 0, z + h + .5)], (0, .5, 1), TILE, TI)
    n = 8 if m.l == 0 else 4; [m.bar((x - w / 2 + .06 + (w - .12) * i / n, dp - .05, z), (x - w / 2 + .06 + (w - .12) * i / n, dp - .05, z + h), .024, W_, 5 if m.l == 0 else 3, mat=WD, paint=2) for i in range(n + 1)] if m.l < 2 else m.box(x - w / 2, x + w / 2, dp - .06, dp, z, z + h, W_, WD, paint=2); m.l < 2 and [m.bar((s, q, z), (s, q, z + h), .024, W_, 4, mat=WD, paint=2) for s in (x - w / 2 + .06, x + w / 2 - .06) for q in (.12, .27)]; [m.box(x - w / 2 + .03, x + w / 2 - .03, dp - .08, dp - .02, z + h * q - .03, z + h * q + .03, W_, WD, paint=2) for q in (.33, .66) if m.l < 2]


@kit('ct', 9.0, 8.4, 2, things=[['vasi', .46, .42]])
def casona(m):
    """a merchant's house: a stone portal, barred windows, the long roofed balcony"""
    W, H, D = 9.0, 8.4, 11; p = O(0, .16, 1.9, 3.35, d=.4); B = [O(x, 4.6, 1.15, 2.7, d=.18) for x in (-3.1, 0, 3.1)]; V = [O(x, .75, 1.2, 2.4, d=.2) for x in (-3.0, 3.0)]; body(m, W, H, D, [p] + B + V); surround(m, p, 0, .42, .12, '#cfc4ae', sill=False, foot=True); m.box(-1.6, 1.6, 0, .2, 3.95, 4.15, '#cfc4ae', GR, skip='b'); porton(m, p, 0, postigo=False)
    if m.l == 0: [m.ball((p.x + s * x, -.3, p.z + z), .03, '#a5843f', 1, 5, 3, gloss=.6) for s in (-1, 1) for x in (.2, .5, .78) for z in (.5, 1.0, 1.5, 2.0, 2.5, 3.0)]
    [oriel(m, o.x) for o in V]
    for o in B: frame(m, o, 0, sill=False, col='#e9e2d2', paint=0); porton(m, o, 0)
    balcon(m, -W / 2 + .3, W / 2 - .3, 4.52, 1.1, 7.35, 'turned', 2.1, True, baskets=False); enredadera(m, 2.6, 4.6, 7.4, 420, 1.1) ; eaves(m, W, H, D, .7, .4, .5, False); lamp(m, -1.45, 3.75, .55)


@kit('ct', 7.0, 8.0, 2)
def rosada(m):
    W, H, D = 7.0, 8.0, 10; d = O(-1.7, .16, 1.4, 2.95, d=.3); V = [O(1.7, .75, 1.2, 2.4, d=.2)]; B = [O(x, 4.4, 1.1, 2.6, d=.18) for x in (-1.7, 1.7)]; body(m, W, H, D, [d] + V + B, base=None); surround(m, d, 0, .26, .07, '#e9e2d2', sill=False); porton(m, d, 0, postigo=False); oriel(m, 1.7)
    for o in B: frame(m, o, 0, sill=False, col='#e9e2d2', paint=0); porton(m, o, 0)
    balcon(m, -W / 2 + .25, W / 2 - .25, 4.32, 1.0, 7.1, 'turned', 2.1, True, baskets=False); enredadera(m, -3.0, .4, 7.2, 560); eaves(m, W, H, D, .6, .4, .5, False); lamp(m, 0, 3.6, .55)


@kit('ct', 8.0, 5.4, 1, rare=.1, things=[['mecedora', -.1, .8]])
def accesoria(m):
    """one tall floor: door, two barred windows, a tiled roof"""
    W, H, D = 8.0, 5.4, 10; d = O(-.2, .16, 1.4, 3.1, d=.25); V = [O(x, .75, 1.2, 2.4, d=.2) for x in (-2.7, 2.4)]; body(m, W, H, D, [d] + V, string=()); surround(m, d, 0, .24, .07, '#e9e2d2', sill=False); porton(m, d, 0); [oriel(m, o.x) for o in V]; m.box(-W / 2, W / 2, 0, .16, 4.7, 4.85, '#e9e2d2', GR, skip='b'); m.box(-W / 2, W / 2, 0, .08, 4.55, 4.7, '#e9e2d2', GR, skip='b'); eaves(m, W, H, D, .55, .45, .5, False); zocalo(m, W, [d], .7, False, PL, '#8f8a80', 0); lamp(m, 1.0, 3.6, .55)


@kit('ct', 8.6, 11.6, 3, things=[['tavolini', .22, 1.0], ['tavolini', -.25, 1.0]])
def hotel(m):
    """three floors: arches below, a wooden balcony, a row of iron ones"""
    W, H, D = 8.6, 11.6, 11; A = [O(x, .1, 1.75, 3.5, .87, d=.45) for x in (-2.75, 0, 2.75)]; B = [O(x, 4.7, 1.15, 2.5, d=.18) for x in (-2.75, 0, 2.75)]; C = [O(x, 8.4, 1.05, 2.2, d=.18) for x in (-2.75, 0, 2.75)]; body(m, W, H, D, A + B + C, string=(4.4, 8.1, 11.1))
    for o in A: surround(m, o, 0, .22, .06, '#e9e2d2', sill=False); glazing(m, o, -.2, '#4a3222', 2, 2, .8, False)
    for o in B + C: frame(m, o, 0, sill=False, col='#e9e2d2', paint=0); porton(m, o, 0)
    balcon(m, -W / 2 + .3, W / 2 - .3, 4.62, 1.1, 7.6, 'turned', 2.0, True, baskets=False); from town import balcony; [balcony(m, o.x, 8.36, 1.7, 0, .55) for o in C]; eaves(m, W, H, D, .6, .35, .5, False); lamp(m, -1.38, 3.5, .55); lamp(m, 1.38, 3.5, .55)


@kit('ct', 6.2, 7.6, 2)
def azul(m):
    W, H, D = 6.2, 7.6, 10; d = O(-1.4, .16, 1.3, 2.8, d=.25); s = O(1.4, .16, 1.7, 2.8, d=.3); B = [O(x, 4.3, 1.05, 2.3, d=.18) for x in (-1.5, 1.5)]; body(m, W, H, D, [d, s] + B); surround(m, d, 0, .2, .06, '#e9e2d2', sill=False); porton(m, d, 0); surround(m, s, 0, .2, .06, '#e9e2d2', sill=False); glazing(m, s, 0, '#4a3222', 2, 2, .85, False)
    for o in B: frame(m, o, 0, sill=False, col='#e9e2d2', paint=0); porton(m, o, 0); balcon(m, o.x - .95, o.x + .95, 4.22, .7, None, 'bars')
    awning(m, .4, 2.5, 3.35, 1.0, .35, 7); eaves(m, W, H, D, .7, .4, .5, False); enredadera(m, 2.85, 3.2, 7.4, 260); lamp(m, 0, 3.5, .55)


@kit('ct', 6.8, 5.2, 1, rare=.5)
def patio(m):
    """a wall, an iron gate, a garden behind with its palm"""
    W, H = 6.8, 3.6; g = O(0, .1, 2.2, 3.1, 1.1, d=.4); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], W_, PL, 1); m.box(-W / 2, W / 2, -.45, .08, H, H + .14, '#e9e2d2', GR); surround(m, g, 0, .28, .08, '#cfc4ae', sill=False, foot=True); m.l < 2 and [m.bar((g.x0 + g.w * i / 14, -.2, .1), (g.x0 + g.w * i / 14, -.2, 2.1 + 1.05 * math.sqrt(max(0, 1 - (2 * i / 14 - 1) ** 2))), .014, IRON, 4) for i in range(15)]
    m.leaves(560, lambda R: (R.uniform(-3.4, 3.4), .05 + R.gauss(0, .3), H + .1 + R.gauss(0, .45)), BOU, .15, (0, .6, .6)); R = random.Random(4)
    m.line([(1.9, -3, -.4), (1.8, -3, 3), (2.0, -3, 6.4)], .13, '#9a8a70', 8)
    for i in range(13):
        a = math.tau * i / 13 + R.uniform(-.2, .2); P = [(2.0 + math.cos(a) * r, -3 + math.sin(a) * r, 6.4 + .55 * math.sin(r * 1.1) - .20 * r * r) for r in (0, .7, 1.4, 2.1, 2.7)]
        for (p, q), w0, w1 in zip(zip(P, P[1:]), (.08, .34, .38, .26), (.34, .38, .26, .03)):
            for s in (-1, 1): sx, sy = -math.sin(a) * s, math.cos(a) * s; m.face([p, q, (q[0] + sx * w1, q[1] + sy * w1, q[2] - w1 * .6), (p[0] + sx * w0, p[1] + sy * w0, p[2] - w0 * .6)], (0, 0, 1), ('#6f8a3a', '#5f7a34')[i % 2], IR); m.face([p, q, (q[0] + sx * w1, q[1] + sy * w1, q[2] - w1 * .6), (p[0] + sx * w0, p[1] + sy * w0, p[2] - w0 * .6)], (0, 0, -1), '#4f6a2c', IR)


# ============================================================================================== ba: the hillside barrio
CON = '#a09a90'
def losa(m, W, z, D, out=.35): m.box(-W / 2, W / 2, -D, out, z - .16, z, CON, GR)
def columnas(m, W, z0, z1, xs): [m.box(x - .13, x + .13, -.02, .035, z0, z1, CON, GR, skip='b') for x in xs]
def varillas(m, W, H, D, n=3):
    """the roof waiting for its next floor: column stubs with their iron showing, a water tank, a line of washing"""
    for x in [-W / 2 + .25 + (W - .5) * i / (n - 1) for i in range(n)]:
        for y in (-.2, -D * .55): m.box(x - .12, x + .12, y - .12, y + .12, H, H + .55, CON, GR, skip='u'); m.l < 2 and [m.bar((x + a, y + b, H + .5), (x + a * 1.2, y + b * 1.2, H + 1.15), .008, '#7a4a32', 3) for a in (-.07, .07) for b in (-.07, .07)]
    m.box(-W / 2, W / 2, -.12, 0, H, H + .35, W_, HO, skip='u', paint=0) if m.r.random() < .5 else None
def tanque(m, x, y, z): m.bar((x, y, z), (x, y, z + .95), .55, '#22262a', 12 if m.l == 0 else 7, .52); m.bar((x, y, z + .95), (x, y, z + 1.15), .52, '#22262a', 12 if m.l == 0 else 7, .2, caps=True)
def ropa(m, x0, x1, y, z):
    if m.l == 2: return
    R = m.r; m.line([(x0, y, z), ((x0 + x1) / 2, y, z - .08), (x1, y, z)], .006, '#cfcfc8', 3); x = x0 + .1
    while x < x1 - .4: w, h = R.uniform(.3, .55), R.uniform(.4, .75); c = R.choice(('#d8d6cc', '#7f95a5', '#c96a4a', '#d9b04a', '#5a7a6a', '#b54a5a')); [m.face([(x, y, z - .03), (x + w, y, z - .03), (x + w, y + .03, z - h), (x, y + .03, z - h)], (0, s, 0), c, IR) for s in (1, -1)]; x += w + R.uniform(.06, .25)
def cortina(m, o, y, open_=0.):
    """a shop's roller door"""
    d = y - .12; z = o.z + o.h * open_; open_ and m.face([(o.x0, d - .1, o.z), (o.x1, d - .1, o.z), (o.x1, d - .1, z), (o.x0, d - .1, z)], (0, 1, 0), GLASS, IR, 0, 1, .8); n = 12 if m.l == 0 else 1
    for i in range(n): a, b = z + (o.z1 - z) * i / n, z + (o.z1 - z) * (i + 1) / n; m.face([(o.x0, d, a), (o.x1, d, a), (o.x1, d + (.03 if n > 1 else 0), b), (o.x0, d + (.03 if n > 1 else 0), b)], (0, 1, -.3), W_, IR, 2, .3)
    m.box(o.x0 - .05, o.x1 + .05, y, y + .22, o.z1 - .02, o.z1 + .26, W_, IR, skip='b', paint=2)
def vano(m, o, y, grille=True, lit=None): m.box(o.x0 - .06, o.x1 + .06, y - .02, y + .09, o.z - .07, o.z, CON, GR, skip='b'); glazing(m, o, y, '#9aa0a2', 0, 2, (.7 if m.r.random() < .14 else 0) if lit is None else lit); grille and m.l < 2 and reja(m, O(o.x, o.z, o.w, o.h), y, .05, W_, 3)
def puerta(m, o, y): d = y - o.d + .03; m.face([(o.x0, d, o.z), (o.x1, d, o.z), (o.x1, d, o.z1), (o.x0, d, o.z1)], (0, 1, 0), W_, IR, 2, .35); m.l < 2 and (m.box(o.x - .012, o.x + .012, d, d + .03, o.z, o.z1, W_, IR, paint=2), [m.box(o.x + s * o.w * .25 - .12, o.x + s * o.w * .25 + .12, d, d + .02, o.z + a, o.z + b, W_, IR, paint=3) for s in (-1, 1) for a, b in ((.2, .9), (1.1, 1.9))])


@kit('ba', 7.2, 8.9, 3, things=[['vasi', .42, .4]])
def ladrillo(m):
    """three floors of bare block between concrete columns, one of them plastered and painted"""
    W, H, D = 7.2, 8.9, 10; d = O(-2.2, 0, 1.05, 2.25, d=.2); g = O(1.1, .0, 2.8, 2.4, d=.25); B = rows((-2.0, 1.4), 3.9, 1.5, 1.35, d=.16); C = rows((-2.0, 1.4), 6.9, 1.4, 1.3, d=.16); wall(m, -W / 2, W / 2, -1.6, 2.95, 0, [d, g], W_, PL, 1, reveal=(CON, GR, 0)); wall(m, -W / 2, W / 2, 2.95, H, 0, B + C, '#c7a189', HO, 0, reveal=(CON, GR, 0))
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.face([(x, 0, -1.6), (x, -D, -1.6), (x, -D, H), (x, 0, H)], (s, 0, 0), '#b8907a', HO)
    m.face([(-W / 2, -D, -1.6), (W / 2, -D, -1.6), (W / 2, -D, H), (-W / 2, -D, H)], (0, -1, 0), '#b8907a', HO); columnas(m, W, 2.95, H, (-W / 2 + .13, 0, W / 2 - .13)); [losa(m, W, z, D, q) for z, q in ((3.0, .55), (5.95, .55), (H, .4))]; puerta(m, d, 0); cortina(m, g, 0, .0); [vano(m, o, 0) for o in B + C]; varillas(m, W, H, D); tanque(m, 1.6, -3, H); ropa(m, -3.2, 3.2, -.3, H + 1.25); cables(m, W, 2.6, -1.2); zocalo(m, W, [d, g], .7, False)


@kit('ba', 8.4, 6.1, 2, things=[['carreta', -.36, .95]])
def granero(m):
    """the corner shop, a painted house over it with a railed balcony"""
    W, H, D = 8.4, 6.1, 10; A = [O(-2.4, 0, 2.6, 2.45, d=.25), O(.7, 0, 1.6, 2.45, d=.25), O(3.2, 0, 1.0, 2.25, d=.2)]; B = [O(-2.6, 3.9, 1.5, 1.35, d=.16), O(-.1, 3.15, 1.0, 2.2, d=.16), O(2.5, 3.9, 1.5, 1.35, d=.16)]; body(m, W, H, D, A + B, reveal=(CON, GR, 0)); cortina(m, A[0], 0, .8); cortina(m, A[1], 0, 0); puerta(m, A[2], 0); [vano(m, o, 0) for o in (B[0], B[2])]; puerta(m, B[1], 0); losa(m, W, 3.05, D, .95); losa(m, W, H, D, .5)
    e = .9; [m.box(x0, x1, y0, y1, z, z + .04, W_, IR, paint=3) for z in (3.95, 3.15) for x0, x1, y0, y1 in ((-W / 2, W / 2, e - .02, e + .02), (-W / 2, -W / 2 + .04, 0, e), (W / 2 - .04, W / 2, 0, e))]; m.l < 2 and [m.bar((-W / 2 + W * i / (44 if m.l == 0 else 16), e, 3.15), (-W / 2 + W * i / (44 if m.l == 0 else 16), e, 3.97), .009, W_, 3, paint=3) for i in range((44 if m.l == 0 else 16) + 1)]
    zocalo(m, W, A, .8); m.box(-3.6, 1.4, .02, .08, 2.6, 2.9, W_, IR, skip='b', paint=2); varillas(m, W, H, D, 4); tanque(m, -2, -4, H); ropa(m, -3.6, 1.5, .5, 5.4); cables(m, W, 2.95, 2.2); m.l < 2 and [m.box(-3.5 + i * .5, -3.1 + i * .5, .12, .5, 0, .32, ('#c9462e', '#3a5fa0', '#d9a52e')[i % 3], IR) for i in range(4)]


@kit('ba', 6.4, 6.3, 2)
def escalera(m):
    """an iron stair up the front to the second family's door"""
    W, H, D = 6.4, 6.3, 9; A = [O(-2.0, 0, 1.0, 2.2, d=.18), O(1.6, .9, 1.5, 1.35, d=.16)]; B = [O(2.1, 3.1, 1.0, 2.2, d=.18), O(-1.2, 3.85, 1.6, 1.35, d=.16)]; body(m, W, H, D, A + B, reveal=(CON, GR, 0)); puerta(m, A[0], 0); vano(m, A[1], 0); puerta(m, B[0], 0); vano(m, B[1], 0); zocalo(m, W, A, .8); losa(m, W, 3.05, D, .12); m.box(1.2, W / 2, 0, .95, 2.93, 3.05, CON, GR, skip='b'); n = 15
    for i in range(n): x = -1.6 + 2.8 * i / n; z = 3.05 * (i + 1) / n; m.box(x, x + .24, .2, .95, z - .03, z, '#4a4d50', IR) if m.l < 2 or i % 3 == 0 else None
    for y in (.2, .95): m.face([(-1.6, y, 0), (1.2, y, 2.85), (1.2, y, 3.05), (-1.6, y, .2)], (0, 1 if y > .5 else -1, 0), W_, IR, 3); m.bar((-1.6, .95, .95), (1.2, .95, 3.95), .02, W_, 5, paint=3); m.bar((1.2, .95, 3.95), (W / 2, .95, 3.95), .02, W_, 5, paint=3)
    m.l < 2 and [m.bar((x, .95, z), (x, .95, z + .92), .01, W_, 3, paint=3) for x, z in [(-1.6 + .28 * i, 3.05 * i / 10 + .03) for i in range(11)] + [(1.3 + .3 * i, 3.05) for i in range(7)]]; m.face([(-W / 2 - .1, .6, H - .05), (W / 2 + .1, .6, H - .05), (W / 2 + .1, -D, H + .95), (-W / 2 - .1, -D, H + .95)], (0, -.1, 1), '#a8aaa8', ZN); m.face([(-W / 2 - .1, .6, H - .08), (W / 2 + .1, .6, H - .08), (W / 2 + .1, -D, H + .92), (-W / 2 - .1, -D, H + .92)], (0, .1, -1), '#5f5a52', WD); cables(m, W, 2.75, 2.8)


@kit('ba', 7.8, 3.3, 1, rare=.1, things=[['vasi', -.1, .4], ['bici', .33, .4, 1.6]])
def humilde(m):
    """one floor: painted front, zinc roof, a bench of pots"""
    W, H, D = 7.8, 3.3, 8; A = [O(-.4, 0, 1.05, 2.25, d=.18), O(-2.7, .95, 1.4, 1.2, d=.16), O(2.2, .95, 1.5, 1.2, d=.16)]; body(m, W, H, D, A, reveal=(CON, GR, 0)); puerta(m, A[0], 0); vano(m, A[1], 0); vano(m, A[2], 0); zocalo(m, W, A, .85); m.face([(-W / 2 - .2, 1.1, H - .25), (W / 2 + .2, 1.1, H - .25), (W / 2 + .2, -D, H + .9), (-W / 2 - .2, -D, H + .9)], (0, .1, 1), '#a8aaa8', ZN); m.face([(-W / 2 - .2, 1.1, H - .29), (W / 2 + .2, 1.1, H - .29), (W / 2 + .2, -D, H + .86), (-W / 2 - .2, -D, H + .86)], (0, -.1, -1), '#6b5a48', WD); [m.box(x - .05, x + .05, .95, 1.05, 0, H - .25, W_, WD, paint=3) for x in (-W / 2 + .1, 0, W / 2 - .1)]; m.box(-W / 2, W / 2, 0, 1.1, -.4, .06, CON, GR, skip='bu'); cables(m, W, 2.7, 3.3); m.l < 2 and [canasto(m, x, .95, H - .3, .17) for x in (-2, 2)]


@kit('ba', 6.8, 8.6, 3, rare=.1)
def azulejo(m):
    """three floors in tile and paint, glass bricks by the stair, rounded balconies"""
    W, H, D = 6.8, 8.6, 10; A = [O(-2.1, 0, 1.1, 2.25, d=.2), O(1.2, 0, 2.6, 2.4, d=.25)]; B = [O(1.2, z, 1.9, 2.1 if 0 else 1.45, d=.16) for z in (3.8, 6.6)]; G = [O(-2.1, z, .8, 1.6, d=.06) for z in (3.7, 6.5)]; body(m, W, H, D, A + B + G, reveal=(CON, GR, 0)); puerta(m, A[0], 0); cortina(m, A[1], 0, 0); [vano(m, o, 0) for o in B]; [(m.face([(o.x0, -.05, o.z), (o.x1, -.05, o.z), (o.x1, -.05, o.z1), (o.x0, -.05, o.z1)], (0, 1, 0), '#8fa5a8', IR, 0, .8, .15), m.l == 0 and [m.box(o.x0, o.x1, -.05, -.03, o.z + i * .2 - .01, o.z + i * .2 + .01, '#d0cdc4', GR) for i in range(9)]) for o in G]
    for z in (3.0, 5.8):
        m.box(-.2, W / 2, 0, .95, z - .16, z, CON, GR, skip='b'); n = 18 if m.l == 0 else 7; m.box(-.2, W / 2, .9, .94, z + .86, z + .9, W_, IR, paint=3); m.l < 2 and [m.bar((-.2 + (W / 2 + .2) * i / n, .92, z), (-.2 + (W / 2 + .2) * i / n, .92, z + .88), .011, W_, 3, paint=3) for i in range(n + 1)]
    losa(m, W, H, D, .4); varillas(m, W, H, D); tanque(m, -1.8, -3, H); zocalo(m, W, A, 1.1, True, BL, '#b9b0a2', 0); cables(m, W, 2.65, -.6); ropa(m, .1, 3.2, .75, 8.2)


@kit('ba', 6.0, 3.2, 1, rare=.55)
def muro(m):
    """a lot behind a block wall: plantains and a gate of sheet metal"""
    W, H = 6.0, 2.4; g = O(-1.2, 0, 2.2, 2.1, d=.15); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], '#c7a189', HO, 0, reveal=(CON, GR, 0)); puerta(m, g, 0); m.box(-W / 2, W / 2, -.14, .03, H, H + .08, CON, GR); columnas(m, W, -1.6, H, (-W / 2 + .13, .13, W / 2 - .13)); R = random.Random(12)
    for x, y in ((-1.9, -2.4), (.6, -1.8), (2.1, -2.8)): m.bar((x, y, -.4), (x, y, 3.0), .14, '#7f8a4a', 7, .1); [m.face([(x, y, 3.0), (x + math.cos(a) * .8 - math.sin(a) * .3, y + math.sin(a) * .8 + math.cos(a) * .3, 3.95), (x + math.cos(a) * 2.3, y + math.sin(a) * 2.3, 3.7 + .7 * math.sin(a * 3)), (x + math.cos(a) * .8 + math.sin(a) * .3, y + math.sin(a) * .8 - math.cos(a) * .3, 3.95)], (0, 0, q), ('#5f8a3a', '#6f9a44', '#4f7a34')[i % 3], IR) for i, a in enumerate([R.uniform(0, 6.28) for _ in range(10)]) for q in (1, -1)]


# ============================================================================================== pe: the Sacred Valley
def toritos(m, z, y):
    """the two bulls, the cross and the ladder that keep a house"""
    if m.l == 2: return
    for s in (-1, 1): x = s * .32; m.ball((x, y, z + .2), .13, '#9a5236', .85, 8, 5); m.ball((x + s * .15, y, z + .3), .075, '#9a5236', 1, 6, 4); [m.bar((x + a, y + b, z), (x + a, y + b, z + .15), .028, '#9a5236', 5) for a in (-.07, .07) for b in (-.05, .05)]; [m.bar((x + s * .17, y + b, z + .35), (x + s * .2, y + b * 2, z + .44), .012, '#e6ddc8', 4) for b in (-.04, .04)]
    m.bar((0, y, z), (0, y, z + .75), .018, IRON, 4); m.bar((-.16, y, z + .55), (.16, y, z + .55), .016, IRON, 4)
def cumbre(H, D, out, pitch): return H + .1 + (out + D / 2) * pitch
def inca(m, W, ops, h, batter=.16):
    """the old wall the house stands on, leaning back as they all do"""
    X = -W / 2
    for a, b in sorted((o.x0 - .02, o.x1 + .02) for o in ops if o.z < h) + [(W / 2, W / 2)]:
        if a > X + .02: n = 2 if m.l == 0 else 1; [m.face([(X + (a - X) * i / n, batter + .14, -1.6), (X + (a - X) * (i + 1) / n, batter + .14, -1.6), (X + (a - X) * (i + 1) / n, .05, h), (X + (a - X) * i / n, .05, h)], (0, 1, .1), '#8d877c', IN) for i in range(n)]; m.face([(X, 0, h), (a, 0, h), (a, .05, h), (X, .05, h)], Z, '#8d877c', GR); [m.face([(x, 0, -1.6), (x, batter + .14, -1.6), (x, .05, h), (x, 0, h)], (s, 0, 0), '#857f74', IN) for x, s in ((X, -1), (a, 1))]
        X = max(X, b)
def dintel(m, o, y): m.box(o.x0 - .3, o.x1 + .3, y - .03, y + .07, o.z1, o.z1 + .2, '#6b4a33', WD, skip='b')


@kit('pe', 9.0, 6.7, 2, things=[['panca', -.3, .5]])
def casainca(m):
    """Inca wall below with its trapezoid door, limewashed adobe and a blue balcony above"""
    W, H, D = 9.0, 6.7, 8; d = O(-1.2, .1, 1.5, 2.45, d=.55); s = O(2.6, .1, 1.5, 2.3, d=.5); B = [O(-1.2, 3.75, 1.1, 2.1, d=.2), O(2.6, 4.2, 1.0, 1.3, d=.2), O(-3.5, 4.2, .9, 1.2, d=.2)]; body(m, W, H, D, [d, s] + B); inca(m, W, [d, s], 2.95); [m.box(o.x0 - .28, o.x1 + .28, -.02, .12, o.z1, o.z1 + .42, '#8d877c', GR, skip='b') for o in (d, s)]; porton(m, d, -.2, postigo=False); glazing(m, s, 0, '#4a3222', 1, 2, .8, False)
    for o in B[1:]: ventana(m, o, 0)
    frame(m, B[0], 0, sill=False); porton(m, B[0], 0); balcon(m, -2.7, .3, 3.67, .95, 6.1, 'turned', 1.5, False, baskets=False); alero(m, W, H, D, 1.0, .45); toritos(m, cumbre(H, D, 1.0, .45), -D / 2); lamp(m, .9, 3.35, .5)


@kit('pe', 8.2, 5.9, 2)
def adobe_(m):
    """bare adobe on a stone footing, small windows, a plastered door bay"""
    W, H, D = 8.2, 5.9, 8; d = O(1.5, .1, 1.3, 2.2, d=.35); A = [O(-2.0, 1.1, .9, 1.1, d=.35)]; B = [O(x, 3.7, .95, 1.2, d=.35) for x in (-2.0, 1.5)]; body(m, W, H, D, [d] + A + B, '#b89a78', AD, 0, reveal=('#a88a6a', AD, 0)); inca(m, W, [d], .75, .05); [dintel(m, o, 0) for o in [d] + A + B]; porton(m, d, 0, postigo=False); [porton(m, o, 0) for o in A + B]; alero(m, W, H, D, .9, .45); toritos(m, cumbre(H, D, .9, .45), -D / 2); m.l < 2 and [m.bar((-3.6 + i * .42, .15, 3.1), (-3.6 + i * .42, .18, 2.45), .07, ('#d9a441', '#c97a2e', '#b5532f')[i % 3], 5, .03) for i in range(5)]


@kit('pe', 9.6, 6.6, 2, things=[['tavolini', .2, 1.0], ['vasi', -.44, .42]])
def posada(m):
    """an inn: white above a red band, long balcony with carved rail"""
    W, H, D = 9.6, 6.6, 9; A = [O(-3.1, .1, 1.5, 2.5, d=.25), O(0, .1, 1.7, 2.9, .85, d=.35), O(3.1, .1, 1.5, 2.5, d=.25)]; B = [O(x, 3.5, 1.1, 2.15, d=.18) for x in (-3.1, 0, 3.1)]; body(m, W, H, D, A + B); inca(m, W, A, .9, .05); surround(m, A[1], 0, .26, .08, '#a39a8b', sill=False, foot=True); porton(m, A[1], 0, postigo=False); [(dintel(m, o, 0), glazing(m, o, 0, '#4a3222', 1, 2, .8, False)) for o in (A[0], A[2])]
    for o in B: frame(m, o, 0, sill=False); porton(m, o, 0)
    balcon(m, -W / 2 + .4, W / 2 - .4, 3.42, 1.0, 6.2, 'turned', 2.2); alero(m, W, H, D, 1.2, .42); toritos(m, cumbre(H, D, 1.2, .42), -D / 2); lamp(m, -1.55, 2.95, .5)


@kit('pe', 7.4, 4.0, 1, rare=.1, things=[['costales', .32, .5]])
def chicheria(m):
    """one floor of patched limewash, the red flag on its pole: there is chicha today"""
    W, H, D = 7.4, 4.0, 7; d = O(-1.0, .1, 1.35, 2.25, d=.35); V = [O(1.8, 1.1, 1.0, 1.1, d=.35)]; body(m, W, H, D, [d] + V); inca(m, W, [d], .7, .05); [dintel(m, o, 0) for o in [d] + V]; porton(m, d, 0, half=True); porton(m, V[0], 0); alero(m, W, H, D, .9, .45); toritos(m, cumbre(H, D, .9, .45), -D / 2); m.bar((-2.6, .1, 2.3), (-2.9, 1.5, 3.1), .02, '#8a6a48', 5, mat=WD); m.ball((-2.9, 1.5, 3.1), .17, '#c9302a', 1.1, 7, 5); m.leaves(30, lambda R: (-2.9 + R.gauss(0, .1), 1.5 + R.gauss(0, .1), 3.05 + R.gauss(0, .1)), ('#c9302a', '#e0453a'), .1)


@kit('pe', 6.6, 6.4, 2)
def celeste(m):
    W, H, D = 6.6, 6.4, 8; d = O(-1.5, .1, 1.25, 2.35, d=.3); s = O(1.5, .1, 1.9, 2.4, d=.3); B = [O(x, 3.55, 1.05, 2.05, d=.18) for x in (-1.5, 1.5)]; body(m, W, H, D, [d, s] + B); inca(m, W, [d, s], .8, .05); [dintel(m, o, 0) for o in (d, s)]; porton(m, d, 0); m.face([(s.x0, -.28, .1), (s.x1, -.28, .1), (s.x1, -.28, s.z1), (s.x0, -.28, s.z1)], (0, 1, 0), GLASS, IR, 0, 1, .75); C = ('#c9302a', '#e0a52e', '#2f6a9a', '#b03a7a', '#3a8a5a')
    if m.l < 2: [[m.face([(s.x0 + .1 + i * .36, .1, 2.2), (s.x0 + .42 + i * .36, .1, 2.2), (s.x0 + .42 + i * .36, .12, 1.2), (s.x0 + .1 + i * .36, .12, 1.2)], (0, q, 0), C[i % 5], IR) for q in (1, -1)] and [m.face([(s.x0 + .1 + i * .36, .125, 2.0 - j * .25), (s.x0 + .42 + i * .36, .125, 2.0 - j * .25), (s.x0 + .42 + i * .36, .125, 1.93 - j * .25), (s.x0 + .1 + i * .36, .125, 1.93 - j * .25)], (0, 1, 0), C[(i + j + 2) % 5], IR) for j in range(3)] for i in range(5)]
    for o in B: frame(m, o, 0, sill=False); porton(m, o, 0); balcon(m, o.x - .9, o.x + .9, 3.47, .7, None, 'turned', baskets=False)
    alero(m, W, H, D, 1.0, .45); toritos(m, cumbre(H, D, 1.0, .45), -D / 2); lamp(m, 0, 2.95, .5)


@kit('pe', 6.8, 3.2, 1, rare=.45)
def cancha(m):
    """a courtyard wall of Inca stone topped with adobe, prickly pears along it, a eucalyptus behind"""
    W, H = 6.8, 2.7; g = O(1.0, .1, 1.5, 2.2, d=.5); wall(m, -W / 2, W / 2, -1.6, H, 0, [g], '#b89a78', AD, 0, reveal=('#8d877c', IN, 0)); inca(m, W, [g], 1.75); porton(m, g, -.15, postigo=False); m.box(.0, 2.0, -.1, .14, 2.3, 2.62, '#8d877c', GR, skip='b'); m.face([(-W / 2, .22, H), (W / 2, .22, H), (W / 2, -.25, H + .2), (-W / 2, -.25, H + .2)], (0, .4, 1), '#9a7a5a', AD)
    m.leaves(90, lambda R: (R.uniform(-3.3, 3.3), -.1 + R.gauss(0, .1), H + .35 + R.gauss(0, .15)), ('#7f9a5a', '#6f8a4a', '#8fa86a', '#c9462e'), .2, (0, 1, .3)); m.line([(-1.9, -3, -.4), (-1.8, -3, 4), (-2.0, -3, 8.5)], .16, '#b0a08a', 7); R = random.Random(6); S = [(-1.9 + R.gauss(0, .8), -3 + R.gauss(0, .8), 5.5 + 3.8 * R.random()) for _ in range(12)]; m.leaves(760, lambda R: (lambda c: (c[0] + R.gauss(0, .45), c[1] + R.gauss(0, .45), c[2] + R.gauss(0, .5)))(R.choice(S)), ('#6f8a6a', '#7f9a78', '#5f7a58', '#8fa585'), .26, (0, .3, .4))


NOTE = {'co': 'A Colombian coffee town', 'ct': 'Cartagena’s walled town', 'ba': 'A hillside barrio', 'pe': 'A town of the Sacred Valley'}
if __name__ == '__main__':
    for k in sys.argv[1:] or SETS: T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_andes.py')
