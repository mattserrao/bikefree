"""Long Valley pillars — the decimation step (tools/longvalley/pillar_sdf.py calls this with the bpy interpreter):
the marching-cubes mesh of an archetype is imported into Blender and its Collapse decimator makes the three LODs
(triangulated, shared vertices, silhouette kept by the quadric error), written back as <cache>/<name>-lod<k>.npz.

    <python with bpy> tools/blender/longvalley/pillars.py <raw.npz> <cache dir> <name> <tris lod0> <tris lod1> <tris lod2>
"""
import os, sys
import numpy as np
import bpy

raw, cache, name, *want = sys.argv[1:]
want = [int(w) for w in want]
d = np.load(raw)
v, f = d['v'], d['f']
bpy.ops.wm.read_factory_settings(use_empty=True)
# (Blender is Z up: the pillar's y is up in the file, so (x, y, z) → (x, -z, y) for the decimator; undone on the way out — a rotation only)
me = bpy.data.meshes.new(name)
me.from_pydata([(float(a), float(-c), float(b)) for a, b, c in v], [], [tuple(int(i) for i in t) for t in f])
me.update()
o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.objects.active = o
for k, tris in enumerate(want):
    ratio = min(1.0, tris / len(f))
    for m in list(o.modifiers): o.modifiers.remove(m)
    if ratio < .999:
        m = o.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = ratio; m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me2 = bpy.data.meshes.new_from_object(ev)
    me2.calc_loop_triangles()
    P = np.array([(p.co.x, p.co.z, -p.co.y) for p in me2.vertices], np.float32)
    F = np.array([t.vertices[:] for t in me2.loop_triangles], np.int32)
    np.savez(os.path.join(cache, f'{name}-lod{k}.npz'), v=P, f=F)
    print(f'  {name} lod{k}: {len(F)} tris (asked {tris})')
    bpy.data.meshes.remove(me2)
