"""Osnabrück · ends (work package D, docs/osnabrueck/AGENTS.md): the Blender kit of the lollipop's two ends and the
sights along its stick — models/osnabrueck/ends.json ("bikefree-scenery-1", three LODs each), placed by
js/world/toolbox/landmarks/osnabrueck/ends.js.

  os_ends_reeds       a clump of common reed at the waterline, autumn straw with a few dark bulrush heads (~2 m)
  os_ends_bench       a park bench: oak slats on a black steel frame (Rubbenbruchsee: "numerous benches" round its path)
  os_ends_pedalo      a pedal boat of the Tretbootverleih am Rubbenbruchsee (2.6 m; its foot at the waterline)
  os_ends_jetty       the boat rental's timber landing stage on piles, out over the water along +Y (12 m)
  os_ends_parasol     a café table: four chairs under a canvas parasol (the Café-Bistro's lakeside terrace)
  os_ends_echo        one of Hermann Pohlmann's five sandstone blocks, "Erdskulptur II (1)" (Echo project, 1989), the
                      Westerberg path (Kunsthalle Osnabrück, Kunst im öffentlichen Raum)
  os_ends_quarry      a face of the old Muschelkalk quarry the Botanischer Garten lies in (bedded grey limestone, 9 m)
  os_ends_regenwald   the Regenwaldhaus (1998): 600 m², 21 m high (de.wikipedia "Botanischer Garten Osnabrück"); a gabled
                      glasshouse on OSM's footprint (way 43315547: 25.5 × 31.2 m, roof:shape gabled) — glazing on a white
                      steel frame
  os_ends_watertower  the Wasserturm by the Hauptbahnhof (OSM way 89712323: 14.2 m square, 7 levels, pyramidal roof): a brick
                      shaft with pilaster strips, the tank storey under a slate pyramid (heights from the levels: ~26 m to the
                      tank, ~39 m to the finial)
  os_ends_campanile   the Jakobuskirche's free-standing bell tower (OSM node 8371227244, bell_tower=campanile): an open
                      concrete frame with the bells and a cross (~22 m; its form isn't documented — kept plain)
  os_ends_chimney     the Felix Schoeller works' chimney (OSM node 3152695261, man_made=chimney): tapering concrete, 60 m
                      (height not mapped: a mill boiler house's usual)
  os_ends_megalith    the Gretescher Steine (Sprockhoff 920; de.wikipedia "Gretescher Steine"): a passage grave's chamber
                      about 10 × 2.5 m of glacial boulders, the north-east end collapsed (lost to the Belmer Bach), the
                      capstones left on the south-west half; its length along +Y

    $BLENDER_PY tools/blender/osnabrueck/ends.py      (a Python 3.11 with the bpy 5.0 module)
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
from mathutils import Vector

SANDSTONE = '#b8a27c'      # Osnabrück sandstone (Piesberg / Ibbenbüren carboniferous: warm grey-ochre)
LIMESTONE = '#c8c1ad'      # Muschelkalk
BRICK = '#9a4a36'
SLATE = '#4b5057'
STEEL = '#2e3033'


def hsh(*k):
    s = math.sin(sum(v * (12.9898 + 31.7 * i) for i, v in enumerate(k)) + 78.233) * 43758.5453
    return s - math.floor(s)


def shade(hexcode, k):
    r, g, b = K.rgb(hexcode)
    return (r * k, g * k, b * k)


# ---------------------------------------------------------------- the lake
def reeds():
    objs, verts, faces, cols = [], [], [], []
    rnd = random.Random(7)
    for i in range(46):
        a = rnd.uniform(0, math.tau); r = 1.5 * math.sqrt(rnd.random())
        x, y = math.cos(a) * r, math.sin(a) * r
        h = rnd.uniform(1.3, 2.3) * (1 - .25 * r / 1.5)
        lean = rnd.uniform(-.35, .35); la = rnd.uniform(0, math.tau)
        w = rnd.uniform(.05, .09); t = rnd.uniform(0, math.tau)
        dx, dy = math.cos(t) * w, math.sin(t) * w
        top = (x + math.cos(la) * lean, y + math.sin(la) * lean, h)
        mid = (x + math.cos(la) * lean * .35 + dx * .6, y + math.sin(la) * lean * .35 + dy * .6, h * .55)
        k = len(verts)
        verts += [(x - dx, y - dy, -.15), (x + dx, y + dy, -.15), mid, top]
        faces += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        c = rnd.choice(['#b9a165', '#a68d52', '#c4ae74', '#8f8a4c', '#9c8a55'])
        cols += [c, c]
    o = K.from_pydata(verts, faces, '#b09a60', 'reeds')
    me = o.data
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for poly, c in zip(me.polygons, cols):
        for li in poly.loop_indices:
            r, g, b = K.rgb(c); z = me.vertices[me.loops[li].vertex_index].co.z
            k = .7 + .3 * min(1, max(0, z / 1.6))
            attr.data[li].color = (r * k, g * k, b * k, 1)
    o['flat'] = True
    objs.append(o)
    for i in range(9):   # bulrush heads
        a = rnd.uniform(0, math.tau); r = 1.1 * math.sqrt(rnd.random())
        x, y = math.cos(a) * r, math.sin(a) * r; h = rnd.uniform(1.4, 1.9)
        objs.append(K.beam((x, y, -.1), (x, y, h), .025, .025, '#7d7346', 'stem'))
        objs.append(K.cylinder((x, y, h - .05), .045, .26, '#4b3424', seg=6, name='head'))
    return objs


def bench():
    objs = []
    for s in (-1, 1):   # the steel frame: two side frames
        x = s * .78
        objs.append(K.beam((x, -.22, 0), (x, -.22, .44), .05, .05, STEEL, 'leg'))
        objs.append(K.beam((x, .2, 0), (x, .26, .44), .05, .05, STEEL, 'leg'))
        objs.append(K.beam((x, -.25, .42), (x, .25, .42), .05, .05, STEEL, 'arm'))
        objs.append(K.beam((x, .25, .42), (x, .33, .86), .05, .05, STEEL, 'back'))
    for k in range(4):   # seat slats
        y = -.2 + k * .13
        objs.append(K.box((0, y, .455), (1.8, .1, .035), '#8c5d38', 'slat'))
    for k in range(3):   # back slats
        t = .25 + k * .22
        objs.append(K.beam((-.9, .27 + .07 * t * 2, .5 + .34 * t), (.9, .27 + .07 * t * 2, .5 + .34 * t), .035, .09, '#8c5d38', 'bslat'))
    return objs


def pedalo():
    objs = []
    # two pontoon floats joined by a deck: the classic lake pedal boat; white hull, a coloured seat shell
    for s in (-1, 1):
        f = K.cylinder((0, 0, 0), .32, 2.5, '#eef0f1', seg=8, name='float')
        f.rotation_euler = (math.pi / 2, 0, 0); f.location = (s * .52, 1.25, .05)
        K.bevel(f, .05)
        objs.append(f)
    objs.append(K.box((0, -.1, .36), (1.5, 1.9, .14), '#e6e8ea', 'deck'))
    objs.append(K.box((0, .35, .58), (1.2, .55, .3), '#d8453b', 'seat'))
    objs.append(K.box((0, .62, .86), (1.2, .12, .55), '#d8453b', 'back'))
    objs.append(K.box((0, -.85, .5), (1.4, .35, .14), '#2c7fb8', 'bow'))
    objs.append(K.cylinder((0, .3, .4), .18, .18, '#3a3d40', seg=8, name='wheel'))
    return objs


def jetty():
    objs = []
    L, W, z = 12.0, 2.4, .6
    for k in range(int(L / .5)):
        y = .25 + k * .5
        c = shade('#8e6b48', .9 + .2 * hsh(k))
        objs.append(K.box((0, y, z), (W, .44, .08), c, 'plank'))
    for y in (.4, 4.2, 8.0, 11.8):
        for s in (-1, 1):
            objs.append(K.cylinder((s * (W / 2 - .1), y, -1.4), .12, z + 1.4 + .55, '#5a4632', seg=6, name='pile'))
    for s in (-1, 1):   # a handrail on the outer half
        objs.append(K.beam((s * (W / 2 - .05), 4.0, z + 1.0), (s * (W / 2 - .05), L, z + 1.0), .07, .07, '#6b513a', 'rail'))
    objs.append(K.box((0, -.5, .3), (W, 1.2, .6), '#8f8a80', 'abutment'))
    return objs


def parasol():
    objs = []
    objs.append(K.cylinder((0, 0, 0), .04, 2.45, '#d8d4cc', seg=6, name='pole'))
    objs.append(K.cylinder((0, 0, 2.05), 1.6, .5, '#efe7d4', seg=8, r_top=.05, name='canopy'))
    objs.append(K.cylinder((0, 0, 1.98), 1.62, .1, '#a93a2c', seg=8, name='valance'))
    objs.append(K.cylinder((0, 0, 0), .4, .74, '#3a3b3d', seg=8, r_top=.4, name='table'))
    objs.append(K.cylinder((0, 0, .72), .42, .03, '#d9d4c8', seg=8, name='top'))
    for k in range(4):
        a = k * math.pi / 2 + .3; x, y = math.cos(a) * .75, math.sin(a) * .75
        objs.append(K.box((x, y, .45), (.42, .42, .05), '#3c3e40', 'seat'))
        bx, by = math.cos(a) * .95, math.sin(a) * .95
        b = K.box((bx, by, .7), (.06, .42, .45), '#3c3e40', 'back'); b.rotation_euler = (0, 0, a); objs.append(b)
        for dx, dy in ((-.17, -.17), (.17, -.17), (-.17, .17), (.17, .17)):
            objs.append(K.beam((x + dx, y + dy, 0), (x + dx, y + dy, .45), .03, .03, '#3c3e40', 'cleg'))
    return objs


# ---------------------------------------------------------------- the Westerberg
def echo():
    o = K.box((0, 0, 1.0), (1.15, .8, 2.1), SANDSTONE, 'block')
    K.subdivide(o, 2, simple=True); K.displace(o, .08, .6, seed=5)
    def f(co, n):
        b = K.rgb(SANDSTONE)
        band = .93 + .07 * math.sin(co.z * 7.0 + math.sin(co.x * 3) * .6)
        moss = .82 if co.z < .35 else 1
        top = 1.06 if n.z > .7 else 1
        return (b[0] * band * moss * top, b[1] * band * top, b[2] * band * moss * top * .97)
    K.tint_by(o, f); K.dirt(o, .4)
    return [o]


def quarry():
    o = K.box((0, 0, 4.5), (20, 3.0, 9.0), LIMESTONE, 'face')
    K.subdivide(o, 4, simple=True); K.displace(o, .55, 2.2, seed=11)
    for v in o.data.vertices:   # the bedding: the face steps back a little bed by bed, the top weathers round
        bed = math.floor(v.co.z / .7)
        v.co.y += (hsh(bed) - .5) * .35 + max(0, v.co.z - 8.0) * .5
        if v.co.z < .1: v.co.z = -.4
    def f(co, n):
        b = K.rgb(LIMESTONE)
        bed = math.floor(co.z / .7)
        k = .86 + .2 * hsh(bed, 3)
        if n.z > .6: return (.42, .48, .30) if co.z > 7.5 else (b[0] * .95, b[1] * .95, b[2] * .9)   # grass on the rim
        stain = .85 if math.sin(co.x * 1.3 + co.z * .4) > .7 else 1
        return (b[0] * k * stain, b[1] * k * stain, b[2] * k * stain * .97)
    K.tint_by(o, f); K.dirt(o, .5)
    return [o]


def regenwald():
    objs = []
    W, Dp, eave, ridge = 25.5, 31.2, 8.5, 21.0
    objs.append(K.box((0, 0, .45), (W + .6, Dp + .6, .9), '#b9b5ad', 'plinth'))
    glass, frame = '#9fbcc0', '#eef1f2'
    # the walls: glazing with a mullion grid
    for s in (-1, 1):
        objs.append(K.box((s * W / 2, 0, eave / 2 + .9), (.12, Dp, eave - .9), glass, 'gwall'))
        objs.append(K.box((0, s * Dp / 2, eave / 2 + .9), (W, .12, eave - .9), glass, 'gwall'))
    for s in (-1, 1):
        n = 12
        for k in range(n + 1):
            y = -Dp / 2 + Dp * k / n
            objs.append(K.beam((s * (W / 2 + .05), y, .9), (s * (W / 2 + .05), y, eave), .18, .18, frame, 'mull'))
        for z in (3.4, 6.0, eave):
            objs.append(K.beam((s * (W / 2 + .05), -Dp / 2, z), (s * (W / 2 + .05), Dp / 2, z), .18, .18, frame, 'tran'))
    # the gable ends: triangles of glass, mullions up to the roof line
    for s in (-1, 1):
        y = s * Dp / 2
        tri = K.from_pydata([(-W / 2, y, eave), (W / 2, y, eave), (0, y, ridge)], [(0, 1, 2)], glass, 'gable')
        objs.append(tri)
        n = 8
        for k in range(n + 1):
            x = -W / 2 + W * k / n
            top = eave + (ridge - eave) * (1 - abs(x) / (W / 2))
            objs.append(K.beam((x, y + s * .06, .9), (x, y + s * .06, top), .16, .16, frame, 'gmull'))
        for z in (3.4, 6.0):
            objs.append(K.beam((-W / 2, y + s * .06, z), (W / 2, y + s * .06, z), .16, .16, frame, 'gtran'))
    # the roof: two glazed planes on rafters
    for s in (-1, 1):
        a = (s * W / 2, -Dp / 2, eave); b = (s * W / 2, Dp / 2, eave); c = (0, Dp / 2, ridge); d = (0, -Dp / 2, ridge)
        objs.append(K.from_pydata([a, b, c, d], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], '#b4cdd0', 'roof'))
        n = 12
        for k in range(n + 1):
            y = -Dp / 2 + Dp * k / n
            objs.append(K.beam((s * W / 2, y, eave + .1), (0, y, ridge + .1), .2, .2, frame, 'raft'))
        for f in (.33, .66):
            objs.append(K.beam((s * W / 2 * (1 - f), -Dp / 2, eave + (ridge - eave) * f + .1), (s * W / 2 * (1 - f), Dp / 2, eave + (ridge - eave) * f + .1), .16, .16, frame, 'purlin'))
    objs.append(K.beam((0, -Dp / 2, ridge + .15), (0, Dp / 2, ridge + .15), .35, .35, frame, 'ridge'))
    # the green inside, seen through the glass: palm crowns pressing against it
    rnd = random.Random(3)
    for i in range(9):
        x, y = rnd.uniform(-W / 2 + 3, W / 2 - 3), rnd.uniform(-Dp / 2 + 3, Dp / 2 - 3)
        h = rnd.uniform(9, 16)
        objs.append(K.sphere((x, y, h), rnd.uniform(2.5, 3.8), rnd.choice(['#3f6b3a', '#4f7c3f', '#36602f']), sub=1, scale=(1, 1, .6), name='crown'))
    return objs


# ---------------------------------------------------------------- along the stick
def watertower():
    objs = []
    S, shaft, tank_top, peak = 14.2, 25.6, 31.0, 38.6
    o = K.box((0, 0, shaft / 2), (S, S, shaft), BRICK, 'shaft')
    objs.append(o)
    objs.append(K.box((0, 0, .6), (S + .5, S + .5, 1.2), '#7f7a72', 'plinth'))
    for s in (-1, 1):   # pilaster strips at the corners and the middle of each face, a corbel frieze under the tank
        for t in (-1, 0, 1):
            objs.append(K.box((s * (S / 2 + .12), t * (S / 2 - .55), shaft / 2), (.3, 1.1, shaft), '#8c4130', 'pil'))
            objs.append(K.box((t * (S / 2 - .55), s * (S / 2 + .12), shaft / 2), (1.1, .3, shaft), '#8c4130', 'pil'))
    # tall arched windows between the strips (dark recesses), two per bay, three tiers
    for face in range(4):
        a = face * math.pi / 2
        nx, ny = math.cos(a), math.sin(a); tx, ty = -ny, nx
        for bay in (-1, 1):
            u = bay * S / 4
            for z0 in (4.0, 11.5, 19.0):
                c = (nx * (S / 2 + .02) + tx * u, ny * (S / 2 + .02) + ty * u, z0 + 2.2)
                w = K.box(c, (abs(tx) * 1.3 + abs(nx) * .1, abs(ty) * 1.3 + abs(ny) * .1, 4.4), '#2c2a2b', 'win')
                objs.append(w)
                ac = (c[0], c[1], z0 + 4.4)
                objs.append(K.box(ac, (abs(tx) * 1.6 + abs(nx) * .14, abs(ty) * 1.6 + abs(ny) * .14, .35), '#d9cfbd', 'lintel'))
    objs.append(K.box((0, 0, shaft + .4), (S + 1.0, S + 1.0, .8), '#d9cfbd', 'cornice'))
    # the tank storey: plastered, a band of small windows
    objs.append(K.box((0, 0, (shaft + 1.0 + tank_top) / 2), (S + .6, S + .6, tank_top - shaft - .6), '#d6ccba', 'tank'))
    for face in range(4):
        a = face * math.pi / 2; nx, ny = math.cos(a), math.sin(a); tx, ty = -ny, nx
        for k in range(-2, 3):
            c = (nx * (S / 2 + .32) + tx * k * 2.6, ny * (S / 2 + .32) + ty * k * 2.6, shaft + 2.8)
            objs.append(K.box(c, (abs(tx) * .9 + abs(nx) * .1, abs(ty) * .9 + abs(ny) * .1, 1.4), '#2c2a2b', 'twin'))
    objs.append(K.box((0, 0, tank_top + .25), (S + 1.6, S + 1.6, .5), '#c9bfae', 'eaves'))
    # the slate pyramid and its lantern
    h = S / 2 + .8
    verts = [(-h, -h, tank_top + .5), (h, -h, tank_top + .5), (h, h, tank_top + .5), (-h, h, tank_top + .5), (0, 0, peak - 2.2)]
    objs.append(K.from_pydata(verts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], SLATE, 'roof'))
    objs.append(K.box((0, 0, peak - 2.6), (1.4, 1.4, 1.4), '#5f7f74', 'lantern'))
    objs.append(K.cylinder((0, 0, peak - 1.9), .12, 1.9, '#3b3d40', seg=6, name='finial'))
    for o_ in objs:
        if o_.name.startswith(('shaft', 'pil')):
            K.tint_by(o_, lambda co, n: shade(BRICK, .9 + .14 * hsh(math.floor(co.z / .45), math.floor((co.x + co.y) / .9))))
    return objs


def campanile():
    objs = []
    H = 22.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(K.box((sx * 1.3, sy * 1.3, H / 2), (.55, .55, H), '#b9b3a7', 'pier'))
    for z in (6.0, 12.0, 16.5, H):
        objs.append(K.box((0, 0, z), (3.3, 3.3, .45), '#a9a397', 'ring'))
    for z in (13.2, 15.2):
        objs.append(K.cylinder((0, 0, z), .55, .9, '#6d5a3b', seg=10, r_top=.32, name='bell'))
    objs.append(K.beam((0, 0, H), (0, 0, H + 3.2), .16, .16, '#3b3d40', 'cross'))
    objs.append(K.beam((-.8, 0, H + 2.2), (.8, 0, H + 2.2), .16, .16, '#3b3d40', 'crossbar'))
    objs.append(K.box((0, 0, .3), (3.6, 3.6, .6), '#8f8a80', 'base'))
    return objs


def chimney():
    objs = []
    H = 60.0
    o = K.lathe((0, 0, 0), [(3.2, 0), (3.0, 4), (2.2, H * .55), (1.75, H - 2.5), (1.95, H - 2.0), (1.95, H - .4), (1.7, H)], '#a8a49b', seg=16, name='stack')
    K.tint_by(o, lambda co, n: (.38, .37, .36) if co.z > H - 2.2 else shade('#a8a49b', .92 + .1 * hsh(math.floor(co.z / 2.5))))
    objs.append(o)
    objs.append(K.cylinder((0, 0, 0), 4.0, 1.0, '#8d8a83', seg=12, name='foot'))
    for z in (18.0, 36.0, H - 3.5):   # service platforms
        objs.append(K.cylinder((0, 0, z), 3.0 - z / H * 1.0 + .5, .2, '#5c5f63', seg=12, name='platform'))
    return objs


def megalith():
    objs = []
    rnd = random.Random(23)
    granite = ['#8e8880', '#9a9086', '#857f78', '#a39a8e']
    def boulder(c, size, tilt=0.0, name='stone'):
        o = K.sphere(c, 1.0, rnd.choice(granite), sub=2, scale=size, name=name)
        K.displace(o, .12, .7, seed=rnd.randint(0, 99))
        o.rotation_euler = (tilt, rnd.uniform(-.2, .2), rnd.uniform(-.4, .4))
        K.tint_by(o, lambda co, n, b=K.rgb(rnd.choice(granite)): (b[0] * (.9 if n.z < 0 else 1.0), b[1] * (.95 if n.z > .5 else 1), b[2] * .98))
        return o
    # the chamber: side stones along both long walls, about 10 m from south-west (−Y) to north-east (+Y), 2.5 m wide
    for k in range(6):
        y = -4.4 + k * 1.75
        if k >= 5: continue   # (the north-east end is gone)
        for s in (-1, 1):
            if k == 4 and s > 0: continue
            objs.append(boulder((s * 1.45, y, .35), (.55, .85, .8), tilt=s * .12, name='side'))
    objs.append(boulder((0, -5.3, .3), (1.0, .5, .7), name='end'))
    # capstones: three still on the south-west half, one slid off to the side, one tipped in the middle
    for y, z, tilt in ((-3.9, 1.15, .05), (-2.0, 1.2, -.06), (-.1, 1.0, .18)):
        objs.append(boulder((0, y, z), (1.75, 1.0, .55), tilt=tilt, name='cap'))
    objs.append(boulder((2.6, 2.0, .3), (1.5, .95, .5), tilt=.4, name='fallen'))
    objs.append(boulder((-.4, 2.6, .25), (1.2, .8, .45), tilt=-.5, name='fallen'))
    # the low mound round it, grassed
    m = K.sphere((0, -1.0, -.25), 1.0, '#6d7b45', sub=3, scale=(3.3, 6.2, .6), name='mound')
    K.tint_by(m, lambda co, n: (.40, .46, .26) if n.z > .5 else (.45, .42, .30))
    objs.append(m)
    for o in objs:   # (their turns into the mesh; nothing deeper than 1 m into the ground)
        o.data.transform(o.matrix_basis); o.matrix_basis.identity()
        for v in o.data.vertices: v.co.z = max(v.co.z, -1.0)
    return objs


def main():
    K.reset()
    assets = {
        'os_ends_reeds': reeds(), 'os_ends_bench': bench(), 'os_ends_pedalo': pedalo(), 'os_ends_jetty': jetty(),
        'os_ends_parasol': parasol(), 'os_ends_echo': echo(), 'os_ends_quarry': quarry(), 'os_ends_regenwald': regenwald(),
        'os_ends_watertower': watertower(), 'os_ends_campanile': campanile(), 'os_ends_chimney': chimney(),
        'os_ends_megalith': megalith(),
    }
    K.export('models/osnabrueck/ends.json', assets, lods=(1.0, .4, .12), scale=50,
             note='Osnabrück · ends (work package D): tools/blender/osnabrueck/ends.py')


if __name__ == '__main__':
    main()
