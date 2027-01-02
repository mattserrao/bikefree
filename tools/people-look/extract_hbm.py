"""Look test, method B: a Blender Studio base body (CC0) → npz: its cage subdivided once with the artist's own sculpted levels, one texture sheet (the head's islands larger), eyes joined. No bones yet (fit.py)."""
import sys, numpy as np, bpy, bmesh
sys.path.insert(0, sys.argv[1]); from extract import toThree
name, out, lev = sys.argv[2], sys.argv[3], int(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath='/tmp/look/hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend')
src = bpy.data.objects[name]; eyes = [c for c in src.children if 'eye' in c.name]; mr = next((m for m in src.modifiers if m.type == 'MULTIRES'), None)
if mr: mr.levels = mr.render_levels = lev
for m in src.modifiers:
    if m.type != 'MULTIRES': m.show_viewport = False
dg = bpy.context.evaluated_depsgraph_get(); O = src.matrix_world.inverted(); parts = []
for o, e in [(src, 0)] + [(c, 1) for c in eyes]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(O @ o.matrix_world); parts.append((me, e))
sc = bpy.data.scenes.new('s'); bpy.context.window.scene = sc; body = bpy.data.objects.new('b', parts[0][0]); sc.collection.objects.link(body); me = body.data
H = max(v.co.z for v in me.vertices); bm = bmesh.new(); bm.from_mesh(me); L = bm.loops.layers.uv[0]
for f in bm.faces:
    k = 2.3 if f.calc_center_median().z > H * .845 else 1.
    for l in f.loops: l[L].uv *= k
bm.to_mesh(me); bm.free(); bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.004, rotate=True, scale=True); bpy.ops.object.mode_set(mode='OBJECT')
V, F, U, E = [], [], [], []; n = 0
for me, e in parts:
    me.calc_loop_triangles(); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = toThree(v.reshape(-1, 3)); T = len(me.loop_triangles); f = np.zeros(T * 3, int); me.loop_triangles.foreach_get('vertices', f); l = np.zeros(T * 3, int); me.loop_triangles.foreach_get('loops', l); uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[l].reshape(-1, 3, 2)
    V.append(v); F.append(f.reshape(-1, 3) + n); U.append(uv); E.append(np.full(T, e)); n += len(v)
v = np.concatenate(V); v[:, 1] -= v[:, 1].min(); np.savez_compressed(out, v=v, f=np.concatenate(F), uv=np.concatenate(U), eye=np.concatenate(E), nb=len(V[0])); print('OUT', v.shape, sum(map(len, F)), v.min(0), v.max(0), U[0].min((0, 1)), U[0].max((0, 1)))
