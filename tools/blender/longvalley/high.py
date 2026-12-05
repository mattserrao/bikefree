"""Long Valley — the HIGH COUNTRY's Blender kit (models/longvalley/high.json), built with kitlib:

  lv_portal   a Sky Bridge's stone tower (Pont de la Caille style): two square granite piers, a round arch over the road,
              a crenellated parapet and the cable saddles; authored from the deck (z 0) up, x across the road, y along it
  lv_anchor   a cable anchorage block (granite, the cable's eye on its face)
  lv_sign     a hairpin sign (Alpe d'Huez style): two posts, a white panel with a blue border (the number is drawn at run
              time); its face toward −Y (the road)
  lv_kom      the KOM banner: two lattice posts and a white banner with red polka dots across a 8.5 m road
  lv_fort     the hill fort's ruin: broken curtain walls on a pentagon, a round keep open to the sky, the gate
  lv_pine     a Huangshan pine: a leaning trunk, flat windswept pads (about 10 m tall)

    <python with the bpy 5.0 module> tools/blender/longvalley/high.py   (or: blender --background --python …)
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
from mathutils import Vector

GRANITE = '#9a958c'
GRANITE_D = '#7d7870'


def stone_tint(base, var=.08, seed=0):
    b = K.rgb(base)
    def f(co, n):
        # coursed stone: rows 0.6 m, blocks 1.1 m, each block its own shade
        row = math.floor(co.z / .6)
        blk = math.floor((co.x + co.y) / 1.1 + (row % 2) * .5)
        h = (math.sin(row * 12.9 + blk * 78.2 + seed) * 43758.5) % 1
        k = 1 - var + 2 * var * h
        streak = .9 if (n.z < .2 and (math.sin(co.x * 3.1 + co.y * 2.3) > .85)) else 1
        return (b[0] * k * streak, b[1] * k * streak, b[2] * k * streak)
    return f


def portal():
    objs = []
    W = 14.7       # pier centres (opening 11.5 m: the 8.5 m road and a metre and a half each side)
    H = 31.0       # to the parapet's top
    for s in (-1, 1):
        x = s * W / 2
        p = K.box((x, 0, H / 2 - 4), (3.2, 3.6, H + 8), GRANITE, 'pier')   # (8 m below the deck: the legs carry on in the JS)
        K.subdivide(p, 3, simple=True); K.displace(p, .07, 1.2, seed=3 + s)
        K.tint_by(p, stone_tint(GRANITE, seed=s)); K.dirt(p, .5); objs.append(p)
        # a plinth band at the deck and a string course under the arch's spring
        for z, hh in ((0.0, 1.2), (12.0, .5), (H - 3.0, .6)):
            b = K.box((x, 0, z + hh / 2), (3.7, 4.1, hh), GRANITE_D, 'band'); objs.append(b)
        # the saddle on top: a dark iron shoe for the main cable
        sd = K.box((x + s * .2, 0, H + .5), (1.2, 2.4, 1.0), '#3b3d40', 'saddle'); objs.append(sd)
        # a lantern bracket on the road side
        lb = K.box((x - s * 1.75, -1.9, 4.5), (.25, .25, 1.0), '#2c2d2f', 'lamp'); objs.append(lb)
        lg = K.box((x - s * 1.75, -1.9, 5.2), (.45, .45, .5), '#f0d9a0', 'lampglass'); objs.append(lg)
    # the arch over the road: a ring of voussoirs from spring (z 12.5) to crown, filled to the parapet
    R = W / 2 - 1.6; zc = 12.5
    verts, faces = [], []
    n = 18
    for i in range(n + 1):
        a = math.pi * i / n
        x = -math.cos(a) * R; z = zc + math.sin(a) * R * .55
        for y in (-1.6, 1.6):
            verts.append((x, y, z)); verts.append((x, y, H - 3.0))
    for i in range(n):
        a = 4 * i; b = 4 * (i + 1)
        faces.append((a, b, b + 1, a + 1))          # the face toward −y
        faces.append((a + 3, b + 3, b + 2, a + 2))  # toward +y
        faces.append((a + 2, b + 2, b, a))          # the soffit (under the arch)
    spandrel = K.from_pydata(verts, faces, GRANITE, 'spandrel')
    K.subdivide(spandrel, 2, simple=True); K.displace(spandrel, .05, 1.0, seed=9)
    K.tint_by(spandrel, stone_tint(GRANITE, seed=7)); K.dirt(spandrel, .4); objs.append(spandrel)
    # the arch's voussoir ring, a shade darker, standing proud
    for i in range(n):
        a0 = math.pi * i / n; a1 = math.pi * (i + 1) / n
        p0 = Vector((-math.cos(a0) * R, 0, zc + math.sin(a0) * R * .55)); p1 = Vector((-math.cos(a1) * R, 0, zc + math.sin(a1) * R * .55))
        v = K.beam(p0, p1, 3.5, .9, GRANITE_D, 'vous'); objs.append(v)
    # the parapet: a string course, then merlons (crenellations) across the top
    pc = K.box((0, 0, H - 2.6), (W + 3.6, 4.0, .8), GRANITE_D, 'course'); objs.append(pc)
    pw = K.box((0, 0, H - 1.6), (W + 3.2, 3.4, 1.4), GRANITE, 'parapet'); K.tint_by(pw, stone_tint(GRANITE, seed=11)); objs.append(pw)
    for i in range(9):
        x = -W / 2 - 1.3 + i * (W + 2.6) / 8
        m = K.box((x, 0, H - .4), (1.1, 3.4, 1.4), GRANITE, 'merlon'); K.tint_by(m, stone_tint(GRANITE, seed=i)); objs.append(m)
    return objs


def anchor():
    a = K.box((0, 0, 1.5), (4.5, 6, 7), GRANITE, 'anchor')
    K.subdivide(a, 2, simple=True); K.displace(a, .1, 1.2, seed=5); K.tint_by(a, stone_tint(GRANITE_D, seed=3)); K.dirt(a, .5)
    eye = K.box((0, -3.05, 4.4), (1.2, .3, 1.2), '#3b3d40', 'eye')
    return [a, eye]


def sign():
    objs = []
    for s in (-1, 1):
        objs.append(K.cylinder((s * .55, 0, -.4), .05, 2.6, '#8c9196', seg=8, name='post'))
    objs.append(K.box((0, -.07, 1.75), (1.5, .06, 1.05), '#1f4e9c', 'border'))
    objs.append(K.box((0, -.1, 1.75), (1.38, .02, .93), '#f2f2ee', 'panel'))
    objs.append(K.box((0, -.11, 2.08), (1.38, .02, .22), '#1f4e9c', 'band'))   # (the band across the top: "VIRAGE")
    return objs


def kom():
    objs = []
    span = 13.0
    for s in (-1, 1):
        x = s * span / 2
        for dx in (-.25, .25):
            for dy in (-.25, .25):
                objs.append(K.cylinder((x + dx, dy, -.3), .05, 7.6, '#d9d9d6', seg=6, name='leg'))
        for z in range(0, 7):
            objs.append(K.beam((x - .25, -.25, z + .1), (x + .25, .25, z + .9), .04, .04, '#d9d9d6', 'lace'))
            objs.append(K.beam((x + .25, -.25, z + .1), (x - .25, .25, z + .9), .04, .04, '#d9d9d6', 'lace'))
    # the banner: a grid fine enough for the dots (red on white), both faces
    nx, nz = 96, 12
    x0, x1, z0, z1 = -span / 2 + .3, span / 2 - .3, 5.4, 7.0
    verts, faces = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; z = z0 + (z1 - z0) * j / nz
            sag = -.12 * math.sin(math.pi * i / nx) * (1 - j / nz)
            verts.append((x, 0, z + sag))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    b = K.from_pydata(verts, faces, '#ffffff', 'banner')
    white, red = K.rgb('#f4f2ee'), K.rgb('#d0202a')
    def dots(co, n):
        u = (co.x - x0) / .5; v = (co.z - z0) / .4
        r = (v % 2 >= 1)
        cu = math.floor(u + (.5 if r else 0)) + .5 - (.5 if r else 0); cv = math.floor(v) + .5
        d = math.hypot(u - cu, v - cv)
        return red if d < .28 else white
    K.tint_by(b, dots)
    s = b.modifiers.new('sol', 'SOLIDIFY'); s.thickness = .03; K._apply(b)
    objs.append(b)
    return objs


def fort_tint(seed):
    """[pass 2] The fort read as plain grey at 70 m: big courses (1.7 m blocks in 0.85 m rows, each its own grey, some pale where a face
    was broken fresh, some dark and sooty), a wet-dark foot, lichen blotches (ochre, grey-green) in patches of a few metres."""
    base = K.rgb(GRANITE)
    def f(co, n):
        row = math.floor(co.z / .85); blk = math.floor((co.x + co.y) / 1.7 + (row % 2) * .5)
        h = (math.sin(row * 12.9 + blk * 78.2 + seed) * 43758.5) % 1
        k = .72 + .55 * h
        if h > .9: k *= 1.18       # a fresh-broken pale block
        if h < .1: k *= .72        # sooty
        patch = (math.sin(co.x * .55 + seed) * math.sin(co.y * .47 + co.z * .3) + 1) / 2
        c = [b * k for b in base]
        if patch > .72: c = [c[0] * .8 + .56 * .2, c[1] * .8 + .6 * .2, c[2] * .8 + .35 * .2]   # grey-green lichen
        elif patch < .12: c = [c[0] * .8 + .62 * .2, c[1] * .8 + .5 * .2, c[2] * .8 + .2 * .2]   # ochre
        if co.z < 1.2: c = [x * .8 for x in c]
        return tuple(c)
    return f


def fort():
    random.seed(7)
    objs = []
    # the curtain wall on a pentagon (≈ 55 × 40 m), broken to uneven heights, 2 m thick
    ring = [(-26, -16), (18, -20), (28, 4), (6, 22), (-24, 14)]
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        L = math.dist(a, b); n = max(2, int(L / 3.2))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            if i == 0 and .42 < t0 < .58: continue   # the gate's gap
            h = 4 + 5 * abs(math.sin(k * 1.7 + i * 2.3)) + 2 * random.random()
            if random.random() < .12: h = 1.2
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            w = K.beam((p0[0], p0[1], -2 + h / 2), (p1[0], p1[1], -2 + h / 2), 2.1, h + 4, GRANITE, 'curtain')
            objs.append(w)
        # a corner turret's stump
        t = K.cylinder((a[0], a[1], -2), 3.4, 6 + 4 * random.random(), GRANITE, seg=14, name='turret'); objs.append(t)
    # the gate: two jambs and a round arch (standing), on the south wall's gap
    gx, gy = (ring[0][0] + ring[1][0]) / 2, (ring[0][1] + ring[1][1]) / 2
    for s in (-1, 1):
        objs.append(K.box((gx + s * 2.6, gy, 2.5), (1.6, 2.6, 9), GRANITE, 'jamb'))
    for i in range(8):
        a0 = math.pi * i / 8; a1 = math.pi * (i + 1) / 8
        objs.append(K.beam((gx - math.cos(a0) * 2.2, gy, 5 + math.sin(a0) * 2), (gx - math.cos(a1) * 2.2, gy, 5 + math.sin(a1) * 2), 2.6, .8, GRANITE_D, 'gatearch'))
    # the keep: a round tower 9 m across, its top broken (a lathe with a ragged rim), open inside
    seg = 28; verts = []; faces = []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        top = 16 + 6 * max(0, math.sin(a * 1.0 + .6)) + 2.5 * math.sin(a * 5) ** 2
        for r in (4.6, 3.3):
            verts.append((10 + r * math.cos(a), 4 + r * math.sin(a), -2)); verts.append((10 + r * math.cos(a), 4 + r * math.sin(a), top - (0 if r > 4 else .4)))
    for k in range(seg):
        a = 4 * k; b = 4 * ((k + 1) % seg)
        faces += [(a, b, b + 1, a + 1), (a + 3, b + 3, b + 2, a + 2), (a + 1, b + 1, b + 3, a + 3)]
    keep = K.from_pydata(verts, faces, GRANITE, 'keep')
    objs.append(keep)
    # arrow slits (dark)
    for k in range(5):
        a = 2 * math.pi * (k / 5 + .1)
        objs.append(K.box((10 + 4.65 * math.cos(a), 4 + 4.65 * math.sin(a), 6 + (k % 2) * 4), (.35, .35, 1.6), '#2a2826', 'slit'))
    # stones fallen at the walls' feet
    for k in range(30):
        x = random.uniform(-28, 28); y = random.uniform(-22, 22)
        objs.append(K.sphere((x, y, -.2), .6 + random.random() * .7, GRANITE_D, sub=1, scale=(1.3, 1, .6), name='rubble'))
    for o in objs:
        if o.name.startswith(('curtain', 'turret', 'keep', 'jamb')):
            K.subdivide(o, 1 if o.name.startswith('curtain') else 2, simple=True); K.displace(o, .12, 1.4, seed=hash(o.name) % 50)
            K.tint_by(o, fort_tint(len(o.name)))
            K.dirt(o, .55)
        if o.name.startswith('curtain') or o.name.startswith('keep'):
            # ivy and moss low on the walls
            me = o.data; col = me.color_attributes.get('Col')
            if col is not None:
                for v in me.vertices:
                    z = (o.matrix_world @ v.co).z
                    m = max(0, min(1, (3 - z) / 4)) * (.5 + .5 * math.sin(v.co.x * 1.3 + v.co.y * .7))
                    c = col.data[v.index].color
                    col.data[v.index].color = (c[0] * (1 - m) + .27 * m, c[1] * (1 - m) + .36 * m, c[2] * (1 - m) + .2 * m, 1)
    return objs


def pine():
    random.seed(3)
    objs = []
    trunk = K.cylinder((0, 0, -.5), .32, 7.5, '#5a4636', seg=6, r_top=.12, name='trunk')
    for v in trunk.data.vertices: v.co.x += (v.co.z + .5) ** 1.6 * .05   # the lean, downwind
    objs.append(trunk)
    pads = [(1.4, 0, 4.2, 2.6), (-1.0, .4, 5.4, 2.2), (2.6, -.3, 6.4, 2.9), (.4, .6, 7.4, 2.4), (3.6, .2, 7.6, 1.6)]
    for x, y, z, r in pads:
        p = K.cylinder((x, y, z), r, .9, '#2f4a33', seg=7, r_top=r * .75, name='pad')
        for v in p.data.vertices: v.co.y *= .7
        K.tint_by(p, lambda co, n: (.17, .27, .18) if n.z < .5 else (.22, .34, .22))
        objs.append(p)
        objs.append(K.beam((0 + (z / 7.5) ** 1.6 * .05 * 10, 0, z - .2), (x, y, z), .14, .14, '#5a4636', 'limb'))
    return objs


if __name__ == '__main__':
    K.reset()
    assets = {'lv_portal': portal(), 'lv_anchor': anchor(), 'lv_sign': sign(), 'lv_kom': kom(), 'lv_fort': fort(), 'lv_pine': pine()}
    K.export('models/longvalley/high.json', assets, lods=(1.0, .35, .1), note='Long Valley high country (tools/blender/longvalley/high.py)',
             granite_as={'lv_fort': 'lichen', 'lv_portal': 'ashlar', 'lv_anchor': 'ashlar'})
