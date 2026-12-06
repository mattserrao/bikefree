"""Long Valley — the coast's Blender kit (models/longvalley/coast.json): the Phare des Brumes and its keeper's house,
five Breton fishing boats, three granite sea stacks, a market stall. Built with kitlib (Z up, metres; origin at each
model's foot: the tower's base centre on its terrace, a boat's waterline centre with its bow to +Y, a stack's foot).

    <bpy python> tools/blender/longvalley/coast.py      (the Blender Python module: see kitlib.py)

The landmarks merge the static assets into their one solid draw (js/world/toolbox/landmarks/longvalley/coast.js); the
boats are their own meshes (they bob) and carry a -lod1.
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
from mathutils import Vector, noise

GRANITE = '#9a958c'
GRANITE_D = '#7f7a72'
LIME = '#e8e1d2'
SLATE = '#4b5560'
RED = '#a8322a'
IRON = '#2c2f33'
DOOR_BLUE = '#2f5f8a'
GLASS_DARK = '#3a4650'


def hexmix(a, b, t):
    A, B = K.rgb(a), K.rgb(b)
    return tuple(A[i] + (B[i] - A[i]) * t for i in range(3))


def stone_tint(o, base=GRANITE, var=0.10, lichen=0.0, seed=0.0):
    """Granite: blotchy grey, a little lichen (ochre/yellow-green) on the up-facing parts."""
    b = K.rgb(base)
    def fn(co, n):
        v = noise.noise(Vector((co.x * .45 + seed, co.y * .45, co.z * .45))) * var
        c = [max(0, min(1, b[i] * (1 + v))) for i in range(3)]
        if lichen:
            l = max(0.0, noise.noise(Vector((co.x * .18, co.y * .18 + seed, co.z * .18 + 3.1))) - 0.1) * lichen * max(0.2, n.z + .4)
            lc = K.rgb('#b59a4a') if (int(co.x * 7 + co.z * 3) % 3) else K.rgb('#8f9a5a')
            c = [c[i] + (lc[i] - c[i]) * min(.8, l) for i in range(3)]
        return c
    K.tint_by(o, fn)


def gable_roof(cx, cy, z0, L, W, rise, tint, over=0.4, axis='x', name='roof'):
    """A gable roof over a box L long (along axis) and W wide: two slopes and nothing under (the walls close it)."""
    hl, hw = L / 2 + over, W / 2 + over
    if axis == 'x':
        P = lambda a, b, z: (cx + a, cy + b, z)
    else:
        P = lambda a, b, z: (cx + b, cy + a, z)
    v = [P(-hl, -hw, z0 - over * rise / (W / 2)), P(hl, -hw, z0 - over * rise / (W / 2)), P(hl, 0, z0 + rise), P(-hl, 0, z0 + rise),
         P(-hl, hw, z0 - over * rise / (W / 2)), P(hl, hw, z0 - over * rise / (W / 2))]
    # a slab: the top faces and a thin underside so it reads from below
    t = 0.18
    v += [(x, y, z - t) for x, y, z in v]
    f = [(0, 1, 2, 3), (3, 2, 5, 4), (9, 8, 7, 6), (10, 11, 8, 9), (0, 6, 7, 1), (4, 5, 11, 10)]
    if axis != 'x':
        f = [tuple(reversed(q)) for q in f]
    return K.from_pydata(v, f, tint, name)


def gable_ends(cx, cy, z0, L, W, rise, tint, axis='x'):
    """The two triangular gable walls."""
    out = []
    for s in (-1, 1):
        if axis == 'x':
            v = [(cx + s * L / 2, cy - W / 2, z0), (cx + s * L / 2, cy + W / 2, z0), (cx + s * L / 2, cy, z0 + rise)]
            f = [(0, 1, 2)] if s > 0 else [(2, 1, 0)]
        else:
            v = [(cx - W / 2, cy + s * L / 2, z0), (cx + W / 2, cy + s * L / 2, z0), (cx, cy + s * L / 2, z0 + rise)]
            f = [(2, 1, 0)] if s > 0 else [(0, 1, 2)]
        out.append(K.from_pydata(v, f, tint, 'gable'))
    return out


def house(cx, cy, L, W, H, rise, axis='x', door_side=-1, wins=3, chimney=True):
    """A Breton lime-washed house: granite quoins and lintels, slate roof, granite chimneys at the gables."""
    objs = []
    sx, sy = (L, W) if axis == 'x' else (W, L)
    walls = K.box((cx, cy, H / 2 - .5), (sx, sy, H + 1), LIME, 'walls'); objs.append(walls)
    objs += gable_ends(cx, cy, H, L, W, rise, LIME, axis)
    objs.append(gable_roof(cx, cy, H, L, W, rise, SLATE, axis=axis))
    # quoins (alternating long and short granite blocks at the corners)
    for a in (-1, 1):
        for b in (-1, 1):
            px, py = cx + a * sx / 2, cy + b * sy / 2
            for k in range(int(H / .5)):
                lx = .55 if k % 2 else .3; ly = .3 if k % 2 else .55
                objs.append(K.box((px - a * lx / 2 + a * .03, py - b * ly / 2 + b * .03, k * .5 + .25), (lx, ly, .48), GRANITE, 'quoin'))
    # a granite plinth course
    objs.append(K.box((cx, cy, .2), (sx + .12, sy + .12, .4), GRANITE_D, 'plinth'))
    # windows and a door on the long sides
    for side in (-1, 1):
        for k in range(wins):
            t = (k + .5) / wins - .5
            if axis == 'x':
                px, py, ww, dd = cx + t * L * .8, cy + side * sy / 2, 1.0, .12
                size = (ww, dd, 1.3)
                lint = (ww + .5, dd + .08, .28)
            else:
                px, py, ww, dd = cx + side * sx / 2, cy + t * L * .8, 1.0, .12
                size = (dd, ww, 1.3)
                lint = (dd + .08, ww + .5, .28)
            is_door = side == door_side and k == wins // 2
            if is_door:
                dz = 1.1
                objs.append(K.box((px, py, dz), (size[0], size[1], 2.2) if axis != 'x' else (1.05, dd, 2.2), DOOR_BLUE, 'door'))
                objs.append(K.box((px, py, 2.35), lint, GRANITE, 'lintel'))
            else:
                for fz in ([1.6, 1.6 + H * .5] if H > 5 else [1.7]):
                    if fz + .8 > H - .2: continue
                    objs.append(K.box((px, py, fz), size, GLASS_DARK, 'win'))
                    objs.append(K.box((px, py, fz + .78), lint, GRANITE, 'lintel'))
                    objs.append(K.box((px, py, fz - .7), (lint[0], lint[1], .14), GRANITE, 'sill'))
                    # shutters (blue), either side
                    for s2 in (-1, 1):
                        if axis == 'x':
                            objs.append(K.box((px + s2 * .78, py + side * .04, fz), (.5, .08, 1.3), DOOR_BLUE, 'shutter'))
                        else:
                            objs.append(K.box((px + side * .04, py + s2 * .78, fz), (.08, .5, 1.3), DOOR_BLUE, 'shutter'))
    if chimney:
        for s in (-1, 1):
            if axis == 'x':
                objs.append(K.box((cx + s * (L / 2 - .3), cy, H + rise * .6), (.7, 1.0, rise * 1.3 + 1.0), GRANITE, 'chimney'))
            else:
                objs.append(K.box((cx, cy + s * (L / 2 - .3), H + rise * .6), (1.0, .7, rise * 1.3 + 1.0), GRANITE, 'chimney'))
    return objs


def lighthouse():
    """Phare des Brumes: 29 m to the vane. A granite base (deep, for a sloping seat), a white tapered shaft banded in
    granite, a corbelled gallery with an iron railing, the red lantern (its glass is the JS's lit mesh: r 1.9, z 24.3–27)
    and the keeper's house to the east."""
    objs = []
    base = K.lathe((0, 0, 0), [(4.6, -9), (4.6, 0), (4.4, 2.6), (4.1, 3.0), (3.35, 3.0)], GRANITE, seg=16, name='base')
    stone_tint(base, var=.12, lichen=.6, seed=1); objs.append(base)
    # (the base's ashlar courses: dark lines)
    for z in (0.9, 1.8):
        objs.append(K.lathe((0, 0, 0), [(4.62 - z * .07, z), (4.62 - z * .07, z + .06)], GRANITE_D, seg=16, name='course'))
    # door in the base, facing east (to the house)
    objs.append(K.box((4.3, 0, 1.25), (.6, 1.2, 2.5), DOOR_BLUE, 'door'))
    objs.append(K.box((4.45, 0, 2.6), (.4, 1.8, .3), GRANITE_D, 'lintel'))
    shaft = K.lathe((0, 0, 0), [(3.35, 3.0), (3.0, 10), (2.65, 17), (2.4, 21.6)], LIME, seg=24, name='shaft'); objs.append(shaft)
    def shaft_r(z): return 3.35 + (2.4 - 3.35) * (z - 3) / 18.6
    for z in (9.0, 15.0):
        r = shaft_r(z) + .08
        objs.append(K.lathe((0, 0, 0), [(r, z), (r, z + .5)], GRANITE, seg=24, name='band'))
    # small windows up the stair
    for k, (z, a) in enumerate([(6, 80), (11.5, 200), (17, 320), (12.2, 20)]):
        r = shaft_r(z); ang = math.radians(a)
        o = K.box((math.cos(ang) * r, math.sin(ang) * r, z), (.25, .55, 1.0), GLASS_DARK, 'win'); o.rotation_euler = (0, 0, ang); objs.append(o)
        o = K.box((math.cos(ang) * (r + .05), math.sin(ang) * (r + .05), z + .6), (.25, .85, .2), GRANITE, 'lintel'); o.rotation_euler = (0, 0, ang); objs.append(o)
    # the gallery: corbels, the deck, the railing
    corb = K.lathe((0, 0, 0), [(2.4, 21.6), (2.55, 22.2), (3.0, 22.8), (3.55, 23.15), (3.55, 23.45), (2.05, 23.45)], GRANITE, seg=24, name='corbel')
    stone_tint(corb, var=.08, seed=2); objs.append(corb)
    for k in range(20):
        a = 2 * math.pi * k / 20
        objs.append(K.beam((math.cos(a) * 3.45, math.sin(a) * 3.45, 23.45), (math.cos(a) * 3.45, math.sin(a) * 3.45, 24.5), .06, .06, IRON, 'post'))
    objs.append(K.lathe((0, 0, 0), [(3.5, 24.45), (3.5, 24.55), (3.42, 24.55), (3.42, 24.45), (3.5, 24.45)], IRON, seg=24, name='rail'))
    objs.append(K.lathe((0, 0, 0), [(3.48, 23.95), (3.48, 24.0), (3.44, 24.0)], IRON, seg=24, name='rail2'))
    # the lantern: a low iron wall, the glazing's astragals (the glass is the JS's), the red roof, ball and vane
    objs.append(K.lathe((0, 0, 0), [(2.05, 23.45), (2.05, 24.3), (1.95, 24.3)], RED, seg=12, name='lwall'))
    for k in range(10):
        a = 2 * math.pi * (k + .5) / 10
        objs.append(K.beam((math.cos(a) * 1.93, math.sin(a) * 1.93, 24.3), (math.cos(a) * 1.93, math.sin(a) * 1.93, 27.0), .07, .07, IRON, 'mullion'))
    objs.append(K.lathe((0, 0, 0), [(1.97, 25.62), (1.97, 25.7)], IRON, seg=10, name='astragal'))
    roof = K.lathe((0, 0, 0), [(2.25, 26.95), (2.25, 27.15), (1.9, 27.55), (1.3, 28.1), (.6, 28.5), (.3, 28.65)], RED, seg=20, name='lroof'); objs.append(roof)
    objs.append(K.cylinder((0, 0, 28.6), .2, .35, IRON, seg=8, name='vent'))
    objs.append(K.sphere((0, 0, 29.1), .28, IRON, sub=1, name='ball'))
    objs.append(K.beam((0, 0, 29.3), (0, 0, 30.4), .05, .05, IRON, 'spike'))
    objs.append(K.box((.25, 0, 30.1), (.6, .04, .25), IRON, 'vane'))
    # the keeper's house: east of the tower, joined by a low passage
    objs.append(K.box((6.1, 0, 1.4), (3.2, 2.6, 2.8), LIME, 'passage'))
    objs.append(gable_roof(6.1, 0, 2.8, 3.2, 2.6, .9, SLATE, over=.15, axis='x', name='proof'))
    objs += house(12.5, 0, 10.0, 6.4, 5.2, 2.9, axis='x', door_side=1, wins=3)
    for o in objs:
        if o.name.startswith(('base', 'corbel', 'walls', 'shaft')):
            K.dirt(o, .35)
    return objs


def boat(L, W, hull, band, cabin=True, mast=True, seed=0, stripe='#efe9dc', cab='#efe9dc', name='LE PETREL'):
    """A Breton coastal fishing boat (a caseyeur / small trawler): bow to +Y, the waterline at z 0. A carvel hull with
    sheer and flare, a coloured band at the gunwale, a varnished wheelhouse aft, a mast with a gaff."""
    random.seed(seed)
    secs = 9
    verts, faces = [], []
    rows = []
    for i in range(secs):
        t = i / (secs - 1)   # 0 stern → 1 bow
        y = (t - .5) * L
        hw = W / 2 * (1 - (max(0, t - .55) / .45) ** 1.8) * (0.86 + .14 * min(1, t * 4))
        hw = max(hw, .02)
        sheer = .9 + .5 * (t ** 2.5)          # gunwale height above water, rising to the bow
        keel = -.55 - .25 * math.sin(math.pi * min(1, t * 1.1))
        # a section: keel, bilge, waterline, gunwale (each side)
        # [pass 3] a boot-top stripe (a thin pale band just above the antifouling), then the topsides, then the sheer band
        ring = [(0, keel), (hw * .55, keel * .7), (hw * .92, -.08), (hw * .94, .1), (hw * .99, sheer - .32), (hw, sheer)]
        rows.append([(x, y, z) for x, z in ring])
    n = len(rows[0])
    # both sides
    idx = {}
    def V(i, k, s):
        key = (i, k, s)
        if key not in idx:
            x, y, z = rows[i][k]
            idx[key] = len(verts); verts.append((x * s, y, z))
        return idx[key]
    groups = {0: [], 1: [], 2: [], 3: [], 4: []}   # antifouling (2 strips), the boot-top stripe, topsides, the sheer band
    for i in range(secs - 1):
        for k in range(n - 1):
            for s in (1, -1):
                q = (V(i, k, s), V(i + 1, k, s), V(i + 1, k + 1, s), V(i, k + 1, s))
                groups[k].append(q if s > 0 else q[::-1])
    # transom (topsides colour)
    tr = [V(0, k, 1) for k in range(n)] + [V(0, k, -1) for k in reversed(range(n))]
    groups[3].append(tuple(reversed(tr)))
    # the deck (just below the gunwale)
    dverts = []
    for i in range(secs):
        x, y, z = rows[i][-1]
        dverts.append(((x * .96, y, z - .2), (-x * .96, y, z - .2)))
    objs = []
    for k, tint in ((0, '#6e2a26'), (1, '#6e2a26'), (2, stripe), (3, hull), (4, band)):
        objs.append(K.trim(K.from_pydata(verts, groups[k], tint, 'hull'), 'boat'))   # (clinker strakes over the painted hull)
    # [pass 3] the boat's name on each bow: a dark board with pale block letters (each a thin box; the lettering reads at a few metres)
    nb = len(name.replace(' ', ''))
    for sd in (1, -1):
        t0 = .62; i0 = int(round(t0 * (secs - 1))); xr, yr, zr = rows[i0][3]; yb = yr
        lw = min(.2 * 1.0, L * .022); total = (nb + 1) * lw * 1.7; ymid = yb + .0
        objs.append(K.box((sd * (xr + .02), ymid, zr + .5 * (rows[i0][4][2] - zr) * .0 + .22), (.04, total + .3, .5), '#1f2a30', 'nameboard'))
        yy = ymid - total / 2 + lw
        for ch in name:
            if ch == ' ':
                yy += lw * 1.2; continue
            hgt = .3 + .08 * ((ord(ch) * 7) % 3) * 0.5
            objs.append(K.box((sd * (xr + .045), yy, zr + .22), (.03, lw, hgt), '#efe9dc', 'letter'))
            yy += lw * 1.7
    dv, df = [], []
    for i, (a, b) in enumerate(dverts):
        dv += [a, b]
        if i: df.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    objs.append(K.trim(K.from_pydata(dv, [f[::-1] for f in df], '#9b8466', 'deck'), 'deck'))
    # gunwale rail (a thin rubbing strake)
    for s in (1, -1):
        for i in range(secs - 1):
            a = rows[i][-1]; b = rows[i + 1][-1]
            objs.append(K.beam((a[0] * s, a[1], a[2]), (b[0] * s, b[1], b[2]), .1, .12, '#3b3125', 'rail'))
    deck_z = rows[2][-1][2] - .2
    if cabin:
        cy = -L * .18
        objs.append(K.box((0, cy, deck_z + 1.0), (W * .55, L * .2, 2.0), cab, 'wheelhouse'))
        objs.append(K.box((0, cy + L * .1 + .02, deck_z + 1.45), (W * .45, .05, .55), GLASS_DARK, 'windscreen'))
        for s in (-1, 1):
            objs.append(K.box((s * (W * .275 + .02), cy, deck_z + 1.45), (.05, L * .14, .5), GLASS_DARK, 'sidewin'))
        objs.append(K.box((0, cy, deck_z + 2.05), (W * .62, L * .23, .14), band, 'cabroof'))
    if mast:
        my = L * .18
        objs.append(K.beam((0, my, deck_z), (0, my, deck_z + L * .62), .14, .14, '#6b5a43', 'mast'))
        objs.append(K.beam((0, my, deck_z + 1.6), (0, my - L * .35, deck_z + 2.4), .09, .09, '#6b5a43', 'boom'))
        objs.append(K.beam((-W * .35, my - .1, deck_z + L * .5), (0, my, deck_z + L * .62), .03, .03, IRON, 'stay'))
        objs.append(K.beam((W * .35, my - .1, deck_z + L * .5), (0, my, deck_z + L * .62), .03, .03, IRON, 'stay'))
        objs.append(K.beam((0, L * .5 - .2, rows[-1][-1][2]), (0, my, deck_z + L * .62), .03, .03, IRON, 'forestay'))
    # gear: a pile of lobster pots / net, a fish box, a buoy
    objs.append(K.box((0, L * .02, deck_z + .3), (W * .5, L * .14, .6), '#6e7a56', 'nets'))
    objs.append(K.box((W * .2, -L * .36, deck_z + .2), (.6, .9, .4), '#3d7fb0', 'fishbox'))
    objs.append(K.sphere((W * -.22, -L * .38, deck_z + .3), .28, '#e8692a', sub=1, name='buoy'))
    return objs


def stack(h, r, seed, lean=0.0):
    """A granite sea stack: a rough lathe, bulging and pinched, displaced, strata-banded, lichened on top, wet and dark
    at its foot, guano-white streaks under ledges. Its foot at z −10 (in the sea), top at h."""
    random.seed(seed)
    prof = []
    for k in range(12):
        t = k / 11
        z = -10 + (h + 10) * t
        rr = r * (1.15 - .35 * t + .18 * math.sin(t * 9 + seed) + random.uniform(-.06, .06))
        if k == 11: rr = r * .45
        prof.append((max(.5, rr), z))
    prof.append((r * .15, h + 1.2))
    o = K.lathe((0, 0, 0), prof, GRANITE, seg=14, name='stack')
    for v in o.data.vertices:
        t = (v.co.z + 10) / (h + 10)
        v.co.x += lean * t * t * h
        a = math.atan2(v.co.y, v.co.x)
        k = 1 + .18 * math.sin(a * 3 + seed) + .1 * math.sin(a * 5 + seed * 2.3)
        v.co.x *= k; v.co.y *= k
    K.subdivide(o, 1, simple=True)
    K.displace(o, strength=r * .22, scale=r * .5, seed=seed)
    wet, lich, gu = K.rgb('#4a4842'), K.rgb('#b59a4a'), K.rgb('#d9d6cc')
    b = K.rgb(GRANITE)
    def fn(co, n):
        t = max(0.0, min(1.0, (co.z + 10) / (h + 10)))
        strata = .08 * math.sin(co.z * 1.7 + noise.noise(co * .2) * 3)
        v = noise.noise(Vector((co.x * .3 + seed, co.y * .3, co.z * .3))) * .14 + strata
        c = [max(0, min(1, b[i] * (1 + v))) for i in range(3)]
        if co.z < 2.2:   # the wet, weeded foot
            w = min(1, (2.2 - co.z) / 2.0)
            c = [c[i] + (wet[i] - c[i]) * w for i in range(3)]
        top = max(0, n.z) * (t ** 1.5)
        l = max(0, noise.noise(Vector((co.x * .25, co.y * .25 + 5, co.z * .25))) + .15) * 1.4 * (top + .25 * t)
        c = [c[i] + (lich[i] - c[i]) * min(.75, l) for i in range(3)]
        if n.z > .55 and t > .9:   # the top: thrift and turf
            c = list(K.rgb('#7f9a4e'))
        g = max(0, noise.noise(Vector((co.x * 1.3, co.y * 1.3, co.z * .15 + seed))) - .25) * 2 * (t > .4)
        c = [c[i] + (gu[i] - c[i]) * min(.6, g) for i in range(3)]
        return c
    K.tint_by(o, fn)
    K.dirt(o, .5)
    o['flat'] = True
    K.trim(o, 'cliff')   # (the shared granite: its large-scale slabs and joints)
    return [o]


def stall(awning):
    """A night-market stall: a trestle counter, four posts, a striped canvas awning (pitched), crates of produce."""
    objs = []
    W, D, H = 3.2, 2.0, 2.4
    for a in (-1, 1):
        for b in (-1, 1):
            objs.append(K.beam((a * W / 2, b * D / 2, 0), (a * W / 2, b * D / 2, H + (.35 if b < 0 else 0)), .08, .08, '#5b4632', 'post'))
    objs.append(K.box((0, -D * .25, .85), (W - .1, D * .5, .08), '#8a6a48', 'counter'))
    objs.append(K.box((0, -D * .25 + D * .24, .45), (W - .1, .05, .8), '#7a5c3c', 'front'))
    # the awning: pitched toward the front (-Y), stripes
    col_a, col_b = K.rgb(awning), K.rgb('#efe9dc')
    n = 8
    for k in range(n):
        x0 = -W / 2 - .15 + (W + .3) * k / n; x1 = -W / 2 - .15 + (W + .3) * (k + 1) / n
        v = [(x0, -D / 2 - .5, H - .1), (x1, -D / 2 - .5, H - .1), (x1, D / 2 + .1, H + .45), (x0, D / 2 + .1, H + .45)]
        objs.append(K.from_pydata(v + [(p[0], p[1], p[2] - .03) for p in v], [(0, 1, 2, 3), (7, 6, 5, 4)], col_a if k % 2 == 0 else col_b, 'awn'))
    # a valance at the front
    objs.append(K.box((0, -D / 2 - .5, H - .25), (W + .3, .03, .3), awning, 'valance'))
    for k, c in enumerate(['#c8402e', '#e0a028', '#7f9a4e', '#6a8fb0']):
        objs.append(K.box((-W / 2 + .45 + k * .78, -D * .25, .95), (.62, .45, .22), c, 'crate'))
    objs.append(K.box((0, D * .25, .3), (1.2, .6, .6), '#8a6a48', 'chest'))
    return objs


def build_json(path, assets, lods_for, scale=50):
    """kitlib.export, with each asset's own LOD list (the merged statics need only their full detail)."""
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'uvScale': 64, 'trims': K.TRIM_CELLS, 'note': 'Long Valley coast kit (tools/blender/longvalley/coast.py)', 'assets': {}}
    stats = {}
    for name, objs in assets.items():
        for k, ratio in enumerate(lods_for(name)):
            P, N, C, T, UV = K._triangles(objs, ratio, 'ashlar' if name == 'lv_lighthouse' else None)
            key = name if k == 0 else f'{name}-lod{k}'
            out['assets'][key] = K._pack(P, N, C, scale, T, UV)
            stats[key] = len(P) // 3
    full = os.path.join(K.ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: ' + ', '.join(f'{k} {v}' for k, v in stats.items()) + f' tris · {os.path.getsize(full) / 1e6:.2f} MB')
    return stats


def main():
    K.reset(7)
    assets = {}
    assets['lv_lighthouse'] = lighthouse()
    # [pass 3] painted hulls, five liveries: (length, beam, topsides, sheer band, boot-top, wheelhouse, name)
    boats = [(8.5, 3.0, '#1f4e7d', '#efe9dc', '#efe9dc', '#efe9dc', 'AR VRO'), (10.5, 3.6, '#b3342b', '#1f3a52', '#efe9dc', '#e6dcc4', 'MARIE JEANNE'),
             (7.2, 2.6, '#2f6b45', '#d8a63a', '#d8d2c0', '#d9d2bc', 'KERNEVEL'), (11.5, 3.9, '#efe9dc', '#1f4e7d', '#b3342b', '#efe9dc', 'LES TROIS SOEURS'),
             (6.4, 2.4, '#e0a92e', '#2b3d52', '#efe9dc', '#cfc7b3', 'PEN AR BED')]
    for k, (L, W, h, b, st, cb, nm) in enumerate(boats):
        assets[f'lv_boat{k + 1}'] = boat(L, W, h, b, cabin=k != 4, mast=k != 2, seed=k, stripe=st, cab=cb, name=nm)
    for k, (h, r, lean) in enumerate([(34, 9, .04), (24, 7, -.06), (16, 5.5, .08)]):
        assets[f'lv_stack{k + 1}'] = stack(h, r, seed=11 + k * 7, lean=lean)
    for k, c in enumerate(['#2d5d8c', '#a8322a', '#3f6f4a']):
        assets[f'lv_stall{k + 1}'] = stall(c)
    build_json('models/longvalley/coast.json', assets, lambda n: (1.0, .3) if n.startswith('lv_boat') else (1.0,))


if __name__ == '__main__':
    main()
