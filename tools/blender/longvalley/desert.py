"""Long Valley — the north shore desert's Blender kit (models/longvalley/desert.json; 10 Dec 2026, Project doc
claude/long-valley-desert-look-plan.md item 3: "the built pieces are crude"; models/longvalley/desert-*.json). Built with kitlib (Z up, metres; each
model's origin at its foot, its front toward +Y — the kit's −Z):

  lv_dhead            the colossal head: a pharaoh's, sunk to the chin (origin at the chin's sand line) — the face
                      sculpted (brow, sockets and eyes, the broken nose, the lips, the chin), the nemes headdress in
                      bands flaring to the lappets, the ears, the uraeus on the brow, the false beard going into the sand
  lv_dtemple          the Temple d'Ammara (22 × 38 m): a moulded podium, its steps on the front, the peristyle of fluted
                      columns with capitals (6 × 9), the entablature, the pediments and their raking cornices, the cella
                      and its door, blocks fallen round it
  lv_dtomb_khazneh    a great two-storey tomb front (30 m wide, 40 m high): six columns, the pediment, the tholos and its
                      urn between two half pediments, deep doors — carved in the rose rock, its back a slab into the cliff
  lv_dtomb_step       a front under two rows of crow-steps, the cavetto cornice, pilasters, the door's own pediment (20 m)
  lv_dtomb_plain      a framed front, its cornice, the door's surround (18 m)
  lv_dcamel           a standing camel (its saddle and packs), lv_dcamel_kneel one couched
  lv_dtent            a Bedouin goat-hair tent: the cloth pulled over its poles, the woven band, guy ropes and pegs
  lv_dwreck           a wooden hull's bones, 40 m: the keel, the ribs, the planks left on its low side, the stem and the
                      stern post, the fallen mast — heeled over, half in the sand
  (written as three files, each under the asset lint's 2 MB: desert-monuments.json — the head, the temple;
   desert-tombs.json — the three tomb fronts; desert-life.json — the camels, the tent, the wreck, the columns, drums
   and capitals)
  lv_dcolumn          a whole column of the colonnade (9.5 m, fluted, its capital and abacus); lv_dcolumn_broken a stump
  lv_ddrum            a fallen drum (fluted, 1.6 m); lv_dcapital a fallen capital

    <bpy python> tools/blender/longvalley/desert.py      (the Blender Python module: see kitlib.py)

js/world/toolbox/landmarks/longvalley/desert.js places them (each site its own three-level mesh, by distance).
"""
import math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
from mathutils import Vector, noise
import bmesh, bpy

SAND = '#cfae80'      # the ruins' sandstone, sun-bleached
SAND2 = '#c4a174'
SAND3 = '#b89366'
ROSE = '#c98466'      # the tombs' rose rock
ROSE2 = '#b56e52'
DARK = '#2a1a14'


def mix(a, b, t):
    A, B = K.rgb(a) if isinstance(a, str) else a, K.rgb(b) if isinstance(b, str) else b
    return tuple(A[i] + (B[i] - A[i]) * t for i in range(3))


def weather(o, base, var=.09, seed=0., streak=.0, sandline=None):
    """Sandstone: blotchy, faint bedding lines, darker in the hollows (K.dirt after), sand-scoured paler near the foot."""
    b = K.rgb(base)
    def fn(co, n):
        v = noise.noise(Vector((co.x * .35 + seed, co.y * .35, co.z * .35))) * var
        bed = .04 * math.sin(co.z * 5.1 + noise.noise(Vector((co.x * .1, co.y * .1, seed))) * 3)
        st = streak * max(0., noise.noise(Vector((co.x * 2.1 + seed, co.y * 2.1, co.z * .15))))
        c = [max(0, min(1, b[i] * (1 + v + bed - st))) for i in range(3)]
        if sandline is not None and co.z < sandline + 1.2:
            t = max(0., min(1., (sandline + 1.2 - co.z) / 1.6)) * .5
            c = [c[i] + (K.rgb('#dcc196')[i] - c[i]) * t for i in range(3)]
        return c
    K.tint_by(o, fn)


def bake(o):
    """The object's transform baked into its mesh (export and the colour passes read the mesh in world space)."""
    bpy.context.view_layer.update()
    o.data.transform(o.matrix_world)
    o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)   # (else the transform is applied twice)
    bpy.context.view_layer.update()
    return o


def outward(o):
    """Faces wound outward (the kit is drawn one-sided)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def tube(a, b, r0, r1, tint, seg=8, name='tube'):
    """A tapered tube from a (radius r0) to b (r1)."""
    from mathutils import Matrix
    a, b = Vector(a), Vector(b); d = b - a
    o = K.cylinder((0, 0, 0), r0, d.length, tint, seg=seg, r_top=r1, name=name)
    o.data.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4())
    return o


def smooth(o):
    o['flat'] = False
    return o


def fluted_column(base, r, h, tint, flutes=12, rings=4, entasis=.08, name='col'):
    """A column shaft: 2 × flutes sides, the flutes' hollows cut in (every other vertex in), swelling a little a third up."""
    seg = flutes * 2
    bm = bmesh.new(); rows = []
    for j in range(rings + 1):
        t = j / rings; z = base[2] + h * t
        rr = r * (1 - .14 * t + entasis * math.sin(math.pi * min(1, t * 1.5)) * .5)
        rows.append([bm.verts.new((base[0] + rr * (1 - (.075 if k % 2 else 0)) * math.cos(2 * math.pi * k / seg),
                                   base[1] + rr * (1 - (.075 if k % 2 else 0)) * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(rows[-1]); bm.faces.new(list(reversed(rows[0])))
    return smooth(K._obj(bm, name, tint))


def capital(base, r, tint, h=1.3, name='cap'):
    """A capital: the necking, the bell flaring (acanthus rows suggested by a lumpy rim), the abacus."""
    prof = [(r * .86, 0), (r * .92, .12), (r * .9, .2), (r * 1.02, .55 * h), (r * 1.25, .82 * h), (r * 1.34, .9 * h), (0, .9 * h)]
    o = K.lathe(base, prof, tint, seg=14, name=name)
    K.displace(o, .05, .35, seed=int(base[0] * 13 + base[1] * 7) % 97)
    smooth(o)
    ab = K.box((base[0], base[1], base[2] + .9 * h + .17), (r * 2.9, r * 2.9, .34), tint, name + 'ab')
    K.bevel(ab, .05)
    return [o, ab]


def column(base, r, h, tint, name='column', flutes=12):
    """Base (plinth, torus), the fluted shaft, the capital: h to the top of the abacus."""
    x, y, z = base
    parts = [K.box((x, y, z + .18), (r * 2.7, r * 2.7, .36), tint, name + 'pl')]
    K.bevel(parts[0], .04)
    parts.append(smooth(K.lathe((x, y, z + .36), [(r * 1.22, 0), (r * 1.3, .12), (r * 1.22, .26), (r * 1.08, .3), (r * 1.08, .38), (0, .38)], tint, seg=14, name=name + 'tor')))
    shaft_h = h - .74 - 1.5
    parts.append(fluted_column((x, y, z + .74), r, shaft_h, tint, flutes=flutes, name=name + 'sh'))
    parts += capital((x, y, z + .74 + shaft_h), r * .87, tint, 1.3, name + 'cp')
    return parts


def entab(cx, cy, z, L, W, tint, name='ent'):
    """An entablature round an L × W plan at z: architrave (two fasciae), frieze, the cornice's moulding and its corona."""
    parts = []
    for dz, dh, grow in ((0, .45, 0), (.45, .45, .08), (.9, .9, .02), (1.8, .22, .25), (2.02, .38, .45), (2.4, .16, .55)):
        b = K.box((cx, cy, z + dz + dh / 2), (W + grow * 2, L + grow * 2, dh), tint, name)
        K.bevel(b, .03); parts.append(b)
    return parts


def gable(cx, cy, z, L, W, rise, tint, name='gable'):
    """A pediment roof over L (along Y) × W at z: the tympanum ends, the two slopes, raking cornices."""
    hw, hl = W / 2, L / 2
    v = [(cx - hw, cy - hl, z), (cx + hw, cy - hl, z), (cx, cy - hl, z + rise), (cx - hw, cy + hl, z), (cx + hw, cy + hl, z), (cx, cy + hl, z + rise)]
    f = [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (2, 1, 4, 5), (0, 3, 4, 1)]
    parts = [K.from_pydata(v, f, tint, name)]
    # the raking cornices: beams up the two front and back slopes, standing proud
    for yy in (cy - hl - .25, cy + hl + .25):
        for sd in (-1, 1):
            parts.append(K.beam((cx + sd * (hw + .5), yy, z - .1), (cx, yy, z + rise + .25), .55, .5, tint, name + 'rk'))
    return parts


# ------------------------------------------------------------------ the colossal head
def head():
    parts = []
    # the head: a dense sphere shaped as a face — origin at the chin's sand line, the face toward +Y
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    C0 = Vector((0, 0, 5.2))
    for v in bm.verts:
        x, y, z = v.co.x * 3.55, v.co.y * 3.9, v.co.z * 4.6
        # the face: flattened in front, a little narrower at the jaw
        if y > 0:
            fp = 3.05 - .32 * x * x / 3.5 - .05 * max(0, -z) ** 1.6
            y = min(y, fp + .25)
            jaw = 1 - .14 * max(0., (-z - 1.2) / 3.4)
            x *= jaw
        w = max(0., y) / 3.3
        # the brow ridge, the sockets, the eyes in them, the cheeks
        y += .38 * w * math.exp(-((z - 1.25) / .32) ** 2) * math.exp(-(x / 2.3) ** 2)
        for sx in (-1, 1):
            e = math.exp(-((x - sx * 1.2) / .62) ** 2 - ((z - .65) / .38) ** 2)
            y -= .55 * w * e
            y += .32 * w * math.exp(-((x - sx * 1.2) / .34) ** 2 - ((z - .62) / .19) ** 2)   # (the eyeball)
            y += .18 * w * math.exp(-((x - sx * 1.55) / .7) ** 2 - ((z + .4) / .6) ** 2)    # (the cheek)
        # the nose: a ridge from the brow down, broken off below the bridge (the tip gone)
        nz = max(0., min(1., (1.2 - z) / 2.0))
        nose = math.exp(-(x / (.42 + .25 * nz)) ** 2) * (nz if z > -.85 else 0) * (1 if z < 1.25 else 0)
        y += w * min(.95 * nose, .52 + .1 * noise.noise(Vector((x * 3, z * 3, 1.0))))
        # the mouth: the lips either side of the line, the philtrum, the chin
        y += .3 * w * math.exp(-((z + 1.55) / .2) ** 2) * math.exp(-(x / 1.05) ** 2)
        y += .26 * w * math.exp(-((z + 1.95) / .2) ** 2) * math.exp(-(x / .95) ** 2)
        y -= .12 * w * math.exp(-((z + 1.75) / .06) ** 2) * math.exp(-(x / 1.0) ** 2)
        y += .24 * w * math.exp(-((z + 2.95) / .45) ** 2) * math.exp(-(x / 1.1) ** 2)
        # wear: pitting and a few chips
        y += .05 * noise.noise(Vector((x * 1.3, y * 1.3, z * 1.3)))
        v.co = Vector((x, y, z)) + C0
    o = K._obj(bm, 'face', SAND2); smooth(o)
    weather(o, SAND2, .1, 3., .05, sandline=0)
    K.dirt(o, .32)
    parts.append(o)
    # the nemes: a shell over the crown and down behind the face, in bands, flaring to either side behind the ears
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    kill = []
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        if y > .42 and z < .62: kill.append(v); continue   # (the face's opening)
        if z < -.62 and y > -.2: kill.append(v); continue
        sx = 3.9 * (1 + .45 * max(0., min(1., (.35 - z) / 1.1)))   # (flaring below the temples)
        zt = z * 4.95 + (.25 if z > .5 else 0)
        zt = min(zt, 4.55 + .25 * (1 - x * x))   # (its top flattened: the nemes' broad crown)
        v.co = Vector((x * sx, y * 4.15 - .15, zt)) + C0
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    nm = K._obj(bm, 'nemes', SAND)
    # a solidify so it has a thickness from the front
    m = nm.modifiers.new('sol', 'SOLIDIFY'); m.thickness = .35; m.offset = 1; K._apply(nm)
    smooth(nm)
    b1, b2 = K.rgb('#dcbb88'), K.rgb('#9c7a4c')
    def stripes(co, n):
        t = math.sin(co.z * 4.5) * .5 + .5
        base = mix(b1, b2, 1 if t > .5 else 0)
        v = noise.noise(Vector((co.x * .4, co.y * .4, co.z * .4))) * .08
        return [c * (1 + v) for c in base]
    K.tint_by(nm, stripes); K.dirt(nm, .4)
    parts.append(nm)
    # the band across the brow, the uraeus (a rearing cobra) on it
    band = K.lathe((0, 0, 5.2 + 1.65), [(3.72, 0), (3.78, .25), (3.72, .5), (0, .5)], SAND3, seg=40, name='band')
    smooth(band); parts.append(band)
    ur = K.lathe((0, 3.75, 5.2 + 1.85), [(.22, 0), (.24, .35), (.17, .65), (.24, .9), (.1, 1.15), (0, 1.2)], '#a5823c', seg=8, name='uraeus')
    parts.append(ur)
    # the lappets: falling in front of the shoulders, striped, their ends in the sand
    for sx in (-1, 1):
        lp = K.box((sx * 3.55, 1.2, 1.6), (1.7, .7, 5.6), SAND, 'lappet')
        K.bevel(lp, .12)
        def lstripes(co, n):
            t = math.sin(co.z * 3.0) * .5 + .5
            return mix('#d6b382', '#aa8657', 1 if t > .5 else 0)
        K.tint_by(lp, lstripes); K.dirt(lp, .3)
        parts.append(lp)
        ear = K.sphere((sx * 3.45, .05, 5.5), .95, SAND2, sub=2, scale=(.35, .65, 1.15), name='ear'); smooth(ear); parts.append(ear)
    # the false beard: a plaited strap down from the chin into the sand
    bd = K.lathe((0, 2.35, -1.0), [(.62, 0), (.66, .8), (.58, 1.6), (.5, 2.3), (.44, 2.7), (0, 2.75)], SAND3, seg=10, name='beard')
    def plait(co, n):
        return mix('#b48f62', '#93734d', 1 if (math.sin(co.z * 7) > 0) else 0)
    K.tint_by(bd, plait); parts.append(bd)
    return parts


# ------------------------------------------------------------------ the temple
def temple():
    W, L = 22.0, 38.0
    parts = []
    # the podium: a base moulding, the die, the crown moulding (its front cut by the steps)
    for z0, h, grow, t in ((-1.5, .7, .55, SAND3), (-.8, 3.2, 0, SAND2), (2.4, .4, .3, SAND), (2.8, .4, .5, SAND)):
        b = K.box((0, -1.0, z0 + h / 2), (W + 2 + grow * 2, L + grow * 2 - 2, h), t, 'podium'); K.bevel(b, .05); parts.append(b)
    top = 3.2
    # the steps across the front (+Y), between two cheek walls
    for s in range(9):
        b = K.box((0, L / 2 - 1.0 + .45 + s * .78, -1.5 + (top + 1.5) * (1 - (s + .5) / 9) / 2), (W * .7, .8, (top + 1.5) * (1 - (s + .5) / 9)), SAND if s % 2 else SAND2, 'step')
        parts.append(b)
    for sx in (-1, 1):
        b = K.box((sx * (W * .35 + .8), L / 2 + 2.6, -1.5 + (top + 1.6) / 2), (1.6, 7.4, top + 1.6), SAND2, 'cheek'); K.bevel(b, .05); parts.append(b)
    # the floor
    parts.append(K.box((0, 0, top + .1), (W, L, .2), SAND, 'floor'))
    # the peristyle: 6 across the ends, 9 down the sides (corners shared)
    colH, r = 11.5, .95
    xs = [-W / 2 + 1.4 + j * (W - 2.8) / 5 for j in range(6)]
    ys = [-L / 2 + 1.4 + j * (L - 2.8) / 8 for j in range(9)]
    spots = {(x, ys[0]) for x in xs} | {(x, ys[-1]) for x in xs} | {(xs[0], y) for y in ys} | {(xs[-1], y) for y in ys}
    random.seed(4)
    for k, (x, y) in enumerate(sorted(spots)):
        if (x, y) in ((xs[-1], ys[3]), (xs[0], ys[5])):   # (two fallen: their stumps)
            parts.append(fluted_column((x, y, top + .2), r, 2.2 + random.random() * 1.5, SAND2, name='stump'))
            continue
        parts += column((x, y, top + .2), r, colH, SAND if k % 3 else SAND2, name='pc')
    # the entablature, the pediment and the roof (its back third fallen in)
    parts += entab(0, 0, top + .2 + colH, L, W, SAND)
    parts += gable(0, 4.5, top + .2 + colH + 2.56, L - 9, W + 1.1, 4.6, SAND2)
    # the cella: walls with pilasters, its door in the front wall
    cz = top + .2
    for sx in (-1, 1):
        wl = K.box((sx * (W / 2 - 4.4), -2.5, cz + 4.75), (1.2, L - 14, 9.5), SAND2, 'cella'); K.bevel(wl, .04); parts.append(wl)
        for j in range(5):
            pl = K.box((sx * (W / 2 - 3.7), -2.5 - (L - 14) / 2 + 1.2 + j * (L - 16.4) / 4, cz + 4.75), (.3, .9, 9.5), SAND, 'pil'); parts.append(pl)
    parts.append(K.box((0, -2.5 - (L - 14) / 2, cz + 4.75), (W - 8.8 + 1.2, 1.2, 9.5), SAND2, 'back'))
    for sx in (-1, 1):
        parts.append(K.box((sx * (W - 8.8 + 1.2) / 4 + sx * 1.0, -2.5 + (L - 14) / 2, cz + 4.75), ((W - 8.8 + 1.2) / 2 - 2.0, 1.2, 9.5), SAND2, 'front'))
    parts.append(K.box((0, -2.5 + (L - 14) / 2, cz + 8.0), (4.4, 1.2, 3.0), SAND2, 'lintel'))
    dr = K.box((0, -2.5 + (L - 14) / 2 - .2, cz + 3.25), (3.2, 1.0, 6.5), DARK, 'door'); K.trim(dr, None); parts.append(dr)
    fr = K.box((0, -2.5 + (L - 14) / 2 + .62, cz + 3.4), (4.4, .25, 7.0), SAND, 'doorframe'); parts.append(fr)
    # blocks fallen round it, half buried
    for k in range(14):
        a = random.random() * 2 * math.pi; d = 15 + random.random() * 10
        x, y = math.cos(a) * d * .8, math.sin(a) * d * 1.2
        if y > L / 2 - 2 and abs(x) < W * .45: continue
        b = K.box((0, 0, 0), (1.2 + random.random() * 1.6, .9 + random.random() * 1.2, .8 + random.random() * .7), SAND2 if k % 2 else SAND3, 'block')
        b.rotation_euler = (random.random() * .3, random.random() * .3, random.random() * 3); b.location = (x, y, .1 + random.random() * .3); bake(b); K.bevel(b, .06); parts.append(b)   # (turned about its own centre)
    for k in range(3):
        a = 2.2 + k * 1.1; parts.append(drum_obj((math.cos(a) * 17, math.sin(a) * 23, .55), a * 1.7, 2.0, .9))
    for o in parts:
        if o.get('tint') and abs(o['tint'][0] - K.rgb(DARK)[0]) > .05:
            weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in o['tint']), .08, o.name.__hash__() % 7, .04, sandline=-.6)
            K.trim(o, 'sandstone')
        K.dirt(o, .35)
    return parts


def drum_obj(c, yaw, L, r, tint=SAND2):
    o = fluted_column((0, 0, -L / 2), r, L, tint, flutes=12, rings=2, entasis=0, name='drum')
    o.rotation_euler = (math.pi / 2, 0, yaw); o.location = Vector(c); bake(o)
    return o


# ------------------------------------------------------------------ the tombs
def slab_back(w, h, depth, tint):
    """The rock the front is cut from: a slab running back into the cliff (−Y), its edges ragged."""
    b = K.box((0, -depth / 2 - 1.2, h / 2 - .3), (w + 4, depth, h + .6), tint, 'rock')   # (its foot ~1 m below the forecourt)
    K.subdivide(b, 2, simple=True); K.displace(b, .7, 3.5, seed=11)
    return b


def tomb_khazneh():
    w, h = 30.0, 40.0
    parts = [slab_back(w, h + 4, 8, ROSE2)]
    y0 = 1.1   # (the front's plane)
    # a recessed field the whole front is carved into (dark at its edges)
    parts.append(K.box((0, y0 - .9, h / 2), (w + 1.0, .6, h + .6), mix(ROSE2, '#000000', .25), 'field'))
    # lower storey: a stylobate, six columns, the entablature, the pediment over the middle four
    parts.append(K.box((0, y0 + .6, .35), (w - 1, 3.0, .7), ROSE, 'stylo'))
    ly = h * .44
    xs = [-w / 2 + 2.0 + j * (w - 4.0) / 5 for j in range(6)]
    for x in xs: parts += column((x, y0 + 1.1, .7), .78, ly - .7, ROSE, name='kc')
    parts += entab(0, y0 + .8, ly, 3.4, w - .6, ROSE)
    parts += [g for g in gable(0, y0 + .8, ly + 2.56, 3.2, w * .55, 3.6, ROSE)]
    # the doors: the great one in the middle, deep, its frame and pediment; two smaller in the outer bays
    for x, dw, dh in ((0, 4.4, ly * .62), (-(xs[0] + xs[1]) / 2 * -1, 2.2, ly * .38), ((xs[0] + xs[1]) / 2, 2.2, ly * .38)):
        parts.append(K.box((x, y0 + .25, .7 + dh / 2), (dw, .1, dh), DARK, 'door'))
        for sx in (-1, 1): parts.append(K.box((x + sx * (dw / 2 + .3), y0 + .1, .7 + dh / 2 + .3), (.6, .5, dh + .6), ROSE, 'frame'))
        parts.append(K.box((x, y0 + .25, .7 + dh + .9), (dw + 1.8, .9, .5), ROSE, 'lintel'))
    # the upper storey: a podium course, the tholos (round, its columns and conical roof, the urn), two half pediments
    uy = ly + 2.56 + .2
    parts.append(K.box((0, y0 + .3, uy + .6), (w - 1.0, 2.0, 1.2), ROSE, 'attic'))
    tz = uy + 1.2
    th = h * .34
    parts.append(smooth(K.lathe((0, y0 - .8, tz), [(w * .13, 0), (w * .13, th), (w * .145, th + .2), (w * .145, th + .7), (0, th + .7)], ROSE2, seg=28, name='tholos')))
    for k in range(6):
        a = math.pi * (k + .5) / 6
        parts += column((math.cos(a) * w * .15 - 0, y0 - .8 + math.sin(a) * w * .15, tz), .42, th, ROSE, name='tc', flutes=10)
    parts.append(smooth(K.lathe((0, y0 - .8, tz + th + .7), [(w * .155, 0), (w * .1, 1.6), (w * .03, 3.2), (0, 3.3)], ROSE, seg=28, name='cone')))
    parts.append(smooth(K.lathe((0, y0 - .8, tz + th + 4.0), [(.4, 0), (.9, .7), (.95, 1.3), (.6, 1.9), (.3, 2.3), (.5, 2.6), (0, 2.7)], ROSE2, seg=14, name='urn')))
    for sx in (-1, 1):
        cx = sx * w * .36
        for x in (cx - sx * 3.2, cx + sx * 3.2): parts += column((x, y0 + .6, tz), .5, th * .8, ROSE, name='uc', flutes=10)
        parts += entab(cx, y0 + .3, tz + th * .8, 2.4, 9.6, ROSE)
        hp = K.from_pydata([(cx - sx * 4.8, y0 - .6, tz + th * .8 + 2.6), (cx + sx * 4.8, y0 - .6, tz + th * .8 + 2.6), (cx + sx * 4.8, y0 - .6, tz + th * .8 + 5.2),
                            (cx - sx * 4.8, y0 + 1.6, tz + th * .8 + 2.6), (cx + sx * 4.8, y0 + 1.6, tz + th * .8 + 2.6), (cx + sx * 4.8, y0 + 1.6, tz + th * .8 + 5.2)],
                           [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)] if sx > 0 else [(2, 1, 0), (3, 4, 5), (1, 4, 3, 0), (2, 5, 4, 1), (0, 3, 5, 2)], ROSE, 'halfped')
        parts.append(hp)
    # eagles / acroteria: small blocks on the pediment's peaks
    for x, z in ((0, ly + 2.56 + 3.7), (-w * .36 - 4.8 * -1, tz + th * .8 + 5.2)):
        parts.append(K.box((x, y0 + .8, z + .45), (.9, .9, .9), ROSE, 'acro'))
    for o in parts:
        t = o.get('tint')
        if t and sum(t) > .6:
            weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in t), .1, 5., .1, sandline=0)
            K.trim(o, 'sandstone')
        else: K.trim(o, None)
        K.dirt(o, .4)
    return parts


def tomb_step():
    w, h = 20.0, 26.0
    parts = [slab_back(w, h, 6, ROSE2)]
    y0 = 1.0
    body = h * .7
    parts.append(K.box((0, y0 - .3, body / 2), (w, 1.0, body), ROSE, 'front'))
    for sx in (-1, 1):
        pl = K.box((sx * (w / 2 - .7), y0 + .4, body / 2), (1.4, .9, body), ROSE2, 'pilaster'); K.bevel(pl, .06); parts.append(pl)
        parts += capital((sx * (w / 2 - .7), y0 + .4, body - 1.2), .55, ROSE, 1.1, 'pc')
    # the cavetto cornice (a curved flare), the crow-steps above in two rows
    cv = K.from_pydata(*_cavetto(w + 1.2, 1.6, 1.4, y0 + .3, body), ROSE, 'cavetto'); m = cv.modifiers.new('sol', 'SOLIDIFY'); m.thickness = .4; K._apply(cv)
    parts.append(smooth(cv))
    zc = body + 1.4
    for r in range(2):
        n = 4 - r
        for j in range(n):
            x = -w / 2 + w * (j + .5 + r * .5) / 4
            sw = w / 8
            for s in range(3):
                b = K.box((x, y0 - .2 - r * 1.2, zc + r * 3.6 + s * 1.15 + .575), (sw * 2 * (1 - s * .28), 1.4, 1.15), ROSE if (j + s) % 2 else ROSE2, 'crow'); K.bevel(b, .05); parts.append(b)
    # the door: deep, its frame, two small pilasters and a pediment of its own
    dw, dh = w * .28, body * .52
    parts.append(K.box((0, y0 + .24, dh / 2), (dw, .1, dh), DARK, 'door'))   # (the doorway: a dark opening on the front)
    for sx in (-1, 1): parts.append(K.box((sx * (dw / 2 + .35), y0 + .3, dh / 2 + .2), (.7, .4, dh + .4), ROSE, 'frame'))
    parts.append(K.box((0, y0 + .3, dh + .2), (dw + 1.4, .4, .4), ROSE, 'frame'))
    for sx in (-1, 1): parts.append(K.box((sx * (dw / 2 + 1.1), y0 + .45, dh / 2 + .4), (.7, .6, dh + .8), ROSE2, 'dpil'))
    parts += gable(0, y0 + .4, dh + .8, .8, dw + 3.2, 1.8, ROSE)
    parts.append(K.box((0, y0 + .5, body * .82), (w * .85, .5, .6), ROSE2, 'frieze'))
    for o in parts:
        t = o.get('tint')
        if t and sum(t) > .6:
            weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in t), .1, 7., .1, sandline=0); K.trim(o, 'sandstone')
        else: K.trim(o, None)
        K.dirt(o, .4)
    return parts


def _cavetto(w, h, out, y0, z0, seg=6):
    """A cavetto cornice's curved face: a quarter hollow flaring out over the front, w wide."""
    V, F = [], []
    for k in range(seg + 1):
        a = k / seg * math.pi / 2
        yy = y0 + out * (1 - math.cos(a)); zz = z0 + h * math.sin(a)
        V += [(-w / 2, yy, zz), (w / 2, yy, zz)]
    for k in range(seg): F.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    n = len(V); V += [(-w / 2, y0 - .8, z0 + h), (w / 2, y0 - .8, z0 + h)]
    F.append((n - 2, n - 1, n + 1, n)); F.append((n - 1, n - 2, n, n + 1)[::-1])
    return V, F


def tomb_plain():
    w, h = 18.0, 22.0
    parts = [slab_back(w, h, 6, ROSE2)]
    y0 = 1.0
    body = h * .86
    parts.append(K.box((0, y0 - .3, body / 2), (w, 1.0, body), ROSE, 'front'))
    for sx in (-1, 1): parts.append(K.box((sx * (w / 2 - .5), y0 + .3, body / 2), (1.0, .6, body), ROSE2, 'edge'))
    for dz, dh, grow in ((0, .5, .2), (.5, .4, .5), (.9, .35, .8)):
        b = K.box((0, y0 + .2 + grow / 2, body + dz + dh / 2), (w + grow * 2, 1.0 + grow, dh), ROSE, 'cornice'); K.bevel(b, .04); parts.append(b)
    dw, dh = w * .34, body * .48
    parts.append(K.box((0, y0 + .24, dh / 2), (dw, .1, dh), DARK, 'door'))
    for k, g in enumerate((.5, 1.1)):
        for sx in (-1, 1): parts.append(K.box((sx * (dw / 2 + g * .5), y0 + .2 + k * .15, dh / 2 + g * .5), (g * .9, .3, dh + g), ROSE if k else ROSE2, 'surround'))
        parts.append(K.box((0, y0 + .2 + k * .15, dh + g * .75), (dw + g * 2, .3, g * .5), ROSE if k else ROSE2, 'surround'))
    parts.append(K.box((0, y0 + .5, dh + 1.6), (dw + 3, .8, .7), ROSE, 'lintel'))
    for o in parts:
        t = o.get('tint')
        if t and sum(t) > .6:
            weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in t), .1, 9., .1, sandline=0); K.trim(o, 'sandstone')
        else: K.trim(o, None)
        K.dirt(o, .4)
    return parts


# ------------------------------------------------------------------ camels and tents
def camel(kneel=False, coat='#b88f5e'):
    parts = []
    by = .55 if kneel else 1.75
    body = K.sphere((0, 0, by), 1, coat, sub=3, scale=(.5, 1.15, .52), name='body'); smooth(body); parts.append(body)
    hump = K.sphere((0, -.12, by + .42), 1, coat, sub=3, scale=(.42, .55, .5), name='hump'); smooth(hump); parts.append(hump)
    chest = K.sphere((0, .85, by - .05), 1, coat, sub=2, scale=(.4, .45, .45), name='chest'); smooth(chest); parts.append(chest)
    # the neck: down and forward then up, in three tapering segments; the head and its snout
    nk = [(0, 1.05, by + .05), (0, 1.55, by - .25 if not kneel else by + .1), (0, 1.95, by + .25 if not kneel else by + .55), (0, 2.1, by + .85 if not kneel else by + 1.1)]
    for a, b, r in zip(nk, nk[1:], (.28, .22, .18)):
        parts.append(smooth(tube(a, b, r, r * .85, coat, name='neck')))
    hd = K.sphere((0, 2.25, nk[-1][2] + .1), 1, coat, sub=2, scale=(.17, .36, .19), name='head'); smooth(hd); parts.append(hd)
    sn = K.sphere((0, 2.55, nk[-1][2] - .02), 1, mix(coat, '#3a2a1e', .25), sub=2, scale=(.13, .16, .13), name='snout'); smooth(sn); parts.append(sn)
    for sx in (-1, 1): parts.append(K.sphere((sx * .12, 2.12, nk[-1][2] + .32), 1, coat, sub=1, scale=(.04, .05, .08), name='ear'))
    # legs: thigh, shin with a knee, a splayed pad
    if not kneel:
        for x, y in ((.26, .8), (-.26, .8), (.28, -.75), (-.28, -.75)):
            up = K.cylinder((x, y, by - 1.0), .14, 1.0, coat, seg=7, r_top=.2, name='leg'); smooth(up); parts.append(up)
            dn = K.cylinder((x, y + .03, .08), .07, 1.0, coat, seg=6, r_top=.1, name='shin'); smooth(dn); parts.append(dn)
            parts.append(K.sphere((x, y + .03, 1.07), .11, coat, sub=1, name='knee'))
            parts.append(K.sphere((x, y + .08, .05), 1, mix(coat, '#3a2a1e', .3), sub=1, scale=(.13, .17, .06), name='pad'))
    else:
        for sx in (-1, 1):
            for y in (.75, -.6):
                lg = K.sphere((sx * .42, y, .22), 1, coat, sub=2, scale=(.16, .55, .18), name='fold'); smooth(lg); parts.append(lg)
    tl = K.beam((0, -1.12, by + .1), (0, -1.2, by - .55), .06, .08, mix(coat, '#3a2a1e', .3), 'tail'); parts.append(tl)
    # the saddle: a blanket over the hump, its fringe, the wooden frame, the packs either side
    bl = K.sphere((0, -.1, by + .5), 1, '#8e2a2a', sub=3, scale=(.56, .62, .45), name='blanket')
    bm_ = bmesh.new(); bm_.from_mesh(bl.data); kill = [v for v in bm_.verts if v.co.z < -.25]; bmesh.ops.delete(bm_, geom=kill, context='VERTS'); bm_.to_mesh(bl.data); bm_.free()
    def weave(co, n):
        t = math.sin(co.y * 14) > .3
        return mix('#8e2a2a', '#d6a64a', .7 if t else 0)
    K.tint_by(bl, weave); smooth(bl); parts.append(bl)
    for y in (.35, -.55): parts.append(K.beam((-.45, y, by + .75), (.45, y, by + .75), .1, .12, '#5e4a38', 'frame'))
    for sx in (-1, 1):
        pk = K.box((sx * .62, -.1, by + .15), (.34, .8, .6), '#7a5f43', 'pack'); K.bevel(pk, .1); parts.append(pk)
    for o in parts: K.trim(o, None)
    return parts


def tent():
    parts = []
    Wd, Dp = 8.0, 5.0
    poles = [(-2.6, 0, 2.3), (0, 0, 2.5), (2.6, 0, 2.3), (-3.6, -1.9, 1.4), (3.6, -1.9, 1.4), (-3.6, 1.9, 1.5), (3.6, 1.9, 1.5)]
    nx, ny = 24, 14
    V, F, C = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -Wd / 2 - .4 + (Wd + .8) * i / nx; y = -Dp / 2 - .3 + (Dp + .6) * j / ny
            z = .55
            for px, py, ph in poles: z = max(z, ph - .55 * math.hypot((x - px) * .9, (y - py) * 1.1) ** 1.1)
            if y > Dp / 2 - .2: z = max(z, 1.55 - .3 * abs(x) / (Wd / 2))   # (the open front: held up on its poles)
            z += .05 * math.sin(x * 2.2) * math.sin(y * 1.7)
            V.append((x, y, z))
    for j in range(ny):
        for i in range(nx): F.append((j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i))
    cloth = K.from_pydata(V, F, '#2f2622', 'cloth')
    m = cloth.modifiers.new('sol', 'SOLIDIFY'); m.thickness = .05; K._apply(cloth)
    def strips(co, n):
        base = mix('#4a3b32', '#30261f', 1 if math.sin(co.y * 7.5) > .2 else 0)
        edge = max(0., (abs(co.x) - (Wd / 2 - .9)) / .9, (abs(co.y) - (Dp / 2 - .7)) / .7)   # ([10 Dec] paler, sun-faded edges)
        base = mix(base, '#8a7a66', min(1., edge) * .7)
        if abs(co.y) < .35: base = mix('#8a3a2a', '#c49a4a', 1 if math.sin(co.x * 9) > 0 else 0)   # (the woven band down its middle)
        return base
    K.tint_by(cloth, strips); smooth(cloth); parts.append(cloth)
    # the back and sides: a hanging wall of the same cloth (the front left open)
    parts.append(K.box((0, -Dp / 2 - .25, .45), (Wd + .6, .05, .9), '#2c231e', 'wall'))
    for sx in (-1, 1): parts.append(K.box((sx * (Wd / 2 + .3), -.3, .45), (.05, Dp - .3, .9), '#2c231e', 'wall'))
    for px, py, ph in poles: parts.append(K.cylinder((px, py, 0), .05, ph, '#5e4a38', seg=5, name='pole'))
    for px, py, ph in poles[3:]:
        ox, oy = math.copysign(1.8, px), math.copysign(1.4, py)
        parts.append(K.beam((px, py, ph - .1), (px + ox, py + oy, .02), .02, .02, '#c8b48c', 'rope'))
        parts.append(K.box((px + ox, py + oy, .1), (.06, .06, .25), '#5e4a38', 'peg'))
    for k, x in enumerate((-1.6, -.5, .6, 1.7)):   # ([10 Dec] cushions along the back, the front open)
        cu = K.box((x, -.9, .25), (.9, .5, .4), ['#8e2a2a', '#c49a4a', '#2a4a7a', '#6a2a5a'][k], 'cushion'); K.bevel(cu, .12); parts.append(cu)
    rug = K.box((0, .6, .03), (4.5, 2.6, .05), '#9a3324', 'rug')
    K.tint_by(rug, lambda co, n: mix('#9a3324', '#d9b35a', 1 if (int(co.x * 2) + int(co.y * 2)) % 2 else .2)); parts.append(rug)
    for o in parts: K.trim(o, None)
    return parts



def goods():
    """The camp's goods (pass 3): grain sacks, water jars, a camel saddle on its frame, rolled rugs, a brass tray."""
    parts = []
    random.seed(31)
    for k in range(5):
        sk = K.sphere((random.random() * 1.6 - .8, random.random() * 1.2 - .6, .32), 1, ['#b39a74', '#a58c66', '#c0a780'][k % 3], sub=2, scale=(.38, .3, .36), name='sack')
        smooth(sk); K.displace(sk, .04, .4, seed=k); parts.append(sk)
    for k in range(3):
        x = 1.4 + k * .55
        parts.append(smooth(K.lathe((x, .6, 0), [(.12, 0), (.28, .15), (.3, .4), (.2, .65), (.1, .75), (.13, .82), (0, .83)], ['#a8643c', '#9a5a36', '#b87348'][k], seg=12, name='jar')))
    fr = K.box((-1.6, 1.0, .35), (.9, .6, .7), '#5e4a38', 'sframe'); parts.append(fr)
    sd = K.sphere((-1.6, 1.0, .75), 1, '#8e2a2a', sub=2, scale=(.55, .4, .18), name='saddle'); smooth(sd); parts.append(sd)
    for k in range(3):
        r = K.cylinder((0, 0, 0), .16, 1.6, ['#9a3324', '#c49a4a', '#2a4a7a'][k], seg=10, name='roll'); r.rotation_euler = (0, math.pi / 2, 0); r.location = (.2, 1.4 + k * .1, .17 + k * .3); bake(r); smooth(r); parts.append(r)
    parts.append(K.cylinder((-.4, -1.2, 0), .35, .06, '#b8913c', seg=16, name='tray'))
    for o in parts: K.trim(o, None); K.dirt(o, .25)
    return parts

# ------------------------------------------------------------------ the wreck
def wreck():
    parts = []
    Lh, Bm, Hh = 40.0, 9.0, 6.0
    heel = .42
    from mathutils import Matrix
    R = Matrix.Rotation(heel, 4, 'Y')
    def P(x, y, z):   # (hull frame: y along, x across, z up) → heeled
        return tuple(R @ Vector((x, y, z)))
    wood, wood2, wet = '#5a4634', '#4a3a2c', '#3a2e24'
    def half(t):   # the hull's half beam at t (−1 stern … 1 bow)
        return Bm / 2 * (1 - abs(t) ** 2.4) * (1 - .15 * max(0, t))
    # the keel, the stem (curving up at the bow) and the stern post
    parts.append(K.beam(P(0, -Lh / 2, 0), P(0, Lh / 2 - 1.5, .2), .8, .9, wood2, 'keel'))
    stem = [(0, Lh / 2 - 1.5, .2), (0, Lh / 2 + .5, 2.2), (0, Lh / 2 + 1.2, 4.6), (0, Lh / 2 + 1.0, 6.5)]
    for a, b in zip(stem, stem[1:]): parts.append(K.beam(P(*a), P(*b), .7, .7, wood2, 'stem'))
    parts.append(K.beam(P(0, -Lh / 2, 0), P(0, -Lh / 2 - .8, 5.8), .7, .7, wood2, 'stern'))
    # the ribs: each a curve of short beams from the keel up the side, some broken short
    random.seed(9)
    nr = 22
    for j in range(nr):
        t = -1 + 2 * (j + .5) / nr; y = t * Lh / 2 * .95; hb = half(t)
        if random.random() < .12: continue
        for sd in (-1, 1):
            top = Hh * (1 - .15 * abs(t)) * (.45 + .4 * random.random() if (sd > 0 and random.random() < .5) else 1)
            pts = []
            for k in range(6):
                a = k / 5 * math.pi / 2
                pts.append((sd * hb * math.sin(a), y, (1 - math.cos(a)) * min(top, hb * 1.1) + (k / 5) ** 2 * max(0, top - hb * 1.1)))
            for a, b in zip(pts, pts[1:]): parts.append(K.beam(P(*a), P(*b), .34, .38, wood if j % 2 else wood2, 'rib'))
    # the planks left on the low side (−x, heeled down into the sand), a few strakes, gaps between
    for r in range(6):
        if r in (2,): continue
        a = (r + .5) / 6 * math.pi / 2
        for seg in range(8):
            t0, t1 = -.9 + seg * .23, -.9 + seg * .23 + .2
            if random.random() < .25: continue
            p0 = (-half(t0) * math.sin(a), t0 * Lh / 2, (1 - math.cos(a)) * half(t0) * 1.1)
            p1 = (-half(t1) * math.sin(a), t1 * Lh / 2, (1 - math.cos(a)) * half(t1) * 1.1)
            parts.append(K.beam(P(*p0), P(*p1), .22, .5, '#6a5440', 'plank'))
    # a deck beam or two, the mast fallen across the sand beside it
    for y in (-8, 4):
        parts.append(K.beam(P(-half(y / (Lh / 2)), y, Hh * .8), P(half(y / (Lh / 2)) * .6, y, Hh * .8), .3, .3, wood, 'beam'))
    parts.append(K.cylinder((0, 0, 0), .4, 18, wood2, seg=8, r_top=.25, name='mast'))
    m = parts[-1]; m.rotation_euler = (math.pi / 2 - .08, 0, 1.15); m.location = Vector((5.5, -2, .3)); bake(m)
    # sand drifted into the hull
    for k in range(5):
        d = K.sphere(P(-1.5 + random.random() * 2, -14 + k * 7, .4), 1, '#d8bd8f', sub=2, scale=(3.2, 4.4, 1.1), name='sandin'); smooth(d); K.displace(d, .2, 1.2, seed=k); parts.append(d)
    def salt(co, n):
        c = K.rgb(wood)
        v = noise.noise(Vector((co.x * .8, co.y * .8, co.z * .8))) * .12
        w_ = max(0., min(1., (1.2 - co.z) / 1.6))
        return [max(0, c[i] * (1 + v) * (1 - .35 * w_)) + .03 * max(0, n.z) for i in range(3)]
    for o in parts:
        if o.name.startswith('sandin'): continue
        K.tint_by(o, salt)
    for o in parts: K.trim(o, None); K.dirt(o, .3)
    return parts


# ------------------------------------------------------------------ columns, drums, capitals (the Cité des Sables)
def dcolumn():
    ps = column((0, 0, -.8), .78, 10.3, SAND, name='dc')
    for o in ps: weather(o, SAND, .09, 2., .05, sandline=0); K.trim(o, 'sandstone'); K.dirt(o, .35)
    return ps


def dcolumn_broken():
    ps = [K.box((0, 0, -.25), (2.1, 2.1, 1.1), SAND2, 'pl'), fluted_column((0, 0, .3), .78, 3.4, SAND2, name='st')]
    # the break: a jagged top
    top = K.sphere((0, 0, 3.7), .78, SAND3, sub=2, scale=(1, 1, .35), name='brk'); K.displace(top, .2, .6, seed=3); ps.append(top)
    for o in ps: weather(o, SAND2, .1, 4., .06, sandline=0); K.trim(o, 'sandstone'); K.dirt(o, .4)
    return ps


def ddrum():
    o = drum_obj((0, 0, .7), 0, 1.6, .8)
    weather(o, SAND2, .1, 6., .05); K.trim(o, 'sandstone'); K.dirt(o, .35)
    return [o]


def dcapital():
    ps = capital((0, 0, 0), .8, SAND, 1.3, 'fc')
    for o in ps:
        o.rotation_euler = (1.25, .2, .6); o.location = Vector((0, 0, .7)); bake(o)
        weather(o, SAND, .1, 8., .05); K.trim(o, 'sandstone'); K.dirt(o, .35)
    return ps



# ------------------------------------------------------------------ the Cité des Sables: theatre, arch, statue (pass 3)
def sector(r0, r1, a0, a1, z0, z1, tint, seg=3, name='sector'):
    """A block of an annular sector: radii r0…r1, angles a0…a1 (0 = −Y, toward +X), from z0 to z1."""
    V, F = [], []
    for k in range(seg + 1):
        a = a0 + (a1 - a0) * k / seg
        for r in (r0, r1):
            for z in (z0, z1): V.append((math.sin(a) * r, -math.cos(a) * r, z))
    for k in range(seg):
        b = k * 4; n = b + 4
        F += [(b + 1, b + 3, n + 3, n + 1), (b, n, n + 2, b + 2), (b, b + 1, n + 1, n), (b + 2, n + 2, n + 3, b + 3)]
    F += [(0, 2, 3, 1), (seg * 4, seg * 4 + 1, seg * 4 + 3, seg * 4 + 2)]
    return K.from_pydata(V, F, tint, name)


def theatre():
    """The theatre (r 42 m): the cavea's 14 tiers in a half ring behind the orchestra (−Y), gaps where the seats fell,
    more toward the top; a walkway half way up; the aisles; the orchestra's floor; the stage and the scaenae frons — its
    three doors, two storeys of columns (some fallen), its top broken."""
    random.seed(21)
    parts, R = [], 42.0
    r0 = R * .35
    for row in range(14):
        rad = r0 + row * 1.6 + (1.2 if row >= 7 else 0)
        z1 = -.6 + (row + 1) * .62 + (.3 if row >= 7 else 0)
        n = 22 + row * 2
        for j in range(n):
            if random.random() < .06 + row * .03: continue
            a0 = -math.pi / 2 + math.pi * j / n; a1 = -math.pi / 2 + math.pi * (j + 1) / n
            if j % 6 == 3: z1b = z1 - .4   # (an aisle: its steps a little lower)
            else: z1b = z1
            parts.append(sector(rad, rad + 1.6, a0 + .004, a1 - .004, -1.0, z1b, SAND if (row + j) % 3 else SAND2, seg=2, name='seat'))
    # the walkway's wall at row 7 and the outer wall, broken
    for rad, h in ((r0 + 7 * 1.6, 1.2), (r0 + 14 * 1.6 + 1.2, 2.5)):
        n = 40
        for j in range(n):
            if random.random() < .35: continue
            a0 = -math.pi / 2 + math.pi * j / n; a1 = a0 + math.pi / n
            zt = -.6 + (14 if h > 2 else 7) * .62 + h * (.4 + .6 * random.random())
            parts.append(sector(rad - .6, rad, a0, a1, -1.0, zt, SAND3, seg=2, name='wall'))
    # the orchestra's floor, the stage, the frons
    parts.append(sector(0, r0, -math.pi / 2, math.pi / 2, -.3, .05, '#d2b88f', seg=16, name='orchestra'))
    st = K.box((0, 4.2, .6), (r0 * 2.4, 5.0, 1.3), SAND2, 'stage'); K.bevel(st, .04); parts.append(st)
    fw = r0 * 2.6
    for k in range(9):
        x0 = -fw / 2 + k * fw / 9
        top = 9 + 5 * random.random() if k not in (0, 8) else 4 + 3 * random.random()
        b = K.box((x0 + fw / 18, 8.4, top / 2), (fw / 9 - .05, 2.2, top), SAND2 if k % 2 else SAND, 'frons'); parts.append(b)
    for x, w, h in ((0, 3.6, 6.0), (-fw * .28, 2.4, 4.6), (fw * .28, 2.4, 4.6)):
        parts.append(K.box((x, 7.25, 1.3 + h / 2), (w, .1, h), DARK, 'door'))
        for sx in (-1, 1): parts.append(K.box((x + sx * (w / 2 + .35), 7.15, 1.3 + h / 2 + .2), (.7, .5, h + .4), SAND, 'jamb'))
        parts.append(K.box((x, 7.15, 1.3 + h + .6), (w + 1.6, .6, .7), SAND, 'lintel'))
    for k in range(-2, 3):   # the niches between the doors
        if k == 0: continue
        x = k * fw * .14
        parts.append(K.box((x, 7.3, 3.6), (1.6, .1, 3.2), mix(SAND2, '#000000', .45), 'niche'))
    for tier, (z0, h) in enumerate(((1.3, 5.6), (7.4, 4.2))):
        for k in range(8):
            x = -fw / 2 + 2 + k * (fw - 4) / 7
            if random.random() < (.2 if tier == 0 else .5):
                if tier == 0: parts.append(drum_obj((x + 1.5, 4.5 + random.random() * 4, .5), random.random() * 3, 1.6, .55))
                continue
            parts += column((x, 6.6, z0), .5, h, SAND, name='fc', flutes=10)
        if tier == 0: parts += entab(0, 6.8, z0 + h, 1.6, fw - 2, SAND)
    for o in parts:
        t = o.get('tint')
        if t and sum(t) > .6: weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in t), .08, 12., .04, sandline=-.5); K.trim(o, 'sandstone')
        else: K.trim(o, None)
        K.dirt(o, .3)
    return parts


def arch():
    """A triumphal arch over a 12 m way (the passage along Y): two piers with engaged columns on both faces, the barrel
    vault, its keystone, the entablature, the attic with its inscription panel — one corner of it fallen."""
    random.seed(22)
    parts, span, pw, hgt, dep = [], 12.0, 4.4, 11.0, 6.4
    for sx in (-1, 1):
        x = sx * (span / 2 + pw / 2)
        b = K.box((x, 0, (hgt + 1) / 2 - .5), (pw, dep, hgt + 1), SAND2, 'pier'); K.bevel(b, .05); parts.append(b)
        b = K.box((x, 0, .4), (pw + .6, dep + .6, 1.6), SAND3, 'plinth'); K.bevel(b, .05); parts.append(b)
        b = K.box((x, 0, hgt * .55), (pw + .3, dep + .3, .4), SAND, 'impost'); parts.append(b)
        for sy in (-1, 1):
            for cx in (x - pw * .3, x + pw * .3):
                parts += column((cx, sy * (dep / 2 + .35), 1.2), .5, hgt + 1.2, SAND, name='ac', flutes=10)
    # the vault: a half barrel, voussoirs in two tints
    seg = 14; rr = span / 2; zc = hgt * .55
    for k in range(seg):
        a0, a1 = math.pi * k / seg, math.pi * (k + 1) / seg
        V = []
        for a in (a0, a1):
            for r in (rr, rr + 1.3):
                for y in (-dep / 2, dep / 2): V.append((math.cos(a) * r, y, zc + math.sin(a) * r))
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        parts.append(K.from_pydata(V, F, SAND if k % 2 else SAND2, 'vous'))
    parts.append(K.box((0, 0, zc + rr + .7), (1.2, dep + .3, 1.6), SAND, 'key'))
    # the spandrels (the wall over the vault), the entablature, the attic and its panel
    ztop = zc + rr + 1.6
    # (the spandrels: the wall between the vault's back and the entablature, in vertical strips over the curve)
    ro = rr + 1.3
    for sx in (-1, 1):
        for k in range(8):
            a0, a1 = math.pi / 2 * k / 8, math.pi / 2 * (k + 1) / 8
            x0, z0, x1, z1 = sx * math.cos(a0) * ro, zc + math.sin(a0) * ro, sx * math.cos(a1) * ro, zc + math.sin(a1) * ro
            V = [(x0, y, z) for y in (-dep / 2, dep / 2) for z in (z0 - .05, ztop)] + [(x1, y, z) for y in (-dep / 2, dep / 2) for z in (z1 - .05, ztop)]
            F = [(0, 1, 5, 4), (2, 6, 7, 3), (0, 2, 3, 1), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5)]
            parts.append(K.from_pydata(V, F, SAND2, 'spandrel'))
    parts += entab(0, 0, ztop, dep + .6, span + pw * 2 + .6, SAND)
    zat = ztop + 2.6
    a = K.box((-1.4, 0, zat + 1.8), (span + pw * 2 - 3.0, dep, 3.6), SAND2, 'attic'); K.bevel(a, .05); parts.append(a)
    a2 = K.box((span / 2 + pw - 1.6, 0, zat + .9), (2.6, dep, 1.8), SAND3, 'attic-broken'); parts.append(a2)
    parts.append(K.box((-1.4, dep / 2 + .06, zat + 1.8), (8.0, .12, 2.2), SAND, 'panel'))
    for k in range(6): parts.append(K.box((-4.4 + k * 1.2, dep / 2 + .13, zat + 1.8 + (.4 if k % 2 else -.4)), (.8, .04, .25), SAND3, 'letters'))
    for k in range(5):   # (its fallen blocks)
        b = K.box((0, 0, 0), (1.2 + random.random(), .9 + random.random(), .8), SAND2, 'block')
        b.rotation_euler = (random.random() * .4, random.random() * .4, random.random() * 3); b.location = (span / 2 + pw + 1.5 + random.random() * 3, (random.random() - .5) * 8, .3); bake(b); parts.append(b)
    for o in parts:
        weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in o['tint']), .08, 13., .05, sandline=0); K.trim(o, 'sandstone'); K.dirt(o, .35)
    return parts


def statue():
    """A colossus's ruin: the plinth with its mouldings, two great legs standing to the knee, the torso fallen beside
    it, the head lying in the sand (its face up)."""
    parts = []
    b = K.box((0, 0, .2), (4.6, 4.0, 1.4), SAND3, 'base'); K.bevel(b, .08); parts.append(b)
    b = K.box((0, 0, 1.6), (4.0, 3.4, 1.4), SAND2, 'die'); K.bevel(b, .06); parts.append(b)
    b = K.box((0, 0, 2.45), (4.4, 3.8, .3), SAND, 'cornice'); K.bevel(b, .04); parts.append(b)
    for sx in (-1, 1):
        parts.append(K.box((sx * .85, .5, 2.9), (1.0, 2.0, .5), SAND, 'foot'))
        leg = K.lathe((sx * .85, 0, 2.6), [(.62, 0), (.58, .8), (.66, 1.8), (.6, 2.6), (.7, 3.2), (.74, 3.55), (.5, 3.7), (0, 3.75)], SAND, seg=12, name='leg')
        smooth(leg); K.displace(leg, .05, .5, seed=3 + sx); parts.append(leg)
    # the torso: a barrel of chest and belly on its back, the stumps of the arms; the head beside it
    t = K.sphere((0, 0, 0), 1, SAND2, sub=3, scale=(1.5, 2.6, 1.1), name='torso'); smooth(t)
    t.rotation_euler = (0, .25, .5); t.location = (5.2, -1.5, .8); bake(t); K.displace(t, .12, .8, seed=5); parts.append(t)
    h = K.sphere((0, 0, 0), 1, SAND, sub=3, scale=(.9, .8, 1.05), name='headx'); smooth(h)
    h.rotation_euler = (1.4, 0, -.6); h.location = (2.0, -4.6, .55); bake(h); parts.append(h)
    for o in parts:
        weather(o, '#%02x%02x%02x' % tuple(int(c * 255) for c in o['tint']), .1, 14., .06, sandline=0); K.trim(o, 'sandstone'); K.dirt(o, .4)
    return parts

# (each asset's three levels as ratios of its built triangles: the big ones held to the desert's budget — the head ~3k,
#  the temple ~10k, the great tomb ~6k near; ~a third of that at the middle distance, a tenth far)
LODS = {'lv_dtheatre': (.6, .25, .1), 'lv_dhead': (.28, .1, .04), 'lv_dtemple': (.5, .17, .06), 'lv_dtomb_khazneh': (.5, .17, .07)}

if __name__ == '__main__':
    assets = {}
    for name, fn in (('lv_dhead', head), ('lv_dtemple', temple), ('lv_dtomb_khazneh', tomb_khazneh), ('lv_dtomb_step', tomb_step), ('lv_dtomb_plain', tomb_plain),
                     ('lv_dwreck', wreck), ('lv_dtheatre', theatre), ('lv_darch', arch), ('lv_dstatue', statue), ('lv_dcolumn', dcolumn), ('lv_dcolumn_broken', dcolumn_broken), ('lv_ddrum', ddrum), ('lv_dcapital', dcapital), ('lv_dtent', tent), ('lv_dgoods', goods)):
        K.reset(7)
        assets[name] = fn()
        for o in assets[name]: outward(o)
        K.export('models/longvalley/desert-tmp-' + name + '.json', {name: assets[name]}, lods=LODS.get(name, (1.0, .35, .1)), note='')
    # (the camels: two coats each, standing and couched)
    K.reset(7); assets['lv_dcamel'] = [outward(o) for o in camel(False, '#b88f5e')]; K.export('models/longvalley/desert-tmp-lv_dcamel.json', {'lv_dcamel': assets['lv_dcamel']})
    K.reset(7); assets['lv_dcamel_kneel'] = [outward(o) for o in camel(True, '#a87e50')]; K.export('models/longvalley/desert-tmp-lv_dcamel_kneel.json', {'lv_dcamel_kneel': assets['lv_dcamel_kneel']})
    # three kit files (each under the asset lint's 2 MB): the parts written separately (each its own clean scene) and joined
    import json, glob
    FILES = {'desert-monuments.json': ('lv_dhead', 'lv_dtemple'), 'desert-tombs.json': ('lv_dtomb_khazneh', 'lv_dtomb_step', 'lv_dtomb_plain'),
             'desert-city.json': ('lv_dtheatre', 'lv_darch', 'lv_dstatue'),
             'desert-life.json': ('lv_dcamel', 'lv_dcamel_kneel', 'lv_dtent', 'lv_dgoods', 'lv_dwreck', 'lv_dcolumn', 'lv_dcolumn_broken', 'lv_ddrum', 'lv_dcapital')}
    parts = {}
    for f in sorted(glob.glob(os.path.join(K.ROOT, 'models/longvalley/desert-tmp-*.json'))):
        parts[os.path.basename(f)[len('desert-tmp-'):-5]] = json.load(open(f)); os.remove(f)
    old = os.path.join(K.ROOT, 'models/longvalley/desert.json')
    if os.path.exists(old): os.remove(old)
    for fn, names in FILES.items():
        out = None
        for nm in names:
            d = parts[nm]
            if out is None: out = d; out['note'] = 'Long Valley — the north shore desert: ' + ', '.join(names) + ' (tools/blender/longvalley/desert.py)'
            else: out['assets'].update(d['assets'])
        path = os.path.join(K.ROOT, 'models/longvalley', fn)
        json.dump(out, open(path, 'w'), separators=(',', ':'))
        print(f'  {fn}: ' + ', '.join(f'{k} {v["triangles"]}' for k, v in out['assets'].items()) + f' · {os.path.getsize(path) / 1e6:.2f} MB')
