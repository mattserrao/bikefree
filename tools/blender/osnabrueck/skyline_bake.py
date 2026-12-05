"""Osnabrück · the old town's skyline impostor (pass 2, item 9). A Blender render of the REAL kits: the Dom, St. Marien, the Rathaus,
the Theater and St. Katharinen (models/osnabrueck/altstadt.json, level 1), placed by their anchors, seen from the
west — the Westerberg and the stick's side — in a low warm light; an orthographic camera, Cycles on the CPU, transparent film.
Writes textures/os-skyline.png (RGBA) and js/world/toolbox/city/osnabrueck/skyline-plans.js (the card's size and place).

    $BLENDER_PY tools/blender/osnabrueck/skyline_bake.py
"""
import bpy, bmesh, base64, json, math, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PX_W = 2048
ASSETS = [('altstadt', 'os_altstadt_dom'), ('altstadt', 'os_altstadt_marien'), ('altstadt', 'os_altstadt_rathaus'), ('altstadt', 'os_altstadt_theater')]   # (St. Katharinen's 103 m tower is kept as the kit itself beyond FAR_M: gates.js SKYLINE)


def anchors():
    a = {}
    for m in re.finditer(r'(os_altstadt_\w+): \{ lat: ([\d.]+), lon: ([\d.]+)', open(os.path.join(ROOT, 'js/world/toolbox/city/osnabrueck/altstadt-plans.js')).read()):
        a[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    a['os_gates_katharinen'] = (52.2732056, 8.042836)
    return a


def load(file, name):
    d = json.load(open(os.path.join(ROOT, 'models', 'osnabrueck', file + '.json'))); sc = d['positionScale']; p = d['assets'][name]
    pos = np.frombuffer(base64.b64decode(p['position']), np.int16).astype(np.float32).reshape(-1, 3) / sc
    col = np.frombuffer(base64.b64decode(p['color']), np.uint8).astype(np.float32).reshape(-1, 3) / 255.0
    return pos, col


def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; A = anchors(); lat0, lon0 = A['os_altstadt_dom']
    mx, my = 111320.0 * math.cos(math.radians(lat0)), 111132.0
    mat = bpy.data.materials.new('m'); mat.use_nodes = True; nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    nt.links.new(at.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = .9
    mn = [1e9, 1e9, 1e9]; mxv = [-1e9, -1e9, -1e9]
    for file, name in ASSETS:
        pos, col = load(file, name + '-lod1' if (name + '-lod1') in json.load(open(os.path.join(ROOT, 'models', 'osnabrueck', file + '.json')))['assets'] else name)
        lat, lon = A[name]; ox, oy = (lon - lon0) * mx, (lat - lat0) * my
        v = np.stack([pos[:, 0] + ox, -pos[:, 2] + oy, pos[:, 1]], 1)   # (kit: x east, y up, z = −north → x east, y north, z up)
        n = len(v) // 3
        me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)]); me.update()
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c4 = np.concatenate([lin(col), np.ones((len(col), 1), np.float32)], 1)
        ca.data.foreach_set('color', c4.ravel()); me.materials.append(mat)
        ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
        mn = [min(a, b) for a, b in zip(mn, v.min(0))]; mxv = [max(a, b) for a, b in zip(mxv, v.max(0))]
    top = mxv[2]
    # the view: from the west, the horizontal axis north-south (south on the right), the card's base at the kits' foot (z = 0 − a margin below the plinths)
    y0, y1 = mn[1] - 15, mxv[1] + 15; Wm = y1 - y0; Hm = top + 8
    PX_H = int(round(PX_W * Hm / Wm))
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.render.film_transparent = True
    try: sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = PX_W, PX_H; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = Wm; cam.clip_start = 1; cam.clip_end = 2000
    co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (mn[0] - 600, (y0 + y1) / 2 * -1 * 0 + (y0 + y1) / 2, Hm / 2)
    co.rotation_euler = (math.pi / 2, 0, -math.pi / 2)   # looking along +x (east), up +z
    cam.shift_y = 0
    # a low warm sun from the west-south-west, a cool sky fill
    sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.4; sun.color = (1.0, .86, .66); sun.angle = math.radians(2)
    so = bpy.data.objects.new('s', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(68), 0, math.radians(-62))
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.46, .56, .70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75; sc.world = w
    out = os.path.join(ROOT, 'textures', 'os-skyline.png'); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    # the card's centre (the middle of the view, lat/lon) and its size
    cy = (y0 + y1) / 2; lat = lat0 + cy / my
    js = ['// Generated by tools/blender/osnabrueck/skyline_bake.py — do not edit. The skyline card (textures/os-skyline.png, a Blender render',
          '// of the Dom, St. Marien, the Rathaus and the Theater from the west): its centre on the ground, size in metres.',
          f'export const SKYLINE_CARD = {{ lat: {lat:.7f}, lon: {lon0:.7f}, W: {Wm:.1f}, H: {Hm:.1f}, px: [{PX_W}, {PX_H}] }};']
    open(os.path.join(ROOT, 'js/world/toolbox/city/osnabrueck/skyline-plans.js'), 'w').write('\n'.join(js) + '\n')
    print('card', Wm, Hm, PX_H)


if __name__ == '__main__': main()
