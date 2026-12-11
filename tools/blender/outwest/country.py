"""Out West — the range-country kit (11 Dec 2026, the map review /tmp map review "outwest": 10 of 11 rides 65–100 %
empty, Johnson Canyon's 11.8 km gap): the set pieces of the Kanab / Arizona Strip range country, placed along the long
empty roads by tools/outwest/country.py and built by js/world/toolbox/landmarks/outwest-country.js (ow_country).

  ow_windmill        an Aermotor-style water-pumping windmill: a steel lattice tower, its vane, the pump rod, a stock
                     tank at its foot (the wheel is ow_windmill_wheel, centred on its hub: it turns)
  ow_stocktank       a galvanized stock tank, water in it, a float box and a trough apron of trodden mud
  ow_corral          a pole corral with a pipe gate and a loading chute
  ow_cattleguard     a cattle guard across the road: the steel rails over the pit, concrete ends, wing fences
  ow_ranchgate       a ranch entrance: two log posts, a log crossbeam, the ranch's board hung under it (its name printed)
  ow_wreck           an abandoned 1950s pickup, rusted, on its rims
  ow_trailer         an abandoned canned-ham travel trailer, sun-faded two-tone
  ow_kiosk           a BLM trailhead kiosk: two boards under a brown steel roof, the brown carsonite post
  ow_lineshack       a line shack: board and batten, a tin shed roof, a stovepipe, a porch
  ow_hogan           a Navajo-style hogan: an eight-sided log house, its cribbed roof under earth, the door to the east
  ow_headframe       a small wooden mine headframe, its ore bin and a tailings heap
  ow_petroglyph      a varnished sandstone boulder with pecked figures (bighorn sheep, spirals, a figure)
  ow_mailboxes       a rural mailbox cluster on a rail
  ow_bales           a stack of round hay bales (Kanab's irrigated flats)
  ow_fence           24 m of barbed-wire fence: steel T-posts, wooden end posts, three wires
  ow_milepost        a green US milepost (its number printed by the builder)
  ow_rangesign       a yellow diamond warning sign on its post (OPEN RANGE: printed by the builder)
  ow_townsign        a town's welcome sign: a plank board between sandstone pillars (its words printed by the builder)

    python3.11 tools/blender/outwest/country.py     (bpy 5; kitlib.py: how to run a kit script)

Conventions (tools/blender/longvalley/kitlib.py): Blender Z up, metres; each asset on z = 0, centred in X/Y, its long
axis +X and its front (the side to the road) toward −Y. Three LODs (export_kit: the small parts go first).
"""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'longvalley'))
import kitlib as K
import importlib.util
_spec = importlib.util.spec_from_file_location('lv_country_kit', os.path.join(HERE, '..', 'longvalley', 'country.py'))
LC = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(LC)   # (Long Valley's kit helpers: tube, obox, gbox, blob, prism, hexa, solid, export_kit)
from mathutils import Vector, Matrix, noise

tube, obox, gbox, blob, prism, hexa, solid, smooth = LC.tube, LC.obox, LC.gbox, LC.blob, LC.prism, LC.hexa, LC.solid, LC.smooth

# ------------------------------------------------------------------ palette (range country: weathered wood, galvanized steel, rust)
STEEL, STEEL2, GALV = '#8d9296', '#6f7478', '#a9aeae'
RUST, RUST2, RUST3 = '#8a4a2a', '#6b3a22', '#a8653a'
WOOD, WOOD2, WOOD3 = '#8b7a66', '#6e604f', '#a39079'      # sun-greyed boards and poles
LOG, LOG2 = '#7a6248', '#5f4b37'
TIN, TIN2 = '#9a9a94', '#7d7a72'
BLMBROWN, CREAM = '#5a4232', '#e8dfc8'
WATER, DARK, GLASS = '#3d5560', '#1b1714', '#22282c'
SAND, SAND2, RED, RED2 = '#c9a77f', '#b08a63', '#a3563a', '#8c4630'
EARTH, EARTH2 = '#9a5f40', '#83503a'
HAY, HAY2 = '#c9ac6a', '#b0924f'
GREEN, YELLOW, BLACK, WHITE = '#1f6a3d', '#e9b81f', '#1b1b1b', '#efece4'


def C(c):
    return K.rgb(c) if isinstance(c, str) else tuple(c)


def N3(x, y, z):
    return noise.noise(Vector((x, y, z)))


def mottle(o, base, alt=None, scale=.9, amt=.35, var=.1, seed=0, streaks=0.):
    """Weathering: base blotched toward alt (rust on steel, grey on wood), a fine tone, vertical streaks; then the cavity term."""
    b, a = C(base), C(alt or base); s = seed * 3.3
    def fn(co, n):
        t = max(0., min(1., N3(co.x * scale + s, co.y * scale, co.z * scale) * .9 + .45))
        c = [b[i] + (a[i] - b[i]) * t for i in range(3)]
        v = N3(co.x * 3.1, co.y * 3.1 + s, co.z * 3.1) * var
        if streaks: v -= streaks * max(0., N3(co.x * 6 + s, co.y * 6, co.z * .25))
        return tuple(max(0., min(1., c[i] * (1 + v))) for i in range(3))
    K.tint_by(o, fn); K.dirt(o, amt)
    return o


def cyl_x(c, r, L, tint, seg=12, name='cx'):
    """A cylinder along X centred at c."""
    return tube((c[0] - L / 2, c[1], c[2]), (c[0] + L / 2, c[1], c[2]), r, r, tint, seg=seg, name=name)


def cyl_y(c, r, L, tint, seg=12, name='cy'):
    return tube((c[0], c[1] - L / 2, c[2]), (c[0], c[1] + L / 2, c[2]), r, r, tint, seg=seg, name=name)


def wire(a, b, tint=STEEL2, w=.014):
    o = K.beam(a, b, w, w, tint, name='wire'); o['nodec'] = True
    return o


def tpost(x, y, h=1.35, tint='#3f5a3a'):
    """A steel T-post (green, its white tip)."""
    o = K.box((x, y, h / 2 - .25), (.05, .04, h + .5), tint, name='tpost')
    return [o, K.box((x, y, h - .04), (.052, .042, .08), WHITE, name='tip')]


def wood_post(x, y, h=1.6, r=.09, tint=WOOD2, seg=7):
    o = K.cylinder((x, y, -.3), r, h + .3, tint, seg=seg, name='post')
    return mottle(o, tint, WOOD3, scale=2.5, amt=.2, var=.12, seed=int(abs(x * 7 + y * 3)))


def fence_line(x0, x1, y, wires=(.45, .8, 1.15), step=4., ends=True):
    objs = []
    n = max(1, round((x1 - x0) / step))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        objs += [wood_post(x, y, 1.45, .08)] if ends and k in (0, n) else tpost(x, y)
    for z in wires: objs.append(wire((x0, y, z), (x1, y, z)))
    return objs


# ================================================================== the windmill
HUB = (0., -.95, 10.4)   # (the wheel's hub on the tower: outwest-country.js turns ow_windmill_wheel there)


def windmill():
    objs = []
    top, base, H = .32, 1.5, 10.
    legs = [(sx, sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for sx, sy in legs:
        objs.append(tube((sx * base, sy * base, -.2), (sx * top, sy * top, H), .055, .045, STEEL, seg=6, name='leg'))
        objs.append(K.box((sx * base, sy * base, .1), (.5, .5, .25), '#b9b2a6', name='footing'))
    lerp = lambda z: base + (top - base) * z / H
    levels = [0.6, 3.0, 5.4, 7.6, 9.4]
    for i, z in enumerate(levels):
        r = lerp(z)
        for k in range(4):
            a, b = legs[k], legs[(k + 1) % 4]
            objs.append(K.beam((a[0] * r, a[1] * r, z), (b[0] * r, b[1] * r, z), .05, .05, STEEL2, name='girt'))
            if i + 1 < len(levels):   # the X braces (thin rods)
                z2 = levels[i + 1]; r2 = lerp(z2)
                objs.append(K.beam((a[0] * r, a[1] * r, z), (b[0] * r2, b[1] * r2, z2), .022, .022, STEEL2, name='brace'))
                objs.append(K.beam((b[0] * r, b[1] * r, z), (a[0] * r2, a[1] * r2, z2), .022, .022, STEEL2, name='brace'))
    # the platform, the head (gear box, the mast), the vane
    objs.append(K.box((0, 0, 9.55), (1.2, 1.2, .06), WOOD2, name='platform'))
    objs.append(K.cylinder((0, 0, H), .14, .7, STEEL2, seg=8, name='mast'))
    head = K.box((0, -.35, 10.4), (.42, .9, .42), STEEL, name='head'); objs.append(head)
    objs.append(tube((0, -.95, 10.4), (0, -.75, 10.4), .16, .16, STEEL2, seg=10, name='hubcap'))
    objs.append(K.beam((0, 0, 10.45), (0, 2.7, 10.55), .06, .06, STEEL2, name='tailbone'))
    vane = solid([(0, 1.6, 10.1), (0, 3.3, 9.9), (0, 3.3, 11.1), (0, 1.6, 10.8), (.02, 1.6, 10.1), (.02, 3.3, 9.9), (.02, 3.3, 11.1), (.02, 1.6, 10.8)],
                 [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], '#d9d6cc', name='vane')
    objs.append(mottle(vane, '#d9d6cc', RUST3, scale=1.2, amt=.1, seed=3))
    objs.append(tube((0, 0, .3), (0, 0, 10.1), .02, .02, STEEL2, seg=4, name='rod'))
    objs.append(K.box((0, 0, .45), (.3, .3, .9), STEEL2, name='pumpjack'))
    objs.append(K.beam((0, 0, .5), (2.4, .4, .5), .06, .06, '#4a4a48', name='pipe'))
    for o in objs:
        if o.get('tint') and o.name.startswith(('leg', 'girt', 'brace', 'mast', 'head')): mottle(o, STEEL, RUST, scale=1.6, amt=.15, var=.08, seed=7)
    objs += stock_tank(cx=3.6, cy=.5, r=1.9)
    return objs


def wheel():
    """The windmill's wheel, centred on its hub, its blades in Blender's XZ plane (it turns about Y: the scene's Z)."""
    objs = [tube((0, -.1, 0), (0, .12, 0), .2, .2, STEEL2, seg=12, name='hub')]
    R0, R1, n = .38, 1.85, 18
    for k in range(n):
        a = 2 * math.pi * k / n
        r = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a)))
        p = math.radians(28); w = (t * math.cos(p) + Vector((0, 1, 0)) * math.sin(p)).normalized()
        nn = r.cross(w).normalized()
        c = r * ((R0 + R1) / 2)
        b = obox(tuple(c), (tuple(r), tuple(w), tuple(nn)), (R1 - R0, .3, .012), '#c8c6bf', name='blade')
        objs.append(mottle(b, '#c8c6bf', RUST3, scale=2.2, amt=.05, var=.06, seed=k))
    for rr in (.95, 1.75):   # the two rims
        seg = 24
        for k in range(seg):
            a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
            objs.append(K.beam((rr * math.cos(a0), 0, rr * math.sin(a0)), (rr * math.cos(a1), 0, rr * math.sin(a1)), .03, .03, STEEL2, name='rim'))
    for k in range(6):
        a = 2 * math.pi * k / 6
        objs.append(K.beam((0, 0, 0), (1.75 * math.cos(a), 0, 1.75 * math.sin(a)), .025, .025, STEEL2, name='spoke'))
    return objs


def stock_tank(cx=0., cy=0., r=2.4, h=.72):
    objs = []
    t = K.cylinder((cx, cy, 0), r, h, GALV, seg=28, name='tank', caps=False)
    objs.append(mottle(t, GALV, '#8f918a', scale=1.4, amt=.1, var=.08, seed=11, streaks=.15))
    # (the corrugations: thin rings)
    for z in (.18, .36, .54):
        objs.append(K.cylinder((cx, cy, z), r + .015, .03, '#9ea19c', seg=28, name='ring', caps=False))
    objs.append(K.cylinder((cx, cy, h - .02), r + .02, .04, '#7d807b', seg=28, name='lip', caps=False))
    w = K.cylinder((cx, cy, 0), r - .02, h - .14, WATER, seg=28, name='water'); w['keep'] = True; objs.append(w)
    objs.append(K.box((cx + r * .55, cy - r * .3, h - .05), (.5, .35, .25), STEEL2, name='float'))
    mud = blob((cx, cy, -.25), r + 1.4, '#7e6248', scale=(1, 1, .14), sub=2, rough=.12, seed=5); objs.append(mottle(mud, '#7e6248', '#93765a', scale=.8, amt=.05, seed=5))
    return objs


def stocktank():
    return stock_tank() + fence_line(-4.5, 4.5, 3.4, step=3)


# ================================================================== the corral
def corral():
    objs = []
    L, W = 16., 11.
    pts = []
    for (x0, y0, x1, y1) in ((-L / 2, -W / 2, L / 2, -W / 2), (L / 2, -W / 2, L / 2, W / 2), (L / 2, W / 2, -L / 2, W / 2), (-L / 2, W / 2, -L / 2, -W / 2)):
        n = round(math.hypot(x1 - x0, y1 - y0) / 2.6)
        for k in range(n): pts.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n))
    gate = lambda p: abs(p[1] + W / 2) < .1 and -1.6 < p[0] < 1.6
    for p in pts: objs.append(wood_post(p[0], p[1], 1.9, .1))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        if gate(a) and gate(b): continue
        if (gate(a) or gate(b)) and abs(a[1] + W / 2) < .1 and abs(b[1] + W / 2) < .1 and (a[0] < 0 < b[0] or b[0] < 0 < a[0]): continue
        for z in (.55, 1.05, 1.55):
            o = K.beam((a[0], a[1], z), (b[0], b[1], z), .07, .14, WOOD, name='rail')
            objs.append(mottle(o, WOOD, WOOD3, scale=1.7, amt=.15, var=.1, seed=i))
    # the pipe gate (half open)
    g0 = (-1.3, -W / 2)
    for z in (.4, .8, 1.2, 1.55):
        objs.append(tube((g0[0], g0[1], z), (g0[0] + 2.4 * math.cos(-.6), g0[1] + 2.4 * math.sin(-.6), z), .03, .03, '#8b7f6d', seg=5, name='gatepipe'))
    # the loading chute off the +X side: a ramp boxed in boards rising to the truck's bed height
    x0 = L / 2
    ramp = hexa([(x0, -.6, 0), (x0 + 4.5, -.6, 0), (x0 + 4.5, .6, 0), (x0, .6, 0), (x0, -.6, .1), (x0 + 4.5, -.6, 1.2), (x0 + 4.5, .6, 1.2), (x0, .6, .1)], WOOD2, name='ramp')
    objs.append(mottle(ramp, WOOD2, WOOD, amt=.2, seed=3))
    for s in (-1, 1):
        for k in range(4):
            x = x0 + .4 + k * 1.35
            objs.append(wood_post(x, s * .75, 2.2, .07))
        for z in (.7, 1.3, 1.9):
            objs.append(K.beam((x0 + .2, s * .75, z * .6 + .2), (x0 + 4.6, s * .75, z), .05, .22, WOOD, name='side'))
    # a water trough and a salt block, hoof-trodden ground
    objs.append(K.box((-L / 2 + 2.5, W / 2 - 1.2, .3), (2.4, .6, .6), GALV, name='trough'))
    objs.append(K.box((3, 2, .12), (.3, .3, .24), '#e3ddd2', name='salt'))
    pad = blob((0, 0, -.35), 1, '#8c6a4c', scale=(L / 2 + 1, W / 2 + 1, .4), sub=3, rough=.08, seed=2)
    objs.append(mottle(pad, '#8c6a4c', '#a07c5a', scale=.4, amt=.05, seed=2))
    return objs


# ================================================================== the cattle guard (across the road: +X along the road)
def cattleguard():
    objs = []
    half = 4.2
    pit = K.box((0, 0, .01), (2.5, half * 2, .02), DARK, name='pit'); pit['keep'] = True; objs.append(pit)
    for k in range(12):
        x = -1.15 + k * .21
        o = K.box((x, 0, .055), (.08, half * 2 + .1, .07), '#57514a', name='rail')
        objs.append(mottle(o, '#57514a', RUST, scale=3, amt=.05, var=.1, seed=k))
    for s in (-1, 1):
        objs.append(K.box((-1.35, 0, .04), (.25, half * 2 + .4, .1), '#a9a399', name='sill'))
        objs.append(K.box((1.35, 0, .04), (.25, half * 2 + .4, .1), '#a9a399', name='sill'))
        y = s * (half + .4)
        objs.append(K.box((0, y, .35), (2.9, .35, .7), '#b2ab9f', name='wing'))
        # the wing fences off each side
        for k, x in enumerate((-1.4, 1.4)):
            objs.append(wood_post(x, y, 1.6, .11))
        objs += [o for o in fence_line(-1.4, -1.4, y, step=1) if False]
        y2 = s * (half + 9)
        objs.append(wood_post(0, y2, 1.5, .09))
        for z in (.45, .85, 1.25): objs.append(wire((0, y, z), (0, y2, z)))
    return objs


# ================================================================== the ranch gate (its board printed: outwest-country.js FACES)
def ranchgate():
    objs = []
    for s in (-1, 1):
        p = K.cylinder((s * 3.3, 0, -.4), .2, 6.0, LOG, seg=10, name='gpost'); objs.append(mottle(p, LOG, LOG2, scale=1.5, amt=.2, seed=s + 3, streaks=.2))
        objs.append(K.cylinder((s * 3.3, 0, 5.55), .21, .06, LOG2, seg=10, name='cap'))
        # the fence off each side
        for k in range(1, 4):
            objs.append(wood_post(s * (3.3 + k * 2.6), 0, 1.5, .09))
        for z in (.5, .9, 1.3): objs.append(wire((s * 3.3, 0, z), (s * 11.1, 0, z)))
    beam = tube((-4.1, 0, 5.15), (4.1, 0, 5.15), .17, .16, LOG, seg=10, name='beam'); objs.append(mottle(beam, LOG, LOG2, scale=1.4, amt=.2, seed=9))
    for s in (-1, 1): objs.append(K.beam((s * 3.05, 0, 4.0), (s * 1.9, 0, 5.05), .1, .1, LOG2, name='knee'))
    # the board: 3.2 × 0.75 m, its face toward −Y at y = −0.05 (the builder prints the name on it)
    objs.append(K.box((0, 0, 4.22), (3.3, .08, .82), '#5b4532', name='board'))
    for s in (-1, 1): objs.append(K.box((s * 1.3, 0, 4.82), (.03, .03, .4), '#2a2826', name='chain'))
    # a brand cut from plate, standing on the beam
    objs.append(K.box((0, 0, 5.62), (.7, .03, .55), '#2b2927', name='brand'))
    # the cattle guard under it (a short one, the track's width)
    for k in range(9):
        objs.append(K.box((-2.2 + k * .55, -.2, .05), (.08, 2.2, .07), '#57514a', name='crail'))
    pit = K.box((0, -.2, .015), (4.8, 2.2, .02), DARK, name='cpit'); objs.append(pit)
    return objs


# ================================================================== the wreck and the trailer
def rusty(o, base=RUST, seed=0, paint=None, amt=.25):
    """A rusted body: base rust blotched with the old paint (paint) where it held, dark streaks down from the edges."""
    b = C(base); p = C(paint or base); r2 = C(RUST2); s = seed * 2.1
    def fn(co, n):
        held = N3(co.x * 1.1 + s, co.y * 1.1, co.z * 1.1) + .15 * (1 if n.z < .3 else -1)
        c = p if paint and held > .05 else b
        v = N3(co.x * 4, co.y * 4 + s, co.z * 4) * .15
        c = [c[i] * (1 + v) for i in range(3)]
        if N3(co.x * 2 + s, co.y * 2, co.z * 6) > .35: c = [c[i] * .7 + r2[i] * .3 for i in range(3)]
        return tuple(max(0., min(1., x)) for x in c)
    K.tint_by(o, fn); K.dirt(o, amt)
    return o


def wreck():
    objs = []
    paint = '#6f8a8c'   # (faded teal)
    # chassis, cab, hood, bed
    objs.append(rusty(gbox((0, 0, .55), (5.0, 1.7, .25), RUST2, res=.5), seed=1))
    cab = hexa([(-.4, -.85, .7), (.9, -.85, .7), (.9, .85, .7), (-.4, .85, .7), (-.3, -.78, 1.75), (.55, -.78, 1.75), (.55, .78, 1.75), (-.3, .78, 1.75)], RUST, name='cab')
    objs.append(rusty(cab, seed=2, paint=paint))
    for s in (-1, 1):
        objs.append(K.box((.35, s * .84, 1.32), (.75, .02, .45), DARK, name='window'))
    objs.append(K.box((.73, 0, 1.36), (.02, 1.4, .5), DARK, name='windshield'))
    hood = hexa([(.9, -.75, .7), (2.35, -.7, .7), (2.35, .7, .7), (.9, .75, .7), (.9, -.7, 1.25), (2.3, -.65, 1.05), (2.3, .65, 1.05), (.9, .7, 1.25)], RUST, name='hood')
    objs.append(rusty(hood, seed=3, paint=paint))
    objs.append(K.box((2.42, 0, .85), (.1, 1.3, .45), '#3a3632', name='grille'))
    for s in (-1, 1):
        f = blob((1.75, s * .86, .74), .55, RUST, scale=(1.1, .22, .45), sub=2, rough=.05, seed=4 + s, flatten=.55)
        objs.append(rusty(f, seed=5 + s, paint=paint))
        f2 = blob((-1.9, s * 1.0, .72), .5, RUST, scale=(1.0, .16, .4), sub=2, rough=.05, seed=6 + s, flatten=.55)
        objs.append(rusty(f2, seed=7 + s))
    bed = []
    for (c, sz) in (((-1.5, -.86, 1.0), (2.0, .06, .55)), ((-1.5, .86, 1.0), (2.0, .06, .55)), ((-2.48, 0, 1.0), (.06, 1.7, .55)), ((-1.5, 0, .75), (2.0, 1.7, .06))):
        bed.append(rusty(K.box(c, sz, RUST2, name='bed'), seed=8))
    objs += bed
    # wheels: on their rims, sunk in the sand, one missing (the axle on a block)
    for (x, s, sunk) in ((1.75, -1, .18), (1.75, 1, .12), (-1.9, -1, .3), (-1.9, 1, None)):
        if sunk is None:
            objs.append(K.box((x, s * .7, .22), (.35, .35, .44), '#8a8378', name='block')); continue
        t = cyl_y((x, s * .82, .42 - sunk), .42, .24, '#2a2725', seg=12, name='tyre'); objs.append(t)
        objs.append(cyl_y((x, s * .95, .42 - sunk), .22, .04, RUST2, seg=10, name='rim'))
    objs.append(K.box((2.5, 0, .62), (.12, 1.75, .14), '#6b6660', name='bumper'))
    sand = blob((0, 0, -.3), 1, SAND, scale=(3.2, 1.6, .38), sub=2, rough=.15, seed=9); objs.append(mottle(sand, SAND, SAND2, amt=.05, seed=9))
    # (tilted a little: settled into the sand toward its missing wheel)
    for o in objs:
        o.data.transform(Matrix.Rotation(-.035, 4, 'X')); o.data.update()
    return objs


def trailer():
    objs = []
    top, bot = '#e9e2cf', '#5f9a96'
    body = gbox((0, 0, 1.45), (4.6, 2.1, 1.7), top, res=.35)
    for v in body.data.vertices:   # (the canned ham: the ends rounded off)
        ex = (abs(v.co.x) - 1.6) / .7
        if ex > 0:
            v.co.z = 1.45 + (v.co.z - 1.45) * (1 - .35 * ex * ex)
            v.co.x = math.copysign(1.6 + .7 * math.sqrt(max(0., 1 - ((v.co.z - 1.45) / .85) ** 2)) * min(1, ex + .2), v.co.x)
    body.data.update()
    def two(co, n):
        c = C(bot) if co.z < 1.3 else C(top)
        v = N3(co.x * 1.3, co.y * 1.3, co.z * 1.3) * .1 - .25 * max(0., N3(co.x * 5, co.y * 5, co.z * .3))
        return tuple(max(0., min(1., x * (1 + v))) for x in c)
    K.tint_by(body, two); K.dirt(body, .2); objs.append(body)
    objs.append(K.box((.2, -1.06, 1.85), (1.2, .02, .55), DARK, name='window'))
    objs.append(K.box((-1.2, -1.06, 1.4), (.6, .02, 1.2), '#c7bfa9', name='door'))
    objs.append(K.box((.2, -1.08, 1.86), (1.3, .02, .07), '#9c9a96', name='awningrail'))
    objs.append(K.beam((2.3, 0, .55), (3.4, 0, .35), .12, .1, RUST2, name='tongue'))
    objs.append(K.box((3.35, 0, .2), (.2, .2, .4), '#7c7369', name='jack'))
    for s in (-1, 1): objs.append(cyl_y((0, s * 1.0, .3), .32, .18, '#2a2725', seg=10, name='tyre'))
    objs.append(K.box((0, 0, .5), (4.0, 1.8, .12), RUST2, name='frame'))
    sand = blob((0, 0, -.3), 1, SAND, scale=(2.8, 1.6, .36), sub=2, rough=.15, seed=19); objs.append(mottle(sand, SAND, SAND2, amt=.05, seed=19))
    return objs


# ================================================================== the BLM kiosk
def kiosk():
    objs = []
    for x in (-2.5, 0, 2.5):
        o = K.box((x, 0, 1.3), (.16, .16, 2.6), BLMBROWN, name='post'); objs.append(mottle(o, BLMBROWN, '#6e5442', amt=.1, seed=int(x * 3)))
    # the boards: a map on the left, notices on the right (vertex-coloured panels)
    for k, x in enumerate((-1.25, 1.25)):
        objs.append(K.box((x, .02, 1.55), (2.3, .07, 1.25), '#6c5544', name='frame'))
        face = gbox((x, -.03, 1.55), (2.1, .02, 1.05), CREAM, res=(.15, .02, .15))
        def fn(co, n, k=k, x=x):
            u, v = (co.x - x + 1.05) / 2.1, (co.z - 1.025) / 1.05
            if k == 0:   # a map: tan land, a blue wash, the roads in red, a green box
                c = C('#d9c9a3')
                if abs(math.sin(u * 7) * .2 + .5 - v) < .04: c = C('#7d9cb3')
                if abs(u - .4 - v * .3) < .02 or abs(v - .3 - u * .2) < .015: c = C('#a8483a')
                if .65 < u < .9 and .65 < v < .9: c = C('#8aa874')
                return c
            for j, (u0, v0, u1, v1, col) in enumerate(((.05, .55, .45, .95, '#f2efe6'), (.55, .6, .95, .95, '#e8d58c'), (.05, .1, .45, .48, '#f2efe6'), (.55, .1, .95, .52, '#c9d6e2'))):
                if u0 < u < u1 and v0 < v < v1: return C(col) if (v * 20) % 1 > .25 or j == 1 else tuple(x * .55 for x in C(col))
            return C('#8f7a62')
        K.tint_by(face, fn); objs.append(face)
    roof = hexa([(-3.0, -.75, 2.45), (3.0, -.75, 2.45), (3.0, .55, 2.75), (-3.0, .55, 2.75), (-3.0, -.75, 2.52), (3.0, -.75, 2.52), (3.0, .55, 2.82), (-3.0, .55, 2.82)], '#4a3a2e', name='roof')
    objs.append(mottle(roof, '#4a3a2e', '#5c4a3a', amt=.1, seed=4))
    # the carsonite post (brown, a white sticker) and a register box
    objs.append(K.box((3.6, -.6, .65), (.09, .03, 1.3), '#6b4a34', name='carsonite'))
    objs.append(K.box((3.6, -.62, 1.1), (.08, .01, .12), WHITE, name='sticker'))
    objs.append(K.box((-3.4, -.3, .55), (.12, .12, 1.1), BLMBROWN, name='regpost'))
    objs.append(K.box((-3.4, -.3, 1.2), (.35, .3, .3), '#c9c5b6', name='register'))
    pad = blob((0, -.3, -.2), 1, '#b7a68a', scale=(4.2, 2.0, .24), sub=2, rough=.06, seed=3); objs.append(mottle(pad, '#b7a68a', '#a69575', amt=.03, seed=3))
    return objs


# ================================================================== the line shack (lived in at night: a lamp in its window)
def lineshack():
    objs = []
    L, W, h0, h1 = 4.4, 3.4, 2.6, 2.1   # (the shed roof falls to the back)
    walls = gbox((0, 0, 1.2), (L, W, 2.4), WOOD, res=(.25, .25, 2.4))
    for v in walls.data.vertices:   # (the shed roof's pitch: front 2.6 m, back 2.1 m)
        if v.co.z > 1.5: v.co.z = h0 + (h1 - h0) * (v.co.y + W / 2) / W
    walls.data.update()
    def boards(co, n):
        u = co.x if abs(n.y) > .5 else co.y
        bat = abs(((u + 20) / .32) % 1 - .5) < .1
        c = C(WOOD3 if bat else WOOD)
        v = N3(u * 2.3, co.z * .4, 3) * .14 + N3(u * 9, co.z * 2, 1) * .05
        return tuple(max(0., min(1., x * (1 + v - .08 * (bat)))) for x in c)
    K.tint_by(walls, boards); K.dirt(walls, .3); objs.append(walls)
    roof = hexa([(-L / 2 - .4, -W / 2 - .5, h0 + .05), (L / 2 + .4, -W / 2 - .5, h0 + .05), (L / 2 + .4, W / 2 + .3, h1 + .02), (-L / 2 - .4, W / 2 + .3, h1 + .02),
                 (-L / 2 - .4, -W / 2 - .5, h0 + .12), (L / 2 + .4, -W / 2 - .5, h0 + .12), (L / 2 + .4, W / 2 + .3, h1 + .09), (-L / 2 - .4, W / 2 + .3, h1 + .09)], TIN, name='roof')
    def corr(co, n):
        c = C(TIN) if math.sin(co.x * 25) > 0 else C(TIN2)
        r = max(0., N3(co.x * .9, co.y * .9, 5) + .1)
        return tuple(c[i] * (1 - r) + C(RUST)[i] * r for i in range(3))
    LC.tint_faces(roof, corr); objs.append(roof)
    objs.append(K.box((-.7, -W / 2 - .02, 1.0), (.85, .04, 2.0), '#5d4c3a', name='door'))
    objs.append(K.box((1.05, -W / 2 - .02, 1.45), (.8, .04, .7), GLASS, name='window'))
    objs.append(K.box((1.05, -W / 2 - .03, 1.45), (.9, .02, .06), WOOD2, name='mullion'))
    # the porch: a deck and two posts under the roof's overhang
    objs.append(K.box((0, -W / 2 - .45, .12), (L, .9, .1), WOOD2, name='porch'))
    for s in (-1, 1): objs.append(wood_post(s * (L / 2 - .1), -W / 2 - .85, h0, .06))
    objs.append(K.cylinder((L / 2 - .6, W / 2 - .7, h1 - .2), .08, 1.4, '#2c2a28', seg=8, name='stovepipe'))
    objs.append(K.cylinder((L / 2 - .6, W / 2 - .7, h1 + 1.15), .14, .1, '#2c2a28', seg=8, name='pipecap'))
    # a woodpile, a rain barrel, an outhouse off the back corner
    for k in range(5): objs.append(cyl_y((-L / 2 - .6, -.6 + k * .02, .15 + k * .12), .12, 1.1, LOG, seg=7, name='log'))
    objs.append(K.cylinder((L / 2 + .45, -W / 2 + .4, 0), .32, .9, '#5a4a3a', seg=10, name='barrel'))
    oh = gbox((-L / 2 - 2.5, W / 2 + 2.2, 1.1), (1.2, 1.2, 2.2), WOOD2, res=(.3, .3, 2.2)); objs.append(mottle(oh, WOOD2, WOOD3, scale=2, amt=.2, seed=13))
    objs.append(K.box((-L / 2 - 2.5, W / 2 + 2.2, 2.25), (1.5, 1.5, .08), TIN2, name='ohroof'))
    return objs


# ================================================================== the hogan
def hogan():
    objs = []
    R, n = 3.4, 8
    def logs(co, n_):
        k = math.floor(co.z / .28)
        c = C(LOG) if k % 2 else C(LOG2)
        v = N3(co.x * 1.5, co.y * 1.5, k * 1.7) * .15 - .2 * (((co.z / .28) % 1) < .12)
        return tuple(max(0., min(1., x * (1 + v))) for x in c)
    walls = gbox((0, 0, 1.1), (2 * R, 2 * R, 2.2), LOG, res=(.6, .6, .28))
    for v in walls.data.vertices:   # (the box pulled onto the octagon: each point's radius scaled from the square's edge to the octagon's)
        d = math.hypot(v.co.x, v.co.y)
        if d < 1e-6: continue
        a = math.atan2(v.co.y, v.co.x); a0 = round(a / (math.pi / 4)) * (math.pi / 4)
        sq = R / max(abs(math.cos(a)), abs(math.sin(a))); oc = R * math.cos(math.pi / 8) / math.cos(a - a0)
        v.co.x, v.co.y = v.co.x * oc / sq, v.co.y * oc / sq
    walls.data.update()
    K.tint_by(walls, logs); K.dirt(walls, .3); objs.append(walls)
    # the cribbed roof under its earth: a low dome of red earth, a smoke hole
    dome = blob((0, 0, 2.15), 1, EARTH, scale=(R + .35, R + .35, 1.3), sub=3, rough=.06, seed=21, flatten=2.15)
    objs.append(mottle(dome, EARTH, EARTH2, scale=.6, amt=.1, seed=21))
    objs.append(K.cylinder((0, 0, 3.25), .35, .25, '#4a3a2c', seg=8, name='smokehole'))
    # the door to the east (the kit's −Y: it faces the road; the builder turns it)
    objs.append(K.box((0, -R * .93, .95), (1.0, .5, 1.9), '#5b4632', name='vestibule'))
    objs.append(K.box((0, -R * .93 - .26, .9), (.8, .03, 1.7), '#3d4f5c', name='blanket'))
    # a brush ramada beside it, a woodpile
    for x, y in ((R + 1.5, -1.5), (R + 4.5, -1.5), (R + 1.5, 1.5), (R + 4.5, 1.5)): objs.append(wood_post(x, y, 2.3, .08))
    shade = gbox((R + 3, 0, 2.4), (3.6, 3.6, .18), '#9a8a62', res=.4, jit=.06, seed=4); objs.append(mottle(shade, '#9a8a62', '#7c6c48', scale=3, amt=.1, seed=4))
    for k in range(6): objs.append(cyl_y((-R - 1.2, -1 + k * .35, .12), .1, 1.0, LOG2, seg=6, name='wood'))
    return objs


# ================================================================== the headframe and tailings
def headframe():
    objs = []
    H = 7.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(K.beam((sx * 1.6, sy * 1.2, 0), (sx * .6, sy * .6, H), .22, .22, WOOD2, name='leg'))
    for z in (2.2, 4.4, 6.4):
        r = 1.6 - (1.0 * z / H)
        for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            objs.append(K.beam((a[0] * r, a[1] * (r * .75), z), (b[0] * r, b[1] * (r * .75), z), .16, .16, WOOD, name='girt'))
    objs.append(K.box((0, 0, H + .1), (1.6, 1.5, .25), WOOD2, name='cap'))
    objs.append(cyl_y((0, 0, H + .55), .55, .2, '#4e4a45', seg=16, name='sheave'))
    objs.append(K.beam((0, 0, H + .5), (5.5, 0, .6), .12, .2, WOOD2, name='backleg'))
    objs.append(K.box((0, 0, .15), (1.8, 1.6, .3), '#3b3631', name='collar'))
    objs.append(K.box((0, 0, .05), (1.2, 1.0, .12), DARK, name='shaft'))
    # the ore bin on its posts, the tailings heap (yellow-grey, steep)
    for x in (3.2, 5.2):
        for y in (-2.6, -1.0): objs.append(K.box((x, y, 1.3), (.2, .2, 2.6), WOOD2, name='binpost'))
    objs.append(mottle(K.box((4.2, -1.8, 3.2), (2.6, 2.0, 1.6), WOOD, name='bin'), WOOD, WOOD3, amt=.2, seed=6))
    heap = blob((-6.5, 2.5, -.5), 1, '#b6a27a', scale=(6, 4.5, 3.2), sub=3, rough=.18, seed=31, flatten=-.5)
    objs.append(mottle(heap, '#b6a27a', '#9c8a6c', scale=.5, amt=.15, seed=31, streaks=.1))
    return objs


# ================================================================== the petroglyph boulder
def petroglyph():
    """A sandstone boulder, its road face (−Y) a flat, varnished panel (y = −1.55) with pecked figures on it: two bighorn
    sheep, a figure with its arms raised, a spiral, a row of dots (pale strips just proud of the panel)."""
    o = blob((0, 0, 1.4), 1, RED, scale=(3.0, 2.2, 1.9), sub=4, rough=.22, nscale=.7, seed=41, flatten=0.)
    PY = -1.55
    for v in o.data.vertices:
        if v.co.y < PY and .35 < v.co.z < 2.9: v.co.y = PY - .02 * N3(v.co.x * 2, 0, v.co.z * 2)
    o.data.update()
    red, var = C(RED), C('#3b2620')
    def fn(co, n):
        c = [red[i] * (1 + N3(co.x * .7, co.y * .7, co.z * .7) * .12) for i in range(3)]
        vt = max(0., min(1., (-co.y - 1.0) / .5)) * (.8 + .2 * N3(co.x * 1.5, 2, co.z * .2))   # (the desert varnish: dark on the face)
        return tuple(max(0., min(1., c[i] + (var[i] - c[i]) * vt)) for i in range(3))
    K.tint_by(o, fn); K.dirt(o, .3); K.trim(o, 'sandstone')
    objs = [o]
    sheep = [((-1.9, 1.9), (-1.1, 1.9)), ((-1.85, 1.9), (-2.05, 1.45)), ((-1.7, 1.9), (-1.8, 1.45)), ((-1.3, 1.9), (-1.2, 1.45)), ((-1.15, 1.9), (-1.05, 1.45)),
             ((-1.1, 1.9), (-.95, 2.2)), ((-.95, 2.2), (-1.2, 2.45)), ((-1.2, 2.45), (-1.35, 2.25)), ((-1.9, 1.9), (-2.05, 2.05))]
    fig = [((.9, 1.2), (.9, 2.1)), ((.9, 2.1), (.6, 2.5)), ((.9, 2.1), (1.2, 2.5)), ((.9, 1.2), (.7, .8)), ((.9, 1.2), (1.1, .8)), ((.7, 1.75), (1.1, 1.75))]
    sheep2 = [((u + 1.25, v - .95), (u2 + 1.25, v2 - .95)) for (u, v), (u2, v2) in sheep]
    spiral, r, a = [], .05, 0.
    while r < .42:
        a2 = a + .5; r2 = r + .035
        spiral.append(((-.1 + r * math.cos(a), 1.75 + r * math.sin(a)), (-.1 + r2 * math.cos(a2), 1.75 + r2 * math.sin(a2)))); a, r = a2, r2
    for (u, v), (u2, v2) in sheep + fig + sheep2 + spiral:
        objs.append(K.beam((u, PY - .045, v), (u2, PY - .045, v2), .08, .03, '#c49a78', name='glyph'))
    for k in range(9): objs.append(K.box((-1.75 + k * .2, PY - .045, .62), (.07, .03, .07), '#c49a78', name='dot'))
    for o2 in objs[1:]: o2['nodec'] = True
    for (x, y, r_, sd) in ((3.2, .8, .7, 42), (-3.0, 1.2, .55, 43), (1.2, 2.2, .5, 44)):
        b = blob((x, y, .3), r_, RED2, scale=(1.2, 1, .7), sub=2, rough=.25, seed=sd, flatten=0.)
        objs.append(mottle(b, RED2, RED, amt=.2, seed=sd))
    return objs


# ================================================================== small pieces
def mailboxes():
    objs = []
    for x in (-1.3, 1.3): objs.append(wood_post(x, 0, 1.05, .07))
    objs.append(K.box((0, 0, 1.05), (3.0, .3, .09), WOOD2, name='rail'))
    cols = ['#3b3b3b', '#b9bcbc', '#8c3b2e', '#d9d6cc', '#3f5a3a']
    for k in range(5):
        x = -1.1 + k * .55
        c = cols[k]
        objs.append(K.box((x, 0, 1.2), (.24, .5, .18), c, name='box'))
        objs.append(cyl_y((x, 0, 1.29), .12, .5, c, seg=10, name='top'))
        objs.append(K.box((x + .14, .1, 1.35), (.02, .04, .2), '#c0392b' if k % 2 else '#8a8a8a', name='flag'))
    objs.append(cyl_y((1.45, 0, .85), .08, .4, YELLOW, seg=8, name='paper'))
    return objs


def bales():
    objs = []
    spots = [(-1.6, 0, .75), (0, 0, .75), (1.6, 0, .75), (-.8, 0, 2.15), (.8, 0, 2.15), (3.4, 1.2, .75)]
    for k, (x, y, z) in enumerate(spots):
        b = cyl_y((x, y, z), .75, 1.5, HAY, seg=14, name='bale')
        def fn(co, n, k=k):
            c = C(HAY) if abs(n.y) < .5 else C(HAY2)
            v = N3(co.x * 3 + k, co.y * 3, co.z * 3) * .12 + (math.sin(math.atan2(co.z - z, co.x - x) * 0 + math.hypot(co.x - x, co.z - z) * 30) * .05 if abs(n.y) > .5 else 0)
            return tuple(max(0., min(1., q * (1 + v))) for q in c)
        K.tint_by(b, fn); K.dirt(b, .15); objs.append(b)
    return objs


def fence():
    return fence_line(-12, 12, 0, step=4)


def milepost():
    """A green US milepost: the builder prints the number on its plate (front: −Y, 0.3 × 0.6 m at 1.0–1.6 m)."""
    return [K.box((0, 0, .8), (.07, .05, 1.6), '#8a8c8e', name='post'), K.box((0, -.03, 1.3), (.32, .015, .62), GREEN, name='plate')]


def rangesign():
    """A yellow diamond warning sign on a square post (the builder prints OPEN RANGE and a cow on it: 0.9 m, at 1.9–2.8 m)."""
    objs = [K.box((0, 0, 1.3), (.07, .07, 2.6), '#9a9c9e', name='post')]
    d = solid([(0, -.04, 2.35 - .64), (.64, -.04, 2.35), (0, -.04, 2.35 + .64), (-.64, -.04, 2.35), (0, -.02, 2.35 - .64), (.64, -.02, 2.35), (0, -.02, 2.35 + .64), (-.64, -.02, 2.35)],
              [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], YELLOW, name='diamond')
    objs.append(d)
    return objs


def townsign():
    """A town's welcome sign: a plank board 4.2 × 1.5 m (its face −Y, 0.7–2.2 m up: printed by the builder) between two
    sandstone pillars, a flower bed of rock and sage at its foot."""
    objs = []
    for s in (-1, 1):
        p = gbox((s * 2.45, 0, 1.25), (.75, .75, 2.5), RED, res=.25, jit=.03, seed=s + 5)
        LC.strata(p, tones=(RED, RED2, '#b8714a'), band=.35, var=.08, seed=s + 5, amt=.3, sandline=0)
        objs.append(p)
        objs.append(K.box((s * 2.45, 0, 2.55), (.9, .9, .1), '#c9b08a', name='capstone'))
    objs.append(K.box((0, .02, 1.45), (4.3, .14, 1.6), '#5e4632', name='board'))
    for k in range(4): objs.append(K.box((-1.6 + k * 1.07, .09, 1.45), (.05, .02, 1.55), '#4c3829', name='batten'))
    bed = blob((0, -.4, -.2), 1, '#8f6a4c', scale=(2.6, .9, .35), sub=2, rough=.12, seed=8); objs.append(mottle(bed, '#8f6a4c', '#a7805c', amt=.05, seed=8))
    for k, x in enumerate((-1.6, -.5, .7, 1.7)):
        objs.append(blob((x, -.55, .3), .3, '#7b8a66', scale=(1, 1, .8), sub=2, rough=.3, seed=50 + k))
    return objs


# ================================================================== the kit files
FILES = {
    'models/outwest/country.json': ('the windmill and its wheel, the stock tank, the corral, the cattle guard, the ranch gate', [
        ('ow_windmill', windmill), ('ow_windmill_wheel', wheel), ('ow_stocktank', stocktank), ('ow_corral', corral), ('ow_cattleguard', cattleguard), ('ow_ranchgate', ranchgate)]),
    'models/outwest/country-sites.json': ('the wreck, the trailer, the kiosk, the line shack, the hogan, the headframe, the petroglyph boulder', [
        ('ow_wreck', wreck), ('ow_trailer', trailer), ('ow_kiosk', kiosk), ('ow_lineshack', lineshack), ('ow_hogan', hogan), ('ow_headframe', headframe), ('ow_petroglyph', petroglyph)]),
    'models/outwest/country-props.json': ('the mailboxes, the hay bales, the fence, the milepost, the range sign, the town sign', [
        ('ow_mailboxes', mailboxes), ('ow_bales', bales), ('ow_fence', fence), ('ow_milepost', milepost), ('ow_rangesign', rangesign), ('ow_townsign', townsign)]),
}

if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [a for a in sys.argv[1:] if not a.startswith('-') and not a.endswith('.py') and 'blender' not in a]   # (blender --background --python x.py -- country-props)
    for path, (what, items) in FILES.items():
        if only and not any(o in path for o in only): continue
        K.reset(11)
        assets = {}
        for name, fn in items:
            random.seed(sum(map(ord, name)))
            assets[name] = fn()
        LC.export_kit(path, assets, lods=(1.0, .35, .12), note=f'Out West — the range-country kit, {what} (tools/blender/outwest/country.py)')
