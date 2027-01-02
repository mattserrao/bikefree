"""Build the bikefree rider + road bike in Blender and export models/rider.json + the texture atlases.

Run with the bpy module:   python tools/build_rider.py        (pip install bpy pillow numpy; Python 3.13)
or headless Blender:       blender --background --python tools/build_rider.py   (needs pillow + numpy in Blender's Python)

Semi-realistic rider (rider-test, Nov 2026): one skinned mesh, one draw call.
  - Bones (flat, all in model space): bike (rocks side to side when standing), wheelF, wheelR, crank,
    pelvis, chest, head, upperArm/forearm/hand L+R, thigh/shin/foot L+R. The app poses them every frame
    (js/world/rider.js): two-bone IK for legs (hip → ankle on the pedal) and arms (shoulder → wrist on the
    hoods or drops), and three postures: seated, standing and pumping, and the descending tuck.
  - The body is metaball blobs (trunk + arms, each leg, head, hands, shoes), decimated, with smooth skin
    weights blended between neighbouring bones. The bike parts are rigid.
  - Every vertex has a UV into one atlas (models/rider-atlas.png; the pacer's kit is models/pacer-atlas.png),
    painted here from code: kit panels, pockets and back print, socks, shoes, helmet, frame decals, rim
    decals, bar tape, chain, bottle label, head-unit screen. Projections: cylindrical (limbs, trunk,
    bottle), side-on (frame, shoes; left side mirrored so text reads), polar (rims, rotors), spherical
    (head, helmet), along-the-path (tape, chain), and flat swatches.
  - Per vertex: baked ambient occlusion (ray cast in the rest pose) and a specular strength (aShade).
Blender axes: X = rider's right, Y = forward, Z = up. Exported in three.js axes (x = -X, y = Z, z = Y).
"""
import bpy, bmesh, math, json, base64, struct, os, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'models', 'rider.json')
VARIANTS_DIR = os.path.join(ROOT, 'models', 'bike')   # [1.3.0] frame shapes, the TT cockpit, wheelsets: one file each
ATLAS_OUT = {'rider': os.path.join(ROOT, 'models', 'rider-atlas.png'), 'pacer': os.path.join(ROOT, 'models', 'pacer-atlas.png')}
ATLAS = 2048          # atlas width; the height is set by packing (ATLAS_H)
ATLAS_H = 2048
random.seed(7)

scn = bpy.context.scene
COL = bpy.data.collections.get('BikefreeRider') or bpy.data.collections.new('BikefreeRider')
if COL.name not in [c.name for c in scn.collection.children]:
    scn.collection.children.link(COL)
for o in list(COL.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def V(*a): return Vector(a)


# =====================================================================================================
# Rig: rest pose (seated on the hoods, crank with the right pedal forward). All in Blender axes.
# =====================================================================================================
RH = V(0, -0.41, 0.335); FH = V(0, 0.575, 0.335); BB = V(0, 0.0, 0.27)
ST = V(0, -0.165, 0.84); HT = V(0, 0.47, 0.87); HB = V(0, 0.515, 0.72)
CR = 0.1725                      # crank length
WHEEL_R = 0.336                  # tyre outer radius
PEDX = 0.095                     # cleat / pedal centre, sideways from the bike's centre line
THIGH, SHIN = 0.445, 0.435
UPPER, FORE = 0.29, 0.27
REST_CRANK = math.pi / 2         # right pedal forward (right leg phase 0, left phase pi)
CLEAT = V(0, 0.100, -0.076)      # the pedal spindle in the foot's own frame (from the ankle; the sole level)
# ([1.26.1] the same on both feet: the ankle had stood at one place over the pedal whatever the foot's tilt, so one shoe was
#  built 33 mm deep under the ankle and the other 70)
HC = V(0, -0.165, 1.03)          # hip centre (pelvis bone)
LB = V(0, -0.125, 1.12)          # lumbar (chest bone pivot)
SIDES = {'R': 1, 'L': -1}
# [1.5.1] (owner: the rider "a bit … alien-like" — "Head, neck, helmet", "Body build", "Pose") the upper body leans 7°
# further over the bars about the lumbar joint (the elbows bend more, the back flatter); the head sits closer on a shorter
# neck, 10 % bigger; the shoulders broader. lean(p) turns a point of the chest (by its height: the hips stay) with it.
LEAN = math.radians(7)
OLD_NB, OLD_HEADC = V(0, 0.255, 1.365), V(0, 0.41, 1.49)
HEAD_K = 0.95                    # ([riders and fans] was 1.1: the helmet and all on the head, sized to a head of true proportions)
HEAD_FIT, HEAD_PITCH, HEAD_SHIFT = 1.08, -0.175, (0.0, 0.024)      # (its size against MakeHuman's own; tilted back as the helmet is, rad; forward and up, to sit in the helmet)      # ([riders and fans] MakeHuman's head: its size against its own, how far it is thrown back to look up the road, rad)


def lean(p, full=False):
    p = V(*p); r = p - LB
    w = 1.0 if full else max(0.0, min(1.0, (p.z - (LB.z - 0.03)) / 0.14)); w = w * w * (3 - 2 * w)
    t = LEAN * w
    return LB + V(r.x, r.y * math.cos(t) + r.z * math.sin(t), -r.y * math.sin(t) + r.z * math.cos(t))


NB = lean(OLD_NB, True)          # neck base (head bone pivot)
_nd = (lean(OLD_HEADC, True) - NB)
HEADC = NB + _nd.normalized() * (_nd.length - 0.028) + V(0, 0, 0.012)   # centre of the head (a shorter neck; the head held up)
HEAD_M = Matrix.Translation(HEADC) @ Matrix.Scale(HEAD_K, 4) @ Matrix.Translation(-OLD_HEADC)


def hm(p):
    """A point of the head (as built at the old head's place) → where the head is now."""
    return HEAD_M @ V(*p)


def ankle_pitch(a):
    """Toe-down ankling through the pedal stroke (rad), same as the app."""
    return 0.1 + 0.18 * math.sin(a)


def pedal_at(s, a):
    return BB + V(s * PEDX, math.sin(a) * CR, math.cos(a) * CR)


def rot_x(t):
    """Toe-down by t (three.js rotation about +x == Blender rotation about -X)."""
    return Matrix.Rotation(-t, 3, 'X')


def ik2(A, T, l1, l2, pole):
    d = T - A; L = min(l1 + l2 - 1e-4, d.length); dn = d.normalized()
    k = math.acos(max(-1, min(1, (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L))))
    p = (pole - dn * pole.dot(dn)).normalized()
    return A + (dn * math.cos(k) + p * math.sin(k)) * l1


J = {'HC': HC, 'LB': LB, 'NB': NB, 'HEADC': HEADC}
for side, s in SIDES.items():
    a = REST_CRANK + (0 if side == 'R' else math.pi)
    J['HIP' + side] = HC + V(s * 0.09, 0, 0)
    J['PEDAL' + side] = pedal_at(s, a)
    J['ANKLE' + side] = J['PEDAL' + side] - rot_x(ankle_pitch(a)) @ CLEAT
    J['KNEE' + side] = ik2(J['HIP' + side], J['ANKLE' + side], THIGH, SHIN, V(0, 1, 0))
    J['TOE' + side] = J['ANKLE' + side] + rot_x(ankle_pitch(a)) @ V(0, 0.2, -0.07)
    J['SH' + side] = lean(V(s * 0.188, 0.235, 1.335), True)   # ([1.5.1] broader shoulders, leaning with the chest)
    J['G' + side] = V(s * 0.21, 0.666, 0.952)              # palm on top of the hood
    J['WR' + side] = J['G' + side] + V(-s * 0.004, -0.07, 0.016)
    J['ELB' + side] = ik2(J['SH' + side], J['WR' + side], UPPER, FORE, V(s * 0.7, -0.3, -1).normalized())
    J['D' + side] = V(s * 0.222, 0.612, 0.80)              # palm on the drops
ELBOW_POLE = {s: V(SIDES[s] * 0.7, -0.3, -1).normalized() for s in SIDES}

BONES = ['bike', 'wheelF', 'wheelR', 'crank', 'pelvis', 'chest', 'head',
         'upperArmL', 'forearmL', 'handL', 'upperArmR', 'forearmR', 'handR',
         'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR']
BI = {n: i for i, n in enumerate(BONES)}
PIVOT = {'bike': V(0, 0, 0), 'wheelF': FH, 'wheelR': RH, 'crank': BB, 'pelvis': HC, 'chest': LB, 'head': NB}
SEG = {'pelvis': (HC, LB), 'chest': (LB, NB), 'head': (NB, HEADC)}
RAD = {'pelvis': 0.10, 'chest': 0.12, 'head': 0.055}
for side in SIDES:
    PIVOT.update({'upperArm' + side: J['SH' + side], 'forearm' + side: J['ELB' + side], 'hand' + side: J['WR' + side],
                  'thigh' + side: J['HIP' + side], 'shin' + side: J['KNEE' + side], 'foot' + side: J['ANKLE' + side]})
    SEG.update({'upperArm' + side: (J['SH' + side], J['ELB' + side]), 'forearm' + side: (J['ELB' + side], J['WR' + side]),
                'hand' + side: (J['WR' + side], J['G' + side]), 'thigh' + side: (J['HIP' + side], J['KNEE' + side]),
                'shin' + side: (J['KNEE' + side], J['ANKLE' + side]), 'foot' + side: (J['ANKLE' + side], J['TOE' + side])})
    RAD.update({'upperArm' + side: 0.05, 'forearm' + side: 0.04, 'hand' + side: 0.03,
                'thigh' + side: 0.07, 'shin' + side: 0.045, 'foot' + side: 0.04})
LINKS = {('pelvis', 'chest'), ('chest', 'head')}
for side in SIDES:
    LINKS |= {('chest', 'upperArm' + side), ('upperArm' + side, 'forearm' + side), ('forearm' + side, 'hand' + side),
              ('pelvis', 'thigh' + side), ('thigh' + side, 'shin' + side), ('shin' + side, 'foot' + side)}
NEIGH = {b: set() for b in BONES}
for a, b in LINKS:
    NEIGH[a].add(b); NEIGH[b].add(a)


def seg_dist(p, a, b):
    ab = b - a; t = max(0, min(1, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length, t


# =====================================================================================================
# Colours, tiles and projections
# =====================================================================================================
def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


KIT = {
    'rider': {'main': '#ff7a1a', 'panel': '#1f2a44', 'accent': '#ffffff', 'shorts': '#121417', 'checks': None,
              'frame': '#1f2a44', 'frameAccent': '#ff7a1a', 'helmet': '#f4f4f4', 'helmetAccent': '#ff7a1a', 'shoe': '#f2f2f2'},
    'pacer': {'main': '#ffd21f', 'panel': '#16181c', 'accent': '#16181c', 'shorts': '#121417', 'checks': '#16181c',
              'frame': '#16181c', 'frameAccent': '#ffd21f', 'helmet': '#16181c', 'helmetAccent': '#ffd21f', 'shoe': '#16181c'},
}
# [riders and fans] what is hair on the head (under the helmet, the brows, a beard) is painted in one colour no kit has; the app turns it into the rider's own hair colour (js/world/rider.js bfSlots)
HAIR_KEY = '#7a2bd0'
SWATCH = {  # flat colours (sRGB) for parts with no print
    'skin': '#d6a07c', 'black': '#141518', 'carbon': '#1a1b1f', 'rubber': '#202124', 'alloy': '#a9aeb5',
    'hub': '#2a2d33', 'saddle': '#16181b', 'ring': '#2e3136', 'cassette': '#b9bec6', 'glove': '#1d1e22',
    'lens': '#1b2230', 'helmetInner': '#2c2c2e', 'tyre': '#1e1e1f', 'cleat': '#d8452a', 'sole': '#18191c',
    'gloveAccent': '#ff7a1a', 'hairKey': HAIR_KEY, 'strap': '#1c1d20', 'bottleCap': '#16181b', 'mount': '#24262b', 'hood': '#1c1d21',
}
# specular strength per tile (aShade.y): helmet and frame paint shine, fabric and rubber hardly
SPEC = {'torso': .14, 'arm': .14, 'thigh': .18, 'shin': .26, 'head': .22, 'helmet': .75, 'frame': .8, 'rim': .55,
        'shoe': .55, 'tape': .1, 'chain': .7, 'bottle': .5, 'screen': .9, 'glove': .12, 'rotor': .8,
        'skin': .26, 'black': .3, 'carbon': .6, 'rubber': .06, 'alloy': .8, 'hub': .5, 'saddle': .35, 'ring': .6,
        'cassette': .8, 'lens': 1.0, 'helmetInner': .1, 'tyre': .06, 'cleat': .3, 'sole': .2, 'gloveAccent': .12,
        'strap': .1, 'bottleCap': .3, 'mount': .4, 'hood': .1, 'eye': .9, 'hairKey': .2}


class Tile:
    def __init__(self, name, w, h, wrap=False, paint=None, base=None):
        self.name, self.w, self.h, self.wrap, self.paint = name, w, h, wrap, paint
        self.base = base or name
        self.mu = 0.07 if wrap else 0.015
        self.mv = 0.015
        self.x = self.y = 0

    def atlas_uv(self, u, v):
        return ((self.x + (u + self.mu) / (1 + 2 * self.mu) * self.w) / ATLAS,
                (self.y + (v + self.mv) / (1 + 2 * self.mv) * self.h) / ATLAS_H)

    def px(self, u, v):
        return ((u + self.mu) / (1 + 2 * self.mu) * self.w, (v + self.mv) / (1 + 2 * self.mv) * self.h)


TILES = {}


def tile(name, w, h, wrap=False, paint=None, sided=False):
    if sided:
        for sd in 'RL':
            TILES[name + '_' + sd] = Tile(name + '_' + sd, w, h, wrap, paint, base=name)
    else:
        TILES[name] = Tile(name, w, h, wrap, paint)


SW_N = 8   # swatches per row
SW_PX = 48
swatch_names = list(SWATCH)
TILES['swatches'] = Tile('swatches', SW_N * SW_PX, ((len(swatch_names) + SW_N - 1) // SW_N) * SW_PX)
TILES['swatches'].mu = TILES['swatches'].mv = 0


def swatch_uv(name):
    i = swatch_names.index(name); t = TILES['swatches']
    return ((t.x + (i % SW_N + 0.5) * SW_PX) / ATLAS, (t.y + (i // SW_N + 0.5) * SW_PX) / ATLAS_H)


# ---- projections: uv(co, face_normal) -> (tile name, u, v); u,v in [0,1] tile domain, v down the image
class Swatch:
    wrap = False
    def __init__(self, name): self.name = name


class Side:
    """Side-on (along X). Right/left faces use separate tiles; the left one is mirrored so prints read."""
    wrap = False
    def __init__(self, base, y0, y1, z0, z1, frame=None):
        self.base, self.y0, self.y1, self.z0, self.z1 = base, y0, y1, z0, z1
        self.frame = frame   # optional (origin, 3x3) to project in a part's own frame (shoes)

    def uv(self, co, n):
        if self.frame:
            o, m = self.frame; co = m @ (co - o); n = m @ n
        side = 'R' if n.x >= 0 else 'L'
        u = (co.y - self.y0) / (self.y1 - self.y0)
        return self.base + '_' + side, (u if side == 'R' else 1 - u), (self.z1 - co.z) / (self.z1 - self.z0)


class Cyl:
    """Around the axis a -> b: u = angle (0.5 at `ref`), v = 1 at a, 0 at b (so b is the top of the image)."""
    wrap = True
    def __init__(self, base, a, b, ref):
        self.base, self.a = base, Vector(a); self.L = (Vector(b) - self.a).length
        self.w = (Vector(b) - self.a).normalized()
        self.e1 = (Vector(ref) - self.w * Vector(ref).dot(self.w)).normalized(); self.e2 = self.w.cross(self.e1)

    def uv(self, co, n):
        d = co - self.a; t = d.dot(self.w) / self.L
        ang = math.atan2(d.dot(self.e2), d.dot(self.e1))
        return self.base, 0.5 + ang / (2 * math.pi), 1 - t


class Polar:
    """Around the X axis through `hub`: u = angle, v = radius from r0 (top) to r1. Sided if asked."""
    wrap = True
    def __init__(self, base, hub, r0, r1, sided=True):
        self.base, self.hub, self.r0, self.r1, self.sided = base, Vector(hub), r0, r1, sided

    def uv(self, co, n, fc=None):
        d = co - self.hub
        ang = math.atan2(d.z, d.y); r = math.hypot(d.y, d.z)
        u = 0.5 + ang / (2 * math.pi); v = (r - self.r0) / (self.r1 - self.r0)
        if not self.sided: return self.base, u, v
        side = 'R' if ((fc if fc is not None else co).x - self.hub.x) >= 0 else 'L'
        return self.base + '_' + side, (u if side == 'R' else 1 - u), v


class Sph:
    """Around Z through `c`: u = azimuth (0.5 at the back), v = 0 at the top to 1 at `vmax` rad from the top."""
    wrap = True
    def __init__(self, base, c, vmax=math.pi):
        self.base, self.c, self.vmax = base, Vector(c), vmax

    def uv(self, co, n):
        d = co - self.c; r = max(d.length, 1e-6)
        az = math.atan2(d.x, -d.y)
        return self.base, 0.5 + az / (2 * math.pi), math.acos(max(-1, min(1, d.z / r))) / self.vmax


class Stored:
    """UVs written while building (tubes along a path: tape, chain)."""
    wrap = False
    def __init__(self, base): self.base = base


class TopDown:
    wrap = False
    def __init__(self, base, cx, cy, sx, sy): self.base, self.cx, self.cy, self.sx, self.sy = base, cx, cy, sx, sy

    def uv(self, co, n):
        return self.base, (co.x - self.cx) / self.sx + 0.5, 0.5 - (co.y - self.cy) / self.sy


# =====================================================================================================
# Pieces and primitives
# =====================================================================================================
PIECES = []


class Piece:
    """A mesh under construction. Faces carry a projection; rigid pieces belong to one bone,
    skinned pieces get blended weights from `cands`. `classify(face centre) -> projection` overrides."""
    def __init__(self, name, bone=None, cands=None, ao='bike', classify=None, smooth_weights=0, into=None, weights=None):
        self.name, self.bone, self.cands, self.ao, self.classify = name, bone, cands, ao, classify
        self.weights = weights      # ([riders and fans] the body: co → {bone: share}, the skin's own)
        self.smooth_weights = smooth_weights
        self.bm = bmesh.new()
        self.lproj = self.bm.faces.layers.int.new('proj')
        self.luv = self.bm.loops.layers.uv.new('uv')
        self.projs = []
        (PIECES if into is None else into).append(self)   # ([1.3.0] a variant's pieces: their own list)

    def add(self, bm, proj, flat=False):
        if proj not in self.projs: self.projs.append(proj)
        pi = self.projs.index(proj)
        uvl = bm.loops.layers.uv.active
        vmap = {v: self.bm.verts.new(v.co) for v in bm.verts}
        for f in bm.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf[self.lproj] = pi; nf.smooth = not flat
            if uvl is not None:
                for ln, lo in zip(nf.loops, f.loops): ln[self.luv].uv = lo[uvl].uv
        bm.free()


def new_bm(): return bmesh.new()


def outward(bm):
    """A closed tube's faces turned outwards (which way `tube` winds them depends on its path and its `lateral`)."""
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); return bm


def xform(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts); return bm


def cyl(a, b, r, segs=12, r2=None, caps=True):
    a, b = Vector(a), Vector(b); bm = new_bm(); d = b - a
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=segs, radius1=r, radius2=(r if r2 is None else r2), depth=d.length)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return xform(bm, Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())


def box(center, size, bevel=0.0, segs=2, shape=None):
    bm = new_bm(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, affect='EDGES', profile=0.5)
    if shape:
        for v in bm.verts: shape(v)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return bm


def sphere(center, radii, us=16, vs=10):
    bm = new_bm(); bmesh.ops.create_uvsphere(bm, u_segments=us, v_segments=vs, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return bm


def lathe(hub, profile, segs=64, closed=True):
    """Revolve [(radius, x offset)] around the X axis through hub."""
    hub = Vector(hub); bm = new_bm(); rings = []
    for i in range(segs):
        t = 2 * math.pi * i / segs
        rings.append([bm.verts.new((hub.x + x, hub.y + r * math.cos(t), hub.z + r * math.sin(t))) for r, x in profile])
    n = len(profile)
    for i in range(segs):
        A, B = rings[i], rings[(i + 1) % segs]
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            bm.faces.new((A[j], B[j], B[k], A[k]))
    return bm


def tube(pts, rx, rz=None, segs=14, samples=10, lateral=Vector((1, 0, 0)), uv=False, caps=True, taper=None):
    """Smooth tube through points (Catmull-Rom). Cross-section: rx along `lateral`, rz across it.
    uv=True stores u = arc length / total, v = angle (for tape, chain)."""
    pts = [Vector(p) for p in pts]; rz = rx if rz is None else rz

    def cr(p0, p1, p2, p3, t):
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    if len(pts) == 2:
        path = [pts[0].lerp(pts[1], k / samples) for k in range(samples + 1)]
    else:
        ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
        path = []
        for i in range(1, len(ext) - 2):
            for k in range(samples):
                path.append(cr(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], k / samples))
        path.append(pts[-1])
    lens = [0.0]
    for i in range(1, len(path)): lens.append(lens[-1] + (path[i] - path[i - 1]).length)
    total = lens[-1] or 1
    bm = new_bm(); rings = []
    uvl = bm.loops.layers.uv.new('uv') if uv else None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        lat = Vector(lateral); lat = (lat - t * lat.dot(t))
        if lat.length < 1e-4: lat = t.orthogonal()
        lat.normalize(); oth = t.cross(lat)
        k = taper(lens[i] / total) if taper else 1.0
        rings.append([bm.verts.new(p + (lat * math.cos(2 * math.pi * j / segs) * rx + oth * math.sin(2 * math.pi * j / segs) * rz) * k)
                      for j in range(segs)])
    for i in range(len(rings) - 1):
        for j in range(segs):
            f = bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % segs], rings[i][(j + 1) % segs]))
            if uvl:
                for l, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    l[uvl].uv = (lens[ii] / total, jj / segs)
    if caps:
        for ring in (list(reversed(rings[0])), rings[-1]):
            f = bm.faces.new(ring)
            if uvl:
                for l in f.loops: l[uvl].uv = (0.0 if ring is not rings[-1] else 1.0, 0.5)
    return bm


def meta(elems, res, ratio=1.0, thresh=0.6, scale=1.42, smooth=0):
    """Metaball blob -> bmesh (decimated). elems: ('ball', centre, r) | ('cap', (a, b), r)."""
    mb = bpy.data.metaballs.new('bf_mb')
    mb.resolution = res; mb.render_resolution = res; mb.threshold = thresh
    for kind, data, r in elems:
        if kind == 'ball':
            e = mb.elements.new(type='BALL'); e.co = Vector(data); e.radius = r * scale
        elif kind == 'ell':
            e = mb.elements.new(type='ELLIPSOID'); e.co = Vector(data[0]); e.radius = r * scale
            e.size_x, e.size_y, e.size_z = data[1]
        else:
            a, b = Vector(data[0]), Vector(data[1]); d = b - a
            e = mb.elements.new(type='CAPSULE'); e.co = (a + b) / 2; e.radius = r * scale
            e.size_x = max(d.length / 2, 1e-4)
            e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
        e.stiffness = 2.0
    tmp = bpy.data.objects.new('bfBlob', mb); COL.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.metaballs.remove(mb)
    if smooth:   # ([1.5.1] the face: the blobs' seams smoothed away before decimating)
        o = bpy.data.objects.new('bfSm', me); COL.objects.link(o)
        mod = o.modifiers.new('sm', 'SMOOTH'); mod.factor = 0.6; mod.iterations = smooth
        dg.update()
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me); me = me2
    if ratio < 1:
        o = bpy.data.objects.new('bfDec', me); COL.objects.link(o)
        mod = o.modifiers.new('dec', 'DECIMATE'); mod.ratio = ratio
        dg.update()
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me); me = me2
    bm = new_bm(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def lerp(a, b, t): return Vector(a).lerp(Vector(b), t)


# =====================================================================================================
# Tiles (sizes); painters are defined further down
# =====================================================================================================
tile('torso', 1024, 512, wrap=True)
tile('arm', 256, 256, wrap=True)
tile('thigh', 256, 256, wrap=True)
tile('shin', 256, 256, wrap=True)
tile('head', 512, 512, wrap=True)      # ([riders and fans] a face now: brows, lips, a hairline)
tile('eye', 64, 64)
tile('helmet', 512, 256, wrap=True)
tile('glove', 128, 128, wrap=True)
tile('frame', 1020, 640, sided=True)
tile('rim', 1020, 64, wrap=True, sided=True)
tile('rotor', 512, 48, wrap=True)
tile('tape', 1020, 24)
tile('chain', 1020, 16)
tile('shoe', 256, 128, sided=True)
tile('bottle', 256, 128, wrap=True)
tile('screen', 96, 96)

FRAME_P = Side('frame', -0.78, 0.98, -0.02, 1.08)
CARBON = Swatch('carbon'); BLACK = Swatch('black'); ALLOY = Swatch('alloy'); RUBBER = Swatch('rubber')

# =====================================================================================================
# Bike (rigid): frame, fork, cockpit, saddle, bottles, drivetrain, wheels
# =====================================================================================================
SSJ = V(0, -0.115, 0.715)        # dropped seatstay junction on the seat tube (the road frame)
VARIANTS = {}                    # [1.3.0] name -> {'pieces': [...], 'replaces': {piece names}, 'rig': {...}} (models/bike-variants.json)

# [1.3.0] (owner: "Frames: new shapes … wheels … bar tape") the frame is its tubes and fork only (part Frame: the frame's
# paint, and its bottles); the saddle, brakes and drivetrain are the fittings, the bars the cockpit and its tape — so a frame
# shape, a TT cockpit or a wheelset is a piece of its own, swapped in by the app (js/world/rider.js bikeVariant)
FRAME_STYLES = {
    # tube cross-sections (lateral, fore-aft) and the stays' junction on the seat tube
    'road':  dict(dt=(0.022, 0.029), st=(0.017, 0.025), tt=(0.016, 0.019), ht=(0.021, 0.029), cs=(0.0095, 0.016), ss=(0.0085, 0.013),
                  fork=(0.0115, 0.021), ssj=SSJ, post=(0.0135, 0.021)),
    'aero':  dict(dt=(0.017, 0.042), st=(0.015, 0.036), tt=(0.014, 0.026), ht=(0.02, 0.04), cs=(0.009, 0.02), ss=(0.0075, 0.017),
                  fork=(0.011, 0.03), ssj=V(0, -0.1, 0.63), post=(0.012, 0.028), hug=0.03),
    'climb': dict(dt=(0.02, 0.02), st=(0.0165, 0.0165), tt=(0.0145, 0.0145), ht=(0.019, 0.019), cs=(0.009, 0.012), ss=(0.0075, 0.0075),
                  fork=(0.01, 0.013), ssj=V(0, -0.158, 0.815), post=(0.0135, 0.0135)),
    'steel': dict(dt=(0.0145, 0.0145), st=(0.0142, 0.0142), tt=(0.0127, 0.0127), ht=(0.0175, 0.0175), cs=(0.008, 0.01), ss=(0.0065, 0.0065),
                  fork=(0.0095, 0.012), ssj=V(0, -0.16, 0.835), post=(0.0125, 0.0125), level=True, lugs=True, rake=0.035),
    'tt':    dict(dt=(0.015, 0.052), st=(0.014, 0.046), tt=(0.013, 0.034), ht=(0.018, 0.048), cs=(0.009, 0.022), ss=(0.007, 0.018),
                  fork=(0.011, 0.036), ssj=V(0, -0.09, 0.56), post=(0.012, 0.032), hug=0.045),
}


def frame_tubes(P, style='road'):
    S = FRAME_STYLES[style]; F = FRAME_P
    P.add(cyl(BB + V(-0.043, 0, 0), BB + V(0.043, 0, 0), 0.024, 18), F)
    P.add(tube([BB + V(0, 0.012, 0.012), lerp(BB, HB, 0.5) + V(0, 0, 0.004), HB + V(0, -0.012, -0.004)], *S['dt'], 14, 6), F)
    hug = S.get('hug', 0)   # (aero: the seat tube curves round the rear wheel)
    P.add(tube([BB + V(0, -0.006, 0.02), V(0, -0.075 - hug, 0.5), ST + V(0, 0, -0.02)], *S['st'], 14, 6), F)
    tt_end = HT + V(0, -0.016, -0.03)
    tt_start = ST + V(0, 0.01, -0.035)
    if S.get('level'):   # (steel: a level top tube, from the seat lug to the head lug)
        tt_start = V(0, ST.y + 0.012, HT.z - 0.03)
        P.add(tube([V(0, ST.y + 0.004, ST.z - 0.02), tt_start + V(0, 0, 0.01)], *S['st'], 12, 2), F)   # (the seat tube's top)
    P.add(tube([tt_start, lerp(tt_start, tt_end, 0.5) + V(0, 0, -0.035 if not S.get('level') else 0), tt_end], *S['tt'], 14, 8), F)
    P.add(tube([HB + V(0, 0.002, -0.045), HT + V(0, -0.004, 0.002)], *S['ht'], 16, 6, taper=lambda t: 1.08 - 0.12 * t), F)
    ssj = S['ssj']
    for s in (-1, 1):
        P.add(tube([BB + V(s * 0.03, -0.02, -0.004), BB + V(s * 0.058, -0.2, 0.028), RH + V(s * 0.062, 0.016, 0.0)], *S['cs'], 12, 8), F)
        P.add(tube([ssj + V(s * 0.012, -0.01, 0), lerp(ssj, RH, 0.5) + V(s * 0.04, 0, 0), RH + V(s * 0.062, 0.008, 0.016)], *S['ss'], 12, 8), F)
        P.add(box(RH + V(s * 0.062, 0.006, 0.006), (0.008, 0.04, 0.04), bevel=0.008, segs=2), F)
        rake = S.get('rake', 0)   # (steel: a curved fork)
        P.add(tube([HB + V(s * 0.04, 0.008, -0.065), V(s * 0.054, 0.545 + rake * 0.3, 0.53), FH + V(s * 0.056, 0.004, 0.0)], *S['fork'], 12, 8), F)
        P.add(box(FH + V(s * 0.056, 0.0, 0.004), (0.008, 0.036, 0.036), bevel=0.008, segs=2), F)
    P.add(box(HB + V(0, 0.006, -0.06), (0.11, 0.05, 0.035 if style != 'tt' else 0.05), bevel=0.016, segs=3), F)   # fork crown
    if S.get('lugs'):   # (steel: polished lugs at the joints)
        for a, b, r in ((HT + V(0, -0.002, -0.02), HT + V(0, 0.0, 0.012), 0.022), (HB + V(0, 0.0, -0.01), HB + V(0, 0.004, 0.025), 0.022),
                        (V(0, ST.y + 0.004, ST.z - 0.035), V(0, ST.y + 0.004, ST.z - 0.005), 0.019)):
            P.add(cyl(a, b, r, 16), ALLOY)
    if style == 'tt':   # (a fairing behind the fork crown into the down tube)
        P.add(tube([HB + V(0, -0.02, -0.07), lerp(HB, BB, 0.12) + V(0, 0, -0.01)], 0.016, 0.03, 12, 4), F)
    P.add(tube([ST + V(0, 0, -0.03), V(0, -0.196, 0.955)], *S['post'], 14, 4), F)
    # bottle cages + bottles on the down and seat tubes (clear of the tube's depth)
    for (a, b, off, gap) in ((BB, HB, 0.21, 0.055 + S['dt'][1] - 0.029), (BB, ST, 0.26, 0.055 + S['st'][1] - 0.025)):
        d = (b - a).normalized(); nrm = V(0, -d.z, d.y) if b is HB else V(0, d.z, -d.y)
        if nrm.z < 0: nrm = -nrm
        c0 = a + d * off + nrm * gap; c1 = c0 + d * 0.2
        P.add(cyl(c0, c1, 0.036, 20), Cyl('bottle', c0, c1, -nrm))
        P.add(cyl(c1, c1 + d * 0.025, 0.026, 16, 0.016), Swatch('bottleCap'))
        for s in (-1, 1):
            P.add(tube([a + d * (off + 0.01) + nrm * (gap - 0.033), c0 + d * 0.05 + nrm * -0.02 + V(s * 0.03, 0, 0), c0 + d * 0.16 + V(s * 0.035, 0, 0) + nrm * -0.01],
                       0.003, segs=6, samples=6), BLACK)


def fittings(P):
    P.add(cyl(ST + V(0, 0.002, -0.012), ST + V(0, 0.002, 0.008), 0.024, 16), BLACK)
    P.add(box(V(0, -0.205, 0.978), (0.135, 0.275, 0.032), bevel=0.014, segs=3, shape=saddle_shape), Swatch('saddle'))
    for s in (-1, 1):
        P.add(tube([V(s * 0.03, -0.29, 0.965), V(s * 0.028, -0.2, 0.948), V(s * 0.02, -0.11, 0.962)], 0.0035, segs=6, samples=6), ALLOY)
    P.add(box(V(0, -0.197, 0.952), (0.04, 0.05, 0.018), bevel=0.005), BLACK)
    # brakes: flat-mount calipers on the left
    P.add(box(FH + V(-0.05, -0.065, 0.045), (0.022, 0.07, 0.035), bevel=0.008), ALLOY)
    P.add(box(RH + V(-0.055, 0.06, 0.04), (0.022, 0.07, 0.035), bevel=0.008), ALLOY)
    # derailleurs and chain (static; teeth and cassette turn with their bones)
    P.add(box(V(0.03, -0.075, 0.43), (0.02, 0.06, 0.028), bevel=0.008), BLACK)
    P.add(box(V(0.062, -0.43, 0.3), (0.018, 0.04, 0.05), bevel=0.008), BLACK)
    P.add(box(V(0.062, -0.40, 0.24), (0.005, 0.035, 0.11), bevel=0.003), BLACK)
    P.add(lathe(V(0.056, -0.395, 0.275), [(0.018, -0.004), (0.018, 0.004), (0.006, 0.004), (0.006, -0.004)], 16), ALLOY)
    P.add(lathe(V(0.056, -0.405, 0.205), [(0.018, -0.004), (0.018, 0.004), (0.006, 0.004), (0.006, -0.004)], 16), ALLOY)
    ring_pts = [(0.047, BB.y + RING_R * math.cos(math.radians(x)), BB.z + RING_R * math.sin(math.radians(x))) for x in (-45, -15, 20, 55, 90)]
    cog_pts = [(0.05, RH.y + COG_R * math.cos(math.radians(x)), RH.z + COG_R * math.sin(math.radians(x))) for x in (90, 130, 175, 220, 250)]
    cpath = ring_pts + cog_pts + [(0.054, -0.381, 0.276), (0.056, -0.392, 0.23), (0.056, -0.405, 0.186), (0.054, -0.3, 0.178)] + \
            [(0.049, BB.y + RING_R * math.cos(math.radians(x)), BB.z + RING_R * math.sin(math.radians(x))) for x in (-115, -85, -60)]
    P.add(tube(cpath, 0.0035, 0.0055, 6, 6, uv=True, caps=False), Stored('chain'))


def saddle_shape(v):
    t = (v.co.y + 0.135) / 0.27
    v.co.x *= 1.0 - 0.62 * max(0, t - 0.32) / 0.68
    v.co.z += -0.014 * max(0, t - 0.62) + 0.006 * (1 - abs(v.co.x) / 0.07) * (1 if v.co.z > 0 else 0)


RING_R, COG_R = 0.106, 0.042
CP = Swatch('carbon')
TAPE = Stored('tape')


def head_unit(P, at=V(0, 0.665, 0.922), arm_from=V(0, 0.582, 0.905)):
    P.add(tube([arm_from, at + V(0, -0.025, -0.01)], 0.008, 0.006, 8, 3), Swatch('mount'))
    unit = box(at, (0.052, 0.082, 0.017), bevel=0.006, segs=2)
    rot = Matrix.Translation(at) @ Matrix.Rotation(math.radians(8), 4, 'X') @ Matrix.Translation(-at)
    P.add(xform(unit, rot), Swatch('mount'))
    scr = box(at + V(0, 0.002, 0.0092), (0.042, 0.064, 0.001))
    P.add(xform(scr, rot), TopDown('screen', 0, at.y + 0.002, 0.044, 0.066))


def road_cockpit(C, T):
    """Integrated cockpit: spacers, stem, bars, hoods, levers (C); the bar tape (T)."""
    C.add(cyl(HT + V(0, 0, -0.004), HT + V(0, -0.004, 0.03), 0.02, 16), CP)
    C.add(tube([HT + V(0, -0.004, 0.032), V(0, 0.53, 0.905), V(0, 0.575, 0.905)], 0.018, 0.017, 14, 6), CP)
    C.add(tube([V(-0.085, 0.58, 0.905), V(0, 0.575, 0.906), V(0.085, 0.58, 0.905)], 0.016, 0.009, 14, 8, lateral=V(0, 1, 0)), CP)
    for s in (-1, 1):
        pts = [(s * 0.08, 0.579, 0.905), (s * 0.21, 0.6, 0.905), (s * 0.212, 0.665, 0.9), (s * 0.217, 0.7, 0.86),
               (s * 0.222, 0.687, 0.8), (s * 0.222, 0.63, 0.785), (s * 0.222, 0.565, 0.79)]
        T.add(tube(pts, 0.0125, segs=10, samples=6, uv=True, caps=False, lateral=V(0, 0, 1)), TAPE)
        C.add(cyl(V(s * 0.222, 0.567, 0.79), V(s * 0.222, 0.559, 0.79), 0.012, 12), BLACK)
        def hood_shape(v, s=s):
            t = (v.co.y + 0.04) / 0.08
            v.co.z += 0.01 * max(0, t - 0.55) / 0.45 * (1 if v.co.z > 0 else 0.4)
            v.co.x *= 1.0 - 0.18 * max(0, t - 0.6)
        C.add(box(V(s * 0.212, 0.664, 0.928), (0.031, 0.08, 0.044), bevel=0.013, segs=3, shape=hood_shape), Swatch('hood'))
        C.add(tube([V(s * 0.212, 0.697, 0.93), V(s * 0.214, 0.718, 0.88), V(s * 0.218, 0.71, 0.82)], 0.0055, 0.011, 8, 6), CP)
    head_unit(C)


# the TT cockpit: a low stem, a bullhorn base bar (taped at the horns), aero extensions with ski bends and elbow pads
TT_GRIP = {s: V(SIDES[s] * 0.052, 0.80, 0.968) for s in SIDES}      # palms round the extensions' ends
TT_HORN = {s: V(SIDES[s] * 0.2, 0.69, 0.872) for s in SIDES}        # palms on the base bar's horns (out of the saddle)


def tt_cockpit(C, T):
    C.add(cyl(HT + V(0, 0, -0.004), HT + V(0, -0.002, 0.012), 0.02, 16), CP)
    C.add(tube([HT + V(0, -0.002, 0.014), V(0, 0.52, 0.875), V(0, 0.56, 0.872)], 0.018, 0.022, 14, 6), CP)
    for s in (-1, 1):
        C.add(tube([V(0, 0.565, 0.872), V(s * 0.12, 0.58, 0.87), V(s * 0.19, 0.61, 0.868), V(s * 0.2, 0.65, 0.87)], 0.012, 0.022, 12, 6, lateral=V(0, 0, 1)), CP)
        T.add(tube([V(s * 0.2, 0.645, 0.87), V(s * 0.2, 0.7, 0.872), V(s * 0.198, 0.735, 0.885)], 0.0125, segs=10, samples=6, uv=True, caps=False, lateral=V(0, 0, 1)), TAPE)
        C.add(cyl(V(s * 0.198, 0.733, 0.884), V(s * 0.198, 0.74, 0.887), 0.012, 12), BLACK)
        # risers, then the extensions forward with an upward ski bend at the end
        C.add(tube([V(s * 0.055, 0.585, 0.875), V(s * 0.055, 0.59, 0.925)], 0.009, segs=10, samples=2), CP)
        C.add(tube([V(s * 0.052, 0.57, 0.93), V(s * 0.052, 0.7, 0.935), V(s * 0.052, 0.79, 0.948), V(s * 0.052, 0.83, 0.985)], 0.011, segs=12, samples=6), CP)
        # the elbow pad and its cup
        C.add(box(V(s * 0.075, 0.6, 0.94), (0.07, 0.1, 0.012), bevel=0.006, segs=2), Swatch('saddle'))
        C.add(box(V(s * 0.075, 0.6, 0.952), (0.064, 0.094, 0.014), bevel=0.007, segs=2), Swatch('hood'))
        C.add(tube([V(s * 0.052, 0.83, 0.985), V(s * 0.052, 0.842, 0.99)], 0.006, segs=8, samples=2), BLACK)   # (the shifter)
    head_unit(C, at=V(0, 0.64, 0.955), arm_from=V(0, 0.6, 0.94))


P = Piece('Frame', bone='bike', ao='bike'); frame_tubes(P, 'road')
P = Piece('fittings', bone='bike', ao='bike'); fittings(P)
road_cockpit(Piece('cockpit', bone='bike', ao='bike'), Piece('tape', bone='bike', ao='bike'))


# ---- wheels
RIM_DEPTH = {'shallow': 0.03, 'mid': 0.0505, 'deep': 0.08}   # (mid: the house wheel, 50 mm)
RIM_PROFILE = [(0.3105, 0.0118), (0.304, 0.0135), (0.29, 0.0138), (0.275, 0.012), (0.266, 0.0085), (0.2615, 0.004), (0.26, 0.0),
               (0.2615, -0.004), (0.266, -0.0085), (0.275, -0.012), (0.29, -0.0138), (0.304, -0.0135), (0.3105, -0.0118)]
TYRE = [(0.322 + 0.0135 * math.cos(2 * math.pi * k / 12), 0.0135 * math.sin(2 * math.pi * k / 12)) for k in range(13)]   # (30° steps)


def wheel(name, hub, rear, depth='mid', disc=False, into=None):
    """The wheel (its bone, name) and its tyre's sidewalls (a piece of their own: wallR / wallF, coloured by the app)."""
    P = Piece(name, bone=name, ao=name, into=into)
    W = Piece('wall' + name[-1], bone=name, ao=name, into=into)
    # the tyre: the tread (outer 60°) on the wheel, the walls their own
    P.add(lathe(hub, [TYRE[k] for k in (10, 11, 12, 1, 2)], 72, closed=False), Swatch('tyre'))   # (the tread: ±60°)
    W.add(lathe(hub, [TYRE[k] for k in range(2, 11)], 72, closed=False), Swatch('tyre'))
    d = RIM_DEPTH[depth]; k = d / 0.0505; r_in = 0.3105 - d
    rim = [(0.3105 - (0.3105 - r) * k, x) for r, x in RIM_PROFILE]
    P.add(lathe(hub, rim, 72), Polar('rim', hub, r_in, 0.312))
    P.add(lathe(hub, [(0.011, -0.055), (0.019, -0.05), (0.022, -0.04), (0.031, -0.036), (0.031, -0.031), (0.02, -0.028),
                      (0.018, 0.0), (0.02, 0.028), (0.031, 0.031), (0.031, 0.036), (0.022, 0.04), (0.019, 0.05), (0.011, 0.055)], 20, closed=False),
          Swatch('hub'))
    if disc:   # a lenticular disc from the hub's flanges to the rim
        P.add(lathe(hub, [(r_in + 0.002, 0.0122), (0.2, 0.0155), (0.12, 0.0185), (0.036, 0.021), (0.036, -0.021), (0.12, -0.0185), (0.2, -0.0155), (r_in + 0.002, -0.0122)], 72), CARBON)
    else:
        for i in range(24):   # bladed spokes, two-cross at the rear
            t = 2 * math.pi * i / 24; side = 1 if i % 2 else -1
            t0 = t + (0.18 * (1 if (i // 2) % 2 else -1) if rear else 0)
            a = hub + V(side * 0.033, 0.03 * math.cos(t0), 0.03 * math.sin(t0)); b = hub + V(side * 0.004, (r_in + 0.002) * math.cos(t), (r_in + 0.002) * math.sin(t))
            dd = (b - a); m = Matrix.Translation((a + b) / 2) @ Vector((0, 0, 1)).rotation_difference(dd.normalized()).to_matrix().to_4x4()
            sb = box(V(0, 0, 0), (0.0018, 0.0042, dd.length)); xform(sb, m); P.add(sb, BLACK, flat=True)
    # disc rotor + spider (left)
    P.add(lathe(hub + V(-0.047 - (0.004 if disc else 0), 0, 0), [(0.0805, -0.001), (0.0805, 0.001), (0.064, 0.001), (0.064, -0.001)], 48), Polar('rotor', hub, 0.064, 0.0805, sided=False))
    for i in range(6):
        t = 2 * math.pi * i / 6
        P.add(tube([hub + V(-0.047, 0.022 * math.cos(t), 0.022 * math.sin(t)), hub + V(-0.047, 0.066 * math.cos(t + 0.25), 0.066 * math.sin(t + 0.25))],
                   0.002, 0.006, 6, 2, lateral=V(1, 0, 0)), Swatch('alloy'))
    if rear:   # cassette
        for j in range(9):
            r = 0.058 - j * 0.0042
            P.add(lathe(hub + V(0.033 + j * 0.0045, 0, 0), [(r, -0.0012), (r, 0.0012), (0.02, 0.0012), (0.02, -0.0012)], 22), Swatch('cassette'))
    else:
        P.add(cyl(hub + V(0.0, -0.0, 0.3105 - d + 0.002), hub + V(0.0, 0, 0.3105 - d + 0.02), 0.003, 6), ALLOY)   # valve
    return P


wheel('wheelR', RH, True); wheel('wheelF', FH, False)

# ---- [1.3.0] the variants (models/bike-variants.json): built here, exported apart, swapped in by the app
def variant(name, replaces, build, rig=None):
    pieces = []
    build(pieces)
    VARIANTS[name] = {'pieces': pieces, 'replaces': set(replaces), 'rig': rig or {}}


for _s in ('aero', 'climb', 'steel'):
    variant('frame-' + _s, ['Frame'], lambda L, s=_s: frame_tubes(Piece('Frame', bone='bike', ao='bike', into=L), s))
variant('frame-tt', ['Frame', 'cockpit', 'tape'], lambda L: (frame_tubes(Piece('Frame', bone='bike', ao='bike', into=L), 'tt'),
        tt_cockpit(Piece('cockpit', bone='bike', ao='bike', into=L), Piece('tape', bone='bike', ao='bike', into=L))),
        rig={'tt': True, 'grip': {s: [round(x, 4) for x in (-TT_GRIP[s].x, TT_GRIP[s].z, TT_GRIP[s].y)] for s in SIDES},
             'horn': {s: [round(x, 4) for x in (-TT_HORN[s].x, TT_HORN[s].z, TT_HORN[s].y)] for s in SIDES}})
variant('wheels-shallow', ['wheelR', 'wallR', 'wheelF', 'wallF'], lambda L: (wheel('wheelR', RH, True, 'shallow', into=L), wheel('wheelF', FH, False, 'shallow', into=L)))
variant('wheels-deep', ['wheelR', 'wallR', 'wheelF', 'wallF'], lambda L: (wheel('wheelR', RH, True, 'deep', into=L), wheel('wheelF', FH, False, 'deep', into=L)))
variant('wheels-disc', ['wheelR', 'wallR', 'wheelF', 'wallF'], lambda L: (wheel('wheelR', RH, True, 'deep', disc=True, into=L), wheel('wheelF', FH, False, 'deep', into=L)))

# ---- crank: chainrings with teeth, spider, arms (right arm up in the rest pose; the app turns it)
P = Piece('crank', bone='crank', ao='crank')

def chainring(x, r_out, teeth, r_in):
    bm = new_bm(); outer = []; inner = []
    n = teeth * 4
    for k in range(n):
        t = 2 * math.pi * k / n; ph = k % 4
        r = r_out if ph in (1, 2) else r_out - 0.004
        tt = t + (0.15 if ph == 1 else -0.15 if ph == 2 else 0) * (2 * math.pi / teeth) * 0.5
        outer.append((r * math.cos(tt), r * math.sin(tt)))
        inner.append((r_in * math.cos(t), r_in * math.sin(t)))
    ring = []
    for dx in (-0.0018, 0.0018):
        ring.append(([bm.verts.new((BB.x + x + dx, BB.y + p[0], BB.z + p[1])) for p in outer],
                     [bm.verts.new((BB.x + x + dx, BB.y + p[0], BB.z + p[1])) for p in inner]))
    (o0, i0), (o1, i1) = ring
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((o0[k], o0[k2], i0[k2], i0[k])); bm.faces.new((o1[k], i1[k], i1[k2], o1[k2]))
        bm.faces.new((o0[k], o1[k], o1[k2], o0[k2])); bm.faces.new((i0[k], i0[k2], i1[k2], i1[k]))
    return bm

P.add(chainring(0.047, RING_R + 0.004, 52, 0.088), Swatch('ring'), flat=True)
P.add(chainring(0.040, 0.077, 36, 0.064), Swatch('ring'), flat=True)
for i in range(4):
    t = math.pi / 2 + 2 * math.pi * (i + 0.5) / 4
    P.add(tube([BB + V(0.05, 0.02 * math.cos(t), 0.02 * math.sin(t)), BB + V(0.047, 0.09 * math.cos(t), 0.09 * math.sin(t))], 0.004, 0.009, 8, 2), BLACK)
P.add(cyl(BB + V(0.05, 0, 0), BB + V(0.056, 0, 0), 0.03, 24), BLACK)
P.add(cyl(BB + V(-0.072, 0, 0), BB + V(0.072, 0, 0), 0.011, 12), ALLOY)
for s in (-1, 1):   # right arm up (+Z), left arm down; tapered aero arms out to the spindle
    end = BB + V(s * 0.075, 0, s * CR)
    P.add(tube([BB + V(s * 0.068, 0, 0), BB + V(s * 0.073, 0, s * CR * 0.5), end], 0.0085, 0.015, 10, 5,
               taper=lambda t: 1.15 - 0.35 * t), Swatch('carbon'))
    P.add(cyl(end + V(s * 0.0, 0, 0), end + V(s * 0.012, 0, 0), 0.006, 10), ALLOY)

# =====================================================================================================
# Rider body (skinned)
# =====================================================================================================
SKIN = Swatch('skin')
TORSO_P = Cyl('torso', V(0, -0.255, 0.955), lean(V(0, 0.285, 1.405)), V(0, 0, 1))
ARM_P = {s: Cyl('arm', J['SH' + s], J['ELB' + s], V(0, 0, 1)) for s in SIDES}
THIGH_P = {s: Cyl('thigh', J['HIP' + s], J['KNEE' + s], V(0, 1, 0)) for s in SIDES}
SHIN_P = {s: Cyl('shin', J['KNEE' + s], J['ANKLE' + s], V(0, 1, 0)) for s in SIDES}


def nearest_seg(c, names):
    best = None; bd = 1e9
    for n in names:
        d, _ = seg_dist(c, *SEG[n]); d -= RAD[n]
        if d < bd: bd, best = d, n
    return best


TRUNK_BONES = ['pelvis', 'chest', 'head', 'upperArmL', 'forearmL', 'handL', 'upperArmR', 'forearmR', 'handR']
BODY = None


def trunk_fields(c):
    """(neck, sleeve) at a point of the trunk, each a smooth field in metres: above 0 inside the neck's skin, the arm."""
    d = {b: seg_dist(c, *SEG[b])[0] - RAD[b] for b in TRUNK_BONES if not b.startswith('hand')}
    rest = min(x for b, x in d.items() if b != 'head')
    # [rider body, 13 Dec] the chest under the neck is jersey, not skin (its front read as skin: nearest the neck's segment)
    neck = min(rest - d['head'], c.z - (NB.z - 0.005)) if BODY is None else neck_skin(c)      # ([riders and fans] the collar lies where the body's own neck begins)
    arm = min(x for b, x in d.items() if b.startswith(('upperArm', 'forearm')))
    # (the armhole leans out and forward with the arm: without it the sleeve spilled onto the ribs behind the armpit)
    hole = abs(c.x) + 0.6 * (c.y - J['SHR'].y) - 0.142 - 0.27 * max(0.0, J['SHR'].z - c.z)
    return neck, min(min(d['pelvis'], d['chest'], d['head']) - arm, hole)


def smooth_back(bm, turns=24):
    """The back between the shorts and the collar eased into one surface (the blobs' seams showed as bumps under the light)."""
    bm.normal_update()
    near = []
    for v in bm.verts:
        if abs(v.co.x) < 0.175 and v.co.z > 1.1 and v.co.y < NB.y - 0.02 and v.normal.z - 0.5 * v.normal.y > 0.25: near.append(v)
    for _ in range(turns): bmesh.ops.smooth_vert(bm, verts=near, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)


def smooth_armpits(bm, turns=30):
    """The crease behind each armpit, where the arm's blob meets the ribs, came out of the decimation crumpled: eased flat."""
    near = []
    for v in bm.verts:
        dz = J['SHR'].z - v.co.z
        if 0.03 < dz < 0.15 and 0.13 < abs(v.co.x) < 0.215 and 0.13 < v.co.y < 0.31 and abs(trunk_fields(v.co)[1]) < 0.045: near.append(v)
    for _ in range(turns): bmesh.ops.smooth_vert(bm, verts=near, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)


def classify_trunk(c):
    neck, sleeve = trunk_fields(c)
    if neck > 0: return SKIN
    if sleeve <= 0: return TORSO_P
    b = nearest_seg(c, [x for x in TRUNK_BONES if not x.startswith('hand')])
    return ARM_P[b[-1]] if b.startswith('upperArm') else SKIN


def cut_along(bm, field, eps=1e-5):
    """Cut a mesh where `field(co)` is 0: a point on every edge that crosses it, joined across each face. ([1.26.2] owner: "fix
    the jersey edges": a face is one panel or the other, so the collar and the armholes ran along the triangles, jagged.)"""
    bmesh.ops.triangulate(bm, faces=bm.faces)
    g = {v: field(v.co) for v in bm.verts}
    on = {v for v, x in g.items() if abs(x) < eps}
    for e in list(bm.edges):
        a, b = e.verts
        if a in on or b in on or g[a] * g[b] > 0: continue
        lo, hi, ga = 0.0, 1.0, g[a]                       # (the crossing, by halving: the field isn't straight along the edge)
        for _ in range(24):
            m = (lo + hi) / 2
            if field(a.co.lerp(b.co, m)) * ga > 0: lo = m
            else: hi = m
        _, v = bmesh.utils.edge_split(e, a, min(0.999, max(0.001, (lo + hi) / 2)))
        on.add(v)
    for f in list(bm.faces):
        vs = [v for v in f.verts if v in on]
        if len(vs) == 2 and not any(vs[1] in e.verts for e in vs[0].link_edges): bmesh.utils.face_split(f, vs[0], vs[1])
    bmesh.ops.triangulate(bm, faces=bm.faces)


# [riders and fans, 1 Jan 2027] (owner: the avatar does "not look good at all"; chose a CC0 base mesh.) The body is MakeHuman's man sat on the bike (tools/people/rider_body.py), not
# metaball blobs any more: trunk, arms and neck one skin, each leg, the head. Its skin weights are MakeHuman's own, gathered onto the app's bones, the same on both sides of a seam.
import sys
sys.path.insert(0, os.path.join(ROOT, 'tools', 'people'))
from rider_body import rider_body
from mathutils.kdtree import KDTree
BODY_PIECES = ('trunk', 'head', 'eyes', 'beard1', 'beard2', 'beard3', 'legR', 'legL')
BODY = rider_body(J, HC, LB, NB, HEADC, head_k=HEAD_FIT, head_pitch=HEAD_PITCH, head_shift=HEAD_SHIFT)
_kd = KDTree(len(BODY.body.used))
for _i, _v in enumerate(BODY.body.used): _kd.insert(Vector(BODY.v[_v]), int(_v))
_kd.balance()
def body_weights(co):
    """The skin's own weights at a point of the body: those of the nearest corners (a corner cut into an edge lies between two)."""
    near = _kd.find_n(co, 2); w = {}
    k = [1.0, 0.0] if near[0][2] < 1e-6 else [1 / max(q[2], 1e-6) for q in near]
    for (c, i, d), x in zip(near, k):
        for b, q in zip(BODY.bone_names, BODY.bone_w[i]):
            if q > 0.004: w[b] = w.get(b, 0) + q * x
    t = sum(w.values()); return {b: q / t for b, q in w.items()}
from mh_body import PARTS as _PARTS
_nk = BODY.body.w[:, _PARTS.index('neck1')] * .30 + BODY.body.w[:, _PARTS.index('neck2')] + BODY.body.w[:, _PARTS.index('neck3')] + BODY.body.w[:, _PARTS.index('head')]
from mathutils.geometry import barycentric_transform as _bary
_bq = np.concatenate([BODY.faces[k] for k in ('trunk', 'head', 'legR', 'legL', 'hands', 'feet')]); BODY_TRIS = np.concatenate([_bq[:, [0, 1, 2]], _bq[:, [0, 2, 3]]])
BODY_TREE = BVHTree.FromPolygons([Vector(v) for v in BODY.v], [tuple(int(i) for i in t) for t in BODY_TRIS]); _E3 = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
def on_body(co):
    """The body's nearest point to co: its triangle's three corners and their shares there."""
    loc, _, f, _ = BODY_TREE.find_nearest(co); t = BODY_TRIS[f]; return t, _bary(loc, *(Vector(BODY.v[i]) for i in t), *_E3)
def neck_skin(co):
    """Above 0 on the neck's bare skin, below on the jersey: from how much of the skin there is the neck's own (MakeHuman's weights), across the triangle it lies on."""
    t, w = on_body(co); return sum(_nk[i] * x for i, x in zip(t, w)) - 0.5
def body_bm(faces, keep=None):
    """Quads of the body as a mesh (keep(quad's corners) → bool leaves some out)."""
    bm = new_bm(); vm = {}
    for q in faces:
        if keep and not keep(BODY.v[q]): continue
        vs = []
        for i in q:
            if i not in vm: vm[i] = bm.verts.new(Vector(BODY.v[i]))
            vs.append(vm[i])
        try: bm.faces.new(vs)
        except ValueError: pass
    return bm
P = Piece('trunk', ao='body', classify=classify_trunk, weights=body_weights)
# (the arms end inside the gloves: what of the hand lies within 3 cm of the wrist stays)
_wr = [J['WRR'], J['WRL']]
_tr = body_bm(BODY.faces['trunk'])
# (the collar: the jersey's print is laid round the trunk's axis, which the neck nearly lies on, so across a large quad it ran in steps: the quads near the neck's base are cut finer, on their own edges)
_near = [e for e in _tr.edges if not e.is_boundary and ((e.verts[0].co + e.verts[1].co) / 2 - NB).length < 0.125 and all(not f2.is_boundary for v in e.verts for f2 in v.link_edges)]
bmesh.ops.subdivide_edges(_tr, edges=_near, cuts=1, use_grid_fill=True, smooth=0.0)
# (and round the seat, where a sweatshirt's hem parts shirt from trousers (js/world/rider-loose.js hemAt): across a large quad the cloth tore)
def _hem(c): u = (c.z - 1.03) * .54 + (c.y + .165) * .842; d = (c.z - 1.03) * .842 - (c.y + .165) * .54; return u + d * (1.55 if d > 0 else .25)
_seat = [e for e in _tr.edges if not e.is_boundary and abs(_hem((e.verts[0].co + e.verts[1].co) / 2)) < 0.05 and all(not f2.is_boundary for v in e.verts for f2 in v.link_edges)]
bmesh.ops.subdivide_edges(_tr, edges=_seat, cuts=1, use_grid_fill=True, smooth=0.0)
cut_along(_tr, lambda c: _hem(c) if abs(c.x) < 0.26 and c.z < 1.25 else 1.0)      # (and cut along the hem itself: no triangle lies across it)
P.add(_tr, SKIN); P.add(body_bm(BODY.faces['hands'], lambda q: all(min((Vector(c) - w).length for w in _wr) < 0.032 for c in q)), SKIN)
for k in (0, 1): cut_along(P.bm, lambda c, k=k: trunk_fields(c)[k])   # the collar, then the armholes

# head (rigid): skull, jaw, cheeks, nose, ears
# [riders and fans] the head is painted in its own frame (as it stands before the pose: MakeHuman's upright head), so the hairline and the brows stay where they belong however it is held
_Mh = Matrix([list(map(float, r)) for r in BODY.moves['head']]); _Mhi = _Mh.inverted()
_bj = BODY.body.j; HEAD_REST_C = Vector((_bj['skull'] + _bj['top']) / 2 + np.array([0, .018, 0]))
class HeadP:
    """Round the head's own upright axis: u = azimuth (0.5 at the back, 0 / 1 at the nose), v = 0 at the crown to 1 under the chin."""
    wrap = True; base = 'head'
    def rest(self, co): return _Mhi @ Vector(co)
    def uv(self, co, n):
        d = self.rest(co) - HEAD_REST_C; r = max(d.length, 1e-6)
        return self.base, 0.5 + math.atan2(d.x, -d.y) / (2 * math.pi), math.acos(max(-1, min(1, d.z / r))) / math.pi
HEAD_P = HeadP()
def face_at(p):
    """A point of the standing head → (angle round from the nose, rad, + to the rider's right; v)."""
    _, u, v = HEAD_P.uv(_Mh @ Vector(p), None); return ((u + .5) % 1 - .5) * 2 * math.pi, v
_lips = BODY.rest[BODY.mark['lips'] > .35]; _jaw = BODY.rest[BODY.mark['jaw'] > .35]; _red = BODY.rest[BODY.mark['lips'] > .93]      # (the lips themselves: where nothing but the mouth's ring pulls)
FACE = {'eyeR': face_at(_bj['eyeR']), 'eyeL': face_at(_bj['eyeL']), 'mouth': face_at((0, _lips[:, 1].max(), (_lips[:, 2].min() + _lips[:, 2].max()) / 2)),
        'mouthW': face_at((_lips[:, 0].max(), _lips[:, 1].max() - .012, _lips[:, 2].mean()))[0], 'lipV': (face_at((0, _red[:, 1].max(), _red[:, 2].max()))[1], face_at((0, _red[:, 1].max(), _red[:, 2].min()))[1])}
class EyeP:
    """An eyeball, seen from in front of it: the iris in the tile's middle."""
    wrap = False; base = 'eye'
    def __init__(self):
        f = (_Mh.to_3x3() @ Vector((0, 1, 0))).normalized(); self.f = f; self.r = Vector((1, 0, 0)); self.up = self.r.cross(f) * -1
        self.c = {s: _Mh @ Vector(_bj['eye' + s]) for s in 'RL'}; ev = BODY.v[np.unique(BODY.faces['eyes'])]; self.R = max((Vector(q) - min(self.c.values(), key=lambda c: (Vector(q) - c).length)).length for q in ev)
    def uv(self, co, n):
        c = min(self.c.values(), key=lambda c: (co - c).length); d = co - c; return self.base, .5 + .5 * d.dot(self.r) / self.R, .5 - .5 * d.dot(self.up) / self.R
P = Piece('head', ao='body', weights=body_weights)
P.add(body_bm(BODY.faces['head']), HEAD_P)
P = Piece('eyes', ao='eyes', weights=body_weights); P.add(body_bm(BODY.faces['eyes']), EyeP())      # (a piece of their own: the app's hair colour must not find them)

# [riders and fans] (owner: "Beard and more hair") three beards, each a thin shell over the face's own skin, hidden unless worn (js/world/rider.js uBare): a moustache; a short beard
# along the jaw and round the mouth; a full one, deeper, up the cheeks. Their colour is the hair's.
def beard_shell(name, thick, amount):
    """amount(x, y, z: a point of the standing head, from the mouth's middle) → 0–1: how much beard stands there. The face's skin is cut along the beard's edge (where amount is EDGE), so the
    edge runs smooth across the quads; what lies inside is lifted off the skin by its thickness."""
    EDGE = 0.25; m = Vector((0, float(_lips[:, 1].max()), float((_lips[:, 2].min() + _lips[:, 2].max()) / 2)))
    def f(co): q = HEAD_P.rest(co); return amount(abs(q.x), q.y - m.y, q.z - m.z) - EDGE
    sk = body_bm(BODY.faces['head'], lambda q: any(f(Vector(c)) > -0.2 for c in q)); cut_along(sk, f); sk.normal_update()
    bmesh.ops.delete(sk, geom=[fc for fc in sk.faces if f(fc.calc_center_median()) <= 0], context='FACES')
    inner = [v for v in sk.verts if not v.is_boundary and f(v.co) > 0.08]
    for v in sk.verts: v.co += v.normal * (0.0009 + thick * S01(0, .5, f(v.co)))
    for _ in range(int(thick / 0.0011)): bmesh.ops.smooth_vert(sk, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)      # (a deep beard is one soft mass, not every fold of the face under it)
    P = Piece(name, ao=name, weights=body_weights); P.add(sk, Swatch('hairKey')); return P      # (its shade its own: the skin under a beard not worn stays light)
S01 = lambda a, b, x: max(0.0, min(1.0, (x - a) / (b - a))) ** 2 * (3 - 2 * max(0.0, min(1.0, (x - a) / (b - a))))
_jz = float(_jaw[:, 2].min() - (_lips[:, 2].min() + _lips[:, 2].max()) / 2)      # (the chin's underside, from the mouth)
_tash = lambda x, y, z: S01(.044, .024, x) * S01(.002, .009, z) * S01(.028, .018, z) * S01(-.034, -.016, y)
def _jawline(x, y, z, up):
    top = -0.010 + (up + 0.010) * S01(.020, .052, x)                       # (under the lower lip in the middle, up the cheeks at the sides)
    return S01(top + .010, top - .008, z) * S01(-.112, -.078, y) * S01(_jz - .036, _jz - .010, z) * (1 - .6 * S01(-.03, -.07, y) * S01(_jz, _jz - .02, z))
beard_shell('beard1', 0.0035, _tash)
beard_shell('beard2', 0.0050, lambda x, y, z: max(_tash(x, y, z), _jawline(x, y, z, 0.006)))
beard_shell('beard3', 0.0100, lambda x, y, z: max(_tash(x, y, z), _jawline(x, y, z, 0.026)))

# helmet: shell with vents (solidified), straps, rear retention dial
# [1.5.1] (owner: the rider "alien-like"; picked "a closer-fitting helmet, sunglasses, a face") a road helmet in place of the
# aero shell and its visor: a rounded shell close over the skull, open at the brow and the ears, rows of vents front to
# back; an eye shield under its rim (the kit's lens colour), the face showing below
P = Piece('helmet', bone='head', ao='body')
HELM_C = V(0, 0.398, 1.512)
bm = new_bm(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=18, radius=1.0)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < (-0.06 if v.co.y > 0.62 else -0.16 if v.co.y > -0.45 else -0.48)], context='VERTS')   # ([1.5.1] the edge over the ears: they show)
for v in bm.verts:
    back = max(0, -v.co.y)
    v.co.x *= 0.112; v.co.y *= 0.142; v.co.z *= 0.104
    v.co.y -= 0.012 * back ** 2                              # a little fuller at the back of the head
vent = []
for f in bm.faces:
    c = f.calc_center_median(); az = math.atan2(c.x, c.y); el = math.atan2(c.z, math.hypot(c.x, c.y))
    if 0.22 < el < 0.95 and min(abs(az - k * 0.3) for k in (-2, -1, 0, 1, 2)) < 0.055 and abs(az) < 1.9: vent.append(f)
    elif 0.1 < el < 0.55 and abs(abs(az) - 2.6) < 0.09: vent.append(f)     # two at the back
bmesh.ops.delete(bm, geom=vent, context='FACES')
bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(10), 3, 'X'), verts=bm.verts)
bmesh.ops.translate(bm, vec=HELM_C, verts=bm.verts)
outer = set(bm.faces)
res = bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.012)
inner_faces = [f for f in bm.faces if f not in outer]
helm_in = new_bm(); hv = {}
for f in inner_faces:
    vs = []
    for v in f.verts:
        if v not in hv: hv[v] = helm_in.verts.new(v.co)
        vs.append(hv[v])
    try: helm_in.faces.new(vs)
    except ValueError: pass
bmesh.ops.delete(bm, geom=inner_faces, context='FACES')
P.add(xform(bm, HEAD_M), Sph('helmet', hm(HELM_C), math.radians(118)))
P.add(xform(helm_in, HEAD_M), Swatch('helmetInner'))
P.add(xform(box(V(0, 0.27, 1.455), (0.05, 0.02, 0.018), bevel=0.006), HEAD_M), Swatch('strap'))   # the retention dial
for s in (-1, 1):
    # ([1.5.1] the straps: in front of and behind the ear to a buckle under it, then under the jaw to the chin — they had
    #  crossed the cheeks like a frame round the face)
    J0 = V(s * 0.088, 0.405, 1.428)
    P.add(xform(tube([V(s * 0.093, 0.445, 1.472), V(s * 0.091, 0.43, 1.45), J0], 0.0018, 0.0042, 6, 5, lateral=V(0, 1, 0)), HEAD_M), Swatch('strap'))
    P.add(xform(tube([V(s * 0.097, 0.352, 1.462), V(s * 0.094, 0.375, 1.445), J0], 0.0018, 0.0042, 6, 5, lateral=V(0, 1, 0)), HEAD_M), Swatch('strap'))
    P.add(xform(tube([J0, V(s * 0.07, 0.43, 1.405), V(s * 0.03, 0.46, 1.392)], 0.0018, 0.0042, 6, 6, lateral=V(0, 1, 0)), HEAD_M), Swatch('strap'))
# the visor ([1.26.1] owner, 18 Dec: "it extends way higher than intended and covers the helmet instead of ending at the start of
# helmet shell"): an eye shield that begins at the shell's front rim, flush with it, and hangs from there: over the eyes to just
# above the nose's tip, easing in towards the cheeks, shallower at the sides, its ends under the hinges at the temples. A dark
# frame runs round it. (The one before stood 9-18 mm off the shell: it allowed for a 12 mm wall on the shell's outside, but
# solidify adds that wall inwards — the shell's outer face is the ellipsoid itself.)
HELM_R, HELM_TILT = V(0.112, 0.142, 0.104), math.radians(10)
VIS_AZ, VIS_FRONT, VIS_SIDE = math.radians(75), 0.071, 0.043   # half its sweep; its height at the middle and at the ends
def visor_pt(k, t, off=0.0):
    """The visor at k (-1 left end .. 1 right end) and t (0 the shell's rim .. 1 its lower edge), `off` metres outward."""
    a, m = k * VIS_AZ, abs(k)
    h = VIS_SIDE + (VIS_FRONT - VIS_SIDE) * (1 - m ** 2.2) - 0.012 * max(0.0, (m - 0.8) / 0.2) ** 2   # (the lower corners rounded)
    h *= 1 - 0.10 * math.exp(-(k / 0.10) ** 2)                                                      # (a shallow notch over the nose)
    d = 0.0015 + (h - 0.0015) * t
    r = Matrix.Rotation(HELM_TILT, 3, 'X') @ V(HELM_R.x * math.sin(a), HELM_R.y * math.cos(a), 0)   # (the shell's rim: its equator, tilted)
    inw = 0.17 * (d / VIS_FRONT) ** 1.8
    n = V(math.sin(a), math.cos(a), 0)
    return HELM_C + V(r.x * (1 - inw * 0.35), r.y * (1 - inw), r.z - d) + n * off
VIS_COLS, VIS_ROWS = 25, 7
bm = new_bm()
rows = [[bm.verts.new(visor_pt(c / (VIS_COLS - 1) * 2 - 1, k / (VIS_ROWS - 1), -0.0012)) for c in range(VIS_COLS)] for k in range(VIS_ROWS)]
for k in range(VIS_ROWS - 1):
    for c in range(VIS_COLS - 1):
        bm.faces.new((rows[k][c], rows[k + 1][c], rows[k + 1][c + 1], rows[k][c + 1]))
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.0022)
# ([riders and fans] a piece of its own: the glasses can come off (js/world/rider.js uBare))
P = Piece('visor', bone='head', ao='visor')      # (its shade is its own: the face under it is not darkened for when it is off)
P.add(xform(bm, HEAD_M), Swatch('lens'))
_top = [visor_pt(c / 24 * 2 - 1, 0.0) for c in range(25)]
_low = [visor_pt(1, t) for t in (0.0, 0.35, 0.7)] + [visor_pt(1 - c / 24 * 2, 1.0) for c in range(25)] + [visor_pt(-1, t) for t in (0.7, 0.35, 0.0)]
P.add(xform(outward(tube(_top, 0.0024, 0.0024, 5, 1)), HEAD_M), BLACK)      # the brow: a dark line between the shell and the lens
P.add(xform(outward(tube(_low, 0.0015, 0.0015, 4, 1)), HEAD_M), BLACK)      # the lens's edge
for s in (-1, 1):
    h = visor_pt(s * 0.97, 0.5)
    P.add(xform(cyl(V(h.x - s * 0.004, h.y, h.z), V(h.x + s * 0.005, h.y, h.z), 0.009, 12), HEAD_M), BLACK)   # the hinges, on its ends

# legs (one blob each, skinned to pelvis/thigh/shin/foot)
for side, s in SIDES.items():
    hip, knee, ank = J['HIP' + side], J['KNEE' + side], J['ANKLE' + side]
    THP, SHP = THIGH_P[side], SHIN_P[side]
    P = Piece('leg' + side, ao='body', weights=body_weights,
              classify=lambda c, side=side, THP=THP, SHP=SHP: THP if nearest_seg(c, ['thigh' + side, 'shin' + side]) == 'thigh' + side else SHP)
    # (the leg ends inside the shoe: what of the foot lies within 4.5 cm of the ankle, on this side, stays)
    P.add(body_bm(BODY.faces['leg' + side]), SKIN); P.add(body_bm(BODY.faces['feet'], lambda q, ank=ank, s=s: all(c[0] * s > 0 and (Vector(c) - ank).length < 0.045 for c in q)), SKIN)

# hands (rigid): gloved hand wrapped over the hood
for side, s in SIDES.items():
    g, w = J['G' + side], J['WR' + side]
    E = [('cap', (tuple(w + V(0, 0.005, 0.0)), tuple(g + V(-s * 0.002, -0.012, 0.016))), 0.03),          # palm
         ('cap', (tuple(w + V(s * 0.012, 0.0, -0.004)), tuple(g + V(s * 0.016, -0.02, 0.008))), 0.022),
         ('cap', (tuple(g + V(0, -0.015, 0.02)), tuple(g + V(0, 0.026, 0.02))), 0.021),                  # knuckles to fingers
         ('cap', (tuple(g + V(0, 0.026, 0.018)), tuple(g + V(0, 0.046, -0.01))), 0.017),
         ('cap', (tuple(g + V(s * 0.004, 0.046, -0.012)), tuple(g + V(s * 0.006, 0.05, -0.05))), 0.012),   # fingers on the lever
         ('cap', (tuple(g + V(-s * 0.02, -0.025, 0.004)), tuple(g + V(-s * 0.026, 0.02, -0.006))), 0.011)]  # thumb inside
    P = Piece('hand' + side, bone='hand' + side, ao='body')
    P.add(meta(E, 0.0045, ratio=0.45), Cyl('glove', w, g + V(0, 0.03, 0), V(0, 0, 1)))

# shoes + pedals (rigid, foot bone). Built in the foot's own frame, then posed to the rest ankle.
# [1.26.1] (owner: "Add shoes … do 1-5") one lofted shoe in place of three blobs on a board: level slices from the sole to an open
# collar, each the foot's outline at that height (a low round toe, a straight instep, a fitted heel); a sole cut to that outline and
# turned up at the toe; a tongue; a flat dial on the outer side with its cables over the instep, and a strap over the forefoot.
SHOE_Z = CLEAT.z + 0.028                 # the upper's lower edge, on the sole (the ankle at 0)
SHOE_H = 0.050                           # its height at the sides; the heel and the tongue stand a little higher
SHOE_TOE = 0.168
SHOE_W = [(-0.070, 0.026), (-0.045, 0.0305), (0.0, 0.0300), (0.04, 0.0315), (0.09, 0.0395), (0.12, 0.0375), (0.148, 0.0290), (0.17, 0.018)]


def _round(x): x = min(1.0, max(0.0, x)); return math.sqrt(1 - (1 - x) ** 2)


def shoe_top(y):
    """The upper's height over the sole along the middle: the toe's dome, then the instep's straight line up to the tongue."""
    if y >= SHOE_TOE: return 0.0
    if y > 0.108: return 0.034 * max(0.0, 1 - ((y - 0.108) / (SHOE_TOE - 0.108)) ** 2.3) ** 0.55
    if y > 0.036: return 0.034 + 0.0195 * ((0.108 - y) / 0.072) ** 1.25
    return 0.0535 + 1.3 * (0.036 - y)


def shoe_back(h): return float(np.interp(h, [0, 0.007, 0.015, 0.024, 0.034, 0.042, SHOE_H], [-0.0545, -0.0590, -0.0605, -0.0590, -0.0530, -0.0465, -0.0405]))   # (round at the heel, in to the Achilles)
def shoe_front(h):
    lo, hi = -0.02, SHOE_TOE
    for _ in range(30):
        m = (lo + hi) / 2
        if shoe_top(m) > h: lo = m
        else: hi = m
    return lo


def shoe_lift(y, h=0.0):   # the toe's spring (fading up the shoe), past the cleat
    return 0.011 * max(0.0, (y - 0.118) / 0.05) ** 1.7 * max(0.0, 1 - h / 0.06)


def shoe_half(y, h):
    """Half the shoe's width at `y` along it and `h` above the sole."""
    w = np.interp(y, [a for a, _ in SHOE_W], [b for _, b in SHOE_W])
    q = min(1.0, h / max(shoe_top(y), 1e-5)) if y < SHOE_TOE - 1e-6 else 1.0
    return w * _round((y - shoe_back(h)) / 0.032) * _round((SHOE_TOE + 0.001 - y) / 0.034) * (1 - q ** 3.2) ** 0.45 * (1 + 0.05 * math.sin(math.pi * min(1, h / 0.034)))


def shoe_pt(s, y, q, side, off=0.0):
    """On the upper: `y` along it, `q` of its height there (1: the middle of the top), `side` 1 outer, -1 inner; `off` outward."""
    h = q * min(shoe_top(y), 0.075)
    def at(yy, qq):
        hh = qq * min(shoe_top(yy), 0.075)
        return V(shoe_mid(s, yy) + s * side * shoe_half(yy, hh), yy, SHOE_Z + hh + shoe_lift(yy, hh))
    p = at(y, q)
    if off:
        n = (at(y + 0.002, q) - at(y - 0.002, q)).cross(at(y, min(1, q + 0.03)) - at(y, q - 0.03))
        n.normalize(); n = n if n.dot(V(s * side * 0.6, 0, 0.8)) > 0 else -n
        p = p + n * off
    return p


def shoe_mid(s, y): return -s * 0.006 * max(0.0, (y - 0.03) / 0.13) ** 1.4   # (the toe a little inward)


SHOE_YZ = (-0.085, 0.178, -0.062, 0.030)
SHOE_COLS = 30
for side, s in SIDES.items():
    a = REST_CRANK + (0 if side == 'R' else math.pi)
    Rf = rot_x(ankle_pitch(a)); ank = J['ANKLE' + side]
    M = Matrix.Translation(ank) @ Rf.to_4x4()
    Minv = Rf.transposed()
    P = Piece('foot' + side, bone='foot' + side, ao='body')
    shoeP = Side('shoe', *SHOE_YZ, frame=(ank, Minv))
    cleat = CLEAT
    def outline(h, grow=0.0):
        y0, y1 = shoe_back(h), shoe_front(h); out = []
        for k in range(SHOE_COLS):
            t = 2 * math.pi * k / SHOE_COLS; y = (y0 + y1) / 2 + (y1 - y0) / 2 * math.cos(t)
            g = shoe_half(y, h) + grow * abs(math.sin(t))
            out.append((shoe_mid(s, y) + (g if math.sin(t) >= 0 else -g), y + grow * math.cos(t)))
        return out
    # the upper: slices, closer together over the toe's dome
    hs = [0, 0.004, 0.009, 0.015, 0.021, 0.026, 0.030, 0.0325, 0.0345, 0.0375, 0.042, 0.046, SHOE_H]
    bm = new_bm(); rings = []
    for h in hs:
        k2 = max(0.0, (h - 0.030) / (SHOE_H - 0.030)) ** 1.4
        rings.append([bm.verts.new((x, y, SHOE_Z + h + shoe_lift(y, h) + k2 * 0.012 * min(1.0, max(0.0, (-y - 0.008) / 0.030)) ** 1.5))
                      for x, y in outline(h)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(SHOE_COLS):
            n = (k + 1) % SHOE_COLS; bm.faces.new((r0[k], r0[n], r1[n], r1[k]))
    rim = [v.co.copy() for v in rings[-1]]; inside = [v.co.copy() for v in rings[-2]]
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    if sum(f.normal.dot(f.calc_center_median() - V(0, 0.04, -0.02)) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    skin = BVHTree.FromBMesh(bm)
    def lie(p, off, frm=V(0, 0.07, SHOE_Z + 0.005)):
        """A point over the shoe, laid on the upper as built (its facets, not the curve they stand for), `off` proud of it."""
        d = (p - V(0, p.y, frm.z)).normalized(); hit = skin.ray_cast(V(0, p.y, frm.z) + d * 0.08, -d)
        return hit[0] + hit[1].normalized() * off * (1 if hit[1].dot(d) > 0 else -1) if hit[0] is not None else p
    P.add(xform(bm, M), shoeP)
    # the collar: a padded edge; the dark lining under it, round the sock
    P.add(xform(outward(tube(rim + rim[:1], 0.0028, 0.0028, 6, 1, caps=False)), M), Swatch('strap'))
    bm = new_bm(); bm.faces.new([bm.verts.new(p) for p in inside]); bm.normal_update()
    if list(bm.faces)[0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    P.add(xform(bm, M), Swatch('strap'))
    # the sole: the upper's own outline, a little proud of it, its lower edge drawn in
    bm = new_bm(); rows = []
    for grow, dz in ((0.0, 0.0006), (0.0016, -0.0008), (0.0014, -0.0055), (-0.0020, -0.0085)):
        rows.append([bm.verts.new((x, y, SHOE_Z + dz + shoe_lift(y))) for x, y in outline(0, grow)])
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(SHOE_COLS):
            n = (k + 1) % SHOE_COLS; bm.faces.new((r0[k], r1[k], r1[n], r0[n]))
    for k in range(1, SHOE_COLS // 2):                                   # (its underside: strips across, so the toe's curve holds)
        a0, b0, a1, b1 = rows[-1][k], rows[-1][-k], rows[-1][(k + 1) % SHOE_COLS], rows[-1][-(k + 1)]
        if a1 is b1: bm.faces.new((a0, b0, a1))
        else: bm.faces.new((a0, b0, b1, a1))
    bm.faces.new((rows[-1][0], rows[-1][-1], rows[-1][1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    P.add(xform(bm, M), Swatch('sole'))
    # the tongue, over the instep and up past the collar
    top = lambda y, up: V(shoe_mid(s, y), y, SHOE_Z + shoe_top(y) + up)
    P.add(xform(outward(tube([lie(top(0.090, 0), -0.0012)] + [lie(top(y, 0), 0.0010) for y in (0.080, 0.070, 0.060, 0.050)] + [V(0, 0.0345, SHOE_Z + 0.0605), V(0, 0.0315, SHOE_Z + 0.0690)],
                     0.0125, 0.0020, 8, 2)), M), Swatch('strap'))
    # the cables, from side to side over it, and the dial that winds them, flat on the outer side
    us = (-1, -0.75, -0.5, -0.25, 0.25, 0.5, 0.75, 1)
    for y, dy in ((0.084, -0.010), (0.070, -0.010), (0.056, -0.008)):
        pts = [shoe_pt(s, y + dy * (u + 1) / 2, 1 - 0.26 * abs(u) ** 1.6, 1 if u > 0 else -1) for u in us]; pts = [lie(q, 0.0009 + 0.0032 * max(0.0, 1 - abs(u) * 1.6)) for q, u in zip(pts, us)]
        P.add(xform(outward(tube(pts, 0.0011, 0.0011, 5, 2)), M), Swatch('alloy'))
    d0, d1 = shoe_pt(s, 0.046, 0.66, 1), shoe_pt(s, 0.046, 0.66, 1, 0.0052); dn = (d1 - d0).normalized()
    P.add(xform(cyl(d0 - dn * 0.002, d1, 0.0098, 14, 0.0090), M), BLACK)
    P.add(xform(cyl(d1, d1 + dn * 0.0008, 0.0060, 12), M), ALLOY)
    # the forefoot's strap
    pts = [lie(shoe_pt(s, 0.104 + 0.004 * u, 1 - 0.62 * abs(u) ** 2, 1 if u > 0 else -1), 0.0012) for u in [k / 8 for k in range(-8, 9) if k]]
    P.add(xform(outward(tube(pts, 0.0062, 0.0016, 8, 1, lateral=V(0, 1, 0))), M), Swatch('strap'))
    P.add(xform(box(cleat + V(0, 0, 0.0145), (0.05, 0.062, 0.009), bevel=0.003), M), Swatch('cleat'))
    # pedal body under the cleat, spindle back to the crank arm
    P.add(xform(box(cleat + V(0, 0.003, 0.002), (0.062, 0.078, 0.017), bevel=0.005, segs=2), M), BLACK)
    P.add(xform(cyl(cleat + V(-s * 0.02, 0, 0), cleat + V(-s * 0.037, 0, 0), 0.0065, 10), M), ALLOY)


# =====================================================================================================
# Painters
# =====================================================================================================
FONT_PATHS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              '/Library/Fonts/Arial Bold.ttf']


def font(px):
    for p in FONT_PATHS:
        if os.path.exists(p): return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def mix(a, b, m):
    m = np.clip(m, 0, 1)[..., None]; return a * (1 - m) + b * m


def band(x, lo, hi, soft=0.004):
    return np.clip((x - lo) / soft + 0.5, 0, 1) * np.clip((hi - x) / soft + 0.5, 0, 1)


def fill(shape, hexc): return np.broadcast_to(hexrgb(hexc), shape + (3,)).copy()


def noise(shape, amp, seed):
    rng = np.random.default_rng(seed); return 1 + (rng.random(shape) - 0.5) * amp


def paint_torso(U, Vv, k):
    t = 1 - Vv; u = U % 1
    c = fill(U.shape, k['main'])
    if k['checks']:   # pacer: big yellow/black checks above the pockets
        q = (np.floor(u * 16) + np.floor(t * 10)) % 2
        c = mix(c, hexrgb(k['checks']), (q > 0.5) * (t > 0.44) * (t < 0.92))
    side = np.minimum(np.abs(u - 0.25), np.abs(u - 0.75))
    c = mix(c, hexrgb(k['panel']), band(side, -1, 0.065, 0.006) * (t > 0.27))           # side panels
    c = mix(c, hexrgb(k['accent']), band(side, 0.065, 0.072, 0.003) * (t > 0.3) * (t < 0.9))
    pocket = band(u, 0.355, 0.645, 0.004) * band(t, 0.285, 0.43, 0.004)
    c = mix(c, c * 0.82, pocket)                                                          # pockets, a shade darker
    for e in (0.355, 0.452, 0.548, 0.645):
        c = mix(c, c * 0.55, band(u, e - 0.002, e + 0.002, 0.002) * band(t, 0.285, 0.43, 0.004))
    c = mix(c, c * 0.6, band(t, 0.427, 0.433, 0.003) * band(u, 0.355, 0.645, 0.004))
    c = mix(c, hexrgb(k['panel']), band(t, 0.27, 0.29, 0.004))                             # gripper hem
    c = mix(c, hexrgb(k['shorts']), t < 0.27)                                             # bib shorts
    c = mix(c, hexrgb('#2a2d33'), band(u, -1, 0.004, 0.002) + band(u, 0.996, 2, 0.002))   # zip
    c = mix(c, hexrgb(k['panel']), band(t, 0.94, 2, 0.006))                               # collar
    c = mix(c, hexrgb(k['accent']), band(t, 0.928, 0.94, 0.003))
    # [second round] cloth has folds (owner's reference): creases across the belly where he bends, pulled lines from the armpits, a soft light along the spine and the chest.
    # Lightness only, and within what the app's kit colours keep (rider.js: a shade's ratio to its colour, .55 – 1.45).
    front = np.cos((u - 0.0) * 2 * math.pi) * .5 + .5; rng = np.random.default_rng(4); f = np.zeros(U.shape)
    for k_ in range(7): f += rng.uniform(.5, 1) * np.sin((t * rng.uniform(38, 70) + rng.uniform(0, 6) + .9 * np.sin(u * 2 * math.pi * rng.integers(1, 4) + rng.uniform(0, 6)))) * band(t, .30, .56, .06)
    f = f / 7 * (.35 + .65 * front)
    for sgn in (1, -1): d = (u - (.25 if sgn > 0 else .75)); f += .5 * np.sin((d * 26 * sgn + (t - .78) * 34)) * np.exp(-(d / .10) ** 2 - ((t - .74) / .12) ** 2)      # (from the armpits)
    c = c * (1 + .16 * f)[..., None] * (1 + .05 * np.cos((u - .5) * 2 * math.pi) * band(t, .45, .95, .1))[..., None]
    return c * noise(U.shape, 0.035, 1)[..., None]


def text_torso(img, t, k):
    draw_text(img, t, 'BIKEFREE', 0.5, 1 - 0.6, 0.085, k['accent'] if not k['checks'] else '#16181c', box_col=None if not k['checks'] else '#ffd21f')
    draw_text(img, t, 'bikefree', 0.88, 1 - 0.78, 0.05, k['accent'] if not k['checks'] else '#16181c')


def paint_arm(U, Vv, k):
    t = 1 - Vv   # 0 at the shoulder, 1 at the elbow
    c = fill(U.shape, k['main'])
    if k['checks']:
        q = (np.floor((U % 1) * 6) + np.floor(t * 5)) % 2
        c = mix(c, hexrgb(k['checks']), q > 0.5)
    c = mix(c, hexrgb(k['panel']), band(t, 0.4, 0.5, 0.006))
    c = mix(c, hexrgb(k['accent']), band(t, 0.385, 0.4, 0.004))
    c = mix(c, hexrgb(SWATCH['skin']) * 1.0, t > 0.5)
    return c * noise(U.shape, 0.03, 2)[..., None]


def paint_thigh(U, Vv, k):
    t = 1 - Vv; u = U % 1
    c = fill(U.shape, k['shorts'])
    side = np.minimum(np.abs(u - 0.25), np.abs(u - 0.75))
    c = mix(c, hexrgb(k['main']), band(side, -1, 0.012, 0.004) * (t < 0.6))
    c = mix(c, hexrgb('#2b2e34'), band(t, 0.6, 0.665, 0.004))
    c = mix(c, hexrgb(k['main']), band(t, 0.62, 0.635, 0.003))
    c = mix(c, hexrgb(SWATCH['skin']), t > 0.665)
    return c * noise(U.shape, 0.03, 3)[..., None]


def paint_shin(U, Vv, k):
    t = 1 - Vv
    c = fill(U.shape, SWATCH['skin'])
    sock = '#f2f2f2' if not k['checks'] else '#16181c'
    c = mix(c, hexrgb(sock), t > 0.66)
    c = mix(c, hexrgb(k['main']), band(t, 0.7, 0.735, 0.004))
    c = mix(c, hexrgb(k['panel'] if not k['checks'] else '#ffd21f'), band(t, 0.735, 0.75, 0.003))
    return c * noise(U.shape, 0.025, 4)[..., None]


def paint_head(U, Vv, k):
    """[riders and fans] The head in its own frame: skin; the hair cropped short under the helmet, down to the ears' tops and the nape; brows; lips. Hair and brows in the key colour
    the app turns into the rider's own.
    [second round, 1 Jan 2027] (owner's reference for the cyclists: a painted face, not one flat tone) colour in the cheeks, the nose and the ears, shade round the eyes and under
    the lower lip, a lash line on the upper lid, fuller brows with a taper, lips in two tones. Every tone stays a skin tone (red over green over blue), so the app's skin slot
    still recolours all of it and keeps the shading."""
    a = ((U + .5) % 1 - .5) * 2 * math.pi; aa = np.abs(a); g = lambda x, y, sx, sy: np.exp(-(x / sx) ** 2 - (y / sy) ** 2)
    c = fill(U.shape, SWATCH['skin']) * noise(U.shape, 0.02, 5)[..., None]
    ev = FACE['eyeR'][1]; ea = abs(FACE['eyeR'][0]); ma, mv = FACE['mouth']; w = abs(FACE['mouthW']) * 1.02; mid = mv + .011; v0, v1 = mid - .014, mid + .019      # (the lips by where the mouth is seen to lie, measured with painted lines (BF_CAL=1): 'lipV' lay on the upper lip, and no lip was ever tinted)
    warm = np.array([1.06, .90, .86]); cool = np.array([.80, .72, .70])
    c = mix(c, c * warm, .55 * g(aa - ea * 1.55, Vv - (ev + .075), .30, .050))                       # the cheeks
    c = mix(c, c * warm, .45 * g(a, Vv - (ev + .066), .10, .022))                                     # the nose's tip
    c = mix(c, c * warm, .50 * band(aa, 1.25, 1.95, .12) * band(Vv, ev - .03, ev + .09, .03))          # the ears
    c = mix(c, c * cool, .34 * g(aa - ea, Vv - (ev - .012), .17, .030))                               # the sockets: the eyes sit in a little shade
    c = mix(c, c * cool, .30 * g(a, Vv - (mv + .045), w * .7, .010))                                   # under the lower lip
    c = mix(c, c * np.array([1.05, 1.03, 1.0]), .5 * g(a, Vv - (ev - .075), .45, .030))                # the brow's light
    # where the hair ends, by the angle round from the nose. [second round] It showed nowhere in front (the line lay under the helmet, whose rim is at about .52 here: measured
    # with painted lines, BF_CAL): now a fringe under the rim, down the temple to a sideburn before the ear, round above the ear, and down to the nape; its edge in strands
    line = np.interp(aa, [0, .45, .80, 1.05, 1.25, 1.40, 1.60, 1.85, 2.30, math.pi], [.540, .548, .565, .600, .648, .600, .560, .580, .660, .700]) + .005 * np.sin(a * 23) + .003 * np.sin(a * 57 + 1.3)
    hair = band(Vv, -1, line, 0.010) * (.80 + .20 * (.5 + .5 * np.sin(a * 150 + 9 * Vv)) * noise(U.shape, 0.5, 9))
    dark = np.zeros(U.shape)
    for s_ in ('eyeR', 'eyeL'):
        e0, e1 = FACE[s_]; x = (a - e0) * (1 if e0 > 0 else -1); t = np.clip(x / .33, -1, 1)
        arch = e1 - .058 - .012 * np.cos(t * math.pi / 2) + .008 * np.clip(t, 0, 1); th = .0125 * (1 - .55 * np.clip(t, 0, 1) ** 2) * (1 - .25 * np.clip(-t, 0, 1))      # (thick over the eye, tapering out)
        hair = np.maximum(hair, band(x, -.22, .36, .03) * band(Vv, arch - th, arch + th, .005))
        lid = e1 - .0165 * np.cos(np.clip(x / .175, -1, 1) * math.pi / 2) - .002
        dark = np.maximum(dark, band(x, -.17, .19, .02) * band(Vv, lid - .0040, lid + .0030, .003) * .85)      # the lash line
    lips = np.clip(1 - (a / (w * .80)) ** 2, 0, 1) ** .8 * band(Vv, v0 + .004 * (a / (w * .8)) ** 2, v1 - .010 * (a / (w * .8)) ** 2, .004)      # (narrowing to the corners)
    c = mix(c, c * np.array([.86, .60, .60]), lips * .95); c = mix(c, c * np.array([.86, .80, .80]), lips * band(Vv, v0, mid, .004) * .55)      # (the upper lip a shade deeper)
    c = mix(c, c * .55, np.clip(1 - (a / (w * .92)) ** 2, 0, 1) ** .5 * band(Vv, mid - .0022, mid + .0022, .002) * .8)      # (the line between them)
    c = mix(c, c * np.array([.34, .26, .24]), dark)
    if os.environ.get('BF_CAL'):
        for vv, col in zip([float(x) for x in os.environ['BF_CAL'].split(',')], ('#ff0000', '#00ff00', '#0000ff', '#ffff00', '#ff00ff', '#00ffff')): c = mix(c, hexrgb(col), band(Vv, vv - .002, vv + .002, .001) * band(aa, -1, 2.2, .01))
    return mix(c, hexrgb(HAIR_KEY), np.clip(hair, 0, 1))


def paint_eye(U, Vv, k):
    """[second round] the eye: a clear white, a warm iris that is lighter toward the pupil's lower edge, a dark ring round it, a pupil and a light in it."""
    r = np.hypot(U - .5, Vv - .5) * 2; c = fill(U.shape, '#f1eee8') * (1 - .22 * np.clip((.5 - Vv) * 2.2, 0, 1))[..., None]      # (the white, shaded under the upper lid)
    iris = mix(fill(U.shape, '#6b4424'), hexrgb('#a9743a'), np.clip((Vv - .42) * 4, 0, 1) * band(r, .16, .36, .06))
    c = mix(c, iris, band(r, -1, .40, .03)); c = mix(c, hexrgb('#24150c'), band(r, .34, .42, .03) * .85); c = mix(c, hexrgb('#0b0a0a'), band(r, -1, .17, .03))
    return mix(c, hexrgb('#ffffff'), band(np.hypot(U - .42, Vv - .40) * 2, -1, .075, .03) * .9)


def paint_helmet(U, Vv, k):
    u = U % 1; ang = (u - 0.5) * 2 * math.pi; el = Vv * math.radians(118)
    x = np.sin(el) * np.sin(ang)          # sideways component of the surface direction
    c = fill(U.shape, k['helmet'])
    c = mix(c, hexrgb(k['helmetAccent']), band(np.abs(x), -1, 0.05, 0.01) * (Vv < 0.75))
    c = mix(c, hexrgb('#2a2c31'), band(Vv, 0.86, 2, 0.01))
    c = mix(c, hexrgb(k['helmetAccent']), band(Vv, 0.8, 0.86, 0.008) * band(np.abs(u - 0.5), -1, 0.32, 0.01))
    return c


def paint_glove(U, Vv, k):
    u = U % 1
    c = fill(U.shape, SWATCH['glove'])
    return mix(c, hexrgb(k['main']), band(np.abs(u - 0.5), -1, 0.12, 0.02) * band(Vv, 0.3, 0.7, 0.03))


def paint_frame(Y, Z, side, k):
    c = fill(Y.shape, k['frame']) * noise(Y.shape, 0.02, 6)[..., None]
    # accent fade low on the seat tube and fork tips
    fork = np.clip((0.62 - Z) / 0.2, 0, 1) * (Y > 0.5)
    c = mix(c, hexrgb(k['frameAccent']), fork * 0.9)
    stb = band(Z, 0.48, 0.6, 0.01) * band(Y, -0.12, -0.02, 0.01)
    c = mix(c, hexrgb(k['frameAccent']), stb)
    return c


def frame_decals(img, t, side, k):
    """Down-tube logo along the tube; head-tube badge; seat-tube pinstripe text. In world (Y, Z)."""
    a, b = BB + V(0, 0, 0.015), HB
    if side == 'R':
        p0, p1 = a.lerp(b, 0.22), a.lerp(b, 0.8)
    else:
        p0, p1 = a.lerp(b, 0.8), a.lerp(b, 0.22)
    draw_text_line(img, t, 'bikefree', p0, p1, 0.034, '#ffffff' if not k['checks'] else '#ffd21f', side)
    draw_disc(img, t, V(0, 0.493, 0.8), 0.016, k['frameAccent'], side)


def paint_rim(U, Vv, k):
    c = fill(U.shape, '#1b1d21') * noise(U.shape, 0.03, 7)[..., None]
    c = mix(c, hexrgb('#5b5f66'), band(Vv, 0.9, 2, 0.02))       # braking-free bead edge, slightly lighter
    return c


def rim_decals(img, t, k):
    for u0 in (0.12, 0.62):
        draw_text(img, t, 'BIKEFREE', u0 + 0.12, 0.5, 0.55, '#ffffff' if not k['checks'] else '#ffd21f', wide=True)


def paint_rotor(U, Vv, k):
    u = U % 1
    c = fill(U.shape, '#b4b8bf')
    holes = (np.abs(((u * 48) % 1) - 0.5) < 0.18) * (np.abs(((Vv * 3 + np.floor(u * 48) * 0.5) % 1) - 0.5) < 0.2) * (Vv > 0.15) * (Vv < 0.85)
    return mix(c, hexrgb('#202226'), holes)


def paint_tape(U, Vv, k):
    s = (U * 160 + Vv * 1.0) % 1
    c = fill(U.shape, '#1b1c1f')
    return mix(c, hexrgb('#2a2c31'), band(s, 0.0, 0.08, 0.02))


def paint_chain(U, Vv, k):
    s = (U * 110) % 1
    c = fill(U.shape, '#5d6168')
    c = mix(c, hexrgb('#9aa0a8'), band(s, 0.1, 0.45, 0.04))
    return c


def paint_shoe(Y, Z, side, k):
    c = fill(Y.shape, k['shoe'])
    main = k['main'] if not k['checks'] else '#ffd21f'
    h = Z - SHOE_Z                                                               # (height over the sole)
    c = mix(c, hexrgb(k['panel']), band(Y + 0.35 * h, -1, -0.030, 0.0015))        # the heel counter, leaning forward
    c = mix(c, hexrgb(main), band(Y + 0.35 * h, -0.030, -0.0245, 0.0012))         # a stripe along it
    for e in (0.122, 0.130, 0.138):                                              # three vents by the toes
        c = mix(c, c * 0.35, band(Y - 0.25 * h, e, e + 0.0026, 0.0006) * band(h, 0.009, 0.020, 0.001))
    return c


def paint_bottle(U, Vv, k):
    t = 1 - Vv
    c = fill(U.shape, '#f0f0ee')
    c = mix(c, hexrgb(k['main']), band(t, 0.35, 0.65, 0.01))
    return c


def bottle_decals(img, t, k):
    draw_text(img, t, 'bikefree', 0.5, 0.5, 0.18, '#ffffff' if not k['checks'] else '#16181c')


def paint_screen(U, Vv, k):
    c = fill(U.shape, '#1d2a2a')
    return mix(c, hexrgb('#a9c4b8'), band(Vv, 0.06, 0.94, 0.02) * band(U, 0.06, 0.94, 0.02) * 0.25)


def screen_decals(img, t, k):
    draw_text(img, t, '32.4', 0.5, 0.32, 0.26, '#d9f2e6')
    draw_text(img, t, '245 W', 0.5, 0.7, 0.18, '#d9f2e6')


PAINT = {'torso': paint_torso, 'arm': paint_arm, 'thigh': paint_thigh, 'shin': paint_shin, 'head': paint_head,
         'helmet': paint_helmet, 'glove': paint_glove, 'rim': paint_rim, 'rotor': paint_rotor, 'tape': paint_tape,
         'chain': paint_chain, 'bottle': paint_bottle, 'screen': paint_screen, 'eye': paint_eye}
SIDE_PAINT = {'frame': (paint_frame, FRAME_P), 'shoe': (paint_shoe, Side('shoe', *SHOE_YZ))}
DECALS = {'torso': text_torso, 'rim': rim_decals, 'bottle': bottle_decals, 'screen': screen_decals}


def draw_text(img, t, s, u, v, h, col, box_col=None, wide=False):
    """Text centred at tile-domain (u, v); h = cap height as a share of the tile height."""
    px_h = max(6, int(h * t.h / (1 + 2 * t.mv)))
    f = font(px_h)
    bbox = f.getbbox(s); tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    layer = Image.new('RGBA', (tw + 8, th + 8), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((4 - bbox[0], 4 - bbox[1]), s, font=f, fill=col)
    if wide: layer = layer.resize((int(layer.width * 1.6), layer.height))
    x, y = t.px(u, v)
    img.alpha_composite(layer, (int(x - layer.width / 2), int(y - layer.height / 2)))


def draw_text_line(img, t, s, p0, p1, h_m, col, side):
    """Text along a world segment on a side tile (Y, Z metres), h_m tall."""
    proj = FRAME_P
    def to_px(p):
        u = (p.y - proj.y0) / (proj.y1 - proj.y0); u = u if side == 'R' else 1 - u
        return t.px(u, (proj.z1 - p.z) / (proj.z1 - proj.z0))
    a, b = to_px(p0), to_px(p1)
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
    px_h = int(h_m / (proj.z1 - proj.z0) * t.h / (1 + 2 * t.mv))
    f = font(px_h); bbox = f.getbbox(s)
    layer = Image.new('RGBA', (bbox[2] - bbox[0] + 8, bbox[3] - bbox[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((4 - bbox[0], 4 - bbox[1]), s, font=f, fill=col)
    layer = layer.resize((int(L), layer.height)).rotate(ang, expand=True, resample=Image.BICUBIC)
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def draw_disc(img, t, p, r, col, side):
    proj = FRAME_P
    u = (p.y - proj.y0) / (proj.y1 - proj.y0); u = u if side == 'R' else 1 - u
    x, y = t.px(u, (proj.z1 - p.z) / (proj.z1 - proj.z0))
    rp = r / (proj.z1 - proj.z0) * t.h
    ImageDraw.Draw(img).ellipse((x - rp, y - rp, x + rp, y + rp), fill=col)


def pack_tiles():
    """Skyline bottom-left packing into a 2048-wide atlas; the height is rounded up to 128 px."""
    global ATLAS_H
    GAP = 4
    sky = [(0, ATLAS, 0)]   # (x, width, y)
    for t in sorted(TILES.values(), key=lambda t: (-t.h, -t.w)):
        w = t.w + GAP; best = None
        for i, (x, _, _) in enumerate(sky):
            if x + w > ATLAS + GAP: break
            y = 0; span = 0; j = i
            while span < w and j < len(sky):
                y = max(y, sky[j][2]); span += sky[j][1]; j += 1
            if best is None or y < best[1] or (y == best[1] and x < best[0]): best = (x, y)
        t.x, t.y = best
        top = best[1] + t.h + GAP
        new = []
        for x, sw, y in sky:   # cut [best.x, best.x + w) out of the skyline
            x1 = x + sw
            if x1 <= best[0] or x >= best[0] + w: new.append((x, sw, y)); continue
            if x < best[0]: new.append((x, best[0] - x, y))
            if x1 > best[0] + w: new.append((best[0] + w, x1 - best[0] - w, y))
        new.append((best[0], w, top)); sky = sorted(new)
    ATLAS_H = int(math.ceil(max(t.y + t.h for t in TILES.values()) / 128) * 128)
    assert ATLAS_H <= 4096, 'atlas overflow'


def paint_atlas(kit):
    k = KIT[kit]
    atlas = Image.new('RGBA', (ATLAS, ATLAS_H), (128, 128, 128, 255))
    for t in TILES.values():
        I, Jj = np.meshgrid(np.arange(t.w) + 0.5, np.arange(t.h) + 0.5)
        U = -t.mu + I / t.w * (1 + 2 * t.mu); Vv = -t.mv + Jj / t.h * (1 + 2 * t.mv)
        if t.name == 'swatches':
            img = np.zeros((t.h, t.w, 3))
            for i, n in enumerate(swatch_names):
                col = hexrgb(SWATCH[n])
                if n == 'gloveAccent': col = hexrgb(k['main'])
                img[(i // SW_N) * SW_PX:(i // SW_N + 1) * SW_PX, (i % SW_N) * SW_PX:(i % SW_N + 1) * SW_PX] = col
        elif t.base in SIDE_PAINT:
            fn, proj = SIDE_PAINT[t.base]; side = t.name[-1]
            Uw = U if side == 'R' else 1 - U
            Y = proj.y0 + Uw * (proj.y1 - proj.y0); Z = proj.z1 - Vv * (proj.z1 - proj.z0)
            img = fn(Y, Z, side, k)
        else:
            img = PAINT[t.base](U, Vv, k)
        tile_img = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
        if t.base in DECALS: DECALS[t.base](tile_img, t, k)
        if t.base == 'frame': frame_decals(tile_img, t, t.name[-1], k)
        atlas.paste(tile_img, (t.x, t.y))
    return atlas.convert('RGB')


# =====================================================================================================
# Export
# =====================================================================================================
def to3(v): return (-v.x, v.z, v.y)


def corner_normals(bm, f, cos_lim=math.cos(math.radians(42))):
    out = []
    for l in f.loops:
        if not f.smooth:
            out.append(f.normal.copy()); continue
        n = Vector((0, 0, 0))
        for f2 in l.vert.link_faces:
            if f2.normal.dot(f.normal) >= cos_lim: n += f2.normal * max(f2.calc_area(), 1e-9)
        out.append(n.normalized() if n.length > 0 else f.normal.copy())
    return out


def bone_weights(piece, co):
    """Blend between the nearest bone and its neighbours by distance (minus each bone's nominal radius)."""
    cands = piece.cands
    if co.x > 0.03: cands = [b for b in cands if not b.endswith('L') or b in ('pelvis', 'chest', 'head')]
    if co.x < -0.03: cands = [b for b in cands if not b.endswith('R') or b in ('pelvis', 'chest', 'head')]
    e = {}
    for b in cands:
        d, _ = seg_dist(co, *SEG[b]); e[b] = d - RAD[b]
    p = min(e, key=e.get)
    w = {p: 1.0}
    for b in NEIGH[p]:
        if b in e: w[b] = math.exp(-((e[b] - e[p]) / 0.028) ** 2)
    return w


AO_DIRS = []
for i in range(20):   # cosine-weighted hemisphere, fixed
    r1 = (i + 0.5) / 20; r2 = (i * 0.618034) % 1
    rr = math.sqrt(r1); th = 2 * math.pi * r2
    AO_DIRS.append(Vector((rr * math.cos(th), rr * math.sin(th), math.sqrt(max(0, 1 - r1)))))


def build_ao(pieces=None):
    groups = {}
    for p in (PIECES if pieces is None else pieces): groups.setdefault(p.ao, []).append(p)
    trees = {}
    for g, ps in groups.items():
        bm = new_bm()
        for p in ps:
            vm = {v: bm.verts.new(v.co) for v in p.bm.verts}
            for f in p.bm.faces:
                try: bm.faces.new([vm[v] for v in f.verts])
                except ValueError: pass
        trees[g] = BVHTree.FromBMesh(bm); bm.free()
    return trees


def ao_at(tree, co, n, maxd):
    t = n.orthogonal().normalized(); b = n.cross(t); occ = 0.0
    o = co + n * 0.0015
    for d in AO_DIRS:
        w = t * d.x + b * d.y + n * d.z
        hit = tree.ray_cast(o, w, maxd)
        if hit[0] is not None: occ += 1 - (hit[3] / maxd) ** 2
    return 1 - 0.8 * occ / len(AO_DIRS)


MORPH_SRC = []      # ([riders and fans] the body's corners as exported: their number and where they are, for the other shapes)


def mesh_of(pieces, trees):
    """The pieces as one mesh (the model's format) and the triangles per piece, in order."""
    pos, nrm, uvs, sk, sw, shade, idx = [], [], [], [], [], [], []
    tri_by = {}
    for P in pieces:
        bm = P.bm
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.normal_update(); bm.verts.ensure_lookup_table()
        # weights per vertex
        if P.bone:
            W = {v.index: {P.bone: 1.0} for v in bm.verts}
        else:
            W = {v.index: (P.weights(v.co) if P.weights else bone_weights(P, v.co)) for v in bm.verts}
            for _ in range(P.smooth_weights):
                W2 = {}
                for v in bm.verts:
                    acc = dict(W[v.index]); nb = [e.other_vert(v) for e in v.link_edges]
                    for u in nb:
                        for b, x in W[u.index].items(): acc[b] = acc.get(b, 0) + x
                    tot = sum(acc.values()); W2[v.index] = {b: x / tot for b, x in acc.items()}
                W = W2
        # AO per vertex (smooth normal)
        maxd = 0.07 if P.ao == 'body' else 0.05
        AO = {v.index: ao_at(trees[P.ao], v.co, v.normal, maxd) for v in bm.verts}
        vmap = {}
        start = len(idx)
        for f in bm.faces:
            proj = P.classify(f.calc_center_median()) if P.classify else P.projs[f[P.lproj]]
            cn = corner_normals(bm, f, math.cos(math.radians(80))) if P.name == 'trunk' else corner_normals(bm, f)   # (cloth and skin: no hard edges in a crease)
            # uv per corner
            if isinstance(proj, Swatch):
                tname = proj.name; cuv = [swatch_uv(proj.name)] * 3; spec = SPEC.get(proj.name, .3)
            else:
                if isinstance(proj, Stored):
                    raw = [(proj.base, l[P.luv].uv.x, l[P.luv].uv.y) for l in f.loops]
                elif isinstance(proj, Polar):
                    fc = f.calc_center_median(); raw = [proj.uv(l.vert.co, f.normal, fc) for l in f.loops]
                else:
                    raw = [proj.uv(l.vert.co, f.normal) for l in f.loops]
                tname = raw[0][0]; t = TILES[tname]
                us = [r[1] for r in raw]; vs = [min(1.0, max(0.0, r[2])) for r in raw]
                if t.wrap and max(us) - min(us) > 0.5:
                    us = [u + 1 if u < 0.5 else u for u in us]
                us = [min(1 + t.mu * 0.95, max(-t.mu * 0.95, u)) for u in us]
                cuv = [t.atlas_uv(u, v) for u, v in zip(us, vs)]
                spec = SPEC.get(t.base, .3)
            for l, n, uv in zip(f.loops, cn, cuv):
                v = l.vert
                key = (v.index, round(uv[0] * 65535), round(uv[1] * 65535), round(n.x * 60), round(n.y * 60), round(n.z * 60))
                if key not in vmap:
                    vmap[key] = len(pos) // 3
                    if P.name in BODY_PIECES: MORPH_SRC.append((len(pos) // 3, v.co.copy()))
                    c = v.co; pos += [round(-c.x * 4000), round(c.z * 4000), round(c.y * 4000)]
                    nrm += [round(-n.x * 127), round(n.z * 127), round(n.y * 127)]
                    uvs += [round(uv[0] * 65535), round(uv[1] * 65535)]
                    w = sorted(W[v.index].items(), key=lambda kv: -kv[1])[:4]
                    tot = sum(x for _, x in w); q = [int(round(x / tot * 255)) for _, x in w]
                    q[0] += 255 - sum(q)
                    bi = [BI[b] for b, _ in w]
                    while len(bi) < 4: bi.append(0); q.append(0)
                    sk += bi; sw += q
                    shade += [int(round(max(0, min(1, AO[v.index])) * 255)), int(round(spec * 255))]
                idx.append(vmap[key])
        tri_by[P.name] = (len(idx) - start) // 3
    nv = len(pos) // 3
    big = nv > 65535
    mesh = {
        'verts': nv, 'tris': len(idx) // 3,
        'pos': base64.b64encode(struct.pack('<%dh' % len(pos), *pos)).decode(),
        'nrm': base64.b64encode(struct.pack('<%db' % len(nrm), *[max(-127, min(127, x)) for x in nrm])).decode(),
        'uv': base64.b64encode(struct.pack('<%dH' % len(uvs), *uvs)).decode(),
        'skin': base64.b64encode(bytes(sk)).decode(), 'weights': base64.b64encode(bytes(sw)).decode(),
        'shade': base64.b64encode(bytes(shade)).decode(),
        'idx32': big, 'idx': base64.b64encode(struct.pack('<%d%s' % (len(idx), 'I' if big else 'H'), *idx)).decode(),
    }
    return mesh, tri_by


def export_morphs(path):
    """[riders and fans] The other bodies on the same corners (models/rider-morphs.json): a woman, slim and strong builds for either, faces. Each is the base body's nearest point, and
    where that point lies on the other body: so a corner cut into a seam, an eyeball or a beard's shell goes with the skin under it. int8 per axis, × its own scale (mm), three.js axes."""
    from rider_body import MAN, WOMAN, with_build
    idx = np.array([i for i, _ in MORPH_SRC]); first = int(idx.min()); assert (np.diff(idx) == 1).all(), 'the body\'s corners must be one run'
    tri = np.zeros((len(idx), 3), int); bary = np.zeros((len(idx), 3)); headw = np.zeros(len(idx)); crown = np.zeros(len(idx))
    for n, (_, co) in enumerate(MORPH_SRC):
        t, w = on_body(co); tri[n] = t; bary[n] = w
        headw[n] = body_weights(co).get('head', 0); crown[n] = HEAD_P.rest(co).z
    brow = float(_bj['eyeR'][2]) + 0.030
    def delta(v2, base=None, head=False):
        b0 = BODY.v if base is None else base; d = ((v2 - b0)[tri] * bary[..., None]).sum(1)
        if head: d *= (np.clip(headw, 0, 1) * np.clip((brow + 0.025 - crown) / 0.025, 0, 1))[:, None]      # (a face: the head only, and nothing under the helmet)
        return np.stack([-d[:, 0], d[:, 2], d[:, 1]], 1) * 1000
    man = BODY.v; woman = BODY.again(WOMAN, narrow=0.90); M = {'woman': delta(woman)}
    for b in ('slim', 'strong'):
        M[b] = delta(BODY.again(with_build(MAN, 'male', b))); M[b + 'W'] = delta(BODY.again(with_build(WOMAN, 'female', b), narrow=0.90), woman)
    for n in (1, 2, 3):
        M[f'face{n}'] = delta(BODY.again(MAN, face={f'male-{n}': 1}), head=True); M[f'face{n}W'] = delta(BODY.again(WOMAN, face={f'female-{n}': 1}, narrow=0.90), woman, head=True)
    M['face4'] = delta(BODY.again({**MAN, 'male-old': .7, 'male-young': .3}), head=True); M['face4W'] = delta(BODY.again({**WOMAN, 'female-old': .7, 'female-young': .3}, narrow=0.90), woman, head=True)
    M['face5'] = delta(BODY.again(MAN, face={'male-1': .6, 'male-3': .6}), head=True); M['face5W'] = delta(BODY.again(WOMAN, face={'female-1': .6, 'female-3': .6}, narrow=0.90), woman, head=True)
    out = {'format': 'bikefree-rider-morphs-1', 'verts': len(MORPH_SRC) + first, 'units': 'int8 × scale mm, three.js axes; corners first … first + count − 1 of models/rider.json', 'morphs': {}}
    for k, d in M.items():
        if os.environ.get('BF_MORPH_WHERE'): w = int(np.abs(d).max(1).argmax()); print('   most at', [round(c, 3) for c in MORPH_SRC[w][1]], [round(float(x), 1) for x in d[w]])
        used = np.nonzero(np.abs(d).max(1) > 0.05)[0]; a, b = (int(used.min()), int(used.max()) + 1) if len(used) else (0, 1); d = d[a:b]; sc = max(float(np.abs(d).max()) / 127, 1e-6)
        out['morphs'][k] = {'first': first + a, 'count': b - a, 'scale': round(sc, 5), 'd': base64.b64encode(np.round(d / sc).astype(np.int8).tobytes()).decode()}; print('morph', k, 'corners', b - a, 'most mm', round(float(np.abs(d).max()), 1))
    with open(path, 'w') as f: json.dump(out, f, separators=(',', ':'))


def export():
    pack_tiles()
    # ([riders and fans] the body's pieces last: what the app knows by its corners' numbers (js/world/rider.js ROAD_ONLY: bottles, brakes, gears) keeps them when the body changes)
    mesh, tri_by = mesh_of([p for p in PIECES if p.name not in BODY_PIECES] + [p for p in PIECES if p.name in BODY_PIECES], build_ao())
    nv = mesh['verts']
    t3 = lambda v: [round(x, 4) for x in to3(v)]
    rig = {
        'bones': [{'name': b, 'pivot': t3(PIVOT[b])} for b in BONES],
        'thigh': THIGH, 'shin': SHIN, 'upperArm': UPPER, 'forearm': FORE, 'crank': CR, 'pedalX': PEDX,
        'restCrank': REST_CRANK, 'wheelRadius': WHEEL_R, 'bb': t3(BB), 'frontHub': t3(FH), 'rearHub': t3(RH),
        'ankleFromPedal': t3(J['ANKLER'] - J['PEDALR']), 'hc': t3(HC), 'lb': t3(LB), 'nb': t3(NB),
        'joints': {k: t3(v) for k, v in J.items()},
        'kneePole': [0, 0, 1], 'elbowPole': {s: t3(ELBOW_POLE[s]) for s in SIDES},
    }
    out = {'format': 'bikefree-model-2',
           'units': 'pos int16 x 0.25 mm, three.js axes (x = -blender x, y up, z forward); uv uint16 (image space, flipY false)',
           'mesh': mesh, 'rig': rig, 'atlas': {**{k: os.path.basename(v) for k, v in ATLAS_OUT.items()}, 'size': [ATLAS, ATLAS_H]}, 'parts': tri_by}
    with open(OUT, 'w') as f:
        json.dump(out, f, separators=(',', ':'))
    for kit, path in ATLAS_OUT.items():
        paint_atlas(kit).convert('RGB').save(path, optimize=True)      # ([second round] in full colour: at 256 colours the skin and the cloth could carry no shading)
    print('wrote', OUT, 'triangles', mesh['tris'], 'verts', nv, tri_by)
    export_morphs(os.path.join(ROOT, 'models', 'rider-morphs.json'))
    # [1.3.0] the bike's variants: each its own mesh on the same bones and atlas (AO among its pieces and the bike's others)
    os.makedirs(VARIANTS_DIR, exist_ok=True)
    for name, v in VARIANTS.items():
        ao_pieces = v['pieces'] + [p for p in PIECES if p.name not in v['replaces'] and p.ao in {q.ao for q in v['pieces']}]
        m, parts = mesh_of(v['pieces'], build_ao(ao_pieces))
        out = {'format': 'bikefree-bike-variant-1', 'units': 'as models/rider.json', 'name': name, 'mesh': m, 'parts': parts,
               'replaces': sorted(v['replaces']), **({'rig': v['rig']} if v['rig'] else {})}
        with open(os.path.join(VARIANTS_DIR, name + '.json'), 'w') as f:
            json.dump(out, f, separators=(',', ':'))
        print('variant', name, 'triangles', m['tris'], parts)


export()
