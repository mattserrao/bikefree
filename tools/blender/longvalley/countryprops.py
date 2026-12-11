"""Long Valley — the countryside's small props (models/longvalley/countryprops.json): menhirs, a dolmen, granite
boulders, a war memorial, a kilometre borne, a letterbox, a climb sign post, a roadside fruit stall, a log stack.
Built with the helpers of country.py (the buildings' kit).

    <bpy 5 python> tools/blender/longvalley/countryprops.py   (kitlib.py: how to run a kit script)

Conventions as country.py: Blender Z up, metres, each prop standing on z = 0 centred in X/Y, its front toward −Y.
Faces the game prints on are kept flat and plain: lv_cborne's front (−Y) face over its upper part, and lv_csignpost's
panel (0.9 × 0.6 m, centred at z 2.0; its front at y −0.05, its back at y +0.05 — both sides blank: no post behind it).
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import country as CT
from country import C, mix, N3, clamp3, stone, blob, smooth, gbox, lathe, tube, barrel, planks, tint_faces, xform, obox, hexa
from country import GR, GR2, GR3, PINK, PINK2, OAK, OAK2, OAK3, IRON, MOSS, LICH, SLATE, CANVAS
import bpy, bmesh
from mathutils import Vector, Matrix, noise


def slab(w, d, h, seed, taper=.35, lean=(0., 0.), cuts=(3, 2, 8), rough=.08, top=.25, sink=.3, base=GR, lichen=.9, moss=.7):
    """A standing stone: a gridded block rounded once (Catmull-Clark), tapering, its head irregular, leaning a little,
    rough with noise; sunk sink metres into the ground. Lichen patches, moss at its foot and on its north side."""
    o = gbox((0, 0, .5), (1, 1, 1), base, res=99, name='menhir')
    bpy.data.objects.remove(o)
    nx, ny, nz = cuts
    o = gbox((0, 0, .5), (1, 1, 1), base, res=(1.0 / nx, 1.0 / ny, 1.0 / nz), name='menhir')
    CT.K.subdivide(o, 1)
    rnd = random.Random(seed); sd = seed * 1.7
    for v in o.data.vertices:
        p = v.co
        z = max(0., min(1., p.z))
        k = 1 - taper * z ** 1.4
        x = p.x * w * k * 1.25; y = p.y * d * k * 1.25
        zz = (p.z * 1.08 - .04) * h
        zz -= top * h * .12 * (1 + N3(p.x * 2 + sd, p.y * 2, 3)) * max(0., (z - .75) / .25)
        r = noise.fractal(Vector((x * 1.1 + sd, y * 1.1, zz * .6)), .6, 2.0, 3) * rough * (w + d)
        x += r * (1 if p.x > 0 else -1) * .8; y += r * (1 if p.y > 0 else -1) * .5
        x += lean[0] * zz / h; y += lean[1] * zz / h
        v.co = Vector((x, y, zz - sink))
    o.data.update()
    smooth(o)
    stone(o, base, .55, var=.14, seed=seed, lichen=lichen, moss=moss, mz=.6, north=.5)
    K.trim(o, 'lichen')
    return o


def menhir(h, w, d, seed, lean):
    return [slab(w, d, h, seed, lean=lean)]


def dolmen():
    """A dolmen: four uprights (two each side, one closing the back) under a capstone 4.5 × 2.8 m, ~2.2 m to its top;
    a low cairn of stones about its foot."""
    objs = []
    for k, (x, y, w, d, h, ln) in enumerate(((-1.3, -1.0, .9, .35, 1.75, (0, -.05)), (.9, -1.05, 1.1, .4, 1.7, (.05, -.05)), (-1.2, 1.0, 1.0, .35, 1.72, (0, .06)), (1.0, 1.0, .9, .38, 1.65, (0, .04)), (2.05, .0, .35, 1.1, 1.6, (.05, 0)))):
        o = slab(w, d, h + .3, 300 + k, taper=.15, lean=ln, cuts=(2, 1, 3), top=.1, sink=.3, lichen=.7)
        o.data.transform(Matrix.Translation(Vector((x, y, 0)))); objs.append(o)
    cap = slab(2.8, 4.5, .75, 310, taper=.0, cuts=(3, 4, 1), rough=.06, top=.0, sink=0, lichen=1.0)
    cap.data.transform(Matrix.Translation(Vector((-.15, 0, 1.45))) @ Matrix.Rotation(math.radians(5), 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
    stone(cap, GR, .55, var=.14, seed=310, lichen=1.0, moss=.6, mz=.01, north=.4); K.trim(cap, 'lichen')
    objs.append(cap)
    rnd = random.Random(311)
    for k in range(7):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(2.3, 3.0)
        objs.append(blob((math.cos(a) * r * 1.1, math.sin(a) * r * .8, .05), rnd.uniform(.25, .4), GR2, scale=(1.2, 1, .6), sub=1, rough=.25, seed=312 + k, flatten=-.1))
        stone(objs[-1], GR2, .4, seed=312 + k, moss=.8, lichen=.4)
    return objs


def boulder(size, seed, sub):
    """A rounded pink-grey granite boulder, size across: lumpy, a little flattened, its foot buried; moss on the top and
    north (+Y), lichen."""
    r = size / 2
    o = blob((0, 0, r * .55), r, PINK, scale=(1.0, .85, .72), sub=sub, rough=.2, nscale=1.4 / r, seed=seed, flatten=-.25)
    base = mix(PINK, GR, .45)
    stone(o, base, .6, var=.13, seed=seed, lichen=.6, moss=1.0, mz=.3, north=.7)
    K.trim(o, 'granite')
    return [o]


def memorial():
    """A war memorial, ~5 m: three granite steps, a die with a bronze-dark plaque, a moulded cornice, a tapering obelisk
    with a cross in relief and its pyramidion; four little posts round it carrying sagging chains."""
    objs = []
    for k, (w, h) in enumerate(((2.8, .25), (2.2, .25), (1.7, .25))):
        o = gbox((0, 0, k * .25 + h / 2), (w, w, h), GR3, res=.9); K.bevel(o, .02); stone(o, GR3, .3, seed=320 + k, lichen=.3, moss=.4, mz=.3); objs.append(o)
    o = K.box((0, 0, .75 + .6), (1.15, 1.15, 1.2), GR3, 'die'); K.bevel(o, .03); stone(o, GR3, .25, seed=323, lichen=.3); objs.append(o)
    objs.append(K.box((0, -.6, 1.4), (.75, .04, .6), '#3e3a2e', 'plaque'))
    objs.append(K.box((0, -.63, 1.4), (.6, .02, .04), '#8a7a4a', 'pline'))
    o = K.box((0, 0, 1.95 + .1), (1.35, 1.35, .2), GR3, 'cornice'); K.bevel(o, .03); objs.append(o)
    objs.append(K.box((0, 0, 2.2 + .05), (1.0, 1.0, .1), GR3, 'plinth2'))
    o = lathe((0, 0, 0), [(.48, 2.3), (.34, 4.6), (0, 5.05)], GR3, seg=4, phase=math.pi / 4, name='obelisk', cap=False)
    stone(o, GR3, .25, seed=324, lichen=.35, var=.06); objs.append(o)
    objs.append(K.box((0, -.42, 3.35), (.08, .06, .7), '#7d6a3e', 'crossv'))
    objs.append(K.box((0, -.42, 3.5), (.4, .06, .08), '#7d6a3e', 'crossh'))
    R = 1.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(K.box((sx * R, sy * R, .35), (.16, .16, .7), GR3, 'cpost'))
            objs.append(K.sphere((sx * R, sy * R, .75), .1, GR3, sub=1, name='cball'))
    corners = [(-R, -R), (R, -R), (R, R), (-R, R)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        n = 6
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            z0 = .62 - .22 * math.sin(math.pi * t0); z1 = .62 - .22 * math.sin(math.pi * t1)
            objs.append(K.beam((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, z0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, z1), .035, .035, IRON, 'chain'))
    objs.append(K.box((0, 0, .015), (4.2, 4.2, .03), '#b5ad9c', 'gravel'))
    return objs


def borne():
    """A French kilometre borne, ~0.8 m: a white post with a rounded red cap over a red band; the front (−Y) is one
    flat plain face over its upper part (the game prints the distance on it)."""
    objs = []
    w, d, hb = .42, .24, .62
    objs.append(K.box((0, 0, .04), (w + .08, d + .08, .08), '#b8b3a8', 'socle'))
    objs.append(K.box((0, 0, .08 + (hb - .08) / 2), (w, d, hb - .08), '#efede6', 'body'))
    # the cap: a half cylinder along Y (its round over the face), red
    seg = 12
    V, F = [], []
    for k in range(seg + 1):
        a = math.pi * k / seg
        x, z = -math.cos(a) * w / 2, hb + math.sin(a) * w / 2 * .85
        V += [(x, -d / 2, z), (x, d / 2, z)]
    for k in range(seg):
        F.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    F.append(tuple(2 * k for k in range(seg + 1)))
    F.append(tuple(2 * k + 1 for k in range(seg + 1))[::-1])
    cap = CT.outward(K.from_pydata(V, F, '#b3342b', 'cap'))
    objs.append(cap)
    return objs


def letterbox():
    """A letterbox on its post, ~1.3 m: a yellow metal box with a rounded lid, its slot on the front (−Y)."""
    objs = []
    objs.append(K.box((0, .05, .5), (.07, .07, 1.0), '#5c6066', 'post'))
    objs.append(K.box((0, 0, 1.08), (.4, .32, .38), '#e0b13a', 'box'))
    o = K.cylinder((0, 0, 0), .2, .32, '#d6a531', seg=10, name='lid')
    o.data.transform(Matrix.Translation(Vector((0, .16, 1.27))) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    for v in o.data.vertices:
        if v.co.z < 1.27: v.co.z = 1.27
    objs.append(o)
    objs.append(K.box((0, -.165, 1.18), (.22, .02, .03), '#2b2c2e', 'slot'))
    objs.append(K.box((0, -.163, 1.0), (.16, .015, .08), '#f1ede4', 'label'))
    return objs


def signpost():
    """A climb sign: a blank white panel 0.9 × 0.6 m (centred at z 2.0, its front face at y −0.05 and its back at
    y +0.05 — both blank for the game's text) between two grey metal posts ~2.4 m, a thin grey edge round it."""
    objs = []
    objs.append(K.box((0, 0, 2.0), (.9, .1, .6), '#f2f1ec', 'panel'))
    for s in (-1, 1):
        objs.append(K.box((s * (.45 + .035), 0, 1.2), (.06, .06, 2.4), '#8b8f94', 'post'))
        objs.append(K.box((s * (.45 + .01), 0, 2.0), (.02, .11, .62), '#8b8f94', 'edge'))
        objs.append(K.box((s * (.45 + .035), 0, 2.4), (.08, .08, .02), '#6c7075', 'capp'))
    for z in (1.7 - .01, 2.3 + .01):
        objs.append(K.box((0, 0, z), (.92, .11, .02), '#8b8f94', 'edge'))
    return objs


def stall():
    """A roadside fruit and cider stall, ~2.5 m: a timber table with three crates of apples, a stool, two casks, a
    chalk board, and a little striped awning on four poles."""
    objs = []
    objs.append(K.box((0, 0, .8), (1.8, .75, .06), OAK3, 'top'))
    for sx in (-1, 1):
        for sy in (-1, 1): objs.append(K.box((sx * .82, sy * .32, .4), (.07, .07, .8), OAK, 'leg'))
    objs.append(K.box((0, 0, .25), (1.7, .65, .03), OAK, 'shelf'))
    for k, (x, col) in enumerate(((-.55, '#b3342b'), (0, '#9aa83a'), (.55, '#c0532e'))):
        objs.append(K.box((x, 0, .95), (.5, .38, .24), '#9a7a52', 'crate'))
        a = blob((x, 0, 1.07), .22, col, scale=(1.05, .78, .42), sub=2, rough=.35, nscale=9, seed=330 + k)
        K.tint_by(a, lambda co, n, col=col: clamp3([c * (.8 + .3 * max(0., n.z)) for c in C(col)])); objs.append(a)
    for x in (-1.25, 1.25):
        objs.append(barrel((x, .1, 0), .8, .28, tint=OAK3, seg=10))
    objs.append(K.beam((1.05, -.65, 0), (1.05, -.55, .75), .45, .03, '#2c3a33', 'board'))
    for sx in (-1, 1):
        objs.append(K.box((sx * 1.0, -.55, 1.15), (.05, .05, 2.3), OAK, 'pole'))
        objs.append(K.box((sx * 1.0, .45, 1.3), (.05, .05, 2.6), OAK, 'pole'))
    aw = planks((0, -.05, 2.45), (2.2, 1.15, .03), CANVAS, along=0, w=.275, var=0)
    tint_faces(aw, lambda co, n: C('#b3342b') if int(math.floor((co.x + 1.1) / .275)) % 2 == 0 else C('#efe9dc'))
    K.trim(aw, 'none')
    for v in aw.data.vertices: v.co.z += (v.co.y + .05) * .25
    objs.append(aw)
    return objs


def logs():
    """A log stack, 4 × 1.5 m, ~1.3 m tall: rows of round logs lying along Y (their pale cut ends with darker rings
    toward −Y), staked at its ends."""
    objs = []
    rnd = random.Random(340)
    rows = 5
    for r in range(rows):
        n = 13 - r
        for i in range(n):
            rad = rnd.uniform(.12, .16)
            x = -1.85 + r * .14 + i * .29 + rnd.uniform(-.02, .02)
            z = .15 + r * .245
            ln = 1.5 + rnd.uniform(-.1, .1)
            y0 = -.75 + rnd.uniform(-.06, .06)
            seg = 7
            V, F = [], []
            for s_, y in enumerate((y0, y0 + ln)):
                for k in range(seg):
                    a = 2 * math.pi * k / seg
                    V.append((x + rad * math.cos(a), y, z + rad * math.sin(a)))
            for s_, y in enumerate((y0, y0 + ln)):
                for k in range(seg):
                    a = 2 * math.pi * k / seg
                    V.append((x + rad * math.cos(a), y, z + rad * math.sin(a)))
            for k in range(seg):
                F.append((k, (k + 1) % seg, seg + (k + 1) % seg, seg + k))
            F.append(tuple(2 * seg + k for k in range(seg)))
            F.append(tuple(3 * seg + k for k in range(seg))[::-1])
            o = CT.outward(K.from_pydata(V, F, '#5a4a3a', 'log'))
            bark = (lambda f: tuple(c * f for c in C('#5e4c3a')))(rnd.uniform(.8, 1.15))
            cut = (lambda f: tuple(c * f for c in C('#c9a77a')))(rnd.uniform(.88, 1.08))
            tint_faces(o, lambda co, nn, bark=bark, cut=cut: cut if abs(nn.y) > .9 else bark)
            K.trim(o, 'timber')
            objs.append(o)
    for x in (-2.15, 2.15):
        for y in (-.5, .5): objs.append(K.box((x, y, .7), (.08, .08, 1.4), OAK, 'stake'))
    objs.append(K.box((0, 0, .02), (4.2, 1.4, .04), '#4a3d30', 'bark'))
    return objs


def build():
    A = {}
    A['lv_cmenhir1'] = menhir(2.5, .85, .5, 351, (.06, .03))
    A['lv_cmenhir2'] = menhir(4.0, 1.15, .65, 352, (-.1, .05))
    A['lv_cmenhir3'] = menhir(5.5, 1.5, .85, 353, (.12, -.08))
    A['lv_cdolmen'] = dolmen()
    A['lv_cboulder1'] = boulder(2.0, 361, 3)
    A['lv_cboulder2'] = boulder(4.0, 362, 3)
    A['lv_cboulder3'] = boulder(7.0, 363, 4)
    A['lv_cmemorial'] = memorial()
    A['lv_cborne'] = borne()
    A['lv_cletterbox'] = letterbox()
    A['lv_csignpost'] = signpost()
    A['lv_cstall'] = stall()
    A['lv_clogs'] = logs()
    return A


if __name__ == '__main__':
    K.reset(7)
    assets = build()
    CT.export_kit(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.json') else 'models/longvalley/countryprops.json', assets,
                  note='Long Valley — the countryside props (tools/blender/longvalley/countryprops.py): menhirs, dolmen, boulders, war memorial, borne, letterbox, climb sign, fruit stall, log stack')
