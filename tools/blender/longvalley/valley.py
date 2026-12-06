"""Long Valley — the valley area's Blender kit (models/longvalley/valley.json): the pieces the valley's landmarks
(js/world/toolbox/landmarks/longvalley/valley.js) set along the canal, in the orchards, the village, the forest and on
the lake. The parts that follow the ground or a way (the aqueduct's arches and trough, the locks' chambers, the
tunnel's lining and its hill) are swept at runtime in valley.js; these are the fixed-shape pieces.

    <bpy 5 python> tools/blender/longvalley/valley.py   (kitlib.py: how to run a kit script)

Conventions (kitlib: Blender Z up, metres; exported Y up): every asset is authored with its "along" axis +X and its
"left" +Y, standing on z = 0 — valley.js places it with placeAt(x, y, z, yaw) with yaw = atan2(-dz, dx) for a
direction (dx, dz) in the world.

Palette ("Atlantic-Alpine": a Basque / Pyrenean farm valley): granite #9a958c, lime-wash #e8e1d2, roof slate #4b5560,
Basque oxblood timber #7a2a22, oiled oak #4a3b2c, meadow #7f9a4e, orchard grass #93a95a, canopy #2f4a33.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

GRANITE, GRANITE2, LIME, SLATE = '#9a958c', '#86827a', '#e8e1d2', '#4b5560'
OXBLOOD, OAK, OAK2, IRON = '#7a2a22', '#4a3b2c', '#5d4a36', '#2b2c2e'
WATER = '#16222e'

K.reset(7)


def stone(o, amt=.35, base=GRANITE, seed=0, var=.08):
    """Granite / limestone: a little per-vertex variation in tone, then the cavity term."""
    b = K.rgb(base)
    rnd = random.Random(seed)
    def f(co, n):
        k = 1 + (math.sin(co.x * 1.7 + seed) * math.sin(co.y * 2.3 - seed) * math.sin(co.z * 1.9 + 2 * seed)) * var + (rnd.random() - .5) * var
        return tuple(min(1, c * k) for c in b)
    K.tint_by(o, f)
    K.dirt(o, amt)
    return o


# ------------------------------------------------------------------ the locks' mitre gates
def gates(H):
    """A pair of mitre gates for a 6 m chamber (y ±3), their mitre pointing +X (upstream, the higher pound), heels at
    x = 0; H from the chamber's floor (z = 0) to the gates' top. The balance beams out over the copings (-X), the
    walkway planks and a handrail on each leaf."""
    objs = []
    for s in (1, -1):
        heel, toe = (0.0, s * 3.0), (1.05, 0.0)
        o = K.beam((heel[0], heel[1], H / 2), (toe[0], toe[1], H / 2), .34, H, OAK, name='leaf'); stone(o, .3, OAK, 3, .12); objs.append(o)
        # the leaf's frame: stiles at heel and toe, three rails across its face (downstream side)
        dx, dy = toe[0] - heel[0], toe[1] - heel[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * s, dx / L * s
        for f in (.04, .96):
            p = (heel[0] + dx * f - nx * .2, heel[1] + dy * f - ny * .2)
            objs.append(K.box((p[0], p[1], H / 2), (.22, .22, H), OAK2, name='stile'))
        for zz in (H * .25, H * .55, H * .85):
            objs.append(K.beam((heel[0] - nx * .22, heel[1] - ny * .22, zz), (toe[0] - nx * .22, toe[1] - ny * .22, zz), .1, .22, OAK2, name='rail'))
        # the walkway along its top and a handrail on posts
        objs.append(K.beam((heel[0] - nx * .3, heel[1] - ny * .3, H + .05), (toe[0] - nx * .3, toe[1] - ny * .3, H + .05), .55, .1, '#6b5a46', name='walk'))
        for f in (.1, .5, .9):
            p = (heel[0] + dx * f - nx * .5, heel[1] + dy * f - ny * .5)
            objs.append(K.box((p[0], p[1], H + .55), (.06, .06, 1.0), IRON, name='post'))
        objs.append(K.beam((heel[0] - nx * .5, heel[1] - ny * .5, H + 1.05), (toe[0] - nx * .5, toe[1] - ny * .5, H + 1.05), .05, .05, IRON, name='hand'))
        # the balance beam: from over the heel out across the coping (downstream and out), white-tipped
        a, b = (0.4, s * 2.7, H + .45), (-5.2, s * 4.6, H + .45)
        o = K.beam(a, b, .38, .4, '#3a2f25', name='balance'); objs.append(o)
        t = (b[0] + (a[0] - b[0]) * .12, b[1] + (a[1] - b[1]) * .12)
        objs.append(K.beam((b[0], b[1], H + .45), (t[0], t[1], H + .45), .42, .44, LIME, name='tip'))
        # the paddle gear (a rack post on the leaf)
        objs.append(K.box((heel[0] + dx * .5 - nx * .35, heel[1] + dy * .5 - ny * .35, H + .5), (.18, .18, .9), IRON, name='rack'))
    return objs


# ------------------------------------------------------------------ the lock keeper's cottage
def lockhouse():
    """A two-storey Basque farmhouse-cottage, 9 × 7 m: lime-washed walls on a granite plinth, granite quoins, a
    slate roof (its ridge along X, the low pitch of the Pyrenees' west), an oxblood timber balcony along its front
    (−Y, toward the canal) under the eaves, shutters, a chimney."""
    objs = []
    W, D, E = 9.0, 7.0, 6.2
    objs.append(stone(K.box((0, 0, .5), (W + .2, D + .2, 1.0), GRANITE2, 'plinth'), .4, GRANITE2, 1))
    o = K.box((0, 0, 1 + (E - 1) / 2), (W, D, E - 1), LIME, 'walls'); stone(o, .25, LIME, 2, .04); objs.append(o)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(6):
                z = 1.0 + k * .85; big = k % 2
                objs.append(K.box((sx * (W / 2 - (.35 if big else .25)), sy * (D / 2 + .02), z + .4), (.7 if big else .5, .08, .8), GRANITE, 'quoin'))
    # the roof: a gable, its ridge along X, 25°, eaves out 0.7 m
    over, rise = .7, (D / 2 + .7) * math.tan(math.radians(25))
    v = [(-W / 2 - over, -D / 2 - over, E), (W / 2 + over, -D / 2 - over, E), (W / 2 + over, 0, E + rise), (-W / 2 - over, 0, E + rise),
         (-W / 2 - over, D / 2 + over, E), (W / 2 + over, D / 2 + over, E)]
    roof = K.from_pydata(v, [(0, 1, 2, 3), (3, 2, 5, 4)], SLATE, 'roof')
    K.tint_by(roof, lambda co, n: tuple(c * (.9 + .1 * math.sin(co.x * 3.1) * math.sin(co.y * 5.3)) for c in K.rgb(SLATE)))
    objs.append(roof)
    # roof thickness (an underside, the eaves' fascia)
    objs.append(K.from_pydata([(p[0], p[1], p[2] - .18) for p in v], [(3, 2, 1, 0), (4, 5, 2, 3)], OAK, 'under'))
    # the gable ends' timber (the Basque half-timbered gable: oxblood posts in the lime-wash)
    for sx in (-1, 1):
        objs.append(K.from_pydata([(sx * W / 2, -D / 2, E), (sx * W / 2, D / 2, E), (sx * W / 2, 0, E + (D / 2) * math.tan(math.radians(25)))],
                                  [(0, 1, 2) if sx > 0 else (2, 1, 0)], LIME, 'gable'))
        for y in (-1.6, 0, 1.6):
            objs.append(K.box((sx * (W / 2 + .03), y, E + .6), (.06, .2, 1.2 + (1.6 - abs(y)) * .5), OXBLOOD, 'tim'))
        objs.append(K.box((sx * (W / 2 + .03), 0, E - .05), (.06, D, .2), OXBLOOD, 'tim'))
    # windows: dark glass, a granite surround, oxblood shutters open either side
    def window(x, y, z, face, w=1.0, h=1.3):
        n = face
        objs.append(K.box((x, y + n * .02, z), (w + .3, .1, h + .3), GRANITE, 'surr'))
        objs.append(K.box((x, y + n * .06, z), (w, .06, h), '#20262b', 'glass'))
        for s in (-1, 1):
            objs.append(K.box((x + s * (w / 2 + .45), y + n * .08, z), (.5, .05, h), OXBLOOD, 'shutter'))
    for x in (-2.6, 0, 2.6):
        window(x, -D / 2, 2.4, -1); window(x, -D / 2, 4.9, -1, h=1.1)
        window(x, D / 2, 2.4, 1); window(x, D / 2, 4.9, 1, h=1.1)
    # the door (oxblood planks under a granite lintel)
    objs.append(K.box((3.4, -D / 2 - .03, 2.1), (1.5, .1, 2.3), GRANITE, 'lintel'))
    objs.append(K.box((3.4, -D / 2 - .07, 2.05), (1.1, .08, 2.1), OXBLOOD, 'door'))
    # the balcony: along the front at the upper floor, under the eaves — joists, a plank floor, turned balusters
    by = -D / 2 - .7
    objs.append(K.box((0, by, 3.85), (W - .6, 1.4, .14), OAK2, 'bfloor'))
    for x in [i * .9 - (W - 1) / 2 for i in range(10)]:
        objs.append(K.box((x, -D / 2 - .35, 3.7), (.14, .7, .16), OAK, 'joist'))
    for x in [i * .3 - (W - .8) / 2 for i in range(28)]:
        objs.append(K.box((x, by - .62, 4.4), (.07, .07, .95), OXBLOOD, 'bal'))
    objs.append(K.box((0, by - .62, 4.92), (W - .7, .14, .1), OXBLOOD, 'brail'))
    for sx in (-1, 1):
        objs.append(K.box((sx * (W / 2 - .45), by - .62, 4.9), (.16, .16, 2.4), OXBLOOD, 'bpost'))
    # the chimney (granite, a slate cap), flower boxes on the balcony
    objs.append(stone(K.box((-2.8, 1.4, E + 1.6), (.8, .7, 3.0), GRANITE, 'chim'), .3, GRANITE, 4))
    objs.append(K.box((-2.8, 1.4, E + 3.15), (1.0, .9, .12), SLATE, 'ccap'))
    for x in (-3, -1, 1, 3):
        objs.append(K.box((x, by - .75, 4.05), (.9, .22, .22), '#6d4c35', 'box'))
        objs.append(K.box((x, by - .75, 4.22), (.85, .2, .14), '#c3443a', 'geranium'))
    # a woodpile and a bench by the door
    objs.append(K.box((-W / 2 - .7, -1.0, .6), (.9, 2.6, 1.2), '#7a6248', 'wood'))
    objs.append(K.box((1.6, -D / 2 - .45, .45), (1.6, .4, .1), OAK, 'bench'))
    return objs


# ------------------------------------------------------------------ the rail tunnel's portal
def seg7(digit):
    """The lit segments (a..g) of a digit."""
    return {'1': 'bc', '8': 'abcdefg', '7': 'abc'}[digit]


def portal():
    """Tunnel du Chemin de Fer's portal (1887): a dressed-granite face 19 m wide, 12 m tall, facing −X; a 10.8 m
    opening (1.7 m walls and a semicircular head, crown at 7.1 m); a ring of 19 voussoirs, alternately granite and
    limestone, the keystone standing proud with the date stone over it; pilasters, a string course, a cornice and a
    parapet; wing walls splayed back to the cutting's sides, stepping down. The face runs from x = 0 back to x = 1.6."""
    objs = []
    R, WALL, HW, TOP = 5.4, 1.7, 9.5, 11.6
    # the face: the two piers either side of the opening, and over the head courses of granite fitted round the arc
    o = K.box((.8, -(HW + R) / 2, TOP / 2), (1.6, HW - R, TOP), GRANITE, 'pierL'); stone(o, .3, GRANITE, 11); objs.append(o)
    o = K.box((.8, (HW + R) / 2, TOP / 2), (1.6, HW - R, TOP), GRANITE, 'pierR'); stone(o, .3, GRANITE, 12); objs.append(o)
    rows = 14
    for k in range(rows):
        z0 = WALL + (TOP - WALL) * k / rows; z1 = WALL + (TOP - WALL) * (k + 1) / rows
        zc = max(z0 - WALL, 0)
        half = math.sqrt(max(0, R * R - zc * zc)) if zc < R else 0
        if half <= 0.01:
            o = K.box((.8, 0, (z0 + z1) / 2), (1.6, 2 * R, z1 - z0), GRANITE, 'course')
        else:
            for s in (-1, 1):
                objs.append(K.box((.8, s * (half + (R - half) / 2), (z0 + z1) / 2), (1.6, R - half, z1 - z0), GRANITE if k % 2 else GRANITE2, 'course'))
            continue
        stone(o, .25, GRANITE if k % 2 else GRANITE2, 20 + k); objs.append(o)
    # the voussoirs: proud of the face by 0.2 m, 19 of them, alternating; the keystone deeper and taller
    NV = 19
    for k in range(NV):
        a0, a1 = math.pi * k / NV, math.pi * (k + 1) / NV
        r0, r1 = R, R + (1.5 if k == NV // 2 else 1.05)
        pts = []
        for a in (a0, a1):
            pts.append((-R * 0 + r0 * -math.cos(a), WALL + r0 * math.sin(a)))
        for a in (a1, a0):
            pts.append((r1 * -math.cos(a), WALL + r1 * math.sin(a)))
        x0 = -.25 if k == NV // 2 else -.18
        v = [(x0, y, z) for y, z in pts] + [(.1, y, z) for y, z in pts]
        f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        col = '#b8b2a5' if k % 2 else '#d6cfbf'
        if k == NV // 2: col = '#d9d2c2'
        o = K.from_pydata(v, f, col, 'vous'); objs.append(o)
    # the jambs: dressed blocks up the opening's sides (quoined)
    for s in (-1, 1):
        for k in range(4):
            z = k * WALL / 4 + WALL / 8; big = k % 2
            objs.append(K.box((-.08, s * (R + (.55 if big else .4)), z), (.2, 1.1 if big else .8, WALL / 4 - .02), '#c9c2b2', 'jamb'))
        # the impost blocks at the springing
        objs.append(K.box((-.12, s * (R + .5), WALL + .05), (.3, 1.2, .3), '#cfc8b8', 'impost'))
    # the date stone over the keystone: a raised panel, "1887" in dark iron numerals (segments)
    pz = WALL + R + 2.2
    objs.append(K.box((-.2, 0, pz), (.2, 2.6, .9), '#d9d2c2', 'panel'))
    segs = {'a': ((-.5, 1), (.5, 1)), 'b': ((.5, 1), (.5, 0)), 'c': ((.5, 0), (.5, -1)), 'd': ((-.5, -1), (.5, -1)),
            'e': ((-.5, 0), (-.5, -1)), 'f': ((-.5, 1), (-.5, 0)), 'g': ((-.5, 0), (.5, 0))}
    for i, dch in enumerate('1887'):
        cy = (1.5 - i) * .55   # (the face looks toward −X: +Y is the viewer's left)
        for sname in seg7(dch):
            (ya, za), (yb, zb) = segs[sname]
            objs.append(K.beam((-.32, cy - ya * .17, pz + za * .28), (-.32, cy - yb * .17, pz + zb * .28), .06, .05, '#3a3632', 'num'))
    # pilasters at the face's ends, a string course over the head, the cornice and the parapet
    for s in (-1, 1):
        o = K.box((-.15, s * (HW - .7), TOP / 2), (.4, 1.4, TOP), '#a8a397', 'pilaster'); stone(o, .2, '#a8a397', 30 + s); objs.append(o)
    objs.append(K.box((-.12, 0, WALL + R + 3.1), (.3, 2 * HW, .3), '#b7b1a4', 'string'))
    objs.append(K.box((-.2, 0, TOP + .15), (.6, 2 * HW + .6, .3), '#b7b1a4', 'cornice'))
    o = K.box((.5, 0, TOP + .3 + .45), (.6, 2 * HW + .2, .9), GRANITE, 'parapet'); stone(o, .3, GRANITE, 40); objs.append(o)
    objs.append(K.box((.5, 0, TOP + 1.25), (.75, 2 * HW + .4, .12), '#b7b1a4', 'coping'))
    # the wing walls: from the face's ends, splayed out and back toward the cutting (−X), stepping down
    for s in (-1, 1):
        steps = 5
        for k in range(steps):
            f0, f1 = k / steps, (k + 1) / steps
            x0, x1 = -f0 * 13, -f1 * 13
            y0, y1 = s * (HW + f0 * 5), s * (HW + f1 * 5)
            h = TOP - (TOP - 2.2) * f1
            o = K.beam((x0, y0, h / 2 - .5), (x1, y1, h / 2 - .5), .9, h + 1, GRANITE2, 'wing'); stone(o, .3, GRANITE2, 50 + k + 10 * s); objs.append(o)
            objs.append(K.beam((x0, y0, h + .05), (x1, y1, h + .05), 1.1, .18, '#b7b1a4', 'wcap'))
    # a pair of iron lanterns on brackets either side of the opening (the night glows are set by valley.js)
    for s in (-1, 1):
        objs.append(K.beam((-.1, s * (R + 1.3), WALL + 2.2), (-.7, s * (R + 1.3), WALL + 2.2), .08, .08, IRON, 'bracket'))
        objs.append(K.box((-.75, s * (R + 1.3), WALL + 1.95), (.3, .3, .45), '#3b3a36', 'lantern'))
        objs.append(K.box((-.75, s * (R + 1.3), WALL + 1.97), (.22, .32, .3), '#f2d9a0', 'lamp'))
    return objs


# ------------------------------------------------------------------ the orchards' apple trees
def apple(seed):
    """A half-standard apple tree: a short leaning trunk, a spreading crown of three lumps, fruit in it."""
    rnd = random.Random(seed)
    objs = []
    lean = (rnd.uniform(-.25, .25), rnd.uniform(-.25, .25))
    o = K.cylinder((0, 0, 0), .14, 1.3, '#5a4636', seg=6, r_top=.11, name='trunk')
    for v in o.data.vertices: v.co.x += lean[0] * v.co.z / 1.3; v.co.y += lean[1] * v.co.z / 1.3
    objs.append(o)
    for k in range(2):
        a = rnd.uniform(0, 6.28)
        objs.append(K.beam((lean[0], lean[1], 1.25), (lean[0] + math.cos(a) * .9, lean[1] + math.sin(a) * .9, 1.9), .1, .1, '#5a4636', 'limb'))
    leaf = ['#4f6b30', '#5a7735', '#476329']
    for k in range(3):
        a = k * 2.1 + rnd.uniform(-.4, .4); r = rnd.uniform(.35, .7)
        c = (lean[0] + math.cos(a) * r, lean[1] + math.sin(a) * r, rnd.uniform(2.1, 2.5))
        s = rnd.uniform(1.0, 1.35)
        o = K.sphere(c, s, leaf[k], sub=1, scale=(1, 1, .72), name='crown')
        for v in o.data.vertices:
            d = rnd.uniform(-.16, .16); v.co.x += v.normal.x * d; v.co.y += v.normal.y * d; v.co.z += v.normal.z * d
        base = K.rgb(leaf[k])
        K.tint_by(o, lambda co, n, b=base: tuple(min(1, c_ * (.78 + .38 * max(0, n.z) + .06 * math.sin(co.x * 7))) for c_ in b))
        objs.append(o)
    # the fruit: small red-gold facets on the crown's skin
    for k in range(9):
        a = rnd.uniform(0, 6.28); z = rnd.uniform(1.7, 2.7)
        r = 1.25 * math.sqrt(max(.1, 1 - ((z - 2.25) / 1.1) ** 2))
        col = '#b8322a' if k % 3 else '#c9a03a'
        objs.append(K.sphere((lean[0] + math.cos(a) * r, lean[1] + math.sin(a) * r, z), .1, col, sub=0, name='fruit'))
    return objs


# ------------------------------------------------------------------ the village: fountain-trough and wayside cross
def fountain():
    """A Basque village fountain-trough: a long granite trough, the water in it, a stele with a rounded head and a
    bronze spout over a small basin; set against a wall (its back to +Y)."""
    objs = []
    o = K.box((0, 0, .45), (3.6, 1.3, .9), GRANITE, 'trough'); stone(o, .35, GRANITE, 61); objs.append(o)
    objs.append(K.box((0, 0, .86), (3.2, .9, .06), WATER, 'water'))
    objs.append(K.box((0, 0, .92), (3.7, 1.4, .06), '#aaa598', 'lip'))   # (the lip: drawn as a frame by the water over it)
    objs.append(K.box((0, 0, .94), (3.2, .9, .02), '#1d2b36', 'water2'))
    o = K.box((0, .55, 1.4), (1.5, .4, 2.8), GRANITE2, 'stele'); stone(o, .35, GRANITE2, 62); objs.append(o)
    objs.append(K.cylinder((0, .55 - .2, 2.8), .75, .4, GRANITE2, seg=12, name='head'))
    objs.append(K.beam((0, .35, 1.6), (0, -.15, 1.55), .07, .07, '#8a6a3a', 'spout'))
    objs.append(K.box((0, .05, 1.0), (.6, .5, .25), '#aaa598', 'basin'))
    objs.append(K.box((0, .3, 2.2), (.9, .05, .5), '#d6cfbf', 'plaque'))
    return objs


def cross():
    """A wayside cross (a calvary): three granite steps, a tapered shaft, the cross with a little roof of slate."""
    objs = []
    for k, w in enumerate((2.6, 2.0, 1.4)):
        o = K.box((0, 0, k * .35 + .175), (w, w, .35), GRANITE, 'step'); stone(o, .3, GRANITE, 70 + k); objs.append(o)
    objs.append(K.box((0, 0, 1.05 + .4), (.7, .7, .8), GRANITE2, 'socle'))
    objs.append(K.cylinder((0, 0, 1.85), .2, 2.6, '#a9a497', seg=8, r_top=.15, name='shaft'))
    objs.append(K.box((0, 0, 4.45 + .4), (.22, .22, 1.3), '#a9a497', 'up'))
    objs.append(K.box((0, 0, 4.95), (1.1, .2, .2), '#a9a497', 'arm'))
    objs.append(K.box((0, 0, 4.95), (.15, .26, .3), '#3a3632', 'corpus'))
    return objs


# ------------------------------------------------------------------ the barge, the lift bridge, the jetty, the boathouse
def barge():
    """A Freycinet péniche, 30 × 5 m (cut down to 24 m for the pounds): a black hull with a red boot-top, green hatch
    covers over the hold, the wheelhouse and the cabin aft (cream, windows, a stovepipe), flowerpots, a tiller rail.
    Its waterline at z = 0, its bow +X."""
    objs = []
    Lh, B = 24.0, 4.6
    # the hull: a box with a raked, rounded bow and a squarer stern
    v, f = [], []
    sec = [(-Lh / 2, .9), (-Lh / 2 + 1.0, 1.0), (Lh / 2 - 3.0, 1.0), (Lh / 2 - 1.4, .82), (Lh / 2 - .4, .42), (Lh / 2, .1)]
    for x, w in sec:
        for y, z in ((-w * B / 2, -1.2), (-w * B / 2, 1.0), (w * B / 2, 1.0), (w * B / 2, -1.2)):
            v.append((x, y, z))
    n = len(sec)
    for i in range(n - 1):
        a, b = i * 4, (i + 1) * 4
        for k in range(4):
            f.append((a + k, b + k, b + (k + 1) % 4, a + (k + 1) % 4))
    f.append((3, 2, 1, 0)); f.append(((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3))
    hull = K.from_pydata(v, f, '#1c1d20', 'hull')
    K.tint_by(hull, lambda co, nn: K.rgb('#8e2a22') if -0.15 < co.z < .35 else K.rgb('#1c1d20') if co.z < .9 else K.rgb('#d9d2c2'))
    objs.append(hull)
    objs.append(K.box((-1, 0, 1.02), (Lh - 6, B - .3, .04), '#5d5346', 'deck'))
    # the hold's hatch covers: a row of shallow pitched panels
    for k in range(6):
        x = -4 + k * 2.4
        objs.append(K.box((x, 0, 1.35), (2.3, B - 1.2, .6), '#3f6b4a', 'hatch'))
        objs.append(K.box((x, 0, 1.7), (2.3, B - 2.2, .1), '#4b7a56', 'hatch2'))
    # the aft cabin and wheelhouse
    objs.append(K.box((-Lh / 2 + 3.2, 0, 1.0 + .9), (4.4, B - .6, 1.8), '#e3dccb', 'cabin'))
    objs.append(K.box((-Lh / 2 + 3.2, 0, 2.84), (4.6, B - .4, .1), '#3e4a54', 'croof'))
    objs.append(K.box((-Lh / 2 + 4.2, 0, 2.9 + .8), (2.0, 2.4, 1.6), '#e3dccb', 'wheel'))
    objs.append(K.box((-Lh / 2 + 4.2, 0, 4.55), (2.3, 2.7, .1), '#3e4a54', 'wroof'))
    for s in (-1, 1):
        for x in (-Lh / 2 + 1.9, -Lh / 2 + 3.4, -Lh / 2 + 4.6):
            objs.append(K.box((x, s * (B / 2 - .3), 2.0), (.8, .05, .6), '#24303a', 'win'))
        objs.append(K.box((-Lh / 2 + 4.2, s * 1.21, 3.9), (1.5, .05, .7), '#24303a', 'wwin'))
    objs.append(K.cylinder((-Lh / 2 + 2.0, 1.2, 2.9), .08, 1.0, IRON, seg=6, name='pipe'))
    for x in (-Lh / 2 + 1.6, -Lh / 2 + 2.6, -Lh / 2 + 3.8):
        objs.append(K.box((x, 0, 3.0), (.5, .4, .3), '#8a4a32', 'pot')); objs.append(K.sphere((x, 0, 3.25), .28, '#c3443a', sub=0, name='flower'))
    objs.append(K.beam((-Lh / 2 + .2, 0, 1.6), (-Lh / 2 - 1.2, 0, 1.5), .12, .12, OAK, 'tiller'))
    # a mast for the bow lantern, a rope coil, a bicycle-red name board
    objs.append(K.cylinder((Lh / 2 - 2, 0, 1.0), .07, 2.8, IRON, seg=6, name='mast'))
    objs.append(K.box((Lh / 2 - 2.6, B / 2 - .05, .7), (1.8, .06, .4), '#b03a2e', 'name'))
    return objs


def liftbridge():
    """A Dutch-style lift bridge over the canal basin (pont-levis): a 15 m timber deck along X on stone abutments at
    either end, two timber portals on the near bank (+X end) carrying the balance beams that lift the leaf, chains,
    painted white over a red lower half."""
    objs = []
    L, W = 15.0, 3.2
    WHITE = '#ece6d8'
    for s in (-1, 1):
        o = K.box((s * (L / 2 + 1), 0, -.6), (3, W + 1.4, 2.4), GRANITE, 'abut'); stone(o, .3, GRANITE, 80 + s); objs.append(o)
    objs.append(K.box((0, 0, .55), (L, W, .2), '#7a6248', 'deck'))
    for k in range(6):
        objs.append(K.box((-L / 2 + 1.2 + k * 2.5, 0, .3), (.3, W, .3), OAK, 'joist'))
    for s in (-1, 1):
        objs.append(K.box((0, s * W / 2, 1.5), (L, .1, .1), WHITE, 'rail'))
        objs.append(K.box((0, s * W / 2, 1.0), (L, .06, .06), WHITE, 'rail2'))
        for k in range(9):
            objs.append(K.box((-L / 2 + .3 + k * (L - .6) / 8, s * W / 2, 1.05), (.1, .1, .9), WHITE, 'baluster'))
    # the portals: two posts each side of the deck at the +X end, a cross head at 7 m; the balance beams pivot on it
    px = L / 2 - .4
    for s in (-1, 1):
        objs.append(K.box((px, s * (W / 2 + .35), 3.7), (.45, .45, 7.4), WHITE, 'post'))
        objs.append(K.box((px, s * (W / 2 + .35), .9), (.48, .48, 1.8), '#9c2f26', 'postfoot'))
        objs.append(K.beam((px, s * (W / 2 + .35), 6.6), (px + 3.2, s * (W / 2 + .35), 1.2), .25, .25, WHITE, 'strut'))
    objs.append(K.box((px, 0, 7.35), (.5, W + 1.4, .4), WHITE, 'head'))
    # the balance beams: from over the leaf's far end (−X) up over the head to the counterweight behind (+X)
    for s in (-1, 1):
        y = s * (W / 2 + .1)
        objs.append(K.beam((-L / 2 + 1, y, 6.0), (px + 5, y, 8.3), .3, .35, WHITE, 'balance'))
        objs.append(K.beam((-L / 2 + 1, y, 6.0), (-L / 2 + 1, y, .7), .05, .05, IRON, 'chain'))
    objs.append(K.box((px + 4.6, 0, 8.0), (1.2, W + .4, .9), '#9c2f26', 'weight'))
    objs.append(K.beam((px + 4.0, -W / 2 - .1, 7.9), (px + 4.0, W / 2 + .1, 7.9), .25, .25, WHITE, 'tie'))
    objs.append(K.beam((-L / 2 + 1, -W / 2 - .1, 6.0), (-L / 2 + 1, W / 2 + .1, 6.0), .25, .25, WHITE, 'tie2'))
    return objs


def jetty():
    """A timber jetty, 28 m out along +X from the shore (x = 0) and a T at its end: a plank deck at z = 0, posts down
    to z = −3.5 (the lake's shallows), bollards, a ladder; two rowing boats tied at the T."""
    objs = []
    L, W = 28.0, 2.4
    objs.append(K.box((L / 2, 0, -.08), (L, W, .16), '#8a7558', 'deck'))
    objs.append(K.box((L + 2, 0, -.08), (4, 9, .16), '#8a7558', 'tdeck'))
    for k in range(int(L / 1.2)):
        objs.append(K.box((.6 + k * 1.2, 0, .005), (.03, W - .1, .01), '#6e5c44', 'gap'))
    for k in range(8):
        x = 1.5 + k * (L - 1.5) / 7
        for s in (-1, 1): objs.append(K.cylinder((x, s * (W / 2 - .1), -3.6), .12, 3.75, '#4d4135', seg=6, name='post'))
    for x in (L + .4, L + 3.6):
        for y in (-4.2, 0, 4.2): objs.append(K.cylinder((x, y, -3.6), .14, 3.75, '#4d4135', seg=6, name='post'))
    for x, y in ((L + 3.6, -4.2), (L + 3.6, 4.2), (L + .4, 4.2)):
        objs.append(K.cylinder((x, y, 0), .14, .5, '#3d3530', seg=6, name='bollard'))
    for s in (-1, 1):
        objs.append(K.box((L - 2 + s * .3, W / 2 + .05, -.7), (.06, .06, 1.6), '#9aa0a6', 'ladder'))
    for k in range(4):
        objs.append(K.box((L - 2, W / 2 + .05, -1.3 + k * .4), (.6, .05, .05), '#9aa0a6', 'rung'))
    # rowing boats (a hull of two tapered boxes)
    for y, col in ((-5.6, '#2f5b7a'), (5.6, '#c9bfa6')):
        objs.append(K.beam((L + .2, y, .05), (L + 4.8, y, .05), 1.3, .6, col, 'boat'))
        objs.append(K.beam((L + .6, y, .32), (L + 4.4, y, .32), 1.0, .06, '#6e5c44', 'thwart'))
    return objs


def boathouse():
    """The lake's boathouse: a granite ground storey standing in the water (its open slip toward −Y, the lake), a
    timber upper storey and gallery, a slate roof with its ridge along Y. Floor at z = 0 (the lake's level + 0.6)."""
    objs = []
    W, D = 8.0, 11.0
    for s in (-1, 1):
        o = K.box((s * (W / 2 - .5), 0, -1.0), (1.0, D, 4.0), GRANITE, 'pier'); stone(o, .35, GRANITE, 90 + s); objs.append(o)
    o = K.box((0, D / 2 - .5, -1.0), (W, 1.0, 4.0), GRANITE, 'back'); stone(o, .35, GRANITE, 93); objs.append(o)
    objs.append(K.box((0, 0, 1.15), (W, D, .3), OAK, 'floor'))
    objs.append(K.box((0, 0, 1.3 + 1.5), (W - .4, D - .4, 3.0), '#8b5a3a', 'upper'))
    for x in [i * .5 - (W - .5) / 2 for i in range(16)]:
        objs.append(K.box((x, -D / 2 + .19, 2.8), (.08, .05, 3.0), '#6d4430', 'board'))
    objs.append(K.box((0, -D / 2 + .16, 2.9), (2.4, .08, 1.6), '#20262b', 'gwin'))
    objs.append(K.box((0, -D / 2 - .9, 1.3), (W, 1.8, .14), OAK2, 'gallery'))
    for x in [i * .4 - (W - .4) / 2 for i in range(21)]:
        objs.append(K.box((x, -D / 2 - 1.75, 1.85), (.06, .06, .9), OXBLOOD, 'bal'))
    objs.append(K.box((0, -D / 2 - 1.75, 2.32), (W, .1, .08), OXBLOOD, 'hand'))
    # the slip's dark opening under the floor, toward the lake
    objs.append(K.box((0, -D / 2 + .1, -.4), (W - 2.2, .1, 1.6), '#0f1418', 'slip'))
    # roof: ridge along Y, 35°
    over, rise = .6, (W / 2 + .6) * math.tan(math.radians(35))
    E = 4.3
    v = [(-W / 2 - over, -D / 2 - over - 1.6, E), (-W / 2 - over, D / 2 + over, E), (0, D / 2 + over, E + rise), (0, -D / 2 - over - 1.6, E + rise),
         (W / 2 + over, D / 2 + over, E), (W / 2 + over, -D / 2 - over - 1.6, E)]
    roof = K.from_pydata(v, [(0, 3, 2, 1), (3, 5, 4, 2)], SLATE, 'roof'); objs.append(roof)
    objs.append(K.from_pydata([(p[0], p[1], p[2] - .16) for p in v], [(1, 2, 3, 0), (2, 4, 5, 3)], OAK, 'under'))
    for s in (-1, 1):
        objs.append(K.from_pydata([(-W / 2 + .2, s * (D / 2 - .2), E), (W / 2 - .2, s * (D / 2 - .2), E), (0, s * (D / 2 - .2), E + (W / 2 - .2) * math.tan(math.radians(35)))],
                                  [(0, 1, 2) if s < 0 else (2, 1, 0)], '#8b5a3a', 'gable'))
    # the gallery's posts up to the roof
    for x in (-W / 2 + .2, W / 2 - .2):
        objs.append(K.box((x, -D / 2 - 1.75, 2.8), (.2, .2, 3.0), OAK, 'gpost'))
    return objs


ASSETS = {
    'lv_gate_lo': gates(5.4),
    'lv_gate_hi': gates(2.8),
    'lv_lockhouse': lockhouse(),
    'lv_tunnelportal': portal(),   # (not lv_portal: that's high.py's bridge tower — kit names are one namespace)
    'lv_apple_a': apple(11),
    'lv_apple_b': apple(23),
    'lv_apple_c': apple(37),
    'lv_fountain': fountain(),
    'lv_cross': cross(),
    'lv_barge': barge(),
    'lv_liftbridge': liftbridge(),
    'lv_jetty': jetty(),
    'lv_boathouse': boathouse(),
}

if __name__ == '__main__':
    K.export('models/longvalley/valley.json', ASSETS, lods=(1.0, .45, .15), granite_as={k: 'ashlar' for k in ASSETS},
             note='Long Valley — the valley area (tools/blender/longvalley/valley.py): locks, lock keeper\'s cottage, tunnel portal, apple trees, fountain, cross, barge, lift bridge, jetty, boathouse')
