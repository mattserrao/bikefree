"""The rooms behind a city's lit windows, modelled and path-traced: 14 shops and lobbies, 18 upper floors, one sheet. [tokyo, second pass, 19 Dec 2026]
(owner: "Create textures, use blender, aim for a much higher quality product" — every shop had the same shader-drawn shelves)

    python3.11 tools/blender/nippon/tokyo_rooms.py [first last]     → models/nippon/city-rooms.webp (2048²) and city-rooms-low.webp (1024²)

Each room is W × H × D metres, open at the front; the camera stands D m before the opening, its frame exactly the opening. So a point h in the room lies in the picture at
.5 + (h.xy / (W, H) − .5) · D / (D + h.z): the shader's ray meets the box, and reads the render there (city-blocks.js cbRoom). Cells 512 × 256, four across, eight down.
"""
import bpy, math, os, random, sys, tempfile, time
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TMP = os.environ.get('ROOMS_TMP') or os.path.join(tempfile.gettempdir(), 'rooms'); W, H, D = 7.2, 3.6, 5.4
_m = {}


def lin(h): h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
def mat(col, rough=.7, metal=0, emit=0, noise=0):
    k = (col, rough, metal, emit, noise)
    if k in _m: return _m[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    if noise:   # wood or stone: a streaked noise in the colour
        t = m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 6; c = t.nodes.new('ShaderNodeTexCoord'); p = t.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = (1, 9, 1) if noise == 1 else (1, 1, 1)
        r = t.nodes.new('ShaderNodeValToRGB'); q = lin(col); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = tuple(v * .6 for v in q[:3]) + (1,); r.color_ramp.elements[1].color = tuple(min(1, v * 1.25) for v in q[:3]) + (1,)
        t.links.new(c.outputs['Object'], p.inputs[0]); t.links.new(p.outputs[0], n.inputs['Vector']); t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color'])
    _m[k] = m; return m
CUBE = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]; CF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
class B:
    """Boxes, cylinders and balls gathered by material: one mesh each."""
    def __init__(s): s.g = {}
    def add(s, vs, fs, m): V, F = s.g.setdefault(m, ([], [])); o = len(V); V += vs; F += [tuple(i + o for i in f) for f in fs]
    def box(s, x0, x1, y0, y1, z0, z1, m): s.add([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z0 + (z1 - z0) * c) for a, b, c in CUBE], CF, m)
    def cyl(s, x, y, z0, z1, r, m, n=14, r1=None):
        r1 = r if r1 is None else r1; V = [(x + math.cos(i / n * 6.2832) * q, y + math.sin(i / n * 6.2832) * q, z) for z, q in ((z0, r), (z1, r1)) for i in range(n)]; s.add(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))], m)
    def ball(s, x, y, z, r, m, sq=1, n=12):
        V = [(x + r * math.cos(i / n * 6.2832) * math.sin(j / 8 * math.pi), y + r * math.sin(i / n * 6.2832) * math.sin(j / 8 * math.pi), z + r * sq * math.cos(j / 8 * math.pi)) for j in range(9) for i in range(n)]; s.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(8) for i in range(n)], m)
    def build(s):
        for m, (V, F) in s.g.items(): me = bpy.data.meshes.new('x'); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new('x', me); bpy.context.scene.collection.objects.link(o)
def light(x, y, z, w, d, e, col='#ffffff'): l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy = w, d, e; l.color = lin(col)[:3]; o = bpy.data.objects.new('l', l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o)

WARM, SOFT, COOL = '#ffc98a', '#ffe3c0', '#eef6ff'
GOODS = {'mix': ['#d8352c', '#f1c232', '#2f6fb5', '#f4f2ea', '#3f9a57', '#e8833a', '#f4f2ea', '#8a4fa0', '#e8b7c4'], 'calm': ['#e9e2d4', '#c8b79c', '#8a7459', '#3a3632', '#d8cdbd', '#a3563f', '#59656b'], 'books': ['#b5392f', '#e9e4d6', '#27466b', '#d9a53a', '#3f6a4c', '#f1ede2', '#6b3a4d', '#1f2328', '#c9d4da'], 'gold': ['#d9b25a', '#f2e6c8', '#1d1f24', '#8a1f2c', '#e9e4da']}


def shell(b, wall, floor, ceil, back=None, skirt='#2a2624'):
    b.box(-.1, 0, 0, D, 0, H, mat(wall)); b.box(W, W + .1, 0, D, 0, H, mat(wall)); b.box(0, W, D, D + .1, 0, H, back or mat(wall)); b.box(-.1, W + .1, 0, D, -.1, 0, floor); b.box(-.1, W + .1, 0, D, H, H + .1, mat(ceil))
    for x0, x1 in ((0, .02), (W - .02, W)): b.box(x0, x1, 0, D, 0, .1, mat(skirt))
def tiles(b, R, a, c, n=.6):
    for i in range(int(W / n) + 1):
        for j in range(int(D / n) + 1): b.box(i * n + .004, min(W, (i + 1) * n), j * n + .004, min(D, (j + 1) * n), -.02, .003, mat(a if (i + j) % 2 else c, .25))
def downs(b, nx, ny, e=26, col=WARM, r=.09):
    for i in range(nx):
        for j in range(ny): x, y = W * (i + .5) / nx, D * (j + .5) / ny; b.cyl(x, y, H - .02, H - .005, r, mat(col, emit=14)); light(x, y, H - .05, .16, .16, e, col)
def panels(b, nx, ny, e=36, col=COOL, w=1.2, d=.3):
    for i in range(nx):
        for j in range(ny): x, y = W * (i + .5) / nx, D * (j + .5) / ny; b.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, H - .03, H - .004, mat(col, emit=7)); light(x, y, H - .06, w, d, e, col)
def shelf(b, R, x0, x1, y0, y1, z0, z1, rows, pal, frame='#8a6a4a', fill=.9, lit=0, hmax=.8, w=(.07, .2), along='x', back=None):
    """a case of shelves against a wall, its goods in runs of a colour"""
    f = mat(frame, .5); dz = (z1 - z0) / rows
    if along == 'x': b.box(x0, x1, y1 - .02, y1, z0, z1, mat(back or frame, .6))
    else: X = x1 if x1 > W / 2 else x0; b.box(X - .01, X + .01, y0, y1, z0, z1, mat(back or frame, .6))
    for r in range(rows + 1): b.box(x0, x1, y0, y1, z0 + r * dz - .015, z0 + r * dz + .015, f)
    a0, a1 = (x0, x1) if along == 'x' else (y0, y1); n = max(1, round((a1 - a0) / 1.1))
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        b.box(*((a - .015, a + .015, y0, y1) if along == 'x' else (x0, x1, a - .015, a + .015)), z0, z1, f)
    for r in range(rows):
        a = a0 + .04
        if lit: z = z0 + (r + 1) * dz - .03; b.box(*((x0 + .05, x1 - .05, y0 + .02, y0 + .05) if along == 'x' else (x0 + .02, x0 + .05, y0 + .05, y1 - .05)), z - .01, z, mat(WARM, emit=lit))
        while a < a1 - .1:
            run = R.randint(2, 7); c = mat(R.choice(pal), .45); ww = R.uniform(*w); hh = dz * R.uniform(.45, hmax)
            for _ in range(run):
                if a + ww > a1 - .04: break
                if R.random() < fill:
                    h = hh * R.uniform(.93, 1); b.box(*((a, a + ww * .9, y0 + .03, y1 - .05) if along == 'x' else (x0 + .03, x1 - .03, a, a + ww * .9)), z0 + r * dz + .015, z0 + r * dz + .015 + h, c)
                a += ww
            a += R.uniform(0, .08)
def person(b, R, x, y, sit=0, face=None, cloth=None):
    c = mat(cloth or R.choice(['#23262c', '#2c3b60', '#e9e6de', '#7a2f36', '#8f9aa8', '#4a505a', '#b9a88c']), .8); p = mat(R.choice(['#23262c', '#2c3446', '#6b6252']), .8); sk = mat('#dba987', .6); hr = mat('#1b1614', .5); z = -.42 if sit else 0
    if not sit: b.cyl(x - .09, y, 0, .86, .075, p, 8); b.cyl(x + .09, y, 0, .86, .075, p, 8)
    else: b.box(x - .18, x + .18, y - .42, y, .42, .56, p)
    b.cyl(x, y, .84 + z, 1.42 + z, .17, c, 12, .2); b.ball(x, y, 1.42 + z, .2, c, .5); b.cyl(x, y, 1.45 + z, 1.55 + z, .055, sk, 8); b.ball(x, y, 1.65 + z, .105, sk, 1.15); b.ball(x, y + .02, 1.69 + z, .115, hr, 1.0)
    for s in (-1, 1): b.cyl(x + s * .24, y - .04, .85 + z, 1.4 + z, .05, c, 7)
def mannequin(b, x, y, z, col, skirt=None):
    w = mat('#e9e2d6', .4); b.cyl(x, y, z, z + .02, .18, mat('#b0b0b0', .3, 1)); b.cyl(x, y, z, z + .8, .015, mat('#b0b0b0', .3, 1)); c = mat(col, .8)
    b.cyl(x, y, z + .45, z + .98, .25 if skirt else .14, mat(skirt or '#2b2e36', .8), 14, .13); b.cyl(x, y, z + .95, z + 1.42, .13, c, 14, .18); b.ball(x, y, z + 1.42, .18, c, .5); b.cyl(x, y, z + 1.45, z + 1.6, .045, w, 8); b.ball(x, y, z + 1.68, .09, w, 1.25)
    for s in (-1, 1): b.cyl(x + s * .21, y, z + .85, z + 1.4, .045, c, 7)
def rack(b, R, x0, x1, y, pal):
    s = mat('#c8c8c8', .25, 1); b.cyl(x0, y, 0, 1.45, .015, s); b.cyl(x1, y, 0, 1.45, .015, s); b.box(x0, x1, y - .012, y + .012, 1.44, 1.465, s); x = x0 + .05
    while x < x1 - .08:
        c = mat(R.choice(pal), .85); h = R.uniform(.6, .95)
        for _ in range(R.randint(2, 5)):
            if x > x1 - .08: break
            b.box(x, x + .035, y - .22, y + .22, 1.42 - h, 1.4, c); x += .055
def stool(b, x, y, col='#8a5a34', h=.72): b.cyl(x, y, h - .05, h, .17, mat(col, .5)); b.cyl(x, y, 0, h, .025, mat('#2b2b2b', .3, 1)); b.cyl(x, y, 0, .02, .17, mat('#2b2b2b', .3, 1))
def table(b, x, y, w=.7, d=.7, h=.72, top='#9a6b42', leg='#2b2b2b'): b.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, h - .035, h, mat(top, .35, noise=1)); b.cyl(x, y, 0, h, .035, mat(leg, .3, 1)); b.cyl(x, y, 0, .02, .24, mat(leg, .3, 1))
def chair(b, x, y, s=1, col='#3a3f46'): c = mat(col, .7); b.box(x - .22, x + .22, y - .22, y + .22, .42, .48, c); b.box(x - .22, x + .22, y + s * .2 - .02, y + s * .2 + .02, .48, .92, c); [b.cyl(x + i * .18, y + j * .18, 0, .42, .015, mat('#2b2b2b', .3, 1), 6) for i in (-1, 1) for j in (-1, 1)]
def pendant(b, x, y, z, r=.16, col=WARM, e=24, shade='#2a2c2e', ball=False):
    b.cyl(x, y, z, H, .006, mat('#151515')); (b.ball(x, y, z, r, mat(col, emit=5)) if ball else (b.cyl(x, y, z, z + r * .9, r, mat(shade, .4), 16, r * .3), b.cyl(x, y, z - .01, z + .01, r * .8, mat(col, emit=12)))); light(x, y, z - .03 - (r if ball else 0), .2, .2, e, col)
def plant(b, R, x, y, h=1.5, pot='#d8d2c6'):
    b.cyl(x, y, 0, .42, .2, mat(pot, .6), 16, .25); g = [mat(c, .6) for c in ('#3f6b3a', '#517f45', '#2f5530')]; b.cyl(x, y, .4, h * .7, .02, mat('#5b4632'), 6)
    for i in range(46): a, e, r = R.uniform(0, 6.28), R.uniform(-.2, 1), R.uniform(.12, .42); b.ball(x + math.cos(a) * r, y + math.sin(a) * r, h * .75 + e * h * .3, R.uniform(.05, .1), R.choice(g), .5, 6)
def lantern(b, x, y, z, col='#c0281e'): b.cyl(x, y, z, H, .006, mat('#151515')); b.ball(x, y, z, .17, mat(col, emit=2.4), 1.35); b.cyl(x, y, z + .2, z + .25, .1, mat('#15120f')); b.cyl(x, y, z - .25, z - .2, .1, mat('#15120f')); light(x, y, z - .3, .2, .2, 7, '#ff9a5a')
def desk(b, R, x, y, s=1, w=1.4, person_=True):
    b.box(x - w / 2, x + w / 2, y - .35, y + .35, .7, .73, mat('#e9e6df', .4)); [b.box(x + q * (w / 2 - .03) - .02, x + q * (w / 2 - .03) + .02, y - .33, y + .33, 0, .7, mat('#9aa0a4', .4)) for q in (-1, 1)]
    for q in (-.3, .28): b.box(x + q - .26, x + q + .26, y + s * .12 - .015, y + s * .12 + .015, .86, 1.18, mat('#15171a', .3)); b.box(x + q - .24, x + q + .24, y + s * .12 - s * .02 - .002, y + s * .12 - s * .02 + .002, .88, 1.16, mat(R.choice(['#bcd4ea', '#e9eef2', '#8fb3d6']), emit=1.1)); b.box(x + q - .03, x + q + .03, y + s * .12 - .03, y + s * .12 + .03, .73, .9, mat('#15171a'))
    for _ in range(3): q = R.uniform(-.5, .5); b.box(x + q, x + q + .2, y - .25, y - .05, .73, .73 + R.uniform(.01, .12), mat(R.choice(GOODS['books']), .7))
    chair(b, x, y - s * .65, -s, '#2d3238')
    if person_ and R.random() < .45: person(b, R, x, y - s * .55, 1)
def curtain(b, x0, x1, y, col, z0=.02, z1=None):
    m = mat(col, .9); n = max(3, int((x1 - x0) / .07)); z1 = z1 or H - .1
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; b.cyl(x, y + .03 * math.sin(i * 1.9), z0, z1, .042, m, 8)
def art(b, R, x, z, w, h, y=None): y = D - .03 if y is None else y; b.box(x - w / 2, x + w / 2, y - .02, y, z - h / 2, z + h / 2, mat('#1d1d1d')); [b.box(x - w * .45 + w * .9 * R.random() * .7, x - w * .45 + w * .9 * R.uniform(.5, 1), y - .025, y - .02, z - h * .45 + h * .9 * R.random() * .6, z - h * .45 + h * .9 * R.uniform(.5, 1), mat(R.choice(GOODS['books']), .6)) for _ in range(7)]


# ------------------------------------------------------------------------------------------------ shops and lobbies (0–13)
def boutique(b, R):
    shell(b, '#ece6da', mat('#b99b74', .3, noise=1), '#f4f1ea'); downs(b, 5, 3, 20); pal = ['#e9e2d4', '#2c3b60', '#b9a88c', '#d9c3c0', '#7a2f36', '#f4f2ea', '#59656b']; rack(b, R, .5, 2.6, 3.6, pal); rack(b, R, 4.7, 6.8, 3.6, pal); shelf(b, R, 2.6, 4.6, 5.05, 5.38, .6, 2.6, 4, GOODS['calm'], '#d8cdbd', .7, 6)
    for x, c, s in ((1.1, '#d9c3c0', '#7a2f36'), (2.2, '#f4f2ea', '#b9a88c'), (5.2, '#2c3b60', '#e9e2d4'), (6.2, '#b9a88c', None)): b.box(x - .4, x + .4, .5, 1.3, 0, .14, mat('#f4f1ea', .4)); mannequin(b, x, .9, .14, c, s)
    b.box(3, 4.2, 2.2, 2.9, 0, .8, mat('#d8cdbd', .4)); [b.box(3.1 + i * .27, 3.32 + i * .27, 2.3, 2.7, .8, .9, mat(c, .9)) for i, c in enumerate(pal[:4])]; person(b, R, 4.6, 3, cloth='#23262c')
def jeweller(b, R):
    shell(b, '#3a2c27', mat('#8a7d6c', .15, noise=2), '#5b4a3c', mat('#6b1f2a', .7)); downs(b, 6, 3, 17, SOFT); br = mat('#c9a256', .25, 1)
    for x0, x1, y in ((.4, 2.8, 2.6), (4.4, 6.8, 2.6), (1.4, 5.8, 4.3)): b.box(x0, x1, y, y + .6, 0, .85, mat('#2a1f1b', .3, noise=1)); b.box(x0, x1, y, y + .6, .85, .88, br); b.box(x0, x1, y, y + .6, 1.12, 1.15, br); b.box(x0 + .03, x1 - .03, y + .05, y + .55, .9, .92, mat(SOFT, emit=2.5)); [b.cyl(x0 + .2 + i * .22, y + .3, .92, 1.02, .05, mat(R.choice(GOODS['gold']), .2, 1)) for i in range(int((x1 - x0 - .3) / .22))]
    for i in range(6): x = .7 + i * 1.15; b.box(x - .4, x + .4, D - .12, D - .02, 1.5, 2.5, mat('#f4e8d0', emit=.9)); b.ball(x, D - .16, 1.9, .12, br)
    for x in (1.1, 3.6, 6.1): b.box(x - .25, x + .25, .5, 1, 0, 1.0, mat('#f4f1ea', .3)); b.ball(x, .75, 1.14, .1, br); light(x, .75, 2.4, .1, .1, 10, SOFT)
    person(b, R, 2, 3.6, cloth='#15171a'); person(b, R, 5.4, 2.2, cloth='#e9e6de')
def konbini(b, R):
    shell(b, '#f2f3f1', mat('#dfe3e2', .15), '#f7f8f8'); panels(b, 4, 3, 46, COOL, 1.4, .22); pal = GOODS['mix']
    for y in (1.2, 2.5, 3.7): shelf(b, R, .9, 5.2, y, y + .45, .1, 1.5, 4, pal, '#e9ebea', .97, 0, .85, (.06, .14))
    shelf(b, R, .02, .55, .3, 5, .1, 2.1, 5, pal, '#e9ebea', .97, 0, .85, (.06, .14), 'y'); b.box(.6, 6, 4.75, 5.38, 0, 2.15, mat('#c9d0d2', .4)); [shelf(b, R, .7 + i * 1.3, 1.9 + i * 1.3, 4.7, 5, .3, 2, 5, ['#2f6fb5', '#d8352c', '#3f9a57', '#f4f2ea', '#f1c232', '#1f2328'], '#f4f8fa', 1, 5, .85, (.06, .08)) for i in range(4)]
    b.box(5.7, 6.2, .8, 3.4, 0, .95, mat('#f4f5f4', .4)); b.box(5.7, 5.72, .8, 3.4, .3, .7, mat('#2f8a57', .5)); [b.box(5.8, 6.1, y, y + .35, .95, 1.3, mat('#2a2d30', .4)) for y in (1.1, 2.3)]; shelf(b, R, 6.75, 7.15, .5, 3.6, .9, 2.4, 4, pal, '#e9ebea', .95, 0, .8, (.05, .09), 'y'); person(b, R, 6.45, 1.6, cloth='#2f8a57'); person(b, R, 5.4, 2.0); person(b, R, 2.2, .7)
    shelf(b, R, 1, 5, .12, .42, .1, 1.1, 3, GOODS['books'], '#e9ebea', 1, 0, .9, (.14, .2))
def izakaya(b, R):
    shell(b, '#6b4a30', mat('#5b4632', .5, noise=1), '#4a3626', mat('#7a5636', .6, noise=1)); w = mat('#b5824e', .35, noise=1); b.box(.6, 6.4, 2.9, 3.45, .92, 1.0, w); b.box(.6, 6.4, 3.1, 3.2, 0, .92, mat('#4a3424', .5, noise=1)); [stool(b, 1 + i * .72, 2.5) for i in range(8)]
    shelf(b, R, .6, 6.6, 4.95, 5.35, 1.15, 2.6, 4, ['#6b3a1f', '#2f5a3c', '#e9e2d0', '#1f2328', '#8a5a2f', '#d9b25a'], '#7a5230', .95, 3, .8, (.07, .09)); [lantern(b, .7 + i * 1.15, 2.4, 2.75) for i in range(6)]; pendant(b, 2, 3.2, 2.2); pendant(b, 5, 3.2, 2.2)
    for i in range(9): x = .7 + i * .68; b.box(x, x + .2, 4.0, 4.01, 2.3, 2.95, mat('#f1e6cc', .8)); b.box(x + .07, x + .13, 3.99, 4.0, 2.4, 2.85, mat('#2a1c14'))
    for x in (1, 1.75, 3.9, 4.6, 5.3): person(b, R, x, 2.5, 1)
    person(b, R, 3, 4.1, cloth='#f4f2ea'); person(b, R, 5.1, 4.2, cloth='#1f3558'); [b.cyl(x, 3.05, 1.0, 1.14, .045, mat('#e0a02c', .2, emit=.4)) for x in (1.2, 1.9, 3.6, 4.8, 5.5)]; table(b, 1, .9); table(b, 6, .9); [stool(b, x, y, h=.45) for x in (.5, 1.5, 5.5, 6.5) for y in (.9,)]; person(b, R, 6.5, .9, 1)
def books(b, R):
    shell(b, '#e9e0cf', mat('#9a7a52', .4, noise=1), '#efe9dc'); panels(b, 3, 3, 30, SOFT, 1.5, .2); f = '#8a6038'
    shelf(b, R, .1, 7.1, 5.0, 5.38, .1, 3, 7, GOODS['books'], f, 1, 2, .88, (.03, .06)); shelf(b, R, .02, .38, .4, 4.9, .1, 2.9, 7, GOODS['books'], f, 1, 0, .88, (.03, .06), 'y'); shelf(b, R, 6.82, 7.18, .4, 4.9, .1, 2.9, 7, GOODS['books'], f, 1, 0, .88, (.03, .06), 'y')
    for x in (1.6, 4.2): b.box(x, x + 1.5, 1.1, 2.3, 0, .75, mat('#a9793f', .4, noise=1)); [b.box(x + .05 + i * .24, x + .25 + i * .24, 1.15 + j * .38, 1.44 + j * .38, .75, .77 + R.uniform(.02, .16), mat(R.choice(GOODS['books']), .5)) for i in range(6) for j in range(3)]
    for x in (1.6, 3.6): shelf(b, R, x, x + 1.7, 3.3, 3.7, .1, 1.5, 4, GOODS['books'], f, 1, 0, .88, (.03, .06))
    person(b, R, 3.5, 1.6); person(b, R, 5.9, 3); person(b, R, 1.1, 2.9)
def cafe(b, R):
    shell(b, '#c9b79d', mat('#a07a50', .4, noise=1), '#2d2a28', mat('#4a5a52', .6)); b.box(3.6, 7, 4.1, 4.6, 0, 1.05, mat('#e4dccb', .4)); b.box(3.5, 7.1, 4.05, 4.65, 1.05, 1.1, mat('#8a5a34', .3, noise=1)); b.box(5.6, 6.5, 4.15, 4.5, 1.1, 1.55, mat('#b9bcbe', .2, 1)); shelf(b, R, 3.6, 7, 5.15, 5.38, 1.4, 2.5, 3, GOODS['calm'], '#8a5a34', .8, 5, .7, (.08, .12))
    b.box(3.7, 5.3, 4.02, 4.05, 1.1, 1.5, mat(SOFT, emit=.9)); [b.box(3.8 + i * .5, 4.2 + i * .5, 5.1, 5.12, 2.65, 3.2, mat('#23262a', .8)) for i in range(6)]; [pendant(b, 1 + i * 1.3, 1.6, 2.35, .2, shade=c) for i, c in enumerate(('#c9803a', '#2a2c2e', '#c9803a', '#2a2c2e', '#c9803a'))]; pendant(b, 4.6, 4.3, 2.3, .13); pendant(b, 6, 4.3, 2.3, .13)
    for x, y in ((.9, 1), (2.5, 1.1), (4.3, 1), (6, 1.1), (1.1, 2.9), (2.7, 3.2)): table(b, x, y); chair(b, x - .55, y, 1, '#8a5a34'); chair(b, x + .55, y, 1, '#8a5a34'); b.cyl(x, y, .72, .8, .04, mat('#f4f1ea'))
    for x, y in ((.35, 1), (3.05, 1.1), (3.75, 1), (6.55, 1.1), (1.65, 2.9)): person(b, R, x, y, 1)
    person(b, R, 4.6, 4.9, cloth='#2f4a3c'); plant(b, R, .5, 4.8, 1.9); plant(b, R, 6.8, 2.8, 1.5)
def cosmetics(b, R):
    shell(b, '#f4f0ea', mat('#f1ece4', .08, noise=2), '#faf8f4'); downs(b, 6, 4, 22, SOFT); g = mat('#d9c28f', .2, 1)
    for x in (2.2, 5): b.cyl(x, 3, 0, H, .3, mat('#faf6ee', .15), 24); b.cyl(x, 3, 1.1, 1.14, .33, g, 24); b.cyl(x, 3, 2.7, 2.74, .33, g, 24)
    for x0, x1, y, c in ((.4, 2, 1.2, '#e8b7c4'), (2.9, 4.4, 1, '#f4f1ea'), (5.4, 6.9, 1.3, '#1d1f24'), (.4, 1.7, 3.6, '#d9c28f'), (3, 4.3, 3.9, '#e8b7c4')): b.box(x0, x1, y, y + .6, 0, .9, mat(c, .2)); b.box(x0, x1, y, y + .6, .9, .93, g); b.box(x0 + .1, x1 - .1, y + .4, y + .46, .93, 1.45, mat(SOFT, emit=1.6)); [b.cyl(x0 + .12 + i * .13, y + .2, .93, .93 + R.uniform(.06, .16), .03, mat(R.choice(['#d8352c', '#e8b7c4', '#d9b25a', '#1d1f24', '#f4f2ea', '#b04a6a']), .2)) for i in range(int((x1 - x0 - .2) / .13))]
    [b.box(.6 + i * 1.6, 1.8 + i * 1.6, D - .05, D - .02, 1.1, 2.7, mat(c, emit=.8)) for i, c in enumerate(('#ffd9d0', '#fff2dc', '#e0e8ff', '#ffdcea'))]; [person(b, R, x, y, cloth=c) for x, y, c in ((1.2, 2.1, '#15171a'), (3.6, 1.95, '#15171a'), (5, 1.9, '#e9e6de'), (6.3, 2.5, '#15171a'), (2.9, 2.6, '#7a2f36'))]
def wagashi(b, R):
    shell(b, '#e6dcc4', mat('#6f6a62', .5, noise=2), '#d8c9a8', mat('#efe6d0', .8)); w = mat('#c79a62', .4, noise=1); b.box(.8, 6.4, 2.6, 3.2, 0, .95, w); b.box(.8, 6.4, 2.6, 2.62, .5, .92, mat(SOFT, emit=.7)); b.box(.75, 6.45, 2.55, 3.25, .95, 1.0, w)
    for i in range(22): x = 1 + i * .25; b.cyl(x, 2.58, .62, .68, .06, mat(R.choice(['#e8b7c4', '#9ab86a', '#f4f2ea', '#d9a53a', '#a3563f']), .6), 10)
    [b.box(.1 + i * .16, .14 + i * .16, D - .1, D - .06, .9, 3, w) for i in range(44)]; b.box(0, W, .05, .07, 2.7, 3.5, mat('#27406b', .9)); [b.ball(1.2 + i * 1.6, .03, 3.1, .18, mat('#f4f2ea', .9), .9) for i in range(4)]
    for i in range(5): pendant(b, 1.1 + i * 1.25, 2.9, 2.5, .17, ball=True, col=SOFT, e=22)
    shelf(b, R, 1, 6.2, 4.6, 4.95, .8, 2, 3, ['#f4f2ea', '#a3563f', '#27406b', '#d9b25a', '#e8b7c4'], '#b98a52', .85, 2, .7, (.12, .2)); person(b, R, 3.1, 3.8, cloth='#59656b'); person(b, R, 5.2, 3.8, cloth='#7a2f36'); person(b, R, 4.4, 1.9); plant(b, R, .5, 1.2, 1.4, '#5b4a3c')
def shoes(b, R):
    shell(b, '#d9d4cb', mat('#5b5048', .3, noise=1), '#e9e6df', mat('#3a3f46')); downs(b, 5, 3, 20, SOFT)
    for r in range(4):
        for i in range(9): x = .35 + i * .74; z = .55 + r * .62; b.box(x, x + .6, D - .3, D - .02, z, z + .5, mat('#f7efe0', emit=.45)); c = mat(R.choice(['#7a3f1f', '#1d1f24', '#b3262e', '#d9b25a', '#e9e2d4', '#2c3b60']), .35); (b.box(x + .12, x + .48, D - .38, D - .2, z + .02, z + .3, c), b.box(x + .2, x + .4, D - .32, D - .28, z + .3, z + .38, c)) if R.random() < .6 else [b.box(x + q, x + q + .11, D - .42, D - .15, z + .02, z + .12, c) for q in (.15, .32)]
    for x, y in ((1.2, 1.2), (3.6, 1.6), (6, 1.2)): b.box(x - .6, x + .6, y - .3, y + .3, 0, .45, mat('#f4f1ea', .3)); [b.box(x - .45 + i * .33, x - .25 + i * .33, y - .1, y + .12, .45, .45 + .22 * R.random() + .08, mat(R.choice(['#7a3f1f', '#1d1f24', '#b3262e', '#d9b25a']), .3)) for i in range(3)]
    b.box(2.6, 4.6, 3.1, 3.6, .2, .48, mat('#7a5a44', .6)); person(b, R, 3.1, 3.3, 1); person(b, R, 5.2, 3.2, cloth='#15171a')
def pharmacy(b, R):
    shell(b, '#f4f5f3', mat('#e9ebe8', .15), '#f8f9f8', mat('#ffd84a')); panels(b, 4, 3, 48, COOL, 1.4, .2); pal = GOODS['mix'] + ['#ffd84a', '#ff6a9a', '#39b0d8']
    for y in (.5, 2, 3.5): shelf(b, R, .6, 3.2, y, y + .5, .05, 1.7, 5, pal, '#f1f2f1', 1, 0, .9, (.05, .1)); shelf(b, R, 3.9, 6.6, y, y + .5, .05, 1.7, 5, pal, '#f1f2f1', 1, 0, .9, (.05, .1))
    shelf(b, R, .1, 7.1, 5, 5.38, .9, 2.6, 5, pal, '#f1f2f1', 1, 0, .9, (.05, .1)); [b.box(.8 + i * 1.1, 1.5 + i * 1.1, .45 + (i % 3) * 1.5, .46 + (i % 3) * 1.5, 1.8, 2.3, mat(R.choice(['#d8352c', '#ffd84a', '#39b0d8']), .6)) for i in range(5)]; person(b, R, 3.55, 1.6, cloth='#f4f2ea'); person(b, R, 3.5, 3.2); person(b, R, 6.9, 2.4)
def lobby(b, R, v=0):
    st = '#cfc4b0' if not v else '#8f8a84'; shell(b, st, mat('#b9b0a2' if not v else '#3a3c3e', .06, noise=2), '#efebe2', mat('#b08a5e' if not v else '#5b5e60', .5, noise=1 if not v else 2)); downs(b, 5, 3, 22, SOFT); b.box(1.8, 5.2, 3.9, 4.5, 0, 1.1, mat('#2a2c2e' if not v else '#e4dccb', .2)); b.box(1.8, 5.2, 3.88, 3.9, .1, .16, mat(WARM, emit=4)); person(b, R, 2.8, 4.75, cloth='#23262c'); person(b, R, 4.2, 4.75, cloth='#23262c')
    for x in (.9, 6.3): b.box(x - .25, x + .25, 2.4, 2.9, 0, H, mat(st, .3, noise=2))
    if not v: [b.box(2 + i * .5, 2.35 + i * .5, D - .1, D - .05, 1.5, 2.9, mat('#e0b46a', .25, 1)) for i in range(7)]; plant(b, R, .5, .9, 2.4); plant(b, R, 6.7, .9, 2.4)
    else: art(b, R, 3.6, 2.2, 3, 1.4); [b.box(x - .8, x + .8, 1.4, 2.1, .1, .42, mat('#7a5a44', .7)) for x in (2, 5.2)]; [b.box(x - .8, x + .8, 2.0, 2.15, .42, .8, mat('#7a5a44', .7)) for x in (2, 5.2)]; person(b, R, 1.7, 1.9, 1)
    person(b, R, 3.9, 2.6, cloth='#2c3446'); person(b, R, 5.9, 1.6, cloth='#4a505a')
def flowers(b, R):
    shell(b, '#e4ded2', mat('#8a8d8c', .4, noise=2), '#f1ede4', mat('#5f7a68')); downs(b, 4, 3, 26, SOFT); fl = ['#e24a5f', '#f4f2ea', '#f2b23a', '#e88fb0', '#8a5fb0', '#f0e07a', '#ff7a4a']
    for y, z in ((.7, .1), (1.3, .45), (3.6, .1), (4.2, .5), (4.8, .9)):
        b.box(.4, 6.8, y - .28, y + .28, 0, z, mat('#a9814f', .5, noise=1))
        for i in range(11):
            x = .7 + i * .58; b.cyl(x, y, z, z + .34, .13, mat('#c9cdcc', .3, .8), 12, .17); c = mat(R.choice(fl), .6); g = mat('#4a7a3f', .7)
            for _ in range(20): a, r = R.uniform(0, 6.28), R.uniform(0, .22); zz = z + .5 + R.uniform(0, .28); b.ball(x + math.cos(a) * r, y + math.sin(a) * r, zz, .05, c if R.random() < .72 else g, .8, 6)
    person(b, R, 3.4, 2.4, cloth='#3f5a44'); person(b, R, 5.2, 2.1); plant(b, R, .4, 2.6, 2.2); plant(b, R, 6.8, 2.6, 2)
def lobby2(b, R): lobby(b, R, 1)

# ------------------------------------------------------------------------------------------------ upper floors (14–31)
def office(v):
    def f(b, R):
        shell(b, ['#e9e8e2', '#dfe2e2', '#e4ddd0'][v], mat(['#6b7278', '#5a6468', '#8a7d6c'][v], .9), '#f4f4f1'); panels(b, 4, 3, [34, 30, 26][v], [COOL, '#f6f9ff', SOFT][v], 1.3, .28)
        for y, s in (((1.2, 1), (2.0, -1), (3.7, 1), (4.5, -1)) if v != 2 else ((1.6, 1), (3.8, -1))): [desk(b, R, x, y, s) for x in (1, 2.5, 4.7, 6.2)]
        shelf(b, R, .2, 3, 5.1, 5.36, .1, 1.9, 5, ['#e9e6df', '#27466b', '#b5392f', '#3f6a4c', '#d9d6cc'], '#c9cdcf', 1, 0, .85, (.06, .08)); plant(b, R, 6.8, 5, 1.7) if v != 1 else art(b, R, 5, 1.9, 1.8, 1); person(b, R, 3.6, 2.9)
    return f
def meeting(b, R):
    shell(b, '#dcd8cf', mat('#59626a', .9), '#f4f3ef', mat('#8a6a48', .5, noise=1)); downs(b, 5, 3, 22, SOFT); b.box(1.4, 5.8, 2, 3.4, .7, .75, mat('#b58a58', .3, noise=1)); b.box(2, 5.2, 2.5, 2.9, 0, .7, mat('#2b2e33'))
    for i in range(5): x = 1.9 + i * .85; chair(b, x, 1.65, -1); chair(b, x, 3.75, 1); (person(b, R, x, 1.7, 1) if R.random() < .5 else None), (person(b, R, x, 3.9, 1) if R.random() < .6 else None)
    b.box(2.2, 5, D - .06, D - .02, 1.3, 2.8, mat('#cfe0ef', emit=1.4)); person(b, R, 5.6, 4.7, cloth='#23262c'); plant(b, R, .6, 4.8, 1.8)
def dining(v):
    def f(b, R):
        if v: shell(b, '#3a2a26', mat('#4a3426', .5, noise=1), '#241c1a', mat('#5b1f28'))
        else: shell(b, '#d9cbb3', mat('#a9814f', .4, noise=1), '#e9e0cf', mat('#c9a878', .6, noise=1))
        for i in range(4):
            for y in (1.2, 3.2): x = 1 + i * 1.75; table(b, x, y, .9, .8, top='#f4f1ea' if v else '#9a6b42'); chair(b, x - .7, y, 1, '#6b2a30' if v else '#8a5a34'); chair(b, x + .7, y, 1, '#6b2a30' if v else '#8a5a34'); pendant(b, x, y, 2.2, .2 if v else .24, e=20, ball=not v); (person(b, R, x - .65, y, 1), person(b, R, x + .65, y, 1)) if R.random() < .6 else None; b.cyl(x, y, .72, .9, .035, mat('#f4e8d0', .1))
        shelf(b, R, 1.4, 5.8, 5, 5.35, 1, 2.6, 4, ['#1f3a2a', '#3a1f1c', '#d9b25a', '#1d1f24', '#6b3a1f'], '#4a3020', .95, 4, .8, (.07, .09)); person(b, R, 4, 4.5, cloth='#f4f2ea')
    return f
def flat(v):
    def f(b, R):
        wl = ['#efe8da', '#e4ddd4', '#f1ede4', '#d9dcd6'][v]; shell(b, wl, mat(['#b58a58', '#8a6a48', '#c9a878', '#a9825a'][v], .4, noise=1), '#f4f1ea'); pendant(b, [2.4, 4.8, 3.6, 2][v], 2.4, 2.4, .3, SOFT, 60, ball=True); light(W / 2, 3, H - .1, 2, 2, 30, WARM)
        x = [1.2, 4.2, 2.4, 3.8][v]; c = ['#59656b', '#a3563f', '#c9b79d', '#3f5a6b'][v]; b.box(x, x + 2, 3.9, 4.7, .1, .45, mat(c, .9)); b.box(x, x + 2, 4.55, 4.8, .45, .9, mat(c, .9)); [b.box(x + q, x + q + .4, 4.4, 4.6, .45, .8, mat(R.choice(['#d9a53a', '#e9e2d4', '#7a2f36']), .9)) for q in (.1, 1.4)]
        table(b, x + 1, 2.9, 1.1, .6, .38); shelf(b, R, [4.6, .2, 5, .4][v], [6.8, 2.6, 7, 2.6][v], 5, 5.36, .1, 2.1, 5, GOODS['books'] + GOODS['calm'], '#a9814f', .8, 0, .8, (.04, .1)); art(b, R, x + 1, 2.1, .9, .7); b.box(*([5, 6.4] if v % 2 == 0 else [.6, 2]), 2.2, 2.25, .75, 1.5, mat('#9ec3ea', emit=1.6)); plant(b, R, [.5, 6.7, .6, 6.6][v], 1.2, 1.6)
        curtain(b, .05, [1.2, .7, .5, 1.6][v], .12, ['#e9e2d4', '#8fa3a8', '#d9c3a8', '#e4e0d6'][v]); curtain(b, W - [1, 1.5, 2.4, .7][v], W - .05, .12, ['#e9e2d4', '#8fa3a8', '#d9c3a8', '#e4e0d6'][v]); person(b, R, x + .6, 4.3, 1) if v != 2 else person(b, R, 4.8, 2.6)
    return f
def sheers(b, R): flat(0)(b, R); curtain(b, 0, W, .08, '#f1e9d8')
def hotel(v):
    def f(b, R):
        shell(b, ['#d9c9ae', '#c4b7a4'][v], mat(['#8a6f5a', '#4a5560'][v], .95), '#efe9dc', mat(['#7a5a40', '#5f4a3a'][v], .5, noise=1)); x = [2.2, 4.4][v]; b.box(x - 1, x + 1, 3.2, 5.2, .15, .5, mat('#4a3a30')); b.box(x - .98, x + .98, 3.15, 5.2, .5, .72, mat('#f7f4ee', .9)); b.box(x - .98, x + .98, 3.14, 3.8, .72, .75, mat(['#7a2f36', '#2c4a5a'][v], .9)); [b.box(x + q - .35, x + q + .35, 4.8, 5.2, .72, .95, mat('#ffffff', .9)) for q in (-.48, .48)]; b.box(x - 1.3, x + 1.3, 5.25, 5.38, .5, 1.6, mat('#3a2c24', .5))
        for q in (-1.4, 1.4): b.box(x + q - .22, x + q + .22, 4.8, 5.2, 0, .55, mat('#4a3424', .4)); b.cyl(x + q, 5, .55, .85, .03, mat('#c9a256', .2, 1)); b.cyl(x + q, 5, .85, 1.12, .18, mat(WARM, emit=6), 16, .13); light(x + q, 4.95, 1.3, .2, .2, 34, WARM)
        light(W / 2, 2, H - .1, 2, 1, 26, WARM); xx = [5.4, 1.4][v]; b.box(xx - .7, xx + .7, 4.7, 5.2, .7, .75, mat('#6b4a30', .3)); b.box(xx - .5, xx + .5, 5.3, 5.36, 1, 1.6, mat('#15171a', .2)); table(b, xx, 1.8, .6, .6, .5); chair(b, xx - .7, 1.8, 1, '#8a6f5a'); chair(b, xx + .7, 1.8, 1, '#8a6f5a'); curtain(b, .03, .9, .15, ['#b59a72', '#6b7278'][v]); curtain(b, W - .9, W - .03, .15, ['#b59a72', '#6b7278'][v]); person(b, R, xx - .6, 1.8, 1) if v else None
    return f
def salon(b, R):
    shell(b, '#efece6', mat('#c9b79d', .3, noise=1), '#f7f5f0'); downs(b, 5, 3, 24, SOFT)
    for i in range(4): x = .9 + i * 1.8; b.box(x - .4, x + .4, D - .06, D - .02, .9, 2.4, mat('#9fb0b8', .05, 1)); b.box(x - .45, x + .45, D - .04, D - .01, .85, 2.45, mat(WARM, emit=2)); b.cyl(x, 4, 0, .5, .05, mat('#b9bcbe', .2, 1)); b.box(x - .3, x + .3, 3.7, 4.2, .5, .62, mat('#23262a', .4)); b.box(x - .3, x + .3, 3.66, 3.74, .62, 1.15, mat('#23262a', .4)); (person(b, R, x, 4, 1), person(b, R, x + .1, 3.3, cloth='#15171a')) if i % 2 == 0 else None
    shelf(b, R, .02, .3, .6, 3, .4, 2, 4, GOODS['calm'], '#e9e2d4', .9, 0, .7, (.06, .08), 'y'); plant(b, R, 6.6, 1, 1.9)
def gallery(b, R):
    shell(b, '#f4f3ef', mat('#b9b6ae', .2, noise=2), '#fafaf8'); downs(b, 6, 2, 24, SOFT); art(b, R, 1.4, 1.8, 1.3, 1.6); art(b, R, 3.6, 1.8, 2, 1.3); art(b, R, 5.9, 1.8, 1.3, 1.6); b.box(3.2, 3.9, 2.2, 2.9, 0, 1, mat('#ffffff')); b.ball(3.55, 2.55, 1.35, .32, mat('#a3563f', .3)); person(b, R, 2.4, 3.6); person(b, R, 5.2, 3.9)
def school(b, R):
    shell(b, '#e9ead9', mat('#b59468', .4, noise=1), '#f4f4ef', mat('#e4e6da')); panels(b, 3, 3, 34, COOL, 1.4, .25); b.box(1.6, 5.6, D - .05, D - .02, 1, 2.3, mat('#2f5a48', .8)); [(b.box(.8 + i * 1.3 - .35, .8 + i * 1.3 + .35, y - .22, y + .22, .68, .72, mat('#d9b98a', .4)), person(b, R, .8 + i * 1.3, y - .4, 1) if R.random() < .5 else chair(b, .8 + i * 1.3, y - .4, -1, '#8a6a48')) for i in range(5) for y in (1.2, 2.4, 3.6)]; person(b, R, 5.9, 4.8, cloth='#2c3446')
def stock(b, R):
    shell(b, '#c9c6bc', mat('#8a8d8c', .6), '#dcdad2'); panels(b, 2, 2, 22, COOL, 1.2, .16); [shelf(b, R, .3, 6.9, y, y + .5, .1, 2.6, 5, ['#b98a5a', '#c9a070', '#a9794a', '#e9e2d4', '#8f9aa8'], '#8f9498', .9, 0, .85, (.28, .5)) for y in (2.4, 4.7)]
def gym(b, R):
    shell(b, '#3a3f46', mat('#2a2d30', .6), '#2d3034', mat('#d8552c')); panels(b, 4, 2, 36, COOL, 1.6, .12)
    for i in range(5): x = .9 + i * 1.35; b.box(x - .4, x + .4, .9, 2.5, .05, .22, mat('#15171a', .5)); [b.box(x + q - .03, x + q + .03, .95, 1.05, .2, 1.3, mat('#b9bcbe', .3, 1)) for q in (-.4, .4)]; b.box(x - .4, x + .4, .9, 1, 1.2, 1.5, mat('#9ec3ea', emit=.8)); person(b, R, x, 1.8) if i % 2 == 0 else None
    shelf(b, R, .5, 6.7, 4.8, 5.3, .2, 1.2, 2, ['#15171a', '#d8552c', '#59656b'], '#59656b', .9, 0, .5, (.16, .22))

ROOMS = [boutique, jeweller, konbini, izakaya, books, cafe, cosmetics, wagashi, shoes, pharmacy, lobby, flowers, lobby2, gallery,
         office(0), office(1), office(2), meeting, dining(0), dining(1), flat(0), flat(1), flat(2), flat(3), sheers, hotel(0), hotel(1), salon, school, stock, gym, office(1)]


FILL = {2: 120, 3: 130, 9: 120, 19: 110, 24: 0, 5: 60, 7: 60, 25: 45, 26: 45, 12: 40, 1: 40}
def fill(e, i):   # the street's own light falling in: what faces the window is not black
    if e: light(W / 2, -.4, 2.4, 6.5, 1.6, e, SOFT); bpy.context.scene.collection.objects[-1].rotation_euler = (math.pi / 2 + .15, 0, 0); bpy.context.scene.collection.objects[-1].visible_camera = False
    if i == 24: light(W / 2, 2.2, 1.9, 6, 3, 420, WARM); bpy.context.scene.collection.objects[-1].rotation_euler = (-math.pi / 2, 0, 0)


def render(i):
    global _m; _m = {}; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; b = B(); ROOMS[i](b, random.Random(100 + i * 7)); b.build(); fill(FILL.get(i, 14), i)
    c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.lens = 36 * D / W; c.clip_start = D * .995; o = bpy.data.objects.new('c', c); o.location = (W / 2, -D, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); s.collection.objects.link(o); s.camera = o
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.3, .4, .6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    s.render.engine = 'CYCLES'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.threads_mode = 'AUTO'; s.render.resolution_x, s.render.resolution_y = 640, 320; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('EXPO', '-.1'))
    s.render.filepath = f'{TMP}/r{i:02d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(f'room {i} {time.time() - t:.0f} s', flush=True)


def sheet():
    import cv2, numpy as np
    out = np.zeros((2048, 2048, 3), np.uint8)
    for i in range(32): im = cv2.imread(f'{TMP}/r{i:02d}.png'); x, y = i % 4 * 512, i // 4 * 256; out[y:y + 256, x:x + 512] = cv2.resize(im, (512, 256), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(ROOT, 'models/nippon/city-rooms.webp'), out, [cv2.IMWRITE_WEBP_QUALITY, 84]); cv2.imwrite(os.path.join(ROOT, 'models/nippon/city-rooms-low.webp'), cv2.resize(out, (1024, 1024), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 82])


if __name__ == '__main__':
    a = [int(x) for x in sys.argv[1:] if x.isdigit()]; os.makedirs(TMP, exist_ok=True)
    if 'sheet' not in sys.argv: [render(i) for i in (a if 'only' in sys.argv else range(*(a if len(a) == 2 else (0, 32))))]
    if all(os.path.exists(f'{TMP}/r{i:02d}.png') for i in range(32)): sheet()
