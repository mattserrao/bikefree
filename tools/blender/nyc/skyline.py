"""NYC's named skyline — the Blender models (user, 5 Dec 2026, item 1): every building of skyline_spec.py built as bpy meshes
(walls UV'd into the facade atlas skyline_atlas.py baked; roofs, crowns and spires in solid colours from the atlas' swatch),
triangulated by Blender, and written as the textured kit models/nyc/skyline.json: sk_<id>, -lod1 (the body blocks only),
-lod2 (the tallest tier as one prism). The building's anchor is its origin (Blender metres, Z up, ground at 0).

    python3 tools/blender/nyc/skyline_atlas.py && $BLENDER_PY tools/blender/nyc/skyline.py
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import skyline_spec as SP
import bpy
from kitlib import Tris, export_tex

LAY = json.load(open(os.path.join(SP.HERE, 'skyline_layout.json')))
AW, AH = LAY['atlas']
SW = ((LAY['swatch'][0] + 4) / AW, (LAY['swatch'][1] + 4) / AH)
srgb = lambda h: K.rgb(h)


def wall_uv(key):
    x, y, w, h = LAY['walls'][key]
    u0, u1, v0, v1 = (x + .5) / AW, (x + w - .5) / AW, (y + .5) / AH, (y + h - .5) / AH
    return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


class Faces:
    def __init__(self): self.f = []   # (verts, uvs, colour)
    def add(self, verts, uvs, col): self.f.append((verts, uvs, col))
    def walls(self, ring, z0, z1, key_prefix=None, col=(1, 1, 1), swatch_col=None):
        n = len(ring)
        for i in range(n):
            p, q = ring[i], ring[(i + 1) % n]
            if math.hypot(q[0] - p[0], q[1] - p[1]) < .3: continue
            uv = wall_uv(f'{key_prefix}:{i}') if key_prefix else [SW] * 4
            self.add([(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], uv, col if key_prefix else swatch_col)
    def cap(self, ring, z, col):
        self.add([(x, y, z) for x, y in ring], [SW] * len(ring), col)


def to_tris(faces, name):
    """The faces as one Blender mesh (a UV and a colour per loop), triangulated by Blender."""
    verts, polys, uvs, cols = [], [], [], []
    for vs, uv, col in faces.f:
        base = len(verts); verts += vs; polys.append(list(range(base, base + len(vs)))); uvs += uv; cols += [col] * len(vs)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], polys); me.update()
    me.uv_layers.new(name='UVMap'); me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    uvl = me.uv_layers['UVMap']; ca = me.color_attributes['Col']   # (re-fetched after both exist: a reference taken before the second layer was added pointed at moved memory)
    for li, (uv, c) in enumerate(zip(uvs, cols)): uvl.data[li].uv = uv; ca.data[li].color = (*c, 1)
    me.calc_loop_triangles()
    T = Tris()
    for tri in me.loop_triangles:
        ps = [tuple(me.vertices[me.loops[l].vertex_index].co) for l in tri.loops]
        T.tri(ps[0], ps[1], ps[2], None, None)
        T.C[-3:] = [tuple(ca.data[l].color[:3]) for l in tri.loops]; T.T[-3:] = [tuple(uvl.data[l].uv) for l in tri.loops]
        T.N[-3:] = [tuple(tri.normal)] * 3
    bpy.data.meshes.remove(me)
    return T


def hip(F, ring, z0, z1, inset, col):
    top = SP.inset(ring, inset)
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        F.add([(*ring[i], z0), (*ring[j], z0), (*top[j], z1), (*top[i], z1)], [SW] * 4, col)
    F.cap(top, z1, col)


def pyramid(F, ring, z0, z1, col):
    cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring); n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        F.add([(*ring[i], z0), (*ring[j], z0), (cx, cy, z1)], [SW] * 3, col)


def build(bid, lod):
    b = SP.B[bid]; F = Faces()
    for blk in b['blocks']:
        if lod == 1 and not blk['body']: continue
        r = SP.ccw(blk['ring'])
        if lod == 2:
            continue
        F.walls(r, blk['z0'], blk['z1'], f"{bid}:{blk['id']}")
        F.cap(r, blk['z1'], srgb('#8b8a86'))
    if lod == 2:
        main = max(b['blocks'], key=lambda k: (k['z1'] - k['z0']) * abs(SP.area(k['ring'])) ** .5)
        col = tuple(min(1, v * 1.0) for v in LAY['avg'][bid]); r = SP.ccw(main['ring'])
        F.walls(r, 0, main['z1'], None, swatch_col=col); F.cap(r, main['z1'], col)
    for k, o in enumerate(b['orns']):
        if lod == 2 or (lod == 1 and o['kind'] != 'sign'): continue
        col = srgb(o['color']); r = SP.ccw(o['ring'])
        if o['kind'] == 'prism': F.walls(r, o['z0'], o['z1'], None, swatch_col=col); F.cap(r, o['z1'], col)
        elif o['kind'] == 'hip': hip(F, r, o['z0'], o['z1'], o['inset'], col)
        elif o['kind'] == 'pyramid': pyramid(F, r, o['z0'], o['z1'], col)
        elif o['kind'] == 'sign':
            F.walls(r, o['z0'], o['z1'], None, swatch_col=srgb('#2a2523')); F.cap(r, o['z1'], srgb('#2a2523'))
            n = len(r); i = 2 if o['facing'] == 'N' else 0
            p, q = r[i], r[(i + 1) % n]
            F.add([(p[0], p[1], o['z0']), (q[0], q[1], o['z0']), (q[0], q[1], o['z1']), (p[0], p[1], o['z1'])], wall_uv(f"{bid}:sign{k}"), (1, 1, 1))
    return to_tris(F, f'{bid}-{lod}')


if __name__ == '__main__':
    K.reset()
    assets = {f'sk_{bid}': [build(bid, l) for l in (0, 1, 2)] for bid in SP.B}
    export_tex('models/nyc/skyline.json', assets, 'models/nyc/skyline.webp', scale=50, note='NYC named skyline (tools/blender/nyc/skyline.py): one baked facade atlas')
    meta = {bid: {'name': b['name'], 'anchor': b['anchor'], 'cover': [[round(b['anchor'][0] + y / SP.KY, 7), round(b['anchor'][1] + x / SP.KX, 7)] for x, y in SP.ccw(b['cover'])]} for bid, b in SP.B.items()}
    json.dump(meta, open(os.path.join(SP.HERE, 'skyline_meta.json'), 'w'), separators=(',', ':'))
