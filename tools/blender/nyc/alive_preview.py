"""A contact sheet of the alive kit (tools/.cache/nyc-alive-kit.png): every asset in a grid, Workbench, object colours.
    $BLENDER_PY tools/blender/nyc/alive_preview.py [out.png]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kitlib as K
import alive as A
K.reset()
groups = [('bench', A.bench()), ('bin', A.litter('#202322')), ('rec', A.litter('#2f5a3a', '#2e6fa8')), ('sign', A.sign()), ('cart', A.cart('#f2c21b', '#1f5fb0')),
          ('carriage', A.carriage()), ('horse', A.horse('#d9d4ca', '#ece8e0', legs=True)), ('pedicab', A.pedicab()), ('parks', A.parkscart()), ('scooter', A.scooter()),
          ('erratic', A.erratic(37, 1.6, '#86847f')), ('leaves', A.leafpile()), ('hawk', A.hawk()), ('lebow', A.lebow()), ('engineers', A.engineers()), ('dock', A.dock()),

          ]
if 'small' not in sys.argv: groups += [('sherman', A.sherman()), ('maine', A.maine()), ('tavern', A.tavern())]
else: groups = groups[:13]
x = 0
for name, objs in groups:
    big = name in ('tavern',); w = 46 if big else 20 if name in ('maine', 'sherman', 'engineers', 'dock') else 5
    for o in objs:
        o.location = (o.location[0] + x + w / 2, o.location[1], o.location[2])
        t = o.get('tint', [.8, .8, .8]); o.color = (t[0], t[1], t[2], 1)
    x += w
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_shadows = True
sc.render.resolution_x, sc.render.resolution_y = 2400, 700
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = x * 1.02
cam.location = (x / 2, -80, 30) if 'small' not in sys.argv else (x / 2 - 8, -40, 22); cam.rotation_euler = (math.radians(72), 0, math.radians(-12 if 'small' in sys.argv else 0))
sc.render.filepath = sys.argv[-1] if sys.argv[-1].endswith('.png') else os.path.join(K.ROOT, 'tools/.cache/nyc-alive-kit.png')
bpy.ops.render.render(write_still=True)
