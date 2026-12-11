"""Long Valley — the countryside's life (models/longvalley/country-life*.json): an island ferry, a paraglider, two hot-air
balloons, and the roadside and village pieces — a snow pole, a stone parapet and its striped hairpin end, a granite water
trough, a field gate, a sunflower and a maize plant (instanced by the thousand), a café terrace, a pollarded plane tree.
Built with the helpers of country.py (the buildings' kit).

    <bpy 5 python> tools/blender/longvalley/life.py   (kitlib.py: how to run a kit script)

Conventions as country.py: Blender Z up, metres, each piece centred in X/Y, its length along +X, its front toward −Y,
standing on z = 0 — except:
  lv_lferry       waterline at z = 0 (the hull goes down to −1.6), bow toward +X;
  lv_lparaglider  origin at the pilot's seat, the wing ~6.5 m above, its span along X, flying toward −Y;
  lv_lballoon_*   origin at the bottom of the basket.
The kit is drawn one-sided, so every thin sheet (leaves, canvas, wing tips, flags) carries both faces.
lv_lsunflower and lv_lmaize have hand-made LODs (a few quads); the rest are planned by country.lod_plan.
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import country as CT
import countryprops as CP
from country import C, mix, N3, clamp3, stone, blob, smooth, gbox, lathe, tube, tint_faces, xform, obox, outward, torus, rotz
from country import GR, GR2, GR3, OAK, OAK2, OAK3, IRON, MOSS, GLASS
import bpy, bmesh
from mathutils import Vector, Matrix, noise

WHITE, OFFW, NAVY, FBLUE, ARED = '#eef0ee', '#dfe2e0', '#1d2b45', '#1f5a96', '#7d2a22'
STEEL, DECKG, ORANGE = '#8d949a', '#5f6a66', '#e0702a'


# ------------------------------------------------------------------ small helpers
def mesh(V, F, tint, name='m', two=False):
    """A mesh from verts and faces as given (wound by the caller); two: add every face reversed (a thin sheet)."""
    F = [tuple(f) for f in F]
    if two: F = F + [f[::-1] for f in F]
    return K.from_pydata([tuple(v) for v in V], F, tint, name)


def paint(objs, cell='none'):
    """Painted metal, canvas, plastic: no trim-sheet cell unless one was set (glass keeps its lit-glazing cell)."""
    for o in objs:
        if 'trim' not in o and K.auto_trim(o['tint']) != 17: K.trim(o, cell)
    return objs


def line(a, b, w, tint, name='line'):
    """A thin line (rope, cable, rigging): a three-sided prism from a to b, w across."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); v = d.cross(u)
    ring = lambda p: [p + (u * math.cos(2 * math.pi * k / 3) + v * math.sin(2 * math.pi * k / 3)) * w / 2 for k in range(3)]
    V = ring(a) + ring(b)
    F = [(k, (k + 1) % 3, 3 + (k + 1) % 3, 3 + k) for k in range(3)]
    o = mesh(V, F, tint, name)
    return outward(o)


def sweep(pts, radii, tint, seg=8, name='sweep', cap=True):
    """A tube along a polyline pts with a radius per point (limbs, bent rails)."""
    pts = [Vector(p) for p in pts]; V, F = [], []
    prev = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
        u = d.cross(ref).normalized() if prev is None else (prev - d * prev.dot(d)).normalized()
        v = d.cross(u); prev = u
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append(tuple(p + (u * math.cos(a) + v * math.sin(a)) * radii[i]))
    for i in range(len(pts) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            F.append((a, b, b + seg, a + seg))
    if cap: F.append(tuple(range((len(pts) - 1) * seg, len(pts) * seg)))
    o = mesh(V, F, tint, name)
    return outward(o)


def orient(o, out_ref):
    """Wind every face of o so its normal points away from out_ref(face centre) (open shells: hulls, envelopes)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(c - Vector(out_ref(c))) < 0: f.normal_flip()
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def disc(c, r, n, tint, normal='-y', name='disc'):
    """A flat n-gon facing one axis."""
    V = []
    for k in range(n):
        a = 2 * math.pi * k / n
        if normal in ('-y', 'y'): V.append((c[0] + r * math.cos(a), c[1], c[2] + r * math.sin(a)))
        else: V.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]))
    f = tuple(range(n))
    o = mesh(V, [f], tint, name)
    want = {'-y': Vector((0, -1, 0)), 'y': Vector((0, 1, 0)), 'z': Vector((0, 0, 1)), '-z': Vector((0, 0, -1))}[normal]
    if o.data.polygons[0].normal.dot(want) < 0: o.data.flip_normals()
    return o


# ================================================================== 1. the island ferry
def ferry():
    """A small Breton island ferry, 32 × 8 m: a white steel hull with a blue band under its sheer and a navy boot top over
    the red antifouling (waterline z 0, keel −1.6), an open car deck aft closed by a raised stern ramp, a two-deck
    superstructure forward — the windowed saloon, the upper deck with its railings, the wheelhouse with wrap-round
    glazing and bridge wings — a raked funnel, a mast with radar, yard and a flag gaff, an ensign staff at the stern,
    lifebuoys, an orange lifeboat on davits, liferaft canisters, bollards and a windlass on the foredeck."""
    objs = []
    X0, X1 = -16., 14.2          # the hull's stations (the raked stem carries the bow on past +16)
    DECK = 1.5
    def half(t):
        if t < .62: return 4.0 * (.9 + .1 * math.sin(math.pi / 2 * min(1., (t + .05) / .4)))
        u = (t - .62) / .38
        return 4.0 * max(0., 1 - u ** 2.1) ** .62
    sheer = lambda t: 2.75 + .95 * t ** 2.6
    def keel(t):
        if t < .1: return -1.6 + .55 * (1 - t / .1) ** 1.5
        if t > .78: return -1.6 + 1.35 * ((t - .78) / .22) ** 1.6
        return -1.6
    def rake(t, z):
        return (z + 1.6) * .5 * max(0., (t - .8) / .2) ** 1.5
    def shell(ns):
        """The hull skin and the bulwark's inner face with the deck, on ns stations (LOD0 44; the LODs a coarser pair)."""
        objs = []
        secs = []
        for i in range(ns + 1):
            t = i / ns; x = X0 + (X1 - X0) * t
            b = max(half(t), .06); zs = sheer(t); zk = keel(t)
            lv = sorted([-1.2, -.6, 0., .3, zs - 1.6, DECK, zs - 1.0, zs - .18, zs])
            pts = []
            fine = max(0., (t - .6) / .4)
            for z in lv:
                if z < 0:
                    zz = zk + (z + 1.6) / 1.6 * (0 - zk)
                    s = (zz - zk) / max(1e-3, -zk)
                    w = b * s ** (.32 + .75 * fine) * (1 - .1 * fine)
                else:
                    zz = z; w = b * (1 - .1 * fine) + b * .12 * fine * (z / zs) + .05 * (1 - fine) * min(1., z / 1.)
                pts.append((x + rake(t, zz), w, zz))
            ring = [(px, -w, z) for px, w, z in reversed(pts)] + [(x + rake(t, zk), 0, zk)] + [(px, w, z) for px, w, z in pts]
            secs.append(ring)
        m = len(secs[0])
        V = [p for s in secs for p in s]
        F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(ns) for j in range(m - 1)]
        # the stem closes the bow (the last section is ~0 wide: a thin face between its two sides)
        hull = mesh(V, F, WHITE, 'hull')
        orient(hull, lambda c: (min(max(c.x, X0 + 1), X1 - 3), 0, .6))
        def hf(co, n):
            x, y, z = co
            t = min(1., max(0., (x - X0) / (X1 - X0)))
            zs = sheer(t)
            if z < -.02: return C(ARED)
            if z < .3: return C(NAVY)
            if z > zs - .18: return C(NAVY)
            if zs - 1.6 < z < zs - 1.0: return C(FBLUE)
            return C(WHITE)
        tint_faces(hull, hf); smooth(hull); K.trim(hull, 'none'); hull['keep'] = True
        objs.append(hull)
        # the bulwark's inner face, its capping, and the deck
        IV, IF, DV, DF = [], [], [], []
        for i, s in enumerate(secs):
            t = i / ns; zs = sheer(t)
            w = max(0., s[-1][1] - .16); x = s[-1][0] - rake(t, zs) + rake(t, DECK)
            xs_ = s[-1][0]
            IV += [(xs_, -s[-1][1], zs), (xs_, -w, zs), (x, -w, DECK), (x, w, DECK), (xs_, w, zs), (xs_, s[-1][1], zs)]
        for i in range(ns):
            a, b = i * 6, (i + 1) * 6
            IF += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 2, a + 3, b + 3, b + 2), (a + 3, a + 4, b + 4, b + 3), (a + 4, a + 5, b + 5, b + 4)]
        inner = mesh(IV, IF, OFFW, 'bulwark')
        orient(inner, lambda c: (c.x, 0, c.z + 30) if abs(c.y) < .01 and abs(c.z - DECK) < .01 else (c.x, 0, c.z - 30) if c.z > DECK + .01 and abs(c.y) > .01 and False else (c.x, 0, DECK + 30))
        def bf(co, n):
            if abs(co.z - DECK) < .01 and abs(n.z) > .9: return C(DECKG) if co.x < 7 else C('#6c7a72')
            if n.z > .5: return C(NAVY)
            return C(OFFW)
        # (the inner face looks inboard: wind it toward the centreline, the deck up, the capping up)
        bm = bmesh.new(); bm.from_mesh(inner.data)
        for f in bm.faces:
            c = f.calc_center_median(); n = f.normal
            if abs(c.z - DECK) < .01 and abs(n.z) > .5: want = Vector((0, 0, 1))
            elif n.z > .5 or n.z < -.5: want = Vector((0, 0, 1))
            else: want = Vector((0, -c.y, 0))
            if n.dot(want) < 0: f.normal_flip()
        bm.to_mesh(inner.data); bm.free()
        tint_faces(inner, bf); paint([inner]); inner['keep'] = True
        objs.append(inner)
        return objs, secs
    sh0, secs = shell(44)
    objs += fixed(sh0, (0,)) + fixed(shell(14)[0], (1,)) + fixed(shell(8)[0], (2,))
    # the transom: the stern's flat face from the keel up to the deck
    s0 = secs[0]
    low = [p for p in s0 if p[2] <= DECK + 1e-4]
    tr = mesh(low, [tuple(range(len(low)))], WHITE, 'transom')
    if tr.data.polygons[0].normal.x > 0: tr.data.flip_normals()
    tint_faces(tr, lambda co, n: C(ARED) if co.z < -.4 else C(WHITE)); paint([tr])
    # (one face: colour it in bands by splitting it — the stern above the waterline white, below red)
    bm = bmesh.new(); bm.from_mesh(tr.data)
    for zc in (0., .3, 1.15):
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    bm.to_mesh(tr.data); bm.free()
    tint_faces(tr, lambda co, n: C(ARED) if co.z < 0 else C(NAVY) if co.z < .3 else C(FBLUE) if co.z > 1.15 else C(WHITE))
    objs.append(tr)
    # the stern bulwark either side of the ramp, and the ramp (raised)
    sw = secs[0][-1][1]; zs0 = sheer(0)
    for sy in (-1, 1):
        o = K.box((X0 + .08, sy * (2.25 + (sw - 2.25) / 2), (DECK + zs0) / 2), (.16, sw - 2.25, zs0 - DECK), WHITE, 'sbulw'); objs.append(o)
        objs.append(K.box((X0 + .08, sy * (2.25 + (sw - 2.25) / 2), zs0 + .03), (.2, sw - 2.25, .06), NAVY, 'scap'))
    ramp = K.box((X0 + .12, 0, DECK + 1.45), (.18, 4.4, 2.9), '#c9cdcf', 'ramp'); ramp['keep'] = True; objs.append(ramp)
    for k in range(7):
        objs.append(K.box((X0 + .25, 0, DECK + .3 + k * .4), (.08, 4.3, .08), '#b5babd', 'rib'))
    for sy in (-1, 1):
        objs.append(K.box((X0 + .12, sy * 2.15, DECK + 1.5), (.22, .12, 3.0), '#3a4048', 'rampedge'))
        objs.append(tube((X0 + .3, sy * 2.0, DECK + .2), (X0 + 1.2, sy * 2.0, DECK + 2.4), .06, .05, '#3a4048', seg=6, name='ram'))
        objs.append(K.box((X0 + 1.25, sy * 2.0, DECK + 1.2), (.25, .25, 2.4), '#3a4048', 'rampost'))
    # car deck lanes
    for y in (-1.25, 1.25):
        objs.append(K.box((-8.5, y, DECK + .005), (13, .1, .01), '#d8b43a', 'lane'))
    for x in (-12, -8, -4):
        for y in (-2.6, 0, 2.6): objs.append(K.box((x, y, DECK + .02), (.18, .18, .04), '#2e3236', 'lash'))
    # ---- superstructure: the saloon (deck 1)
    Z1, Z2 = DECK, 4.05
    plan1 = [(-4.5, -2.85), (6.0, -2.85), (8.3, -1.9), (8.6, -.6), (8.6, .6), (8.3, 1.9), (6.0, 2.85), (-4.5, 2.85)]
    o = CT.prism(plan1, Z1, Z2, WHITE, 'saloon'); paint([o]); o['keep'] = True; objs.append(o)
    objs.append(CT.prism([(x, y * 1.003) for x, y in plan1], Z1, Z1 + .35, '#c4c9c9', 'kick')); paint(objs[-1:])
    # windows: a row down each side, the forward ones on the chamfers and the front
    for sy in (-1, 1):
        for k in range(9):
            x = -3.6 + k * 1.12
            objs.append(K.box((x, sy * 2.865, 2.95), (.86, .04, .85), GLASS, 'win'))
        objs.append(K.box((-4.515, sy * 1.6, 2.35), (.04, .9, 1.8), '#9aa3a8', 'door'))
        objs.append(K.box((-4.53, sy * 1.6, 2.75), (.04, .5, .5), GLASS, 'dwin'))
    for (ax, ay), (bx, by) in ((plan1[1], plan1[2]), (plan1[2], plan1[3]), (plan1[3], plan1[4]), (plan1[4], plan1[5]), (plan1[5], plan1[6])):
        d = Vector((bx - ax, by - ay, 0)); Lw = d.length; d.normalize(); n = Vector((d.y, -d.x, 0))
        if n.dot(Vector(((ax + bx) / 2 - 2, (ay + by) / 2, 0))) < 0: n = -n
        c = Vector(((ax + bx) / 2, (ay + by) / 2, 2.95)) + n * .02
        objs.append(obox(c, (d, n, Vector((0, 0, 1))), (Lw * .8, .04, .85), GLASS, 'fwin'))
    o = CT.prism([(-5.2, -3.05), (6.1, -3.05), (8.55, -2.05), (8.85, -.6), (8.85, .6), (8.55, 2.05), (6.1, 3.05), (-5.2, 3.05)], Z2, Z2 + .14, '#d5d9d8', 'udeck')
    tint_faces(o, lambda co, n: C('#9aa69f') if n.z > .9 else C(OFFW)); paint([o]); o['keep'] = True; objs.append(o)
    for sy in (-1, 1):
        for x in (-5.0, -3.0):
            objs.append(K.box((x, sy * 2.9, (Z1 + Z2) / 2), (.12, .12, Z2 - Z1), OFFW, 'pillar'))
    # ---- the wheelhouse
    Z3 = 6.35
    plan2 = [(3.2, -2.05), (6.2, -2.05), (7.3, -1.35), (7.55, 0), (7.3, 1.35), (6.2, 2.05), (3.2, 2.05)]
    o = CT.prism(plan2, Z2 + .14, Z3, WHITE, 'wheelhouse'); paint([o]); o['keep'] = True; objs.append(o)
    for i in range(len(plan2) - 1):
        (ax, ay), (bx, by) = plan2[i], plan2[i + 1]
        d = Vector((bx - ax, by - ay, 0)); Lw = d.length; d.normalize(); n = Vector((d.y, -d.x, 0))
        if n.dot(Vector(((ax + bx) / 2 - 4.5, (ay + by) / 2, 0))) < 0: n = -n
        if Lw < .5: continue
        segs = max(1, round(Lw / 1.1))
        for s_ in range(segs):
            f0 = (s_ + .08) / segs; f1 = (s_ + .92) / segs
            p = Vector((ax, ay, 0)) + d * Lw * (f0 + f1) / 2
            objs.append(obox(p + n * .025 + Vector((0, 0, 5.35)), (d, n, Vector((0, 0, 1))), (Lw * (f1 - f0), .04, 1.0), GLASS, 'bwin'))
    objs.append(CT.prism([(2.9, -2.35), (6.35, -2.35), (7.65, -1.5), (7.95, 0), (7.65, 1.5), (6.35, 2.35), (2.9, 2.35)], Z3, Z3 + .16, OFFW, 'wroof')); paint(objs[-1:])
    objs.append(CT.prism([(6.3, -2.3), (7.6, -1.45), (7.9, 0), (7.6, 1.45), (6.3, 2.3), (6.3, 2.0), (7.3, 1.3), (7.5, 0), (7.3, -1.3), (6.3, -2.0)][:5] + [(6.3, -2.3)][:0], Z3 - .25, Z3, NAVY, 'visor') if False else K.box((7.35, 0, Z3 - .12), (.45, 3.0, .24), NAVY, 'visor'))
    # bridge wings
    for sy in (-1, 1):
        objs.append(K.box((5.6, sy * 3.45, Z2 + .07), (1.6, .9, .14), '#d5d9d8', 'wing'))
        objs.append(K.box((5.6, sy * 3.88, Z2 + .62), (1.6, .05, 1.0), WHITE, 'wingscreen'))
        objs.append(K.box((4.82, sy * 3.45, Z2 + .62), (.05, .9, 1.0), WHITE, 'wingscreen'))
        objs.append(K.box((6.38, sy * 3.45, Z2 + .62), (.05, .9, 1.0), WHITE, 'wingscreen'))
        objs.append(K.box((5.6, sy * 3.88, Z2 + 1.14), (1.7, .1, .06), NAVY, 'wingcap'))
    # ---- the funnel (oval, raked aft): white, a blue band, a black top
    prof = [(.62, 0), (.6, 1.6), (.58, 2.1), (.58, 2.55), (.56, 2.75)]
    f = lathe((0, 0, 0), prof, WHITE, seg=14, name='funnel')
    for v in f.data.vertices:
        v.co.x = v.co.x * 1.7 - v.co.z * .28 + .6; v.co.z += Z2 + .14
    tint_faces(f, lambda co, n: C('#16181b') if co.z > Z2 + 2.6 or n.z > .9 else C(FBLUE) if co.z > Z2 + 1.65 else C(WHITE))
    paint([f]); f['keep'] = True; objs.append(f)
    objs.append(K.box((.85 - .7, 0, Z2 + 2.95), (.1, .1, .4), '#16181b', 'exh')); paint(objs[-1:])
    # ---- the mast: radar, yard, lights, a gaff for the flag
    mx = 4.6
    objs.append(tube((mx, 0, Z3 + .16), (mx - .15, 0, Z3 + 4.0), .08, .05, OFFW, seg=8, name='mast'))
    objs.append(K.beam((mx - .1, -1.0, Z3 + 2.6), (mx - .1, 1.0, Z3 + 2.6), .07, .07, OFFW, 'yard'))
    objs.append(K.beam((mx - .12, 0, Z3 + 3.0), (mx - 1.3, 0, Z3 + 3.7), .04, .04, OFFW, 'gaff'))
    objs.append(K.box((mx - .05, 0, Z3 + 1.3), (.3, .3, .08), OFFW, 'platform'))
    objs.append(K.box((mx + .1, 0, Z3 + 1.42), (.12, .12, .16), '#2a2d31', 'pedestal'))
    objs.append(K.box((mx + .1, 0, Z3 + 1.55), (.18, 1.7, .1), '#d7dadb', 'radar'))
    for sy in (-1, 1): objs.append(K.box((mx - .1, sy * .95, Z3 + 2.7), (.08, .08, .12), '#d7dadb', 'lamp'))
    objs.append(K.box((mx - .14, 0, Z3 + 4.05), (.08, .08, .12), '#d7dadb', 'lamp'))
    objs.append(K.box((6.9, 0, Z3 + .35), (.5, .14, .2), '#d7dadb', 'horn'))
    objs.append(tube((-15.7, -3.15, sheer(0) - .2), (-16.25, -3.15, 5.4), .035, .025, '#c9b48a', seg=6, name='ensign'))
    objs.append(tube((14.2 + 1.4, 0, sheer(1)), (14.2 + 1.55, 0, sheer(1) + 1.6), .03, .02, '#c9b48a', seg=6, name='jack'))
    # ---- railings round the upper deck (aft and sides), and the wheelhouse roof
    def rail(pts, z, h=1.0, step=1.15, posts=True):
        out = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            a, b = Vector((ax, ay, z)), Vector((bx, by, z)); Lr = (b - a).length
            n = max(1, round(Lr / step))
            for k in range(n + (1 if (bx, by) == pts[-1] else 0)):
                p = a + (b - a) * k / n
                if posts:
                    o = K.box((p.x, p.y, z + h / 2), (.05, .05, h), OFFW, 'rpost'); o['only0'] = True; out.append(o)
            out.append(K.beam(a + Vector((0, 0, h)), b + Vector((0, 0, h)), .06, .06, OFFW, 'rtop'))
            o = K.beam(a + Vector((0, 0, h * .5)), b + Vector((0, 0, h * .5)), .03, .03, OFFW, 'rmid'); o['only0'] = True; out.append(o)
        return out
    zu = Z2 + .14
    objs += rail([(2.9, -2.98), (-5.15, -2.98), (-5.15, 2.98), (2.9, 2.98)], zu)
    objs += rail([(6.3, -2.98), (8.5, -2.0), (8.78, -.6), (8.78, .6), (8.5, 2.0), (6.3, 2.98)], zu)
    objs += rail([(3.0, -2.25), (6.2, -2.25)], Z3 + .16, h=.7)
    objs += rail([(3.0, 2.25), (6.2, 2.25)], Z3 + .16, h=.7)
    # a stair from the car deck up to the upper deck (port side, aft)
    sa, sb = Vector((-9.3, 2.4, DECK)), Vector((-5.2, 2.4, zu))
    for sy in (-.45, .45):
        objs.append(K.beam(sa + Vector((0, sy, .1)), sb + Vector((0, sy, .1)), .05, .2, OFFW, 'stringer'))
        objs.append(K.beam(sa + Vector((0, sy, 1.0)), sb + Vector((0, sy, 1.0)), .05, .05, OFFW, 'handrail'))
    for k in range(1, 10):
        p = sa + (sb - sa) * (k / 10)
        o = K.box((p.x, p.y, p.z + .05), (.24, .9, .04), '#9aa69f', 'tread'); o['only0'] = True; objs.append(o)
    # ---- lifebuoys (red and white quarters)
    def buoy(c, axis):
        o = torus((0, 0, 0), .33, .075, '#f2f0ec', seg=16, sides=6, name='buoy')
        tint_faces(o, lambda co, n: C('#d23a2c') if int((math.atan2(co.y, co.x) + math.pi) / (math.pi / 2) + .5) % 2 else C('#f2f0ec'))
        R = Matrix.Rotation(math.pi / 2, 4, 'X') if axis == 'y' else Matrix.Rotation(math.pi / 2, 4, 'Y')
        o.data.transform(Matrix.Translation(Vector(c)) @ R); paint([o])
        return o
    objs.append(buoy((-4.6, -1.0, 3.0), 'x')); objs.append(buoy((-4.6, 1.0, 3.0), 'x'))
    objs.append(buoy((7.0, -3.03, zu + .6), 'y')); objs.append(buoy((7.0, 3.03, zu + .6), 'y'))
    objs.append(buoy((-12.0, -sw + .1, sheer(.13) - .45), 'y'))
    # ---- the lifeboat on its davits (starboard, upper deck aft), liferaft canisters to port
    lb = CT.rowboat(L=3.8, B=1.45, D=.7, hull=ORANGE, inside='#e9e3d6', strake='#f2efe8', name='lifeboat')
    xform(lb, Matrix.Translation(Vector((-2.2, -2.05, zu + .45))))
    for o in lb: K.trim(o, 'none')
    objs += lb
    objs.append(K.box((-2.2, -2.05, zu + .9), (3.2, 1.2, .14), '#f2efe8', 'cover')); paint(objs[-1:])
    for x in (-3.4, -1.0):
        objs.append(K.box((x, -2.05, zu + .22), (.2, 1.2, .44), '#3a4048', 'chock'))
        objs.append(sweep([(x, -1.6, zu), (x, -1.75, zu + 1.4), (x, -2.2, zu + 1.95), (x, -2.55, zu + 1.85)], [.07, .065, .06, .05], '#d7dadb', seg=6, name='davit'))
        objs.append(line((x, -2.55, zu + 1.8), (x, -2.1, zu + 1.0), .02, '#2a2d31', 'fall'))
    for k, x in enumerate((-3.6, -2.4, -1.2)):
        o = K.cylinder((0, 0, 0), .32, 1.15, '#f2f0ec', seg=10, name='raft')
        o.data.transform(Matrix.Translation(Vector((x, 2.3, zu + .45))) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation(Vector((0, 0, -.57))))
        tint_faces(o, lambda co, n, x=x: C('#d23a2c') if abs(co.x - x) > .45 or abs(co.x - x) < .05 else C('#f2f0ec')); paint([o]); objs.append(o)
        objs.append(K.box((x, 2.3, zu + .07), (.9, .8, .14), '#3a4048', 'cradle'))
    # ---- the foredeck: windlass, bollards, anchors at the hawse, portholes
    objs.append(K.cylinder((0, 0, 0), .28, 1.4, '#3a4048', seg=10, name='windlass'))
    objs[-1].data.transform(Matrix.Translation(Vector((11.2, 0, DECK + .45))) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation(Vector((0, 0, -.7))))
    objs.append(K.box((11.2, 0, DECK + .2), (.7, .6, .4), '#2a2d31', 'wbase'))
    for x, y in ((10.0, -2.1), (10.0, 2.1), (-13.8, -3.0), (-13.8, 3.0), (-1.5, -3.25), (-1.5, 3.25)):
        for dx in (-.22, .22):
            objs.append(K.cylinder((x + dx, y, DECK), .1, .4, '#2a2d31', seg=8, name='bollard'))
    for sy in (-1, 1):
        objs.append(K.box((14.0, sy * 1.2, 2.2), (.6, .06, .5), '#2a2d31', 'anchor'))
        for k in range(5):
            x = 6.5 + k * 1.3; t = (x - X0) / (X1 - X0)
            w = half(t) * (1 - .1 * max(0., (t - .6) / .4)) + .05
            o = disc((0, 0, 0), .16, 8, GLASS, '-y', 'port'); o.data.transform(Matrix.Translation(Vector((x, sy * (w + .03), .95))) @ (Matrix.Rotation(math.pi, 4, 'Z') if sy > 0 else Matrix()))
            objs.append(o)
    return paint(objs)


# ================================================================== 2. the paraglider
def paraglider():
    """A paraglider flying toward −Y: a ram-air wing ~10 m across its arc (span on X), 27 cells with their ribs pinched,
    open intakes under the leading edge, orange with white chevrons; three rows of lines cascading to the risers and the
    brake lines to the pilot's hands; a pilot seated in a pod harness (origin at the seat), legs forward."""
    objs = []
    R, ZC, TH = 7.5, -.4, math.radians(42)
    ncell = 27
    st = 2 * ncell                                   # stations: ribs and mid-cells
    up = [1, .78, .55, .35, .18, .07, .015, 0]       # upper surface, trailing edge → leading edge
    lo = [.03, .1, .25, .5, .78]                      # lower surface, leading edge → back
    def airfoil(x, upper):
        t = .17
        yt = 5 * t * (.2969 * math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4)
        yc = .05 * (2 * .35 * x - x * x) / .35 ** 2 if x < .35 else .05 * ((1 - .7) + 2 * .35 * x - x * x) / (1 - .35) ** 2
        return yc + yt if upper else yc - yt * .55
    sections = []
    for i in range(st + 1):
        s = -1 + 2 * i / st
        th = s * TH
        c = 2.75 * (1 - .56 * s * s)
        rib = i % 2 == 0
        pinch = .86 if rib else 1.04
        tipfade = 1 - .5 * max(0., abs(s) - .85) / .15
        P0 = Vector((R * math.sin(th), 0, ZC + R * math.cos(th)))
        nrm = Vector((math.sin(th), 0, math.cos(th)))
        yle = -c * .38 + .45 * s * s
        ring = []
        for k, x in enumerate(up + lo):
            upper = k < len(up)
            h = airfoil(x, upper) * c * (pinch if upper else (.97 if rib else 1.0)) * tipfade
            p = P0 + nrm * (h - x * c * .09) + Vector((0, yle + x * c, 0))
            ring.append(p)
        sections.append((ring, s, i))
    m = len(up) + len(lo)
    V = [p for r, _, _ in sections for p in r]
    F = []
    for i in range(st):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            F.append((a, b, b + m, a + m))
    # tips closed
    F.append(tuple(range(m))); F.append(tuple(st * m + j for j in range(m)))
    wing = mesh(V, F, ORANGE, 'wing')
    # (every section loop runs the same way round, so the skin is wound one way: check the centre's top, then the tips)
    me = wing.data
    top = me.polygons[(st // 2) * m + 2]
    if top.normal.z < 0:
        for k in range(st * m): pass
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[:st * m]: f.normal_flip()
        bm.to_mesh(me); bm.free()
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for f in bm.faces[st * m:]:
        if f.normal.x * f.calc_center_median().x < 0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    OR, WH, DK = C('#ef6a1f'), C('#f4f1ea'), C('#3b2a22')
    nu = len(up)
    def wcol(c, n, fi):
        if fi >= st * m: return WH                       # the tips' end ribs
        i, j = divmod(fi, m)
        d = abs(i // 2 - ncell // 2)
        if j == nu - 1: return DK                        # the cell intakes under the leading edge
        lower = j >= nu
        xc = (up[j] + up[j + 1]) / 2 if not lower else 1.
        col = WH if d >= 11 or d in (4, 5) or (d in (8, 9) and xc < .4) else OR
        return tuple(v * .8 for v in col) if lower else col
    _cols(wing, wcol); smooth(wing); K.trim(wing, 'none'); wing['keep'] = True
    objs.append(wing)
    # ---- lines: A, B, C rows to the cascades, main lines to the risers; the brakes from the trailing edge
    RZ = 1.05
    riser = {(-1, 'A'): Vector((-.22, -.07, RZ)), (-1, 'B'): Vector((-.22, .0, RZ)), (-1, 'C'): Vector((-.22, .07, RZ)),
             (1, 'A'): Vector((.22, -.07, RZ)), (1, 'B'): Vector((.22, .0, RZ)), (1, 'C'): Vector((.22, .07, RZ))}
    def on_lower(i, x):
        ring, s, _ = sections[i]
        k = min(range(len(lo)), key=lambda k: abs(lo[k] - x))
        return ring[len(up) + k]
    fine, main = [], []
    for side in (-1, 1):
        ribs = [i for i in range(0, st + 1, 2) if (i - st / 2) * side > 0][::1]
        ribs = [i for i in ribs if abs(i - st / 2) >= 1] [::2]
        for row, x in (('A', .1), ('B', .25), ('C', .5), ('C', .78)):
            pts = [on_lower(i, x) for i in ribs]
            for g in range(0, len(pts), 2):
                grp = pts[g:g + 2]
                ctr = sum(grp, Vector()) / len(grp)
                node = ctr + (riser[(side, row)] - ctr) * .38
                for p in grp: fine.append(line(p, node, .016, '#e8e4dc', 'fl'))
                main.append((node, riser[(side, row)]))
        # brakes
        te = [sections[i][0][0] for i in range(0, st + 1, 4) if (i - st / 2) * side > 2]
        bn = sum(te, Vector()) / len(te) + Vector((0, .4, -1.2)); bn = bn + (Vector((side * .3, .25, 1.15)) - bn) * .45
        for p in te: fine.append(line(p, bn, .014, '#d9d2c4', 'bl'))
        main.append((bn, Vector((side * .3, .22, 1.1))))
    for o in fine: o['only0'] = True
    objs += fine
    ML = [line(a, b, .022, '#dcd6c8', 'ml') for a, b in main]
    for o in ML: o['nodec'] = True
    # (the main lines one object: kept, never decimated, to lod2)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ML: o.select_set(True)
    bpy.context.view_layer.objects.active = ML[0]; bpy.ops.object.join()
    ML[0]['keep'] = True; ML[0]['nodec'] = True; K.trim(ML[0], 'none')
    objs.append(ML[0])
    # lod1's lines: straight from the risers to every fourth rib (the cascades merge at that range)
    LL = []
    for side in (-1, 1):
        for i in range(0, st + 1, 4):
            if (i - st / 2) * side <= 0: continue
            for row, x in (('A', .1), ('C', .5)):
                LL.append(line(on_lower(i, x), riser[(side, row)], .03, '#dcd6c8', 'll'))
    bpy.ops.object.select_all(action='DESELECT')
    for o in LL: o.select_set(True)
    bpy.context.view_layer.objects.active = LL[0]; bpy.ops.object.join()
    K.trim(LL[0], 'none'); objs += fixed([LL[0]], (1,))
    ML[0]['lods'] = [0]
    # risers and carabiners
    for side in (-1, 1):
        objs.append(K.beam((side * .21, 0, .5), (side * .22, 0, RZ), .03, .14, '#22252a', 'riser'))
        objs.append(K.box((side * .21, 0, .47), (.05, .03, .08), '#9aa0a6', 'krab'))
    # ---- the pilot (facing −Y), seated in a pod harness
    SK, JK, TR, HM, BT = '#d6a789', '#c23b2c', '#2d3238', '#f4f1ea', '#4a3528'
    pod = blob((0, .08, .02), 1, '#2b2f35', scale=(.24, .55, .17), sub=2, rough=.05, seed=5, name='pod')
    for v in pod.data.vertices:
        if v.co.y < -.15: v.co.z -= (-.15 - v.co.y) * .5   # (the cocoon tapers down under the legs)
    objs.append(pod)
    objs.append(obox((0, .26, .32), (Vector((1, 0, 0)), Vector((0, math.cos(.35), -math.sin(.35))), Vector((0, math.sin(.35), math.cos(.35)))), (.38, .14, .6), '#2b2f35', 'back'))
    objs.append(tube((0, .1, .14), (0, .2, .6), .15, .17, JK, seg=8, name='torso'))
    objs.append(K.sphere((0, .2, .62), .17, JK, sub=1, scale=(1.15, .8, .7), name='chest'))
    objs.append(tube((0, .2, .66), (0, .2, .74), .05, .05, SK, seg=6, name='neck'))
    objs.append(K.sphere((0, .18, .86), .13, HM, sub=2, scale=(.95, 1.1, 1.0), name='helmet'))
    objs.append(K.box((0, .07, .84), (.16, .04, .06), '#22303a', 'visor'))
    for sd in (-1, 1):
        objs.append(tube((sd * .1, .02, .1), (sd * .11, -.45, .13), .075, .065, TR, seg=6, name='thigh'))
        objs.append(tube((sd * .11, -.45, .13), (sd * .12, -.62, -.25), .06, .05, TR, seg=6, name='shin'))
        objs.append(K.box((sd * .12, -.7, -.29), (.1, .22, .1), BT, 'boot'))
        objs.append(tube((sd * .2, .2, .58), (sd * .3, .1, .82), .055, .05, JK, seg=6, name='upperarm'))
        objs.append(tube((sd * .3, .1, .82), (sd * .3, .22, 1.08), .05, .045, JK, seg=6, name='forearm'))
        objs.append(K.sphere((sd * .3, .22, 1.11), .045, '#2b2f35', sub=1, name='glove'))
        objs.append(K.box((sd * .3, .22, 1.13), (.04, .04, .12), '#c23b2c', 'toggle'))
    objs.append(K.box((0, -.32, .02), (.32, .24, .12), '#c8b13a', 'reserve'))
    return paint(objs)


# ================================================================== 3. hot-air balloons
def balloon(scheme):
    """A hot-air balloon: a teardrop envelope 16 m tall, turned in 24 gores each bulging between its load tapes, its
    crown closed by the parachute vent; a skirt (scoop) under the mouth, the mouth ring, eight cables to the burner
    frame, the twin burner, four padded flexi-poles down to a wicker basket with a suede rim and runners. Origin: the
    bottom of the basket. scheme 'a': red and yellow gores; 'b': blue and white gores with a navy band at the equator."""
    objs = []
    BH, ZF, ZM = 1.15, 2.85, 4.1
    gores, sub = 24, 2
    seg = gores * sub
    key = [(1.75, 0), (2.4, 1.0), (3.5, 2.3), (4.8, 3.7), (6.0, 5.2), (6.95, 6.7), (7.6, 8.1), (7.92, 9.5), (7.95, 10.6),
           (7.7, 11.8), (7.05, 13.0), (5.95, 14.15), (4.4, 15.1), (2.6, 15.75), (.85, 16.0)]
    def catmull(P, n):
        out = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for k in range(n):
                t = k / n
                out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
        out.append(P[-1]); return out
    prof = catmull(key, 2)
    if scheme == 'a': cols = [C('#c8302a'), C('#f0c22e')]
    else: cols = [C('#2a5ca8'), C('#f2f2ee')]
    def ef(co, n):
        h = co.z - ZM
        g = int(((math.atan2(co.y, co.x)) % (2 * math.pi)) / (2 * math.pi / gores))
        c = cols[g % 2]
        if scheme == 'b' and 8.3 < h < 10.1: c = C('#1d2f5e')
        if h > 15.5: c = C('#c8302a') if scheme == 'a' else C('#1d2f5e')
        elif scheme == 'a' and h > 14.6: c = C('#c8302a')
        if h < 1.2: c = tuple(v * .82 for v in c)
        return c
    def envelope(prof, sub):
        """The envelope on the profile prof: gores × sub segments round (sub 2: each gore bulging between its tapes),
        closed at the crown by the vent."""
        seg = gores * sub
        V, F = [], []
        for r, h in prof:
            bulge = min(1., h / 1.5) * min(1., (16 - h) / 1.2)
            for k in range(seg):
                a = 2 * math.pi * k / seg
                rr = r * (1 - .035 * bulge) if sub > 1 and k % sub == 0 else r
                V.append((rr * math.cos(a), rr * math.sin(a), ZM + h))
        nr = len(prof)
        for i in range(nr - 1):
            for k in range(seg):
                a, b = i * seg + k, i * seg + (k + 1) % seg
                F.append((a, b, b + seg, a + seg))
        V.append((0, 0, ZM + prof[-1][1] + .12))
        for k in range(seg): F.append(((nr - 1) * seg + k, (nr - 1) * seg + (k + 1) % seg, len(V) - 1))
        env = mesh(V, F, '#c8342b', 'envelope')
        orient(env, lambda c: (0, 0, ZM + 8))
        tint_faces(env, ef); smooth(env); K.trim(env, 'none')
        return env
    objs += fixed([envelope(prof, sub)], (0,)) + fixed([envelope(key, 1)], (1,)) + fixed([envelope(key[::2] + ([key[-1]] if len(key) % 2 == 0 else []), 1)], (2,))
    # the mouth's inner face (seen from the basket)
    IV = [(r * .995 * math.cos(2 * math.pi * k / 24), r * .995 * math.sin(2 * math.pi * k / 24), ZM + h) for r, h in prof[:5] for k in range(24)]
    IF = [(i * 24 + (k + 1) % 24, i * 24 + k, (i + 1) * 24 + k, (i + 1) * 24 + (k + 1) % 24) for i in range(4) for k in range(24)]
    inner = mesh(IV, IF, '#5a2a24' if scheme == 'a' else '#24324e', 'inside')
    orient(inner, lambda c: (c.x * 3, c.y * 3, c.z)); objs.append(inner)
    # skirt (both faces)
    SV = [(r * math.cos(2 * math.pi * k / 24), r * math.sin(2 * math.pi * k / 24), ZM + h) for r, h in ((1.62, -1.05), (1.75, 0.)) for k in range(24)]
    SF = [(k, (k + 1) % 24, 24 + (k + 1) % 24, 24 + k) for k in range(24)]
    sk = mesh(SV, SF, '#2f3035', 'skirt', two=True); objs.append(sk)
    objs.append(torus((0, 0, ZM), 1.76, .035, '#9aa0a6', seg=24, sides=4, name='mouth'))
    # cables: the mouth ring to the burner frame's corners
    fc = [(sx * .45, sy * .45, ZF) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        p = (1.74 * math.cos(a), 1.74 * math.sin(a), ZM)
        q = fc[(k // 2) % 4]
        objs.append(line(p, q, .022, '#3a3d42', 'cable'))
    # the burner frame, the twin burner, the flexi-poles
    for i in range(4):
        a, b = fc[i], fc[(i + 1) % 4]
        objs.append(K.beam(a, b, .05, .05, '#b8bec4', 'frame'))
    for sx in (-.13, .13):
        objs.append(K.cylinder((sx, 0, ZF - .25), .12, .4, '#c9cdd2', seg=10, name='coil'))
        objs.append(K.cylinder((sx, 0, ZF + .15), .07, .12, '#7d8389', seg=8, name='jet'))
    objs.append(K.beam((-.45, 0, ZF), (.45, 0, ZF), .04, .04, '#b8bec4', 'gimbal'))
    for (x, y, z) in fc:
        objs.append(tube((x * 1.25, y * 1.05, BH), (x, y, z - .02), .045, .045, '#7a5a3a', seg=6, name='pole'))
    # the basket: wicker in courses (an alternating weave in its vertex colours), a suede rim, runners
    W, D = 1.3, 1.1
    bk = gbox((0, 0, BH / 2), (W, D, BH), '#a5814a', res=(.325, .275, BH / 6), name='basket')
    def wv(co, n):
        u = co.x if abs(n.y) > .5 else co.y
        row = int(math.floor(co.z / (BH / 6)))
        colm = int(math.floor((u + 2) / .3))
        c = C('#b18c55') if (row + colm) % 2 else C('#8f6c3e')
        if n.z > .9: c = C('#4a3a28')
        return clamp3([v * (1 + .08 * N3(co.x * 7, co.y * 7, co.z * 7)) for v in c])
    tint_faces(bk, wv); K.trim(bk, 'none'); bk['keep'] = True; objs.append(bk)
    for sx in (-1, 1):
        objs.append(K.box((0, sx * (D / 2 + .04), BH + .04), (W + .16, .1, .1), '#6b4a30', 'rim'))
        objs.append(K.box((sx * (W / 2 + .04), 0, BH + .04), (.1, D + .16, .1), '#6b4a30', 'rim'))
        objs.append(K.box((sx * .4, 0, .04), (.1, D + .1, .08), '#5a4632', 'runner'))
    for x, y in ((-.35, -.3), (.35, .3)):
        objs.append(K.cylinder((x, y, BH - .05), .17, .14, '#c9cdd2', seg=10, name='tank'))
    return paint(objs)


# ================================================================== 4–9. the roadside pieces
def snowpole():
    """A roadside snow pole, 3 m: a square yellow post, its upper half banded red and yellow (seen over a drift)."""
    w = .055; zs = [0, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0]
    V, F = [], []
    for z in zs: V += [(-w / 2, -w / 2, z), (w / 2, -w / 2, z), (w / 2, w / 2, z), (-w / 2, w / 2, z)]
    for i in range(len(zs) - 1):
        for k in range(4):
            a, b = i * 4 + k, i * 4 + (k + 1) % 4
            F.append((a, b, b + 4, a + 4))
    n = len(zs) - 1
    F.append(tuple(n * 4 + k for k in range(4)))
    o = outward(mesh(V, F, '#f0c22e', 'snowpole'))
    tint_faces(o, lambda co, nn: C('#c8302a') if co.z > 1.5 and int((co.z - 1.5) / .25) % 2 == 0 or nn.z > .9 else C('#f0c22e'))
    return paint([o])


def parapet():
    """A 4 m stone road parapet along +X (it tiles end to end): a rubble granite wall 0.45 m thick, 0.48 m high, under
    five dressed coping stones 0.5 m wide (0.6 m to the top), each a little different in height and tone. LODs by hand:
    lod1 the wall and plain coping blocks, lod2 the wall and one coping slab."""
    objs = []
    def body(res):
        o = gbox((0, 0, .24), (4.0, .45, .48), GR, res=res, name='parapet')
        for v in o.data.vertices:
            if abs(v.co.y) > .2 and 0 < v.co.z < .47 and abs(v.co.x) < 1.99:
                v.co.y += .012 * N3(v.co.x * 3, v.co.z * 3, 1) * (1 if v.co.y > 0 else -1)
        stone(o, GR, .3, var=.18, seed=401, lichen=.6, moss=.45, mz=.25, north=.3); K.trim(o, 'granite')
        return o
    rnd = random.Random(402)
    xs = [-2.0, -1.18, -.4, .45, 1.22, 2.0]
    cop0, cop1 = [], []
    for k in range(5):
        a, b = xs[k] + .008, xs[k + 1] - .008
        h = .12 + rnd.uniform(-.012, .012); tone = mix(GR3, GR, rnd.uniform(0, .5))
        for lst, bev in ((cop0, True), (cop1, False)):
            o = K.box(((a + b) / 2, 0, .48 + h / 2), (b - a, .5, h), GR3, 'coping')
            if bev: K.bevel(o, .018)
            stone(o, tone, .3 if bev else .0, var=.1, seed=403 + k, lichen=.7, moss=.3, mz=.1); K.trim(o, 'granite')
            lst.append(o)
    slab = K.box((0, 0, .54), (4.0, .5, .12), GR3, 'coping'); stone(slab, GR3, .0, var=.12, seed=408, lichen=.6); K.trim(slab, 'granite')
    b1 = body((4.0, .45, .48)); b2 = body((4.0, .45, .48))
    return fixed([body((.5, .45, .24))] + cop0, (0,)) + fixed([b1] + cop1, (1,)) + fixed([b2, slab], (2,))


def parapet_end():
    """The parapet's end post at a hairpin, ~1 m: a squat block (0.5 m square, its top chamfered) painted in yellow and
    black diagonal stripes on every face, standing on a granite plinth."""
    objs = []
    o = K.box((0, 0, .58), (.5, .5, .84), '#f0c22e', 'endpost')
    bm = bmesh.new(); bm.from_mesh(o.data)
    top = [v for v in bm.verts if v.co.z > .9]
    for v in top: v.co.x *= .8; v.co.y *= .8
    for v in top: v.co.z = 1.0
    for k in range(-6, 8):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, .16 + k * .17), plane_no=(.5, .5, .707))
    bm.to_mesh(o.data); bm.free()
    def sf(co, n):
        if n.z > .9: return C('#1b1b1c')
        s = (co.x * .5 + co.y * .5 + co.z * .707 - .16) / .17
        return C('#1b1b1c') if int(math.floor(s)) % 2 else C('#f0c22e')
    tint_faces(o, sf); K.trim(o, 'none'); objs.append(o)
    p = K.box((0, 0, .08), (.62, .62, .16), GR3, 'plinth'); K.bevel(p, .02)
    stone(p, GR3, .3, seed=410, lichen=.3, moss=.4, mz=.2); K.trim(p, 'granite'); objs.append(p)
    return objs


def trough():
    """A granite water trough, 2.4 × 0.75 m and 0.6 m high, cut from one block (its walls 0.13 thick), brimming; at its
    east end a small stele with a round head and an incised cross, an iron spout pipe pouring a thin stream into it;
    moss round the foot and on the wet rim."""
    objs = []
    L, W, H, t = 2.4, .75, .6, .13
    xc = -.25
    def ring(hw, hd, z): return [(xc - hw, -hd, z), (xc + hw, -hd, z), (xc + hw, hd, z), (xc - hw, hd, z)]
    V = ring(L / 2, W / 2, -.05) + ring(L / 2, W / 2, H) + ring(L / 2 - t, W / 2 - t, H) + ring(L / 2 - t, W / 2 - t, .18)
    F = []
    for k in range(4):
        a, b = k, (k + 1) % 4
        F.append((a, b, 4 + b, 4 + a))               # outer walls
        F.append((4 + a, 4 + b, 8 + b, 8 + a))       # the rim
        F.append((8 + a, 8 + b, 12 + b, 12 + a))     # inner walls
    F.append((15, 14, 13, 12))
    o = mesh(V, F, GR, 'trough')
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f in bm.faces:
        c = f.calc_center_median()
        inside = abs(c.x - xc) < L / 2 - t + .01 and abs(c.y) < W / 2 - t + .01 and c.z < H - .01
        want = (Vector((xc, 0, .4)) - c) if inside else (c - Vector((xc, 0, .2)))
        if abs(c.z - .18) < .01: want = Vector((0, 0, 1))
        if abs(c.z - H) < .01: want = Vector((0, 0, 1))
        if f.normal.dot(want) < 0: f.normal_flip()
    bm.to_mesh(o.data); bm.free()
    K.bevel(o, .035)
    K.subdivide(o, 1, simple=True)
    for v in o.data.vertices:
        v.co += Vector((N3(v.co.x * 4, v.co.y * 4, v.co.z * 4), N3(v.co.x * 4 + 5, v.co.y * 4, v.co.z * 4), N3(v.co.x * 4, v.co.y * 4 + 9, v.co.z * 4))) * .01
    stone(o, GR3, .3, var=.16, seed=420, lichen=.7, moss=.55, mz=.25, north=.4); K.trim(o, 'granite'); o['keep'] = True
    objs.append(o)
    w = K.box((xc, 0, .52), (L - 2 * t + .02, W - 2 * t + .02, .001), '#4f6a6e', 'water'); w['keep'] = True
    bm = bmesh.new(); bm.from_mesh(w.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .9], context='FACES'); bm.to_mesh(w.data); bm.free()
    K.tint_by(w, lambda co, n: mix('#3f5c66', '#6f8f96', .5 + .5 * N3(co.x * 3, co.y * 3, 1)))
    K.trim(w, 'none'); objs.append(w)
    # the stele
    sx = xc + L / 2 + .22
    st = gbox((sx, 0, .55), (.3, .62, 1.1), GR3, res=(.3, .2, .22), name='stele')
    for v in st.data.vertices:
        if v.co.z > 1.0:
            yy = v.co.y / .31; v.co.z = .9 + .2 * math.sqrt(max(0., 1 - yy * yy)) + .02
    stone(st, GR3, .3, var=.12, seed=421, lichen=.8, moss=.45, mz=.3); K.trim(st, 'granite'); st['keep'] = True; objs.append(st)
    objs.append(K.box((sx - .155, 0, .86), (.02, .05, .22), '#6d6a63', 'crossv'))
    objs.append(K.box((sx - .155, 0, .9), (.02, .16, .05), '#6d6a63', 'crossh'))
    objs.append(tube((sx - .14, 0, .66), (sx - .42, 0, .64), .025, .022, IRON, seg=6, name='spout'))
    objs.append(K.cylinder((sx - .44, 0, .62), .03, .04, IRON, seg=6, name='nozzle'))
    s = mesh([(sx - .455, -.02, .62), (sx - .425, -.02, .62), (sx - .44, -.012, .52), (sx - .45, -.012, .52)], [(0, 1, 2, 3)], '#b7d2d8', 'stream', two=True)
    for f in s.data.polygons: pass
    K.trim(s, 'none'); objs.append(s)
    objs.append(mesh([(sx - .45, .02, .62), (sx - .425, .02, .62), (sx - .44, .012, .52), (sx - .455, .012, .52)], [(0, 1, 2, 3)], '#b7d2d8', 'stream2', two=True))
    K.trim(objs[-1], 'none')
    return objs


def fieldgate():
    """A Breton field gate, 4 m along +X: two rough granite posts (1.5 m) and between them a five-bar timber gate (3.3 m,
    1.2 m high) — its heel and head stiles, a mid stile, a diagonal brace, iron strap hinges and a latch."""
    objs = []
    for k, x in enumerate((-1.84, 1.84)):
        # a dressed granite gatepost: squarish, a little tapering, its arrises worn, its head rounded off unevenly
        o = gbox((0, 0, .7), (1, 1, 1.64), GR, res=(.5, .5, .55), name='gatepost')
        for v in o.data.vertices:
            z = (v.co.z + .12)
            v.co.z = z - .12
            tp = 1 - .12 * max(0., v.co.z / 1.52)
            v.co.x *= .36 * tp; v.co.y *= .33 * tp
            if v.co.z > 1.4: v.co.z -= .06 * (abs(v.co.x) / .18 + abs(v.co.y) / .16) + .03 * N3(v.co.x * 9 + k, v.co.y * 9, 1)
            v.co += Vector((N3(v.co.x * 5 + k * 3, v.co.y * 5, v.co.z * 2), N3(v.co.x * 5, v.co.y * 5 + k * 3, v.co.z * 2), 0)) * .015
        K.bevel(o, .025)
        o.data.transform(Matrix.Translation(Vector((x, 0, 0))) @ Matrix.Rotation(.02 * (1 if k else -1), 4, 'Y'))
        stone(o, GR, .35, var=.16, seed=430 + k, lichen=1.0, moss=.6, mz=.35, north=.5); K.trim(o, 'lichen')
        objs += fixed([o], (0,))
        p = K.box((0, 0, .7), (.34, .31, 1.64), GR, 'gatepost')
        for v in p.data.vertices:
            if v.co.z > 1: v.co.x *= .88; v.co.y *= .88; v.co.z = 1.46
            else: v.co.z = -.12
        p.data.transform(Matrix.Translation(Vector((x, 0, 0))))
        stone(p, GR, .0, var=.12, seed=430 + k, lichen=1.0, moss=.6, mz=.35, north=.5); K.trim(p, 'lichen')
        objs += fixed([p], (1, 2))
    rnd = random.Random(431)
    x0, x1, z0, H = -1.62, 1.62, .14, 1.2
    def wood(o, f=None):
        f = f or rnd.uniform(.85, 1.12)
        tone = mix('#8a7a62', '#6b5a44', rnd.uniform(0, 1))
        K.tint_by(o, lambda co, n: clamp3([c * f * (1 + .07 * N3(co.x * 6, co.y * 6, co.z * 6)) for c in tone]))
        K.trim(o, 'timber'); return o
    bars = 5
    for k in range(bars):
        z = z0 + .06 + k * (H - .12) / (bars - 1)
        th = .12 if k == bars - 1 else .09
        objs += fixed([wood(K.box(((x0 + x1) / 2, 0, z), (x1 - x0, .05 if k < bars - 1 else .07, th), OAK3, 'bar'))], (0, 1, 2) if k % 2 == 0 else (0, 1))
    for x, w in ((x0 + .05, .1), (x1 - .05, .09), (0, .08)):
        objs += fixed([wood(K.box((x, .055, z0 + H / 2), (w, .06, H + .04), OAK3, 'stile'))], (0, 1, 2) if x else (0, 1))
    objs += fixed([wood(K.beam((x0 + .1, .055, z0 + .08), (x1 - .1, .055, z0 + H - .1), .06, .09, OAK3, 'brace'))], (0, 1, 2))
    n0 = len(objs)
    for z in (z0 + .1, z0 + H - .08):
        objs.append(K.box((x0 + .2, -.03, z), (.42, .012, .05), IRON, 'strap'))
        objs.append(K.box((-1.69, 0, z), (.06, .06, .08), IRON, 'pin'))
    objs.append(K.box((x1 - .06, -.035, z0 + H - .25), (.22, .015, .04), IRON, 'latch'))
    objs.append(K.box((1.69, -.0, z0 + H - .25), (.05, .05, .06), IRON, 'keep'))
    fixed(objs[n0:], (0,))
    return objs


def _cols(o, fn):
    """Corner colours by face from fn(face centre, normal, face index)."""
    me = o.data
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        c = fn(p.center, p.normal, p.index)
        for li in p.loop_indices: attr.data[li].color = (c[0], c[1], c[2], 1)
    return o


def sunflower():
    """One sunflower, ~1.6 m, instanced by the thousand: a three-sided stem, four folded leaves (both faces), a head facing
    −Y and nodding a little — a brown disc in ten petals, its back green. LOD0 58 tris, LOD1 ~26, LOD2 12."""
    STEM, LEAF, LEAF2, DISC, PET, BACK = C('#5e7a2e'), C('#4f7a2c'), C('#3e6324'), C('#4a2f17'), C('#f2c01e'), C('#6a8a34')
    HC = Vector((0, -.06, 1.44)); tilt = Matrix.Rotation(math.radians(-14), 3, 'X')
    def head(n, rc, rp, back_petals=True):
        V, F, cols = [], [], []
        def hp(x, z, y=0.): return tuple(HC + tilt @ Vector((x, y, z)))
        c0 = len(V)
        for k in range(n):
            a = 2 * math.pi * k / n; V.append(hp(rc * math.cos(a), rc * math.sin(a)))
        tips = len(V)
        for k in range(n):
            a = 2 * math.pi * (k + .5) / n; V.append(hp(rp * math.cos(a), rp * math.sin(a), .01))
        F.append(tuple(range(c0, c0 + n))); cols.append(DISC)                     # the disc, facing −Y
        for k in range(n):
            F.append((c0 + k, tips + k, c0 + (k + 1) % n)); cols.append(PET)
        F.append(tuple(range(c0, c0 + n))[::-1]); cols.append(BACK)               # its back
        if back_petals:
            for k in range(n):
                F.append((c0 + k, tips + k, c0 + (k + 1) % n)[::-1]); cols.append(mix(PET, BACK, .45))
        return V, F, cols
    def stem(sides, r):
        V, F = [], []
        for z, rr in ((0, r), (HC.z - .05, r * .7)):
            for k in range(sides):
                a = 2 * math.pi * k / sides + .3
                V.append((rr * math.cos(a), rr * math.sin(a) + (HC.y + .04) * z / HC.z, z))
        for k in range(sides): F.append((k, (k + 1) % sides, sides + (k + 1) % sides, sides + k))
        return V, F
    def leaf(z, ang, L, w, droop):
        d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0))
        b = Vector((0, 0, z)) + d * .02
        return [tuple(b), tuple(b + d * L * .45 + s * w / 2 + Vector((0, 0, .04))), tuple(b + d * L + Vector((0, 0, -droop))), tuple(b + d * L * .45 - s * w / 2 + Vector((0, 0, .04)))], [(0, 1, 2), (0, 2, 3)]
    def build(nh, rc, rp, leaves, sides, bp=True, name='sunflower'):
        V, F, cols = [], [], []
        sv, sf = stem(sides, .022)
        V += sv; F += sf; cols += [STEM] * len(sf)
        for (z, a, L, w, dr) in leaves:
            lv, lf = leaf(z, a, L, w, dr); o = len(V); V += lv
            F += [tuple(o + i for i in f) for f in lf]; cols += [LEAF] * 2
            F += [tuple(o + i for i in f)[::-1] for f in lf]; cols += [LEAF2] * 2
        hv, hf, hc = head(nh, rc, rp, bp); o = len(V); V += hv
        F += [tuple(o + i for i in f) for f in hf]; cols += hc
        ob = K.from_pydata(V, F, '#5e7a2e', name)
        _cols(ob, lambda c, n, i: cols[i]); K.trim(ob, 'none')
        return ob
    LV = [(.45, .4, .4, .26, .1), (.72, 3.6, .38, .24, .1), (.98, 1.9, .32, .2, .07), (1.2, 5.0, .26, .16, .05)]
    l0 = build(10, .1, .19, LV, 3)
    l1 = build(6, .1, .19, LV[:2], 3, bp=False)
    # lod2: a stem quad (both faces) and the head as a hexagon (front yellow/brown, back green)
    V = [(-.02, 0, 0), (.02, 0, 0), (.02, HC.y, HC.z), (-.02, HC.y, HC.z)]
    F = [(0, 1, 2, 3), (3, 2, 1, 0)]; cols = [STEM, STEM]
    o = len(V)
    for k in range(6):
        a = 2 * math.pi * k / 6; V.append(tuple(HC + tilt @ Vector((.17 * math.cos(a), 0, .17 * math.sin(a)))))
    F.append(tuple(range(o, o + 6))); cols.append(PET)
    F.append(tuple(range(o, o + 6))[::-1]); cols.append(BACK)
    l2 = K.from_pydata(V, F, '#5e7a2e', 'sunflower2'); _cols(l2, lambda c, n, i: cols[i]); K.trim(l2, 'none')
    return {0: [l0], 1: [l1], 2: [l2]}


def maize():
    """One maize plant, ~2.2 m, instanced by the thousand: a three-sided stalk, five long arching leaves (both faces), a
    husked cob, a tassel of three spikes. LOD0 ~48 tris, LOD1 ~22, LOD2 a cross of two quads (8)."""
    ST, LF, LF2, TS, CB = C('#6c8a36'), C('#5f8a32'), C('#4a6e28'), C('#c9b25a'), C('#a9b05a')
    def stalk(V, F, cols, sides=3, r=.025, top=2.0):
        o = len(V)
        for z, rr in ((0, r), (top, r * .5)):
            for k in range(sides):
                a = 2 * math.pi * k / sides; V.append((rr * math.cos(a), rr * math.sin(a), z))
        for k in range(sides): F.append((o + k, o + (k + 1) % sides, o + sides + (k + 1) % sides, o + sides + k)); cols.append(ST)
    def leaf(V, F, cols, z, ang, L, segs=2):
        d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0)); w = .1
        b = Vector((0, 0, z))
        if segs == 2:
            pts = [b + s * w / 2, b - s * w / 2, b + d * L * .5 + Vector((0, 0, L * .3)) + s * w * .55, b + d * L * .5 + Vector((0, 0, L * .3)) - s * w * .55, b + d * L + Vector((0, 0, L * .02))]
            fs = [(0, 1, 3, 2), (2, 3, 4)]
        else:
            pts = [b + s * w / 2, b - s * w / 2, b + d * L * .8 + Vector((0, 0, L * .2))]
            fs = [(0, 1, 2)]
        o = len(V); V += [tuple(p) for p in pts]
        for f in fs: F.append(tuple(o + i for i in f)); cols.append(LF)
        for f in fs: F.append(tuple(o + i for i in f)[::-1]); cols.append(LF2)
    def tassel(V, F, cols, n=3):
        for k in range(n):
            a = 2 * math.pi * k / n + .4
            o = len(V); V += [(0, 0, 1.95), (.02 * math.cos(a + 1.5), .02 * math.sin(a + 1.5), 2.0), (.18 * math.cos(a), .18 * math.sin(a), 2.22)]
            F.append((o, o + 1, o + 2)); cols.append(TS); F.append((o + 2, o + 1, o)); cols.append(TS)
    def make(leaves, segs, nt, cob, name):
        V, F, cols = [], [], []
        stalk(V, F, cols)
        for z, a, L in leaves: leaf(V, F, cols, z, a, L, segs)
        tassel(V, F, cols, nt)
        if cob:
            o = len(V); b = Vector((.03, -.02, 1.05)); t = Vector((.1, -.07, 1.32))
            for p, r in ((b, .035), (t, .012)):
                for k in range(3):
                    a = 2 * math.pi * k / 3; V.append(tuple(p + Vector((r * math.cos(a), r * math.sin(a), 0))))
            for k in range(3): F.append((o + k, o + (k + 1) % 3, o + 3 + (k + 1) % 3, o + 3 + k)); cols.append(CB)
        ob = K.from_pydata(V, F, '#6c8a36', name); _cols(ob, lambda c, n, i: cols[i]); K.trim(ob, 'none')
        return ob
    LV = [(.45, .3, 1.0), (.75, 2.6, 1.05), (1.05, 4.4, .95), (1.35, 1.2, .85), (1.65, 3.5, .7)]
    l0 = make(LV, 2, 3, True, 'maize')
    l1 = make(LV[:4], 1, 2, False, 'maize1')
    V, F = [], []
    for a in (.3, .3 + math.pi / 2):
        d = Vector((math.cos(a), math.sin(a), 0)); o = len(V)
        V += [tuple(-d * .05), tuple(d * .05), tuple(d * .42 + Vector((0, 0, 1.15))), (0, 0, 2.2), tuple(-d * .42 + Vector((0, 0, 1.15)))]
        F += [(o, o + 1, o + 2, o + 3, o + 4), (o + 4, o + 3, o + 2, o + 1, o)]
    l2 = K.from_pydata(V, F, '#6c8a36', 'maize2')
    K.tint_by(l2, lambda co, n: mix('#5a7e30', '#a5a24c', max(0., min(1., co.z / 2.2)) ** 2)); K.trim(l2, 'none')
    return {0: [l0], 1: [l1], 2: [l2]}


# ================================================================== 10. the café terrace
def cafe():
    """A café terrace for a village square, ~6 × 3 m: three round bistro tables (grey marble tops on cast-iron pedestals)
    with two or three painted metal chairs each, a cream parasol with a blue scalloped valance over the middle one,
    cups and a carafe, a chalk A-board menu at the front corner. LODs by hand (lod1 plain chairs and tables, lod2
    blocks), so no chair loses its seat to the planner."""
    CH = '#2f6f8f'
    T = [(-2.0, .15), (0.0, -.1), (2.05, .2)]
    seats = {0: (-math.pi / 2, math.pi / 2 + .3, math.pi * .95), 1: (-math.pi / 2 - .5, math.pi / 2 - .2, .0), 2: (math.pi / 2 + .2, -math.pi / 2 + .4)}
    def table(x, y, d):
        if d == 2: return [K.cylinder((x, y, .7), .32, .05, '#c9c6bf', seg=6, name='top'), K.box((x, y, .35), (.08, .08, .7), '#2b2c2e', 'ped')]
        out = [K.cylinder((x, y, .72), .32, .03, '#c9c6bf', seg=18 if d == 0 else 10, name='top')]
        if d == 0:
            out += [K.cylinder((x, y, .7), .3, .02, '#3a3c3f', seg=12, name='rim'), K.cylinder((x, y, .04), .035, .66, '#2b2c2e', seg=6, name='ped', caps=False)]
            for k in range(3):
                a = 2 * math.pi * k / 3 + .4
                out.append(K.beam((x, y, .06), (x + .26 * math.cos(a), y + .26 * math.sin(a), .015), .04, .03, '#2b2c2e', 'foot'))
        else:
            out += [K.box((x, y, .37), (.06, .06, .7), '#2b2c2e', 'ped'), K.box((x, y, .02), (.4, .4, .04), '#2b2c2e', 'base')]
        return out
    def chair(x, y, yaw, d):
        out = []
        if d == 2:
            out += [K.box((0, 0, .22), (.38, .38, .44), CH, 'seat'), K.box((0, .17, .66), (.36, .04, .44), CH, 'back')]
        elif d == 1:
            out.append(K.cylinder((0, 0, .44), .2, .03, CH, seg=8, name='seat'))
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                out.append(K.box((.16 * math.cos(a), .16 * math.sin(a), .22), (.025, .025, .44), CH, 'leg'))
            out.append(mesh([(-.17, .18, .47), (.17, .18, .47), (.15, .2, .86), (-.15, .2, .86)], [(0, 1, 2, 3)], CH, 'back', two=True))
        else:
            out.append(K.cylinder((0, 0, .44), .2, .03, CH, seg=12, name='seat'))
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                out.append(tube((.15 * math.cos(a), .15 * math.sin(a), .44), (.19 * math.cos(a), .19 * math.sin(a), 0), .013, .012, CH, seg=4, name='leg', caps=False))
            # the back: a bent bow behind (+Y) the seat, with two curved slats (both faces)
            bow = [(.19 * math.cos(math.pi / 2 - .95 + 1.9 * i / 6), .19 * math.sin(math.pi / 2 - .95 + 1.9 * i / 6) + .02, .47 + .4 * math.sin(math.pi * i / 6) ** .5) for i in range(7)]
            out.append(sweep(bow, [.014] * 7, CH, seg=4, name='bow', cap=False))
            for zz in (.62, .74):
                pts = [(.185 * math.cos(math.pi / 2 - .8 + 1.6 * i / 4), .185 * math.sin(math.pi / 2 - .8 + 1.6 * i / 4) + .03, zz) for i in range(5)]
                V = [(p[0], p[1], p[2] - .04) for p in pts] + [(p[0], p[1], p[2] + .04) for p in pts]
                out.append(mesh(V, [(i, i + 1, 6 + i, 5 + i) for i in range(4)], CH, 'slat', two=True))
        xform(out, rotz(yaw, (x, y, 0)))
        return out
    def parasol(d):
        px, py = T[1]; out = []
        n, Rp, hz = 8, 1.45, 2.35
        out.append(K.cylinder((px, py, .735), .025, 1.75, '#d9d4c6', seg=6 if d == 0 else 4, name='pole'))
        V = [(px, py, hz + .45)]
        for k in range(n):
            a = 2 * math.pi * k / n; V.append((px + Rp * math.cos(a), py + Rp * math.sin(a), hz))
        if d == 0:
            for k in range(n):   # (the canvas sags between the ribs)
                a = 2 * math.pi * (k + .5) / n; r = Rp * math.cos(math.pi / n) * .55
                V.append((px + r * math.cos(a), py + r * math.sin(a), hz + .45 * .55 - .03))
            F = []
            for k in range(n):
                F += [(0, 1 + k, 1 + n + k), (0, 1 + n + k, 1 + (k + 1) % n), (1 + k, 1 + (k + 1) % n, 1 + n + k)]
        else:
            F = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        can = mesh(V, F, '#ece5d2', 'canopy'); orient(can, lambda c: (px, py, hz - 2)); K.trim(can, 'none'); out.append(can)
        und = mesh(V, F, '#b9b19c', 'under'); orient(und, lambda c: (px, py, hz + 3)); K.trim(und, 'none'); out.append(und)
        VV, FF = [], []
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            p0 = (px + Rp * math.cos(a0), py + Rp * math.sin(a0)); p1 = (px + Rp * math.cos(a1), py + Rp * math.sin(a1))
            m_ = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            o = len(VV)
            if d == 0:
                VV += [(p0[0], p0[1], hz), (p1[0], p1[1], hz), (p1[0], p1[1], hz - .2), (m_[0], m_[1], hz - .26), (p0[0], p0[1], hz - .2)]
                FF.append((o, o + 4, o + 3, o + 2, o + 1))
            else:
                VV += [(p0[0], p0[1], hz), (p1[0], p1[1], hz), (p1[0], p1[1], hz - .22), (p0[0], p0[1], hz - .22)]
                FF.append((o, o + 3, o + 2, o + 1))
        out.append(mesh(VV, FF, '#2a5ca8', 'valance', two=True)); K.trim(out[-1], 'none')
        if d == 0:
            for k in range(n):
                a = 2 * math.pi * k / n
                out.append(K.beam((px, py, hz + .44), (px + Rp * math.cos(a), py + Rp * math.sin(a), hz - .01), .02, .02, '#d9d4c6', 'rib'))
            out.append(K.sphere((px, py, hz + .5), .05, '#d9d4c6', sub=2, name='finial'))
        return out
    def aboard(d):
        out = []
        ax, ay = 2.75, -1.25
        for s_ in (-1, 1):
            a = Vector((ax, ay + s_ * .25, 0)); b = Vector((ax, ay + s_ * .03, .95))
            if d < 2:
                for dx in (-.28, .28):
                    out.append(K.beam(a + Vector((dx, 0, 0)), b + Vector((dx, 0, 0)), .04, .04, OAK2, 'leg'))
            pa, pb = (a + (b - a) * .18, a + (b - a) * .92) if d < 2 else (a, b)
            nrm = Vector((0, s_, 0)); hw = .26 if d < 2 else .3
            V = [tuple(v + nrm * .012) for v in (pa + Vector((-hw, 0, 0)), pa + Vector((hw, 0, 0)), pb + Vector((hw, 0, 0)), pb + Vector((-hw, 0, 0)))]
            bd = mesh(V, [(0, 1, 2, 3)], '#26302b' if d < 2 else OAK2, 'board')
            if bd.data.polygons[0].normal.y * s_ < 0: bd.data.flip_normals()
            out.append(bd)
            if d == 0:
                for k, zz in enumerate((.35, .5, .62, .74)):
                    pz = a + (b - a) * (zz / .95)
                    out.append(K.box((pz.x - .05 + .04 * (k % 2), pz.y + s_ * .02, pz.z), (.32 - .08 * (k % 2), .005, .025), '#e9e6dc', 'chalk'))
        if d == 0: out.append(K.box((ax, ay, .9), (.6, .1, .05), OAK2, 'hinge'))
        return out
    L = {}
    for d in range(3):
        objs = []
        for x, y in T: objs += table(x, y, d)
        for i, (x, y) in enumerate(T):
            for a in seats[i]:
                cx, cy = x + .58 * math.cos(a), y + .58 * math.sin(a)
                objs += chair(cx, cy, math.atan2(cy - y, cx - x) - math.pi / 2, d)   # (each chair's back away from its table)
        if d == 0:
            for x, y in ((-2.1, .05), (-1.88, .25), (0.1, -.2), (2.0, .1)):
                objs.append(K.cylinder((x, y, .735), .04, .06, '#f1eee6', seg=8, name='cup'))
                objs.append(K.cylinder((x, y, .735), .07, .006, '#f1eee6', seg=8, name='saucer'))
            objs.append(lathe((0, 0, 0), [(.05, 0), (.06, .08), (.03, .2), (.025, .24)], '#bcd6cf', seg=8, name='carafe'))
            objs[-1].data.transform(Matrix.Translation(Vector((-.12, .02, .735))))
        objs += parasol(d) + aboard(d)
        L[d] = paint(objs)
    return L


# ================================================================== 11. the pollarded plane tree
def planetree():
    """A pollarded plane tree (platane taillé en tête de chat), ~8 m: a flaring trunk in mottled grey, cream and olive
    bark, four stout limbs ending in knuckled pollard heads, under a compact umbrella crown of shoots (one lumpy blob,
    deep green below, lighter above)."""
    objs = []
    BG, BC, BO, BGG = C('#86836f'), C('#e4ddc0'), C('#6c6a3e'), C('#b2b095')
    def bark(co, n):
        a = N3(co.x * 3.1, co.y * 3.1, co.z * 2.2); b = N3(co.x * 1.7 + 7, co.y * 1.7, co.z * 1.4 + 3)
        c = BC if a > .06 else BO if a < -.13 else (BGG if b > 0 else BG)
        return clamp3([v * (.92 + .12 * N3(co.x * 6, co.y * 6, co.z * 6)) for v in c])
    prof = [(.62, -.1), (.46, .15), (.36, .45), (.32, .8), (.3, 1.2), (.29, 1.6), (.285, 2.0), (.29, 2.4), (.31, 2.75), (.33, 3.0), (.3, 3.2), (.2, 3.4)]
    t = lathe((0, 0, 0), prof, BG, seg=16, name='trunk', cap=False)
    for v in t.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        r = 1 + .12 * math.sin(a * 3 + 1) * max(0., 1 - v.co.z / .8) + .05 * N3(v.co.x * 3, v.co.y * 3, v.co.z * 2)
        v.co.x *= r; v.co.y *= r
        v.co.x += .06 * math.sin(v.co.z * 1.1)
    K.tint_by(t, bark); K.dirt(t, .3); smooth(t); K.trim(t, 'none'); t['keep'] = True
    objs.append(t)
    heads = [(1.25, .35, 5.1), (-.9, 1.05, 5.35), (-.75, -1.05, 5.0), (.3, -1.25, 5.45), (.15, .2, 5.6)]
    for k, (hx, hy, hz) in enumerate(heads):
        base = Vector((.14 * math.cos(math.atan2(hy, hx)), .14 * math.sin(math.atan2(hy, hx)), 3.0))
        tip = Vector((hx, hy, hz))
        mid = base + (tip - base) * .45 + Vector((0, 0, .25))
        pts = [base, base + (mid - base) * .5, mid, mid + (tip - mid) * .55, tip]
        rs = [.18, .16, .145, .13, .12]
        o = sweep(pts, rs, BG, seg=7, name='limb', cap=False); K.tint_by(o, bark); K.dirt(o, .25); smooth(o); K.trim(o, 'none'); objs.append(o)
        kn = blob(tuple(tip + Vector((0, 0, .1))), .25, BG, scale=(1.1, 1.0, .9), sub=2, rough=.45, nscale=3, seed=440 + k, name='knuckle')
        K.tint_by(kn, lambda co, n: clamp3([v * .9 for v in bark(co, n)])); K.dirt(kn, .5); K.trim(kn, 'none'); objs.append(kn)
    # the crown: an umbrella of shoots (a flattened icosphere, billowed by noise)
    cr = K.sphere((0, 0, 0), 1, '#4d6b2e', sub=4, name='crown')
    for v in cr.data.vertices:
        p = v.co.copy(); n = p.normalized()
        bill = 1 - abs(noise.noise(Vector((p.x * 2.6 + 3, p.y * 2.6, p.z * 2.6))))
        d = .32 * bill ** 2 + .07 * (1 - abs(noise.noise(Vector((p.x * 6, p.y * 6, p.z * 6 + 2))))) + .05 * noise.noise(Vector((p.x * 3, p.y * 3, p.z * 3 + 9)))
        p = n * (1 + d)
        z = p.z * (1.6 if p.z > 0 else .6)
        v.co = Vector((p.x * 3.4, p.y * 3.25, 6.4 + z))
    G1, G2, G3 = C('#3d5a26'), C('#5f8034'), C('#7c9a44')
    def leaf(co, n):
        h = (co.z - 5.6) / 2.8
        v = N3(co.x * .9, co.y * .9, co.z * .9) * .5 + .5
        c = mix(G1, G2, max(0., min(1., h * .9 + .1)))
        c = mix(c, G3, max(0., v - .55) * 1.5 * max(0., n.z))
        if n.z < -.3: c = tuple(x * .72 for x in c)
        return clamp3(c)
    K.tint_by(cr, leaf); K.dirt(cr, .6); smooth(cr); K.trim(cr, 'none'); cr['keep'] = True
    objs.append(cr)
    # lod2: the limbs as one stub up into the crown
    st = tube((0, 0, 3.2), (0, 0, 5.6), .3, .2, BG, seg=6, name='stub', caps=False); K.tint_by(st, bark); K.trim(st, 'none')
    objs += fixed([st], (2,))
    return objs


# ================================================================== export (country.export_kit, plus hand-made LODs)
LODS = (1.0, .35, .12)
SCALE = 500   # positionScale: 2 mm steps (int16: ±65 m) — the small pieces' edges stay straight (kit-loader.js takes any scale)


def fixed(objs, lods):
    """Mark objects as hand-made LOD geometry: in exactly these LODs, never decimated or dropped."""
    for o in objs: o['lods'] = list(lods); o['keep'] = True; o['nodec'] = True
    return objs


def export_kit(path, assets, note='', scale=SCALE):
    """country.export_kit, where an asset may also be {0: objs, 1: objs, 2: objs} (its LODs all made by hand), or carry
    objects marked by fixed() (in those LODs only, as they are); the rest of a list asset is planned by country.lod_plan,
    aiming at the LOD's fraction of the full-detail count."""
    for a in assets.values():
        for i, o in enumerate(a if isinstance(a, list) else [o for v in a.values() for o in v]): o.name = f'p{id(o)}_{i}'
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'uvScale': 64, 'trims': K.TRIM_CELLS, 'note': note, 'assets': {}}
    stats = {}
    for name, objs in assets.items():
        if isinstance(objs, list):
            for o in objs:
                if 'lods' in o: o['lodonly'] = True   # (outside lod_plan's own count)
            full0 = sum(CT.ntri(o) for o in objs if ('lods' in o and 0 in o['lods']) or ('lods' not in o and not o.get('lodonly')))
        for k, frac in enumerate(LODS):
            if isinstance(objs, dict): plan = [(o, 1.) for o in objs[k]]
            else:
                mine = [o for o in objs if (k in o['lods'] if 'lods' in o else (not o.get('lodonly') if k == 0 else not o.get('only0')))]
                if k == 0: plan = [(o, 1.) for o in mine]
                else:
                    own = sum(CT.ntri(o) for o in mine if not o.get('lodonly'))
                    plan = CT.lod_plan(mine, frac * full0 / max(1, own), k)
            groups = {}
            for o, r in plan: groups.setdefault(round(r, 3), []).append(o)
            P, N, Cc, T, UV = [], [], [], [], []
            for r, os_ in groups.items():
                a = K._triangles(os_, r)
                P += a[0]; N += a[1]; Cc += a[2]; T += a[3]; UV += a[4]
            key = name if k == 0 else f'{name}-lod{k}'
            out['assets'][key] = K._pack(P, N, Cc, scale, T, UV)
            stats[key] = len(P) // 3
    full = path if os.path.isabs(path) else os.path.join(K.ROOT, path)
    import json
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: {os.path.getsize(full) / 1e6:.2f} MB')
    for name in assets:
        print(f'    {name:24s} ' + ' / '.join(str(stats[k]) for k in (name, f'{name}-lod1', f'{name}-lod2') if k in stats))
    return stats


# (two files, each under the asset lint's 2 MB: ~68 bytes a full-detail triangle with its LODs)
FILES = {
    'models/longvalley/country-life.json': ('the ferry, the paraglider, the balloons', [
        ('lv_lferry', ferry), ('lv_lparaglider', paraglider), ('lv_lballoon_a', lambda: balloon('a')), ('lv_lballoon_b', lambda: balloon('b'))]),
    'models/longvalley/country-life2.json': ('the roadside and village pieces: snow pole, parapet and its end, trough, field gate, sunflower, maize, café terrace, plane tree', [
        ('lv_lsnowpole', snowpole), ('lv_lparapet', parapet), ('lv_lparapet_end', parapet_end), ('lv_ltrough', trough), ('lv_lfieldgate', fieldgate),
        ('lv_lsunflower', sunflower), ('lv_lmaize', maize), ('lv_lcafe', cafe), ('lv_lplanetree', planetree)]),
}

if __name__ == '__main__':
    only = sys.argv[1:]
    for path, (what, items) in FILES.items():
        if only and not any(o in path for o in only): continue
        K.reset(7)
        assets = {}
        for name, fn in items:
            random.seed(sum(map(ord, name)))
            assets[name] = fn()
        export_kit(path, assets, note=f'Long Valley — the countryside life, {what} (tools/blender/longvalley/life.py)')
