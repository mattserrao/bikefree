"""The moving set pieces of the other maps (11 Dec 2026, the maps port; toolbox/life/moments.js moves them): boats on the
rivers, canals and lakes, and what flies — each with three LODs, on Long Valley's kit conventions (kitlib.py, country.py,
life.py: Blender Z up, metres, the length along +X, the front toward −Y, standing on z = 0), except:
  the boats    waterline at z = 0, the bow toward +X (moments.js turns +X along the course);
  mv_condor    origin at its body, gliding toward −Y (as the paraglider);
  mv_whale     the back of a grey whale, waterline z = 0, its head toward +X.

    <bpy 5 python> tools/blender/life/movers.py [boats|tow|air]     (kitlib.py: how to run a kit script)

  models/life/boats.json   mv_riverboat (a Pittsburgh excursion boat, the Gateway Clipper's kind), mv_shell (a rowing
                           eight), mv_canalboat (an Erie Canal tour boat), mv_kayak, mv_sailboat (a lake sloop), mv_launch
                           (a 1930s wooden lake launch: Skaneateles' mail boat, Lake McDonald's DeSmet), mv_rowboat
  models/life/tow.json     mv_tow (an Ohio River towboat pushing six hopper barges, 3 long × 2 wide), mv_towboat (running
                           light, no barges)
  models/life/air.json     mv_paraglider, mv_balloon_a, mv_balloon_b (Long Valley's, tools/blender/longvalley/life.py, in a
                           kit of their own for the maps that don't load Long Valley's), mv_condor, mv_whale, mv_kite
"""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'longvalley'))
import kitlib as K
import country as CT
import life as LF
from country import C, mix, tint_faces, smooth, outward, gbox, tube, blob
from life import mesh, paint, line, export_kit
import bpy, bmesh
from mathutils import Vector, Matrix

WHITE, OFFW, NAVY, RED, BLUE, GREEN = '#eef0ee', '#dcdcd6', '#1d2b45', '#a8322a', '#2f5d92', '#2f5f44'
GLASS, BLACK, STEEL, RUST, VARN, CREAM = '#26323d', '#1d1d1f', '#8d949a', '#6e3b22', '#7a4426', '#e9e0c8'
SKIN, SHIRT_R, SHIRT_B, YELLOW, ORANGE = '#c99a7a', '#c0392b', '#2a5d9a', '#e8c22e', '#e0702a'


# ------------------------------------------------------------------ helpers
def hull(L, B, F, D, cols, bow=.28, stern=.06, ns=18, flat=.0, transom=.75, name='hull', pointed_stern=False):
    """A hull from −L/2 (stern) to +L/2 (bow): half-breadth B/2 amidships, tapering to a point over the last `bow` of its
    length (and the first `stern`: to a transom `transom` × B wide, or to a point); deck at F, keel at −D (a flat bottom
    `flat` × the half-breadth wide). cols(z, zs) → tint: z the face's height, zs the deck's."""
    secs = []
    for i in range(ns + 1):
        t = i / ns; x = -L / 2 + L * t
        if t > 1 - bow: w = B / 2 * max(.02, math.sqrt(max(0., 1 - ((t - (1 - bow)) / bow) ** 2)))
        elif t < stern: w = B / 2 * ((.02 + .98 * math.sqrt(t / stern)) if pointed_stern else (transom + (1 - transom) * math.sqrt(t / stern)))
        else: w = B / 2
        zs = F + .25 * F * max(0., (t - .7) / .3) ** 2          # the sheer rising to the bow
        zk = -D * (1 - .7 * max(0., (t - (1 - bow * .8)) / (bow * .8)) ** 1.5)   # the forefoot cut up
        if pointed_stern: zk = zk * (1 - .6 * max(0., (stern * 1.5 - t) / (stern * 1.5)))
        up = [(zs, 1.)] + [(z, 1.) for z in (zs - .25, zs - .55) if z > .32] + [(.15, .99), (0, .98)]   # (bands: a sheer stripe, the boot top)
        side = [(w * k, z) for z, k in up] + [(w * .8, zk * .6), (w * flat, zk)]
        ring = [(x, -a, z) for a, z in side] + [(x, a, z) for a, z in reversed(side)]
        secs.append(ring)
    m = len(secs[0]); V = [p for s in secs for p in s]
    Fc = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(ns) for j in range(m - 1)]
    Fc += [(i * m + m - 1, (i + 1) * m + m - 1, (i + 1) * m, i * m) for i in range(ns)]   # the deck
    Fc += [tuple(range(m)), tuple(ns * m + j for j in range(m))]
    o = mesh(V, Fc, WHITE, name)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bm.to_mesh(o.data); bm.free()
    outward(o)
    tint_faces(o, lambda c, n: C(cols(c.z, F, n)))
    o['keep'] = True
    return o


def box(c, s, tint, name='box'):
    return K.box(c, s, tint, name)


def band(x0, x1, y, z0, z1, tint, t=.04, name='band'):
    """A thin strip proud of a wall at y (its window band, a stripe)."""
    return K.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), tint, name)


def house(x0, x1, w, z0, h, tint, win=None, win_z=(.35, .8), roof=None, name='house'):
    """A deckhouse: a box from x0 to x1, w wide, h tall, on z0; a dark window band both sides (and across its ends)."""
    o = [box(((x0 + x1) / 2, 0, z0 + h / 2), (x1 - x0, w, h), tint, name)]
    if win:
        a, b = z0 + h * win_z[0], z0 + h * win_z[1]
        for sy in (-1, 1): o.append(band(x0 + .3, x1 - .3, sy * (w / 2 + .02), a, b, win))
        for sx, x in ((-1, x0), (1, x1)): o.append(K.box((x + sx * .02, 0, (a + b) / 2), (.04, w - .6, b - a), win, 'endwin'))
    if roof: o.append(box(((x0 + x1) / 2, 0, z0 + h + .08), (x1 - x0 + .4, w + .4, .16), roof, 'roof'))
    return o


def rail(x0, x1, w, z, tint=WHITE, h=1.0, ends=True):
    """A railing round a deck edge: top rail and posts every ~2 m (thin boxes)."""
    o = []
    for sy in (-1, 1):
        o.append(K.box(((x0 + x1) / 2, sy * w / 2, z + h), (x1 - x0, .06, .06), tint, 'rail'))
        n = max(2, int((x1 - x0) / 2.2))
        for k in range(n + 1): o.append(K.box((x0 + (x1 - x0) * k / n, sy * w / 2, z + h / 2), (.05, .05, h), tint, 'post'))
    if ends:
        for x in (x0, x1): o.append(K.box((x, 0, z + h), (.06, w, .06), tint, 'rail'))
    return o


def person(x, y, z, shirt, seated=True, s=1., face=0.):
    """A small figure (seen from far): a torso, a head, a cap of hair; seated (a rower, a paddler) or standing."""
    o = []
    th = .62 * s
    o.append(K.box((x, y, z + th / 2), (.26 * s, .38 * s, th), shirt, 'torso'))
    o.append(blob((x + .02, y, z + th + .13 * s), .12 * s, SKIN, sub=1, rough=0.))
    o.append(blob((x - .02, y, z + th + .18 * s), .11 * s, '#3a2a20', scale=(1, 1, .6), sub=1, rough=0.))
    if not seated:
        for sy in (-1, 1): o.append(K.box((x, y + sy * .09 * s, z - .45 * s), (.14 * s, .13 * s, .9 * s), NAVY, 'leg'))
    return o


def sheet(P, tint, name='sheet'):
    """A flat two-sided polygon (a sail, a flag)."""
    return mesh(P, [tuple(range(len(P)))], tint, name, two=True)


def flag(x, y, z, h, cols, name='flag'):
    o = [tube((x, y, z), (x, y, z + h), .03, .025, STEEL, seg=5)]
    n = len(cols)
    for k, c in enumerate(cols): o.append(sheet([(x, y, z + h - .1 - k * .5 / n), (x - .8, y, z + h - .1 - k * .5 / n), (x - .8, y, z + h - .1 - (k + 1) * .5 / n), (x, y, z + h - .1 - (k + 1) * .5 / n)], c))
    return o


# ================================================================== the boats
def riverboat():
    """A Pittsburgh excursion boat (the Gateway Clipper fleet's kind), 46 × 12 m: a white hull with a navy boot top and a
    red stripe, three decks — the main and second decks enclosed with continuous window bands, the open top deck with its
    railings and a canopy aft — the pilothouse forward on top, two flag staffs, lifebuoys."""
    o = []
    L, B = 46., 12.
    o.append(hull(L, B, 1.6, 1.4, lambda z, zs, n: NAVY if z < .25 else RED if zs - .55 < z < zs - .25 else WHITE, bow=.22, stern=.05, transom=.85, flat=.6))
    z = 1.6
    o += house(-21, 15, 10.6, z, 2.8, WHITE, GLASS, roof=OFFW)          # the main deck saloon
    o.append(band(-21, 15, -5.33, z + 2.75, z + 2.95, RED)); o.append(band(-21, 15, 5.33, z + 2.75, z + 2.95, RED))
    z += 2.96
    o += house(-19, 12, 10.0, z, 2.6, WHITE, GLASS, roof=OFFW)          # the second deck
    o += rail(-21, 15, 10.6, z - .02, WHITE, 1.0)
    z += 2.76
    o += rail(-19, 12, 10.0, z - .02, WHITE, 1.0)                        # the open top deck
    o += house(5, 10.5, 6.0, z, 2.3, WHITE, GLASS, win_z=(.45, .9), roof=NAVY)   # the pilothouse
    o.append(box((-10, 0, z + 2.5), (14, 10.2, .14), '#e8e4d8', 'canopy'))
    for x in (-16.5, -3.5):
        for y in (-4.7, 4.7): o.append(tube((x, y, z), (x, y, z + 2.45), .06, .06, WHITE, seg=5))
    for x in (-15, -11, -7, -3): o += [K.box((x, y, z + .25), (.5, 1.6, .5), '#3f6b8a', 'bench') for y in (-2.6, 2.6)]
    o += flag(10, 0, z + 2.4, 2.6, ['#b22234', WHITE, '#b22234', WHITE])
    o += flag(-21.5, 0, 1.6 + 2.9, 2.0, ['#f2b51c', BLACK])                # (Pittsburgh's black and gold)
    for x in (-12, 0):
        for sy in (-1, 1): o.append(CT.torus((x, sy * 5.34, 3.2), .35, .07, ORANGE, seg=10, sides=4) if hasattr(CT, 'torus') else blob((x, sy * 5.34, 3.2), .3, ORANGE, sub=1))
    return paint(o)


def shell():
    """A rowing eight, 17.5 × 0.6 m: the white racing hull, eight rowers in club tops and a cox, the riggers and oars out
    (alternate sides, the blades squared on the water)."""
    o = [hull(17.5, .62, .26, .2, lambda z, zs, n: '#f2f2ee' if z < zs - .02 else '#c9b48a', bow=.45, stern=.4, transom=.1, pointed_stern=True, ns=22)]
    for k in range(8):
        x = -6.2 + k * 1.45; sd = 1 if k % 2 else -1
        o += person(x, 0, .3, SHIRT_B, s=.95)
        o.append(line((x + .1, 0, .55), (x + .4, sd * 3.6, .02), .05, '#e8e4dc'))
        o.append(K.box((x + .4, sd * 3.6, .05), (.18, .5, .02), SHIRT_B, 'blade'))
    o += person(-7.8, 0, .25, '#2a2a2a', s=.8)
    return paint(o)


def canalboat():
    """An Erie Canal tour boat, 18 × 4.4 m: a low steel hull painted white with a green sheer and a red boot top, a long
    cabin of windows with a flat roof, benches and a rail on the roof, a helm aft, a flag on a jack staff."""
    o = [hull(18, 4.4, .9, .9, lambda z, zs, n: '#7a2a22' if z < .1 else GREEN if z > zs - .25 else '#f0ece0', bow=.2, stern=.12, transom=.8, flat=.7)]
    o += house(-6.5, 6, 3.6, .9, 2.0, '#f0ece0', GLASS, win_z=(.35, .85), roof='#d8d2c2')
    o += rail(-6.5, 6, 3.6, 3.0, GREEN, .8)
    for x in (-5, -3, -1, 1, 3, 5): o.append(K.box((x, 0, 3.25), (.45, 2.6, .45), '#7a5a3a', 'bench'))
    o.append(K.box((-7.6, 0, 1.4), (1.0, 1.2, 1.0), GREEN, 'helm'))
    o += person(-7.6, 0, 1.0, '#3a5a8a', seated=False, s=1.)
    o += flag(8.4, 0, .9, 2.2, ['#b22234', WHITE, '#b22234'])
    for x in (-4, 2): o += person(x, -.6, 3.05, SHIRT_R if x < 0 else YELLOW, s=.9)
    return paint(o)


def kayak():
    """A sea kayak, 4.6 × .62 m, and its paddler with a two-bladed paddle (the hull red, or yellow)."""
    o = [hull(4.6, .62, .28, .12, lambda z, zs, n: '#c8372d' if z > zs - .3 else '#e8e2d6', bow=.4, stern=.4, transom=.1, pointed_stern=True, ns=14)]
    o.append(K.box((0, 0, .3), (.7, .45, .04), BLACK, 'cockpit'))
    o += person(-.05, 0, .25, '#2f7d6a', s=.95)
    o.append(line((.25, -1.15, .75), (.25, 1.15, .95), .035, '#3a3a3a'))
    for sy in (-1, 1): o.append(K.box((.25, sy * 1.12, .85 + sy * .1), (.18, .3, .02), YELLOW, 'blade'))
    return paint(o)


def sailboat():
    """A lake sloop, 9 m: a white hull with a navy boot stripe, a teak cockpit, an aluminium mast and boom, the mainsail
    and the jib (both faces), a helmsman."""
    o = [hull(9, 2.9, .9, 1.0, lambda z, zs, n: NAVY if z < .12 else '#e9e7e1', bow=.38, stern=.08, transom=.7, flat=.25)]
    o.append(K.box((-2.3, 0, .9), (2.2, 1.6, .08), '#8a6a44', 'cockpit'))
    o.append(K.box((.6, 0, 1.2), (2.4, 1.8, .6), '#f2f0ea', 'cabin'))
    for sy in (-1, 1): o.append(band(-.4, 1.6, sy * .92, 1.3, 1.45, GLASS))
    o.append(tube((.9, 0, 1.5), (.9, 0, 13.0), .08, .06, '#c8ccd0', seg=6))
    o.append(tube((.9, 0, 2.5), (-3.4, 0, 2.6), .06, .05, '#c8ccd0', seg=5))
    o.append(sheet([(.85, 0, 2.6), (.85, 0, 12.6), (-3.3, 0, 2.65)], '#f6f4ee', 'main'))
    o.append(sheet([(1.0, 0, 11.6), (4.3, 0, 1.25), (1.1, 0, 1.7)], '#f3f1e9', 'jib'))
    o.append(line((.9, 0, 13.0), (4.4, 0, 1.2), .02, '#7a7e82'))
    o += person(-3.0, 0, .95, '#c0392b', s=.95)
    return paint(o)


def launch():
    """A 1930s wooden lake launch, 18 × 4 m (Skaneateles' mail boat, the Judge Ben Wiles; Lake McDonald's DeSmet): a
    white hull with a varnished mahogany sheer strake, a low enclosed cabin forward with its windows, a canvas top on posts
    over the aft deck's benches, a flag at the stern."""
    o = [hull(18, 4.2, 1.1, 1.1, lambda z, zs, n: '#7a2a22' if z < .1 else VARN if z > zs - .3 else '#f2efe6', bow=.3, stern=.1, transom=.7, flat=.35)]
    o += house(1.5, 6.8, 3.4, 1.1, 1.7, VARN, GLASS, win_z=(.4, .85), roof='#efe9da')
    o.append(K.box((-3.2, 0, 1.13), (9.2, 3.7, .06), '#b28a5a', 'deck'))
    for x in (-7.5, -4.2, -1.0):
        for y in (-1.7, 1.7): o.append(tube((x, y, 1.1), (x, y, 3.05), .05, .05, WHITE, seg=5))
    o.append(K.box((-4.2, 0, 3.12), (7.4, 3.9, .1), CREAM, 'canvas'))
    for x in (-6.8, -4.8, -2.8): o.append(K.box((x, 0, 1.35), (.5, 3.2, .45), VARN, 'bench'))
    for x, c in ((-6.6, SHIRT_R), (-4.6, '#3a7a4a'), (-2.6, YELLOW)): o += person(x, -.8, 1.55, c, s=.9)
    o += flag(-8.9, 0, 1.1, 2.0, ['#b22234', WHITE, '#b22234', WHITE])
    o.append(K.box((6.9, 0, 1.6), (.3, .3, .4), '#c9a54a', 'bell'))
    return paint(o)


def rowboat():
    """A park rowboat, 4.2 m (the Lake's, by the Loeb Boathouse): a pale green hull, two thwarts, a rower and two oars."""
    o = [hull(4.2, 1.4, .45, .3, lambda z, zs, n: '#7fa58a' if z > .05 else '#5b6a5e', bow=.35, stern=.1, transom=.6, flat=.4, ns=12)]
    for x in (-.6, .8): o.append(K.box((x, 0, .38), (.25, 1.3, .05), '#a07a50', 'thwart'))
    o += person(-.1, 0, .38, '#d8643a', s=.95)
    for sy in (-1, 1): o.append(line((-.05, sy * .65, .6), (-.4, sy * 2.2, .02), .04, '#b08a5a'))
    return paint(o)


# ================================================================== the tow
def towboat(barges=True):
    """An Ohio River towboat, 40 × 11 m, pushing (barges) six hopper barges, 3 long × 2 wide (each 59.5 × 10.7 m: four
    covered, two open with coal heaped in them), lashed in a 180 × 21.4 m tow. The towboat: a square bow with its two push
    knees, a black hull with a red boot top, the white house in three decks with its window bands, the tall pilothouse on
    top, two stacks, a mast with its lights."""
    o = []
    L = 40.
    def tow_hull(x0, x1, w, F, D, tint_fn, rake=4., name='tb'):
        # a square-ended hull: its side profile extruded across, raked under the bow (and the stern)
        prof = [(x0 + rake * .6, -D), (x1 - rake, -D), (x1, F * .4), (x1, F), (x0, F), (x0, -D * .4)]
        V = [(x, -w / 2, z) for x, z in prof] + [(x, w / 2, z) for x, z in prof]
        n = len(prof)
        Fc = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        h = outward(K.from_pydata(V, Fc, BLACK, name))
        tint_faces(h, lambda c, nn: C(tint_fn(c, nn)))
        h['keep'] = True
        return h
    x0 = -L / 2
    o.append(tow_hull(x0, x0 + L, 11, 1.3, 2.6, lambda c, n: '#7a2a22' if c.z < .1 else '#1e1f22' if n.z < .5 else '#6b6f72', rake=3.))
    for sy in (-1, 1): o.append(K.box((x0 + L + .25, sy * 3.8, 3.3), (.5, .9, 4.6), '#e3c13a', 'knee'))   # the push knees
    z = 1.3
    o += house(x0 + 3, x0 + 27, 9.4, z, 3.0, WHITE, GLASS, win_z=(.4, .8), roof=OFFW)
    z += 3.1
    o += house(x0 + 5, x0 + 24, 8.6, z, 2.8, WHITE, GLASS, win_z=(.4, .8), roof=OFFW)
    o += rail(x0 + 3, x0 + 27, 9.4, z - .05, WHITE, 1.0)
    z += 2.9
    o += house(x0 + 10, x0 + 19, 7.6, z, 2.6, WHITE, GLASS, win_z=(.4, .8), roof=OFFW)
    z += 2.7
    o += house(x0 + 15, x0 + 21, 6.4, z, 2.8, WHITE, GLASS, win_z=(.35, .92), roof='#2f3a4a')   # the pilothouse
    for sy in (-1, 1): o.append(K.cylinder((x0 + 9, sy * 2.6, z - 2.7), .55, 6.2, '#1e1f22', seg=10))
    o.append(tube((x0 + 18, 0, z + 2.9), (x0 + 18, 0, z + 6.2), .08, .06, '#e8e8e8', seg=5))
    o.append(K.box((x0 + 18, 0, z + 5.6), (.1, 2.4, .1), '#e8e8e8', 'yard'))
    o.append(band(x0 + 3, x0 + 27, -4.72, 1.3, 1.6, '#2f5d92')); o.append(band(x0 + 3, x0 + 27, 4.72, 1.3, 1.6, '#2f5d92'))
    if barges:
        BL, BW = 59.5, 10.7
        bx0 = x0 + L + .6
        for i in range(3):
            for j in range(2):
                bx = bx0 + i * BL; y = (j - .5) * BW
                bh = tow_hull(bx, bx + BL, BW, .9, 2.7, lambda c, n: '#5a3a28' if n.z < .5 else '#4a4c4e', rake=5. if i == 2 else .01, name='barge')
                bh.data.transform(Matrix.Translation((0, y, 0))); o.append(bh)
                if (i + j) % 3 == 1:   # an open hopper with its coal heaped
                    o.append(K.box((bx + BL / 2, y, 1.3), (BL - 4, BW - 1.4, .8), '#5a3a28', 'coaming'))
                    o.append(blob((bx + BL / 2, y, 1.6), 1, '#1a1a1c', scale=(BL / 2 - 4, BW / 2 - 1.4, 1.4), sub=2, rough=.08, flatten=1.6))
                else:              # covered: the rolling covers, in a fleet's colour
                    col = ['#2f5f44', '#7a2a22', '#2f4f7a', '#8a6a2a'][(i * 2 + j) % 4]
                    o.append(K.box((bx + BL / 2, y, 1.3), (BL - 4, BW - 1.4, .8), col, 'coaming'))
                    for k in range(5):
                        cx = bx + 2.5 + (BL - 5) * (k + .5) / 5
                        prof = [(-BW / 2 + .8, 1.7), (-BW / 2 + 2.2, 3.0), (BW / 2 - 2.2, 3.0), (BW / 2 - .8, 1.7)]
                        V = [(cx - (BL - 5) / 10 + .1, y + a, b) for a, b in prof] + [(cx + (BL - 5) / 10 - .1, y + a, b) for a, b in prof]
                        Fc = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
                        o.append(outward(K.from_pydata(V, Fc, col, 'cover')))
    # (the tow's centre at the origin: its length along +X, bow forward)
    if barges:
        tot = L + .6 + 3 * 59.5; shift = -(x0 + tot / 2)
        for ob in o: ob.data.transform(Matrix.Translation((shift, 0, 0)))
    return paint(o)


# ================================================================== what flies, and the whale
def condor():
    """A California condor gliding toward −Y: 2.9 m across its wings, black with the white triangles under them, the
    'fingers' of its primaries spread at the tips, a bare orange-pink head on a pale ruff."""
    o = []
    o.append(blob((0, 0, 0), 1, '#141416', scale=(.24, .62, .2), sub=2, rough=.04))
    o.append(blob((0, -.66, .03), 1, '#e8dccb', scale=(.12, .12, .1), sub=1, rough=0.))
    o.append(blob((0, -.82, .05), 1, '#d77a5a', scale=(.07, .12, .07), sub=1, rough=0.))
    o.append(blob((0, .66, -.02), 1, '#141416', scale=(.16, .22, .04), sub=1, rough=0.))   # the tail
    for sx in (-1, 1):
        # the wing: a thick slab from the shoulder out, its trailing edge straight, the leading edge swept a little
        P = [(sx * .15, -.28), (sx * 1.0, -.3), (sx * 1.25, -.18), (sx * 1.25, .2), (sx * .9, .22), (sx * .15, .25)]
        V = [(x, y, .03 + .05 * abs(x)) for x, y in P] + [(x, y, -.02 + .05 * abs(x)) for x, y in P]
        n = len(P)
        Fc = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        w = outward(K.from_pydata(V, Fc, '#141416', 'wing'))
        tint_faces(w, lambda c, nn: C('#e9e6df') if nn.z < -.5 and .3 < abs(c.x) < 1.0 and c.y > -.1 else C('#141416'))
        o.append(w)
        for k in range(6):   # the primaries
            y = -.16 + k * .07
            o.append(K.box((sx * 1.4, y, .1 + .02 * k), (.32, .04, .015), '#141416', 'primary'))
    return o


def whale():
    """The back of a grey whale breaking the surface: a long mottled hump with its 'knuckles' toward the tail, the
    blowholes' bulge, a little of the head (waterline z = 0; it rolls up and under in moments.js)."""
    o = [blob((0, 0, -.6), 1, '#5f6468', scale=(6.5, 1.6, 1.2), sub=3, rough=.05)]
    for k in range(5): o.append(blob((-1.2 - k * .9, 0, .48 - k * .05), .25, '#6c7174', sub=1, rough=.1))
    o.append(blob((4.2, 0, .3), 1, '#5a5f62', scale=(.5, .45, .25), sub=1, rough=.05))
    def mottle(c, n):
        h = math.sin(c.x * 3.1 + c.y * 5.7) * math.sin(c.x * 1.7 - c.z * 4.3)
        return C('#8c9194') if h > .55 else C('#565b5e')
    tint_faces(o[0], mottle)
    return o


def kite():
    """A diamond kite, 1.1 m tall, facing −Y (into the wind): red and yellow panels (both faces), its spars, a tail of bows
    trailing down behind, and the first metres of its line."""
    o = []
    T, Bm, W, X = (0, 0, .75), (0, 0, -.35), (-.5, 0, .15), (.5, 0, .15)
    o += [sheet([T, X, (0, 0, .15)], '#d8362e'), sheet([T, (0, 0, .15), W], '#f2c12e'), sheet([Bm, (0, 0, .15), X], '#f2c12e'), sheet([Bm, W, (0, 0, .15)], '#d8362e')]
    o.append(line(T, Bm, .02, '#4a3a2a')); o.append(line(W, X, .02, '#4a3a2a'))
    p = Vector(Bm)
    for k in range(6):
        q = p + Vector((math.sin(k * 1.3) * .08, .25, -.32))
        o.append(line(tuple(p), tuple(q), .012, '#eeeeee'))
        o.append(sheet([(q.x - .07, q.y, q.z), (q.x, q.y, q.z + .05), (q.x + .07, q.y, q.z), (q.x, q.y, q.z - .05)], '#2f5d92' if k % 2 else '#d8362e'))
        p = q
    o.append(line((0, 0, .05), (0, -2.5, -3.5), .01, '#dddddd'))
    return o


FILES = {
    'models/life/boats.json': ('the boats: an excursion riverboat, a rowing eight, an Erie Canal tour boat, a kayak, a lake sloop, a wooden lake launch, a park rowboat', 200, [
        ('mv_riverboat', riverboat), ('mv_shell', shell), ('mv_canalboat', canalboat), ('mv_kayak', kayak), ('mv_sailboat', sailboat), ('mv_launch', launch), ('mv_rowboat', rowboat)]),
    'models/life/tow.json': ('a river towboat pushing six hopper barges, and running light', 100, [
        ('mv_tow', lambda: towboat(True)), ('mv_towboat', lambda: towboat(False))]),
    'models/life/air.json': ('what flies: a paraglider and two balloons (Long Valley\'s), a condor; a whale\'s back', 500, [
        ('mv_paraglider', LF.paraglider), ('mv_balloon_a', lambda: LF.balloon('a')), ('mv_balloon_b', lambda: LF.balloon('b')), ('mv_condor', condor), ('mv_whale', whale), ('mv_kite', kite)]),
}

if __name__ == '__main__':
    only = sys.argv[1:]
    for path, (what, scale, items) in FILES.items():
        if only and not any(o in path for o in only): continue
        K.reset(7)
        assets = {}
        for name, fn in items:
            random.seed(sum(map(ord, name)))
            assets[name] = fn()
        export_kit(path, assets, note=f'The moving set pieces — {what} (tools/blender/life/movers.py)', scale=scale)
