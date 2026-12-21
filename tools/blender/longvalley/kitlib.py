"""Long Valley's Blender kit helpers (Project doc claude/long-valley-plan.md §4): build hero models with bpy, export
them as a vertex-colour kit ("bikefree-scenery-1", js/world/toolbox/landmarks/longvalley/kit.js) with three LODs each.

Run a kit script with Blender itself, or with a Python 3.11 that has the Blender module (pip install bpy==5.0.1) — the
npm scripts take that interpreter from $BLENDER_PY:
    blender --background --python tools/blender/longvalley/<area>.py
    $BLENDER_PY tools/blender/longvalley/<area>.py

    import kitlib as K
    K.reset()
    o = K.box((0, 0, 0), (2, 2, 6), '#e8e1d2')            # Blender coords: Z up, metres
    K.export('models/longvalley/coast.json', {'lighthouse': [o, …]}, lods=(1.0, .35, .1))

Axes: Blender is Z up; the kit is written Y up (three.js): (x, y, z) → (x, z, -y). So a model's +Y in Blender is −Z
in the world (north on the map, if placed with yaw 0: the world's local frame has −Z north).
Colours: each object's 'tint' (set by the helpers) or its colour attribute 'Col' (corner or point) — then optionally
darkened by K.dirt(obj) (cavity / ambient occlusion baked into the vertex colours).

Trim sheet (user, 4 Dec 2026: Long Valley's detail pass; js/world/toolbox/materials/lv-trim.js, tools/longvalley/make_trims.py):
an asset can also carry a trim-sheet reference and UVs. Each object has a trim cell — K.trim(o, 'granite') sets it, else it
is read from the object's tint (K.auto_trim: lime-wash cream, granite grey, slate, timber brown, dark iron; coloured paint
and glass stay plain) — and the export writes, per asset, `trim` (one byte a vertex: the cell + 1, 0 = plain) and `uv` (the
box projection in metres, 16-bit, `uvScale` of them to the metre: the dominant axis of the face's normal — Y: (x, z), X: (z, y),
Z: (x, y), in the kit's Y-up frame — which the shader divides by the cell's tile size). A kit without them loads as before.
"""
import base64, json, math, os, random, struct, sys

import bpy   # (first: the bpy module brings bmesh and mathutils with it)
import bmesh
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def reset(seed=1):
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)


TRIM_CELLS = ['granite', 'lichen', 'sandstone', 'limewash', 'slate', 'sootbrick', 'ashlar', 'timber', 'cobble', 'sett', 'gravel', 'deck', 'iron', 'windows', 'boat', 'cliff']


def trim(o, name):
    """Give object o a trim-sheet cell (TRIM_CELLS); None / 'none' leaves it plain."""
    o['trim'] = 0 if name in (None, 'none') else 17 if name == 'glass' else TRIM_CELLS.index(name) + 1   # (17: lit glazing — no cell: dark glass by day, a warm pane at night)
    return o


def auto_trim(tint):
    """The trim cell (id, 0 = none) for a tint (0..1 RGB), from the map's palette: cream lime-wash, grey granite, blue-grey
    slate, brown timber, near-black iron; paint (red, blue, green, yellow) and the rest stay plain."""
    import colorsys
    h, s_, v = colorsys.rgb_to_hsv(*tint[:3])
    if v < .2 and s_ < .3: return TRIM_CELLS.index('iron') + 1
    if s_ < .13 and v > .8: return TRIM_CELLS.index('limewash') + 1
    if .5 < h < .62 and s_ >= .27 and v < .4: return 17   # (dark blue-grey glazing: the windows' panes)
    if s_ < .1 and .3 <= v <= .8: return TRIM_CELLS.index('granite') + 1
    if s_ < .26 and .12 <= v < .4 and .5 < h < .66: return TRIM_CELLS.index('slate') + 1
    if .05 < h < .13 and .25 < s_ < .65 and v < .5: return TRIM_CELLS.index('timber') + 1
    if s_ < .2 and v > .6 and .08 < h < .17: return TRIM_CELLS.index('limewash') + 1   # (warm cream)
    return 0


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


def _triangles(objs, ratio, granite_as=None):
    """Joined, decimated (ratio), triangulated geometry of objs: lists of (x, y, z), (nx, ny, nz), (r, g, b) per corner, the
    trim cell + 1 and the box-projected UV (metres) of each."""
    P, N, C, T, UV = [], [], [], [], []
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
        cell = int(o['trim']) if 'trim' in o else auto_trim(tint)
        if granite_as and cell == TRIM_CELLS.index('granite') + 1 and 'trim' not in o: cell = TRIM_CELLS.index(granite_as) + 1   # (this asset's plain granite is ashlar, lichened rock…)
        for t in me.loop_triangles:
            fn = (nm @ t.normal).normalized()
            ax = max(range(3), key=lambda i: abs((fn.x, fn.z, -fn.y)[i]))   # (the kit's Y-up frame: x, z, -y)
            for k, li in enumerate(t.loops):
                vi = t.vertices[k]
                pw = mw @ me.vertices[vi].co
                P.append(pw); T.append(cell)
                x3, y3, z3 = pw.x, pw.z, -pw.y
                UV.append((x3, z3) if ax == 1 else (z3, y3) if ax == 0 else (x3, y3))
                N.append(fn if flat else (nm @ me.vertices[vi].normal).normalized())
                if col is None: C.append(tint)
                elif col.domain == 'CORNER': C.append(col.data[li].color[:3])
                else: C.append(col.data[vi].color[:3])
        oe.to_mesh_clear()
        if ratio < 0.999: o.modifiers.remove(o.modifiers['dec'])
    return P, N, C, T, UV


def _pack(P, N, C, scale, T=None, UV=None, uv_scale=64):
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
    if T is not None and any(T):
        uv = bytearray()
        for u, v in UV:
            if max(abs(u), abs(v)) * uv_scale > 32767: raise ValueError(f'kit uv {u:.0f},{v:.0f} m past ±{32767 / uv_scale:.0f} m (uvScale {uv_scale})')
            uv += struct.pack('<hh', round(u * uv_scale), round(v * uv_scale))
        out['trim'] = b64(bytes(T)); out['uv'] = b64(uv)
    return out


def export(path, assets, lods=(1.0, .35, .1), scale=50, note='', granite_as=None):
    """Write the kit: each asset (name → [objects]) as <name>, <name>-lod1, <name>-lod2 (decimated). Returns stats.
    granite_as: {asset: trim cell} — the cell the asset's untagged granite-grey objects take (default 'granite').
    Colours are sRGB 0..1 (as authored with rgb()); the loader converts to linear."""
    out = {'format': 'bikefree-scenery-1', 'positionScale': scale, 'uvScale': 64, 'trims': TRIM_CELLS, 'note': note, 'assets': {}}
    stats = {}
    for name, objs in assets.items():
        for k, ratio in enumerate(lods):
            P, N, C, T, UV = _triangles(objs, ratio, (granite_as or {}).get(name))
            key = name if k == 0 else f'{name}-lod{k}'
            out['assets'][key] = _pack(P, N, C, scale, T, UV)
            stats[key] = len(P) // 3
    # [route QC, 20 Dec 2026] a back for every face a rider can see from behind (awnings from below, signs and flags from behind, slots under roofs)
    sys.path.insert(0, os.path.join(ROOT, 'tools/qc')); import two_sided; two_sided.fix_kit(out)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    json.dump(out, open(full, 'w'), separators=(',', ':'))
    print(f'  kit {path}: ' + ', '.join(f'{k} {v}' for k, v in stats.items()) + f' tris · {os.path.getsize(full) / 1e6:.2f} MB')
    return stats


def save_blend(path):
    """Keep the .blend (for hand refinement) — under tools/.cache, not committed."""
    full = os.path.join(ROOT, 'tools', '.cache', 'longvalley', 'blend', path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=full)
