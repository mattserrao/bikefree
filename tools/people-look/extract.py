"""Look test: a source body (an artist-made avatar's FBX, or a Blender Studio base mesh) → plain arrays (npz): corners, triangles with uv, weights by bone name, joints.
  python3 -I extract.py fbx <file.fbx> <out.npz> [subdiv]      axes: x = the figure's left, y up, z ahead (three.js), metres"""
import sys, numpy as np, bpy, bmesh
from mathutils import Vector

def toThree(co): return np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)      # Blender (x left, -y ahead, z up)

def arrays(o, subdiv):
    bpy.context.view_layer.objects.active = o
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6 if max(o.dimensions) < 5 else 1e-4); bm.to_mesh(o.data); bm.free()
    for m in list(o.modifiers): o.modifiers.remove(m)
    if subdiv:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=.7, angle_shape_threshold=.9, cmp_uvs=True, cmp_materials=True); bm.to_mesh(o.data); bm.free()
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = subdiv; s.uv_smooth = 'PRESERVE_BOUNDARIES'
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    else: me = o.data
    me.calc_loop_triangles(); n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    T = len(me.loop_triangles); tri = np.zeros(T * 3, int); me.loop_triangles.foreach_get('vertices', tri); loops = np.zeros(T * 3, int); me.loop_triangles.foreach_get('loops', loops); mat = np.zeros(T, int); me.loop_triangles.foreach_get('material_index', mat)
    uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[loops].reshape(-1, 3, 2)
    names = [g.name for g in o.vertex_groups]; W = np.zeros((n, max(1, len(names))), np.float32)
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    return dict(v=toThree(co), f=tri.reshape(-1, 3), uv=uv, mat=mat, w=W, names=np.array(names))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'fbx':
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=a[1]); sub = int(a[3]) if len(a) > 3 else 0
        arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); o = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda q: len(q.data.vertices))
        d = arrays(o, sub); A = np.array(arm.matrix_world); J = {}; par = {}
        for b in arm.data.bones: p = A @ np.array([*b.head_local, 1]); J[b.name] = toThree(p[None, :3])[0]; par[b.name] = b.parent.name if b.parent else ''
        d.update(jn=np.array(list(J)), j=np.array(list(J.values())), jp=np.array([par[k] for k in J])); np.savez_compressed(a[2], **d); print(a[2], d['v'].shape, d['f'].shape, d['v'].min(0), d['v'].max(0))
        for k in ['Bip01 Pelvis', 'Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Neck', 'Bip01 Head', 'Bip01 L Clavicle', 'Bip01 L UpperArm', 'Bip01 L Forearm', 'Bip01 L Hand', 'Bip01 L Finger2', 'Bip01 L Finger0', 'Bip01 L Thigh', 'Bip01 L Calf', 'Bip01 L Foot', 'Bip01 L Toe0']: print(k, J[k].round(3), par[k])
