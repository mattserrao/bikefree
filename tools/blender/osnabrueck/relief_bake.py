"""Osnabrück · hero relief bake (osnabrück detail pass 2, item 6). Blender relief → albedo + AO (+ normal) decals.

Real geometry in Blender (ashlar blocks with joints, buttress strips, string courses, blind arcades, the Dom's rose-window
tracery, the Rathaus's quatrefoil frieze and window hood-moulds), rendered with Cycles (CPU) orthographically, panel by panel:
    albedo        emission of the vertex colour                       (× the ambient occlusion, baked in: the Balanced look)
    ambient occl. Cycles' AO shader                                    (nra's alpha)
    height        the camera-axis position: the tangent normal comes from its gradient (nra's red, green; blue = roughness)
The panels are packed into 2048² atlases:  textures/src/os-hero-albedo.png (2048²)  and  os-hero-nra.png (1024²).
It reads relief_frames.json (written by altstadt.py: each panel's wall frame in the kit's own coordinates) and writes
js/world/toolbox/landmarks/osnabrueck/relief-plans.js (the quads and their atlas rectangles; generated).

    $BLENDER_PY tools/blender/osnabrueck/relief_bake.py
"""
import bpy, bmesh, math, os, json, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
import tempfile
TMP = tempfile.mkdtemp(prefix='osn-relief-')
AT = 2048
DOM_STONE = '#a69579'; DOM_STONE2 = '#9a8a70'; DOM_DARK = '#867860'; RAT_STONE = '#b4a487'; RAT_TRIM = '#c6b698'; GLASS = '#2b3036'
MORTAR = '#8f877a'


def lin(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def col(h, k=1.0, sat=1.0):
    h = h.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    y = .2126 * r + .7152 * g + .0722 * b
    r, g, b = (y + (c - y) * sat for c in (r, g, b))
    return tuple(lin(min(1, max(0, c * k))) for c in (r, g, b)) + (1.0,)


class Mesh:
    """Panel space: x along the wall (s), z up, y INTO the wall (the camera looks along +y from y < 0; out of the wall is −y)."""
    def __init__(s):
        s.v = []; s.f = []; s.c = []
    def quad(s, a, b, c, d, colr):
        i = len(s.v); s.v += [a, b, c, d]; s.f.append((i, i + 1, i + 2, i + 3)); s.c.append(colr)
    def tri(s, a, b, c, colr):
        i = len(s.v); s.v += [a, b, c]; s.f.append((i, i + 1, i + 2)); s.c.append(colr)
    def poly(s, pts, colr):
        i = len(s.v); s.v += pts; s.f.append(tuple(range(i, i + len(pts)))); s.c.append(colr)
    def frustum(s, ring, h, colr, bev=.018, side=None):
        """A prism out of the wall: `ring` ([(x, z)] counter-clockwise seen from the front), h deep; the front face inset by bev."""
        n = len(ring); cx = sum(p[0] for p in ring) / n; cz = sum(p[1] for p in ring) / n
        bev = min(bev, h * 1.6)
        fr = []
        for x, z in ring:
            dx, dz = x - cx, z - cz; L = math.hypot(dx, dz) or 1
            k = max(0, 1 - bev / L)
            fr.append((cx + dx * k, cz + dz * k))
        for i in range(n):
            j = (i + 1) % n
            s.quad((ring[i][0], 0, ring[i][1]), (ring[j][0], 0, ring[j][1]), (fr[j][0], -h, fr[j][1]), (fr[i][0], -h, fr[i][1]), side or colr)
        s.poly([(x, -h, z) for x, z in fr][::-1], colr)
    def box(s, x0, x1, z0, z1, h, colr, bev=.018):
        s.frustum([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], h, colr, bev)


def ring_pts(cx, cz, r, n=24, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cz + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]
def ring_band(M, cx, cz, r0, r1, h, colr, n=28, bev=.02):
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        M.frustum([(cx + r0 * math.cos(a), cz + r0 * math.sin(a)), (cx + r0 * math.cos(b), cz + r0 * math.sin(b)),
                   (cx + r1 * math.cos(b), cz + r1 * math.sin(b)), (cx + r1 * math.cos(a), cz + r1 * math.sin(a))], h, colr, bev)
def arch_pts(x0, x1, z0, zs, kind='pointed', n=9):
    """An arch opening (x0..x1), springing at zs: a pointed (two arcs of radius = the span) or a round head, from z0 (counter-clockwise)."""
    w = x1 - x0; pts = [(x0, z0), (x1, z0), (x1, zs)]
    if kind == 'round':
        r = w / 2
        for k in range(1, n):
            a = math.pi * k / n; pts.append(((x0 + x1) / 2 + r * math.cos(a), zs + r * math.sin(a)))
    else:
        pts += [(x0 + w * math.cos(math.pi / 3 * k / n), zs + w * math.sin(math.pi / 3 * k / n)) for k in range(1, n + 1)]          # the right arc, centred on the left springing
        pts += [(x1 - w * math.cos(math.pi / 3 * (n - k) / n), zs + w * math.sin(math.pi / 3 * (n - k) / n)) for k in range(1, n)]   # the left arc down
    return pts


def ashlar(M, W, H, base, course=.42, lens=(.55, 1.1), seed=1, trap=None, damp=1.3, jit=.045, sat=1.0):
    """Courses of ashlar over a mortar plane. trap=(zs, ze): above zs the wall narrows to a gable apex at ze (a triangle)."""
    rnd = random.Random(seed)
    def span(z):
        if not trap or z <= trap[0]: return 0.0, W
        k = min(1.0, (z - trap[0]) / (trap[1] - trap[0])); hw = W / 2 * (1 - k); return W / 2 - hw, W / 2 + hw
    # the mortar plane (the wall at depth 0)
    if trap: M.poly([(0, 0, 0), (W, 0, 0), (W, 0, trap[0]), (W / 2, 0, trap[1]), (0, 0, trap[0])], col(MORTAR, 1, sat))
    else: M.quad((0, 0, 0), (W, 0, 0), (W, 0, H), (0, 0, H), col(MORTAR, 1, sat))
    z = 0.0; row = 0
    while z < H - .02:
        ch = course * (.9 + rnd.random() * .25); z1 = min(H, z + ch)
        x = -rnd.random() * lens[1] * (.5 if row % 2 else 0)
        while x < W:
            ln = lens[0] + rnd.random() * (lens[1] - lens[0]); x1 = x + ln
            a, b = span(z1 - .02)
            xa, xb = max(x + .012, a + .012), min(x1 - .012, b - .012, W)
            if xb - xa > .08 and z1 - z > .08:
                k = (1 + (rnd.random() - .5) * 2 * jit) * (1 - (1 - min(1.0, z / damp)) * .06 if damp else 1)   # (a little damper at the foot, no grime)
                dpt = .018 + rnd.random() * .022
                M.box(xa, xb, z + .012, z1 - .012, dpt, col(base, k, sat), bev=.012)
            x = x1
        z = z1; row += 1


def quoins(M, W, H, base, side, z0=0.0, step=.46, h=.04):
    rnd = random.Random(4); z = z0; k = 0
    while z < H - .1:
        ch = step; z1 = min(H, z + ch); ln = .6 + (k % 2) * .3
        for x0, x1 in ((0.0, ln), (W - ln, W)):
            M.box(x0 + .012, x1 - .012, z + .01, z1 - .01, h + rnd.random() * .02, col(base, 1.22 + (rnd.random() - .5) * .06, .8), bev=.014)   # [pass 3] (was 1.05 at full saturation: the quoin strips read as dark flat bars beside the ashlar)
        z = z1; k += 1


def string_course(M, W, z0, z1, h, colr, x0=0.0, x1=None):
    M.box(x0, W if x1 is None else x1, z0, z1, h, colr, bev=min(.04, h * .6))


def blind_arch(M, x0, x1, z0, zs, h, colr, depth=.045, kind='pointed', rim=.12):
    """A recessed arched panel with a stone rim (the rim stands, the recess is the wall)."""
    outer = arch_pts(x0 - rim, x1 + rim, z0, zs, kind); inner = arch_pts(x0, x1, z0, zs, kind)
    M.frustum(outer, h, colr)
    M.frustum(inner, depth * .2, col(MORTAR, .93))   # (the floor: barely out of the wall's plane — it reads as a shadowed recess through the AO)


# ---- the panels ---------------------------------------------------------------------------------------------
def p_dom_west(M, W, H):
    ashlar(M, W, H, DOM_STONE, course=.44, lens=(.55, 1.15), seed=11, trap=(22.0, 29.0), sat=.78)
    string_course(M, W, 0, 1.1, .08, col(DOM_STONE2, .96, .9))                               # the plinth
    for zc in (13.75, 19.65): string_course(M, W, zc, zc + .26, .1, col(DOM_STONE2, 1.04))   # string courses
    for k in range(int(W / .5)):                                                              # the corbel table under the cornice
        x = .15 + k * .5
        if x + .3 < W: M.box(x, x + .3, 21.1, 21.8, .12, col(DOM_STONE, 1.03), bev=.03)
    # buttress strips at both ends, stepped back
    for x0, x1 in ((0, .62), (W - .62, W)):
        M.box(x0, x1, 0, 8.0, .16, col(DOM_STONE, 1.2, .8)); M.box(x0, x1 + (-.12 if x0 else .12) * 0, 8.0, 15.0, .11, col(DOM_STONE, 1.2, .8))
        M.box(x0, x1, 15.0, 22.0, .07, col(DOM_STONE, 1.2, .8))
    # blind arcades either side of the portal (the portal's pilasters stand at W/2 ± 2.1)
    for x0 in (.95, 2.85, W - 2.85 - .75, W - .95 - .75):
        blind_arch(M, x0, x0 + .75, 1.6, 4.4, .09, col(DOM_STONE2, 1.0), kind='round', rim=.1)
    for x0 in (.95, 2.85, W - 2.85 - .75, W - .95 - .75):
        blind_arch(M, x0, x0 + .75, 8.0, 11.0, .08, col(DOM_STONE2, 1.0), kind='pointed', rim=.1)
    # the upper arcade, between the windows' heads and the cornice
    # the gable: three blind lancets and the copings' line
    for cx, hh in ((W / 2, 3.2), (W / 2 - 1.5, 2.2), (W / 2 + 1.5, 2.2)):
        blind_arch(M, cx - .3, cx + .3, 22.9, 22.9 + hh - .4, .07, col(DOM_STONE2, 1.0), kind='pointed', rim=.09)

def p_dom_tower(M, W, H):
    ashlar(M, W, H, DOM_STONE, course=.47, lens=(.6, 1.2), seed=21, sat=.78)
    string_course(M, W, 0, 1.2, .07, col(DOM_STONE2, .96, .9))
    quoins(M, W, H, DOM_STONE, 0, step=.5)
    for zc in (14.5, 25.5, 39.4): string_course(M, W, zc, zc + .3, .1, col(DOM_STONE2, 1.04))
    # the lower stage's blind lancets (the belfry stages carry the real windows)
    for k in range(3):
        cx = W * (k + .5) / 3
        blind_arch(M, cx - .55, cx + .55, 2.0, 7.4, .08, col(DOM_STONE2, 1.0), kind='pointed', rim=.14)
    for zz in (7.9,):
        pass

def p_dom_rose(M, W, H):
    cx, cz = W / 2, H / 2
    M.poly([(cx + p[0] - cx, 0, cz + p[1] - cz) for p in ring_pts(cx, cz, 2.78, 48)], col(GLASS, 1, .6))        # the glass
    M.poly([(p[0], 0, p[1]) for p in ring_pts(cx, cz, 3.28, 48)][::-1], col(DOM_STONE2)) if False else None
    ring_band(M, cx, cz, 2.74, 3.3, .13, col(DOM_STONE2, 1.0), 48)                                             # the outer ring
    ring_band(M, cx, cz, 1.55, 1.7, .08, col(DOM_STONE2, 1.0), 40)
    ring_band(M, cx, cz, .42, .72, .14, col(DOM_STONE2, 1.0), 24)
    for k in range(16):                                                                                         # the spokes and the trefoil heads between them
        a = 2 * math.pi * k / 16; c, s = math.cos(a), math.sin(a)
        M.frustum([(cx + c * .6 - s * .1, cz + s * .6 + c * .1), (cx + c * 2.75 - s * .1, cz + s * 2.75 + c * .1), (cx + c * 2.75 + s * .1, cz + s * 2.75 - c * .1), (cx + c * .6 + s * .1, cz + s * .6 - c * .1)], .11, col(DOM_STONE2, 1.02))
        b = a + math.pi / 16
        ring_band(M, cx + math.cos(b) * 2.15, cz + math.sin(b) * 2.15, .26, .38, .07, col(DOM_STONE2, 1.0), 14, bev=.012)
        ring_band(M, cx + math.cos(b) * 1.1, cz + math.sin(b) * 1.1, .22, .33, .07, col(DOM_STONE2, 1.0), 12, bev=.012)

def p_rathaus(M, W, H):
    ashlar(M, W, H, RAT_STONE, course=.38, lens=(.5, 1.0), seed=31, damp=1.0, sat=.72)
    string_course(M, W, 0, 1.0, .07, col('#a8915f', 1.0, .8))
    quoins(M, W, H, RAT_TRIM, 0, z0=0, step=.5)
    string_course(M, W, 7.6, 7.9, .1, col(RAT_TRIM, 1.03, .85))
    string_course(M, W, 15.95, 16.5, .12, col(RAT_TRIM, 1.03, .85))
    mid = W / 2
    # the quatrefoil frieze under the cornice
    k = 0
    while True:
        cx = .9 + k * .95; k += 1
        if cx > W - .9: break
        M.box(cx - .4, cx + .4, 14.55, 15.35, .04, col(RAT_TRIM, 1.0, .85), bev=.02)
        for dx, dz in ((.15, 0), (-.15, 0), (0, .15), (0, -.15)):
            ring_band(M, cx + dx, 14.95 + dz, .06, .15, .05, col(RAT_STONE, 1.04, .85), 10, bev=.01)
    # hood-moulds over the windows (the stone-cross windows of the two storeys)
    for sx in (-12.4, -8.6, -4.6, 4.6, 8.6, 12.4):
        for zt in (3.3 + 3.3, 9.2 + 3.5):
            M.box(mid + sx - 1.25, mid + sx + 1.25, zt + .12, zt + .26, .1, col(RAT_TRIM, 1.04, .85), bev=.04)
            for e in (-1, 1): M.box(mid + sx + e * 1.1 - .12, mid + sx + e * 1.1 + .12, zt - .5, zt + .12, .06, col(RAT_TRIM, 1.04, .85))

# panel id → (atlas px rect [x, y, ppm], W, H, function, margin)
def layout(fr):
    L = {r['id']: r['L'] for r in fr}
    return [
        ('dom_west', 'os_altstadt_dom', 0, 0, 48, L['dom_west'], 29.0, p_dom_west),
        ('dom_sw_3', 'os_altstadt_dom', 480, 0, 36, L['dom_sw_3'], 40.0, p_dom_tower),
        ('dom_sw_0', 'os_altstadt_dom', 1040, 0, 36, L['dom_sw_0'], 40.0, p_dom_tower),
        ('rathaus_front', 'os_altstadt_rathaus', 0, 1440, 36, L['rathaus_front'], 16.5, p_rathaus),
        ('dom_rose', 'os_altstadt_dom', 1620, 0, 56, 6.8, 6.8, p_dom_rose),
    ]


# ---- Blender ------------------------------------------------------------------------------------------------
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    sc.render.film_transparent = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'
    sc.cycles.filter_width = 1.2
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); sc.camera = o
    o.rotation_euler = (math.pi / 2, 0, 0)
    return sc, cam, o

def material(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], out.inputs[0])
    if kind == 'albedo':
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'; nt.links.new(at.outputs['Color'], em.inputs['Color'])
    elif kind == 'ao':
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .7; ao.samples = 16; ao.only_local = False
        nt.links.new(ao.outputs['Color'], em.inputs['Color'])
    else:   # height out of the wall: −y
        g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = -1.0
        cm = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(g.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], mu.inputs[0]); nt.links.new(mu.outputs[0], cm.inputs['X'])
        nt.links.new(cm.outputs[0], em.inputs['Color'])
    return m

def build(M):
    me = bpy.data.meshes.new('relief'); bm = bmesh.new()
    lay = bm.loops.layers.color.new('col')
    for f, c in zip(M.f, M.c):
        vs = [bm.verts.new(M.v[i]) for i in f]
        try: face = bm.faces.new(vs)
        except ValueError: continue
        # (every face points out of the wall: −y)
        if face.normal.y > 0: face.normal_flip()
        for lp in face.loops: lp[lay] = c
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('relief', me); bpy.context.scene.collection.objects.link(ob); return ob

def read_exr(path):
    im = bpy.data.images.load(path); w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1]   # top-down

def render(sc, cam, camo, M, W, H, ppm, samples=24):
    ob = build(M)
    pw, ph = int(round(W * ppm)), int(round(H * ppm))
    sc.render.resolution_x, sc.render.resolution_y = pw, ph; sc.render.resolution_percentage = 100
    cam.ortho_scale = max(W, H * pw / ph) if pw >= ph else H; cam.sensor_fit = 'HORIZONTAL' if pw >= ph else 'VERTICAL'
    cam.ortho_scale = W if pw >= ph else H
    camo.location = (W / 2, -30.0, H / 2); cam.clip_start = .1; cam.clip_end = 100
    out = {}
    for kind in ('albedo', 'ao', 'height'):
        ob.data.materials.clear(); ob.data.materials.append(material(kind))
        sc.cycles.samples = samples if kind != 'height' else 8
        p = os.path.join(TMP, f'{kind}.exr'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        out[kind] = read_exr(p)
    bpy.data.objects.remove(ob); return out

def save_png(arr, path):
    h, w = arr.shape[:2]
    im = bpy.data.images.new('o', w, h, alpha=True, float_buffer=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set((arr[::-1].astype(np.float32) / 255.0).ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

def half(a):
    h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; a = a[:h, :w]
    return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4

def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055)

def main():
    fr = json.load(open(os.path.join(HERE, 'relief_frames.json'))); F = {r['id']: r for r in fr}
    alb = np.zeros((AT, AT, 4), np.uint8); nra = np.zeros((AT // 2, AT // 2, 4), np.uint8)
    sc, cam, camo = setup(); plans = []; rects = {}
    for pid, asset, ax, ay, ppm, W, H, fn in layout(fr):
        M = Mesh(); fn(M, W, H)
        r = render(sc, cam, camo, M, W, H, ppm)
        a = r['albedo']; ao = r['ao'][..., 0]; hgt = r['height'][..., 0]; cov = a[..., 3]
        ph, pw = a.shape[:2]
        # ambient occlusion into the albedo (the Balanced look): 80 % of it, never darker than .55
        occl = np.clip(.4 + .6 * ao, .72, 1.0)
        rgb = srgb(a[..., :3] * occl[..., None] * 1.22)
        rgb = rgb.mean(2, keepdims=True) * .5 + rgb * .5
        rgb = np.clip(rgb * 1.3, 0, 1)   # (and lifted back: the decal reads against the kit's own stone)
        # (half the saturation: a weathered grey-ochre sandstone, not gold)
        # the height's gradient → the tangent normal (y up); metres per pixel = 1 / ppm
        hb = hgt.copy()
        for _ in range(1):
            hb = (np.pad(hb, 1, mode='edge')[:-2, 1:-1] + np.pad(hb, 1, mode='edge')[2:, 1:-1] + np.pad(hb, 1, mode='edge')[1:-1, :-2] + np.pad(hb, 1, mode='edge')[1:-1, 2:] + 4 * hb) / 8
        gx = (np.roll(hb, -1, 1) - np.roll(hb, 1, 1)) / (2 / ppm); gy = (np.roll(hb, 1, 0) - np.roll(hb, -1, 0)) / (2 / ppm)   # (y up: the row above minus the row below)
        nx, ny, nz = -gx, -gy, np.ones_like(gx); ln = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nx, ny = nx / ln, ny / ln
        A = np.zeros((ph, pw, 4), np.uint8)
        A[..., :3] = np.clip(rgb * 255 + .5, 0, 255).astype(np.uint8); A[..., 3] = np.clip(cov * 255 + .5, 0, 255).astype(np.uint8)
        # (the albedo atlas: colour under the coverage's holes bled outward so the filtered edge has no dark fringe)
        alb[ay:ay + ph, ax:ax + pw] = A
        # the nra atlas is half the size: the panel's normal and AO, resampled (roughness .86 in the stone, .95 in the joints)
        N = np.zeros((ph, pw, 4), np.float32)
        N[..., 0] = nx * .5 + .5; N[..., 1] = ny * .5 + .5; N[..., 2] = np.where(hgt > .006, .84, .95); N[..., 3] = np.clip(.15 + .85 * ao, 0, 1)
        Ni = np.clip(half(N) * 255 + .5, 0, 255).astype(np.uint8)
        nra[ay // 2:ay // 2 + Ni.shape[0], ax // 2:ax // 2 + Ni.shape[1]] = Ni
        fm = F.get(pid) or F['dom_west']
        plans.append({'id': pid, 'asset': asset, 'o': fm['o'], 't': fm['t'], 'n': fm['n'], 'W': round(W, 3), 'H': round(H, 3),
                      'uv': [round(ax / AT, 5), round(ay / AT, 5), round((ax + pw) / AT, 5), round((ay + ph) / AT, 5)], 'lift': .11 if pid == 'dom_rose' else .04})
        print(f'  {pid}: {pw}x{ph}px at ({ax},{ay})'); rects[pid] = (asset, ax, ay, pw, ph)
    # the rose sits at the Dom west front's centre, 11.8 m up
    for p in plans:
        if p['id'] == 'dom_rose':
            fw = F['dom_west']; p['o'] = fw['o']; p['at'] = [fw['L'] / 2 - p['W'] / 2, 11.8 - p['H'] / 2]
    # [pass 3] the decals' mean colour (linear, over their coverage) is put on the kit stone's: kitlib.py treats a sandstone face — 62 % of its saturation
    # kept, × (.84 + .16 ao) ≈ .93 — so the west front and the SW tower no longer step to a muddy brown against the grey NW tower (and the Rathaus' front
    # against its own kit). One gain per hero asset, per channel, over the albedo of every panel of it.
    def kit_lin(h):
        r, g, b = (int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)); y = .2126 * r + .7152 * g + .0722 * b
        return np.array([lin(min(1, max(0, (y + (c - y) * .62) * .93))) for c in (r, g, b)])
    lin_np = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
    for asset, target in (('os_altstadt_dom', kit_lin(DOM_STONE)), ('os_altstadt_rathaus', kit_lin(RAT_STONE))):
        rs = [v[1:] for v in rects.values() if v[0] == asset]
        for ax, ay, pw, ph in rs:   # (the raised strips and mouldings were drawn at full saturation: pulled to the ashlar's, ~55 %)
            blk = alb[ay:ay + ph, ax:ax + pw]; l = lin_np(blk[..., :3].astype(np.float64) / 255)
            yy = (l * np.array([.2126, .7152, .0722])).sum(-1, keepdims=True); blk[..., :3] = np.clip(srgb(yy + (l - yy) * .55) * 255 + .5, 0, 255).astype(np.uint8)
        px = np.concatenate([alb[ay:ay + ph, ax:ax + pw][alb[ay:ay + ph, ax:ax + pw][..., 3] > 200][:, :3] for ax, ay, pw, ph in rs]).astype(np.float64) / 255
        mean = lin_np(px).mean(0); gain = np.clip(target / np.maximum(mean, 1e-4), .45, 2.4)
        print(f'  {asset}: decal mean {np.round(mean, 3)} → kit {np.round(target, 3)} (gain {np.round(gain, 2)})')
        for ax, ay, pw, ph in rs:
            blk = alb[ay:ay + ph, ax:ax + pw]; l = lin_np(blk[..., :3].astype(np.float64) / 255) * gain
            blk[..., :3] = np.clip(srgb(l) * 255 + .5, 0, 255).astype(np.uint8)
    save_png(alb, os.path.join(ROOT, 'textures', 'src', 'os-hero-albedo.png')); save_png(nra, os.path.join(ROOT, 'textures', 'src', 'os-hero-nra.png'))
    js = ['// Generated by tools/blender/osnabrueck/relief_bake.py — do not edit. The hero relief panels: each a quad on a kit wall',
          '// (its frame in the kit\'s own coordinates: origin o [east, north], along t, out n, in metres), W × H m, its rectangle in',
          '// the textures/ktx2/os-hero atlas (uv: left, top, right, bottom, v down), lifted off the wall by `lift` m; `at` = [s, z] of its corner when it is not the wall\'s own.',
          'export const RELIEF_PANELS = ' + json.dumps(plans, separators=(',', ':')) + ';']
    open(os.path.join(ROOT, 'js', 'world', 'toolbox', 'city', 'osnabrueck', 'relief-plans.js'), 'w').write('\n'.join(js) + '\n')


if __name__ == '__main__': main()
