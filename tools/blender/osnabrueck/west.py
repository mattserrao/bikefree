"""Osnabrück · west (work package B of v2, docs/osnabrueck/AGENTS.md): the Blender kit of the Westerberg's fields, the
Büdchen and the allotments — models/osnabrueck/west.json ("bikefree-scenery-1", three hand-made LODs each), placed by
js/world/toolbox/landmarks/osnabrueck/west.js. Sources: docs/osnabrueck/REFERENCES.md, "Fields, Westerberg and the university".

  os_west_hedge      a field hedgerow, 6 m along +Y: hawthorn, blackthorn and field maple in mid-October (olive, russet, a
                     dull gold), ~2.2 m high, lumpy — the Westerberg's fields are edged by them (OSM barrier=hedge)
  os_west_laube      an allotment arbour (Gartenlaube): BKleingG §3 allows at most 24 m² — a 3 × 4 m timber hut, a shallow
                     gable of dark roofing felt, a door, a window, a little roofed porch (its front −Y)
  os_west_bauwagen   the Weltacker's construction trailer (photo, 2000m2.eu): a 6 m box on two axles, painted green, a
                     curved roof of corrugated sheet, its long side −Y
  os_west_beerset    a Bierzeltgarnitur (photo, destination.one "Büdchen am Westerberg"): a 2.2 m folding table and its two
                     benches, spruce tops on green legs
  os_west_deckchair  a canvas deckchair (the same photo: red-and-white striped, on the wood chips), facing −Y
  os_west_kiosk      the Büdchen itself (the same photo: a small white timber hut behind the tent): 4 × 3 m, a serving hatch
                     on −Y with its flap up, a shallow gable roof
  os_west_tent       the beer garden's stretch tent (the same photo): a taupe membrane pulled up by eight poles into
                     peaks, ~16 × 11 m, the edges guyed down to ~2 m
  os_west_shopsign   the Hofladen Gut Muesenburg's sign (photo, komoot highlight 6418487): a white board on two posts
                     under a little mossy shingle roof, facing −Y

    $BLENDER_PY tools/blender/osnabrueck/west.py      (a Python 3.11 with the bpy 5.0 module)
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

TIMBER = '#8a6a48'
FELT = '#3d3b39'
GREEN_LEG = '#3f6a3a'
SPRUCE = '#c49a62'


def hsh(*k):
    s = math.sin(sum((i + 1) * 12.9898 * v for i, v in enumerate(k)) + 78.233) * 43758.5453
    return s - math.floor(s)


# ---------------------------------------------------------------- the fields
HEDGE_COLS = ['#5a6534', '#4e5a30', '#6d6a36', '#8a7a3a', '#7a4a2a', '#646b38', '#93803e']


def hedge(level):
    """level 0: seven lumps; 1: three; 2: a single tapered box."""
    if level == 2:
        m = K.Mesh('hedge2')
        b, t = (.85, 2.1), (.45, 2.25)
        m.quad((b[0], -3, 0), (b[0], 3, 0), (t[0], 3, t[1]), (t[0], -3, t[1]), '#5e6334')
        m.quad((-b[0], 3, 0), (-b[0], -3, 0), (-t[0], -3, t[1]), (-t[0], 3, t[1]), '#56602f')
        m.quad((-t[0], -3, t[1]), (t[0], -3, t[1]), (t[0], 3, t[1]), (-t[0], 3, t[1]), '#6a6a38')
        return [m.obj()]
    objs = []
    n = 4 if level == 0 else 2
    for k in range(n):
        y = -3 + (k + .5) * 6 / n
        r = 1.0 * (.9 + .2 * hsh(k, 3))
        col = HEDGE_COLS[int(hsh(k, 7) * len(HEDGE_COLS))]
        # (each lump longer than it is tall, overlapping its neighbours: a rounded, continuous top)
        s = K.sphere((0, y, .95 + .2 * hsh(k, 5)), r, col, sub=1, scale=(.9, 6 / n * .62 / r, 1.2), name='lump')
        if level == 0: K.displace(s, .22, 1.4, seed=k)
        objs.append(s)
    for o in objs:
        o.data.transform(o.matrix_basis); o.matrix_basis.identity()
        for v in o.data.vertices: v.co.z = max(v.co.z, -.3)
        K.tint_by(o, lambda co, nn, c=o['tint']: tuple(ch * (.72 + .28 * max(0, nn.z)) for ch in c))
    return objs


# ---------------------------------------------------------------- the allotments
def laube(level):
    m = K.Mesh('laube')
    W, D, H, R = 2.0, 1.5, 2.2, 2.75   # half width (x), half depth (y), eaves, ridge
    wall = '#b9b4a6'   # (tinted per hut by the placer)
    # walls
    m.quad((-W, -D, 0), (W, -D, 0), (W, -D, H), (-W, -D, H), wall)
    m.quad((W, D, 0), (-W, D, 0), (-W, D, H), (W, D, H), wall)
    m.face([(W, -D, 0), (W, D, 0), (W, D, H), (W, 0, R), (W, -D, H)], wall)
    m.face([(-W, D, 0), (-W, -D, 0), (-W, -D, H), (-W, 0, R), (-W, D, H)], wall)
    # roof (felt), 0.3 m overhang
    o = .3
    m.quad((-W - o, -D - o, H - .12), (W + o, -D - o, H - .12), (W + o, 0, R), (-W - o, 0, R), FELT)
    m.quad((W + o, D + o, H - .12), (-W - o, D + o, H - .12), (-W - o, 0, R), (W + o, 0, R), FELT)
    if level < 2:
        # door and window on the front, a little proud
        m.quad((-1.3, -D - .03, 0), (-.5, -D - .03, 0), (-.5, -D - .03, 1.9), (-1.3, -D - .03, 1.9), '#5a3f2c')
        m.quad((.2, -D - .03, .95), (1.3, -D - .03, .95), (1.3, -D - .03, 1.75), (.2, -D - .03, 1.75), '#2c3238')
        m.quad((.1, -D - .04, .88), (1.4, -D - .04, .88), (1.4, -D - .04, .95), (.1, -D - .04, .95), '#e8e4da')
    objs = [m.obj()]
    if level == 0:
        # the porch: two posts and a small lean-to roof
        for x in (-1.9, 1.9):
            objs.append(K.beam((x, -D - 1.2, 0), (x, -D - 1.2, 2.05), .09, .09, TIMBER, 'post'))
        p = K.Mesh('porch'); p.quad((-2.1, -D - 1.45, 1.95), (2.1, -D - 1.45, 1.95), (2.1, -D, 2.2), (-2.1, -D, 2.2), FELT)
        p.quad((2.1, -D - 1.45, 1.93), (-2.1, -D - 1.45, 1.93), (-2.1, -D, 2.18), (2.1, -D, 2.18), '#4a4744')
        objs.append(p.obj())
        objs.append(K.box((0, D + .25, .45), (.6, .5, .9), '#3e6a3c', 'rainbutt'))   # (a green rain barrel at the back)
    return objs


def bauwagen(level):
    m = K.Mesh('bw')
    L, W, z0, z1 = 3.0, 1.2, .55, 2.6
    green = '#5b8a3c'
    m.quad((-L, -W, z0), (L, -W, z0), (L, -W, z1), (-L, -W, z1), green)
    m.quad((L, W, z0), (-L, W, z0), (-L, W, z1), (L, W, z1), green)
    m.quad((L, -W, z0), (L, W, z0), (L, W, z1), (L, -W, z1), '#4f7a34')
    m.quad((-L, W, z0), (-L, -W, z0), (-L, -W, z1), (-L, W, z1), '#4f7a34')
    # curved roof: 4 facets
    seg = 4 if level < 2 else 2
    for k in range(seg):
        a0, a1 = math.pi * k / seg, math.pi * (k + 1) / seg
        y0, y1 = -math.cos(a0) * (W + .08), -math.cos(a1) * (W + .08)
        h0, h1 = z1 + math.sin(a0) * .38, z1 + math.sin(a1) * .38
        m.quad((-L - .1, y0, h0), (L + .1, y0, h0), (L + .1, y1, h1), (-L - .1, y1, h1), '#9a958a')
    if level < 2:
        # the mural panel (a blue drop on green), the chalkboard, a window and the door at the end
        m.quad((-2.2, -W - .02, 1.0), (-.6, -W - .02, 1.0), (-.6, -W - .02, 2.3), (-2.2, -W - .02, 2.3), '#7fb24a')
        m.quad((-1.65, -W - .03, 1.25), (-1.1, -W - .03, 1.25), (-1.1, -W - .03, 1.95), (-1.65, -W - .03, 1.95), '#3a78b8')
        m.quad((-.4, -W - .02, .95), (2.6, -W - .02, .95), (2.6, -W - .02, 2.3), (-.4, -W - .02, 2.3), '#2b2e2c')
        m.quad((L + .02, -.45, .7), (L + .02, .45, .7), (L + .02, .45, 2.3), (L + .02, -.45, 2.3), '#a24a28')
    objs = [m.obj()]
    if level == 0:
        for x in (-1.8, 1.8):
            for y in (-1.0, 1.0):
                w = K.cylinder((0, 0, -.1), .38, .2, '#2a2a2a', seg=8, name='wheel'); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (x, y, .38); objs.append(w)
        objs.append(K.beam((L, 0, .45), (L + 1.4, 0, .4), .1, .1, '#3a3a3a', 'drawbar'))
        for o in objs[1:]:
            o.data.transform(o.matrix_basis); o.matrix_basis.identity()
    return objs


# ---------------------------------------------------------------- the Büdchen
def beerset(level):
    objs = []
    objs.append(K.box((0, 0, .76), (2.2, .5, .04), SPRUCE, 'table'))
    for y in (-.62, .62):
        objs.append(K.box((0, y, .46), (2.2, .25, .035), SPRUCE, 'bench'))
    if level == 0:
        for x in (-.85, .85):
            objs.append(K.beam((x, -.2, 0), (x, .2, .74), .04, .04, GREEN_LEG, 'leg'))
            objs.append(K.beam((x, .2, 0), (x, -.2, .74), .04, .04, GREEN_LEG, 'leg'))
            for y in (-.62, .62):
                objs.append(K.beam((x, y - .1, 0), (x, y + .1, .44), .035, .035, GREEN_LEG, 'bleg'))
    elif level == 1:
        for x in (-.85, .85):
            objs.append(K.box((x, 0, .37), (.05, .4, .74), GREEN_LEG, 'leg'))
    return objs


def deckchair(level):
    m = K.Mesh('dc')
    # the frame (side rails) and the striped canvas sling from the top bar down to the front
    top, front = (0, .55, 1.0), (0, -.55, .35)
    stripes = 6 if level == 0 else 2
    for k in range(stripes):
        t0, t1 = k / stripes, (k + 1) / stripes
        col = '#c23a2e' if k % 2 == 0 else '#efe9dc'
        if level > 0: col = '#d06a5a'
        y0 = top[1] + (front[1] - top[1]) * t0; z0 = top[2] + (front[2] - top[2]) * t0 - .18 * math.sin(math.pi * t0)
        y1 = top[1] + (front[1] - top[1]) * t1; z1 = top[2] + (front[2] - top[2]) * t1 - .18 * math.sin(math.pi * t1)
        m.quad((-.27, y1, z1), (.27, y1, z1), (.27, y0, z0), (-.27, y0, z0), col)
        m.quad((.27, y1, z1 - .01), (-.27, y1, z1 - .01), (-.27, y0, z0 - .01), (.27, y0, z0 - .01), col)
    objs = [m.obj()]
    if level < 2:
        for x in (-.3, .3):
            objs.append(K.beam((x, .7, 0), (x, .5, 1.05), .035, .025, '#b08a5a', 'rail'))
            objs.append(K.beam((x, -.6, 0), (x, -.5, .4), .035, .025, '#b08a5a', 'rail'))
    return objs


def kiosk(level):
    m = K.Mesh('kiosk')
    W, D, H, R = 2.0, 1.5, 2.5, 3.0
    white, trim = '#ece9e0', '#6a7a6a'
    m.quad((-W, -D, 0), (W, -D, 0), (W, -D, H), (-W, -D, H), white)
    m.quad((W, D, 0), (-W, D, 0), (-W, D, H), (W, D, H), white)
    m.face([(W, -D, 0), (W, D, 0), (W, D, H), (W, 0, R), (W, -D, H)], white)
    m.face([(-W, D, 0), (-W, -D, 0), (-W, -D, H), (-W, 0, R), (-W, D, H)], white)
    o = .35
    m.quad((-W - o, -D - o, H - .1), (W + o, -D - o, H - .1), (W + o, 0, R), (-W - o, 0, R), '#4a4c4e')
    m.quad((W + o, D + o, H - .1), (-W - o, D + o, H - .1), (-W - o, 0, R), (W + o, 0, R), '#4a4c4e')
    if level < 2:
        m.quad((-1.5, -D - .02, 1.0), (1.5, -D - .02, 1.0), (1.5, -D - .02, 2.0), (-1.5, -D - .02, 2.0), '#2b3034')   # the hatch
        m.quad((-1.6, -D - .03, .92), (1.6, -D - .03, .92), (1.6, -D - .5, 1.0), (-1.6, -D - .5, 1.0), SPRUCE)        # the counter
        m.quad((-1.55, -D - .02, 2.0), (1.55, -D - .02, 2.0), (1.55, -D - .9, 2.45), (-1.55, -D - .9, 2.45), trim)    # the flap, up
        m.quad((1.55, -D - .03, 2.0), (-1.55, -D - .03, 2.0), (-1.55, -D - .91, 2.44), (1.55, -D - .91, 2.44), trim)
        m.quad((W + .02, -.4, 0), (W + .02, .4, 0), (W + .02, .4, 2.0), (W + .02, -.4, 2.0), '#8a7a62')                # door
    return [m.obj()]


def tent(level):
    """A stretch tent: poles at (x, y, top); the membrane is a grid whose height is pulled up near each pole."""
    poles = [(-6.5, -3.2, 5.2), (-1.5, -3.6, 5.8), (3.8, -3.2, 5.4), (7.2, 1.0, 4.6), (2.5, 3.4, 5.6), (-2.8, 3.2, 5.0), (-7.4, .6, 4.4), (.5, 0, 6.2)]
    nx, ny = (22, 14) if level == 0 else (11, 7) if level == 1 else (6, 4)
    X, Y = 8.2, 5.4
    def h(x, y):
        e = max(abs(x) / X, abs(y) / Y)   # (the edge drops to ~2 m)
        z = 2.0
        for px, py, pt in poles:
            d = math.hypot(x - px, y - py)
            z = max(z, pt - d * .62)
        return z - max(0, e - .7) * 2.2
    m = K.Mesh('tent')
    P = [[(-X + 2 * X * i / nx, -Y + 2 * Y * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]
            q3 = [(x, y, h(x, y)) for x, y in q]
            shade = .92 + .08 * hsh(i, j)
            c = tuple(v * shade for v in K.rgb('#7a6a58'))
            m.quad(q3[0], q3[1], q3[2], q3[3], c)
            m.quad(q3[3], q3[2], q3[1], q3[0], tuple(v * .7 for v in c))   # (its underside, darker: lit warm by the spots at night)
    objs = [m.obj()]
    for px, py, pt in poles:
        objs.append(K.cylinder((px, py, 0), .05, pt, '#c9c9c4', seg=4 if level else 6, caps=False, name='pole'))
    if level == 0:   # the guy lines at the corners, as thin beams down to pegs
        for cx, cy in ((-X, -Y), (X, -Y), (X, Y), (-X, Y)):
            objs.append(K.beam((cx, cy, h(cx * .98, cy * .98)), (cx * 1.18, cy * 1.25, 0), .02, .02, '#c9c9c4', 'guy'))
        for px, py, pt in poles[:6]:   # spotlights on the poles
            objs.append(K.box((px, py - .1, pt - 1.6), (.16, .16, .2), '#2a2a2a', 'spot'))
    return objs


def shopsign(level):
    objs = []
    for x in (-.75, .75):
        objs.append(K.box((x, 0, .8), (.1, .1, 1.6), '#6a5038', 'post'))
    objs.append(K.box((0, -.02, 1.05), (1.45, .05, .8), '#f2f0ea', 'board'))
    if level < 2:
        objs.append(K.box((0, -.05, 1.25), (1.2, .02, .16), '#2f7a3a', 'text'))   # "Hofladen" in green
        objs.append(K.box((0, -.05, 1.02), (1.0, .02, .11), '#b0302a', 'text'))   # "Gut Muesenburg" in red
        objs.append(K.box((0, -.05, .82), (1.1, .02, .1), '#2f7a3a', 'text'))
    m = K.Mesh('signroof')
    m.quad((-.95, -.45, 1.5), (.95, -.45, 1.5), (.95, 0, 1.78), (-.95, 0, 1.78), '#5d6a38')
    m.quad((.95, .45, 1.5), (-.95, .45, 1.5), (-.95, 0, 1.78), (.95, 0, 1.78), '#5d6a38')
    objs.append(m.obj())
    return objs


def main():
    K.reset()
    assets = {
        'os_west_hedge': (hedge(0), hedge(1), hedge(2)),
        'os_west_laube': (laube(0), laube(1), laube(2)),
        'os_west_bauwagen': (bauwagen(0), bauwagen(1), bauwagen(2)),
        'os_west_beerset': (beerset(0), beerset(1), beerset(2)),
        'os_west_deckchair': (deckchair(0), deckchair(1), deckchair(2)),
        'os_west_kiosk': (kiosk(0), kiosk(1), kiosk(2)),
        'os_west_tent': (tent(0), tent(1), tent(2)),
        'os_west_shopsign': (shopsign(0), shopsign(1), shopsign(2)),
    }
    K.export_lods('models/osnabrueck/west.json', assets, scale=50,
                  note='Osnabrück · west (v2 package B): tools/blender/osnabrueck/west.py')


if __name__ == '__main__':
    main()
