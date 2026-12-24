"""The towns of Lake Geneva's shore: Montreux's hotels, Vevey's old streets, the winegrowers' villages. [lavaux treatment, 24 Dec 2026]
(owner: "clean, varied lake houses"; one stained grey-brown house had made up 45 % of them)

    python3 tools/blender/town/town_leman.py [lm]        → models/town/town-lm.json

lm: a palace of 1900 with awnings on every floor, a guest house with loggias, a corner café, a villa with a round bay, two flats of the belle époque; a
    narrow old house, a bourgeois house with cut corners, a grocer's, a house on arcades; a winegrower's house with its cellar door and outside stair, a
    cellar with a vine over its bench, a garden wall with its gate.
Paint: 1 the wall's, 2 the joinery, 3 the awnings (scene "oldTown.trims"). The surfaces are kept clean: "wear" near 0. Axes and everything else: town.py.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import town as T
T.PL = T.GR = T.IR      # (clean plaster and dressed stone: the sheet's lime and stone grain are mottled blue and brown, which made these towns look derelict)
import town_medi as T2
T2.PL = T2.GR = T.IR
from town import BL, GLASS, GR, IR, IRON, O, OAK, PL, SL, TI, WD, ZN, awning, body, chimney, door, downpipe, eaves, flowerbox, glazing, house, lamp, pot, rows, shutters, steps, surround, wall
from town_medi import iron, mansard, shop
def _ends(m, W, H, D):      # (town.py's flanks had two small windows a wall: at the end of a row that is a blank house)
    n = 3; F = max(1, int((H - 1.6) / 3.05))
    for s in (-1, 1):
        x = s * (W / 2 + .035); q0 = lambda a, b, c, d, col: m.face([(x, a, c), (x, b, c), (x, b, d), (x, a, d)], (s, 0, 0), col, T.IR, 0, 0, ao=.95); q0(-D, 0, 0, .75, '#cdc4b0'); q0(-D, 0, .75, .87, '#e2dac6'); q0(-D, 0, 3.55, 3.78, '#ece6d8'); m.l < 2 and [q0(e0, e1, .87 + i * .62, .87 + i * .62 + .52, '#e2d9c4') for i in range(int((H - 1.4) / .62)) for e0, e1 in ((-(.62 if i % 2 else .42), 0), (-D, -D + (.62 if i % 2 else .42)))]
    for f in range(F):
        z = 1.15 + f * (H - 1.4) / F
        for i in range(n):
            y = -D * (i + .5) / n
            for s in (-1, 1):
                x = s * W / 2; q = lambda a, b, c, d, o, col, paint=0, gloss=0: m.face([(x + s * o, y + a, z + c), (x + s * o, y + b, z + c), (x + s * o, y + b, z + d), (x + s * o, y + a, z + d)], (s, 0, 0), col, T.IR, paint, gloss, ao=.95)
                q(-.64, .64, -.12, 1.62, .02, '#ece6d8'); q(-.48, .48, 0, 1.5, .03, T.GLASS, 0, 1); m.l < 2 and (q(-1.08, -.52, 0, 1.5, .055, '#ffffff', 2), q(.52, 1.08, 0, 1.5, .055, '#ffffff', 2), q(-.025, .025, 0, 1.5, .04, '#f0ece2'))
T.sides = _ends
_mansard = mansard
def mansard(m, W, H, D, xs, h=3.0, slate='#5d656d', top='#8b9297', flat=False):      # (the shared one leaves the roof's ends as bare plaster: a villa is seen from the side)
    _mansard(m, W, H, D, xs, h, slate, top, flat)
    for q in (-1, 1): x = q * (W / 2 + .05); m.face([(x, .12, H + .02), (x, -D, H + .02), (x, -D, H + h + .7), (x, -.9, H + h)], (q, .0, .3), slate, SL); m.box(min(x, x + q * .3), max(x, x + q * .3), -D, .3, H - .3, H, CREAM, IR); m.box(min(x, x + q * .1), max(x, x + q * .1), -D, -.9, H + h - .04, H + h + .10, top, IR)
_eaves = eaves
def eaves(m, W, H, D, out=.75, pitch=.32, raft=.5, gutter=True, col=T.TILE):      # (the shared one leaves the gables blank: a pair of attic windows, an oval over them, a stone course, painted boards along the slopes)
    _eaves(m, W, H, D, out, pitch, raft, gutter, col); top = H + .1 + (out + D / 2) * pitch; mid = -D / 2
    for s in (-1, 1):
        x = s * (W / 2 + .02); F = lambda y0, y1, z0, z1, o, c, paint=0, gloss=0: m.face([(x + s * o, y0, z0), (x + s * o, y1, z0), (x + s * o, y1, z1), (x + s * o, y0, z1)], (s, 0, 0), c, T.IR, paint, gloss, ao=.95)
        F(-D, 0, H - .16, H + .04, .035, CREAM)
        if top - H < 2.2: continue
        for y in (mid - 1.05, mid + 1.05): F(y - .5, y + .5, H + .42, H + 1.72, .03, CREAM); F(y - .37, y + .37, H + .54, H + 1.6, .04, T.GLASS, 0, 1); m.l < 2 and (F(y - .9, y - .42, H + .54, H + 1.6, .06, '#ffffff', 2), F(y + .42, y + .9, H + .54, H + 1.6, .06, '#ffffff', 2), F(y - .025, y + .025, H + .54, H + 1.6, .05, '#f0ece2'))
        z = H + 2.45
        if top - z > .75: n = 14 if m.l == 0 else 8; R = lambda r, o: [(x + s * o, mid + r * math.cos(2 * math.pi * i / n), z + r * 1.2 * math.sin(2 * math.pi * i / n)) for i in range(n)]; m.face(R(.40, .03), (s, 0, 0), CREAM, T.IR); m.face(R(.27, .045), (s, 0, 0), T.GLASS, T.IR, 0, 1)
        for y0, y1, z0, z1 in ((out, mid, H + .1, top), (-D - .3, mid, H + .2, top)): m.face([(x + s * .10, y0, z0 - .24), (x + s * .10, y1, z1 - .24), (x + s * .10, y1, z1 + .02), (x + s * .10, y0, z0 + .02)], (s, 0, 0), '#ffffff', T.IR, 2)
SETS = {}
W_, MOL, MOL2, CREAM, SLATE, RED, FOOT = '#ffffff', '#cfcab8', '#b9b6a4', '#ece6d8', '#6a727a', '#a85f45', '#ddd6c4'      # (MOL: the green-grey sandstone of the lake)
def kit(k, W, H, floors, **meta):
    def add(f): house(W, H, floors, **meta)(f); SETS.setdefault(k, []).append(f.__name__); return f
    return add


def course(m, W, z, h=.18, p=.1, col=CREAM): m.l < 2 and m.box(-W / 2, W / 2, 0, p, z, z + h, col, GR, skip='b')
def quoins(m, W, z0, z1, col=MOL):
    if m.l: return
    for s in (-1, 1): [m.box(s * W / 2 - s * (.62 if j % 2 else .40), s * W / 2, 0, .05, z0 + j * .46 + .02, z0 + j * .46 + .44, col, GR, skip='b') for j in range(int((z1 - z0) / .46))]
def pane(m, o, sur=CREAM, sh=False, lit=.16, head=False, b=.14, box=False, louvre=True):
    """a clean window: pale frame, light timber; shutters flat on the wall"""
    surround(m, o, 0, b, .05, sur, sill=True, key=False); glazing(m, o, 0, '#f0ece2', 2, 2, .8 if m.r.random() < lit else 0)
    if sh: shutters(m, o, 0, 'flat' if m.r.random() < .93 else 'half', louvre, b)
    if head and m.l < 2: m.box(o.x0 - .24, o.x1 + .24, 0, .18, o.z1 + .2, o.z1 + .3, sur, GR, skip='b')
    if box: flowerbox(m, o.x, .2, o.z + .02, o.w)
def blind(m, o, dp=.95):
    """a small sun blind over one window"""
    if m.l == 2: m.face([(o.x0 - .1, .06, o.z1 + .05), (o.x1 + .1, .06, o.z1 + .05), (o.x1 + .1, dp, o.z1 - .6), (o.x0 - .1, dp, o.z1 - .6)], (0, 1, 1), W_, IR, 3); return
    awning(m, o.x0 - .1, o.x1 + .1, o.z1 + .08, dp, .62, 3 if m.l else 5)
def ground(m, n, W, gate, h=2.95, z=.12, w=None, d=.4): X = [-W / 2 + W * (i + .5) / n for i in range(n)]; return X, [O(x, z, 1.6 if i == gate else (w or W / n - .62), h, .55 if i == gate else 0, d=d) for i, x in enumerate(X)]
def fronts(m, G, gate, sur=MOL):
    for i, o in enumerate(G):
        if i == gate: surround(m, o, 0, .2, .08, sur, sill=False, key=True); door(m, o, 0, W_, False, True, 2)
        else: shop(m, o, 0)
def hip(m, W, H, D, rise=3.2, out=.7, col=RED, lucarnes=()):
    """a hipped roof with a deep white-boarded eave, a dormer or two"""
    a, b = W / 2 + out * .35, W / 2 - min(W / 2 - .3, rise * .75); y0, y1, ym = out, -D - .3, -D / 2; z = H + .06
    P = [(-a, y0, z), (a, y0, z), (a, y1, z), (-a, y1, z)]; R0, R1 = (-b, ym, z + rise), (b, ym, z + rise)
    m.face([P[0], P[1], R1, R0], (0, 1, 1), col, TI); m.face([P[2], P[3], R0, R1], (0, -1, 1), col, TI); m.face([P[1], P[2], R1], (1, 0, .6), col, TI); m.face([P[3], P[0], R0], (-1, 0, .6), col, TI)
    m.face([(-a, y0, z - .02), (a, y0, z - .02), (a, -.02, z - .02), (-a, -.02, z - .02)], (0, 0, -1), CREAM, WD); m.box(-a, a, y0 - .04, y0 + .03, z - .16, z + .04, CREAM, WD, skip='b')
    m.box(-W / 2, W / 2, 0, .16, H - .34, H + .05, CREAM, GR, skip='b')
    for x in lucarnes:
        k = 1.45; yb = y0 - k; zb = z + rise * k / (y0 - ym); o = O(x, zb - .05, .95, 1.25, d=.1); wall(m, x - .62, x + .62, zb - .35, zb + 1.45, yb, [o], W_, PL, 1); glazing(m, o, yb, '#f0ece2', 1, 2)
        for s in (-1, 1): m.face([(x + s * .62, yb, zb - .35), (x + s * .62, yb - 2.2, zb - .35), (x + s * .62, yb - 2.2, zb + 1.45), (x + s * .62, yb, zb + 1.45)], (s, 0, 0), W_, PL, 1); m.face([(x, yb + .3, zb + 2.0), (x + s * .85, yb + .3, zb + 1.38), (x + s * .85, yb - 3.0, zb + 1.38), (x, yb - 3.0, zb + 2.0)], (s * .6, 0, 1), col, TI)
        m.face([(x - .62, yb, zb + 1.45), (x + .62, yb, zb + 1.45), (x, yb, zb + 1.92)], (0, 1, 0), W_, PL, 1)


# ============================================================================================== the towns: Montreux
@kit('lm', 17.6, 26.0, 6, rare=.45, things=[['vasi', -.42, .6], ['vasi', .42, .6]])
def palacelac(m):
    """a palace of 1900: five floors of balconies under sun blinds, a mansard with a domed middle"""
    W, H, D = 17.6, 20.0, 13; X, G = ground(m, 5, W, 2, 3.5); F = [[O(x, 4.9 + 3.05 * f, 1.3, 2.35, .4 if f == 0 else 0, d=.26) for x in X] for f in range(5)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, ground=(4.4, FOOT, PL, 0)); fronts(m, G, 2)
    for f, R in enumerate(F):
        for i, o in enumerate(R): pane(m, o, head=f == 0, b=.16); (i + f) % 5 != 3 and blind(m, o)
        if f in (0, 2, 4): iron(m, -W / 2 + .2, W / 2 - .2, 4.72 + 3.05 * f, 1.05, CREAM)
        else: [iron(m, o.x - .95, o.x + .95, o.z - .04, .8, CREAM, brackets=False) for o in R]
    course(m, W, 4.3, .3, .24); quoins(m, W, 4.8, H - .9, CREAM); mansard(m, W, H, D, [x for i, x in enumerate(X) if i != 2], 3.0, SLATE, '#8f979c')
    m.box(-2.0, 2.0, -3.2, .16, H, H + 3.4, W_, PL, skip='u', paint=1); o = O(0, H + .5, 1.7, 2.3, .85, d=.05); glazing(m, O(0, H + .5, 1.7, 2.3, .85, d=-.2), 0, '#f0ece2', 2, 2, .8); m.box(-2.2, 2.2, -3.3, .34, H + 3.4, H + 3.7, CREAM, GR)
    n = 12 if m.l == 0 else 8 if m.l == 1 else 6; Q = [(2.1, 0), (2.05, .7), (1.75, 1.5), (1.15, 2.15), (.35, 2.5), (.16, 3.4)]
    for (r0, z0), (r1, z1) in zip(Q, Q[1:]): m.bar((0, -1.5, H + 3.7 + z0), (0, -1.5, H + 3.7 + z1), r0, SLATE, n, r1, SL)


@kit('lm', 12.4, 19.0, 5, things=[['tavolini', -.28, 1.1], ['tavolini', .28, 1.1]])
def pensionlac(m):
    """a guest house: a glazed ground floor, deep loggias in the middle, blinds, a low slate roof"""
    W, H, D = 12.4, 16.6, 12; X, G = ground(m, 4, W, 3, 2.95); F = [[O(x, 4.35 + 3.05 * f, 1.2, 2.2, d=.24) for x in (X[0], X[3])] for f in range(4)]; L = [O(0, 4.3 + 3.05 * f, 5.0, 2.55, d=1.3) for f in range(4)]
    body(m, W, H, D, G + sum(F, []) + L, W_, PL, 1, ground=(3.8, FOOT, PL, 0)); fronts(m, G, 3)
    for f, R in enumerate(F):
        for o in R: pane(m, o, sh=True, box=f % 2 == 0)
        o = L[f]; m.face([(o.x0, -1.3, o.z), (o.x1, -1.3, o.z), (o.x1, -1.3, o.z1), (o.x0, -1.3, o.z1)], (0, 1, 0), W_, PL, 1, ao=.8)
        for x in (-1.6, 0, 1.6): glazing(m, O(x, o.z + .02, 1.15, 2.2, d=0), -1.28, '#f0ece2', 1, 2, .7 if m.r.random() < .3 else 0)
        iron(m, o.x0 - .1, o.x1 + .1, o.z + .02, .75, CREAM); [m.box(x - .1, x + .1, -.12, .04, o.z, o.z1, CREAM, GR, skip='tu') for x in (-.85, .85)] if m.l < 2 else None
        f < 3 and awning(m, o.x0 - .1, o.x1 + .1, o.z1 + .1, 1.0, .5, 9)
    course(m, W, 3.72, .24, .18); hip(m, W, H, D, 2.8, .8, SLATE)


@kit('lm', 11.0, 17.4, 5, things=[['tavolini', -.36, 1.0], ['tavolini', 0, 1.0], ['vasi', .46, .5]])
def cafelac(m):
    """a café under a long awning, three floors of shuttered windows over it"""
    W, H, D = 11.0, 14.2, 11; X, G = ground(m, 4, W, 3); F = [[O(x, 4.4 + 3.25 * f, 1.15, 2.15 if f < 2 else 1.8, d=.24) for x in X] for f in range(3)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, ground=(3.85, FOOT, PL, 0)); fronts(m, G, 3); awning(m, -W / 2 + .2, X[2] + 1.2, 3.62, 1.9, .55, 14)
    for f, R in enumerate(F): [pane(m, o, sh=True, head=f == 0) for o in R]; f == 0 and iron(m, -W / 2 + .3, W / 2 - .3, 4.24, .8, CREAM)
    course(m, W, 3.76, .22, .16); course(m, W, 7.35); mansard(m, W, H, D, X[::3], 2.5, SLATE, '#8f979c'); lamp(m, 5.0, 3.2, .6)


@kit('lm', 10.4, 18.0, 5)
def epoquelac(m):
    """flats of 1905: a bay window up the front, garlands under the eave, blinds"""
    W, H, D = 10.4, 15.6, 12; X, G = ground(m, 3, W, 1); F = [[O(x, 4.4 + 3.0 * f, 1.2, 2.2, d=.24) for x in (X[0], X[2])] for f in range(4)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, ground=(3.85, CREAM, PL, 0)); fronts(m, G, 1, CREAM)
    for f, R in enumerate(F):
        for i, o in enumerate(R): pane(m, o, head=True); iron(m, o.x - .9, o.x + .9, o.z - .04, .7, CREAM, brackets=False); (f + i) % 3 and blind(m, o)
    b = [(-1.55, 0), (-1.0, .95), (1.0, .95), (1.55, 0)]; z0, z1 = 4.1, 13.4
    for (a, c), (e, g) in zip(b, b[1:]):
        N = (c - g, e - a, 0); m.face([(a, c, z0), (e, g, z0), (e, g, z1), (a, c, z1)], N, W_, PL, 1); u = lambda t, z, q=.03: (a + (e - a) * t + N[0] / math.hypot(*N[:2]) * q, c + (g - c) * t + N[1] / math.hypot(*N[:2]) * q, z)
        for f in range(3): zz = 4.75 + 3.0 * f; t0, t1 = (.16, .84); m.face([u(t0 - .06, zz - .1), u(t1 + .06, zz - .1), u(t1 + .06, zz + 2.1), u(t0 - .06, zz + 2.1)], N, CREAM, GR); m.face([u(t0, zz, .05), u(t1, zz, .05), u(t1, zz + 2.0, .05), u(t0, zz + 2.0, .05)], N, GLASS, IR, 0, 1, .6 if m.r.random() < .25 else 0)
    m.face([(x, y, z0) for x, y in b], (0, 0, -1), CREAM, GR); m.face([(x, y, z1) for x, y in b], (0, 0, 1), CREAM, GR); iron(m, -1.5, 1.5, z1 + .06, .95, CREAM, brackets=False); o = O(0, 13.5, 1.2, 1.5, d=.0); glazing(m, o, .03, '#f0ece2', 1, 2)
    course(m, W, 3.76, .22, .16); hip(m, W, H, D, 2.8, .8, RED, (0,)); m.l == 0 and [m.box(-W / 2 + .5 + i * .8, -W / 2 + .95 + i * .8, 0, .06, H - .85, H - .5, CREAM, GR, skip='b') for i in range(12)]


# ============================================================================================== Vevey
@kit('lm', 6.4, 14.8, 4)
def etroitelac(m):
    """a narrow old house: a shop, two windows a floor, plain shutters"""
    W, H, D = 6.4, 12.0, 11; G = [O(-1.0, .12, 3.2, 2.75, d=.4), O(2.1, .12, 1.15, 2.6, d=.34)]; F = [[O(x, 4.0 + 2.75 * f, 1.05, 1.75, d=.22) for x in (-1.5, 1.5)] for f in range(3)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, ground=(3.55, FOOT, PL, 0)); shop(m, G[0], 0); surround(m, G[1], 0, .16, .05, MOL2, sill=False); door(m, G[1], 0, W_, paint=2)
    for f, R in enumerate(F): [pane(m, o, MOL, True, box=f == 0, louvre=f != 1) for o in R]
    course(m, W, 3.46, .16, .1, MOL); eaves(m, W, H, D, .85, .62, .55, col=RED); downpipe(m, W / 2 - .16, H, .85)


@kit('lm', 9.4, 14.6, 4)
def bourgeoislac(m):
    """a merchant's house of the 1700s: sandstone corners, a round-headed door, five even windows, a hipped roof"""
    W, H, D = 9.4, 11.6, 11; X = (-3.3, 0, 3.3); G = [O(-3.3, 1.0, 1.25, 1.9, .25, d=.28), O(0, .3, 1.6, 2.9, .8, d=.42), O(3.3, 1.0, 1.25, 1.9, .25, d=.28)]; F = [O(x, 4.6 + 3.3 * f, 1.15, 2.05 - .2 * f, .2, d=.24) for f in range(2) for x in X]
    body(m, W, H, D, G + F, W_, PL, 1, base=.6); quoins(m, W, .6, H - .4); surround(m, G[1], 0, .28, .1, MOL, sill=False, key=True, foot=True); door(m, G[1], 0, W_, True, False, 2); steps(m, 0, 2.2, 2)
    for o in G[::2] + F: pane(m, o, MOL, o.z > 2, b=.18)
    course(m, W, 4.0, .18, .1, MOL); hip(m, W, H, D, 3.0, .75, RED, (-2.2, 2.2)); lamp(m, 1.6, 3.4, .7)


@kit('lm', 8.4, 13.2, 4, things=[['vasi', .42, .4], ['bici', -.42, .4]])
def epicerielac(m):
    """a grocer's: a painted shop front under a striped awning, flower boxes above"""
    W, H, D = 8.4, 10.6, 11; X, G = ground(m, 3, W, 2, 2.75); F = [[O(x, 4.05 + 3.1 * f, 1.1, 1.9, d=.22) for x in X] for f in range(2)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, ground=(3.6, W_, PL, 1)); fronts(m, G, 2); awning(m, X[0] - 1.25, X[1] + 1.25, 3.42, 1.5, .5, 10)
    for f, R in enumerate(F): [pane(m, o, sh=True, box=True) for o in R]
    course(m, W, 3.62); eaves(m, W, H, D, .8, .6, .55, col=RED); downpipe(m, -W / 2 + .16, H, .8); chimney(m, 2.0, -3.5, H + 1.8)


@kit('lm', 12.0, 14.6, 4, rare=.3, things=[['vasi', -.5, .5], ['vasi', .5, .5]])
def arcadelac(m):
    """a house on arcades, as round Vevey's market: four arches, a deep walk behind, lit shops"""
    W, H, D = 12.0, 11.8, 12; X = [-4.5, -1.5, 1.5, 4.5]; G = [O(x, 0, 2.35, 3.5, 1.17, d=2.3) for x in X]; F = [[O(x, 4.9 + 3.2 * f, 1.15, 2.05 if f == 0 else 1.8, d=.24) for x in X] for f in range(2)]
    body(m, W, H, D, G + sum(F, []), W_, PL, 1, ground=(4.2, FOOT, PL, 0))
    for i, o in enumerate(G): surround(m, o, 0, .26, .07, MOL2, sill=False, key=True, foot=True); m.face([(o.x0, -2.3, 0), (o.x1, -2.3, 0), (o.x1, -2.3, o.z1), (o.x0, -2.3, o.z1)], (0, 1, 0), FOOT, PL, ao=.8); glazing(m, O(o.x, .5, 1.8, 2.1, d=0), -2.27, '#5a4632', 1, 2, .9, False)
    for f, R in enumerate(F): [pane(m, o, MOL, True, head=f == 0) for o in R]
    course(m, W, 4.15, .24, .16, MOL); quoins(m, W, 4.5, H - .4); hip(m, W, H, D, 2.9, .75, RED, (-3, 0, 3)); m.l < 2 and lamp(m, 0, 3.6, -1.1)


# ============================================================================================== the wine villages
@kit('lm', 9.6, 12.0, 3, things=[['vasi', .46, .5]])
def vigneronlac(m):
    """a winegrower's house: the cellar's round door at the street, a stair up to the front door, a vine along the wall"""
    W, H, D = 9.6, 9.4, 11; c = O(-2.4, .06, 2.5, 2.7, 1.2, d=.5); d = O(2.4, 1.5, 1.15, 2.2, .3, d=.3); F = rows((-3.1, -1.2), 4.0, 1.05, 1.65, d=.22) + rows((2.4,), 4.7, 1.05, 1.5, d=.22) + rows((-3.1, 0, 3.1), 7.0, 1.0, 1.4, d=.22)
    body(m, W, H, D, [c, d] + F, W_, PL, 1, base=.7); surround(m, c, 0, .28, .07, MOL, sill=False, key=True, foot=True); door(m, c, 0, W_, True, False, 2); surround(m, d, 0, .16, .05, MOL, sill=False); door(m, d, 0, W_, paint=2)
    n = 8
    for i in range(n): m.box(3.1 + (i - n) * .0 + 1.55 - (n - i) * .0 - .3 * (n - 1 - i) - .02 - .1, 4.75, .02, 1.05, -.4 if i == 0 else .19 * i, .19 * (i + 1), MOL2, GR, skip='bu') if False else None
    m.box(1.6, 3.2, .02, 1.1, -.5, 1.5, MOL, BL, skip='bu')
    for i in range(7): m.box(3.2 + .24 * i, 3.2 + .24 * (i + 1), .02, 1.1, -.5, 1.5 - .2 * (i + 1), MOL, GR, skip='bu')
    if m.l < 2: m.bar((1.65, 1.05, 2.45), (3.2, 1.05, 2.45), .022, IRON, 4); m.bar((3.2, 1.05, 2.45), (4.7, 1.05, 1.2), .022, IRON, 4); [m.bar((x, 1.05, 1.5 if x < 3.2 else 1.5 - (x - 3.2) * .83), (x, 1.05, 2.45 if x < 3.2 else 2.45 - (x - 3.2) * .83), .014, IRON, 3) for x in [1.65 + .22 * i for i in range(14)]]
    [pane(m, o, MOL, True, box=o.z < 5) for o in F]; m.leaves(170, lambda R: (R.uniform(-4.4, .9), .1 + abs(R.gauss(0, .1)), 3.35 + R.gauss(0, .16)), ('#5d7a36', '#4c6a2c', '#74903f', '#8a9a45'), .15); m.l < 2 and m.line([(-4.5, .08, 0), (-4.45, .08, 1.8), (-4.3, .08, 3.3), (.8, .08, 3.35)], .035, '#5a4634', 5)
    eaves(m, W, H, D, .9, .72, .55, col=RED); downpipe(m, -W / 2 + .1, H, .9) if False else None; chimney(m, 1.8, -3.5, H + 2.0); lamp(m, .35, 2.7, .6)


@kit('lm', 7.4, 10.4, 3, things=[['panca', .28, .4]])
def caveaulac(m):
    """a cellar where wine is poured: a low arch, two barrels, a painted gable"""
    W, H, D = 7.4, 8.0, 11; c = O(-1.2, .06, 2.2, 2.5, 1.1, d=.45); w = O(2.2, 1.0, 1.1, 1.4, d=.25); F = rows((-2.0, 0.2, 2.4), 3.7, .95, 1.5, d=.22) + rows((-1.0, 1.3), 6.1, .9, 1.15, d=.2)
    body(m, W, H, D, [c, w] + F, W_, PL, 1, base=.6); surround(m, c, 0, .26, .07, MOL, sill=False, key=True, foot=True); door(m, c, 0, W_, True, True, 2); [pane(m, o, MOL, True, box=o.z < 5) for o in [w] + F]
    if m.l < 2:
        for x in (1.1, 3.1): [m.bar((x, .45, z0), (x, .45, z1), r0, '#8a5f3a', 12 if m.l == 0 else 7, r1, WD, caps=z1 > .8) for z0, z1, r0, r1 in ((0, .42, .25, .32), (.42, .86, .32, .25))]; [m.bar((x, .45, z), (x, .45, z + .05), .325 if .2 < z < .7 else .28, IRON, 10) for z in (.12, .62)]
    eaves(m, W, H, D, .85, .75, .5, col=RED); lamp(m, .5, 2.9, .6)


# ============================================================================================== villas between the towns: seen from all sides
def terrace(m, W, d=2.4, h=.45): m.box(-W / 2 + .6, W / 2 - .6, 0, d, -1.4, h, FOOT, IR, skip='bu'); m.l < 2 and [m.box(x - .2, x + .2, d - .4, d, h, h + .85, CREAM, IR, skip='u') for x in (-W / 2 + .8, -1.1, 1.1, W / 2 - .8)]


@kit('lm', 13.0, 11.6, 2)
def villalac(m):
    """a villa of 1890: two floors under a hipped roof, a tower with a pointed cap at one corner, a terrace"""
    W, H, D = 13.0, 7.0, 10.5; X = (-4.6, -1.6, 1.4); G = [O(-4.6, 1.0, 1.2, 1.75, d=.24), O(-1.6, .46, 1.3, 2.5, .3, d=.3), O(1.4, 1.0, 1.2, 1.75, d=.24)]; F = rows(X, 4.4, 1.15, 1.7, d=.24); body(m, W, H, D, G + F, W_, PL, 1, base=.45)
    surround(m, G[1], 0, .18, .06, CREAM, sill=False); door(m, G[1], 0, W_, False, True, 2); [pane(m, o, sh=True, box=o.z > 4) for o in G[::2] + F]; terrace(m, W - 1); hip(m, W, H, D, 2.7, .75, RED, (-2.6,)); iron(m, -2.9, -.3, 4.3, 1.0, CREAM)
    c = (4.6, -1.0); r = 1.95; n = 12 if m.l == 0 else 8; m.bar((*c, -1.4), (*c, 9.4), r, W_, n, r, PL, paint=1); m.bar((*c, 9.2), (*c, 9.5), r + .25, CREAM, n, r + .25, IR, caps=True); m.bar((*c, 9.5), (*c, 13.4), r + .3, RED, n, .05, TI)
    for z in (1.0, 4.4, 7.4):
        for a in (70, 110, 20): t = math.radians(a); u = lambda w, dz, k: (c[0] + (r + k) * math.cos(t) - w * math.sin(t), c[1] + (r + k) * math.sin(t) + w * math.cos(t), z + dz); N = (math.cos(t), math.sin(t), 0); k0 = r * (1 - math.cos(math.pi / n)); m.face([u(-.42, -.1, .02), u(.42, -.1, .02), u(.42, 1.6, .02), u(-.42, 1.6, .02)], N, CREAM, IR); m.face([u(-.32, 0, .04), u(.32, 0, .04), u(.32, 1.5, .04), u(-.32, 1.5, .04)], N, GLASS, IR, 0, 1, .6 if a == 70 and z > 4 else 0)


@kit('lm', 14.4, 10.4, 3)
def manoirlac(m):
    """a country house: five even windows, a middle bay with a pediment, a mansard of slate"""
    W, H, D = 14.4, 6.8, 11; X = (-5.6, -2.9, 0, 2.9, 5.6); G = [O(x, .5 if i == 2 else .95, 1.4 if i == 2 else 1.2, 2.6 if i == 2 else 1.9, .5 if i == 2 else 0, d=.26) for i, x in enumerate(X)]; F = rows(X, 4.1, 1.15, 1.8, d=.24); body(m, W, H, D, G + F, W_, PL, 1, base=.5)
    for i, o in enumerate(G + F): (surround(m, o, 0, .2, .07, CREAM, sill=False, key=True), door(m, o, 0, W_, False, True, 2)) if i == 2 else pane(m, o, sh=i != 7, head=i > 4)
    quoins(m, W, .5, H - .7, CREAM); course(m, W, 3.6); terrace(m, W); mansard(m, W, H, D, (-5.6, -2.9, 2.9, 5.6), 2.5, SLATE, '#8f979c'); m.box(-1.9, 1.9, -.6, .5, H - .1, H + .15, CREAM, IR); m.face([(-1.9, .45, H + .15), (1.9, .45, H + .15), (0, .45, H + 1.7)], (0, 1, 0), W_, PL, 1); [m.face([(s * 2.05, .6, H + .1), (0, .6, H + 1.85), (0, -1.2, H + 1.85), (s * 2.05, -1.2, H + .1)], (s, 0, 1), SLATE, SL) for s in (-1, 1)]; iron(m, -1.2, 1.2, 4.0, .9, CREAM)


@kit('lm', 11.6, 9.2, 2)
def pavillonlac(m):
    """a garden house: a glazed veranda across the front, a balcony over it, a wide tiled roof with its gable to the lake"""
    W, H, D = 11.6, 6.2, 10; F = rows((-3.6, 0, 3.6), 3.7, 1.3, 1.9, d=.24); body(m, W, H, D, F, W_, PL, 1, base=.4); [pane(m, o, sh=True) for o in F]
    v = 2.2; m.box(-W / 2 + .8, W / 2 - .8, 0, v, -1.4, .5, FOOT, IR, skip='bu'); m.box(-W / 2 + .8, W / 2 - .8, 0, v, 2.95, 3.2, CREAM, IR, skip='b'); n = 8
    for i in range(n + 1): x = -W / 2 + .85 + (W - 1.7) * i / n; m.box(x - .05, x + .05, v - .12, v - .02, .5, 2.95, '#f4f0e6', IR, skip='u')
    m.face([(-W / 2 + .85, v - .08, .5), (W / 2 - .85, v - .08, .5), (W / 2 - .85, v - .08, 2.95), (-W / 2 + .85, v - .08, 2.95)], (0, 1, 0), GLASS, IR, 0, 1, .5); m.box(-W / 2 + .8, W / 2 - .8, v - .16, v, 1.15, 1.25, '#f4f0e6', IR, skip='b'); [m.face([(s * (W / 2 - .82), 0, .5), (s * (W / 2 - .82), v, .5), (s * (W / 2 - .82), v, 2.95), (s * (W / 2 - .82), 0, 2.95)], (s, 0, 0), GLASS, IR, 0, 1, .3) for s in (-1, 1)]
    iron(m, -W / 2 + .8, W / 2 - .8, 3.22, v, CREAM, brackets=False); pk, a, z = 3.0, W / 2 + .9, H - .45
    m.face([(-W / 2, 0, H), (W / 2, 0, H), (0, 0, H + pk)], (0, 1, 0), W_, PL, 1); m.face([(-W / 2, -D, H), (W / 2, -D, H), (0, -D, H + pk)], (0, -1, 0), W_, PL, 1)
    for s in (-1, 1): m.face([(0, 1.3, H + pk + .12), (s * a, 1.3, z), (s * a, -D - .7, z), (0, -D - .7, H + pk + .12)], (s, 0, 1.6), RED, TI); m.face([(0, 1.3, H + pk), (s * a, 1.3, z - .12), (s * a, -D - .7, z - .12), (0, -D - .7, H + pk)], (-s, 0, -1.6), '#e9e0cc', WD); [m.face([(0, y, H + pk - .1), (s * a, y, z - .22), (s * a, y, z + .02), (0, y, H + pk + .14)], (0, 1 if y > 0 else -1, 0), W_, WD, 2) for y in (1.3, -D - .7)]
    o = O(0, H + .5, 1.1, 1.3, d=0); surround(m, o, 0, .12, .05, CREAM); glazing(m, O(0, H + .5, 1.1, 1.3, d=-.03), 0, '#f0ece2', 1, 2)


@kit('lm', 8.0, 5.2, 1, rare=.5)
def jardinlac(m):
    """a garden between two houses: a rendered wall with a stone coping, an iron gate, roses over it"""
    W = 8.0; g = O(0, .02, 1.7, 2.4, d=.3); wall(m, -W / 2, W / 2, -1.2, 1.9, 0, [O(0, .02, 1.7, 1.87, d=.3)], W_, PL, 1); m.face([(-W / 2, -.32, -1.2), (W / 2, -.32, -1.2), (W / 2, -.32, 1.9), (-W / 2, -.32, 1.9)], (0, -1, 0), W_, PL, 1)
    for a, b in ((-W / 2, -.85), (.85, W / 2)): m.box(a, b, -.38, .08, 1.9, 2.02, MOL, GR)
    for x in (-1.05, 1.05): m.box(x - .22, x + .22, -.4, .12, -.8, 2.5, MOL, GR, skip='u'); m.ball((x, -.14, 2.72), .24, MOL, 1, 9, 6, mat=GR)
    if m.l < 2: [m.bar((x, -.14, .1), (x, -.14, 2.0 + .3 * math.cos(x * 1.8)), .014, IRON, 3) for x in [-.78 + .13 * i for i in range(13)]]; [m.bar((-.82, -.14, z), (.82, -.14, z), .02, IRON, 4) for z in (.25, 1.8)]
    m.leaves(260, lambda R: (R.uniform(-W / 2, W / 2), R.gauss(-.3, .22), 2.0 + abs(R.gauss(0, .24))), ('#4f7038', '#3f5f30', '#6a8a45', '#e6b0b8', '#f0e4e0', '#d97a8a'), .15)
    for x, h in ((-2.7, 3.6), (2.6, 4.1)): m.bar((x, -2.6, -.6), (x, -2.6, h - .8), .12, '#6b5844', 6, .08); m.leaves(170, lambda R, x=x, h=h: (x + R.gauss(0, .62), -2.6 + R.gauss(0, .6), h + R.gauss(0, .5)), ('#55752f', '#47672c', '#6d8c3c', '#7d9a48'), .3, (0, .5, .8))


NOTE = {'lm': 'Lake Geneva: Montreux, Vevey and the wine villages'}
if __name__ == '__main__':
    k = 'lm'; T.write(f'models/town/town-{k}.json', SETS[k], f'{NOTE[k]}: tools/blender/town/town_leman.py', [a for a in sys.argv[1:] if a in SETS[k]])
    sys.path.insert(0, os.path.join(T.ROOT, 'tools')); from pack_town import pack; pack(os.path.join(T.ROOT, f'models/town/town-{k}.json'))
