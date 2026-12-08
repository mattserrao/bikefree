#!/usr/bin/env python3
"""Tree Lab — modelled foliage (tree-lab-test, 8 Dec 2026; user: "model all in Blender" for the conifers and palm, and the
red oak leaf). Blender (the `bpy` module: pip install bpy) builds each branch card in 3D and renders it from above,
orthographic, into three maps the atlas builder (build_tree_assets.py) drops into its cells:

  <name>_c.png   colour (albedo, sRGB) with alpha        <name>_n.png   normal (tangent space = the card's, OpenGL)
  <name>_ao.png  ambient occlusion (the spray's own self-shadowing)

Cards (512 px square; the palm frond 2048 x 512): the card's foot — where it joins its branch — at the bottom centre,
the branch growing up the image (the palm frond: base at the left).
  oak_0, oak_1          a red oak shoot: a twig with 7–9 lobed, bristle-tipped leaves, curled and overlapping
  spruce_0 .. spruce_2  a spruce/fir branchlet: a twig with side twigs, dense short needles all round, drooping tips
  pine_0 .. pine_2      a white pine brush: shoots ending in bundles of five long, soft, flexible needles
  palm                  a pinnate palm frond: a curved rachis, ~120 folded leaflets, split tips, drooping toward the end

  python3 tools/trees/blender_tree_assets.py      → tools/.cache/tree-src/blender/
"""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'tools', '.cache', 'tree-src', 'blender'); os.makedirs(OUT, exist_ok=True)
SAMPLES = int(os.environ.get('TREE_SAMPLES', '24'))


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = False; sc.cycles.device = 'CPU'
    sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.cycles.max_bounces = 2; sc.cycles.transparent_max_bounces = 24
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1
    return sc


def camera(sc, w, h, res):
    """An orthographic camera looking straight down (−Z), framing x ∈ [−w/2, w/2], y ∈ [0, h] (the card)."""
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = max(w, h)
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0, h / 2, 10); cam.rotation_euler = (0, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    cd.sensor_fit = 'HORIZONTAL' if w >= h else 'VERTICAL'
    return cam


def mesh_obj(sc, name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob


# ---------------------------------------------------------------- materials (three render modes: colour, normal, AO)
def material(name, colour_fn, alpha_img=None, bump_img=None):
    """A material whose output is switched by the render mode (set_mode): its albedo, its normal in camera space
    (as colour), or its ambient occlusion — each as emission, so the render is the map itself, unlit."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    tex = N.new('ShaderNodeTexCoord')
    col = colour_fn(nt, tex)                       # an albedo socket
    # normal (with the leaf's bump) → camera space → 0–1 colour
    geo = N.new('ShaderNodeNewGeometry')
    nrm = geo.outputs['Normal']
    if bump_img is not None:
        bi = N.new('ShaderNodeTexImage'); bi.image = bump_img; bi.image.colorspace_settings.name = 'Non-Color'; L.new(tex.outputs['UV'], bi.inputs['Vector'])
        bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .6; bump.inputs['Distance'].default_value = .002
        L.new(bi.outputs['Color'], bump.inputs['Height']); nrm = bump.outputs['Normal']
    vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
    L.new(nrm, vt.inputs['Vector'])
    # (the back face's normal flipped: a leaf seen from below shades as its underside)
    flip = N.new('ShaderNodeVectorMath'); flip.operation = 'MULTIPLY'
    sgn = N.new('ShaderNodeMath'); sgn.operation = 'MULTIPLY_ADD'; sgn.inputs[1].default_value = -2; sgn.inputs[2].default_value = 1
    L.new(geo.outputs['Backfacing'], sgn.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(sgn.outputs[0], cmb.inputs['X']); L.new(sgn.outputs[0], cmb.inputs['Y']); L.new(sgn.outputs[0], cmb.inputs['Z'])
    L.new(vt.outputs['Vector'], flip.inputs[0]); L.new(cmb.outputs['Vector'], flip.inputs[1])
    # camera space: x right, y up, z toward the camera — the card's tangent frame as the shader reads it
    enc = N.new('ShaderNodeVectorMath'); enc.operation = 'MULTIPLY_ADD'; enc.inputs[1].default_value = (.5, .5, .5); enc.inputs[2].default_value = (.5, .5, .5)
    L.new(flip.outputs['Vector'], enc.inputs[0])
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .04; ao.samples = 16
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.name = 'mode_a'
    mix2 = N.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; mix2.name = 'mode_b'
    L.new(col, mix.inputs[6]); L.new(enc.outputs['Vector'], mix.inputs[7])
    L.new(mix.outputs[2], mix2.inputs[6]); L.new(ao.outputs['AO'], mix2.inputs[7])
    em = N.new('ShaderNodeEmission'); L.new(mix2.outputs[2], em.inputs['Color'])
    sh = em.outputs['Emission']
    if alpha_img is not None:
        ai = N.new('ShaderNodeTexImage'); ai.image = alpha_img; ai.image.colorspace_settings.name = 'Non-Color'; L.new(tex.outputs['UV'], ai.inputs['Vector'])
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
        thr = N.new('ShaderNodeMath'); thr.operation = 'GREATER_THAN'; thr.inputs[1].default_value = .5
        L.new(ai.outputs['Color'], thr.inputs[0])
        L.new(thr.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    L.new(sh, out.inputs['Surface'])
    return m


def set_mode(mode):
    """'c' albedo, 'n' normal, 'ao' occlusion. Normal and AO are data: written raw (no view transform)."""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        a, b = m.node_tree.nodes.get('mode_a'), m.node_tree.nodes.get('mode_b')
        if a: a.inputs[0].default_value = 1. if mode == 'n' else 0.
        if b: b.inputs[0].default_value = 1. if mode == 'ao' else 0.
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard' if mode == 'c' else 'Raw'


def render(name):
    sc = bpy.context.scene
    for mode, suf in (('c', '_c'), ('n', '_n'), ('ao', '_ao')):
        set_mode(mode); sc.render.filepath = os.path.join(OUT, name + suf + '.png'); bpy.ops.render.render(write_still=True)
    print('rendered', name)


def flat_colour(rgb, var=.12, scale=40.):
    """An albedo: rgb with a soft mottle (noise), lighter along the length a little."""
    def fn(nt, tex):
        N, L = nt.nodes, nt.links
        noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = scale; L.new(tex.outputs['Object'], noise.inputs['Vector'])
        ramp = N.new('ShaderNodeMapRange'); ramp.inputs['To Min'].default_value = 1 - var; ramp.inputs['To Max'].default_value = 1 + var; L.new(noise.outputs['Fac'], ramp.inputs['Value'])
        rgbn = N.new('ShaderNodeRGB'); rgbn.outputs[0].default_value = (*rgb, 1)
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        L.new(rgbn.outputs[0], mul.inputs[6]); comb = N.new('ShaderNodeCombineColor'); [L.new(ramp.outputs[0], comb.inputs[i]) for i in range(3)]
        L.new(comb.outputs[0], mul.inputs[7])
        return mul.outputs[2]
    return fn


def srgb(h):
    """An sRGB hex as linear rgb (Blender's colours are linear)."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)


# ---------------------------------------------------------------- geometry
def tube(bm, pts, radii, seg=5):
    """A tapered tube along points (a twig, a needle, a rachis)."""
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized(); b = t.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(k / seg * 2 * math.pi) + b * math.sin(k / seg * 2 * math.pi)) * radii[i]) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))


def curve(p0, d, length, n, bend=Vector((0, 0, 0)), rand=None, wob=0.):
    """Points along a gently bending line from p0 heading d."""
    pts, p, d = [p0.copy()], p0.copy(), d.normalized()
    for i in range(n):
        d = (d + bend / n + (Vector((rand.uniform(-1, 1), rand.uniform(-1, 1), rand.uniform(-.5, .5))) * wob if rand else Vector())).normalized()
        p = p + d * (length / n); pts.append(p.copy())
    return pts


def leaf_plane(bm, origin, along, side, L, W, curl, rows=8, cols=6):
    """A leaf as a curled, subdivided plane: u across (0–1), v along (0–1) — UVs for its mask image."""
    up = along.cross(side).normalized(); vs = []
    uv_layer = bm.loops.layers.uv.verify()
    for j in range(rows + 1):
        v = j / rows; row = []
        for i in range(cols + 1):
            u = i / cols; x = (u - .5) * W
            # curled across (cupped) and along (tip down)
            z = curl * ((u - .5) ** 2 * 4 * W * .18 - (v ** 2) * L * .12)
            row.append(bm.verts.new(origin + along * (v * L) + side * x + up * z))
        vs.append(row)
    for j in range(rows):
        for i in range(cols):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for lp, (uu, vv) in zip(f.loops, ((i / cols, j / rows), ((i + 1) / cols, j / rows), ((i + 1) / cols, (j + 1) / rows), (i / cols, (j + 1) / rows))):
                lp[uv_layer].uv = (uu, vv)


# ---------------------------------------------------------------- the oak leaf's mask and veins (painted, then modelled)
def oak_images(variant=0):
    """The red oak leaf's outline (alpha) and vein map, drawn as images for the modelled leaf planes."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 256, 384; cx = W / 2; top, base = 22, H - 40
    rng = random.Random(4 + variant * 17)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); v = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(v)
    d.ellipse([cx - W * .12, top, cx + W * .12, base], fill=255)
    dv.line([(cx, H), (cx, top)], fill=255, width=5)
    nl = rng.choice([3, 4, 4, 5])
    for k in range(nl):
        t = (k + .6) / (nl + .4); y = base - (base - top) * t
        for s in (-1, 1):
            # (each lobe its own: longer or shorter, steeper or flatter, one side a little offset from the other)
            L = W * .45 * math.sin(math.pi * (.2 + .8 * t)) ** .8 * rng.uniform(.75, 1.1)
            yk = y + (rng.uniform(-10, 10) if s > 0 else 0)
            ang = math.radians(rng.uniform(24, 46)); ex, ey = cx + s * math.cos(ang) * L, yk - math.sin(ang) * L; wl = max(9, L * rng.uniform(.18, .28))
            for u in [i / 10 for i in range(11)]:
                px, py = cx + (ex - cx) * u, yk + (ey - yk) * u; r = wl * (1 - .55 * u); d.ellipse([px - r, py - r, px + r, py + r], fill=255)
            d.polygon([(ex - s * 4, ey + 6), (ex + s * 14, ey - 11), (ex, ey + 2)], fill=255)
            dv.line([(cx, yk + 8), (ex, ey)], fill=255, width=3)
            if rng.random() < .5: d.polygon([(ex, ey), (ex - s * 10, ey - 12), (ex - s * 2, ey - 2)], fill=255)   # (a second point on the lobe)
    d.polygon([(cx - 10, top + 8), (cx, top - 18), (cx + 10, top + 8)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2)); v = v.filter(ImageFilter.GaussianBlur(1.5))
    pm, pv = os.path.join(OUT, f'_oak_mask{variant}.png'), os.path.join(OUT, f'_oak_veins{variant}.png')
    m.transpose(Image.FLIP_TOP_BOTTOM).save(pm); Image.eval(v, lambda x: 255 - x).transpose(Image.FLIP_TOP_BOTTOM).save(pv)
    return bpy.data.images.load(pm), bpy.data.images.load(pv)


# ---------------------------------------------------------------- the cards
def oak(seed):
    sc = reset(); rand = random.Random(seed); camera(sc, .56, .56, (512, 512))
    masks = [oak_images(v) for v in range(3)]
    bm = bmesh.new()
    twig = curve(Vector((0, 0, 0)), Vector((rand.uniform(-.1, .1), 1, 0)), .5, 10, Vector((rand.uniform(-.2, .2), 0, 0)), rand, .05)
    tube(bm, twig, [.006 * (1 - i / 12) + .0015 for i in range(len(twig))], 5)
    mesh_obj(sc, 'twig', bm).data.materials.append(material('bark', flat_colour(srgb('#5c4a3a'), .2, 80)))
    bms = [bmesh.new() for _ in range(3)]; n = rand.randint(7, 9)
    for k in range(n):
        bm = bms[k % 3]
        t = .25 + .72 * k / (n - 1); i = int(t * (len(twig) - 1)); p = twig[i]
        a = (k * 2.4 + rand.uniform(-.4, .4)); side = 1 if k % 2 else -1
        ang = rand.uniform(.15, 1.1)
        along = Vector((side * math.cos(ang), math.sin(ang), math.sin(a) * .45)).normalized()
        sidev = along.cross(Vector((0, 0, 1))).normalized()
        L = rand.uniform(.14, .25) * (1 - .25 * (t - .25))
        # the stalk, then the blade (each leaf a little turned, its own size)
        stalk = [p, p + along * .02]; tube(bms[0], stalk, [.0018, .0014], 4)
        leaf_plane(bm, p + along * .02, along, sidev, L, L * .68, rand.uniform(.6, 1.2))
    greens = [srgb('#4f7a30'), srgb('#5a8436'), srgb('#46702c'), srgb('#557c2e'), srgb('#4a7435')]
    def oak_colour_of(green, veins):
      def oak_colour(nt, tex):
        # the leaf's green, mottled, a little lighter toward its tip, the veins paler (yellow-green)
        N, L = nt.nodes, nt.links
        base = flat_colour(green, .16, 22)(nt, tex)
        vi = N.new('ShaderNodeTexImage'); vi.image = veins; L.new(tex.outputs['UV'], vi.inputs['Vector'])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(vi.outputs['Color'], inv.inputs[1])
        vein = N.new('ShaderNodeMix'); vein.data_type = 'RGBA'; vein.inputs[7].default_value = (*srgb('#9aae5c'), 1)
        fac = N.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = .8; L.new(inv.outputs[0], fac.inputs[0]); L.new(fac.outputs[0], vein.inputs[0])
        L.new(base, vein.inputs[6])
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(tex.outputs['UV'], sep.inputs['Vector'])
        grad = N.new('ShaderNodeMapRange'); grad.inputs['To Min'].default_value = .85; grad.inputs['To Max'].default_value = 1.12; L.new(sep.outputs['Y'], grad.inputs['Value'])
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        cmb = N.new('ShaderNodeCombineColor'); [L.new(grad.outputs[0], cmb.inputs[i]) for i in range(3)]
        L.new(vein.outputs[2], mul.inputs[6]); L.new(cmb.outputs[0], mul.inputs[7])
        return mul.outputs[2]
      return oak_colour
    # three leaf shapes, each leaf mesh its own outline and its own green
    for v, bm in enumerate(bms):
        mask, veins = masks[v]
        lf = mesh_obj(sc, f'leaves{v}', bm)
        lf.data.materials.append(material(f'oak{v}', oak_colour_of(greens[(seed + v) % len(greens)], veins), mask, veins))
    render(f'oak_{seed % 2}')


def spruce(seed):
    """A spruce/fir branchlet: a main twig and side twigs (in two ranks, a little forward), needles all round each,
    the upper ones turned up toward the light, the tips of the twigs a little lighter (new growth)."""
    sc = reset(); rand = random.Random(seed); camera(sc, .44, .44, (512, 512))
    bm, nb = bmesh.new(), bmesh.new()
    main = curve(Vector((0, 0, 0)), Vector((rand.uniform(-.08, .08), 1, 0)), .41, 14, Vector((rand.uniform(-.15, .15), -.1, -.15)), rand, .03)
    twigs = [main]
    for k in range(rand.randint(6, 8)):
        t = .15 + k * .1; i = int(t * (len(main) - 1)); s = -1 if k % 2 else 1
        d = Vector((s * rand.uniform(.8, 1.1), rand.uniform(.6, .9), rand.uniform(-.1, .05)))
        twigs.append(curve(main[i], d, .2 * (1 - t * .55), 8, Vector((0, .2, -.2)), rand, .04))
    for tw in twigs:
        tube(bm, tw, [.0045 * (1 - j / (len(tw) + 2)) + .001 for j in range(len(tw))], 4)
        for j in range(len(tw) - 1):
            a, b = tw[j], tw[j + 1]; ax = (b - a).normalized(); o = ax.orthogonal().normalized()
            for q in range(34):
                f = rand.random(); p = a.lerp(b, f); rot = Matrix.Rotation(rand.uniform(0, 2 * math.pi), 3, ax)
                d = (rot @ o + ax * .55).normalized(); d.z += .3; d.normalize()
                L = rand.uniform(.014, .022); tube(nb, [p, p + d * L * .5, p + d * L], [.0013, .001, .0002], 3)
    mesh_obj(sc, 'twigs', bm).data.materials.append(material('bark', flat_colour(srgb('#6b4b34'), .2, 80)))
    mesh_obj(sc, 'needles', nb).data.materials.append(material('needle', flat_colour(srgb(['#2f4f3a', '#34573f', '#2c4a37'][seed % 3]), .22, 90)))
    render(f'spruce_{seed % 3}')


def pine(seed):
    """An eastern white pine brush: a few short shoots, each ending in a dense tuft of fascicles — five long, slender,
    soft needles each, curving out and drooping a little — the needles pale on their undersides."""
    sc = reset(); rand = random.Random(seed); camera(sc, .5, .5, (512, 512))
    bm, nb = bmesh.new(), bmesh.new()
    shoots = []
    base = curve(Vector((0, 0, 0)), Vector((0, 1, 0)), .22, 6, Vector(), rand, .03); shoots.append(base)
    for k in range(rand.randint(2, 3)):
        d = Vector((rand.uniform(-.9, .9), rand.uniform(.6, 1), 0)); shoots.append(curve(base[-1], d, rand.uniform(.12, .2), 5, Vector(), rand, .05))
    for sh in shoots:
        tube(bm, sh, [.006 * (1 - j / (len(sh) + 3)) + .0015 for j in range(len(sh))], 5)
        ax = (sh[-1] - sh[-3]).normalized()
        for j in range(44 if sh is not base else 16):
            f = rand.uniform(.35, 1.) if sh is not base else rand.uniform(.6, 1.)
            p = sh[0].lerp(sh[-1], f)
            for q in range(5):
                rot = Matrix.Rotation(rand.uniform(0, 2 * math.pi), 3, ax)
                d = (ax * rand.uniform(.4, .9) + rot @ ax.orthogonal().normalized() * rand.uniform(.3, .9)).normalized()
                L = rand.uniform(.08, .12); pts = [p]; pp, dd = p.copy(), d.copy()
                for s in range(5): dd = (dd + Vector((0, -.07, -.06))).normalized(); pp = pp + dd * L / 5; pts.append(pp.copy())
                tube(nb, pts, [.0013, .0012, .0011, .0009, .0006, .0002], 3)
    mesh_obj(sc, 'shoots', bm).data.materials.append(material('bark', flat_colour(srgb('#7a5f44'), .2, 80)))
    mesh_obj(sc, 'needles', nb).data.materials.append(material('needle', flat_colour(srgb(['#4a6b4f', '#527457', '#466449'][seed % 3]), .18, 120)))
    render(f'pine_{seed % 3}')


def palm(seed=3):
    """A pinnate frond seen from above: the rachis from the base (left) curving gently, ~120 leaflets folded in a V
    along their midrib, angled forward, longest a third of the way out, drooping at their tips, the ends split."""
    sc = reset(); rand = random.Random(seed); cam = camera(sc, 4., 1., (2048, 512))
    cam.location = (2., .5, 10)
    bm, lb = bmesh.new(), bmesh.new()
    rach = [Vector((x, .5 + .04 * math.sin(x / 4 * math.pi), 0)) for x in [i / 40 * 4 for i in range(41)]]
    tube(bm, rach, [.02 * (1 - i / 50) + .004 for i in range(41)], 6)
    n = 64
    for k in range(n):
        t = .05 + .92 * k / n; i = int(t * 40); p = rach[i]
        L = .5 * math.sin(math.pi * min(1, t * 1.15)) ** .7 * rand.uniform(.88, 1.05)
        for s in (-1, 1):
            ang = math.radians(rand.uniform(30, 42)); d = Vector((math.cos(ang), s * math.sin(ang), 0))
            w = .022 * (1 - t * .4); segs = 7
            # a folded leaflet: two strips meeting along its midrib (the V), its tip drooping
            mid, left, right = [], [], []
            for q in range(segs + 1):
                f = q / segs; pp = p + d * (L * f) + Vector((0, 0, -.06 * f * f)); ww = w * math.sin(math.pi * min(1, .15 + f * .95)) ** .6
                side = Vector((-d.y, d.x, 0)).normalized()
                mid.append(lb.verts.new(pp)); left.append(lb.verts.new(pp + side * ww + Vector((0, 0, ww * .55)))); right.append(lb.verts.new(pp - side * ww + Vector((0, 0, ww * .55))))
            for q in range(segs):
                lb.faces.new((mid[q], left[q], left[q + 1], mid[q + 1])); lb.faces.new((mid[q], mid[q + 1], right[q + 1], right[q]))
    mesh_obj(sc, 'rachis', bm).data.materials.append(material('rachis', flat_colour(srgb('#8a8456'), .1, 60)))
    mesh_obj(sc, 'leaflets', lb).data.materials.append(material('leaflet', flat_colour(srgb('#4c7232'), .28, 9)))
    render('palm')


if __name__ == '__main__':
    which = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['oak', 'spruce', 'pine', 'palm']
    if 'oak' in which: [oak(s) for s in (11, 12)]
    if 'spruce' in which: [spruce(s) for s in (21, 22, 23)]
    if 'pine' in which: [pine(s) for s in (31, 32, 33)]
    if 'palm' in which: palm()
