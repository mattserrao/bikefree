"""Osnabrück's Blender kit helpers (docs/osnabrueck/AGENTS.md), copied from Long Valley's (tools/blender/longvalley/kitlib.py):
build hero models with bpy, export them as a vertex-colour kit ("bikefree-scenery-1", js/world/toolbox/city/kit-loader.js)
with three LODs each (<name>, <name>-lod1, <name>-lod2). Owned by work package A (altstadt); the other packages import it.

Added for Osnabrück: `Mesh`, a face-coloured mesh builder for architecture (walls, roofs, windows, buttresses as
polygons: one bpy object per asset and LOD, colours per face corner), the geo helpers `geo_frame` / `ring_local`
(the app's equirectangular local frame, js/world/toolbox/core/geo.js), and `export_lods` (an explicit object list per
LOD, for buildings, where a decimator would only wreck the walls).

Run a kit script with Blender itself, or with a Python 3.11 that has the Blender module (pip install bpy==5.0.1) — the
npm scripts take that interpreter from $BLENDER_PY:
    blender --background --python tools/blender/osnabrueck/<area>.py
    $BLENDER_PY tools/blender/osnabrueck/<area>.py

    import kitlib as K
    K.reset()
    o = K.box((0, 0, 0), (2, 2, 6), '#e8e1d2')            # Blender coords: Z up, metres
    K.export('models/osnabrueck/<area>.json', {'os_<area>_thing': [o, …]}, lods=(1.0, .35, .1))
    K.export_lods('models/osnabrueck/<area>.json', {'os_<area>_thing': ([lod0 objects], [lod1], [lod2])})

Axes: Blender is Z up; the kit is written Y up (three.js): (x, y, z) → (x, z, -y). So a model's +Y in Blender is −Z
in the world (north on the map, if placed with yaw 0: the world's local frame has −Z north).
Colours: each object's 'tint' (set by the helpers) or its colour attribute 'Col' (corner or point) — then optionally
darkened by K.dirt(obj) (cavity / ambient occlusion baked into the vertex colours).
"""
import base64, colorsys, json, math, os, random, re, struct

import bpy   # (first: the bpy module brings bmesh and mathutils with it)
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def reset(seed=1):
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)


def rgb(hexcode):
    h = hexcode.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _obj(bm, name, tint):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o['tint'] = list(rgb(tint)) if isinstance(tint, str) else list(tint)
    return o


def box(center, size, tint, name='box'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector(tuple(center[i] + v.co[i] * size[i] for i in range(3)))
    return _obj(bm, name, tint)


def cylinder(base, r, h, tint, seg=16, r_top=None, name='cyl', caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r, radius2=r if r_top is None else r_top, depth=h)
    for v in bm.verts: v.co = Vector((base[0] + v.co.x, base[1] + v.co.y, base[2] + v.co.z + h / 2))
    return _obj(bm, name, tint)


def sphere(center, r, tint, sub=2, scale=(1, 1, 1), name='sph'):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co = Vector(tuple(center[i] + v.co[i] * scale[i] for i in range(3)))
    return _obj(bm, name, tint)


def lathe(base, profile, tint, seg=24, name='lathe'):
    """A turned solid: profile [(radius, height), …] bottom to top, about Z at base."""
    bm = bmesh.new()
    rings = []
    for r, h in profile:
        rings.append([bm.verts.new((base[0] + r * math.cos(2 * math.pi * k / seg), base[1] + r * math.sin(2 * math.pi * k / seg), base[2] + h)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if profile[-1][0] > 1e-3: bm.faces.new(rings[-1])
    return _obj(bm, name, tint)


def beam(a, b, w, h, tint, name='beam'):
    """A box from point a to point b, w across, h up."""
    a, b = Vector(a), Vector(b)
    d = b - a; L = d.length
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    up = Vector((0, 0, 1)) if abs(d.normalized().z) < .95 else Vector((1, 0, 0))
    x = d.normalized(); y = up.cross(x).normalized(); z = x.cross(y)
    M = Matrix(((x.x * L, y.x * w, z.x * h), (x.y * L, y.y * w, z.y * h), (x.z * L, y.z * w, z.z * h)))
    mid = (a + b) / 2
    for v in bm.verts: v.co = M @ v.co + mid
    return _obj(bm, name, tint)


def from_pydata(verts, faces, tint, name='mesh'):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o['tint'] = list(rgb(tint)) if isinstance(tint, str) else list(tint)
    return o


def displace(o, strength=0.3, scale=2.0, seed=0):
    """Rough a surface up (stone, rock): a noise displacement along the normals, applied."""
    tex = bpy.data.textures.new(f'n{seed}', 'CLOUDS'); tex.noise_scale = scale
    m = o.modifiers.new('disp', 'DISPLACE'); m.texture = tex; m.strength = strength
    _apply(o)


def subdivide(o, levels=1, simple=False):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = levels; m.render_levels = levels
    if simple: m.subdivision_type = 'SIMPLE'
    _apply(o)


def bevel(o, width=0.05, segments=1):
    m = o.modifiers.new('bev', 'BEVEL'); m.width = width; m.segments = segments; m.limit_method = 'ANGLE'
    _apply(o)


def _apply(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(oe)
    old = o.data; o.modifiers.clear(); o.data = me
    bpy.data.meshes.remove(old)


def tint_by(o, fn):
    """Per-vertex colour from fn(world co, normal) → (r, g, b) 0..1 (strata, moss, weathering)."""
    me = o.data
    attr = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        c = fn(o.matrix_world @ v.co, v.normal)
        attr.data[v.index].color = (c[0], c[1], c[2], 1)


def dirt(o, amount=0.45):
    """Bake a cavity/occlusion term into the vertex colours (concave = darker): cheap AO, no textures."""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    base = me.color_attributes.get('Col')
    tint = o.get('tint', [1, 1, 1])
    attr = base or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for v in bm.verts:
        if not v.link_edges: continue
        c = sum(((e.other_vert(v).co - v.co).normalized().dot(v.normal) for e in v.link_edges)) / len(v.link_edges)
        k = 1 - amount * max(0.0, c)
        col = attr.data[v.index].color if base else (*tint, 1)
        attr.data[v.index].color = (col[0] * k, col[1] * k, col[2] * k, 1)
    bm.free()


def _triangles(objs, ratio):
    """Joined, decimated (ratio), triangulated geometry of objs: lists of (x, y, z), (nx, ny, nz), (r, g, b) per corner."""
    P, N, C = [], [], []
    objs = [x for o in objs for x in (o if isinstance(o, (list, tuple)) else [o])]   # ([vehicles plan V3] a vehicle library model is a list of objects)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if ratio < 0.999:
            m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
            dg = bpy.context.evaluated_depsgraph_get()
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.calc_loop_triangles()
        mw = o.matrix_world; nm = mw.to_3x3().inverted().transposed()
        col = me.color_attributes.get('Col')
        tint = o.get('tint', [0.8, 0.8, 0.8])
        flat = o.get('flat', True)
        for t in me.loop_triangles:
            fn = (nm @ t.normal).normalized()
            for k, li in enumerate(t.loops):
                vi = t.vertices[k]
                P.append(mw @ me.vertices[vi].co)
                N.append(fn if flat else (nm @ me.vertices[vi].normal).normalized())
                if col is None: C.append(tint)
                elif col.domain == 'CORNER': C.append(col.data[li].color[:3])
                else: C.append(col.data[vi].color[:3])
        oe.to_mesh_clear()
        if ratio < 0.999: o.modifiers.remove(o.modifiers['dec'])
    return P, N, C


def _pack(P, N, C, scale, TR=None):
    pos = bytearray(); nor = bytearray(); col = bytearray()
    lim = 32767 / scale
    for p, n, c in zip(P, N, C):
        x, y, z = p.x, p.z, -p.y   # Blender Z-up → three Y-up
        if max(abs(x), abs(y), abs(z)) > lim: raise ValueError(f'kit vertex {x:.0f},{y:.0f},{z:.0f} past ±{lim:.0f} m (positionScale {scale})')
        pos += struct.pack('<hhh', round(x * scale), round(y * scale), round(z * scale))
        nor += struct.pack('<bbb', round(n.x * 127), round(n.z * 127), round(-n.y * 127))
        col += bytes(max(0, min(255, round((v ** (1 / 2.2) if False else v) * 255))) for v in c)
    b64 = lambda b: base64.b64encode(bytes(b)).decode()
    out = {'position': b64(pos), 'normal': b64(nor), 'color': b64(col), 'triangles': len(P) // 3}
    if TR is not None and any(t[0] or t[1] for t in TR):
        # [osn detail] a byte a corner: the trim-sheet cell (low 4 bits) and the baked stain (high 4 bits: 0..15) — kit-loader.js, materials/trim-sheet.js
        out['osTrim'] = b64(bytes((t[0] & 15) | ((min(15, t[1] * 16 // 256)) << 4) for t in TR))
    return out


# ---------------------------------------------------------------- trim sheet and weathering (osnabrück detail pass)
# Every building-like asset's faces get a trim-sheet cell (textures/src/os-trim-*.png, tools/make_osnabrueck_trims.py) by
# what the face is — its slope and the colour its author gave it (the colours already follow the OpenStreetMap tags: roof:material
# copper → verdigris greens, slate greys, red clay) — and a baked stain: ray-cast occlusion (niches, under ledges, the
# foot of a wall), the run-off under a ledge, soot low down. The occlusion also darkens the face colours a little.
# OSN_TRIM=0 writes the kits as before (no trim, no baked occlusion).
TRIM_IDS = {'none': 0, 'brick': 1, 'sandstone': 2, 'plaster': 3, 'timber': 4, 'pantile': 5, 'slate': 6, 'copper': 7,
            'works': 8, 'works_base': 9, 'setts': 10, 'slabs': 11, 'leaves': 12, 'kerb': 13, 'banner': 14, 'riverwall': 15}
TRIM_ON = os.environ.get('OSN_TRIM', '1') != '0'
# assets that stay plain vertex colour: sculpture, furniture, hedges, tents, water, rock, the works' lawn and megaliths
TRIM_SKIP = re.compile(r'art_|reeds|bench|pedalo|jetty|parasol|echo|regenwald|quarry|megalith|hedge|laube|bauwagen|beerset|deckchair|kiosk|tent|shopsign|brunnen|fountain|parterre|lawn|steine|bahnsteig')
TRIM_WORKS = re.compile(r'schoeller_(longhall|tower|boiler|pmhall|store|mill|sheds|offices|silos)')
TRIM_OVERRIDE = {}   # asset name -> a TRIM_IDS name for every wall face (a script can set it)
TRIM_NO_AO = re.compile(r'schoeller_(longhall|mill|pmhall|sheds)')   # (plain long walls: no corner rays, they only cost time)
_AO_DIRS = []
for _i in range(10):
    _z = (_i + .5) / 10; _r = math.sqrt(1 - _z * _z); _a = _i * 2.399963
    _AO_DIRS.append((_r * math.cos(_a), _r * math.sin(_a), _z))


# [pass 3] glass: a face of one of these colours is tagged cell 0 with the stain nibble 15 (sky glass) or 14 (a shop's lit window): the kit shader
# adds the sky's reflection (and the shop's warm light) so a pane is never a black hole in the street's shade (materials/trim-sheet.js, KIT_COLOR).
GLASS_SKY = [(0x2b, 0x30, 0x36), (0x2d, 0x33, 0x38), (0x3b, 0x47, 0x53), (0x4f, 0x60, 0x6c), (0x4d, 0x5c, 0x66), (0x41, 0x50, 0x5a), (0x46, 0x52, 0x5c), (0x3d, 0x4c, 0x58)]
GLASS_SHOP = [(0x8a, 0x75, 0x56)]


def glass_kind(c):
    """2 for a shop's window colour, 1 for a pane of sky glass, else 0 (c: sRGB 0..1)."""
    q = tuple(round(x * 255) for x in c)
    for kind, lst in ((2, GLASS_SHOP), (1, GLASS_SKY)):
        for g in lst:
            if max(abs(q[0] - g[0]), abs(q[1] - g[1]), abs(q[2] - g[2])) <= 6: return kind   # (the 8-bit colour attribute's round trip moves a dark colour by a few steps)
    return 0


def classify(n, c, name):
    """The trim-sheet cell of a face: n its normal (Blender, Z up), c its sRGB colour (0..1)."""
    h, s, v = colorsys.rgb_to_hsv(*c); h *= 360
    nz = n.z
    wall = abs(nz) < .2
    if name in TRIM_OVERRIDE and wall: return TRIM_IDS[TRIM_OVERRIDE[name]]
    if nz < -.3: return 0                                        # soffits
    if 135 <= h <= 190 and .12 <= s <= .62 and .35 <= v <= .8: return 7     # copper: verdigris greens (also dormers, domes)
    if not wall and nz > .2:
        if TRIM_WORKS.search(name): return 0                    # the works' roofs: flat membrane and sheet, plain
        if (h <= 24 or h >= 345) and s >= .42 and .36 <= v <= .72: return 5   # red clay pantile
        if v <= .46 and s <= .35 and (h >= 170 or s < .1): return 6          # slate
        return 0
    if not wall: return 0
    if TRIM_WORKS.search(name) and s <= .12 and .4 <= v <= .95: return 8   # the works' plain walls
    if 12 <= h <= 42 and .28 <= s <= .75 and .1 <= v <= .36: return 4                # [pass 2] aged oak: dark-brown beams, posts, doors (the Fachwerk cell)
    if (h <= 28 or h >= 350) and .3 <= s <= .65 and .36 <= v <= .75: return 1   # brick
    if v >= .78 and s <= .32 and not (h < 20 and s > .15): return 3               # render
    if 28 <= h <= 56 and s >= .46 and v >= .6: return 3                            # ochre render (yellow houses)
    if 22 <= h <= 75 and .06 <= s <= .46 and .42 <= v <= .8: return 2              # sandstone
    return 0


def trim_pass(name, P, N, C, bvh=None):
    """(colours darkened by occlusion, [(cell, stain 0..255)] per corner, the ray-cast tree of the first level)."""
    if not TRIM_ON or TRIM_SKIP.search(name) or not P:
        return C, None, bvh
    if bvh is None:
        verts = [tuple(p) for p in P]
        bvh = BVHTree.FromPolygons(verts, [(i, i + 1, i + 2) for i in range(0, len(verts), 3)], epsilon=1e-5)
    cache = {}; TR = []; C2 = []
    for i in range(0, len(P), 3):
        n = N[i]
        col = tuple((C[i][k] + C[i + 1][k] + C[i + 2][k]) / 3 for k in range(3))
        cell = classify(n, col, name)
        gk = glass_kind(col) if abs(n.z) < .6 else 0
        if gk == 2 or (gk and not cell):
            for j in range(3): TR.append((0, 255 if gk == 1 else 238)); C2.append(C[i + j])
            continue
        for j in range(3):
            if not cell:
                TR.append((0, 0)); C2.append(C[i + j]); continue
            p = P[i + j]
            key = (round(p.x, 2), round(p.y, 2), round(p.z, 2), round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in cache:
                if TRIM_NO_AO.search(name):
                    ao = 1.; run = 0.
                else:
                    o = p + n * .08
                    t = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); b = n.cross(t)
                    hit = 0.
                    for dx, dy, dz in _AO_DIRS:
                        d = t * dx + b * dy + n * dz
                        loc, nrm, idx, dist = bvh.ray_cast(o, d, 14.)
                        if loc is not None: hit += 1 - dist / 14.
                    ao = 1 - hit / len(_AO_DIRS)
                    run = 0.
                    if abs(n.z) < .5:   # under a ledge: the rain runs down from it
                        loc, nrm, idx, dist = bvh.ray_cast(o, Vector((n.x * .25, n.y * .25, 1)).normalized(), 3.5)
                        if loc is not None: run = 1 - dist / 3.5
                soot = max(0., 1 - (p.z + 1.2) / 14.) * (.6 if abs(n.z) < .5 else .3)
                cache[key] = (ao, max(0., min(1., .75 * (1 - ao) + .8 * run + soot)))
            ao, st = cache[key]
            k = .84 + .16 * ao   # [pass 2] (was .66 + .34 ao: with the stain and the cell's own shade the kits' stone went dark and gold)
            c0 = C[i + j]
            if cell == 2:   # [pass 2] Osnabrück's sandstone is a muted grey-ochre (Rathaus, Dom, Heger Tor): the kits' authored tans pull toward their grey
                lu = .2126 * c0[0] + .7152 * c0[1] + .0722 * c0[2]
                c0 = tuple(lu + (c - lu) * .62 for c in c0)
            C2.append((c0[0] * k, c0[1] * k, c0[2] * k))
            TR.append((cell, int(round(st * 255))))
    return C2, TR, bvh


def _splice(full, out, stats):
    """([vehicles plan V3, 21 Dec] BIKEFREE_ONLY, a regex of asset names: only those replaced in the kit already written,
    the rest left as they are — their QC'd backs and all)"""
    only = os.environ.get('BIKEFREE_ONLY')
    if not only or not os.path.exists(full): return out, stats
    import re as _re; keep = json.load(open(full)); rx = _re.compile(only)
    base = lambda k: k.split('-lod')[0].split('-glow')[0]
    hit = [k for k in out['assets'] if rx.fullmatch(base(k))]
    for k in [k for k in keep['assets'] if rx.fullmatch(base(k))]: del keep['assets'][k]   # (an old glow or level the new one hasn't, gone too)
    for k in hit: keep['assets'][k] = out['assets'][k]
    return keep, {k: v for k, v in stats.items() if k in hit}


def export(path, assets, lods=(1.0, .35, .1), scale=50, note=''):
    """Write the kit: each asset (name → [objects]) as <name>, <name>-lod1, <name>-lod2 (decimated). Returns stats.
    Colours are sRGB 0..1 (as authored with rgb()); the loader converts to linear."""
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'note': note, 'assets': {}}
    stats = {}
    for name, objs in assets.items():
        bvh = None
        for k, ratio in enumerate(lods):
            P, N, C = _triangles(objs, ratio)
            key = name if k == 0 else f'{name}-lod{k}'
            C, TR, bvh = trim_pass(name, P, N, C, bvh)
            out['assets'][key] = _pack(P, N, C, scale, TR)
            stats[key] = len(P) // 3
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    out, stats = _splice(full, out, stats)
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: ' + ', '.join(f'{k} {v}' for k, v in stats.items()) + f' tris · {os.path.getsize(full) / 1e6:.2f} MB')
    return stats


def save_blend(path):
    """Keep the .blend (for hand refinement) — under tools/.cache, not committed."""
    full = os.path.join(ROOT, 'tools', '.cache', 'osnabrueck', 'blend', path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=full)


# ---------------------------------------------------------------- Osnabrück additions
EARTH_R = 6378137.0


def geo_frame(lat0, lon0, lat_ref=None):
    """lat/lon → local metres about (lat0, lon0): x east, y north (Blender). The app's frame (js/world/toolbox/core/geo.js)
    is x east, z south, equirectangular about the city origin; lat_ref: that origin's latitude (the cos factor)."""
    k = EARTH_R * math.pi / 180
    kx = k * math.cos(math.radians(lat_ref if lat_ref is not None else lat0))
    return lambda lat, lon: ((lon - lon0) * kx, (lat - lat0) * k)


def ring_local(frame, ring):
    """A closed lat/lon ring → [(x, y)] counter-clockwise (seen from above), without the repeated last point."""
    pts = [frame(la, lo) for la, lo in ring]
    if len(pts) > 2 and math.dist(pts[0], pts[-1]) < 1e-6: pts = pts[:-1]
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


class Mesh:
    """A face-coloured polygon soup (Z up, metres): build walls, roofs and trim as faces, then make one bpy object.
    Faces are flat-shaded (their own normal); colours are per face (sRGB 0..1 or '#hex'), written to a corner 'Col'."""

    def __init__(self, name='mesh'):
        self.name = name; self.v = []; self.f = []; self.c = []

    def face(self, pts, col):
        """A planar polygon, counter-clockwise seen from its front."""
        if len(pts) < 3: return
        i0 = len(self.v)
        self.v.extend(tuple(map(float, p)) for p in pts)
        self.f.append(tuple(range(i0, i0 + len(pts))))
        self.c.append(rgb(col) if isinstance(col, str) else tuple(col))

    def tri_fan(self, pts, col):
        """A non-convex-safe polygon as triangles (ear clipping in its own plane)."""
        for t in triangulate(pts): self.face(t, col)

    def quad(self, a, b, c, d, col): self.face([a, b, c, d], col)

    def merge(self, other):
        for f, c in zip(other.f, other.c): self.face([other.v[i] for i in f], c)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def obj(self):
        o = from_pydata(self.v, self.f, '#ffffff', self.name)
        me = o.data
        attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        for poly in me.polygons:
            col = self.c[poly.index]
            for li in poly.loop_indices: attr.data[li].color = (col[0], col[1], col[2], 1)
        return o


def _plane_basis(pts):
    """An orthonormal (u, v, n) for a planar polygon (Newell's normal)."""
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)])
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
    u = (Vector((1, 0, 0)) if abs(n.x) < .9 else Vector((0, 1, 0))).cross(n).normalized()
    return u, n.cross(u), n


def triangulate(pts):
    """Ear clipping of a simple planar polygon (counter-clockwise about its normal): a list of triangles."""
    if len(pts) <= 3: return [pts] if len(pts) == 3 else []
    u, v, n = _plane_basis(pts)
    P = [(Vector(p).dot(u), Vector(p).dot(v)) for p in pts]
    idx = list(range(len(pts))); out = []
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if cross(P[i0], P[i1], P[i2]) <= 1e-12: continue
            if any(j not in (i0, i1, i2) and cross(P[i0], P[i1], P[j]) >= 0 and cross(P[i1], P[i2], P[j]) >= 0 and cross(P[i2], P[i0], P[j]) >= 0 for j in idx): continue
            out.append([pts[i0], pts[i1], pts[i2]]); idx.pop(k); break
        else: break
    if len(idx) == 3: out.append([pts[i] for i in idx])
    return out


def export_lods(path, assets, scale=50, note=''):
    """Write the kit with explicit LODs: assets name → (lod0 objects, lod1 objects, lod2 objects) (a level may be
    None: then it repeats the one before). Returns {key: triangles}."""
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'note': note, 'assets': {}}
    stats = {}
    for name, levels in assets.items():
        prev = None; bvh = None
        for k, objs in enumerate(levels):
            objs = objs if objs is not None else prev
            prev = objs
            P, N, C = _triangles(objs, 1.0)
            key = name if k == 0 else f'{name}-lod{k}'
            C, TR, bvh = trim_pass(name, P, N, C, bvh)
            out['assets'][key] = _pack(P, N, C, scale, TR)
            stats[key] = len(P) // 3
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    out, stats = _splice(full, out, stats)
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: ' + ', '.join(f'{k} {v}' for k, v in stats.items()) + f' tris · {os.path.getsize(full) / 1e6:.2f} MB')
    return stats
