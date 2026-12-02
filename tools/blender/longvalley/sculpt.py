"""Long Valley's terrain in Blender (Project doc claude/long-valley-plan.md P0 "Terrain sculpt"): the scripted height
field (tools/longvalley/world.py) becomes a Blender mesh, gets Blender's own sculpting passes where the roads don't
reach — a Laplacian smooth that takes the interpolation's creases out of the hills, then a noise displacement along
the normals for natural relief — and goes back to the height field the map is built from. The .blend is kept, so the
valley can be refined by hand in Blender and brought back:

    blender --background --python tools/blender/longvalley/sculpt.py                # world grid → Blender passes → back
    blender --background --python tools/blender/longvalley/sculpt.py -- --import    # take a hand-edited .blend back
    ($BLENDER_PY: a Python 3.11 with the bpy module does the same: $BLENDER_PY tools/blender/longvalley/sculpt.py)
    (npm run longvalley:sculpt runs world.py --grid-only, this, then world.py --from-blend: the map's inputs)

The relief only where the "relief" group weights (inland, 500 m+ from the sea and 120 m+ from a road). Only the
vertices the "free" group weights (30–140 m clear of every road, not the sea, not the lake) move: the roads,
their banks, the abutments and portals keep the heights the build fitted. Blender works at 40 m; the change it makes is
added back onto the 10 m field (bilinear), so the fine road shaping survives.
"""
import os, sys
import numpy as np
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, 'tools', '.cache', 'longvalley')
BLEND = os.path.join(OUT, 'blend', 'terrain.blend')
STEP = 4   # Blender's grid: every 4th cell of the 10 m field (40 m — the change is smooth; the field keeps its 10 m detail)


def build_mesh(G, free, relief):
    g = G[::STEP, ::STEP]; w = free[::STEP, ::STEP]; wr = relief[::STEP, ::STEP]
    ny, nx = g.shape
    xs = np.arange(nx) * 10.0 * STEP; ys = np.arange(ny) * 10.0 * STEP
    X, Y = np.meshgrid(xs, ys)
    verts = np.stack([X.ravel(), Y.ravel(), g.ravel()], 1).astype(np.float32)
    i = np.arange(nx * ny).reshape(ny, nx)
    quads = np.stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], 1)
    me = bpy.data.meshes.new('valley')
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.ravel())
    me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel().astype(np.int32))
    me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', (np.arange(len(quads)) * 4).astype(np.int32)); me.polygons.foreach_set('loop_total', np.full(len(quads), 4, np.int32))
    me.update(); me.validate()
    o = bpy.data.objects.new('Long Valley terrain', me)
    bpy.context.scene.collection.objects.link(o)

    for name, ww in (('free', w), ('relief', wr)):
        vg = o.vertex_groups.get(name) or o.vertex_groups.new(name=name)
        wf = np.round(ww.ravel() * 20) / 20   # (weights in 21 steps: one vg.add per step)
        for q in np.unique(wf[wf > 0]): vg.add(np.nonzero(wf == q)[0].tolist(), float(q), 'REPLACE')
    return o, (ny, nx)


def passes(o):
    # 1. a Laplacian smooth of the hills (the membrane's creases between road valleys)
    m = o.modifiers.new('smooth', 'LAPLACIANSMOOTH'); m.vertex_group = 'free'; m.iterations = 6; m.lambda_factor = 0.6; m.use_volume_preserve = True
    m.use_x = False; m.use_y = False   # (heights only: the grid stays on its posts)
    # 2. relief: Blender's noise along the normals, where the ground is free
    tex = bpy.data.textures.new('relief', 'MUSGRAVE') if hasattr(bpy.types, 'MusgraveTexture') else bpy.data.textures.new('relief', 'CLOUDS')
    if tex.type == 'CLOUDS': tex.noise_depth = 2
    d = o.modifiers.new('relief', 'DISPLACE'); d.texture = tex; d.strength = 16.0; d.mid_level = 0.5; d.vertex_group = 'relief'
    d.texture_coords = 'GLOBAL'; d.direction = 'Z'
    if tex.type == 'CLOUDS': tex.noise_scale = 1400.0   # (broad swells and hollows, not grit: the 40 m grid can't carry finer)


def read_back(o, shape):
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    o.evaluated_get(dg).to_mesh_clear()
    return co.reshape(-1, 3)[:, 2].reshape(shape)


def main():
    z = np.load(os.path.join(OUT, 'terrain.npz'))
    G, free = z['G'].astype(np.float64), z['free'].astype(np.float64)
    relief = z['relief'].astype(np.float64) if 'relief' in z.files else free
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--import' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=BLEND)
        o = bpy.data.objects['Long Valley terrain']
        shape = G[::STEP, ::STEP].shape
    else:
        o, shape = build_mesh(G, free, relief)
        passes(o)
        os.makedirs(os.path.dirname(BLEND), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    h = read_back(o, shape)
    delta = h - G[::STEP, ::STEP]
    # back onto the 10 m field: the change at 20 m, bilinear, held to the free ground
    from scipy import ndimage
    up = ndimage.zoom(delta, STEP, order=1)[:G.shape[0], :G.shape[1]]
    if up.shape != G.shape: up = np.pad(up, ((0, G.shape[0] - up.shape[0]), (0, G.shape[1] - up.shape[1])), mode='edge')
    S = G + up * np.clip(free * 1.2, 0, 1)
    np.savez_compressed(os.path.join(OUT, 'terrain-sculpted.npz'), G=S.astype(np.float32))
    print(f'  Blender sculpt: {o.name}, {len(o.data.vertices)} vertices at {10 * STEP} m; change {np.abs(up).mean():.2f} m mean, {np.abs(up).max():.1f} m max → terrain-sculpted.npz; .blend → {BLEND}')


main()
