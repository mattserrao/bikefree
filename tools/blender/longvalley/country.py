"""Long Valley — the countryside kit (models/longvalley/country.json): the Breton / Atlantic-Alpine buildings and heroes
set along the valley's lanes — a tower windmill and its sails, field chapels, a ruined abbey and keep, farmhouses and
barns, a lavoir, a bread oven, a calvaire, a cider press, a wine château, vineyard terraces, a fishing pontoon, the
coast's customs hut, beach cabins and fishing hut, and the desert's caravanserai, well and rock arch.
countryprops.py builds the small props (countryprops.json) with the helpers here.

    <bpy 5 python> tools/blender/longvalley/country.py   (kitlib.py: how to run a kit script)

Conventions (kitlib): Blender Z up, metres; each asset stands on z = 0, centred in X/Y, its long axis +X and its front
(door, main face: the side that should face the road) toward −Y. The windmill's sails (lv_cwindmill_sails) are their own
asset centred on the hub: on the tower the hub is at Blender (0, −3.0, 11.0); the sails turn about Blender Y.

Walls are built by wall(): a strip mesh in the wall's own (along, up) plane with real openings — rectangles, round,
pointed (two-centred) and segmental arches, circles — cut through it, then given its thickness (the openings' reveals
come with it); flat walls and round towers share it (Flat / Cyl mappers). LODs: export_kit() decimates the heavy meshes
and drops the smallest parts first, so the outline survives to lod2.
"""
import math, os, random, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import bpy, bmesh
from mathutils import Vector, Matrix, noise

# ------------------------------------------------------------------ palette
GR, GR2, GR3 = '#9a958c', '#86827a', '#aaa599'          # granite rubble, darker, dressed granite
PINK, PINK2 = '#b8857a', '#c99a8a'
LIME, SLATE, SLATE2 = '#e8e1d2', '#4b5560', '#3d454e'
OAK, OAK2, OAK3 = '#4a3b2c', '#5d4a36', '#6e5841'
OXB, IRON, MEADOW = '#7a2a22', '#2b2c2e', '#7f9a4e'
MOSS, IVY, LICH, LICH2 = '#5c6b36', '#34502a', '#a99a66', '#939c84'
SAND, SAND2, SAND3 = '#c9a173', '#b0835a', '#d8b98c'
GLASS, WATER, DARK = '#26323d', '#16222e', '#16130f'
TERRA, BRONZE, CANVAS, TAR = '#9b5a3c', '#5e4f33', '#d9cdb0', '#2e2a26'
BLUE, GREEN = '#3b6a8a', '#3f6b4a'


def C(c):
    return K.rgb(c) if isinstance(c, str) else tuple(c)


def mix(a, b, t):
    A, B = C(a), C(b)
    return tuple(A[i] + (B[i] - A[i]) * t for i in range(3))


def N3(x, y, z):
    return noise.noise(Vector((x, y, z)))


def clamp3(c):
    return tuple(max(0., min(1., v)) for v in c)


# ------------------------------------------------------------------ colour passes
def stone(o, base=GR, amt=.4, var=.12, seed=0, lichen=0., moss=0., mz=.8, north=.3, cell=None, sand=None, mossc=MOSS):
    """Stone: blotchy per-vertex tone, lichen patches (ochre / grey-green), moss on the tops, the north (+Y) side and the
    foot, then the cavity term. cell: the trim-sheet cell."""
    b = C(base); s = seed * 3.71
    lc1, lc2, mc = C(LICH), C(LICH2), C(mossc)
    def fn(co, n):
        v = N3(co.x * .55 + s, co.y * .55, co.z * .55) * var + N3(co.x * 2.7, co.y * 2.7 + s, co.z * 2.7) * var * .5
        c = [b[i] * (1 + v) for i in range(3)]
        if lichen:
            l = max(0., N3(co.x * .45, co.y * .45 + s + 9, co.z * .45) + .1) * lichen * 1.8
            lc = lc1 if N3(co.x * 1.1 + s, co.y * 1.1, co.z * 1.1 + 4) > 0 else lc2
            t = min(.45, l * .75); c = [c[i] + (lc[i] - c[i]) * t for i in range(3)]
        if moss:
            up = max(0., n.z) * .8 + max(0., n.y) * north + max(0., (mz - co.z) / mz) * .7
            m = max(0., up + N3(co.x * .8, co.y * .8, co.z * .8 + s) * .9 - .45) * moss
            t = min(.85, m); c = [c[i] + (mc[i] - c[i]) * t for i in range(3)]
        if sand is not None and co.z < sand + 1.0:
            t = max(0., min(1., (sand + 1.0 - co.z) / 1.4)) * .45; sc = C('#dcc196')
            c = [c[i] + (sc[i] - c[i]) * t for i in range(3)]
        return clamp3(c)
    K.tint_by(o, fn)
    K.dirt(o, amt)
    if cell: K.trim(o, cell)
    return o


def strata(o, tones=(SAND, SAND2, SAND3), band=1.3, var=.07, seed=0, amt=.4, sandline=.0, varnish=.0):
    """Sandstone: banded layers (warped by noise), blotches, dark desert varnish on the steep faces, pale sand at the foot."""
    T = [C(t) for t in tones]; s = seed * 2.3
    def fn(co, n):
        w = co.z / band + N3(co.x * .08 + s, co.y * .08, s) * 1.6 + .25 * math.sin(co.x * .3 + s)
        k = int(math.floor(w)) % len(T); f = w - math.floor(w)
        a, b = T[k], T[(k + 1) % len(T)]
        t = max(0., (f - .8) / .2)
        c = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        v = N3(co.x * .5 + s, co.y * .5, co.z * .5) * var + N3(co.x * 2.2, co.y * 2.2, co.z * 2.2 + s) * var * .5
        c = [c[i] * (1 + v) for i in range(3)]
        if varnish:
            st = varnish * max(0., 1 - abs(n.z) * 1.6) * max(0., N3(co.x * 1.7 + s, co.y * 1.7, co.z * .12) + .1)
            c = [c[i] * (1 - st) for i in range(3)]
        if co.z < sandline + 1.2:
            t = max(0., min(1., (sandline + 1.2 - co.z) / 1.6)) * .5; sc = C('#dcc196')
            c = [c[i] + (sc[i] - c[i]) * t for i in range(3)]
        return clamp3(c)
    K.tint_by(o, fn)
    K.dirt(o, amt)
    K.trim(o, 'sandstone')
    return o


def wash(o, base=LIME, amt=.25, seed=0, stain=.35):
    """Lime-wash: near-flat cream, a faint blotch, green-grey damp staining rising from the foot."""
    b = C(base); g = C('#8d8f78'); s = seed * 1.9
    def fn(co, n):
        v = N3(co.x * .4 + s, co.y * .4, co.z * .4) * .04
        c = [b[i] * (1 + v) for i in range(3)]
        d = max(0., (.9 - co.z) / .9 + N3(co.x * 1.3, co.y * 1.3 + s, 0) * .3) * stain
        t = min(.6, max(0., d)); c = [c[i] + (g[i] - c[i]) * t for i in range(3)]
        return clamp3(c)
    K.tint_by(o, fn)
    K.dirt(o, amt)
    K.trim(o, 'limewash')
    return o


def tint_faces(o, fn):
    """Per-face colour (corner domain: sharp edges between faces) from fn(face centre, face normal) → rgb."""
    me = o.data
    attr = me.color_attributes.get('Col')
    if attr is not None: me.color_attributes.remove(attr)
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        c = fn(p.center, p.normal)
        for li in p.loop_indices: attr.data[li].color = (c[0], c[1], c[2], 1)
    return o


def smooth(o):
    o['flat'] = False
    return o


def outward(o):
    """Faces wound outward (the kit is drawn one-sided): for closed convex-ish solids."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def xform(objs, M):
    for o in objs:
        o.data.transform(M); o.data.update()
    return objs


def rotz(a, t=(0, 0, 0)):
    return Matrix.Translation(Vector(t)) @ Matrix.Rotation(a, 4, 'Z')


# ------------------------------------------------------------------ primitives
def obox(c, ax, s, tint, name='ob'):
    """A box of size s whose local x, y, z run along the axes ax (three unit vectors), centred at c."""
    o = K.box((0, 0, 0), s, tint, name)
    M = Matrix((tuple(ax[0]), tuple(ax[1]), tuple(ax[2]))).transposed()
    for v in o.data.vertices: v.co = M @ v.co + Vector(c)
    return o


def gbox(c, s, tint, res=.6, name='gbox', jit=0., seed=0):
    res = res if isinstance(res, (tuple, list)) else (res, res, res)
    """A box with its faces gridded about every res metres (so tints and roughening have vertices to work with);
    jit: a noise jitter of every vertex (rubble)."""
    n = [max(1, round(s[i] / res[i])) for i in range(3)]
    idx, vl, F = {}, [], []
    def V(p):
        k = tuple(round(x, 5) for x in p)
        if k not in idx: idx[k] = len(vl); vl.append(p)
        return idx[k]
    for ax, (b_, c_) in enumerate(((1, 2), (2, 0), (0, 1))):
        for sg in (-1, 1):
            for i in range(n[b_]):
                for j in range(n[c_]):
                    def P(ii, jj):
                        p = [0., 0., 0.]; p[ax] = sg * .5; p[b_] = -.5 + ii / n[b_]; p[c_] = -.5 + jj / n[c_]
                        return V(tuple(c[k] + p[k] * s[k] for k in range(3)))
                    q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                    F.append(q if sg > 0 else q[::-1])
    if jit:
        sd = seed * 1.37
        vl = [(x + jit * N3(x * 1.3 + sd, y * 1.3, z * 1.3), y + jit * N3(x * 1.3, y * 1.3 + sd + 5, z * 1.3), z + jit * N3(x * 1.3, y * 1.3, z * 1.3 + sd + 9)) for x, y, z in vl]
    return K.from_pydata(vl, F, tint, name)


def tube(a, b, r0, r1, tint, seg=8, name='tube', caps=True):
    a, b = Vector(a), Vector(b); d = b - a
    o = K.cylinder((0, 0, 0), r0, d.length, tint, seg=seg, r_top=r1, name=name, caps=caps)
    o.data.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4())
    return o


def lathe(base, profile, tint, seg=24, phase=0., name='lathe', cap=True):
    """K.lathe with a phase (an octagonal spire's faces square to the axes) and an optional top cap."""
    bm = bmesh.new(); rings = []
    for r, h in profile:
        rings.append([bm.verts.new((base[0] + r * math.cos(2 * math.pi * k / seg + phase), base[1] + r * math.sin(2 * math.pi * k / seg + phase), base[2] + h)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            q = (a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])
            if len(set(v.index for v in q)) < 4 and False: continue
            try: bm.faces.new(q)
            except ValueError: pass
    if cap and profile[-1][0] > 1e-3: bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    return K._obj(bm, name, tint)


def blob(c, r, tint, scale=(1, 1, 1), sub=3, rough=.15, nscale=1.2, seed=0, flatten=None, name='blob'):
    """A rounded lump (rock, boulder, bush, heap): an icosphere scaled and roughened by fractal noise; flatten: clamp
    below that z (its buried foot)."""
    o = K.sphere((0, 0, 0), 1, tint, sub=sub, name=name)
    sd = seed * 7.13
    for v in o.data.vertices:
        p = v.co.copy(); n = p.normalized()
        d = noise.fractal(Vector((p.x * nscale + sd, p.y * nscale, p.z * nscale - sd)), .6, 2.0, 4) * rough
        p = n * (1 + d)
        v.co = Vector((c[0] + p.x * r * scale[0], c[1] + p.y * r * scale[1], c[2] + p.z * r * scale[2]))
        if flatten is not None and v.co.z < flatten: v.co.z = flatten
    o.data.update()
    return smooth(o)


def solid(verts, faces, tint, name='solid'):
    return outward(K.from_pydata(verts, faces, tint, name))


def prism(pts, z0, z1, tint, name='prism'):
    """A vertical prism over a convex polygon pts (x, y)."""
    n = len(pts)
    V = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return solid(V, F, tint, name)


def hexa(P, tint, name='hexa'):
    """A solid from 8 corners: bottom 4 then top 4 (each in order round)."""
    F = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return solid([tuple(p) for p in P], F, tint, name)


def torus(c, R, r, tint, seg=16, sides=6, name='torus'):
    V, F = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(sides):
            b = 2 * math.pi * j / sides
            rr = R + r * math.cos(b)
            V.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + r * math.sin(b)))
    for i in range(seg):
        for j in range(sides):
            a0, a1 = i * sides, ((i + 1) % seg) * sides
            F.append((a0 + j, a1 + j, a1 + (j + 1) % sides, a0 + (j + 1) % sides))
    return outward(K.from_pydata(V, F, tint, name))


# ------------------------------------------------------------------ walls with openings
class Flat:
    """A straight wall: from O, along the angle ang; its outside to the right of the direction (a rectangle walked
    anticlockwise has its outside on the right). P(u, z, d): d metres in from the outer face."""
    def __init__(s, O, ang):
        s.O = Vector((O[0], O[1], 0)); s.D = Vector((math.cos(ang), math.sin(ang), 0)); s.N = Vector((math.sin(ang), -math.cos(ang), 0))
    def P(s, u, z, d=0.):
        return s.O + s.D * u + Vector((0, 0, z)) - s.N * d
    def axes(s, u):
        return s.D, s.N


class Cyl:
    """A round wall: radius R(z) (a number or a function), u measured round on the radius r0 from the angle th0."""
    def __init__(s, R, th0, r0, cx=0., cy=0.):
        s.R = R if callable(R) else (lambda z, _r=R: _r); s.th0, s.r0, s.cx, s.cy = th0, r0, cx, cy
    def th(s, u):
        return s.th0 + u / s.r0
    def u(s, th):
        return ((th - s.th0) % (2 * math.pi)) * s.r0
    def P(s, u, z, d=0.):
        t = s.th(u); r = s.R(z) - d
        return Vector((s.cx + r * math.cos(t), s.cy + r * math.sin(t), z))
    def axes(s, u):
        t = s.th(u)
        return Vector((-math.sin(t), math.cos(t), 0)), Vector((math.cos(t), math.sin(t), 0))


def h_rect(uc, w, z0, z1):
    return dict(a=uc - w / 2, b=uc + w / 2, xs=[uc - w / 2, uc + w / 2], iv=lambda x: (z0, z1), z0=z0, uc=uc, w=w, top=z1, arc=None)


def h_arch(uc, w, z0, zs, pointed=0., n=10, seg_rise=None):
    """An arched opening: round (pointed 0), two-centred (pointed > 0: the arcs' radius w/2 · (1 + pointed)) or
    segmental (seg_rise: the arch's rise over its springing)."""
    hw = w / 2
    if seg_rise:
        R = (hw * hw + seg_rise * seg_rise) / (2 * seg_rise); zc = zs - (R - seg_rise)
        top = lambda x: zc + math.sqrt(max(0., R * R - min(abs(x - uc), hw) ** 2))
        arc = (0., zc, R, math.asin(max(-1, min(1, (zs - zc) / R))), math.pi / 2)
        apex = zs + seg_rise
    else:
        R = hw * (1 + pointed); off = R - hw
        top = lambda x: zs + math.sqrt(max(0., R * R - (min(abs(x - uc), hw) + off) ** 2))
        arc = (off, zs, R, 0., math.acos(off / R) if pointed else math.pi / 2)
        apex = zs + math.sqrt(R * R - off * off)
    xs = [uc - hw + w * i / n for i in range(n + 1)]
    return dict(a=uc - hw, b=uc + hw, xs=xs, iv=lambda x: (z0, top(x)), z0=z0, uc=uc, w=w, zs=zs, top=apex, arc=arc)


def h_circle(uc, zc, r, n=14):
    xs = [uc - r * math.cos(math.pi * i / n) for i in range(n + 1)]
    def iv(x):
        h = math.sqrt(max(0., r * r - (x - uc) ** 2)); return (zc - h, zc + h)
    return dict(a=uc - r, b=uc + r, xs=xs, iv=iv, z0=zc - r, uc=uc, w=2 * r, top=zc + r, arc=None, circle=(zc, r))


def wall(M, u0, L, zb, zt, t, holes=(), dx=.7, dz=.9, rough=0., seed=0, tint=GR, name='wall', back=True, d0=0., xbreaks=(), rough_back=None, sides=True):
    """A wall of thickness t on the mapper M from u0, L long; bottom zb, top zt (numbers or functions: zb(u),
    zt(u, u_mid of the strip) — a function of the strip's middle makes stepped, broken tops); holes cut through it."""
    ZB = zb if callable(zb) else (lambda x, _z=zb: _z)
    ZT = zt if callable(zt) else (lambda x, xm, _z=zt: _z)
    n = max(1, math.ceil(L / dx))
    reg = [u0 + L * i / n for i in range(n + 1)]
    special = [x for h in holes for x in h['xs']] + list(xbreaks)
    special = [min(max(x, u0), u0 + L) for x in special]
    reg = [x for i, x in enumerate(reg) if i in (0, n) or all(abs(x - s_) > .15 for s_ in special)]
    allx = []
    for x in sorted(reg + special):
        if not allx or x - allx[-1] > 1e-4: allx.append(x)
    idx, UV, F = {}, [], []
    def V(u, z):
        k = (round(u, 4), round(z, 4))
        if k not in idx: idx[k] = len(UV); UV.append((u, z))
        return idx[k]
    for xa, xb in zip(allx, allx[1:]):
        xm = (xa + xb) / 2
        act = sorted([h for h in holes if h['a'] < xm < h['b']], key=lambda h: h['iv'](xm)[0])
        cur = (ZB(xa), ZB(xb)); pieces = []
        for h in act:
            la, ha = h['iv'](xa); lb, hb = h['iv'](xb)
            pieces.append((cur, (la, lb))); cur = (ha, hb)
        pieces.append((cur, (ZT(xa, xm), ZT(xb, xm))))
        for p, q in pieces:
            if q[0] - p[0] < 1e-3 and q[1] - p[1] < 1e-3: continue
            q = (max(q[0], p[0]), max(q[1], p[1]))
            lv = [p]; zlo, zhi = max(p), min(q)
            z = (math.floor(zlo / dz) + 1) * dz
            while z < zhi - .06:
                if z > zlo + .06: lv.append((z, z))
                z += dz
            lv.append(q)
            for a, b in zip(lv, lv[1:]):
                ids = []
                for i in (V(xa, a[0]), V(xb, a[1]), V(xb, b[1]), V(xa, b[0])):
                    if i not in ids: ids.append(i)
                if len(ids) >= 3: F.append(tuple(ids))
    nv = len(UV); sd = seed * 1.31
    rb = rough if rough_back is None else rough_back
    def rd(u, z, side, amt):
        return amt * N3(u * .9 + sd, z * .9, side * 5.1 + sd) if amt else 0.
    P = [tuple(M.P(u, z, d0 + rd(u, z, 0, rough))) for u, z in UV] + [tuple(M.P(u, z, d0 + t + rd(u, z, 1, rb))) for u, z in UV]
    faces = list(F)
    if back: faces += [tuple(nv + i for i in reversed(f)) for f in F]
    cnt = Counter()
    for f in F:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]; cnt[(min(a, b), max(a, b))] += 1
    for f in F:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            if sides and cnt[(min(a, b), max(a, b))] == 1: faces.append((a, nv + a, nv + b, b))
    o = K.from_pydata(P, faces, tint, name)
    o['wall'] = True
    if L >= 2.0 and back is not None: o['keep'] = True
    return o


def fill(M, h, d, th, tint, name='fill'):
    """A panel filling the hole h (a door leaf, an arched pane), d in from the wall's face, th thick."""
    return wall(M, h['a'], h['b'] - h['a'], lambda x: h['iv'](x)[0], lambda x, xm: h['iv'](x)[1], th, dx=99, dz=99, d0=d, xbreaks=h['xs'], tint=tint, name=name, back=False, sides=False)


def pbox(M, u, z, d, su, sz, sd, tint, name='pb'):
    """A box on the wall: centred at (u, z) and d in from the face, su along, sz up, sd deep."""
    D, Nn = M.axes(u)
    return obox(M.P(u, z, d), (D, -Nn, Vector((0, 0, 1))), (su, sd, sz), tint, name)


def ring(M, h, width=.32, out=.06, depth=.25, tints=(GR3, GR), n=None, key=True, name='vous'):
    """The voussoirs round an arched hole (or a circle's), standing out from the face by out, depth into the wall."""
    objs = []
    def piece(pts, col):
        V = [tuple(M.P(u, z, -out)) for u, z in pts] + [tuple(M.P(u, z, depth)) for u, z in pts]
        F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        objs.append(outward(K.from_pydata(V, F, col, name)))
    if h.get('circle'):
        zc, r = h['circle']; nn = n or 16
        for k in range(nn):
            a0, a1 = 2 * math.pi * k / nn, 2 * math.pi * (k + 1) / nn
            pts = [(h['uc'] + r * math.cos(a0), zc + r * math.sin(a0)), (h['uc'] + r * math.cos(a1), zc + r * math.sin(a1)),
                   (h['uc'] + (r + width) * math.cos(a1), zc + (r + width) * math.sin(a1)), (h['uc'] + (r + width) * math.cos(a0), zc + (r + width) * math.sin(a0))]
            piece(pts, tints[k % len(tints)])
        return objs
    off, zc, R, p0, p1 = h['arc']; uc = h['uc']
    nn = n or max(2, int(round(R * (p1 - p0) / .5)))
    for side in (-1, 1):
        cxl = uc - side * off   # (the left arc's centre is right of the middle: uc + off)
        for k in range(nn):
            a0 = p0 + (p1 - p0) * k / nn; a1 = p0 + (p1 - p0) * (k + 1) / nn
            w = width * (1.25 if key and k == nn - 1 else 1)
            P_ = lambda a, r: (cxl + side * r * math.cos(a), zc + r * math.sin(a))
            pts = [P_(a0, R), P_(a1, R), P_(a1, R + w), P_(a0, R + w)]
            piece(pts, tints[(k + (side > 0)) % len(tints)])
    return objs


def jambs(M, uc, w, z0, z1, tint=GR3, out=.04, depth=.22, big=.42, small=.28, hgt=.42, name='jamb'):
    """Dressed blocks up both sides of an opening, alternately long and short."""
    objs = []
    n = max(1, int(round((z1 - z0) / hgt)))
    for s in (-1, 1):
        for k in range(n):
            bw = big if (k + (s > 0)) % 2 else small
            zz = z0 + (k + .5) * (z1 - z0) / n
            objs.append(pbox(M, uc + s * (w / 2 + bw / 2), zz, (depth - out) / 2, bw, (z1 - z0) / n - .02, depth + out, tint, name))
    return objs


def window(M, h, t, frame=GR3, glass=GLASS, bars=LIME, shutters=None, sill=True, lintel=True, jamb=True, inset=.45):
    """Dress a rectangular or arched hole as a window: the pane set back in the reveal, glazing bars, a sill, a lintel
    (rect) or voussoirs (arched), jamb blocks, open shutters."""
    objs = []
    w, z0, z1 = h['w'], h['z0'], h['top']
    d = t * inset
    if h['arc'] is None:
        objs.append(pbox(M, h['uc'], (z0 + z1) / 2, d, w + .02, z1 - z0 + .02, .05, glass, 'glass'))
        if lintel: objs.append(pbox(M, h['uc'], z1 + .17, .07, w + .55, .34, .26, frame, 'lintel'))
    else:
        objs.append(fill(M, h, d, .05, glass, 'glass'))
        if lintel: objs += ring(M, h, tints=(frame, GR))
    if bars and w > .45:
        objs.append(pbox(M, h['uc'], (z0 + min(z1, h.get('zs', z1))) / 2, d - .03, .06, min(z1, h.get('zs', z1)) - z0, .04, bars, 'bar'))
        objs.append(pbox(M, h['uc'], z0 + (min(z1, h.get('zs', z1)) - z0) * .62, d - .03, w, .06, .04, bars, 'bar'))
    if sill: objs.append(pbox(M, h['uc'], z0 - .07, .02, w + .3, .14, .36, frame, 'sill'))
    if jamb: objs += jambs(M, h['uc'], w, z0, min(z1, h.get('zs', z1)), frame)
    if shutters:
        for s in (-1, 1):
            objs.append(pbox(M, h['uc'] + s * (w / 2 + (.3 if jamb else .05) + w / 4), (z0 + z1) / 2, -.04, w / 2 - .02, z1 - z0, .05, shutters, 'shutter'))
    return objs


def door(M, h, t, leaf=OAK2, frame=GR3, step=True, lintel=True, jamb=True, inset=.4, planks=True, transom=False):
    """Dress a hole as a door: a plank leaf set back, iron straps, a threshold step, the lintel or voussoirs, jambs."""
    objs = []
    w, z0 = h['w'], h['z0']
    d = t * inset
    lf = fill(M, h, d, .08, leaf, 'leaf')
    if planks:
        b = C(leaf); uc = h['uc']
        def pf(co, n):
            D, Nn = M.axes(uc)
            k = int(math.floor(((co - M.P(uc, 0, 0)).dot(D) + w) / .16))
            f = 1 + ((k * 7919) % 11 - 5) * .018
            return clamp3([c * f for c in b])
        tint_faces(lf, pf)
    objs.append(lf)
    zt = min(h['top'], h.get('zs', h['top']))
    for zz in (z0 + .35, zt - .4):
        objs.append(pbox(M, h['uc'], zz, d - .03, w * .8, .07, .03, IRON, 'strap'))
    if transom:
        objs.append(pbox(M, h['uc'], zt - .22, d - .05, w, .36, .05, GLASS, 'transom'))
    if step: objs.append(pbox(M, h['uc'], z0 + .08 - .16, -.12, w + .4, .16 + .16, .5, frame, 'step'))
    if h['arc'] is None:
        if lintel: objs.append(pbox(M, h['uc'], h['top'] + .19, .07, w + .6, .38, .26, frame, 'lintel'))
    elif lintel:
        objs += ring(M, h, tints=(frame, GR))
    if jamb: objs += jambs(M, h['uc'], w, z0, zt, frame)
    return objs


def buttress(M, u, w, out, h, slope=.7, tint=GR3, z0=0., name='butt'):
    """A buttress: a block out from the wall with a weathered (sloped) top."""
    P = [M.P(u - w / 2, z0, -out), M.P(u + w / 2, z0, -out), M.P(u + w / 2, z0, .25), M.P(u - w / 2, z0, .25),
         M.P(u - w / 2, h - slope, -out), M.P(u + w / 2, h - slope, -out), M.P(u + w / 2, h, .25), M.P(u - w / 2, h, .25)]
    return hexa(P, tint, name)


def quoins(x0, x1, y0, y1, z0, z1, tint=GR3, h=.42, big=.6, small=.36, proud=.04, dep=None, corners=None, name='quoin'):
    """Long-and-short corner stones on a rectangle's corners (x0..x1, y0..y1)."""
    objs = []
    for (cx, sx) in ((x0, -1), (x1, 1)):
        for (cy, sy) in ((y0, -1), (y1, 1)):
            if corners and (sx, sy) not in corners: continue
            n = int((z1 - z0) / h)
            for k in range(n):
                z = z0 + (k + .5) * (z1 - z0) / n; lx, ly = (big, small) if k % 2 else (small, big)
                objs.append(K.box((cx - sx * lx / 2 + sx * proud, cy - sy * ly / 2 + sy * proud, z), (lx, ly, (z1 - z0) / n - .025), tint, name))
    return objs


def rect_walls(L, W, t, zt_long, zt_end, holes=None, cx=0., cy=0., per=None, **kw):
    """The four walls of an L × W rectangle (outer faces at ±L/2, ±W/2): the long ones (S = −Y front, N = +Y) between
    the end walls (W = −X, E = +X), which run the full width (their tops make the gables). holes: {side: [hole specs in
    world coordinates along the side: ('rect', c, w, z0, z1) | ('arch', c, w, z0, zs[, pointed]) | ('circle', c, zc, r)]}.
    zt_long / zt_end: a number, a top function, or {side: …}; per: {side: {wall() keywords}}. Returns {side: (wall,
    mapper, holes)}."""
    holes = holes or {}; per = per or {}
    out = {}
    specs = {
        'S': (Flat((cx - L / 2 + t, cy - W / 2), 0), L - 2 * t, lambda c: c - (cx - L / 2 + t), zt_long),
        'N': (Flat((cx + L / 2 - t, cy + W / 2), math.pi), L - 2 * t, lambda c: (cx + L / 2 - t) - c, zt_long),
        'E': (Flat((cx + L / 2, cy - W / 2), math.pi / 2), W, lambda c: c - (cy - W / 2), zt_end),
        'W': (Flat((cx - L / 2, cy + W / 2), -math.pi / 2), W, lambda c: (cy + W / 2) - c, zt_end),
    }
    for side, (M, length, conv, zt) in specs.items():
        hs = []
        for spec in holes.get(side, []):
            kind, c = spec[0], conv(spec[1])
            hs.append(h_rect(c, *spec[2:]) if kind == 'rect' else h_arch(c, *spec[2:]) if kind == 'arch' else h_circle(c, *spec[2:]))
        kws = dict(kw); kws.update(per.get(side, {}))
        zb = kws.pop('zb', 0.)
        o = wall(M, 0., length, zb, zt[side] if isinstance(zt, dict) else zt, t, hs, name='wall' + side, **kws)
        out[side] = (o, M, hs)
    return out


def gable_top(W, ze, rise, lift=0.):
    """An end wall's top along its u (0..W): the gable."""
    return lambda x, xm: ze + rise * max(0., 1 - abs(x - W / 2) / (W / 2)) + lift


# ------------------------------------------------------------------ roofs
def gable_roof(L, W, ze, rise, ox=.3, oy=.35, th=.13, courses=7, tint=SLATE, seed=0, cuts=(), ridge=SLATE2, cx=0., cy=0., moss=0., lip=.035):
    """A pitched roof, its ridge along X: each slope laid in courses (slabs stepping out a little at their lower edges —
    the slate's shadow lines), the ridge capped. cuts: [(side, x0, x1, f_max)] — the lower courses (fraction of the slope
    below f_max) left open between x0 and x1 (a dormer's place)."""
    objs = []; rnd = random.Random(seed)
    hw = W / 2; slope = rise / hw
    X0, X1 = cx - L / 2 - ox, cx + L / 2 + ox
    for s in (-1, 1):
        ye, zl = cy + s * (hw + oy), ze - oy * slope
        n = Vector((0, s * rise, hw)).normalized()
        for k in range(courses):
            f0 = k / courses; f1 = min(1., (k + 1) / courses + .035)
            A = Vector((0, ye + (cy - ye) * f0, zl + (ze + rise - zl) * f0)) + n * (lip if k else 0)
            B = Vector((0, ye + (cy - ye) * f1, zl + (ze + rise - zl) * f1))
            spans = [(X0, X1)]
            for (cs, a, b, fm) in cuts:
                if cs != s or f0 >= fm: continue
                spans = [p for (u, v) in spans for p in ((u, min(v, a)), (max(u, b), v)) if p[1] - p[0] > .05]
            col = tuple(c * (1 + rnd.uniform(-.07, .07)) for c in C(tint))
            for (u, v) in spans:
                P = [(u, A.y, A.z), (v, A.y, A.z), (v, B.y, B.z), (u, B.y, B.z)]
                Q = [tuple(Vector(p) - n * th) for p in P]
                o = hexa(Q + P, col, 'slates')
                if moss:
                    stone(o, col, amt=0, var=.05, seed=seed + k, moss=moss, mz=.01, north=0)
                K.trim(o, 'slate'); o['keep'] = True
                objs.append(o)
    if ridge:
        o = tube((X0 - .05, cy, ze + rise + th * .35), (X1 + .05, cy, ze + rise + th * .35), .15, .15, ridge, seg=6, name='ridge')
        objs.append(o)
    return objs


def coping(x, W, ze, rise, t, lift=.25, tint=GR3, kneel=True, cy=0.):
    """The granite copings up a parapet gable's two slopes (at x), the kneelers at their feet."""
    objs = []
    for s in (-1, 1):
        a = (x, cy + s * (W / 2 + .05), ze + lift + .08); b = (x, cy, ze + rise + lift + .08 + .05)
        objs.append(K.beam(a, b, t + .12, .2, tint, 'coping'))
        if kneel: objs.append(K.box((x, cy + s * (W / 2 - .1), ze + lift - .05), (t + .14, .55, .45), tint, 'kneeler'))
    return objs


def hip_roof(L, W, ze, rise, over=.45, bands=7, tint=SLATE, seed=0, lip=.04, drop=.07):
    """A hipped roof in courses (bands round the four slopes, each stepping out at its foot), a soffit under the eaves."""
    objs = []; rnd = random.Random(seed)
    rl = max(0., (L - W) / 2)
    def rect(f):
        hx = (L / 2 + over) + (rl - (L / 2 + over)) * f; hy = (W / 2 + over) * (1 - f)
        z = ze - over * rise / (W / 2) + (rise + over * rise / (W / 2)) * f
        return hx, hy, z
    for k in range(bands):
        f0, f1 = k / bands, (k + 1) / bands
        hx0, hy0, z0 = rect(f0); hx1, hy1, z1 = rect(f1)
        e = lip if k else 0
        idx, V = {}, []
        def I(p):
            q = tuple(round(c, 5) for c in p)
            if q not in idx: idx[q] = len(V); V.append(p)
            return idx[q]
        lo = [I((-hx0 - e, -hy0 - e, z0 - .02)), I((hx0 + e, -hy0 - e, z0 - .02)), I((hx0 + e, hy0 + e, z0 - .02)), I((-hx0 - e, hy0 + e, z0 - .02))]
        hi = [I((-hx1, -hy1, z1)), I((hx1, -hy1, z1)), I((hx1, hy1, z1)), I((-hx1, hy1, z1))]
        bot = [I((-hx0 - e, -hy0 - e, z0 - .02 - drop)), I((hx0 + e, -hy0 - e, z0 - .02 - drop)), I((hx0 + e, hy0 + e, z0 - .02 - drop)), I((-hx0 - e, hy0 + e, z0 - .02 - drop))]
        F = []
        def add(f):
            g = []
            for i in f:
                if i not in g: g.append(i)
            if len(g) >= 3: F.append(tuple(g))
        for i in range(4):
            j = (i + 1) % 4
            add((lo[i], lo[j], hi[j], hi[i])); add((bot[i], bot[j], lo[j], lo[i]))
        if k == 0: add((bot[3], bot[2], bot[1], bot[0]))
        col = tuple(c * (1 + rnd.uniform(-.06, .06)) for c in C(tint))
        o = K.from_pydata(V, F, col, 'band'); K.trim(o, 'slate'); o['keep'] = True
        objs.append(o)
    return objs


def cone_roof(c, r, z0, h, tint=SLATE, seg=20, courses=7, over=.25, finial=IRON, bell=.0, phase=0., name='cone'):
    """A conical (seg 20+) or pyramidal (seg 4, 8) roof in stepped courses, a soffit under its eaves, a finial."""
    prof = [(r - .3, z0), (r + over, z0 - .02)]
    for k in range(courses):
        f0, f1 = k / courses, (k + 1) / courses
        rr0 = (r + over) * (1 - f0) ** (1 + bell); rr1 = (r + over) * (1 - f1) ** (1 + bell)
        if k: prof.append((rr0 + .05, z0 + h * f0 - .06))
        prof.append((rr1 if k < courses - 1 else 0., z0 + h * f1))
    o = lathe((c[0], c[1], 0), prof, tint, seg=seg, phase=phase, name=name, cap=False)
    K.trim(o, 'slate'); o['keep'] = True
    objs = [o]
    if finial:
        objs.append(tube((c[0], c[1], z0 + h - .2), (c[0], c[1], z0 + h + 1.0), .05, .02, finial, seg=6, name='finial'))
        objs.append(K.sphere((c[0], c[1], z0 + h + .25), .1, finial, sub=1, name='finball'))
    return objs


def chimney(x, y, z0, z1, sx, sy, tint=GR, pots=2, seed=0):
    objs = []
    o = gbox((x, y, (z0 + z1) / 2), (sx, sy, z1 - z0), tint, res=.45, jit=.02, seed=seed); stone(o, tint, .35, seed=seed, lichen=.3)
    objs.append(o)
    objs.append(K.box((x, y, z1 + .08), (sx + .16, sy + .16, .16), GR3, 'ccap'))
    for k in range(pots):
        px = x + (k - (pots - 1) / 2) * min(.42, sx * .4) if sx >= sy else x
        py = y if sx >= sy else y + (k - (pots - 1) / 2) * min(.42, sy * .4)
        objs.append(K.cylinder((px, py, z1 + .16), .11, .42, TERRA, seg=8, r_top=.09, name='pot'))
    return objs


def dormer(xc, W, ze, slope, w=1.6, hfront=1.6, ped=.75, t=.35, tint=GR3, roof=SLATE, win_h=1.1, shutters=None, seed=0, setback=0.):
    """A dormer on the −Y slope at x = xc: a granite front (rising from the façade when setback is 0: a 'lucarne
    passante'), a pediment, a window, slate-hung cheeks and a little gabled roof running back into the main roof."""
    objs = []
    yf = -W / 2 + setback
    zf = ze + setback * slope                      # the front's foot (on the slope, or the wall head)
    M = Flat((xc - w / 2, yf), 0)
    ztop = zf + hfront
    hz = h_rect(w / 2, w - .7, zf + .1 if setback == 0 else zf + .2, zf + .1 + win_h)
    o = wall(M, 0, w, zf - (.3 if setback else 0), lambda x, xm: ztop + ped * max(0., 1 - abs(x - w / 2) / (w / 2)), t, [hz], dx=.4, dz=.5, tint=tint, name='dfront', xbreaks=(w / 2,))
    stone(o, tint, .3, seed=seed, var=.06); objs.append(o)
    objs += window(M, hz, t, frame=tint, shutters=shutters, jamb=False, lintel=False, sill=setback > 0)
    # the roof: ridge along Y from the front back into the main roof
    yb = -W / 2 + (ztop + ped - ze) / slope + .4      # (where the ridge meets the main roof, and a little in)
    rr = ped + .25
    for s in (-1, 1):
        a = Vector((xc + s * (w / 2 + .18), yf - .2, ztop - .12)); b = Vector((xc, yf - .2, ztop + ped + .12))
        a2 = Vector((a.x, yb, a.z)); b2 = Vector((b.x, yb, b.z))
        nn = Vector((s * ped, 0, w / 2)).normalized()
        P = [a, a2, b2, b]
        objs.append(hexa([tuple(p - nn * .1) for p in P] + [tuple(p) for p in P], roof, 'droof'))
        # the cheek under it
        y1 = -W / 2 + (ztop - ze) / slope
        V = [(xc + s * w / 2, yf, zf - .02), (xc + s * w / 2, yf, ztop), (xc + s * w / 2, y1, ztop), (xc + s * (w / 2 - .12), yf, zf - .02), (xc + s * (w / 2 - .12), yf, ztop), (xc + s * (w / 2 - .12), y1, ztop)]
        objs.append(solid(V, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], SLATE2, 'cheek'))
    objs.append(tube((xc, yf - .25, ztop + ped + .1), (xc, yb, ztop + ped + .1), .09, .09, SLATE2, seg=6, name='dridge'))
    return objs


# ------------------------------------------------------------------ export with planned LODs
def ntri(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def osize(o):
    vs = [v.co for v in o.data.vertices]
    if not vs: return 0.
    return max(max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3))


def lod_plan(objs, frac, lod):
    """Which parts a LOD keeps and how far each is decimated: the tiniest parts go first, the meshes with real resolution
    are decimated (never below a fifth), then more small parts go until the LOD is about frac of the full count."""
    info = [(o, ntri(o), osize(o)) for o in objs]
    T0 = sum(t for o, t, _ in info if not o.get('lodonly')); target = T0 * frac
    ext = max(s for _, _, s in info)
    ratio = {o.name: 1. for o in objs}; keep = {o.name: True for o in objs}
    def total(): return sum(t * ratio[o.name] for o, t, s in info if keep[o.name])
    tiny = ext * (.01 if lod == 1 else .025)
    for o, t, s in info:
        if s < tiny: keep[o.name] = False
    dec = [(o, t, s) for o, t, s in info if t >= 150 and not o.get('nodec')]
    for f in (.75, .55, .4, .3):
        if total() <= target: break
        for o, t, s in dec: ratio[o.name] = f
    if total() > target:
        for o, t, s in sorted(info, key=lambda x: x[2]):
            if total() <= target: break
            if s < ext * .3 and keep[o.name] and not o.get('keep'): keep[o.name] = False
    for f in (.22, .15, .1, .07):
        if total() <= target: break
        for o, t, s in dec: ratio[o.name] = min(ratio[o.name], max(f, (.3 if lod == 1 else .2) if o.get('wall') else .15))
    if total() > target * 1.4:
        for o, t, s in sorted(info, key=lambda x: x[2]):
            if total() <= target * 1.2: break
            if keep[o.name] and not o.get('keep') and s < ext * .6: keep[o.name] = False
    big = max(info, key=lambda x: x[2])[0]
    keep[big.name] = True
    return [(o, ratio[o.name]) for o in objs if keep[o.name]]


def export_kit(path, assets, lods=(1.0, .35, .12), scale=50, note=''):
    for objs in assets.values():
        for i, o in enumerate(objs): o.name = f'p{id(o)}_{i}'
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'uvScale': 64, 'trims': K.TRIM_CELLS, 'note': note, 'assets': {}}
    stats = {}
    for name, objs in assets.items():
        prev = None
        for k, frac in enumerate(lods):
            plan = [(o, 1.) for o in objs if not o.get('lodonly')] if k == 0 else lod_plan([o for o in objs if not o.get('only0')], frac, k)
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
    os.makedirs(os.path.dirname(full), exist_ok=True)
    import json
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: {os.path.getsize(full) / 1e6:.2f} MB')
    for name in assets:
        print(f'    {name:24s} ' + ' / '.join(str(stats[k]) for k in (name, f'{name}-lod1', f'{name}-lod2') if k in stats))
    return stats


# ================================================================== the windmill and its sails
def windmill():
    """A Breton tower mill (moulin-tour): a round tapering granite rubble tower (r 3.2 → 2.6 m, 9.8 m), a batter at its
    foot, a moulded cornice, a conical slate cap with the windshaft's hood and the axle stub out to the hub at
    (0, −3.0, 11.0), the tail pole (guivre) down to the ground behind, an arched door up a short stair, two windows."""
    objs = []
    H, t = 9.8, .8
    R = lambda z: 3.2 - .6 * min(max(z, 0.), H) / H
    r0 = 2.9; TH0 = math.pi / 2
    M = Cyl(R, TH0, r0)
    ud = M.u(-math.pi / 2)
    hd = h_arch(ud, 1.05, .6, 2.35, n=10)
    hw1 = h_rect(M.u(-math.pi / 2 + .62), .7, 4.2, 5.2)
    hw2 = h_rect(M.u(math.pi * .93), .65, 6.8, 7.7)
    hw3 = h_rect(M.u(-math.pi / 2 - .55), .6, 7.4, 8.3)
    o = wall(M, 0, 2 * math.pi * r0, 0, H, t, [hd, hw1, hw2, hw3], dx=.5, dz=.75, rough=.09, seed=3, tint=GR, name='tower', back=False)
    stone(o, GR, .55, var=.2, seed=3, lichen=.45, moss=.7, mz=1.4); objs.append(o)
    objs += door(M, hd, t, leaf=OAK2, step=False)
    for h in (hw1, hw2, hw3):
        objs += window(M, h, t, bars=None, jamb=True, shutters=None)
    # the batter round the foot, the cornice at the head
    o = lathe((0, 0, 0), [(3.45, -.2), (3.42, .3), (3.22, .55)], GR2, seg=40, cap=False, name='batter'); stone(o, GR2, .3, seed=4, moss=.8, mz=.8); objs.append(o)
    o = lathe((0, 0, 0), [(2.6, H - .55), (2.72, H - .42), (2.78, H - .2), (2.7, H - .05), (2.2, H - .05)], GR3, seg=40, cap=False, name='cornice'); stone(o, GR3, .3, seed=5, lichen=.3); objs.append(o)
    # the stair up to the door: three steps and their cheek walls
    for k in range(3):
        y0 = -3.25 - (2 - k) * .36
        objs.append(stone(gbox((0, (y0 - 3.05) / 2 - .05, (k + 1) * .2 - .1 - .0), (1.5, -3.05 - y0 + .1, (k + 1) * .2 + .0), GR3, res=.5), GR3, .3, seed=10 + k, moss=.3))
    for s in (-1, 1):
        objs.append(stone(gbox((s * .95, -3.75, .38), (.4, 1.3, .76), GR, res=.4, jit=.03, seed=12 + s), GR, .4, seed=12 + s, lichen=.4, moss=.5))
    # the cap: courses of slate to a finial; the hood over the windshaft on its front; the axle stub to the hub
    objs += cone_roof((0, 0), 2.62, H + .02, 2.8, tint=SLATE, seg=28, courses=7, over=.32, bell=.25)
    objs.append(lathe((0, 0, 0), [(2.35, H - .06), (2.96, H - .06), (2.96, H + .06)], OAK, seg=32, cap=False, name='curb'))
    hood = [K.box((0, -2.15, 11.0), (1.1, 1.3, 1.05), OAK2, 'hood')]
    hood.append(hexa([(-.62, -2.82, 11.5), (.62, -2.82, 11.5), (.62, -1.3, 11.5), (-.62, -1.3, 11.5), (0, -2.82, 12.05), (0, -2.82, 12.05), (0, -1.3, 12.05), (0, -1.3, 12.05)], SLATE2, 'hoodroof'))
    objs += hood
    objs.append(tube((0, -2.6, 11.0), (0, -3.0, 11.0), .23, .23, IRON, seg=10, name='axle')); objs[-1]['keep'] = True
    for o in hood: o['keep'] = True
    objs.append(tube((0, -2.86, 11.0), (0, -2.95, 11.0), .34, .34, IRON, seg=10, name='collar'))
    # the tail pole and its braces, a stake at its foot
    objs.append(K.beam((0, 1.9, 10.5), (0, 7.4, .55), .24, .24, OAK, 'tail'))
    for s in (-1, 1):
        objs.append(K.beam((s * 1.6, 1.7, 10.0), (0, 5.2, 4.9), .14, .14, OAK, 'brace'))
    objs.append(K.beam((-.6, 7.45, .45), (.6, 7.45, .45), .18, .18, OAK2, 'bar'))
    objs.append(stone(K.box((0, 7.6, .25), (.45, .45, .5), GR3, 'bollard'), GR3, .2, seed=9))
    return objs


def sails():
    """Four lattice sails round the hub (the origin), in the XZ plane, turning about Y: two long stocks crossing at
    the hub, each arm's lattice (three whips, the sail bars) on its trailing side, canvas spread on two arms and
    furled along the stocks of the other two."""
    objs = []
    ang0 = math.radians(12)
    for k in range(2):
        a = ang0 + k * math.pi / 2
        e = Vector((math.cos(a), 0, math.sin(a)))
        y = -.12 - k * .24
        objs.append(K.beam(tuple(-e * 7.6 + Vector((0, y, 0))), tuple(e * 7.6 + Vector((0, y, 0))), .28, .26, OAK, 'stock'))
    for k in range(4):
        a = ang0 + k * math.pi / 2
        e = Vector((math.cos(a), 0, math.sin(a))); p = Vector((-math.sin(a), 0, math.cos(a)))
        yb = -.12 - (k % 2) * .24 - .2
        Y = Vector((0, yb, 0))
        s0, s1 = 1.5, 7.5
        for q in (-.45, .45, 1.35):
            objs.append(K.beam(tuple(e * s0 + p * q + Y), tuple(e * s1 + p * q + Y), .08, .08, OAK3, 'whip'))
        nb = 13
        for i in range(nb):
            s = s0 + (s1 - s0) * i / (nb - 1)
            objs.append(K.beam(tuple(e * s + p * -.5 + Y), tuple(e * s + p * 1.4 + Y), .07, .06, OAK3, 'bar'))
        if k % 2 == 0:
            # the canvas, spread over most of the lattice (behind the bars), a little bellied
            c = (e * ((2.4 + 7.3) / 2) + p * .45 + Vector((0, yb + .07, 0)))
            o = gbox((0, 0, 0), (4.9, .03, 1.75), CANVAS, res=.6, name='canvas')
            for v in o.data.vertices:
                v.co.y += .12 * math.cos(v.co.z / 1.75 * math.pi) * math.sin((v.co.x + 2.45) / 4.9 * math.pi)
            Mx = Matrix(((e.x, 0, p.x), (0, 1, 0), (e.z, 0, p.z)))
            for v in o.data.vertices: v.co = Mx @ v.co + c
            tint_faces(o, lambda co, n: clamp3([x * (1 + .05 * math.sin(co.x * 9 + co.z * 7)) for x in C(CANVAS)]))
            o['nodec'] = True
            objs.append(o)
        else:
            objs.append(tube(tuple(e * 2.0 + p * .25 + Y), tuple(e * 7.3 + p * .25 + Y), .1, .08, mix(CANVAS, '#8a7a5a', .25), seg=6, name='furled'))
    # the hub: the poll end (an iron-bound timber block) and its cap
    objs.append(K.box((0, -.25, 0), (.85, .75, .85), OAK2, 'poll'))
    for z in (-.3, .3):
        objs.append(K.box((0, -.25, z), (.88, .78, .08), IRON, 'band'))
    objs.append(tube((0, -.6, 0), (0, -.85, 0), .22, .16, IRON, seg=10, name='nose'))
    return objs


# ================================================================== chapels
def bell(c, s=1., tint=BRONZE):
    """A bell hanging from its headstock (its mouth at c)."""
    prof = [(.36 * s, 0), (.34 * s, .05 * s), (.27 * s, .18 * s), (.22 * s, .42 * s), (.21 * s, .58 * s), (.12 * s, .68 * s), (0, .7 * s)]
    return [smooth(lathe(c, prof, tint, seg=14, name='bell')), K.box((c[0], c[1], c[2] + .78 * s), (.2, .9 * s + .3, .14), OAK, 'headstock')]


def stone_cross(c, h=1.0, w=.6, tint=GR3, th=.16, name='cross'):
    x, y, z = c
    return [K.box((x, y, z + .15), (th + .14, th + .14, .3), tint, name + 'b'), K.box((x, y, z + .3 + h / 2), (th, th, h), tint, name),
            K.box((x, y, z + .3 + h * .68), (th, w, th), tint, name)]


def plinth(L, W, h=.45, proud=.12, tint=GR2, cx=0., cy=0., seed=0):
    objs = []
    for (c, s) in (((cx, cy - W / 2), (L + 2 * proud, proud * 2, h)), ((cx, cy + W / 2), (L + 2 * proud, proud * 2, h)),
                   ((cx - L / 2, cy), (proud * 2, W, h)), ((cx + L / 2, cy), (proud * 2, W, h))):
        objs.append(stone(gbox((c[0], c[1], h / 2), s, tint, res=.8), tint, .3, seed=seed, moss=.7, mz=.5))
    return objs


def chapel_gable():
    """A granite field chapel, 13 × 7 m: the nave under a steep slate roof between parapet gables, an open bell gable
    (clocher-mur) on its west end with one bell, a round-arched door on the south (−Y), lancets, buttresses, a granite
    cross on the east gable."""
    objs = []
    L, W, t, ze = 13., 7., .8, 4.2
    rise = (W / 2) * math.tan(math.radians(52)); lift = .3
    g = gable_top(W, ze, rise, lift)
    def topW(x, xm):
        if abs(xm - W / 2) < 1.4: return 11.0 + .9 * max(0., 1 - abs(x - W / 2) / 1.4)
        return g(x, xm)
    holes = {'S': [('arch', -3.0, 1.3, 0, 2.15), ('arch', 1.0, .5, 2.0, 3.2, .5), ('arch', 4.3, .5, 2.0, 3.2, .5)],
             'N': [('arch', -3.0, .5, 2.0, 3.2, .5), ('arch', 1.0, .5, 2.0, 3.2, .5), ('arch', 4.3, .5, 2.0, 3.2, .5)],
             'E': [('arch', 0, 1.0, 2.0, 3.7, .35)], 'W': [('arch', 0, 1.3, 8.75, 9.95), ('arch', 0, .5, 4.6, 5.5, .5)]}
    ws = rect_walls(L, W, t, ze, {'S': ze, 'N': ze, 'E': g, 'W': topW}, holes, per={'W': {'xbreaks': (W / 2 - 1.4, W / 2, W / 2 + 1.4), 'back': True}, 'E': {'xbreaks': (W / 2,)}},
                    dx=.85, dz=.95, rough=.035, seed=11, tint=GR, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .45, seed=11 + k, lichen=.45, moss=.5, mz=1.0)
        objs.append(o)
        for h in hs:
            if side == 'S' and h['z0'] == 0: objs += door(M, h, t, leaf=OAK2)
            elif side == 'W' and h['z0'] > 8: objs += ring(M, h, tints=(GR3, GR))
            else: objs += window(M, h, t, bars=None, jamb=h['w'] > .6)
    _, MS, _ = ws['S']; _, MN, _ = ws['N']; _, ME, _ = ws['E']; _, MW, _ = ws['W']
    for M in (MS, MN):
        for x in (-1.0, 2.65):
            objs.append(stone(buttress(M, x + L / 2 - t, .7, .85, 3.3, .8), GR3, .3, seed=int(x * 7), lichen=.4, moss=.6))
        objs.append(stone(buttress(M, L - 2 * t - .4, .7, .9, 3.6, .8), GR3, .3, seed=5, lichen=.4, moss=.6))
    for u in (.45, W - .45):
        objs.append(stone(buttress(ME, u, .8, .8, 3.6, .8), GR3, .3, seed=7, lichen=.4, moss=.6))
        objs.append(stone(buttress(MW, u, .9, 1.0, 5.4, 1.0), GR3, .3, seed=8, lichen=.4, moss=.6))
    objs += gable_roof(L, W, ze, rise, ox=-.4, oy=.4, courses=9, seed=12, moss=.35)
    objs += [stone(o, GR3, .2, seed=13, lichen=.5) for o in coping(L / 2 - t / 2, W, ze, rise, t, lift)]
    objs += [stone(o, GR3, .2, seed=14, lichen=.5) for o in coping(-L / 2 + t / 2, W, ze, rise, t, lift)]
    # the bell gable's pediment coping, its cross, the bell
    for s in (-1, 1):
        objs.append(K.beam((-L / 2 + t / 2, s * 1.5, 11.0), (-L / 2 + t / 2, 0, 11.98), t + .14, .2, GR3, 'pcope'))
        objs.append(K.box((-L / 2 + t / 2, s * 1.42, 10.98), (t + .16, .36, .22), GR3, 'shoulder'))
    objs += stone_cross((-L / 2 + t / 2, 0, 11.9), .75, .5)
    objs += stone_cross((L / 2 - t / 2, 0, ze + rise + lift + .1), 1.0, .65)
    objs += bell((-L / 2 + t / 2, 0, 8.95), 1.0)
    objs += plinth(L, W, seed=15)
    return objs


def chapel_spire():
    """A granite chapel, 8 × 16 m: the nave, a square west tower (belfry arches, string courses, a parapet with corner
    pinnacles) carrying a slender octagonal stone spire with four lucarnes, ~24 m to the cross; a gabled porch on −Y."""
    objs = []
    W, t, ze = 8.0, .85, 5.0
    x0, x1 = -3.8, 8.0; L = x1 - x0; cx = (x0 + x1) / 2
    rise = (W / 2) * math.tan(math.radians(48)); lift = .3
    g = gable_top(W, ze, rise, lift)
    holes = {'S': [('arch', 3.2, 1.4, 0, 2.3), ('arch', .6, .6, 2.4, 3.9, .45), ('arch', 6.0, .6, 2.4, 3.9, .45)],
             'N': [('arch', .6, .6, 2.4, 3.9, .45), ('arch', 3.2, .6, 2.4, 3.9, .45), ('arch', 6.0, .6, 2.4, 3.9, .45)],
             'E': [('arch', 0, 1.7, 2.2, 4.6, .3)]}
    ws = rect_walls(L, W, t, ze, {'S': ze, 'N': ze, 'E': g, 'W': g}, holes, cx=cx, per={'E': {'xbreaks': (W / 2,)}, 'W': {'xbreaks': (W / 2,)}},
                    dx=1.15, dz=1.2, rough=.03, seed=21, tint=GR, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .45, seed=21 + k, lichen=.4, moss=.45, mz=1.0); objs.append(o)
        for h in hs:
            if h['z0'] == 0: objs += door(M, h, t, leaf=OXB)
            else:
                objs += window(M, h, t, bars=None, jamb=False)
                if h['w'] > 1: objs.append(pbox(M, h['uc'], (h['z0'] + h['top']) / 2, t * .4, .14, h['top'] - h['z0'], .2, GR3, 'mullion'))
    _, MS, _ = ws['S']; _, MN, _ = ws['N']; _, ME, _ = ws['E']
    for M in (MS, MN):
        for x in (1.9, 4.6):
            objs.append(stone(buttress(M, x - x0 - t, .7, .9, 3.8, .8), GR3, .3, seed=int(x * 5), lichen=.4, moss=.6))
        objs.append(stone(buttress(M, L - 2 * t - .4, .7, .9, 4.0, .8), GR3, .3, seed=3, lichen=.4, moss=.6))
    for u in (.45, W - .45):
        objs.append(stone(buttress(ME, u, .8, .8, 4.0, .8), GR3, .3, seed=4, lichen=.4, moss=.6))
    objs += gable_roof(L, W, ze, rise, ox=-.42, oy=.4, courses=9, seed=22, moss=.3, cx=cx)
    objs += [stone(o, GR3, .2, seed=23, lichen=.5) for o in coping(x1 - t / 2, W, ze, rise, t, lift)]
    objs += [stone(o, GR3, .2, seed=24, lichen=.5) for o in coping(x0 + t / 2, W, ze, rise, t, lift)]
    objs += stone_cross((x1 - t / 2, 0, ze + rise + lift + .1), 1.0, .65)
    objs += plinth(L, W, cx=cx, seed=25)
    # the tower
    TW, tc, TH = 4.4, -6.0, 12.0
    th = {'S': [('arch', tc, 1.0, 9.3, 10.6), ('rect', tc, .2, 4.0, 5.3)], 'N': [('arch', tc, 1.0, 9.3, 10.6), ('rect', tc, .2, 4.0, 5.3)],
          'E': [('arch', 0, 1.0, 9.6, 10.7)], 'W': [('arch', 0, 1.3, 0, 2.4), ('arch', 0, 1.0, 9.3, 10.6), ('rect', 0, .2, 6.0, 7.3)]}
    ws = rect_walls(TW, TW, 1.0, TH, TH, th, cx=tc, dx=1.05, dz=1.15, rough=.03, seed=26, tint=GR, back=False)
    objs.append(K.box((tc, 0, 10.1), (TW - 1.9, TW - 1.9, 2.4), DARK, 'belfrydark'))
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .45, seed=26 + k, lichen=.45, moss=.4, mz=1.2); objs.append(o)
        for h in hs:
            if h['z0'] == 0: objs += door(M, h, 1.0, leaf=OXB)
            elif h['z0'] > 9:
                objs += ring(M, h, tints=(GR3, GR))
                for kk in range(4):   # (the belfry's louvres)
                    objs.append(pbox(M, h['uc'], h['z0'] + .2 + kk * .3, .5, h['w'], .06, .3, OAK, 'louvre'))
            else: objs += window(M, h, 1.0, bars=None, jamb=False, lintel=False, sill=False)
    for z in (4.6, 8.9):
        objs.append(K.box((tc, -TW / 2 - .02, z), (TW + .24, .24, .22), GR3, 'string')); objs.append(K.box((tc, TW / 2 + .02, z), (TW + .24, .24, .22), GR3, 'string'))
        objs.append(K.box((tc - TW / 2 - .02, 0, z), (.24, TW + .2, .22), GR3, 'string')); objs.append(K.box((tc + TW / 2 + .02, 0, z), (.24, TW + .2, .22), GR3, 'string'))
    objs += quoins(tc - TW / 2, tc + TW / 2, -TW / 2, TW / 2, 0, TH, tint=GR3, h=.6, proud=.05, corners=[(-1, -1), (-1, 1)])
    objs.append(stone(K.box((tc, 0, TH + .15), (TW + .5, TW + .5, .3), GR3, 'cornice'), GR3, .2, seed=27, lichen=.4))
    for (sx, sy, ln) in ((0, -1, TW + .5), (0, 1, TW + .5)):
        objs.append(K.box((tc, sy * (TW / 2 + .1), TH + .75), (ln, .3, .9), GR3, 'parapet'))
    for sx in (-1, 1):
        objs.append(K.box((tc + sx * (TW / 2 + .1), 0, TH + .75), (.3, TW - .1, .9), GR3, 'parapet'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(K.box((tc + sx * (TW / 2 + .05), sy * (TW / 2 + .05), TH + .9), (.55, .55, 1.2), GR3, 'pinbase'))
            objs.append(lathe((tc + sx * (TW / 2 + .05), sy * (TW / 2 + .05), 0), [(.3, TH + 1.5), (0, TH + 3.0)], GR3, seg=4, phase=math.pi / 4, name='pinnacle'))
    # the spire: octagonal, in courses, four lucarnes at its foot, the cross
    sp = cone_roof((tc, 0), 1.75, TH + .3, 11.3, tint=GR3, seg=8, courses=10, over=.05, finial=None, phase=math.pi / 8, name='spire')
    for o in sp: stone(o, GR3, .3, seed=28, lichen=.6, var=.08); K.trim(o, 'ashlar')
    objs += sp
    for k in range(4):
        a = k * math.pi / 2; dx_, dy_ = math.cos(a), math.sin(a)
        c = (tc + dx_ * 1.45, dy_ * 1.45)
        ax = (Vector((-dy_, dx_, 0)), Vector((dx_, dy_, 0)), Vector((0, 0, 1)))
        objs.append(obox((c[0], c[1], TH + 1.35), ax, (.75, .9, 1.1), GR3, 'lucarne'))
        P = [Vector((c[0], c[1], 0)) + ax[0] * u + ax[1] * v for u, v in ((-.45, -.5), (.45, -.5), (.45, .45), (-.45, .45))]
        objs.append(hexa([(p.x, p.y, TH + 1.88) for p in P] + [(P[0].x * .5 + P[1].x * .5, P[0].y * .5 + P[1].y * .5, TH + 2.45), (P[0].x * .5 + P[1].x * .5, P[0].y * .5 + P[1].y * .5, TH + 2.45),
                                                             (P[2].x * .5 + P[3].x * .5, P[2].y * .5 + P[3].y * .5, TH + 2.45), (P[2].x * .5 + P[3].x * .5, P[2].y * .5 + P[3].y * .5, TH + 2.45)], GR3, 'lgable'))
        objs.append(obox((c[0] + dx_ * .46, c[1] + dy_ * .46, TH + 1.4), ax, (.4, .04, .7), DARK, 'lopen'))
    ztop = TH + .3 + 11.3
    objs.append(K.box((tc, 0, ztop + .5), (.12, .12, 1.1), IRON, 'crossv')); objs.append(K.box((tc, 0, ztop + .7), (.12, .6, .1), IRON, 'crossh'))
    objs.append(K.sphere((tc, 0, ztop + .05), .14, GR3, sub=1, name='knop'))
    # the porch: built along local X (its gable front at local −X), turned to face −Y
    pl = []
    PL, PW, pt, pe = 2.6, 3.4, .5, 3.0
    pr = (PW / 2) * math.tan(math.radians(45))
    pg = gable_top(PW, pe, pr, .2)
    pw = rect_walls(PL, PW, pt, pe, pg, {'W': [('arch', 0, 1.8, 0, 1.95)]}, per={'W': {'xbreaks': (PW / 2,)}, 'E': {'xbreaks': (PW / 2,)}}, dx=.5, dz=.6, rough=.03, seed=31, tint=GR, back=True)
    for side, (o, M, hs) in pw.items():
        if side == 'E': bpy.data.objects.remove(o); continue
        stone(o, GR, .45, seed=31, lichen=.4, moss=.5); pl.append(o)
        for h in hs: pl += ring(M, h, tints=(GR3, GR)); pl += jambs(M, h['uc'], h['w'], 0, h['zs'])
    pl += gable_roof(PL + .4, PW, pe, pr, ox=-.1, oy=.3, courses=5, seed=32, moss=.3, cx=.2)
    pl += [stone(o, GR3, .2, seed=33, lichen=.5) for o in coping(-PL / 2 + pt / 2, PW, pe, pr, pt, .2)]
    pl += stone_cross((-PL / 2 + pt / 2, 0, pe + pr + .3), .6, .4)
    for s in (-1, 1): pl.append(K.box((0, s * (PW / 2 - pt - .2), .25), (PL - .4, .4, .5), GR3, 'bench'))
    xform(pl, rotz(math.pi / 2, (3.2, -W / 2 - PL / 2, 0)))
    objs += pl
    return objs


def sailors_chapel():
    """A small lime-washed sailors' chapel, 9 × 5 m: granite quoins, plinth and copings, a round-arched granite door
    surround, small round-headed windows, an oculus, a granite bell-cote with its bell on the west gable."""
    objs = []
    L, W, t, ze = 9.0, 5.0, .6, 3.1
    rise = 2.5; lift = .25
    g = gable_top(W, ze, rise, lift)
    holes = {'S': [('arch', -.4, 1.1, 0, 1.9), ('arch', 2.4, .6, 1.3, 2.2), ('arch', -3.0, .6, 1.3, 2.2)],
             'N': [('arch', -1.5, .6, 1.3, 2.2), ('arch', 2.0, .6, 1.3, 2.2)],
             'W': [('circle', 0, 4.0, .32)], 'E': [('arch', 0, .55, 1.6, 2.6)]}
    ws = rect_walls(L, W, t, ze, g, holes, per={'E': {'xbreaks': (W / 2,)}, 'W': {'xbreaks': (W / 2,)}}, dx=1.2, dz=1.2, rough=.01, seed=41, tint=LIME, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        wash(o, LIME, .3, seed=41 + k); objs.append(o)
        for h in hs:
            if h['z0'] == 0: objs += door(M, h, t, leaf=BLUE, frame=GR3)
            elif h.get('circle'):
                objs += ring(M, h, width=.22, tints=(GR3,)); objs.append(fill(M, h, t * .45, .05, GLASS))
            else: objs += window(M, h, t, bars=None, frame=GR3)
    objs += quoins(-L / 2, L / 2, -W / 2, W / 2, .4, ze, tint=GR3)
    objs += plinth(L, W, h=.4, proud=.08, tint=GR2, seed=42)
    objs += gable_roof(L, W, ze, rise, ox=-.3, oy=.35, courses=6, seed=43, moss=.25)
    objs += [stone(o, GR3, .2, seed=44, lichen=.6) for o in coping(L / 2 - t / 2, W, ze, rise, t, lift)]
    objs += [stone(o, GR3, .2, seed=45, lichen=.6) for o in coping(-L / 2 + t / 2, W, ze, rise, t, lift)]
    objs += stone_cross((L / 2 - t / 2, 0, ze + rise + lift + .1), .7, .45)
    # the bell-cote: a granite arch over the west gable's apex, its pediment, the bell
    M = Flat((-L / 2 - .02, .8), -math.pi / 2)
    hb = h_arch(.8, .75, ze + rise + .3, ze + rise + .85)
    o = wall(M, 0, 1.6, ze + rise - .2, lambda x, xm: ze + rise + 1.75 + .45 * max(0., 1 - abs(x - .8) / .8), .5, [hb], dx=.4, dz=.5, tint=GR3, xbreaks=(.8,))
    stone(o, GR3, .35, seed=46, lichen=.5); objs.append(o)
    objs += ring(M, hb, width=.2, tints=(GR3,))
    objs += bell((-L / 2 + .23, 0, ze + rise + .42), .7)
    objs += stone_cross((-L / 2 + .23, 0, ze + rise + 2.15), .45, .32, th=.12)
    return objs


# ================================================================== ruins
def jag(base, amp, seed, step=.9, floor=None):
    """A broken wall head: a stepped top, base ± amp, steps about every `step` m (a function of the strip's middle)."""
    def f(x, xm):
        k = math.floor(xm / step)
        v = base(xm) if callable(base) else base
        r = N3(k * .37 + seed, seed * .7, 1.3) * 2 * amp + (random.Random(k * 977 + seed).random() - .5) * amp * .8
        z = v + r
        return max(floor if floor is not None else .3, z)
    return f


def heap(c, r, tint, seed=0, h=.45, stones=4, sand=False):
    """A rubble heap: a low rough mound and a few fallen blocks on it."""
    objs = []
    o = blob((c[0], c[1], 0), r, tint, scale=(1, .8, h), sub=2, rough=.35, nscale=1.8, seed=seed, flatten=-.1)
    (strata(o, seed=seed, amt=.5) if sand else stone(o, tint, .5, seed=seed, lichen=.3, moss=.5, mz=.4)); objs.append(o)
    rnd = random.Random(seed)
    for k in range(stones):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(.2, .8) * r
        s = (rnd.uniform(.4, .8), rnd.uniform(.3, .5), rnd.uniform(.25, .4))
        b = obox((c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, r * h * .5 + s[2] * .2), (Vector((math.cos(a * 3), math.sin(a * 3), .15)).normalized(), Vector((-math.sin(a * 3), math.cos(a * 3), 0)), Vector((0, 0, 1))), s, tint, 'block')
        (strata(b, seed=seed + k, amt=.3) if sand else stone(b, tint, .3, seed=seed + k, lichen=.4)); objs.append(b)
    return objs


def abbey():
    """A ruined abbey church on its hill: a roofless nave 28 × 10 m, its north wall standing tall and broken, the south
    lower, lancets open to the sky; the west gable whole to ~16 m with an empty rose window over a pointed door; the
    stumps of the nave's piers; a cloister walk's arcade on −Y; fallen stones and rubble; lichen-dark granite."""
    objs = []
    L, W, t = 28.0, 10.0, 1.1
    gW = gable_top(W, 10.5, 5.6, 0)
    def topW(x, xm):
        z = gW(x, xm)
        return z - max(0., (z - 15.0)) * 1.0 - (1.2 if xm > 7.6 else 0)
    holes = {'N': [('arch', x, 1.5, 3.2, 6.6, .4) for x in (-9, -3.5, 2, 7.5)],
             'S': [('arch', x, 1.5, 3.2, 6.6, .4) for x in (-9, -3.5, 2, 7.5)],
             'W': [('circle', 0, 10.4, 2.3, 18), ('arch', 0, 2.4, 0, 3.4, .35)],
             'E': [('arch', 0, 2.6, 2.0, 6.0, .3)]}
    tops = {'N': jag(lambda x: 10.5 - 2.8 * max(0., x - 18) / 6 - (5.5 if 9.5 < x < 12 else 0), 1.0, 3, step=1.1, floor=1.0),
            'S': jag(lambda x: 7.2 - 3.0 * abs(math.sin(x * .19)) - (5.0 if 15 < x < 18.5 else 0), 1.1, 7, step=1.0, floor=.8),
            'E': jag(lambda x: 4.5 + 2.5 * math.sin(x * .5), 1.2, 9, step=1.0, floor=1.0), 'W': topW}
    ws = rect_walls(L, W, t, tops, tops, holes, per={'W': {'xbreaks': (W / 2, 7.6)}}, dx=1.05, dz=1.25, rough=.07, seed=51, tint=GR2, back=True)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR2, .5, var=.16, seed=51 + k, lichen=.7, moss=.9, mz=1.5); K.trim(o, 'lichen'); objs.append(o)
        for h in hs:
            if h.get('circle'):
                objs += ring(M, h, width=.4, out=.1, tints=(GR, GR2), n=18)
                for a in (.3, 1.35, 2.4):   # (the rose's last tracery spokes)
                    zc, r = h['circle']
                    objs.append(K.beam(tuple(M.P(h['uc'], zc, t / 2)), tuple(M.P(h['uc'] + math.cos(a) * r, zc + math.sin(a) * r, t / 2)), .2, .22, GR, 'spoke'))
            elif h['z0'] == 0:
                objs += ring(M, h, width=.45, tints=(GR, GR2)); objs += jambs(M, h['uc'], h['w'], 0, h['zs'], GR)
    _, MN, _ = ws['N']; _, MS, _ = ws['S']; _, MW, _ = ws['W']
    for M, hh in ((MN, (9.5, 5.8, 3.9, 7.5)), (MS, (5.5, 4.0, 6.0, 3.0))):
        for k, x in enumerate((-11.8, -6.3, -.8, 4.7)):
            objs.append(stone(buttress(M, (x + L / 2 - t) if M is MS else (L / 2 - t - x), 1.0, 1.2, hh[k], 1.0, tint=GR2), GR2, .4, seed=52 + k, lichen=.6, moss=.8))
    for u in (.6, W - .6):
        objs.append(stone(buttress(MW, u, 1.4, 1.5, 11.5 if u < 5 else 9.0, 1.5, tint=GR2), GR2, .4, seed=56, lichen=.6, moss=.8))
    # the nave's pier stumps
    rnd = random.Random(57)
    for x in (-7.5, -2.5, 2.5, 7.5):
        for s in (-1, 1):
            h = rnd.uniform(.6, 3.6)
            objs.append(stone(K.box((x, s * 2.6, .3), (1.3, 1.3, .6), GR2, 'pbase'), GR2, .3, seed=58, moss=.8, mz=.6))
            objs.append(stone(K.cylinder((x, s * 2.6, .6), .5, h, GR, seg=10, name='pier'), GR, .3, seed=int(h * 10), lichen=.6, moss=.6))
    # the cloister walk's arcade, parallel to the south wall, its returns to the wall
    yA, AL = -W / 2 - 3.4, 17.0
    MA = Flat((-8.5, yA), 0)
    hs = [h_arch(1.4 + k * 2.85, 1.9, .6, 2.1, n=8) for k in range(6)]
    o = wall(MA, 0, AL, 0, jag(lambda x: 3.4 if x < 12.2 else 1.0, .25, 13, step=1.4, floor=.6), .6, hs, dx=.9, dz=1.0, rough=.04, seed=59, tint=GR)
    stone(o, GR, .5, seed=59, lichen=.6, moss=.8); objs.append(o)
    for h in hs[:4]: objs += ring(MA, h, width=.28, out=.04, depth=.6, tints=(GR, GR2))
    objs.append(stone(K.box((-8.5 + 6.3, yA + .3, 3.45), (12.4, .8, .18), GR3, 'cornice'), GR3, .3, seed=60, lichen=.5))
    for x, hh in ((-8.5, 2.6), (8.5, 1.2)):
        objs.append(stone(gbox((x, (yA + -W / 2) / 2 + .3, hh / 2), (.6, 3.2, hh), GR, res=.9, jit=.06, seed=61), GR, .5, seed=61, lichen=.5, moss=.8))
    # rubble and fallen stones
    for c, r, sd in (((-1.0, 3.0), 2.2, 62), ((11.0, -2.5), 2.0, 63), ((4.2, 6.6), 1.8, 64), ((3.5, -7.2), 1.6, 65), ((-15.8, -3.0), 1.2, 66)):
        objs += heap(c, r, GR2, seed=sd, stones=3)
    return objs


def keep():
    """A ruined castle keep, 11 × 11 m and ~18 m: thick rubble walls on a battered base, crenellated where they stand,
    broken down on the east; arrow slits, two arched upper windows, a first-floor door, a corbel table; a stub of the
    curtain wall going west, rubble at its broken end; moss at the foot."""
    objs = []
    S_, t, H = 11.0, 2.0, 17.0
    def crenel(x, xm):
        k = math.floor(xm / .9)
        return H + (1.1 if k % 2 == 0 else 0)
    tops = {'S': crenel, 'W': crenel, 'N': jag(lambda x: H + .5 - max(0., x - 4.0) * .55, .6, 21, step=1.0),
            'E': jag(lambda x: 12.5 - 3 * math.sin(x * .45), 1.4, 23, step=1.0)}
    br = lambda x, xm: crenel(x, xm)
    holes = {'S': [('arch', 1.0, 1.2, 4.0, 5.7), ('rect', -3.2, .22, 2.5, 3.9), ('rect', 3.2, .22, 8.0, 9.4), ('arch', -1.6, 1.0, 11.5, 12.8)],
             'W': [('rect', 0, .22, 2.5, 3.9), ('rect', -2.5, .22, 7.0, 8.4), ('arch', 1.5, 1.0, 11.5, 12.8)],
             'N': [('rect', 1.5, .22, 3.0, 4.4), ('rect', -1.5, .22, 9.0, 10.4)], 'E': [('rect', 0, .22, 4.0, 5.4)]}
    xb = [i * .9 for i in range(1, 14)]
    ws = rect_walls(S_, S_, t, tops, tops, holes, per={s_: {'xbreaks': xb} for s_ in 'SW'}, dx=1.15, dz=1.4, rough=.06, seed=71, tint=GR2, back=True)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR2, .5, var=.15, seed=71 + k, lichen=.6, moss=1.0, mz=3.0); K.trim(o, 'lichen'); objs.append(o)
        for h in hs:
            if h['arc'] is not None:
                objs += ring(M, h, width=.35, tints=(GR, GR2)); objs += jambs(M, h['uc'], h['w'], h['z0'], h['zs'], GR)
                if h['z0'] < 5: objs.append(fill(M, h, t * .5, .1, OAK2))
    # the battered base
    B0, B1, bh = S_ / 2 + .9, S_ / 2 + .05, 2.4
    o = hexa([(-B0, -B0, -.2), (B0, -B0, -.2), (B0, B0, -.2), (-B0, B0, -.2), (-B1, -B1, bh), (B1, -B1, bh), (B1, B1, bh), (-B1, B1, bh)], GR2, 'batter')
    stone(o, GR2, .3, seed=75, moss=1.2, mz=2.4, lichen=.3); objs.append(o)
    objs.append(stone(K.box((0, 0, bh + .1), (2 * B1 + .3, 2 * B1 + .3, .2), GR, 'talus'), GR, .2, seed=76, moss=.8))
    # the corbel table under the battlements (S and W), a string course over it
    for side in ('S', 'W'):
        _, M, _ = ws[side]
        nk = 12 if side == 'W' else 10
        for k in range(nk):
            u = .45 + k * (S_ - .9) / 11 if side == 'W' else .45 - t + k * (S_ - .9) / 11
            objs.append(pbox(M, u, H - .55, -.12, .32, .5, .5, GR, 'corbel'))
        if side == 'W': objs.append(pbox(M, S_ / 2, H - .2, -.18, S_ + .3, .22, .6, GR3, 'string'))
        else: objs.append(pbox(M, 2.675, H - .2, -.18, 8.65, .22, .6, GR3, 'string'))
    # the stair to the first-floor door (a broken flight along the front)
    for k in range(9):
        z = (k + 1) * .44
        objs.append(stone(K.box((-2.0 + k * .45 + .1, -S_ / 2 - .9, z / 2), (.5, 1.2, z), GR, 'stair'), GR, .3, seed=77 + k, moss=.6, mz=.5))
    # the curtain wall stub going west from the south-west corner, broken at its end
    MC = Flat((-S_ / 2 - 8.0, -2.4), 0)
    o = wall(MC, 0, 8.2, 0, jag(lambda x: 7.6 - max(0., 3.0 - x) * 1.8, .4, 25, step=.85, floor=1.0), 1.8, [], dx=.9, dz=1.0, rough=.06, seed=78, tint=GR2)
    stone(o, GR2, .5, var=.15, seed=78, lichen=.6, moss=1.0, mz=2.0); K.trim(o, 'lichen'); objs.append(o)
    for k in range(5):   # (its merlons where it stands)
        objs.append(stone(K.box((-S_ / 2 - 4.5 + k * 1.0, -2.4 + .35, 7.9 + .4), (.6, .7, .8), GR2, 'merlon'), GR2, .3, seed=79 + k, lichen=.5, moss=.6))
    objs += heap((-S_ / 2 - 8.6, -1.4), 1.9, GR2, seed=80, stones=4)
    objs += heap((S_ / 2 + 1.6, 1.5), 2.2, GR2, seed=81, stones=4)
    objs += heap((0, 0), 2.8, GR2, seed=82, stones=2)
    return objs


def ruin():
    """A roofless ruined cottage, 8 × 5.5 m: its east gable standing whole with the chimney stack and the hearth's
    lintel inside, the other walls broken to 1–3 m, an empty door and window, ivy over the gable, moss, rubble, an elder
    bush grown up inside."""
    objs = []
    L, W, t = 8.0, 5.5, .6
    gE = gable_top(W, 3.0, 2.9, 0)
    tops = {'E': gE, 'S': jag(lambda x: 2.6 - .25 * x, .45, 31, step=.8, floor=.7), 'N': jag(lambda x: 1.2 + .35 * x, .5, 33, step=.8, floor=.8),
            'W': jag(lambda x: 1.6 + .3 * math.sin(x), .5, 35, step=.8, floor=.9)}
    holes = {'S': [('rect', -1.0, .95, 0, 2.0), ('rect', 1.8, .85, .95, 2.0)], 'E': [('rect', 0, 1.3, 0, 1.1)]}
    ws = rect_walls(L, W, t, tops, tops, holes, per={'E': {'xbreaks': (W / 2,), 'back': True}}, dx=.6, dz=.7, rough=.05, seed=91, tint=GR, back=True)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .5, var=.15, seed=91 + k, lichen=.5, moss=1.2, mz=1.2, mossc=MOSS); objs.append(o)
        for h in hs:
            if side == 'S': objs.append(pbox(M, h['uc'], h['top'] + .16, .3, h['w'] + .5, .3, t + .02, GR3, 'lintel'))
    # the hearth: inside the east gable (a dark recess under a granite lintel), the stack on the apex
    objs.append(K.box((L / 2 - t / 2 + .05, 0, .55), (t * .55, 1.3, 1.1), '#2a2622', 'hearth'))
    objs.append(stone(K.box((L / 2 - t - .1, 0, 1.25), (.45, 1.9, .32), GR3, 'mantel'), GR3, .3, seed=97, lichen=.4))
    objs += chimney(L / 2 - t / 2, 0, 5.4, 6.7, .85, 1.25, pots=0, seed=98)
    objs += [stone(o, GR3, .2, seed=99, lichen=.6, moss=.5) for o in coping(L / 2 - t / 2, W, 3.0, 2.9, t, 0, kneel=True)]
    # ivy over the gable's outer face and a corner
    for (x, y, z, r, sc) in ((L / 2 + .12, -1.2, 2.6, 1.3, (.25, 1.0, 1.6)), (L / 2 + .1, 1.4, 1.2, 1.1, (.25, 1.0, 1.1)), (L / 2 - 1.0, -W / 2 - .1, 1.0, .9, (1.0, .25, 1.0))):
        o = blob((x, y, z), r, IVY, scale=sc, sub=3, rough=.35, nscale=2.5, seed=int(z * 10))
        K.tint_by(o, lambda co, n: clamp3([c * (.75 + .4 * max(0., n.z) + .15 * N3(co.x * 4, co.y * 4, co.z * 4)) for c in C(IVY)])); objs.append(o)
    # an elder bush inside, rubble, the fallen lintel
    o = blob((-1.6, .8, 1.3), 1.2, '#4b6332', scale=(1.1, 1.0, 1.0), sub=3, rough=.3, nscale=2.0, seed=93)
    K.tint_by(o, lambda co, n: clamp3([c * (.75 + .4 * max(0., n.z)) for c in C('#4b6332')])); objs.append(o)
    objs.append(K.cylinder((-1.6, .8, 0), .1, .6, OAK, seg=5, name='stem'))
    objs += heap((-2.6, -1.2), 1.3, GR, seed=94, stones=3)
    objs += heap((1.2, 1.4), 1.1, GR, seed=95, stones=2)
    b = obox((.6, -1.3, .18), (Vector((1, .3, 0)).normalized(), Vector((-.3, 1, 0)).normalized(), Vector((0, 0, 1))), (1.6, .35, .3), GR3, 'flintel')
    objs.append(stone(b, GR3, .3, seed=96, lichen=.5))
    return objs


# ================================================================== farm and village
def longere():
    """A Breton longère, 16 × 6.5 m: granite rubble walls, a storey and a half under a steep slate roof between parapet
    gables with copings and kneelers, two granite dormers rising from the façade (lucarnes passantes), chimney stacks on
    both gables, blue shutters, a plank door in a granite surround with a fanlight, a stone bench, hydrangeas."""
    objs = []
    L, W, t, ze = 16.0, 6.5, .6, 3.6
    rise = (W / 2) * math.tan(math.radians(50)); slope = rise / (W / 2); lift = .25
    g = gable_top(W, ze, rise, lift)
    holes = {'S': [('rect', -1.8, 1.05, 0, 2.15), ('rect', -5.2, 1.0, 1.0, 2.3), ('rect', 1.6, 1.0, 1.0, 2.3), ('rect', 5.0, 1.0, 1.0, 2.3), ('rect', 7.0, .6, 1.2, 1.9)],
             'N': [('rect', -3.5, .9, 0, 2.0), ('rect', 2.0, .7, 1.2, 2.1), ('rect', 5.4, .7, 1.2, 2.1)],
             'W': [('rect', 0, .6, 4.4, 5.2)], 'E': [('rect', 1.0, .5, 4.2, 4.9)]}
    ws = rect_walls(L, W, t, ze, g, holes, per={'E': {'xbreaks': (W / 2,)}, 'W': {'xbreaks': (W / 2,)}}, dx=.85, dz=.8, rough=.04, seed=101, tint=GR, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .45, var=.14, seed=101 + k, lichen=.3, moss=.4, mz=.6); objs.append(o)
        for h in hs:
            if h['z0'] == 0: objs += door(M, h, t, leaf=BLUE if side == 'S' else OAK2, transom=side == 'S')
            else: objs += window(M, h, t, shutters=BLUE if h['w'] > .65 else None, bars=LIME if h['w'] > .65 else None)
    objs += quoins(-L / 2, L / 2, -W / 2, W / 2, 0, ze, tint=GR3, h=.45, big=.55, small=.35, proud=.03)
    dx_ = [(-5.2, 61), (1.6, 62)]
    objs += gable_roof(L, W, ze, rise, ox=-.32, oy=.32, courses=8, seed=103, moss=.3, ridge=TERRA,
                       cuts=[(-1, x - .85, x + .85, .42) for x, _ in dx_])
    for x, sd in dx_:
        dm = dormer(x, W, ze, slope, w=1.7, hfront=1.75, ped=.7, t=.4, tint=GR3, shutters=None, seed=sd)
        for o in dm:
            if o.name.startswith(('dfront', 'droof', 'cheek')): o['keep'] = True
        objs += dm
    for x in (-L / 2 + t / 2, L / 2 - t / 2):
        objs += [stone(o, GR3, .2, seed=104, lichen=.4) for o in coping(x, W, ze, rise, t, lift)]
        ch = chimney(x, 0, ze + rise - .2, ze + rise + 1.5, .75, 1.3, pots=2, seed=int(x * 3) + 50)
        ch[0]['keep'] = True; objs += ch
    # the bench by the door, hydrangeas, a mounting stone
    objs.append(stone(K.box((-3.4, -W / 2 - .3, .45), (1.6, .45, .12), GR3, 'bench'), GR3, .2, seed=105))
    for x in (-4.0, -2.8): objs.append(K.box((x, -W / 2 - .3, .2), (.25, .4, .4), GR2, 'bleg'))
    for x, y, col in ((-.2, -W / 2 - .7, '#6f86c2'), (3.3, -W / 2 - .7, '#c47fa6'), (-6.8, -W / 2 - .6, '#6f86c2')):
        o = blob((x, y, .5), .75, '#4c6a36', scale=(1.1, .8, .75), sub=2, rough=.3, nscale=2.4, seed=int(x * 7))
        fc = C(col); lc = C('#4c6a36')
        K.tint_by(o, lambda co, n, fc=fc, lc=lc: clamp3([(fc[i] if N3(co.x * 3, co.y * 3, co.z * 3) > -.05 and n.z > -.2 else lc[i]) * (.8 + .3 * max(0., n.z)) for i in range(3)]))
        objs.append(o)
    return objs


def farmbarn():
    """A farm barn, 14 × 9 m: granite rubble, a big cart door under a segmental granite arch on −Y (one plank leaf
    swung open on the dark inside), a loft door in the east gable with its hoist beam, a slate roof with a patch of
    rusty corrugated iron, an open cart shed lean-to on the west end with a corrugated roof."""
    objs = []
    L, W, t, ze = 14.0, 9.0, .65, 4.6
    rise = (W / 2) * math.tan(math.radians(38))
    g = gable_top(W, ze, rise, -.12)
    holes = {'S': [('arch', .5, 3.6, 0, 3.4, 0, 10, .7), ('rect', -4.5, .5, 2.4, 3.0), ('rect', 4.8, .9, 0, 2.0)],
             'N': [('rect', -2.0, .18, 1.5, 2.6), ('rect', 2.5, .18, 1.5, 2.6)], 'E': [('rect', 0, 1.2, 4.9, 6.4)], 'W': []}
    ws = rect_walls(L, W, t, ze, g, holes, per={'E': {'xbreaks': (W / 2,)}, 'W': {'xbreaks': (W / 2,)}}, dx=1.0, dz=1.0, rough=.05, seed=111, tint=GR, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .45, var=.15, seed=111 + k, lichen=.35, moss=.5, mz=.7); objs.append(o)
        for h in hs:
            if h['arc'] is not None:
                objs += ring(M, h, width=.38, tints=(GR3, GR)); objs += jambs(M, h['uc'], h['w'], 0, h['zs'], GR3)
                # the dark inside, one leaf shut in the opening, the other swung open against the wall
                objs.append(K.box((.5, -W / 2 + t + 1.0, 2.0), (4.4, 1.6, 4.0), DARK, 'inside'))
                lf = fill(M, dict(h, a=h['a'], b=h['uc'], xs=[x for x in h['xs'] if x <= h['uc'] + 1e-6]), t * .45, .1, OAK3, 'leaf')
                tint_faces(lf, lambda co, n: clamp3([c * (1 + ((int((co.x + 50) / .22) * 7919) % 11 - 5) * .025) for c in C(OAK3)])); objs.append(lf)
                ol = K.box((.5 + 1.8 + .25, -W / 2 - .95, 1.6), (.1, 1.8, 3.2), OAK3, 'openleaf')
                tint_faces(ol, lambda co, n: clamp3([c * (1 + ((int((co.y + 50) / .22) * 7919) % 11 - 5) * .025) for c in C(OAK3)])); objs.append(ol)
            elif h['z0'] == 0: objs += door(M, h, t, leaf=OAK2)
            elif h['w'] > 1: objs += door(M, h, t, leaf=OAK3, step=False)
            else: objs += window(M, h, t, bars=None, jamb=False, glass=DARK)
    objs.append(K.beam((L / 2 - .3, 0, 6.9), (L / 2 + 1.0, 0, 6.9), .22, .22, OAK, 'hoist'))
    objs.append(K.beam((L / 2 + .85, 0, 6.8), (L / 2 + .85, 0, 5.6), .03, .03, '#8a7a5a', 'rope'))
    objs += quoins(-L / 2, L / 2, -W / 2, W / 2, 0, ze, tint=GR3, h=.5, big=.6, small=.38, proud=.03)
    objs += gable_roof(L, W, ze, rise, ox=.35, oy=.4, courses=7, seed=113, moss=.5)
    # the corrugated patch on the front slope
    def corrugated(x0, x1, ya, za, yb, zb, tint, n=None, name='tin'):
        P, F = [], []
        steps = n or max(4, int((x1 - x0) / .08))
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i / steps; dz = .025 * math.sin(i * math.pi / 2)
            P += [(x, ya, za + dz), (x, yb, zb + dz)]
        for i in range(steps):
            F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        o = K.from_pydata(P, F, tint, name)
        def rust(co, nn):
            r = max(0., N3(co.x * .8, co.y * .8, co.z * .8) + .2)
            return clamp3(mix(tint, '#5a3424', min(.6, r)))
        K.tint_by(o, rust)
        return o
    sl = rise / (W / 2)
    y0, y1 = -W / 2 - .2, -W / 2 + 2.6
    objs.append(corrugated(1.6, 4.4, y0, ze + .15 - .2 * sl, y1, ze + .15 + 2.6 * sl, '#8a5a3a'))
    # the lean-to: rubble back and end walls, a post at the open corner, the corrugated roof falling to the west
    LX = 3.5
    ML = Flat((-L / 2 - LX, W / 2 - .5), 0)   # (its back wall along +Y, seen from the yard: face −Y — inside)
    o = wall(Flat((-L / 2, W / 2 - .05), math.pi), 0, LX, 0, lambda x, xm: 3.5 - (x / LX) * 1.2, .5, dx=1.0, dz=1.0, rough=.05, seed=114, tint=GR, back=True)
    stone(o, GR, .45, seed=114, lichen=.3, moss=.6); objs.append(o)
    o = wall(Flat((-L / 2 - LX, W / 2 - .05), -math.pi / 2), 0, W - 2.5, 0, 2.3, .5, dx=1.0, dz=1.0, rough=.05, seed=115, tint=GR, back=True)
    stone(o, GR, .45, seed=115, lichen=.3, moss=.6); objs.append(o)
    objs.append(K.box((-L / 2 - LX + .2, -W / 2 + .4, 1.15), (.2, .2, 2.3), OAK, 'post'))
    objs.append(K.box((-L / 2 - LX + .2, 0, 2.38), (.22, W, .2), OAK, 'plate'))
    objs.append(corrugated(-L / 2 + .05, -L / 2 - LX - .3, -W / 2 - .1, 0, W / 2 + .1, 0, '#7d5236', n=2, name='tin'))
    tin = objs[-1]
    for v in tin.data.vertices:
        f = (-L / 2 + .05 - v.co.x) / (LX + .35); v.co.z = 3.75 - 1.35 * f
    P2, F2 = [], []
    steps = int(W / .09)
    for i in range(steps + 1):
        y = -W / 2 - .1 + (W + .2) * i / steps; dz = .025 * math.sin(i * math.pi / 2)
        P2 += [(-L / 2 + .05, y, 3.75 + dz), (-L / 2 - LX - .3, y, 2.4 + dz)]
    for i in range(steps): F2.append((2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i))
    bpy.data.objects.remove(tin); objs.pop()
    o = K.from_pydata(P2, F2, '#7d5236', 'tin')
    K.tint_by(o, lambda co, nn: clamp3(mix('#7d5236', '#4a2c20', min(.6, max(0., N3(co.x * .7, co.y * .7, co.z) + .2)))))
    objs.append(o)
    objs.append(K.box((-L / 2 - 1.6, -1.0, .45), (2.2, 1.2, .9), '#c2a35a', 'hay'))
    return objs


def fieldbarn():
    """A small stone field barn, 7 × 5 m: rubble walls, a plank door under a granite lintel, a slit, a mossy slate
    roof with plain verges."""
    objs = []
    L, W, t, ze = 7.0, 5.0, .55, 2.8
    rise = (W / 2) * math.tan(math.radians(42))
    g = gable_top(W, ze, rise, -.12)
    holes = {'S': [('rect', -.8, 1.3, 0, 2.05)], 'E': [('rect', 0, .18, 2.9, 3.6)], 'N': [('rect', 1.5, .18, 1.3, 2.1)]}
    ws = rect_walls(L, W, t, ze, g, holes, per={'E': {'xbreaks': (W / 2,)}, 'W': {'xbreaks': (W / 2,)}}, dx=.9, dz=.9, rough=.05, seed=121, tint=GR, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, GR, .45, var=.16, seed=121 + k, lichen=.4, moss=.6, mz=.7); objs.append(o)
        for h in hs:
            if h['z0'] == 0: objs += door(M, h, t, leaf=OAK3, jamb=False)
            else: objs.append(pbox(M, h['uc'], (h['z0'] + h['top']) / 2, t * .7, h['w'], h['top'] - h['z0'], .05, DARK, 'slit'))
    objs += quoins(-L / 2, L / 2, -W / 2, W / 2, 0, ze, tint=GR3, h=.5, big=.55, small=.35, proud=.03)
    objs += gable_roof(L, W, ze, rise, ox=.3, oy=.3, courses=6, seed=123, moss=.8)
    for x in (-L / 2 - .3, L / 2 + .3):
        for s in (-1, 1):
            objs.append(K.beam((x, s * (W / 2 + .3), ze - .3 * rise / (W / 2) + .02), (x, 0, ze + rise + .02), .08, .2, OAK, 'verge'))
    return objs


def lavoir():
    """A village lavoir, 6 × 4 m: a granite-kerbed basin of dark water (its surface below the rim), sloped washing
    stones along three sides, a rubble back wall carrying a lean-to slate roof that falls to timber posts on stone pads
    at the front; the spring's spout in the back wall."""
    objs = []
    L, D = 6.0, 4.0
    bx, by = 4.6, 2.4; byc = -.35          # the basin (inside), its centre
    for (c, s) in (((0, byc - by / 2 - .2), (bx + .8, .4, .55)), ((0, byc + by / 2 + .2), (bx + .8, .4, .55)), ((-bx / 2 - .2, byc), (.4, by, .55)), ((bx / 2 + .2, byc), (.4, by, .55))):
        objs.append(stone(gbox((c[0], c[1], .275), s, GR3, res=.7, jit=.015, seed=int(c[0] * 9)), GR3, .4, seed=int(c[1] * 9), lichen=.3, moss=.6, mz=.6))
    o = K.box((0, byc, .2), (bx, by, .4), WATER, 'water'); objs.append(o)
    objs.append(K.box((0, byc, .41), (bx, by, .02), '#1b2a36', 'water2'))
    # the washing stones: slabs leaning in toward the water along the front and the ends
    for k in range(6):
        x = -bx / 2 + .4 + k * (bx - .8) / 5
        a = Vector((x, byc - by / 2 - .4, .8)); b = Vector((x, byc - by / 2 + .25, .5))
        o = K.beam(tuple(a), tuple(b), .72, .14, GR3, 'washstone'); stone(o, GR, .3, seed=130 + k, lichen=.2); objs.append(o)
    for s in (-1, 1):
        for k in range(2):
            y = byc - .5 + k * 1.0
            o = K.beam((s * (bx / 2 + .4), y, .8), (s * (bx / 2 - .25), y, .5), .9, .14, GR3, 'washstone'); stone(o, GR, .3, seed=140 + k + s, lichen=.2); objs.append(o)
    # the back wall, the posts on their pads, the roof
    o = wall(Flat((L / 2, D / 2), math.pi), 0, L, 0, 3.0, .5, [], dx=.8, dz=.8, rough=.05, seed=131, tint=GR, back=True)
    stone(o, GR, .45, seed=131, lichen=.35, moss=.6); objs.append(o)
    objs.append(stone(K.box((0, D / 2 - .7, 1.0), (.5, .4, .3), GR3, 'spoutstone'), GR3, .3, seed=132))
    objs.append(tube((0, D / 2 - .85, 1.0), (0, D / 2 - 1.15, .95), .05, .04, BRONZE, seg=6, name='spout'))
    objs.append(K.beam((0, D / 2 - 1.15, .95), (0, D / 2 - 1.2, .43), .04, .04, '#9fb4c0', 'trickle'))
    zf, zb = 2.05, 2.95
    for x in (-L / 2 + .3, 0, L / 2 - .3):
        objs.append(stone(K.box((x, -D / 2 + .2, .12), (.4, .4, .24), GR3, 'pad'), GR3, .2, seed=133))
        objs.append(K.box((x, -D / 2 + .2, .24 + (zf - .24) / 2), (.2, .2, zf - .24), OAK, 'post'))
    objs.append(K.box((0, -D / 2 + .2, zf + .08), (L + .2, .22, .18), OAK, 'plate'))
    for x in (-L / 2 + .3, -1.5, 0, 1.5, L / 2 - .3):
        objs.append(K.beam((x, -D / 2 + .1, zf + .02), (x, D / 2 - .25, zb - .17), .12, .14, OAK2, 'rafter'))
    rnd = random.Random(134)
    n = 6
    for k in range(n):
        f0, f1 = k / n, min(1., (k + 1) / n + .04)
        ya, za = -D / 2 - .55 + (D + .3) * f0, zf + .14 + (zb - zf + .15) * f0 + (.03 if k else 0)
        yb, zb_ = -D / 2 - .55 + (D + .3) * f1, zf + .14 + (zb - zf + .15) * f1
        P = [(-L / 2 - .35, ya, za), (L / 2 + .35, ya, za), (L / 2 + .35, yb, zb_), (-L / 2 - .35, yb, zb_)]
        col = tuple(c * (1 + rnd.uniform(-.07, .07)) for c in C(SLATE))
        o = hexa([(x, y, z - .1) for x, y, z in P] + P, col, 'slates'); stone(o, col, 0, var=.05, seed=135 + k, moss=.5, mz=.01, north=0); K.trim(o, 'slate'); objs.append(o)
    objs.append(K.box((-1.2, byc - by / 2 - .7, .3), (.55, .4, .3), '#8a7350', 'basket'))
    return objs


def oven():
    """A bread oven (four à pain): a rubble dome (2.8 m across, ~2.2 m) on its stone base, turfed over the top, its
    granite mouth on −Y under a small slate-roofed shelter on low side walls and two posts."""
    objs = []
    oy = .9
    o = gbox((0, oy, .4), (3.2, 3.2, .8), GR, res=.55, jit=.05, seed=141); stone(o, GR, .45, seed=141, lichen=.3, moss=.7, mz=.5); objs.append(o)
    d = blob((0, oy, .78), 1.42, GR, scale=(1, 1, 1.0), sub=4, rough=.06, nscale=2.2, seed=142, flatten=.78)
    def turf(co, n):
        c = list(C(GR)); v = N3(co.x * 2, co.y * 2, co.z * 2) * .12
        c = [x * (1 + v) for x in c]
        g = max(0., (co.z - 1.45) * 2.2 + N3(co.x * 1.5, co.y * 1.5, co.z * 1.5) * .6)
        return clamp3(mix(c, '#62783c', min(.9, g)))
    K.tint_by(d, turf); K.dirt(d, .5); K.trim(d, 'granite'); objs.append(d)
    # the mouth: a granite frame and arch stone on the dome's front, the iron door
    objs.append(stone(K.box((0, oy - 1.3, 1.25), (1.2, .5, .95), GR3, 'mouth'), GR3, .3, seed=143))
    objs.append(stone(K.beam((-.65, oy - 1.45, 1.75), (.65, oy - 1.45, 1.75), .55, .3, GR3, 'arch'), GR3, .3, seed=144))
    objs.append(K.box((0, oy - 1.56, 1.15), (.55, .05, .45), IRON, 'odoor'))
    objs.append(K.box((0, oy - 1.6, 1.15), (.1, .05, .06), '#5a5a5a', 'handle'))
    # the shelter: low side walls, posts, a gable roof (ridge along Y)
    sy0, sy1 = oy - 1.55, oy - 3.4
    for s in (-1, 1):
        objs.append(stone(gbox((s * 1.25, (sy0 + sy1) / 2, .5), (.4, sy0 - sy1, 1.0), GR, res=.6, jit=.04, seed=145 + s), GR, .45, seed=145 + s, lichen=.3, moss=.6))
        objs.append(K.box((s * 1.25, sy1 + .2, 1.0 + .45), (.18, .18, .9), OAK, 'post'))
        objs.append(K.box((s * 1.25, (sy0 + sy1) / 2 - .1, 1.95), (.2, sy0 - sy1 + .4, .16), OAK, 'plate'))
    roof = gable_roof(sy0 - sy1 + .6, 2.5, 2.0, .8, ox=.0, oy=.25, courses=4, seed=146, moss=.5)
    xform(roof, rotz(math.pi / 2, (0, (sy0 + sy1) / 2 - .1, 0)))
    objs += roof
    objs.append(K.box((-.7, sy1 + .5, .2), (.6, .9, .4), '#7a6248', 'faggots'))
    objs.append(K.beam((.5, sy1 + .2, .05), (.9, sy1 + 1.8, 1.35), .05, .05, OAK3, 'peel'))
    return objs


def calvaire():
    """A granite wayside cross (calvaire), 3.5 m: two steps, a socle, an octagonal shaft, the cross with a little
    crucified figure in relief on its front (−Y)."""
    objs = []
    for k, (w, h) in enumerate(((1.7, .3), (1.15, .3))):
        o = gbox((0, 0, k * .3 + h / 2), (w, w, h), GR, res=.6, jit=.02, seed=150 + k); stone(o, GR, .35, seed=150 + k, lichen=.6, moss=.6, mz=.5); objs.append(o)
    o = K.box((0, 0, .6 + .35), (.6, .6, .7), GR3, 'socle'); K.bevel(o, .04); stone(o, GR3, .3, seed=152, lichen=.6); objs.append(o)
    objs.append(stone(lathe((0, 0, 0), [(.17, 1.3), (.16, 1.4), (.13, 2.95), (.15, 3.0)], GR3, seg=8, phase=math.pi / 8, name='shaft'), GR3, .3, seed=153, lichen=.5))
    o = K.box((0, 0, 3.0 + .25), (.17, .15, .55), GR3, 'up'); stone(o, GR3, .2, seed=154, lichen=.4); objs.append(o)
    o = K.box((0, 0, 3.27), (.95, .15, .16), GR3, 'arms'); stone(o, GR3, .2, seed=155, lichen=.4); objs.append(o)
    for o in objs[-2:]: o['keep'] = True
    for s in (-1, 1): objs.append(K.box((s * .45, 0, 3.27), (.08, .17, .22), GR3, 'fleur'))
    objs.append(K.box((0, 0, 3.55), (.22, .17, .08), GR3, 'cap'))
    fy = -.1
    objs.append(K.box((0, fy, 3.14), (.08, .06, .32), GR2, 'body'))
    objs.append(K.box((0, fy, 3.32), (.5, .05, .05), GR2, 'farms'))
    objs.append(K.box((0, fy, 3.36), (.08, .06, .08), GR2, 'head'))
    return objs


def barrel(c, h=1.0, r=.36, lying=False, yaw=0., tint=OAK3, seg=12):
    """A cask: staves bulging, dark iron hoops (sharp, per face); stood up or lying along its local X."""
    prof = [(r * .82, 0), (r * .92, h * .12), (r, h * .3), (r * 1.03, h * .5), (r, h * .7), (r * .92, h * .88), (r * .82, h)]
    o = lathe((0, 0, 0), prof, tint, seg=seg, name='barrel')
    bpy_bottom = None
    def tf(co, n):
        z = co.z / h
        hoop = (.06 < z < .14) or (.24 < z < .33) or (.67 < z < .76) or (.86 < z < .94)
        if n.z > .9: return clamp3(mix(tint, '#2a2119', .3))
        k = int((math.atan2(co.y, co.x) + 3.2) / (6.3 / seg))
        return clamp3([x * (1 + ((k * 31) % 7 - 3) * .03) for x in (C(IRON) if hoop else C(tint))])
    tint_faces(o, tf)
    M = Matrix.Identity(4)
    if lying: M = Matrix.Translation(Vector((-h / 2, 0, r * 1.03))) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation(Vector((0, 0, 0)))
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z') @ M
    if lying:
        M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation(Vector((-h / 2, 0, r * 1.03))) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    o.data.transform(M)
    return o


def planks(c, s, tint, along=0, w=.22, var=.06, name='boards'):
    """A boarded panel (a gbox) with each board its own tone (sharp per-face colour); along: the axis the boards run
    across (0: x — vertical boards side by side along x)."""
    res = [s[0], s[1], s[2]]; res[along] = w
    o = gbox(c, s, tint, res=99, name=name)
    o.data.vertices.foreach_get
    bpy.data.objects.remove(o)
    n = [1, 1, 1]; n[along] = max(1, round(s[along] / w))
    idx, vl, F = {}, [], []
    def V(p):
        k = tuple(round(x, 5) for x in p)
        if k not in idx: idx[k] = len(vl); vl.append(p)
        return idx[k]
    for ax, (b_, c_) in enumerate(((1, 2), (2, 0), (0, 1))):
        for sg in (-1, 1):
            for i in range(n[b_]):
                for j in range(n[c_]):
                    def P(ii, jj):
                        p = [0., 0., 0.]; p[ax] = sg * .5; p[b_] = -.5 + ii / n[b_]; p[c_] = -.5 + jj / n[c_]
                        return V(tuple(c[k] + p[k] * s[k] for k in range(3)))
                    q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                    F.append(q if sg > 0 else q[::-1])
    o = K.from_pydata(vl, F, tint, name)
    b = C(tint)
    def tf(co, nn):
        k = int(math.floor((co[along] - c[along] + s[along] / 2) / w + .5 * (abs(nn[along]) > .5)))
        f = 1 + (((k * 7919) % 13) - 6) / 6 * var
        return clamp3([x * f for x in b])
    tint_faces(o, tf)
    K.trim(o, 'timber')
    return o


def ciderpress():
    """A cider press shed, 6 × 4 m: an oak frame open to the front (−Y), boarded sides and back, a slate roof; inside
    the great screw press (the bed, the cheese of pomace in straw, two uprights, the head beam, the wooden screw and its
    bar); casks outside — three lying on a cradle with one on top, two stood up, a heap of apples in a crate."""
    objs = []
    L, D, ze = 6.0, 4.0, 2.7
    rise = 1.4
    for x in (-L / 2, 0, L / 2):
        for y in (-D / 2, D / 2):
            objs.append(K.box((x, y, ze / 2), (.22, .22, ze), OAK, 'post'))
            objs.append(K.box((x, y, .1), (.4, .4, .2), GR3, 'pad'))
    for y in (-D / 2, D / 2): objs.append(K.box((0, y, ze), (L + .3, .24, .24), OAK, 'plate'))
    for x in (-L / 2, L / 2): objs.append(K.box((x, 0, ze), (.24, D + .2, .24), OAK, 'tie'))
    for x in (-L / 2, 0, L / 2): objs.append(K.box((x, 0, ze + .5), (.14, .14, 1.0), OAK, 'kingpost'))
    objs.append(planks((0, D / 2 + .06, ze / 2 + .2), (L, .05, ze - .2), '#5b4a3a', along=0))
    for x in (-L / 2 - .06, L / 2 + .06):
        objs.append(planks((x, 0, ze / 2 + .2), (.05, D, ze - .2), '#5b4a3a', along=1))
        objs.append(K.from_pydata([(x, -D / 2, ze), (x, D / 2, ze), (x, 0, ze + rise)], [(0, 1, 2) if x > 0 else (2, 1, 0)], '#5b4a3a', 'gablebd'))
    objs += gable_roof(L, D, ze + .1, rise, ox=.35, oy=.35, courses=5, seed=161, moss=.5)
    objs.append(K.box((0, 0, .03), (L, D, .06), '#6e6252', 'floor'))
    # the press
    objs.append(K.box((0, .3, .35), (2.3, 2.3, .5), OAK2, 'bed'))
    objs.append(K.box((0, .3, .62), (2.3, 2.3, .06), '#3e3226', 'lip'))
    cake = K.box((0, .3, .95), (1.5, 1.5, .6), '#8a6a3a', 'cheese')
    tint_faces(cake, lambda co, n: clamp3(mix('#7a5530', '#c9ad62', .7 if (int(co.z * 18) % 3 == 0 and abs(n.z) < .5) else .0)))
    objs.append(cake)
    objs.append(K.box((0, .3, 1.32), (1.4, 1.4, .14), OAK3, 'board'))
    for x in (-.55, .55): objs.append(K.box((x, .3, 1.5), (.22, 1.4, .22), OAK3, 'block'))
    for x in (-1.0, 1.0): objs.append(K.box((x, .3, 1.45), (.32, .32, 2.1), OAK, 'upright'))
    objs.append(K.box((0, .3, 2.45), (2.6, .5, .45), OAK, 'head'))
    prof = []
    for k in range(10):
        z = 1.62 + k * .1; prof += [(.15, z), (.12, z + .05)]
    objs.append(lathe((0, .3, 0), prof + [(.15, 2.62), (.15, 2.9), (0, 2.92)], OAK3, seg=10, name='screw'))
    objs.append(K.box((0, .3, 1.75), (.5, .5, .25), OAK2, 'nut'))
    objs.append(K.beam((-.1, .3, 1.75), (1.8, -1.9, 1.75), .1, .1, OAK3, 'lever'))
    objs.append(K.box((0, .3 - 1.25, .2), (.6, .3, .3), '#3e3226', 'spout'))
    objs.append(barrel((.0, -1.5, 0), .6, .3, tint='#6b5640'))
    # casks outside, to the right
    for y in (-D / 2 - 1.0, -D / 2 - .1):
        pass
    for x in (L / 2 + .9,):
        for k, y in enumerate((-1.25, -.45, .35)):
            objs.append(barrel((x, y, .16), 1.1, .36, lying=True, yaw=0, tint=OAK3))
        objs.append(barrel((x, -.85, .16 + .62), 1.1, .36, lying=True, tint=OAK3))
        for y in (-1.65, 1.15): pass
        objs.append(K.box((x, -.45, .08), (1.0, 2.6, .16), OAK, 'cradle'))
    objs.append(barrel((-L / 2 - .2, -D / 2 - .8, 0), 1.0, .34, tint=OAK3))
    objs.append(barrel((-L / 2 + .55, -D / 2 - .9, 0), 1.0, .34, tint=OAK3))
    objs.append(K.box((1.6, -D / 2 - .7, .2), (.7, .5, .4), '#8a6a45', 'crate'))
    a = blob((1.6, -D / 2 - .7, .42), .3, '#a8352a', scale=(1.0, .7, .4), sub=2, rough=.4, nscale=6, seed=162)
    K.tint_by(a, lambda co, n: C('#a8352a') if N3(co.x * 9, co.y * 9, co.z * 9) > 0 else C('#9aa83a')); objs.append(a)
    return objs


def chateau():
    """A small wine château, 18 × 10 m: two storeys of lime-wash over a granite plinth with dressed quoins, window
    surrounds, a string course and a cornice; a steep hipped slate roof with three dormers and two tall chimneys; round
    towers on the two front corners under pointed slate roofs; a perron with two flights to the door and the cellar's
    arched oak door under its landing."""
    objs = []
    L, W, t = 18.0, 10.0, .7
    fl, ze = 1.6, 8.6
    bays = (-5.2, -2.6, 0, 2.6, 5.2)
    holes = {'S': [('rect', x, 1.15, fl + .55, fl + 2.75) if x else ('arch', 0, 1.4, fl, fl + 2.6) for x in bays] + [('rect', x, 1.1, 6.1, 7.9) for x in bays],
             'N': [('rect', x, 1.15, fl + .55, fl + 2.75) for x in bays] + [('rect', x, 1.1, 6.1, 7.9) for x in bays],
             'E': [('rect', y, 1.1, fl + .55, fl + 2.75) for y in (-1.8, 1.8)] + [('rect', y, 1.1, 6.1, 7.9) for y in (-1.8, 1.8)],
             'W': [('rect', y, 1.1, fl + .55, fl + 2.75) for y in (-1.8, 1.8)] + [('rect', y, 1.1, 6.1, 7.9) for y in (-1.8, 1.8)]}
    ws = rect_walls(L, W, t, ze, ze, holes, dx=1.4, dz=1.3, rough=.01, seed=171, tint=LIME, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        wash(o, LIME, .25, seed=171 + k, stain=.2); objs.append(o)
        for h in hs:
            if h['arc'] is not None:
                objs += door(M, h, t, leaf=OAK2, frame=GR3, step=False, transom=False)
            else:
                ob = window(M, h, t, frame=GR3, bars=LIME, shutters='#8fa3a8', jamb=False)
                objs += ob
                for s in (-1, 1):   # (the surround: dressed jambs)
                    objs.append(pbox(M, h['uc'] + s * (h['w'] / 2 + .1), (h['z0'] + h['top']) / 2, .05, .2, h['top'] - h['z0'] + .1, .2, GR3, 'surround'))
    objs.append(stone(gbox((0, 0, .6), (L + .14, W + .14, 1.2), GR2, res=1.2), GR2, .3, seed=172, lichen=.2, moss=.4, mz=.6))
    objs += quoins(-L / 2, L / 2, -W / 2, W / 2, 1.2, ze, tint=GR3, h=.5, big=.65, small=.4, proud=.04, corners=[(-1, 1), (1, 1)])
    for (c, s) in (((0, -W / 2), (L + .2, .3)), ((0, W / 2), (L + .2, .3)), ((-L / 2, 0), (.3, W + .2)), ((L / 2, 0), (.3, W + .2))):
        objs.append(K.box((c[0], c[1], 5.45), (s[0], s[1], .24), GR3, 'string'))
        objs.append(K.box((c[0], c[1], ze + .12), (s[0] + .3 if s[0] > 1 else .6, s[1] + .3 if s[1] > 1 else .6, .3), GR3, 'cornice'))
    objs += hip_roof(L, W, ze + .25, 5.6, over=.5, bands=8, seed=173)
    slope = 5.6 / (W / 2)
    for x in (-2.6, 2.6, 0):
        objs += dormer(x, W, ze + .25, slope, w=1.4, hfront=1.5, ped=.6, t=.3, tint=GR3, setback=.9, seed=174)
    for x in (-5.0, 5.0):
        objs += chimney(x, 1.0, ze + 3.5, ze + 7.2, 1.4, .8, pots=3, tint=GR3, seed=175)
    # the corner towers
    for sx in (-1, 1):
        cx, cy, r = sx * L / 2, -W / 2, 2.3
        Mt = Cyl(r, math.pi / 2, r, cx, cy)
        hs = [h_rect(Mt.u(math.radians(-90 - sx * 30)), .9, fl + .6, fl + 2.4), h_rect(Mt.u(math.radians(-90 - sx * 40)), .8, 6.2, 7.6), h_rect(Mt.u(math.radians(-90 + sx * 60)), .25, 3.2, 4.0)]
        o = wall(Mt, 0, 2 * math.pi * r, 0, ze + .5, .6, hs, dx=.8, dz=1.3, rough=.01, seed=176, tint=LIME, back=False)
        wash(o, LIME, .25, seed=176 + sx, stain=.2); objs.append(o)
        for h in hs: objs += window(Mt, h, .6, frame=GR3, bars=LIME if h['w'] > .5 else None, jamb=False)
        objs.append(stone(lathe((cx, cy, 0), [(r + .1, 0), (r + .1, 1.2), (r, 1.25)], GR2, seg=24, cap=False, name='tplinth'), GR2, .3, seed=177, moss=.4, mz=.6))
        objs.append(lathe((cx, cy, 0), [(r, 5.33), (r + .1, 5.33), (r + .1, 5.57), (r, 5.57)], GR3, seg=24, cap=False, name='tstring'))
        objs.append(lathe((cx, cy, 0), [(r, ze + .3), (r + .2, ze + .4), (r + .25, ze + .7), (r - .3, ze + .7)], GR3, seg=24, cap=False, name='tcornice'))
        objs += cone_roof((cx, cy), r + .05, ze + .7, 6.2, seg=20, courses=6, over=.25, bell=.15)
    # the perron: a landing on a masonry block, two flights, parapets; the cellar's arched door in its face
    py, pw, pd = -W / 2, 3.4, 2.2
    Mp = Flat((-pw / 2, py - pd), 0)
    hc = h_arch(pw / 2, 1.3, 0, .75)
    o = wall(Mp, 0, pw, 0, fl, pd - .02, [hc], dx=.8, dz=.8, rough=.02, seed=178, tint=GR2, back=False)
    stone(o, GR2, .35, seed=178, lichen=.2, moss=.4); objs.append(o)
    objs += door(Mp, hc, .4, leaf=OAK2, frame=GR3, step=False)
    objs.append(K.box((0, py - pd / 2, fl + .06), (pw + .2, pd + .1, .12), GR3, 'landing'))
    for s in (-1, 1):
        for k in range(7):
            z = (k + 1) * fl / 7
            objs.append(K.box((s * (pw / 2 + .32 * (7 - k) - .16), py - pd + .6, z / 2), (.34, 1.2, z), GR3, 'step'))
        objs.append(K.beam((s * (pw / 2 + 2.25), py - pd + .02, .9), (s * (pw / 2 - .1), py - pd + .02, fl + .8), .2, .7, GR3, 'rampant'))
    objs.append(K.box((0, py - pd + .02, fl + .45), (pw - .3, .2, .7), GR3, 'parapet'))
    for s in (-1, 1): objs.append(K.box((s * 1.2, py - pd + .02, fl + .9), (.35, .35, .2), GR3, 'urnbase'))
    return objs


def vines():
    """A 20 m vineyard terrace segment (along +X, tiling end to end): a dry-stone wall 1.3 m on its −Y face (coursed
    stones, each its own size and tone, a cope of stones on edge), the terrace's earth top ~6 m deep, three rows of vines
    on posts and wires, gnarled stocks, the leafy rows and a few dark bunches."""
    objs = []
    L, Dp, H = 20.0, 6.0, 1.3
    y0 = -Dp / 2
    objs.append(K.box((0, .15, H / 2 - .25), (L, Dp - .3, H + .5), '#6e5a44', 'earth'))
    top = gbox((0, .15, H - .01), (L, Dp - .3, .02), '#7a6a4a', res=2.0, name='soil')
    K.tint_by(top, lambda co, n: clamp3(mix('#7a6648', '#6f8a46', max(0., min(1., N3(co.x * .4, co.y * .4, 2) + .3)))))
    objs.append(top)
    rnd = random.Random(181)
    rows = [(.0, .34), (.34, .68), (.68, 1.02)]
    for k, (z0, z1) in enumerate(rows):
        x = -L / 2
        while x < L / 2 - .05:
            w = min(rnd.uniform(.45, .8), L / 2 - x)
            hz = z1 - z0 - .03
            lean = (H - z0) * .06
            o = K.box((x + w / 2, y0 + lean + rnd.uniform(-.03, .03), z0 + hz / 2 + .015), (w - .04, .5, hz), GR, 'drystone')
            f_ = rnd.uniform(.82, 1.12); col = tuple(c * f_ for c in C(rnd.choice((GR, GR2, '#a39e93', '#8e877a'))))
            o['tint'] = list(col); K.trim(o, 'granite'); objs.append(o)
            x += w
    x = -L / 2
    while x < L / 2 - .05:
        w = min(rnd.uniform(.18, .3), L / 2 - x)
        o = K.box((x + w / 2, y0 + .12, 1.02 + .14), (w - .03, .42, .28 + rnd.uniform(-.04, .04)), GR2, 'cope')
        f_ = rnd.uniform(.85, 1.1); o['tint'] = [c * f_ for c in C(GR2)]; objs.append(o)
        x += w
    # the vine rows
    for k, y in enumerate((-1.6, .3, 2.1)):
        for x in (-L / 2 + .1, -5.0, 0., 5.0, L / 2 - .1):
            objs.append(K.box((x, y, H + .8), (.08, .08, 1.6), '#6b5a46', 'vpost'))
        for z in (H + .55, H + 1.15):
            objs.append(K.box((0, y, z), (L, .025, .025), '#4a4a48', 'wire'))
        n = 16
        for i in range(n):
            x = -L / 2 + (i + .5) * L / n + rnd.uniform(-.15, .15)
            objs.append(K.beam((x, y, H), (x + rnd.uniform(-.12, .12), y + rnd.uniform(-.08, .08), H + .55), .09, .09, '#4a3a2a', 'stock'))
        for i in range(8):
            x = -L / 2 + 1.25 + i * 2.5
            o = blob((x, y, H + 1.0), 1.0, '#4f6b2e', scale=(1.55, .42, .5), sub=2, rough=.35, nscale=2.2, seed=k * 10 + i)
            K.tint_by(o, lambda co, n_: clamp3([c * (.7 + .45 * max(0., n_.z) + .12 * N3(co.x * 3, co.y * 3, co.z * 3)) for c in C('#557331')])); objs.append(o)
            for j in range(2):
                gx = x + rnd.uniform(-1.0, 1.0)
                objs.append(K.sphere((gx, y - .34 * (1 if j else -1), H + .62), .09, '#3b2540', sub=1, scale=(1, 1, 1.5), name='grapes'))
    return objs


def rowboat(L=4.2, B=1.45, D=.6, hull='#2f5b7a', inside='#c9bfa6', strake='#e8e2d4', name='boat'):
    """A clinker-ish rowing boat (its keel at z = 0, bow +X): an outer and an inner skin joined at the gunwale, a white
    top strake, two thwarts, a transom."""
    objs = []
    ns = 9
    def half(t):   # t: 0 stern .. 1 bow
        return B / 2 * (math.sin(math.pi * (.18 + .82 * t)) ** .7) * (1 - .35 * t ** 3)
    secs = []
    for i in range(ns + 1):
        t = i / ns; x = -L / 2 + L * t; b = half(t); sh = D + .12 * (t ** 2) + .04 * (1 - t)
        secs.append([(x, -b, sh), (x, -b * .86, sh * .45), (x, -b * .3, .02), (x, 0, 0), (x, b * .3, .02), (x, b * .86, sh * .45), (x, b, sh)])
    m = 7
    V, F = [], []
    for s in secs: V += s
    for s in secs: V += [(x, y * .9, z + .06 if z > .1 else z + .07) for x, y, z in s]
    off = len(V) // 2
    for i in range(ns):
        for j in range(m - 1):
            a, b = i * m + j, (i + 1) * m + j
            F.append((a, b, b + 1, a + 1))
            F.append((off + a + 1, off + b + 1, off + b, off + a))
    for i in range(ns):
        F.append((i * m + m - 1, (i + 1) * m + m - 1, off + (i + 1) * m + m - 1, off + i * m + m - 1))
        F.append((off + i * m, off + (i + 1) * m, (i + 1) * m, i * m))
    F.append(tuple(range(m))[::-1]); F.append(tuple(off + j for j in range(m)))
    F.append(tuple(ns * m + j for j in range(m))); F.append(tuple(off + ns * m + j for j in range(m))[::-1])
    o = K.from_pydata(V, F, hull, name)
    o = outward(o)
    def tf(co, n):
        if n.z > .3 and co.z < D * .9: return C(inside)
        if co.z > D * .8: return C(strake)
        return clamp3([c * (1 + .06 * math.sin(co.z * 40)) for c in C(hull)])
    tint_faces(o, tf); K.trim(o, 'boat')
    objs.append(o)
    for x in (-.4, .6):
        objs.append(K.box((x, 0, D * .72), (.25, half((x + L / 2) / L) * 1.75, .05), inside, 'thwart'))
    return objs


def pontoon():
    """A fishing pontoon, 10 m out along +X: a plank deck (its top at z 0.6) on stringers and paired posts going down
    to z −1.5 (in the water), cross-braced; a bench at the end, cleats, a ladder; a rowing boat tied alongside (−Y)."""
    objs = []
    L, Wd, zt = 10.0, 1.8, .6
    rnd = random.Random(191)
    n = int(L / .2)
    for i in range(n):
        x = -L / 2 + (i + .5) * L / n
        o = K.box((x, 0, zt - .025), (L / n - .025, Wd + rnd.uniform(-.04, .04), .05), '#8a7558', 'plank')
        f_ = rnd.uniform(.85, 1.1); o['tint'] = [c * f_ for c in C('#8a7558')]; K.trim(o, 'deck'); objs.append(o)
    for y in (-.6, .6): objs.append(K.box((0, y, zt - .14), (L, .1, .18), OAK, 'stringer'))
    for x in (-L / 2 + .2, -2.4, .2, 2.7, L / 2 - .2):
        for y in (-Wd / 2 + .05, Wd / 2 - .05):
            objs.append(K.cylinder((x, y, -1.5), .1, 2.05, '#4d4135', seg=6, name='post'))
        objs.append(K.box((x, 0, zt - .22), (.12, Wd + .1, .14), OAK, 'bearer'))
        objs.append(K.beam((x, -Wd / 2 + .05, zt - .3), (x, Wd / 2 - .05, -1.0), .08, .06, OAK, 'brace'))
    for x in (-3.0, 2.0):
        objs.append(K.box((x, -Wd / 2 + .1, zt + .05), (.3, .08, .07), IRON, 'cleat'))
    # the bench at the end
    bx = L / 2 - .7
    objs.append(K.box((bx, .1, zt + .45), (.4, 1.4, .06), OAK3, 'seat'))
    objs.append(K.box((bx + .2, .1, zt + .75), (.05, 1.4, .3), OAK3, 'back'))
    for y in (-.45, .65): objs.append(K.box((bx, y, zt + .22), (.36, .06, .45), OAK, 'bleg'))
    for k in range(4): objs.append(K.box((L / 2 + .02, .5, -.2 + k * .3), (.04, .5, .04), '#9aa0a6', 'rung'))
    for y in (.25, .75): objs.append(K.box((L / 2 + .02, y, -.15), (.04, .04, 1.4), '#9aa0a6', 'rail'))
    b = rowboat()
    xform(b, Matrix.Translation(Vector((-.8, -Wd / 2 - 1.0, -.22))) @ Matrix.Rotation(.04, 4, 'Z'))
    objs += b
    objs.append(K.beam((-3.0, -Wd / 2 + .1, zt + .07), (1.2, -Wd / 2 - 1.0, .35), .03, .03, '#c9b98a', 'rope'))
    for k, x in enumerate((-1.6, -.2)):
        objs.append(K.beam((x, -Wd / 2 - .95 + k * .3, .45), (x + 2.2, -Wd / 2 - 1.1 + k * .3, .5), .05, .04, OAK3, 'oar'))
    return objs


# ================================================================== the coast
def pink_boulder(c, r, scale, seed, sub=3, moss=.5):
    o = blob(c, r, PINK, scale=scale, sub=sub, rough=.22, nscale=.9, seed=seed, flatten=-.3)
    stone(o, mix(PINK, GR, .25), .55, var=.12, seed=seed, lichen=.5, moss=moss, mz=.4, north=.5)
    K.trim(o, 'granite')
    return o


def customs_hut():
    """A customs officers' hut (corps de garde), 4 × 3 m: granite rubble, a slate roof between parapet gables, a
    chimney on the west gable, a door on −Y, a lookout window to the sea (+X); built in among great rounded pink
    granite boulders."""
    objs = []
    L, W, t, ze = 4.0, 3.0, .5, 2.3
    rise = 1.3; lift = .2
    g = gable_top(W, ze, rise, lift)
    holes = {'S': [('rect', -.6, .85, 0, 1.85), ('rect', 1.1, .5, 1.0, 1.6)], 'E': [('rect', -.2, .6, 1.0, 1.65)], 'W': [], 'N': []}
    ws = rect_walls(L, W, t, ze, g, holes, per={'E': {'xbreaks': (W / 2,)}, 'W': {'xbreaks': (W / 2,)}}, dx=.6, dz=.6, rough=.05, seed=201, tint=GR, back=False)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        stone(o, mix(GR, PINK, .3), .5, var=.15, seed=201 + k, lichen=.6, moss=.4, mz=.6); objs.append(o)
        for h in hs:
            if h['z0'] == 0: objs += door(M, h, t, leaf='#3e6b7d', jamb=False)
            else: objs += window(M, h, t, bars=LIME, jamb=False, shutters=None)
    objs += gable_roof(L, W, ze, rise, ox=-.25, oy=.3, courses=4, seed=202, moss=.6)
    for x in (-L / 2 + t / 2, L / 2 - t / 2):
        objs += [stone(o, GR3, .2, seed=203, lichen=.6) for o in coping(x, W, ze, rise, t, lift, kneel=False)]
    objs += chimney(-L / 2 + t / 2, 0, ze + rise - .1, ze + rise + .9, .55, .75, pots=1, seed=204)
    objs.append(pink_boulder((-.6, 3.1, .9), 2.6, (1.35, 1.0, .95), 205, sub=4))
    objs.append(pink_boulder((3.3, .9, .5), 1.7, (1.0, 1.1, .8), 206))
    objs.append(pink_boulder((-3.2, -.4, .3), 1.15, (1.1, .9, .85), 207))
    objs.append(pink_boulder((2.6, 2.9, .9), 1.2, (1.0, 1.0, 1.0), 208))
    return objs


def cabins():
    """A row of six striped beach cabins (each 1.8 × 2.2 m, 2.6 m tall): vertical boards in alternating colours (red,
    blue, green, yellow, teal, orange, each with white), white gable trims, little pitched roofs, doors, raised on
    blocks; a boardwalk along the front (−Y)."""
    objs = []
    cols = ['#b8342c', '#2f6aa3', '#3f8a55', '#e0b03a', '#2f8f8f', '#d9702e']
    cw, cd, ce, cr = 1.8, 2.2, 2.0, .6
    gap = .4
    x0 = -(6 * cw + 5 * gap) / 2 + cw / 2
    for i, col in enumerate(cols):
        cx = x0 + i * (cw + gap)
        zb = .25
        for x in (cx - cw / 2 + .15, cx + cw / 2 - .15):
            for y in (-cd / 2 + .15, cd / 2 - .15):
                objs.append(K.box((x, y, zb / 2), (.25, .25, zb), GR2, 'block'))
        def stripes(co, n, col=col, cx=cx):
            if abs(n.y) > .5: u = co.x - cx
            else: u = co.y
            k = int(math.floor(u / .2 + 50))
            return C(col) if k % 2 == 0 else C('#f1ede4')
        for (c_, s_, al) in (((cx, -cd / 2 + .03, zb + ce / 2), (cw, .06, ce), 0), ((cx, cd / 2 - .03, zb + ce / 2), (cw, .06, ce), 0),
                             ((cx - cw / 2 + .03, 0, zb + ce / 2), (.06, cd - .12, ce), 1), ((cx + cw / 2 - .03, 0, zb + ce / 2), (.06, cd - .12, ce), 1)):
            p = planks(c_, s_, col, along=al, w=.2)
            tint_faces(p, stripes); K.trim(p, 'none'); objs.append(p)
        objs.append(K.box((cx, 0, zb + .03), (cw, cd, .06), '#6e5c44', 'floor'))
        # the gables (striped too), the roof, the door
        for s in (-1, 1):
            y = s * cd / 2
            V, F = [], []
            n = 9
            for k in range(n):
                xa, xb = cx - cw / 2 + cw * k / n, cx - cw / 2 + cw * (k + 1) / n
                za = zb + ce + cr * (1 - abs(xa - cx) / (cw / 2)); zbb = zb + ce + cr * (1 - abs(xb - cx) / (cw / 2))
                i0 = len(V); V += [(xa, y, zb + ce), (xb, y, zb + ce), (xb, y, zbb), (xa, y, za)]
                F.append((i0, i0 + 1, i0 + 2, i0 + 3) if s < 0 else (i0 + 3, i0 + 2, i0 + 1, i0))
            gb = K.from_pydata(V, F, col, 'gable')
            tint_faces(gb, lambda co, nn, col=col, cx=cx: C(col) if int(math.floor((co.x - cx) / .2 + 50)) % 2 == 0 else C('#f1ede4'))
            objs.append(gb)
            for sx in (-1, 1):
                objs.append(K.beam((cx + sx * (cw / 2 + .12), y + s * .04, zb + ce - .08), (cx, y + s * .04, zb + ce + cr + .06), .06, .14, '#f4f1ea', 'trim'))
        for sx in (-1, 1):
            P = [(cx + sx * (cw / 2 + .15), -cd / 2 - .15, zb + ce - .05), (cx + sx * (cw / 2 + .15), cd / 2 + .15, zb + ce - .05), (cx, cd / 2 + .15, zb + ce + cr + .03), (cx, -cd / 2 - .15, zb + ce + cr + .03)]
            nn = Vector((sx * cr, 0, cw / 2)).normalized()
            objs.append(hexa([tuple(Vector(p) - nn * .06) for p in P] + P, '#5b6670', 'roof'))
        objs.append(K.box((cx, -cd / 2 - .03, zb + .9), (.75, .05, 1.65), mix(col, '#000000', .15), 'door'))
        objs.append(K.box((cx + .25, -cd / 2 - .07, zb + .9), (.05, .04, .12), '#c9b98a', 'latch'))
        objs.append(K.box((cx, -cd / 2 - .45, zb - .05), (.9, .6, .1), '#9a8a6c', 'stepboard'))
    # the boardwalk
    rnd = random.Random(211)
    span = 6 * cw + 5 * gap + 1.0
    nb = int(span / .25)
    for k in range(nb):
        x = -span / 2 + (k + .5) * span / nb
        o = K.box((x, -cd / 2 - 1.15, .08), (span / nb - .04, 1.2, .06), '#a8957a', 'board')
        f_ = rnd.uniform(.85, 1.08); o['tint'] = [c * f_ for c in C('#a8957a')]; K.trim(o, 'deck'); objs.append(o)
    for y in (-cd / 2 - .7, -cd / 2 - 1.6): objs.append(K.box((0, y, .025), (span, .12, .05), '#6e5c44', 'joist'))
    return objs


def fishhut():
    """A fisherman's hut, 4 × 3 m: tarred boards (black-brown), a red door, a small white-framed window, a dark roof;
    lobster pots stacked against it, a coil of net, orange buoys hung on the wall and lying about, an upturned dinghy
    on trestles."""
    objs = []
    L, W, ze, rise = 4.0, 3.0, 2.2, 1.0
    objs.append(K.box((0, 0, .1), (L + .2, W + .2, .2), GR2, 'sill'))
    for (c, s, al) in (((0, -W / 2, ze / 2 + .2), (L, .08, ze - .2), 0), ((0, W / 2, ze / 2 + .2), (L, .08, ze - .2), 0), ((-L / 2, 0, ze / 2 + .2), (.08, W, ze - .2), 1), ((L / 2, 0, ze / 2 + .2), (.08, W, ze - .2), 1)):
        objs.append(planks(c, s, TAR, along=al, w=.2, var=.12))
    for x in (-L / 2, L / 2):
        objs.append(K.from_pydata([(x, -W / 2, ze + .1), (x, W / 2, ze + .1), (x, 0, ze + .1 + rise)], [(0, 1, 2) if x > 0 else (2, 1, 0)], TAR, 'gable'))
    for sx in (-1, 1):
        for sy in (-1, 1): objs.append(K.box((sx * (L / 2 - .02), sy * (W / 2 - .02), ze / 2 + .2), (.14, .14, ze - .2), '#221f1c', 'corner'))
    objs += gable_roof(L, W, ze + .1, rise, ox=.3, oy=.3, courses=4, seed=221, tint='#34373a', ridge='#26282a', moss=.3)
    objs.append(K.box((-.7, -W / 2 - .06, 1.12), (.85, .06, 1.85), '#b3342b', 'door'))
    objs.append(K.box((-.4, -W / 2 - .1, 1.1), (.04, .04, .12), '#c9b98a', 'latch'))
    objs.append(K.box((.9, -W / 2 - .05, 1.5), (.75, .06, .65), '#f1ede4', 'wframe'))
    objs.append(K.box((.9, -W / 2 - .08, 1.5), (.6, .04, .5), GLASS, 'glass'))
    # lobster pots against the east end (slatted boxes with a hooped top)
    k = 0
    for row, n in ((0, 3), (1, 2), (2, 1)):
        for i in range(n):
            x, y, z = L / 2 + .45, -1.0 + i * .72 + row * .36, row * .48
            objs.append(planks((x, y, z + .18), (.55, .65, .36), '#8a6a42', along=1, w=.09, var=.15))
            o = lathe((0, 0, 0), [(.3, 0), (.3, .05), (.22, .18), (.0, .2)], '#5a6a3a', seg=6, name='hoop')
            o.data.transform(Matrix.Translation(Vector((x, y, z + .36))) @ Matrix.Diagonal((1, 1.05, .6, 1)))
            objs.append(o)
    # the net (a coil), buoys on the wall and on the ground
    objs.append(torus((-L / 2 - .7, -.4, .18), .4, .17, '#3e6f5c', seg=14, sides=6, name='net'))
    for (x, y, z) in ((-.1, -W / 2 - .2, 1.9), (.3, -W / 2 - .2, 1.75), (-L / 2 - .4, -1.2, .2), (-L / 2 - 1.1, .5, .2)):
        objs.append(K.sphere((x, y, z), .2, '#e0661f', sub=2, name='buoy'))
    objs.append(K.box((.1, -W / 2 - .05, 2.0), (.8, .04, .04), '#c9b98a', 'line'))
    # the dinghy, upside down on two trestles beside the hut
    d = rowboat(L=3.0, B=1.15, D=.5, hull='#d6d2c4', inside='#8e5b3a', strake='#2f5b7a', name='dinghy')
    xform(d, Matrix.Translation(Vector((-.2, W / 2 + 1.3, 1.15))) @ Matrix.Rotation(math.pi, 4, 'X'))
    objs += d
    for x in (-1.0, .7):
        for s in (-1, 1): objs.append(K.beam((x, W / 2 + 1.3 + s * .45, 0), (x, W / 2 + 1.3, .68), .08, .08, OAK, 'trestle'))
        objs.append(K.box((x, W / 2 + 1.3, .68), (.1, 1.0, .08), OAK, 'trestle'))
    return objs


# ================================================================== the desert
def caravanserai():
    """A desert caravanserai's ruin, 30 × 30 m: sandstone courtyard walls 4–6 m, broken through in places; a tall
    gateway block on −Y with its pointed arch passage (~8 m) and a broken crest; round corner towers, two of them
    fallen to stumps; an arcade of pointed arches with a fragment of its vault along the north side, three on the east;
    the courtyard's octagonal basin; rubble heaps and fallen blocks."""
    objs = []
    S, t = 30.0, 1.3
    def wtop(seed, base, gaps=()):
        def f(x, xm):
            k = math.floor(xm / 1.1)
            z = base + 1.0 * N3(k * .31 + seed, seed, .5) + (random.Random(k * 131 + seed).random() - .5) * .5
            for (a, b, d) in gaps:
                if a < xm < b: z = min(z, d + (random.Random(k * 7 + seed).random()) * .6)
            return max(.4, z)
        return f
    tops = {'S': wtop(1, 5.0, ((3.0, 5.5, .6),)), 'N': wtop(2, 5.4, ((16.0, 19.5, 1.0),)), 'E': wtop(3, 4.8, ((5.0, 7.0, 1.4),)), 'W': wtop(4, 5.2)}
    ws = rect_walls(S, S, t, tops, tops, {}, dx=1.0, dz=1.1, rough=.06, seed=231, tint=SAND, back=True)
    for k, (side, (o, M, hs)) in enumerate(ws.items()):
        if side == 'S':
            bpy.data.objects.remove(o); continue
        strata(o, seed=231 + k, sandline=0, varnish=.25); objs.append(o)
    # the front wall in two parts either side of the gateway
    for (u0, L_) in ((-S / 2 + t, S / 2 - t - 5.0), (5.0, S / 2 - t - 5.0)):
        o = wall(Flat((u0, -S / 2), 0), 0, L_, 0, wtop(5 + int(u0), 5.0, ((2.0, 4.5, .6),) if u0 < 0 else ()), t, dx=1.0, dz=1.1, rough=.06, seed=232, tint=SAND)
        strata(o, seed=232, sandline=0, varnish=.25); objs.append(o)
    # the gateway: a block 10 × 2.6 m, 8.4 m tall, its pointed arch passage through, a recessed frame, a broken crest
    gw, gd, gh = 10.0, 2.6, 8.4
    MG = Flat((-gw / 2, -S / 2 - .9), 0)
    hg = h_arch(gw / 2, 3.8, 0, 4.4, pointed=.35, n=12)
    o = wall(MG, 0, gw, 0, jag(lambda x: gh if x < 7.5 else gh - 1.6, .25, 41, step=.8, floor=4), gd, [hg], dx=.9, dz=1.0, rough=.05, seed=233, tint=SAND2)
    strata(o, seed=233, sandline=0, varnish=.3); objs.append(o)
    objs += [strata(x, seed=234, amt=.3) for x in ring(MG, hg, width=.5, out=.12, depth=.3, tints=(SAND3, SAND))]
    for s in (-1, 1):   # the pishtaq's frame: two pilasters and a lintel band proud of the face
        objs.append(strata(pbox(MG, gw / 2 + s * 2.9, 3.6, -.12, .6, 7.2, .3, SAND3), seed=235, amt=.3))
    objs.append(strata(pbox(MG, gw / 2, 7.35, -.12, 6.4, .5, .3, SAND3), seed=236, amt=.3))
    for k in range(5):
        objs.append(strata(pbox(MG, 1.0 + k * 1.6, gh + .35 - (0 if k < 4 else 1.6), gd / 2, .7, .7, gd * .9, SAND2), seed=237 + k, amt=.3))
    # the corner towers
    rnd = random.Random(238)
    for k, (sx, sy, h) in enumerate(((-1, -1, 7.6), (1, -1, 3.4), (1, 1, 7.2), (-1, 1, 2.6))):
        cx, cy, r = sx * S / 2, sy * S / 2, 2.7
        Mt = Cyl(r, 0, r, cx, cy)
        top = (lambda x, xm, h=h: h) if h > 6 else jag(lambda x, h=h: h + 1.5 * math.sin(x * .4), .8, 240 + k, step=1.1, floor=.8)
        o = wall(Mt, 0, 2 * math.pi * r, 0, top, 1.1, dx=1.0, dz=1.1, rough=.06, seed=239 + k, tint=SAND2, back=True)
        strata(o, seed=239 + k, sandline=0, varnish=.25); objs.append(o)
        if h > 6:
            objs.append(strata(lathe((cx, cy, 0), [(r - .05, h - .5), (r + .2, h - .4), (r + .2, h), (r - 1.1, h)], SAND3, seg=20, cap=False, name='tcrest'), seed=241, amt=.3))
            for j in range(8):
                a = j * math.pi / 4
                objs.append(strata(K.box((cx + math.cos(a) * (r - .3), cy + math.sin(a) * (r - .3), h + .35), (.7, .7, .7), SAND3, 'merlon'), seed=242 + j, amt=.2))
        else:
            objs += heap((cx - sx * 2.6, cy - sy * 2.6), 2.4, SAND2, seed=243 + k, stones=4, sand=True)
            objs += heap((cx + sx * 1.0, cy - sy * 3.4), 1.6, SAND2, seed=250 + k, stones=2, sand=True)
    # the north arcade (pointed arches, a fragment of the vault slab), three on the east
    for (O, ang, L_, n, roof_) in (((-9.0, S / 2 - t - 3.4), 0, 18.0, 6, (0, 3)), ((S / 2 - t - 3.4, -6.0), math.pi / 2, 10.0, 3, (0, 0))):
        M = Flat(O, ang)
        hs = [h_arch(L_ / n * (i + .5), L_ / n - .9, 0, 2.7, pointed=.3, n=8) for i in range(n)]
        o = wall(M, 0, L_, 0, jag(lambda x, L_=L_: 5.0 if x < L_ * .75 else 3.6, .2, 244, step=1.0, floor=3), .9, hs, dx=1.0, dz=1.0, rough=.04, seed=245, tint=SAND)
        strata(o, seed=245, sandline=0, varnish=.15); objs.append(o)
        if roof_[1] > roof_[0]:
            a = M.P(0, 5.0, -.0); b = M.P(L_ * .6, 5.0, -.0)
            o = K.box(((a.x + b.x) / 2, (a.y + b.y) / 2 + 1.7, 5.1), (L_ * .6, 3.6, .4), SAND2, 'vault'); strata(o, seed=246, amt=.3); objs.append(o)
    # the basin, rubble, fallen blocks
    ring_ = []
    for j in range(8):
        a0, a1 = j * math.pi / 4 + math.pi / 8, (j + 1) * math.pi / 4 + math.pi / 8
        objs.append(strata(K.beam((math.cos(a0) * 2.6, 1.5 + math.sin(a0) * 2.6, .4), (math.cos(a1) * 2.6, 1.5 + math.sin(a1) * 2.6, .4), .45, .8 if j % 3 else .4, SAND3, 'basin'), seed=247 + j, amt=.3))
    objs.append(K.cylinder((0, 1.5, 0), 2.5, .12, '#c8ae84', seg=8, name='basinfloor'))
    objs += heap((-3.0, -S / 2 + 1.0), 2.2, SAND, seed=248, stones=4, sand=True)
    objs += heap((S / 2 - 1.0, -9.0), 2.0, SAND, seed=249, stones=3, sand=True)
    objs += heap((2.0, S / 2 - 1.5), 2.4, SAND, seed=251, stones=4, sand=True)
    for k in range(8):
        x, y = rnd.uniform(-12, 12), rnd.uniform(-12, 12)
        s = (rnd.uniform(.7, 1.3), rnd.uniform(.5, .8), rnd.uniform(.4, .6))
        a = rnd.uniform(0, 6.28)
        objs.append(strata(obox((x, y, s[2] / 2 - .05), (Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector((0, 0, 1))), s, SAND2, 'block'), seed=252 + k, amt=.25))
    return objs


def well():
    """A desert well: a round sandstone well head (2.4 m across, 0.9 m), its dark shaft, a timber frame with a pulley,
    rope and bucket; a stone trough beside it."""
    objs = []
    prof = [(1.2, 0), (1.22, .75), (1.3, .8), (1.3, .92), (.95, .92), (.92, .85), (.9, .2)]
    o = lathe((0, 0, 0), prof, SAND, seg=20, name='head', cap=True); K.displace(o, .03, .6, seed=3)
    strata(o, seed=261, sandline=0, amt=.45); o['nodec'] = True; o['keep'] = True; objs.append(o)
    objs.append(K.cylinder((0, 0, .22), .9, .02, '#1a1612', seg=20, name='dark'))
    for s in (-1, 1):
        objs.append(K.beam((s * 1.15, 0, .85), (s * .55, 0, 2.6), .16, .16, OAK2, 'leg'))
    objs.append(K.box((0, 0, 2.62), (1.5, .2, .2), OAK2, 'beam'))
    o = K.cylinder((0, 0, 0), .26, .1, OAK3, seg=10, name='pulley'); o.data.transform(Matrix.Translation(Vector((0, .05, 2.35))) @ Matrix.Rotation(math.pi / 2, 4, 'X')); objs.append(o)
    objs.append(K.box((0, 0, 2.5), (.06, .12, .2), IRON, 'hanger'))
    objs.append(K.beam((.26, 0, 2.35), (.26, 0, 1.3), .025, .025, '#b9a27a', 'rope'))
    objs.append(barrel((.26, 0, .95), .35, .17, tint='#6b5640', seg=8))
    o = gbox((2.1, .4, .3), (1.8, .7, .6), SAND2, res=.5, jit=.02, seed=262); strata(o, seed=262, amt=.4); objs.append(o)
    objs.append(K.box((2.1, .4, .615), (1.5, .45, .02), '#2a3a3e', 'twater'))
    objs.append(K.box((-1.6, -1.0, .1), (.5, .4, .2), SAND3, 'stone'))
    return objs


def rock_arch():
    """A wind-carved sandstone arch, ~16 m wide, ~11 m tall: two massive legs and the span, one form (metaballs) eroded
    into ledges (the bedding as a sawtooth in height) and noise, banded in the desert's three tones, desert varnish on
    its steep faces, pale sand at the foot."""
    mb = bpy.data.metaballs.new('archmb'); mb.resolution = .55; mb.render_resolution = .55; mb.threshold = .6
    pts = []
    n = 16
    for i in range(n + 1):
        t = i / n; a = math.pi * t
        x = -5.7 * math.cos(a); z = 8.5 * math.sin(a) ** .75
        r = 2.55 + 1.1 * (1 - math.sin(a)) ** 1.3
        pts.append((x, .3 * math.sin(a * 3), z, r))
    for x in (-5.9, 5.8):
        pts += [(x, .5, .3, 3.5), (x * 1.08, -.7, 2.2, 3.0), (x * .95, .9, 4.5, 2.8)]
    pts += [(-3.2, .3, 9.3, 2.0), (2.8, -.3, 9.1, 2.1), (0, 0, 9.6, 2.0), (-4.6, -.4, 7.6, 2.2)]
    for (x, y, z, r) in pts:
        e = mb.elements.new(); e.type = 'BALL'; e.co = (x, y, z); e.radius = r * 1.05; e.stiffness = 2.0
    ob = bpy.data.objects.new('archmb', mb); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    o = bpy.data.objects.new('arch', me); bpy.context.scene.collection.objects.link(o); o['tint'] = list(C(SAND))
    # thin it, then erode: ledges (a sawtooth of the height) and noise, along the normals
    m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = .45; K._apply(o)
    me = o.data; me.update()
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    for v in bm.verts:
        p = v.co; nn = v.normal
        w = p.z / 1.05 + N3(p.x * .12, p.y * .12, 3) * .8
        saw = (w - math.floor(w)) - .5
        d = .22 * saw * (1 - abs(nn.z)) + .45 * noise.fractal(Vector((p.x * .22, p.y * .22, p.z * .22)), .6, 2.0, 3)
        v.co = p + nn * d
        if v.co.z < -.3: v.co.z = -.3
    bm.to_mesh(me); bm.free(); me.update()
    smooth(o)
    strata(o, tones=(SAND, SAND2, SAND3), band=1.1, var=.1, seed=271, amt=.5, sandline=0, varnish=.4)
    objs = [o]
    for (c, r, sd) in (((-9.0, 2.0), 1.4, 272), ((8.6, -2.4), 1.1, 273), ((2.5, 3.0), .8, 274)):
        b = blob((c[0], c[1], .4), r, SAND2, scale=(1.2, 1, .7), sub=3, rough=.3, nscale=1.4, seed=sd, flatten=-.2)
        strata(b, seed=sd, amt=.4, sandline=0); objs.append(b)
    return objs


# ================================================================== the kit files
# (six files, each under the asset lint's 2 MB — the kit format is unindexed, ~68 bytes a triangle: 2 MB holds ~29k
#  full-detail triangles with their two LODs; heroes.py loads every models/longvalley/*.json but desert-*)
FILES = {
    'models/longvalley/country.json': ('the windmill and the two granite chapels', [
        ('lv_cwindmill', windmill), ('lv_cchapel_gable', chapel_gable), ('lv_cchapel_spire', chapel_spire)]),
    'models/longvalley/country-ruins.json': ('the ruined abbey and keep', [('lv_cabbey', abbey), ('lv_ckeep', keep)]),
    'models/longvalley/country-farm.json': ('the longère, the château, the lavoir, the calvaire', [
        ('lv_clongere', longere), ('lv_cchateau', chateau), ('lv_clavoir', lavoir), ('lv_ccalvaire', calvaire)]),
    'models/longvalley/country-village.json': ("the windmill's sails, the barns, the bread oven, the vineyard terrace, the cider press", [
        ('lv_cwindmill_sails', sails), ('lv_cfarmbarn', farmbarn), ('lv_coven', oven), ('lv_cfieldbarn', fieldbarn), ('lv_cvines', vines), ('lv_cciderpress', ciderpress)]),
    'models/longvalley/country-coast.json': ('the coast: pontoon, customs hut, beach cabins, fishing hut, sailors\' chapel; the ruined cottage', [
        ('lv_cpontoon', pontoon), ('lv_ccustoms_hut', customs_hut), ('lv_ccabins', cabins), ('lv_cfishhut', fishhut), ('lv_csailors_chapel', sailors_chapel), ('lv_cruin', ruin)]),
    'models/longvalley/country-desert.json': ('the desert: caravanserai, well, rock arch', [('lv_ccaravanserai', caravanserai), ('lv_cwell', well), ('lv_carch', rock_arch)]),
}

if __name__ == '__main__':
    only = sys.argv[1:]
    for path, (what, items) in FILES.items():
        if only and not any(o in path for o in only): continue
        K.reset(7)
        assets = {}
        for name, fn in items:
            random.seed(hash(name) % 1000 if False else sum(map(ord, name)))
            assets[name] = fn()
        export_kit(path, assets, lods=(1.0, .35, .12), note=f'Long Valley — the countryside kit, {what} (tools/blender/longvalley/country.py)')
