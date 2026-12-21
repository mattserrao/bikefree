"""Ascenso (KM 18, Cali) — the route's Blender kit (models/ascenso/kit.json). [ascenso polish, 12 Dec 2026]

Owner, 12 Dec: "Building detail is poor, needs more blender work." Built with kitlib (tools/blender/osnabrueck/kitlib.py:
Z up, metres, real scale, vertex colours, explicit LODs), placed by the scene ("kits", "place"; js/world/stylized-terrain.js
and roadside heroFronts):

  as_casa0 … as_casa7   whole barrio houses for the rows that face the road (Terrón Colorado, Vista Hermosa, Patio
                        Bonito): two or three storeys built a floor at a time — painted render or bare orange hollow
                        brick between grey columns and slab edges, a tienda's roll-up shutter or a metal door and a barred
                        window on the ground floor, barred windows above, a cast balcony with an iron rail and washing on
                        the line, a zinc awning, an outside stair to the upper flat, a flat roof with the black water
                        tank, the next floor's columns and rebar, a satellite dish; a 2.5 m plinth below the foot for the
                        slope. Origin: the footprint's centre on the ground; the front faces +Y (the road)
  as_fx_*               the same facade pieces on their own (shutter, reja, metal door, balcony, awning, stair, tank,
                        dish), for the gallery and for other places
  as_iglesia            a barrio church after the Iglesia San Ignacio de Loyola's type (whitewashed front, one bell
                        tower, a gable of clay tile; the real one's details are not documented in the sources used)
  as_bomberos           a fire station (two bays with red roll-up doors, the hose tower)
  as_escuela            a two-storey rural school (open corridors, blue rail, a fence)
  as_bomba              a fuel station: a canopy on four columns, two pump islands, a shop (invented colours, no brand)
  as_restaurante        a roadside restaurant at KM 18 (a corredor on posts, a clay-tile roof, plastic tables)
  as_kiosko             an arepa and chocolate stand (a grill and a counter under a zinc roof)
  as_frutas             a fruit stand (crates of mangos, lulos, granadillas, bananas)
  as_mesas              a set of plastic tables and chairs
  as_moto               a parked motorbike
  as_banca              a plain concrete bench (the Mirador)
  as_gruta              a Virgin's grotto at a bend
  as_cerca              6 m of pasture fence on living posts, barbed wire
  as_arco               the SALIDA arch (two legs and a beam; the lettering is the race's banner atlas, not here)
  as_podio              the finish podium (three steps)
  as_carro              a team car with bikes on its roof rack
  as_andamio            the TV scaffold tower at the line
  as_torre_at           [km18 feel] a high-tension lattice tower (Vista Hermosa's hill)
  as_llantas            [km18 feel] a row of painted-tyre planters on a verge

    BLENDER_PY=python3 python3 tools/blender/ascenso/ascenso.py
"""
import math, os, random, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'osnabrueck'))
import kitlib as K

K.reset(1818)
R = random.Random(1818)

CONC, CONC_D, SLAB = '#b6b1a7', '#9c978d', '#a8a399'
GRY = ('#8c8e90', '#85878a', '#939597', '#7e8083')   # ([km18 finish, 14 Dec] owner: the bridge's bank and pier concrete grey, textured — it read cream)
BRICK, BRICK_D, MORTAR = '#b4643f', '#9c5333', '#c8a688'
IRON, ZINC, ZINC_D, GLASS, DARK = '#26282b', '#a9adb0', '#8c9093', '#2c3a44', '#1c1e20'
TANK = '#1e2124'
WALLS = ['#e8dfcc', '#d9bf6a', '#93b6c6', '#d99a82', '#a9c4b0', '#d9b0b0', '#ece8df', '#cfc5b0']   # ([km18 realism] softer, sun-faded paint)
TRIMS = ['#2f6fa8', '#5a3a2a', '#f4f1ea', '#f2ede2', '#3a5a48', '#f4f1ea', '#c83a32', '#3d6e4a']
CLOTH = ['#e8473c', '#3c78d8', '#f2c418', '#ffffff', '#5bbf6a', '#e889b8', '#7a52c8']


def bx(M, x0, x1, y0, y1, z0, z1, col, skip=()):
    """An axis-aligned box as faces (counter-clockwise from outside); skip: 'b','t','n','s','e','w' faces left out."""
    a, b = (x0, x1) if x0 < x1 else (x1, x0)
    c, d = (y0, y1) if y0 < y1 else (y1, y0)
    e, f = (z0, z1) if z0 < z1 else (z1, z0)
    if 'b' not in skip: M.quad((a, c, e), (a, d, e), (b, d, e), (b, c, e), col)
    if 't' not in skip: M.quad((a, c, f), (b, c, f), (b, d, f), (a, d, f), col)
    if 's' not in skip: M.quad((a, c, e), (b, c, e), (b, c, f), (a, c, f), col)
    if 'n' not in skip: M.quad((b, d, e), (a, d, e), (a, d, f), (b, d, f), col)
    if 'w' not in skip: M.quad((a, d, e), (a, c, e), (a, c, f), (a, d, f), col)
    if 'e' not in skip: M.quad((b, c, e), (b, d, e), (b, d, f), (b, c, f), col)


def cyl(M, x, y, z0, z1, r, col, seg=8):
    pts = [(x + math.cos(k / seg * 6.2832) * r, y + math.sin(k / seg * 6.2832) * r) for k in range(seg)]
    for k in range(seg):
        (ax, ay), (bx_, by) = pts[k], pts[(k + 1) % seg]
        M.quad((ax, ay, z0), (bx_, by, z0), (bx_, by, z1), (ax, ay, z1), col)
    M.face([(px, py, z1) for px, py in pts], col)
    M.face([(px, py, z0) for px, py in reversed(pts)], col)


# ---------------------------------------------------------------- facade pieces (on the front wall, y = Y)
def shutter(M, x, Y, z, w, h, col, lod):
    """A tienda's roll-up steel shutter: its box at the top, the slats (near), the guides."""
    bx(M, x - w / 2 - .06, x + w / 2 + .06, Y, Y + .26, z + h, z + h + .32, CONC_D if lod else ZINC_D)
    bx(M, x - w / 2, x + w / 2, Y, Y + .04, z, z + h, col)
    if lod == 0:
        for k in range(int(h / .16)):
            zz = z + .08 + k * .16
            bx(M, x - w / 2, x + w / 2, Y + .04, Y + .06, zz, zz + .03, ZINC_D)
        for sx in (-1, 1): bx(M, x + sx * (w / 2 + .03), x + sx * (w / 2 + .07), Y, Y + .08, z, z + h, IRON)


def reja(M, x, Y, z, w, h, lod, frame='#f4f1ea'):
    """A window behind its iron bars (rejas): the reveal, the glass, the frame, the bars."""
    bx(M, x - w / 2, x + w / 2, Y - .05, Y + .01, z, z + h, GLASS)
    if lod >= 2: return
    bx(M, x - w / 2 - .08, x + w / 2 + .08, Y, Y + .04, z - .08, z, CONC)        # the sill
    bx(M, x - w / 2 - .05, x + w / 2 + .05, Y, Y + .03, z + h, z + h + .05, frame)
    if lod == 1:
        bx(M, x - w / 2, x + w / 2, Y + .02, Y + .05, z, z + h, IRON, skip=('b', 't'))
        return
    for sx in (-1, 1): bx(M, x + sx * w / 2 - .025, x + sx * w / 2 + .025, Y, Y + .03, z, z + h, frame)
    n = max(3, int(w / .14))
    for k in range(n + 1):
        xx = x - w / 2 + w * k / n
        bx(M, xx - .012, xx + .012, Y + .08, Y + .1, z - .02, z + h + .02, IRON)
    for zz in (z + .02, z + h * .5, z + h - .02): bx(M, x - w / 2 - .03, x + w / 2 + .03, Y + .08, Y + .11, zz - .015, zz + .015, IRON)
    # a curl on top (the barrio's decorated rejas)
    for k in range(3): bx(M, x - .25 + k * .25 - .05, x - .25 + k * .25 + .05, Y + .08, Y + .1, z + h - .12, z + h - .08, IRON)


def puerta(M, x, Y, z, w, h, col, lod):
    """A steel street door: panels, a little grille high up."""
    bx(M, x - w / 2, x + w / 2, Y, Y + .05, z, z + h, col)
    if lod: return
    bx(M, x - w / 2 + .1, x + w / 2 - .1, Y + .05, Y + .07, z + .15, z + h * .55, CONC_D)
    bx(M, x - w / 2 + .15, x + w / 2 - .15, Y + .05, Y + .07, z + h * .65, z + h - .2, IRON)
    bx(M, x + w / 2 - .18, x + w / 2 - .1, Y + .05, Y + .12, z + 1.0, z + 1.06, '#c9b14a')


def balcon(M, x, Y, z, w, d, lod, wall):
    """A cast balcony: the slab, an iron rail (or a parapet in the wall's colour), washing on a line."""
    bx(M, x - w / 2, x + w / 2, Y, Y + d, z - .14, z, SLAB)
    if lod >= 2: return
    iron = R.random() < .6
    if iron:
        bx(M, x - w / 2, x + w / 2, Y + d - .04, Y + d, z + .9, z + .95, IRON)
        if lod == 0:
            for k in range(int(w / .12) + 1):
                xx = x - w / 2 + k * .12
                bx(M, xx - .01, xx + .01, Y + d - .03, Y + d - .01, z, z + .9, IRON)
            for sx in (-1, 1):
                for k in range(int(d / .12) + 1):
                    yy = Y + k * .12
                    bx(M, x + sx * w / 2 - .01, x + sx * w / 2 + .01, yy - .01, yy + .01, z, z + .9, IRON)
        else: bx(M, x - w / 2, x + w / 2, Y + d - .02, Y + d, z, z + .9, IRON, skip=('b', 't'))
    else:
        bx(M, x - w / 2, x + w / 2, Y + d - .1, Y + d, z, z + .95, wall)
        for sx in (-1, 1): bx(M, x + sx * w / 2 - .1 * sx, x + sx * w / 2, Y, Y + d, z, z + .95, wall)
    if lod == 0 and R.random() < .75:
        # the washing line across the balcony and what hangs on it
        bx(M, x - w / 2 + .1, x + w / 2 - .1, Y + d * .55, Y + d * .55 + .01, z + 1.75, z + 1.76, '#dddddd')
        xx = x - w / 2 + .3
        while xx < x + w / 2 - .4:
            cw, ch = .35 + R.random() * .3, .45 + R.random() * .35
            bx(M, xx, xx + cw, Y + d * .55 - .01, Y + d * .55 + .02, z + 1.75 - ch, z + 1.75, R.choice(CLOTH))
            xx += cw + .12 + R.random() * .2


def tejadillo(M, x, Y, z, w, d, lod):
    """A zinc awning on two iron brackets, sloping out."""
    hi, lo = z, z - .35
    M.quad((x - w / 2, Y, hi), (x + w / 2, Y, hi), (x + w / 2, Y + d, lo), (x - w / 2, Y + d, lo), ZINC)
    M.quad((x + w / 2, Y, hi - .02), (x - w / 2, Y, hi - .02), (x - w / 2, Y + d, lo - .02), (x + w / 2, Y + d, lo - .02), ZINC_D)
    if lod == 0:
        for k in range(int(w / .2)):
            xx = x - w / 2 + k * .2 + .1
            M.quad((xx - .02, Y, hi + .015), (xx + .02, Y, hi + .015), (xx + .02, Y + d, lo + .015), (xx - .02, Y + d, lo + .015), ZINC_D)
        for sx in (-1, 1): bx(M, x + sx * (w / 2 - .1) - .02, x + sx * (w / 2 - .1) + .02, Y, Y + d * .9, lo + .05, lo + .09, IRON)


def tanque(M, x, y, z, lod):
    """The black 1,000-litre tank on a block stand."""
    bx(M, x - .5, x + .5, y - .5, y + .5, z, z + .45, CONC_D)
    cyl(M, x, y, z + .45, z + 1.5, .55, TANK, 12 if lod == 0 else 6)
    if lod == 0: cyl(M, x, y, z + 1.5, z + 1.62, .3, TANK, 8)


def antena(M, x, y, z, lod):
    """A satellite dish on a short pole."""
    if lod >= 2: return
    bx(M, x - .02, x + .02, y - .02, y + .02, z, z + .9, IRON)
    seg = 8 if lod == 0 else 5
    pts = [(x + math.cos(k / seg * 6.2832) * .32, y + .08, z + .9 + math.sin(k / seg * 6.2832) * .32) for k in range(seg)]
    M.face(pts[::-1], '#e8e8e4'); M.face(pts, '#d4d4d0')


def escalera(M, x0, x1, y, z1, lod, side=1):
    """An outside concrete stair up the side of the house (along x), with an iron rail."""
    n = max(6, int(z1 / .19))
    run = (x1 - x0) / n
    for k in range(n):
        xa = x0 + k * run
        bx(M, xa, xa + run + .02, y, y + .95 * side, 0 if lod else (k + 1) * z1 / n - .2, (k + 1) * z1 / n, CONC if k % 2 else CONC_D)
    if lod == 0:
        for k in range(0, n + 1, 2):
            xa = x0 + k * run
            bx(M, xa - .015, xa + .015, y + .92 * side, y + .95 * side, k * z1 / n, k * z1 / n + .95, IRON)
        # the handrail, a rising beam
        M.merge(beam_mesh((x0, y + .935 * side, .95), (x1, y + .935 * side, z1 + .95), .03, .03, IRON))


def beam_mesh(a, b, w, h, col):
    """A box from a to b as faces (Mesh)."""
    M = K.Mesh('beam')
    ax, ay, az = a; bx_, by, bz = b
    dx, dy, dz = bx_ - ax, by - ay, bz - az
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1
    ux, uy, uz = dx / L, dy / L, dz / L
    # a side vector (horizontal, perpendicular), an up vector
    sx, sy, sz = -uy, ux, 0
    sl = math.hypot(sx, sy) or 1; sx, sy = sx / sl * w / 2, sy / sl * w / 2
    vx, vy, vz = uy * sz - uz * sy, uz * sx - ux * sz, ux * sy - uy * sx
    vl = math.sqrt(vx * vx + vy * vy + vz * vz) or 1; vx, vy, vz = vx / vl * h / 2, vy / vl * h / 2, vz / vl * h / 2
    c = lambda p, i, j: (p[0] + sx * i + vx * j, p[1] + sy * i + vy * j, p[2] + sz * i + vz * j)
    A = [c(a, i, j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    B = [c(b, i, j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        M.quad(A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k], col)
    M.face(A[::-1], col); M.face(B, col)
    return M


# ---------------------------------------------------------------- [km18 realism, 13 Dec] leaves (owner: "a low polygon tree
# planted in some front yards — needs to be reworked": the living posts' and the tins' green cubes)
def leaf(M, x, y, z, ang, tilt, L, W, col):
    """One leaf: a lance-shaped blade (two faces), from its base at (x, y, z) out along ang (radians, round Z), tipped tilt (+ up)."""
    ca, sa, ct, st = math.cos(ang), math.sin(ang), math.cos(tilt), math.sin(tilt)
    tip = (x + ca * ct * L, y + sa * ct * L, z + st * L - L * .18)
    mid = lambda f, side: (x + ca * ct * L * f - sa * W * side, y + sa * ct * L * f + ca * W * side, z + st * L * f)
    a, b, c = mid(.45, 1), mid(.45, -1), (x, y, z)
    M.face([c, a, tip], col); M.face([c, tip, b], col)
    M.face([c, tip, a], col); M.face([c, b, tip], col)


def shoots(M, x, y, z, n, h, cols, lod, rnd, leaves=6):
    """A head of sprouting shoots (a living fence post's, a pot plant's): n thin stems fanning up, leaves along each."""
    for k in range(n):
        a = k / n * 6.2832 + rnd.random() * .6
        lean = .35 + rnd.random() * .45
        top = (x + math.cos(a) * h * lean * .6, y + math.sin(a) * h * lean * .6, z + h * (.7 + rnd.random() * .3))
        M.merge(beam_mesh((x, y, z), top, .025, .025, '#6a7a3a'))
        for j in range(leaves if lod == 0 else max(2, leaves // 2)):
            f = .3 + .7 * (j + .5) / leaves
            px, py, pz = x + (top[0] - x) * f, y + (top[1] - y) * f, z + (top[2] - z) * f
            for side in (-1, 1):
                leaf(M, px, py, pz, a + side * 1.25 + (rnd.random() - .5) * .4, -.15 + rnd.random() * .35, .16 + rnd.random() * .08, .035, cols[(j + k) % len(cols)])


# ---------------------------------------------------------------- the barrio house
def casa(v, lod):
    """House v (0…7) at a level of detail. Origin: the footprint's centre at the foot; the front (+Y) faces the road."""
    R.seed(4400 + v)
    M = K.Mesh(f'casa{v}-{lod}')
    W = [5.6, 6.2, 6.8, 5.8, 7.2, 6.0, 6.6, 5.4][v]
    D = [9.0, 8.5, 10.0, 8.0, 9.5, 9.0, 10.5, 8.5][v]
    floors = [2, 3, 2, 1, 3, 2, 3, 2][v]
    brick = v in (0, 1, 3, 4, 6)           # bare brick between the columns ([km18 realism] five of eight: the barrios' majority)
    wall = WALLS[v]; trim = TRIMS[v]
    FH = 2.65
    X, Y = W / 2, D / 2
    top = floors * FH
    # the plinth, down the slope
    bx(M, -X - .05, X + .05, -Y - .05, Y + .05, -2.5, .1, CONC_D)
    # the body: walls (left out where the facade pieces cover the front … simpler: the whole box, the pieces proud of it)
    body = BRICK if brick else wall
    bx(M, -X, X, -Y, Y, .1, top, body, skip=('b',))
    if brick and lod <= 1:
        # the grey frame: corner columns, the slab edge at each floor, the mortar courses (near)
        for cx in (-X, 0, X):
            bx(M, cx - .15, cx + .15, Y - .02, Y + .03, .1, top, CONC)
            bx(M, cx - .15, cx + .15, -Y - .03, -Y + .02, .1, top, CONC)
        for k in range(1, floors + 1):
            z = k * FH
            bx(M, -X - .03, X + .03, -Y - .03, Y + .03, z - .2, z, SLAB)
        if lod == 0:
            for k in range(int(top / .2)):
                z = .1 + k * .2
                bx(M, -X + .15, X - .15, Y, Y + .006, z, z + .018, MORTAR)
    elif lod <= 1:
        # rendered: a darker base course and a cornice band at the top
        bx(M, -X - .02, X + .02, -Y - .02, Y + .02, .1, .55, trim if trim not in ('#f4f1ea', '#f2ede2') else CONC_D)
        bx(M, -X - .04, X + .04, -Y - .04, Y + .04, top - .18, top, trim)
    # the ground floor's front: a tienda (shutter) or a door and a window
    shop = v in (0, 2, 4, 5)
    if shop:
        sw = min(3.0, W - 1.6)
        shutter(M, -X + .5 + sw / 2, Y, .1, sw, 2.3, ['#3f7fc0', '#c83a32', '#2e8a46', '#a9adb0'][v % 4], lod)
        puerta(M, X - .75, Y, .1, .95, 2.15, IRON, lod)
    else:
        puerta(M, -X + 1.1, Y, .1, 1.0, 2.15, ['#2f6fa8', '#5a3a2a', '#26282b', '#c83a32'][v % 4], lod)
        reja(M, X - 1.7, Y, .95, 1.4, 1.2, lod, trim)
    if lod <= 1 and shop: tejadillo(M, -X + .5 + min(3.0, W - 1.6) / 2, Y, 2.75, min(3.0, W - 1.6) + .6, .9, lod)
    # the upper floors: barred windows, a balcony on the first floor (most houses)
    for k in range(1, floors):
        z = k * FH
        n = 2 if W < 6.5 else 3
        for i in range(n):
            xx = -X + W * (i + .5) / n
            if k == 1 and v % 3 != 2 and i == n - 1: continue   # the balcony's door goes here
            reja(M, xx, Y, z + .9, 1.1 if n == 3 else 1.3, 1.15, lod, trim)
        if k == 1 and v % 3 != 2:
            bxx = X - W / (2 * n)
            puerta(M, bxx, Y, z, .9, 2.1, GLASS, 1)
            balcon(M, bxx - .2, Y, z + .02, min(2.6, W / n + 1.0), .95, lod, body)
    # the side: an outside stair to the upper flat (some), a window
    if floors >= 2 and v in (1, 3, 5, 7):
        # the stair runs along the right side wall (x = +X), front to back
        n = 14
        for k in range(n if lod == 0 else 4):
            frac = (k + 1) / (n if lod == 0 else 4)
            ya = Y - .4 - frac * (D - 2.5)
            bx(M, X, X + 1.0, ya - (D - 2.5) / (n if lod == 0 else 4) - .02, ya, 0 if lod else frac * FH - .22, frac * FH, CONC if k % 2 else CONC_D)
        bx(M, X, X + 1.0, -Y + 1.2, -Y + 2.2, FH - .2, FH, SLAB)   # the landing
        if lod == 0:
            M.merge(beam_mesh((X + .97, Y - .4, .95), (X + .97, -Y + 2.1, FH + .95), .03, .03, IRON))
    # the roof: flat (most) with a parapet, the tank, rebar, a dish — or a zinc shed roof
    if v in (3, 7):
        # a low zinc roof over a single storey (or the top floor), sloping back, with an eave
        zf, zb = top + .45, top + .05
        M.quad((-X - .3, Y + .4, zf), (-X - .3, -Y - .3, zb), (X + .3, -Y - .3, zb), (X + .3, Y + .4, zf), ZINC if lod else ZINC)
        M.quad((-X - .3, Y + .4, zf - .03), (X + .3, Y + .4, zf - .03), (X + .3, -Y - .3, zb - .03), (-X - .3, -Y - .3, zb - .03), ZINC_D)
        bx(M, -X, X, Y - .02, Y + .01, top, zf, body)
        if lod == 0:
            for k in range(int((W + .6) / .25)):
                xx = -X - .3 + k * .25 + .12
                M.quad((xx - .03, Y + .4, zf + .02), (xx - .03, -Y - .3, zb + .02), (xx + .03, -Y - .3, zb + .02), (xx + .03, Y + .4, zf + .02), ZINC_D)
        tanque(M, X - .9, -Y + 1.4, top, lod)
    else:
        bx(M, -X, X, -Y, Y, top, top + .08, SLAB, skip=('b',))
        if lod <= 1:
            for sx, sy, ex, ey in ((-X, Y - .12, X, Y), (-X, -Y, X, -Y + .12), (-X, -Y, -X + .12, Y), (X - .12, -Y, X, Y)):
                bx(M, sx, ex, sy, ey, top, top + .75, body)
        tanque(M, -X + 1.0, -Y + 1.2, top + .08, lod)
        if lod <= 1 and v % 2 == 0:
            # the next floor's columns, the rebar standing out of them
            for cx in (-X + .15, X - .15):
                for cy in (-Y + .15, Y - .15):
                    bx(M, cx - .14, cx + .14, cy - .14, cy + .14, top, top + 1.0, CONC)
                    if lod == 0:
                        for rx, ry in ((-.07, -.07), (.07, -.07), (.07, .07), (-.07, .07)):
                            bx(M, cx + rx - .012, cx + rx + .012, cy + ry - .012, cy + ry + .012, top + 1.0, top + 1.7, '#6a4a3a')
        if v in (4, 6) and lod <= 1:
            # the next floor begun: a few courses of bare brick along the front
            bx(M, -X + .3, X - .3, Y - .26, Y - .12, top + .08, top + .9, BRICK_D)
        antena(M, X - .8, Y - 1.2, top + .08, lod)
    # (the back and sides: one window each, near)
    if lod == 0:
        for sx in (-1, 1):
            bx(M, sx * X - .01 * sx, sx * X + .03 * sx, -.5, .5, 1.0, 2.1, GLASS)
    return M


# ---------------------------------------------------------------- landmarks and the race
def iglesia(lod):
    M = K.Mesh(f'iglesia-{lod}')
    W, D, H = 13.0, 30.0, 10.0
    white, tile, stone = '#f2efe6', '#a85a40', '#b9b2a4'
    bx(M, -W / 2 - .2, W / 2 + .2, -D / 2 - .2, D / 2 + .2, -2.5, .3, stone)
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .3, H, white, skip=('b',))
    # the gable roof (ridge along y), clay tile
    M.quad((-W / 2 - .5, -D / 2, H), (0, -D / 2, H + 4.2), (0, D / 2, H + 4.2), (-W / 2 - .5, D / 2, H), tile)
    M.quad((W / 2 + .5, D / 2, H), (0, D / 2, H + 4.2), (0, -D / 2, H + 4.2), (W / 2 + .5, -D / 2, H), tile)
    # the front (+Y): a pediment wall up to the ridge, the door, a round window, pilasters
    M.face([(-W / 2, D / 2 + .01, H), (W / 2, D / 2 + .01, H), (0, D / 2 + .01, H + 4.8)], white)
    bx(M, -1.3, 1.3, D / 2, D / 2 + .08, .3, 4.3, '#5a3a24')            # the door
    if lod <= 1:
        bx(M, -1.6, 1.6, D / 2, D / 2 + .25, 4.3, 4.7, white)            # its lintel
        for x in (-W / 2 + .3, -2.6, 2.6, W / 2 - .3): bx(M, x - .3, x + .3, D / 2, D / 2 + .3, .3, H, '#e4dfd2')
        bx(M, -1.0, 1.0, D / 2 + .02, D / 2 + .06, 6.4, 8.4, '#3b5f8a')   # the rose window (a square of glass, simply)
        for k in range(6):
            yy = -D / 2 + 3 + k * 4.4
            for sx in (-1, 1): bx(M, sx * W / 2 - .02 * sx, sx * W / 2 + .05 * sx, yy - .6, yy + .6, 3.5, 7.5, '#3b5f8a')
    # the bell tower at the front left: a square shaft, the belfry's openings, a pyramid roof and the cross
    tx, ty, s, th = -W / 2 - 1.6, D / 2 - 2.0, 1.8, 19.0
    bx(M, tx - s, tx + s, ty - s, ty + s, -2.5, th, white, skip=('b',))
    if lod <= 1:
        for k, (dx, dy) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):
            if dy: bx(M, tx - .6, tx + .6, ty + dy * s - .02 * dy, ty + dy * s + .04 * dy, th - 3.6, th - 1.2, DARK)
            else: bx(M, tx + dx * s - .02 * dx, tx + dx * s + .04 * dx, ty - .6, ty + .6, th - 3.6, th - 1.2, DARK)
        bx(M, tx - s - .15, tx + s + .15, ty - s - .15, ty + s + .15, th - .3, th, '#e4dfd2')
    for k in range(4):
        a0, a1 = k * math.pi / 2 + math.pi / 4, (k + 1) * math.pi / 2 + math.pi / 4
        r = s * 1.45
        M.face([(tx + math.cos(a0) * r, ty + math.sin(a0) * r, th), (tx + math.cos(a1) * r, ty + math.sin(a1) * r, th), (tx, ty, th + 4.0)], tile)
    bx(M, tx - .06, tx + .06, ty - .06, ty + .06, th + 4.0, th + 6.0, IRON)
    bx(M, tx - .5, tx + .5, ty - .06, ty + .06, th + 5.2, th + 5.35, IRON)
    # the atrium steps in front
    if lod <= 1:
        for k in range(3): bx(M, -4 + k * .3, 4 - k * .3, D / 2 + 3 - k * .9, D / 2 + .3, .1 + k * .15 - .15, .1 + k * .15, stone)
    return M


def bomberos(lod):
    M = K.Mesh(f'bomberos-{lod}')
    W, D, H = 14.0, 12.0, 7.4
    red, white = '#c8282e', '#f2efe6'
    bx(M, -W / 2 - .1, W / 2 + .1, -D / 2 - .1, D / 2 + .1, -2.5, .2, CONC_D)
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .2, H, white, skip=('b',))
    bx(M, -W / 2 - .05, W / 2 + .05, -D / 2 - .05, D / 2 + .05, H - .6, H, red)
    bx(M, -W / 2 - .05, W / 2 + .05, -D / 2 - .05, D / 2 + .05, H, H + .15, SLAB)
    for x in (-3.6, 0.0):
        shutter(M, x, D / 2, .2, 3.0, 3.6, red, lod)
    bx(M, 2.4, 3.4, D / 2, D / 2 + .05, .2, 2.4, IRON)
    reja(M, 5.3, D / 2, 1.0, 1.6, 1.2, lod)
    for k in range(3): reja(M, -4.5 + k * 3.6, D / 2, 4.6, 1.6, 1.2, lod)
    # the hose tower
    bx(M, W / 2 - 3.0, W / 2, -D / 2, -D / 2 + 3.0, H, H + 6.0, white, skip=('b',))
    bx(M, W / 2 - 3.1, W / 2 + .1, -D / 2 - .1, -D / 2 + 3.1, H + 5.8, H + 6.2, red)
    if lod <= 1: tanque(M, -W / 2 + 1.2, -D / 2 + 1.2, H + .15, lod)
    return M


def escuela(lod):
    M = K.Mesh(f'escuela-{lod}')
    W, D, H = 34.0, 9.0, 6.6
    wall, blue = '#f1e7d2', '#2f6fa8'
    bx(M, -W / 2 - .2, W / 2 + .2, -D / 2 - .2, D / 2 + 2.2, -2.5, .25, CONC_D)
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .25, H, wall, skip=('b',))
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .25, 1.0, '#f2c418')
    # the open corridors: the upper slab out front on columns, a blue rail
    bx(M, -W / 2, W / 2, D / 2, D / 2 + 2.0, 3.2, 3.42, SLAB)
    for k in range(9):
        x = -W / 2 + .2 + k * (W - .4) / 8
        bx(M, x - .15, x + .15, D / 2 + 1.75, D / 2 + 2.0, .25, H, CONC)
    bx(M, -W / 2, W / 2, D / 2 + 1.9, D / 2 + 2.0, 4.2, 4.3, blue)
    if lod == 0:
        for k in range(60): x = -W / 2 + .3 + k * (W - .6) / 59; bx(M, x - .015, x + .015, D / 2 + 1.92, D / 2 + 1.98, 3.42, 4.2, blue)
    # the classrooms' windows
    for fl in (0, 1):
        for k in range(8):
            x = -W / 2 + 2.2 + k * (W - 4.4) / 7
            reja(M, x, D / 2, 1.2 + fl * 3.2, 2.0, 1.4, lod, blue)
    # the roof: zinc, low, an eave all round
    M.quad((-W / 2 - .5, D / 2 + 2.4, H + .1), (-W / 2 - .5, -D / 2 - .5, H + .9), (W / 2 + .5, -D / 2 - .5, H + .9), (W / 2 + .5, D / 2 + 2.4, H + .1), ZINC)
    M.quad((-W / 2 - .5, D / 2 + 2.4, H + .07), (W / 2 + .5, D / 2 + 2.4, H + .07), (W / 2 + .5, -D / 2 - .5, H + .87), (-W / 2 - .5, -D / 2 - .5, H + .87), ZINC_D)
    # the fence and gate along the front
    if lod <= 1:
        for k in range(18):
            x = -W / 2 + k * W / 17
            bx(M, x - .06, x + .06, D / 2 + 6.0, D / 2 + 6.12, 0, 2.0, IRON)
        bx(M, -W / 2, W / 2, D / 2 + 6.02, D / 2 + 6.1, .1, .5, wall)
        bx(M, -W / 2, W / 2, D / 2 + 6.04, D / 2 + 6.08, 1.9, 1.96, IRON)
    return M


def bomba(lod):
    M = K.Mesh(f'bomba-{lod}')
    green, white, yellow = '#1f7a4a', '#f4f1ea', '#f2c418'
    # the forecourt slab, the canopy on four columns, two islands with two pumps each
    bx(M, -9, 9, -7, 9, -1.5, .12, '#9a968d')
    for x in (-4.5, 4.5):
        for y in (-1.5, 4.5):
            bx(M, x - .2, x + .2, y - .2, y + .2, .12, 5.2, white)
    bx(M, -7, 7, -3.5, 6.5, 5.2, 5.9, white)
    bx(M, -7.02, 7.02, -3.52, 6.52, 5.4, 5.75, green)
    if lod <= 1: bx(M, -7.03, 7.03, -3.53, 6.53, 5.25, 5.38, yellow)
    for x in (-3.0, 3.0):
        bx(M, x - .6, x + .6, -.5, 3.5, .12, .35, CONC)
        for y in (.4, 2.6):
            bx(M, x - .35, x + .35, y - .25, y + .25, .35, 2.1, white)
            bx(M, x - .36, x + .36, y - .26, y + .26, 1.4, 1.9, green)
            if lod == 0: bx(M, x - .2, x + .2, y + .26, y + .28, 1.0, 1.3, DARK)
    # the shop behind
    bx(M, -6, 6, -7, -3.8, .12, 3.6, white, skip=('b',))
    bx(M, -6.05, 6.05, -7.05, -3.75, 3.2, 3.6, green)
    bx(M, -5, 2, -3.8, -3.74, .4, 2.6, GLASS)
    # the price pylon
    bx(M, 7.5, 8.3, 7.0, 7.4, .12, 6.5, green)
    if lod <= 1:
        for k in range(3): bx(M, 7.55, 8.25, 7.38, 7.42, 3.4 + k * .9, 4.1 + k * .9, DARK)
        bx(M, 7.55, 8.25, 7.38, 7.44, 5.4, 6.3, yellow)
    return M


def restaurante(lod):
    M = K.Mesh(f'restaurante-{lod}')
    W, D, H = 12.0, 9.0, 3.2
    white, tile, red = '#f6f3ec', '#a85a40', '#a8322c'
    bx(M, -W / 2 - .2, W / 2 + .2, -D / 2 - .2, D / 2 + 3.2, -2.5, .2, '#9c968a')
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .2, H, white, skip=('b',))
    bx(M, -W / 2, W / 2, -D / 2, D / 2, .2, .8, red)
    # the corredor out front: posts in the trim colour, the hip roof of clay tile over all
    for k in range(6):
        x = -W / 2 + .2 + k * (W - .4) / 5
        bx(M, x - .1, x + .1, D / 2 + 2.8, D / 2 + 3.0, .2, H, red)
    for (ax, ay), (bx_, by) in (((-W / 2 - 1, D / 2 + 3.6), (W / 2 + 1, D / 2 + 3.6)), ((W / 2 + 1, D / 2 + 3.6), (W / 2 + 1, -D / 2 - 1)),
                                ((W / 2 + 1, -D / 2 - 1), (-W / 2 - 1, -D / 2 - 1)), ((-W / 2 - 1, -D / 2 - 1), (-W / 2 - 1, D / 2 + 3.6))):
        M.face([(ax, ay, H - .2), (bx_, by, H - .2), ((bx_ * .35), (by - 1.3) * .3 + 1.3 * .3, H + 2.2), ((ax * .35), (ay - 1.3) * .3 + 1.3 * .3, H + 2.2)], tile)
    M.face([(-W / 2 * .35 - .35, (D / 2 + 3.6 - 1.3) * .3 + .39, H + 2.2), (W / 2 * .35 + .35, (D / 2 + 3.6 - 1.3) * .3 + .39, H + 2.2),
            (W / 2 * .35 + .35, (-D / 2 - 1 - 1.3) * .3 + .39, H + 2.2), (-W / 2 * .35 - .35, (-D / 2 - 1 - 1.3) * .3 + .39, H + 2.2)], tile)
    bx(M, -1.0, 1.0, D / 2, D / 2 + .06, .2, 2.3, '#5a3a24')
    for x in (-4.0, 3.5): reja(M, x, D / 2, 1.0, 1.8, 1.3, lod, red)
    # the board over the corredor (the painted name is the building kit's: signs.js; here its plain board)
    bx(M, -3.0, 3.0, D / 2 + 3.0, D / 2 + 3.1, H - .9, H - .2, '#f2c418')
    # plastic tables under the corredor
    if lod <= 1:
        for k in range(3): mesa(M, -3.8 + k * 3.8, D / 2 + 1.5, lod, '#d8282e' if k % 2 else '#ffffff')
    # plants in tins along the edge
    if lod == 0:
        for k in range(10):   # ([km18 realism] leafy plants in the tins, not green cubes)
            cyl(M, -W / 2 + .5 + k * 1.2, D / 2 + 3.3, .2, .6, .2, '#c46a3a', 6)
            shoots(M, -W / 2 + .5 + k * 1.2, D / 2 + 3.3, .6, 5, .5, ['#3f7a3a', '#4f8a3a', '#2f6a32'] if k % 3 else ['#b83a2a', '#e2b82a', '#3f7a3a'], lod, random.Random(77 + k), 4)
    return M


def mesa(M, x, y, lod, col='#ffffff'):
    """A plastic table and four chairs."""
    bx(M, x - .45, x + .45, y - .45, y + .45, .7, .74, col)
    if lod == 0:
        for sx in (-1, 1):
            for sy in (-1, 1): bx(M, x + sx * .38 - .02, x + sx * .38 + .02, y + sy * .38 - .02, y + sy * .38 + .02, 0, .7, col)
    else: bx(M, x - .05, x + .05, y - .05, y + .05, 0, .7, col)
    for a in range(4):
        cx, cy = x + math.cos(a * 1.5708) * .8, y + math.sin(a * 1.5708) * .8
        bx(M, cx - .22, cx + .22, cy - .22, cy + .22, .42, .46, col)
        if lod == 0:
            ox, oy = math.cos(a * 1.5708) * .22, math.sin(a * 1.5708) * .22
            bx(M, cx + ox - (.22 if oy else .02), cx + ox + (.22 if oy else .02), cy + oy - (.22 if ox else .02), cy + oy + (.22 if ox else .02), .46, .9, col)
            for sx in (-1, 1):
                for sy in (-1, 1): bx(M, cx + sx * .18 - .015, cx + sx * .18 + .015, cy + sy * .18 - .015, cy + sy * .18 + .015, 0, .42, col)


def mesas(lod):
    M = K.Mesh(f'mesas-{lod}')
    for k, (x, y) in enumerate(((0, 0), (2.4, .4), (-2.2, .8))):
        mesa(M, x, y, lod, '#d8282e' if k == 1 else '#ffffff')
    # a parasol over the middle one
    if lod <= 1:
        bx(M, -.03, .03, -.03, .03, 0, 2.3, '#dddddd')
        for k in range(8):
            a0, a1 = k / 8 * 6.2832, (k + 1) / 8 * 6.2832
            M.face([(0, 0, 2.55), (math.cos(a0) * 1.4, math.sin(a0) * 1.4, 2.15), (math.cos(a1) * 1.4, math.sin(a1) * 1.4, 2.15)], '#f2c418' if k % 2 else '#1f5fae')
    return M


def kiosko(lod):
    M = K.Mesh(f'kiosko-{lod}')
    # a counter, the charcoal grill with arepas on it, a zinc roof on four poles
    bx(M, -1.5, 1.5, -.5, .5, 0, 1.0, '#2e8a46')
    bx(M, -1.52, 1.52, -.52, .52, 1.0, 1.06, '#f4f1ea')
    bx(M, -1.2, 0, -.35, .35, 1.06, 1.2, '#3a3c3e')
    if lod == 0:
        for k in range(6): cyl(M, -1.05 + (k % 3) * .38, -.15 + (k // 3) * .3, 1.2, 1.24, .12, '#e2c26a', 8)
        for k in range(3): cyl(M, .4 + k * .3, 0, 1.06, 1.36, .1, '#f2efe6', 8)   # the chocolate jugs
    for sx in (-1, 1):
        for sy in (-1, 1): bx(M, sx * 1.6 - .03, sx * 1.6 + .03, sy * .9 - .03, sy * .9 + .03, 0, 2.4, IRON)
    M.quad((-1.9, 1.2, 2.3), (1.9, 1.2, 2.3), (1.9, -1.2, 2.6), (-1.9, -1.2, 2.6), ZINC)
    M.quad((1.9, 1.2, 2.28), (-1.9, 1.2, 2.28), (-1.9, -1.2, 2.58), (1.9, -1.2, 2.58), ZINC_D)
    bx(M, -1.6, 1.6, 1.15, 1.2, 1.9, 2.3, '#f2c418')
    for k in range(2): bx(M, -1.4 + k * 2.2, -.6 + k * 2.2, 1.0, 1.6, 0, .45, '#d8282e')   # stools
    return M


def frutas(lod):
    M = K.Mesh(f'frutas-{lod}')
    wood = '#8a6a48'
    bx(M, -1.6, 1.6, -.6, .6, 0, .8, wood)
    # the stepped crates of fruit: mango, lulo, granadilla, banana, papaya
    cols = ['#f0a430', '#f2b81e', '#e6852a', '#f2d23a', '#7ab43a', '#e86a2a']
    for row in range(2):
        for k in range(5):
            x0 = -1.5 + k * .6
            bx(M, x0, x0 + .56, -.5 + row * .5, -.05 + row * .5, .8 + row * .2, 1.0 + row * .2, wood)
            if lod == 0:
                for j in range(6): M.merge(fruit(x0 + .08 + (j % 3) * .18, -.4 + row * .5 + (j // 3) * .2, 1.06 + row * .2, cols[(k + row) % 6]))
            else: bx(M, x0 + .03, x0 + .53, -.47 + row * .5, -.08 + row * .5, 1.0 + row * .2, 1.1 + row * .2, cols[(k + row) % 6])
    # bunches of bananas hanging from the roof bar, the roof of a plastic sheet
    for sx in (-1, 1): bx(M, sx * 1.6 - .04, sx * 1.6 + .04, .5, .58, 0, 2.3, wood)
    bx(M, -1.65, 1.65, .5, .58, 2.25, 2.33, wood)
    if lod <= 1:
        for k in range(4): bx(M, -1.2 + k * .8, -1.0 + k * .8, .48, .6, 1.6, 2.2, '#e6c83a')
    M.quad((-1.8, 1.0, 2.4), (1.8, 1.0, 2.4), (1.8, -1.0, 2.15), (-1.8, -1.0, 2.15), '#2a6fd0')
    M.quad((1.8, 1.0, 2.38), (-1.8, 1.0, 2.38), (-1.8, -1.0, 2.13), (1.8, -1.0, 2.13), '#245fb0')
    return M


def fruit(x, y, z, col):
    M = K.Mesh('f'); bx(M, x - .07, x + .07, y - .07, y + .07, z - .07, z + .05, col); return M


def moto(lod):
    M = K.Mesh(f'moto-{lod}')
    body = R.choice(['#c8282e', '#1f5fae', '#26282b'])
    for y in (-.65, .65):
        seg = 10 if lod == 0 else 6
        for k in range(seg):
            a0, a1 = k / seg * 6.2832, (k + 1) / seg * 6.2832
            M.quad((-.06, y + math.cos(a0) * .3, .3 + math.sin(a0) * .3), (.06, y + math.cos(a0) * .3, .3 + math.sin(a0) * .3), (.06, y + math.cos(a1) * .3, .3 + math.sin(a1) * .3), (-.06, y + math.cos(a1) * .3, .3 + math.sin(a1) * .3), DARK)
    bx(M, -.15, .15, -.45, .45, .35, .7, body)
    bx(M, -.16, .16, -.5, .1, .7, .82, DARK)       # the seat
    bx(M, -.14, .14, .3, .5, .7, .95, body)          # the tank
    bx(M, -.4, .4, .62, .66, 1.0, 1.04, IRON)        # the bars
    bx(M, -.03, .03, .55, .65, .3, 1.0, IRON)        # the fork
    return M


def banca(lod):
    M = K.Mesh(f'banca-{lod}')
    for x in (-.8, .8): bx(M, x - .12, x + .12, -.2, .2, 0, .42, CONC_D)
    bx(M, -1.0, 1.0, -.22, .22, .42, .52, CONC)
    return M


def arco(lod):
    M = K.Mesh(f'arco-{lod}')
    # the SALIDA arch over the road: two legs at ±5.4 m, a beam 5.8 m up (the banner face is the race kit's)
    for x in (-5.6, 5.2):
        bx(M, x, x + .45, -.4, .4, 0, 6.6, '#f2c418')
        bx(M, x - .1, x + .55, -.6, .6, 0, .25, '#d8282e')
    bx(M, -5.6, 5.65, -.4, .4, 5.8, 6.9, '#1f5fae')
    if lod <= 1:
        bx(M, -5.4, 5.45, .4, .42, 5.95, 6.75, '#ffffff')
        for k in range(12): bx(M, -5.3 + k * .9, -5.0 + k * .9, .42, .44, 6.05, 6.65, '#d8282e' if k % 2 else '#f2c418')
    return M


def podio(lod):
    M = K.Mesh(f'podio-{lod}')
    for x, h, c in ((0, 1.0, '#f2c418'), (-1.3, .7, '#c0c4c8'), (1.3, .5, '#c88a4a')):
        bx(M, x - .65, x + .65, -.6, .6, 0, h, c)
        if lod <= 1: bx(M, x - .2, x + .2, .6, .62, h - .45, h - .1, '#1f2a3a')
    bx(M, -2.4, 2.4, -1.2, -1.1, 0, 3.0, '#1f5fae')     # the sponsors' backdrop (plain colours)
    if lod <= 1:
        for k in range(6): bx(M, -2.2 + k * .8, -1.7 + k * .8, -1.1, -1.08, 1.2, 2.7, '#f2c418' if k % 2 else '#ffffff')
    return M


def carro(lod):
    M = K.Mesh(f'carro-{lod}')
    col = R.choice(['#f4f1ea', '#1f5fae', '#d8282e'])
    bx(M, -.9, .9, -2.2, 2.2, .3, 1.0, col)
    bx(M, -.85, .85, -1.2, 1.0, 1.0, 1.5, col)
    bx(M, -.86, .86, -1.1, .9, 1.05, 1.42, GLASS)
    for sx in (-1, 1):
        for sy in (-1.4, 1.4): bx(M, sx * .82 - (.12 if sx < 0 else 0), sx * .82 + (.12 if sx > 0 else 0), sy - .33, sy + .33, 0, .62, DARK)
    # the roof rack and four bikes
    bx(M, -.8, .8, -1.1, -1.05, 1.5, 1.56, IRON); bx(M, -.8, .8, .85, .9, 1.5, 1.56, IRON)
    if lod <= 1:
        for k in range(4):
            x = -.6 + k * .4
            for yy in (-.55, .55):
                seg = 8 if lod == 0 else 5
                for j in range(seg):
                    a0, a1 = j / seg * 6.2832, (j + 1) / seg * 6.2832
                    M.quad((x - .01, yy + math.cos(a0) * .33, 1.9 + math.sin(a0) * .33), (x + .01, yy + math.cos(a0) * .33, 1.9 + math.sin(a0) * .33),
                           (x + .01, yy + math.cos(a1) * .33, 1.9 + math.sin(a1) * .33), (x - .01, yy + math.cos(a1) * .33, 1.9 + math.sin(a1) * .33), DARK)
            M.merge(beam_mesh((x, -.55, 1.9), (x, .1, 2.3), .03, .03, ['#d8282e', '#f2c418', '#1f5fae', '#ffffff'][k]))
            M.merge(beam_mesh((x, .1, 2.3), (x, .55, 1.9), .03, .03, ['#d8282e', '#f2c418', '#1f5fae', '#ffffff'][k]))
    return M


def andamio(lod):
    M = K.Mesh(f'andamio-{lod}')
    # a 6 m scaffold tower, a platform, a camera on its tripod
    for sx in (-1, 1):
        for sy in (-1, 1): bx(M, sx * 1.2 - .04, sx * 1.2 + .04, sy * 1.2 - .04, sy * 1.2 + .04, 0, 6.2, '#b8bcbe')
    if lod <= 1:
        for z in (1.5, 3.0, 4.5):
            for sy in (-1, 1): bx(M, -1.2, 1.2, sy * 1.2 - .03, sy * 1.2 + .03, z - .03, z + .03, '#b8bcbe')
            for sx in (-1, 1): bx(M, sx * 1.2 - .03, sx * 1.2 + .03, -1.2, 1.2, z - .03, z + .03, '#b8bcbe')
    bx(M, -1.35, 1.35, -1.35, 1.35, 6.0, 6.12, '#8a6a48')
    bx(M, -1.3, 1.3, 1.25, 1.32, 6.12, 7.1, '#b8bcbe')
    bx(M, -.2, .2, -.4, .2, 7.2, 7.55, DARK); bx(M, -.08, .08, .2, .55, 7.28, 7.46, DARK)
    for a in range(3): M.merge(beam_mesh((0, -.1, 7.2), (math.cos(a * 2.09) * .5, -.1 + math.sin(a * 2.09) * .5, 6.12), .03, .03, IRON))
    return M


def gruta(lod):
    """A Virgin's grotto at a bend: a whitewashed niche on a stepped plinth, the blue-and-white figure, plastic flowers."""
    M = K.Mesh(f'gruta-{lod}')
    bx(M, -.7, .7, -.5, .5, -.6, .45, '#bdb6a8')
    bx(M, -.6, .6, -.4, .4, .45, 2.0, '#f1efe8')
    bx(M, -.42, .42, .38, .42, .7, 1.75, '#5d87b8')
    M.face([(-.7, .5, 2.0), (.7, .5, 2.0), (0, .5, 2.55)], '#f1efe8')
    M.quad((-.75, .55, 1.95), (0, .55, 2.6), (0, -.5, 2.6), (-.75, -.5, 1.95), '#9a4a36')
    M.quad((.75, -.5, 1.95), (0, -.5, 2.6), (0, .55, 2.6), (.75, .55, 1.95), '#9a4a36')
    if lod <= 1:
        cyl(M, 0, .2, .75, 1.45, .12, '#f4f2ec', 8 if lod == 0 else 5)
        bx(M, -.1, .1, .12, .3, 1.15, 1.45, '#6a9ad0')
        bx(M, -.06, .06, .14, .26, 1.45, 1.58, '#e8cfb2')
        for k, c in enumerate(('#e0405a', '#f0c040', '#ffffff', '#e0405a')):
            bx(M, -.5 + k * .3, -.38 + k * .3, .45, .6, .45, .62, c)
        bx(M, -.03, .03, .4, .44, 2.05, 2.4, IRON); bx(M, -.14, .14, .4, .44, 2.25, 2.29, IRON)
    return M


def cerca(lod):
    """6 m of pasture fence: three living posts (matarratón, sprouting) and three strands of barbed wire. x along."""
    M = K.Mesh(f'cerca-{lod}')
    for k, x in enumerate((-3.0, 0.0, 3.0)):
        cyl(M, x, 0, -.3, 1.5, .07, '#6a5a48', 6 if lod == 0 else 4)
        if lod <= 1:
            # ([km18 realism] the stake's sprouting head: thin shoots with leaves, where it was three green cubes)
            shoots(M, x, 0, 1.45, 6 if lod == 0 else 3, .9, ['#5a8237', '#4f7a32', '#668a3c', '#74963f'], lod, random.Random(1818 + k))
    for z in (.45, .85, 1.2):
        bx(M, -3.0, 3.0, -.006, .006, z - .006, z + .006, '#5b5650')
    return M


# ---------------------------------------------------------------- [km18 realism, 13 Dec] the summit (owner's photo and
# satellite view): the yellow footbridge over the road, the finish barriers under it, the restaurant sheds, the postres tent
YEL, YEL_D = '#e2b62a', '#c49a22'


def lattice(M, x0, x1, y, z0, z1, lod, col=YEL, bay=1.5):
    """A lattice railing side along x at y: top and bottom chords, posts every bay, a mid rail, a diagonal in each bay."""
    t = .07
    bx(M, x0, x1, y - t, y + t, z1 - .1, z1, col); bx(M, x0, x1, y - t, y + t, z0, z0 + .1, col)
    n = max(1, round((x1 - x0) / bay))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        bx(M, x - .05, x + .05, y - t, y + t, z0, z1, col)
    if lod <= 1:
        bx(M, x0, x1, y - .04, y + .04, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, col)
        if lod == 0:
            for k in range(n):
                xa, xb = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
                M.merge(beam_mesh((xa, y, z0 + .1), (xb, y, z1 - .1), .04, .04, col))


def oquad(M, pts, col, out):
    """A quad wound so its front faces the hint direction out (counter-clockwise from outside)."""
    a, b, c = pts[0], pts[1], pts[2]
    u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    if sum(n[i] * out[i] for i in range(3)) < 0: pts = pts[::-1]
    M.quad(*pts, col)


def bank(M, X0, Z, lod):
    """The footbridge's raised bank on the road's left (x < 0): retaining wall, grass slope, flat top, back slope."""
    GR, GR_L, GR_D, FOOT, HW = '#3f5a26', '#486330', '#344d20', -1.5, 3.2   # (kikuyo grass; [km18 finish, 14 Dec] owner: a natural darker green — it read lime)
    top = Z - .46                                     # the deck's underside sits on the top
    mid = (1.2 + top) / 2
    prof = [(-6.4, FOOT), (-6.4, 1.2), ((-6.4 + X0 + .6) / 2 - .3, mid), (X0 + .6, top), (X0 - 4.0, top), (X0 - 11.0, FOOT)]   # (x, z) across, road side first
    WALL = '#8a8c8e'
    # [km18 finish, 14 Dec] (owner: "the concrete is still green") the face toward the road is slope paving, concrete like
    # the wall; grass only on the top and the back
    cols = [WALL, GRY[1], GRY[2], GR_L, GR_D]
    for i in range(len(prof) - 1):
        (xa, za), (xb, zb) = prof[i], prof[i + 1]
        cx = (prof[0][0] + prof[-1][0]) / 2   # (the front faces away from the bank's middle, at its foot)
        oquad(M, [(xa, -HW, za), (xb, -HW, zb), (xb, HW, zb), (xa, HW, za)], cols[i], ((xa + xb) / 2 - cx, 0, (za + zb) / 2 - FOOT))
    # the ends: from the top's edge (y = ±HW) out and down to the foot, wider the higher the bank
    for sy in (-1, 1):
        for i in range(len(prof) - 1):
            (xa, za), (xb, zb) = prof[i], prof[i + 1]
            ya, yb = sy * (HW + (za - FOOT) * 1.25), sy * (HW + (zb - FOOT) * 1.25)
            oquad(M, [(xa, sy * HW, za), (xb, sy * HW, zb), (xb, yb, FOOT), (xa, ya, FOOT)], WALL if i == 0 else GRY[3] if i < 3 else GR_D, (0, sy, .6) if i else (1, 0, 0))
    # the paving's texture: cast panels 1.4 m wide in two bands up the slope, each a shade of grey and 1 cm proud of the face
    if lod <= 1:
        rnd = random.Random(1831)
        for i in (1, 2):
            (xa, za), (xb, zb) = prof[i], prof[i + 1]
            dx, dz = xb - xa, zb - za; L_ = math.hypot(dx, dz); nx, nz = -dz / L_, dx / L_
            if nx < 0: nx, nz = -nx, -nz   # (outward: toward the road, +x)
            for b in range(2):
                t0, t1 = b / 2 + .01, (b + 1) / 2 - .01
                y = -HW + .05
                while y < HW - .1:
                    y1 = min(HW - .05, y + 1.4)
                    P = lambda t, yy: (xa + dx * t + nx * .012, yy, za + dz * t + nz * .012)
                    oquad(M, [P(t0, y + .03), P(t1, y + .03), P(t1, y1 - .03), P(t0, y1 - .03)], rnd.choice(GRY), (nx, 0, nz))
                    y = y1
    # [km18 finish, 14 Dec] the retaining wall's face, textured: board-formed panels in four greys, the form-tie holes, a
    # cap, a dark wet line along its foot and a few drip stains (relief 1–3 cm proud of the face, toward the road, +x)
    Wx = -6.4
    if lod <= 1:
        rnd = random.Random(1830)
        ytop = HW + (1.2 - FOOT) * 1.25
        y = -ytop
        while y < ytop - .05:
            w = rnd.uniform(1.1, 1.6); y1 = min(ytop, y + w)
            ext = lambda yy: 1.2 - max(0, abs(yy) - HW) / 1.25   # (the wall's top falls along the flared ends)
            top = min(ext(y), ext(y1))
            if top > -.2: bx(M, Wx, Wx + .015, y + .02, y1 - .02, -.2, top - .04, rnd.choice(GRY))
            if lod == 0 and top > .3:
                for zz in (.15, .75):
                    if zz < top - .1:
                        for yy in (y + .3, y1 - .3): bx(M, Wx + .015, Wx + .025, yy - .03, yy + .03, zz - .03, zz + .03, '#5f6164')   # tie holes
            y = y1
        bx(M, Wx - .05, Wx + .06, -HW, HW, 1.2, 1.32, '#9a9c9e')            # the cap along the straight top
        bx(M, Wx, Wx + .02, -ytop, ytop, -.2, .12, '#6c6e70')                # the wet line at its foot
        for k in range(5):
            yy = rnd.uniform(-HW, HW); bx(M, Wx + .015, Wx + .028, yy - .08, yy + .08, rnd.uniform(.1, .5), 1.18, '#76787b')   # drip stains
    # a worn path along the top to the deck, and a rail on the road side of the top
    bx(M, X0 - 4.0, X0 + .4, -.6, .6, top, top + .03, '#a4917a')
    if lod <= 1:
        for k in range(4): x = X0 + .4 - k * 1.4; bx(M, x - .04, x + .04, -HW + .2, -HW + .28, top, top + 1.05, YEL)
        M.merge(beam_mesh((X0 + .4, -HW + .24, top + 1.0), (X0 - 3.8, -HW + .24, top + 1.0), .05, .05, YEL))


def puente(lod):
    """The KM 18 footbridge. Origin: the road's centre line on the ground; x across the road (+x the uphill rider's right),
    y along it (+y up the road). One truss span of 17 m, the deck 5.1 m over the road, lattice sides 1.3 m; on the right a
    stair tower with two switchback flights on the sidewalk, on the left the deck lands on the raised bank."""
    M = K.Mesh(f'puente-{lod}')
    Z, W, X0, X1 = 5.1, 2.0, -9.5, 7.5
    # the deck (a steel box girder, weathered yellow) and its lattice sides
    bx(M, X0, X1, -W / 2, W / 2, Z - .45, Z, YEL_D)
    bx(M, X0, X1, -W / 2 + .05, W / 2 - .05, Z, Z + .04, '#8e8a82')
    for y in (-W / 2, W / 2): lattice(M, X0, X1, y, Z, Z + 1.3, lod)
    # the green banner at mid-span, on the side the riders come up to (−y), and a patch of pink graffiti on the left third
    bx(M, -2.6, 1.6, -W / 2 - .12, -W / 2 - .08, Z + .15, Z + 1.15, '#1d7a3a')
    if lod <= 1:
        bx(M, -2.3, 1.3, -W / 2 - .13, -W / 2 - .12, Z + .55, Z + .75, '#f4f4ee')
        bx(M, -8.5, -5.0, -W / 2 - .1, -W / 2 - .09, Z + .3, Z + 1.0, '#d86aa8')
    # the left end: a pier into the bank
    bx(M, X0 - .4, X0 + .4, -.6, .6, 0, Z - .45, GRY[0])
    if lod <= 1:   # the pier's board-form lifts and a rust streak under the deck's bearing
        for k in range(int((Z - .45) / .9)): bx(M, X0 + .4, X0 + .41, -.6, .6, k * .9 + .86, k * .9 + .9, GRY[3])
        bx(M, X0 + .4, X0 + .415, -.1, .06, 1.6, Z - .5, '#7a6a5a')
    # [km18 open items, 13 Dec] (owner: "raise a bank under it") the raised bank the deck lands on: a low concrete retaining
    # wall at the back of the left sidewalk, a grassy slope up to a flat top level with the deck, a path on it, then the
    # slope down behind; its foot runs 1.5 m under the ground so it sits on any terrain
    bank(M, X0, Z, lod)
    # the stair tower on the right: four columns, two flights round a landing, the same lattice railings
    T0, T1 = X1, X1 + 3.2
    for x in (T0, T1):
        for y in (-1.6, 1.6): bx(M, x - .12, x + .12, y - .12, y + .12, 0, Z + 1.3, YEL)
    bx(M, T0, T1, -1.6, 1.6, Z - .3, Z, YEL_D)                       # the top landing
    bx(M, T0, T1, -1.6, -.4, Z / 2 - .2, Z / 2, YEL_D)              # the half landing
    steps = 14 if lod == 0 else 6 if lod == 1 else 2
    for fl, (ya, yb, za, zb, xa, xb) in enumerate(((1.6, -1.6, 0, Z / 2, T0 + .1, T0 + 1.5), (-1.6, 1.6, Z / 2, Z, T0 + 1.7, T1 - .1))):
        for k in range(steps):
            f0, f1 = k / steps, (k + 1) / steps
            y0_, y1_ = ya + (yb - ya) * f0, ya + (yb - ya) * f1
            bx(M, xa, xb, min(y0_, y1_), max(y0_, y1_), za + (zb - za) * f0, za + (zb - za) * f1, YEL_D if lod else '#9c968a')
        if lod <= 1:
            M.merge(beam_mesh((xa, ya, za + 1.0), (xa, yb, zb + 1.0), .06, .06, YEL)); M.merge(beam_mesh((xb, ya, za + 1.0), (xb, yb, zb + 1.0), .06, .06, YEL))
    lattice(M, T0, T1, -1.6, Z, Z + 1.3, lod); lattice(M, T0, T1, 1.6, Z, Z + 1.3, lod)
    return M


def valla(lod):
    """A steel crowd barrier, 2.5 m (x), 1.1 m tall, on flat feet; the finish's backstop."""
    M = K.Mesh(f'valla-{lod}')
    col = '#c8ccd0'
    bx(M, -1.25, 1.25, -.03, .03, 1.0, 1.08, col); bx(M, -1.25, 1.25, -.03, .03, .12, .2, col)
    bx(M, -1.25, -1.17, -.03, .03, .12, 1.08, col); bx(M, 1.17, 1.25, -.03, .03, .12, 1.08, col)
    if lod <= 1:
        for k in range(1, 12 if lod == 0 else 6): x = -1.25 + 2.5 * k / (12 if lod == 0 else 6); bx(M, x - .012, x + .012, -.012, .012, .2, 1.0, col)
        bx(M, -1.2, 1.2, -.035, -.03, .45, .85, '#f2c418')   # the race's banner on the front
    for x in (-1.0, 1.0): bx(M, x - .05, x + .05, -.35, .35, 0, .04, col)
    return M


def galpon(lod):
    """A summit restaurant shed: open to the road (−y… no, +y faces the road), posts, a long zinc roof sloping back, a counter,
    a grill, plastic tables, a plain painted board for its name. 14 × 9 m."""
    M = K.Mesh(f'galpon-{lod}')
    W, D, H = 14.0, 9.0, 3.4
    bx(M, -W / 2, W / 2, -D / 2, D / 2, -1.5, .15, '#9c968a')
    bx(M, -W / 2, W / 2, -D / 2, -D / 2 + .2, .15, H - .4, '#e8e2d6')            # the back wall
    for x in (-W / 2, W / 2): bx(M, x - .1, x + .1, -D / 2, D / 2, .15, H - .6, '#e8e2d6')
    for k in range(6):
        x = -W / 2 + .2 + k * (W - .4) / 5
        bx(M, x - .09, x + .09, D / 2 - .2, D / 2, .15, H, '#6a5040')
    # the roof: zinc sheets, a slope down to the back, ribbed
    M.quad((-W / 2 - .4, D / 2 + .8, H + .2), (-W / 2 - .4, -D / 2 - .3, H - .7), (W / 2 + .4, -D / 2 - .3, H - .7), (W / 2 + .4, D / 2 + .8, H + .2), ZINC)
    M.quad((-W / 2 - .4, D / 2 + .8, H + .18), (W / 2 + .4, D / 2 + .8, H + .18), (W / 2 + .4, -D / 2 - .3, H - .72), (-W / 2 - .4, -D / 2 - .3, H - .72), ZINC_D)
    if lod == 0:
        for k in range(20):
            x = -W / 2 + k * W / 19
            M.merge(beam_mesh((x, D / 2 + .8, H + .24), (x, -D / 2 - .3, H - .66), .05, .04, ZINC_D))
    # the name board along the front and the counter with its grill and the smoke hood
    bx(M, -4, 4, D / 2 + .7, D / 2 + .8, H - .3, H + .5, R.choice(['#f2c418', '#d8282e', '#1f5fae', '#2f7a3a']))
    bx(M, -W / 2 + .8, -W / 2 + 5, D / 2 - 1.6, D / 2 - .9, .15, 1.05, '#c9c2b0')
    if lod <= 1:
        bx(M, -W / 2 + 1.0, -W / 2 + 2.6, D / 2 - 1.5, D / 2 - 1.0, 1.05, 1.2, DARK)
        bx(M, -W / 2 + 1.2, -W / 2 + 2.4, D / 2 - 1.4, D / 2 - 1.1, 1.2, 2.8, '#5a5a58')
        for k in range(4): mesa(M, -1.5 + k * 2.4, D / 2 - 2.5 - (k % 2) * 2.2, lod, '#ffffff' if k % 2 else '#d8282e')
    return M


def toldo(lod):
    """The postres tent: a pink folding canopy 3 × 3 m on four legs, a table of desserts under it."""
    M = K.Mesh(f'toldo-{lod}')
    pink = '#e05aa0'
    for x in (-1.5, 1.5):
        for y in (-1.5, 1.5): bx(M, x - .03, x + .03, y - .03, y + .03, 0, 2.3, '#c8ccd0')
    for a, b, c, d in (((-1.5, -1.5), (1.5, -1.5), (0, 0), None), ((1.5, -1.5), (1.5, 1.5), (0, 0), None), ((1.5, 1.5), (-1.5, 1.5), (0, 0), None), ((-1.5, 1.5), (-1.5, -1.5), (0, 0), None)):
        M.face([(a[0], a[1], 2.3), (b[0], b[1], 2.3), (0, 0, 2.95)], pink); M.face([(b[0], b[1], 2.28), (a[0], a[1], 2.28), (0, 0, 2.93)], pink)
    for y, sk in ((-1.5, 1), (1.5, -1)): bx(M, -1.5, 1.5, y - .01, y + .01, 2.05, 2.3, pink)
    for x in (-1.5, 1.5): bx(M, x - .01, x + .01, -1.5, 1.5, 2.05, 2.3, pink)
    bx(M, -1.1, 1.1, .2, .9, 0, .8, '#f4f1ea')
    if lod <= 1:
        for k in range(6): bx(M, -.95 + k * .36, -.75 + k * .36, .35, .75, .8, .92, ['#f6e6c8', '#c88a5a', '#f4f1ea', '#e8b4c8', '#f2d07a', '#8a5a3a'][k])
    return M


def auto(lod):
    """A parked car (no rack): a small sedan or hatchback in a common colour."""
    M = K.Mesh(f'auto-{lod}')
    col = R.choice(['#c8ccd0', '#f4f1ea', '#2a2c30', '#8a1e1e', '#3a5a8a'])
    bx(M, -.85, .85, -2.0, 2.0, .3, .95, col)
    bx(M, -.8, .8, -1.1, .8, .95, 1.42, col)
    bx(M, -.81, .81, -1.0, .7, 1.0, 1.36, GLASS)
    for sx in (-1, 1):
        for sy in (-1.3, 1.3): bx(M, sx * .78 - (.12 if sx < 0 else 0), sx * .78 + (.12 if sx > 0 else 0), sy - .3, sy + .3, 0, .6, DARK)
    if lod <= 1:
        for sx in (-.6, .6): bx(M, sx - .15, sx + .15, 2.0, 2.02, .6, .75, '#f4f0d8'); bx(M, sx - .15, sx + .15, -2.02, -2.0, .65, .78, '#c82a2a')
    return M


def resalto(lod):
    """The summit's painted hump: a yellow band across one lane, 3.6 × 4 m, a few cm proud of the road (x across)."""
    M = K.Mesh(f'resalto-{lod}')
    bx(M, -1.8, 1.8, -2.0, 2.0, 0, .05, '#e8c42a', skip=('b',))
    return M


def mulata(lod):
    """María Mulata (1997) at the Portada al Mar roundabout: the great-tailed grackle in black steel, 5 m with its pedestal."""
    M = K.Mesh(f'mulata-{lod}')
    bx(M, -1.2, 1.2, -1.2, 1.2, 0, 1.6, '#b8b2a6')
    blk = '#16181c'
    M.merge(beam_mesh((0, -.9, 2.6), (0, .7, 3.1), .7, .8, blk))       # the body
    M.merge(beam_mesh((0, .7, 3.1), (0, 1.25, 3.6), .4, .45, blk))     # neck and head
    M.merge(beam_mesh((0, 1.25, 3.6), (0, 1.75, 3.5), .12, .1, blk))   # the beak
    M.merge(beam_mesh((0, -.9, 2.6), (0, -2.0, 3.6), .5, .08, blk))    # the long keeled tail
    for sx in (-.15, .15): M.merge(beam_mesh((sx, 0, 2.3), (sx, .05, 1.6), .06, .06, blk))   # the legs
    return M


def balaustrada(lod):
    """[km18 open items, 13 Dec] (owner's photo from the top) a summit restaurant's terrace edge: a rough stone and render
    retaining wall, a white balustrade of turned balusters on it under a yellow cap, a ball finial on the end post. 9 m
    along x, the terrace (+y) behind it, its top 2.3 m over its foot; the foot runs 1 m under the ground."""
    M = K.Mesh(f'balaustrada-{lod}')
    L, WH, CAP = 9.0, 1.3, '#e3b23c'
    bx(M, -L / 2, L / 2, -.25, .25, -1.0, WH, '#8f877a')                     # the wall (weathered render over stone)
    if lod <= 1:
        for k in range(5): x = -L / 2 + .6 + k * 1.9; bx(M, x, x + .7, -.26, -.25, .1 + (k % 2) * .35, .45 + (k % 2) * .35, '#a58c74')   # bare stone patches
    bx(M, -L / 2, L / 2, -.2, .2, WH, WH + .12, '#f2f0ea')                   # the plinth
    n = 30 if lod == 0 else 12 if lod == 1 else 0
    for k in range(n):
        x = -L / 2 + .35 + k * (L - .7) / max(1, n - 1)
        if lod == 0:
            bx(M, x - .05, x + .05, -.05, .05, WH + .12, WH + .3, '#f2f0ea'); bx(M, x - .08, x + .08, -.08, .08, WH + .3, WH + .62, '#f4f2ec'); bx(M, x - .05, x + .05, -.05, .05, WH + .62, WH + .86, '#f2f0ea')
        else: bx(M, x - .07, x + .07, -.07, .07, WH + .12, WH + .86, '#f2f0ea')
    if lod == 2: bx(M, -L / 2, L / 2, -.06, .06, WH + .12, WH + .86, '#e9e6de')
    bx(M, -L / 2, L / 2, -.22, .22, WH + .86, WH + 1.0, CAP)                 # the yellow cap
    bx(M, -L / 2 - .25, -L / 2 + .25, -.25, .25, WH + .12, WH + 1.05, '#f2f0ea')   # the end post
    cyl(M, -L / 2, 0, WH + 1.05, WH + 1.35, .2, CAP, 8 if lod == 0 else 5)        # its ball (an eight-sided drum at this size)
    return M


def balusters(M, a, b, lod, Z0, axis='x', at=0.0):
    """A white balustrade from a to b along x (axis 'x', at y = at) or along y (axis 'y', at x = at): plinth, turned balusters,
    the yellow cap; its foot at Z0, 1 m tall."""
    def B(u0, u1, v0, v1, z0, z1, col):
        if axis == 'x': bx(M, u0, u1, at + v0, at + v1, z0, z1, col)
        else: bx(M, at + v0, at + v1, u0, u1, z0, z1, col)
    W, CAP = '#f2f0ea', '#e3b23c'
    B(a, b, -.18, .18, Z0, Z0 + .12, W)
    n = max(2, int(abs(b - a) / .3)) if lod == 0 else max(2, int(abs(b - a) / .75)) if lod == 1 else 0
    for k in range(n):
        u = a + .15 + k * (b - a - .3) / max(1, n - 1)
        if lod == 0:
            B(u - .05, u + .05, -.05, .05, Z0 + .12, Z0 + .3, W); B(u - .08, u + .08, -.08, .08, Z0 + .3, Z0 + .62, '#f4f2ec'); B(u - .05, u + .05, -.05, .05, Z0 + .62, Z0 + .86, W)
        else: B(u - .07, u + .07, -.07, .07, Z0 + .12, Z0 + .86, W)
    if lod == 2: B(a, b, -.06, .06, Z0 + .12, Z0 + .86, '#e9e6de')
    B(a, b, -.2, .2, Z0 + .86, Z0 + 1.0, CAP)


def mirador(lod):
    """[km18 open items, 13 Dec] (owner's photo from the top: the view over a restaurant terrace's yellow-capped balustrade)
    a summit restaurant's mirador hung out over the slope: a concrete slab on tall columns, a tiled floor, the white
    balustrade round its open sides. 8 m along x, 6 m deep; the floor at z 0 (placed at the road's height + 2.4 m), the
    columns 16 m down into whatever ground is there; the land side (+y) open, the view over the −y edge."""
    M = K.Mesh(f'mirador-{lod}')
    X, Y = 4.0, 3.0
    bx(M, -X, X, -Y, Y, -.32, 0, '#bdb6aa')                                 # the slab
    bx(M, -X + .05, X - .05, -Y + .05, Y - .05, 0, .02, '#b4644a')          # terracotta tiles
    if lod == 0:
        for k in range(1, 8): bx(M, -X + k, -X + k + .02, -Y + .05, Y - .05, .02, .025, '#9c5842')   # tile joints
    # [km18 finish, 13 Dec] the restaurant under it, not bare columns (on stilts over flat ground it read as a lifeguard tower):
    # two storeys of painted render and brick stepping down the slope, windows, a door, an awning; the walls run 16 m down
    bx(M, -X + .15, X - .15, -Y + .15, Y - .15, -16, -.32, '#e9dcc0')
    if lod <= 1:
        bx(M, -X + .14, X - .14, -Y + .14, Y - .14, -16, -5.6, '#b0644a')          # the lower storey in bare brick
        for fl in (-2.9, -5.6 - 2.7):
            for k in range(3):
                x = -X + 1.2 + k * 2.8
                bx(M, x, x + 1.4, -Y + .12, -Y + .14, fl + .6, fl + 1.9, '#2f3b46')  # windows to the view
                bx(M, x, x + 1.4, Y - .14, Y - .12, fl + .6, fl + 1.9, '#2f3b46')     # and to the land side
                bx(M, -X + .12, -X + .14, -Y + 1.0 + k * 1.6, -Y + 1.9 + k * 1.6, fl + .6, fl + 1.9, '#2f3b46')
                bx(M, X - .14, X - .12, -Y + 1.0 + k * 1.6, -Y + 1.9 + k * 1.6, fl + .6, fl + 1.9, '#2f3b46') if k < 2 else None
        bx(M, X - .14, X - .12, Y - 2.2, Y - 1.1, -2.9, -.6, '#6b4630')            # a door on the land side
        M.quad((-X - .1, -Y - .9, -2.75), (X + .1, -Y - .9, -2.75), (X + .1, -Y + .15, -2.4), (-X - .1, -Y + .15, -2.4), '#9aa3a6')   # a zinc awning
    balusters(M, -X, X, lod, .02, 'x', -Y + .2)                            # the view edge
    balusters(M, -Y + .2, Y - .6, lod, .02, 'y', -X + .2); balusters(M, -Y + .2, Y - .6, lod, .02, 'y', X - .2)
    for x in (-X + .2, X - .2): cyl(M, x, -Y + .2, 1.0, 1.3, .18, '#e3b23c', 8 if lod == 0 else 5)   # ball finials on the corners
    if lod <= 1:   # a plastic table and two chairs, and a potted plant
        bx(M, 1.6, 2.4, .6, 1.4, .72, .76, '#f4f4f0'); bx(M, 1.96, 2.04, .96, 1.04, .02, .72, '#f4f4f0')
        for cx in (1.1, 2.9): bx(M, cx - .22, cx + .22, .8, 1.2, .42, .46, '#f4f4f0'); bx(M, cx - .22, cx + .22, (1.24 if cx > 2 else .76) - .02, (1.24 if cx > 2 else .76) + .02, .46, .9, '#f4f4f0')
        cyl(M, -3.2, 2.2, .02, .5, .3, '#a45a3a', 6); bx(M, -3.5, -2.9, 1.9, 2.5, .5, 1.3, '#3f6a2e')
    return M


def torre(lod):
    """[km18 open items, 13 Dec] (owner's photo) a telecom mast on a far hill: a tapering lattice in red and white bands,
    32 m, two dishes and a panel ring near the top; drawn solid past lod 0 so it still reads half a kilometre off."""
    M = K.Mesh(f'torre-{lod}')
    H, B, T = 32.0, 1.6, .5
    bands = 8
    for k in range(bands):
        z0, z1 = H * k / bands, H * (k + 1) / bands
        w0, w1 = B + (T - B) * k / bands, B + (T - B) * (k + 1) / bands
        col = '#d23a2c' if k % 2 == 0 else '#f2f0ea'
        if lod == 0:
            for sx in (-1, 1):
                for sy in (-1, 1): M.merge(beam_mesh((sx * w0 / 2, sy * w0 / 2, z0), (sx * w1 / 2, sy * w1 / 2, z1), .09, .09, col))
            for sx, sy, tx, ty in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
                M.merge(beam_mesh((sx * w0 / 2, sy * w0 / 2, z0), (tx * w1 / 2, ty * w1 / 2, z1), .05, .05, col))
        else:
            w = (w0 + w1) / 2 * .75; bx(M, -w / 2, w / 2, -w / 2, w / 2, z0, z1, col)
    bx(M, -.08, .08, -.08, .08, H, H + 3.0, '#d23a2c')                      # the top mast
    for a in (0, 2.1):
        cyl(M, math.cos(a) * .5, math.sin(a) * .5, H - 4.5, H - 3.6, .45, '#e8e8e4', 8 if lod == 0 else 5)   # the dishes (as drums)
    bx(M, -.45, .45, -.45, .45, H - 1.8, H - .6, '#d8d8d4')                 # the panel ring
    bx(M, -2.2, 2.2, -1.6, 1.6, 0, 2.6, '#cfc8ba')                          # the equipment hut at its foot
    return M


# ---------------------------------------------------------------- [km18 feel, 13 Dec] Vista Hermosa (Street View, 4.5 km)
def torre_at(lod):
    """A high-tension lattice tower on the hill above Vista Hermosa: four galvanised legs tapering from a 7 m base to 1.8 m
    at the waist (24 m), cross-braced in panels, two cross-arms with hanging insulator strings, an earth-wire peak; 31 m.
    lod 1: half the braces; lod 2: the legs and arms only. Origin: the tower's centre on the ground."""
    M = K.Mesh(f'torre_at-{lod}')
    col, H, W0, W1, Hw = '#9aa0a3', 31.0, 3.5, .9, 24.0
    half = lambda z: W0 + (W1 - W0) * min(1, z / Hw)
    leg = .16 if lod < 2 else .3
    for sx in (-1, 1):
        for sy in (-1, 1):
            M.merge(beam_mesh((sx * W0, sy * W0, 0), (sx * W1, sy * W1, Hw), leg, leg, col))
            M.merge(beam_mesh((sx * W1, sy * W1, Hw), (sx * W1 * .7, sy * W1 * .7, H - 2.5), leg * .8, leg * .8, col))
    if lod < 2:
        panels = 8 if lod == 0 else 4
        for k in range(panels):
            z0, z1 = Hw * k / panels, Hw * (k + 1) / panels
            h0, h1 = half(z0), half(z1)
            for face in range(4):
                for flip in (0, 1):
                    a = [(-h0, -h0), (h0, -h0), (h0, h0), (-h0, h0)][face]
                    b = [(h1, -h1), (h1, h1), (-h1, h1), (-h1, -h1)][face]
                    if flip:
                        a, b = [(h0, -h0), (h0, h0), (-h0, h0), (-h0, -h0)][face], [(-h1, -h1), (h1, -h1), (h1, h1), (-h1, h1)][face]
                    M.merge(beam_mesh((a[0], a[1], z0), (b[0], b[1], z1), .07, .07, col))
    for z, reach in ((Hw, 7.5), (Hw + 3.5, 5.5)):          # the cross-arms, and the insulator strings under their tips
        M.merge(beam_mesh((-reach, 0, z), (reach, 0, z), .35, .5, col))
        for sx in (-1, 1):
            bx(M, sx * reach - .12, sx * reach + .12, -.12, .12, z - 2.4, z, '#5a6e7a' if lod < 2 else col)
    bx(M, -.15, .15, -.15, .15, H - 2.5, H, col)            # the earth-wire peak
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(M, sx * W0 - .5, sx * W0 + .5, sy * W0 - .5, sy * W0 + .5, -.4, .25, '#9d988e')   # the footings
    return M


def llantas(lod):
    """Painted-tyre planters along a verge (Street View, Vista Hermosa): five old tyres laid flat, painted white, yellow or
    sky blue, filled with earth and a small plant. 4.4 m long along x; front +Y. Origin: the row's centre on the ground."""
    M = K.Mesh(f'llantas-{lod}')
    rnd = random.Random(44)
    seg = 12 if lod == 0 else 8 if lod == 1 else 6
    paints = ('#efefea', '#e8c43a', '#7fb3d6', '#efefea', '#d9573e')
    for k in range(5):
        x = -1.8 + k * .9 + (rnd.random() - .5) * .12
        cyl(M, x, 0, -.05, .2, .34, paints[k % len(paints)], seg)
        cyl(M, x, 0, .2, .215, .2, '#5a4632', seg)        # the earth inside
        if lod < 2:
            shoots(M, x, 0, .2, 4 if lod == 0 else 3, .35 + rnd.random() * .2, ('#3f7a35', '#5a8f3a', '#2f6a35'), lod, rnd, 4)
    return M


# ---------------------------------------------------------------- the facade pieces on their own (gallery)
def piece(fn, lod):
    M = K.Mesh('p'); fn(M, lod); return M


PIECES = {
    'as_fx_shutter': lambda M, l: shutter(M, 0, 0, 0, 3.0, 2.3, '#3f7fc0', l),
    'as_fx_reja': lambda M, l: reja(M, 0, 0, .9, 1.3, 1.2, l),
    'as_fx_puerta': lambda M, l: puerta(M, 0, 0, 0, 1.0, 2.15, '#2f6fa8', l),
    'as_fx_balcon': lambda M, l: balcon(M, 0, 0, 2.7, 2.6, .95, l, '#f1e7d2'),
    'as_fx_tejadillo': lambda M, l: tejadillo(M, 0, 0, 2.75, 3.4, .9, l),
    'as_fx_escalera': lambda M, l: escalera(M, 0, 4.2, 0, 2.65, l),
    'as_fx_tanque': lambda M, l: tanque(M, 0, 0, 0, l),
    'as_fx_antena': lambda M, l: antena(M, 0, 0, 0, l),
}


def main():
    assets = {}
    for v in range(8):
        assets[f'as_casa{v}'] = tuple([casa(v, l).obj()] for l in range(3))
    for name, fn in (('as_iglesia', iglesia), ('as_bomberos', bomberos), ('as_escuela', escuela), ('as_bomba', bomba), ('as_restaurante', restaurante),
                     ('as_kiosko', kiosko), ('as_frutas', frutas), ('as_mesas', mesas), ('as_moto', moto), ('as_banca', banca),
                     ('as_arco', arco), ('as_podio', podio), ('as_carro', carro), ('as_andamio', andamio), ('as_gruta', gruta), ('as_cerca', cerca),
                     ('as_puente', puente), ('as_valla', valla), ('as_galpon', galpon), ('as_toldo', toldo), ('as_auto', auto), ('as_resalto', resalto), ('as_mulata', mulata), ('as_balaustrada', balaustrada), ('as_torre_at', torre_at), ('as_llantas', llantas), ('as_mirador', mirador), ('as_torre', torre)):
        assets[name] = tuple([fn(l).obj()] for l in range(3))
    for name, fn in PIECES.items():
        assets[name] = tuple([piece(fn, l).obj()] for l in range(3))
    K.export_lods('models/ascenso/kit.json', assets, scale=50, note='Ascenso (KM 18, Cali): barrio houses, landmarks, the summit stands and the race furniture — tools/blender/ascenso/ascenso.py')


sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vehicles')); import regional; regional.swap(globals())   # ([vehicles plan V3, 21 Dec] this region's vehicles from the vehicle library: tools/blender/vehicles/regional.py)

main()

