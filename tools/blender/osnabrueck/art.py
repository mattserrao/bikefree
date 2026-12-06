"""Osnabrück · art (v2 work package D, docs/osnabrueck/AGENTS.md): the public artworks and monuments beside the route,
small, in one kit — models/osnabrueck/art.json ("bikefree-scenery-1", three LODs each, built at three levels of detail,
not decimated), placed by js/world/toolbox/landmarks/osnabrueck/art.js. Sources: docs/osnabrueck/REFERENCES.md, "Artworks on
the route" (each from a photo; sizes from the published figures where there are any, else read off the photo against
people and paving, and said so there).

  os_art_luegner      Nicolas Dings, "Die Lügner" (2005): two kneeling bronze men in long coats, nose to long nose, on a
                      round terrazzo stele (Rißmüllerplatz)
  os_art_torso        Lothar Fischer, "Großer sitzender weiblicher Torso" (1978–86): larger than life, cast iron gone
                      rust-brown, the seated torso on a concrete plinth, its legs one slab down to the paving
  os_art_gefesselte   Gerhard Marcks, "Der Gefesselte" (1963/64): a thin bound man in a loincloth, basalt, on a two-block
                      pedestal with the inscription
  os_art_krieger      Hermann Hosaeus, Kriegerdenkmal am Bucksturm (1922, IR 78): a soldier in greatcoat and helmet, rifle
                      at his side, in a gabled niche of greenish Anröchter stone against the tower
  os_art_pudel        the Löwenpudel (Lukas Memken's 1925 replica): a seated lion, poodle-maned, Ibbenbüren sandstone, on an
                      over-man-high stele
  os_art_toleranz     Joachim Bandau, "Gleiches Gewicht – Gleichgewicht (Toleranz)" (1998): a steel half disc and a copper
                      slab, 11 t each, leaning on each other
  os_art_rad          the Osnabrücker Rad: the iron wheel that crowned the Dom's south-west tower (fell 1944), on its mast
  os_art_windthorst   Johann Janikowski, Ludwig Windthorst (2008): life-size bronze in a frock coat with a scroll, on a
                      sandstone pedestal and step
  os_art_november     Waldemar Otto, "Mann im November" (1974): a bronze man a little under life size, hands in pockets
  os_art_spiral       Raimund Beckmann, Spiralbrunnen (1986): a spiral sunk in the paving and three bronze spouts on
                      three legs round it
  os_art_steckenpferd Hans Gerd Ruwe, Steckenpferdreiter (1978/79): a bronze child on a hobby horse on a slender stem in a
                      round basin
  os_art_solara       Claire Ochsner, "Solara" (1998): "almost 5 metres high", painted polyester, a broad blue trunk
                      narrowing upwards, a dish, a horn arm with a red ball, a yellow calyx, its solar panel on top
  os_art_lyra         Rudolf Wulfertange, Lyra-Denkmal (1905): a mossy boulder with the bronze portrait relief of Justus
                      Wilhelm Lyra, smaller stones round its foot
  os_art_drums        Dennis Oppenheim, "Battle Drums" (2009): water-jet-cut Corten drums, 2.7 m high and 2.7 m across,
                      the installation 7 m across (two drums: the photo); the figures cut into their rims
  os_art_homo         Stephan Balkenhol, "Homo mobilis" (2025): a painted man, white shirt, black trousers, standing on a
                      rail trolley with red wheels

The front of every piece (what faces the road) is −Y here (+Z in the game); the foot is at the origin; bases run 0.3 m
under it for sloping ground.

    $BLENDER_PY tools/blender/osnabrueck/art.py      (a Python 3.11 with the bpy 5.0 module)
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

BRONZE = '#4f6a5f'        # weathered bronze with verdigris
BRONZE_DARK = '#46473d'   # darker, browner bronze (Otto, Janikowski)
BASALT = '#454442'
ANROCHT = '#7f8a7f'       # Anröchter Stein: green-grey dolomitic limestone
SANDSTONE = '#b3a07c'
SANDSTONE_OLD = '#6e6a55' # the Löwenpudel's weathered, mossy Ibbenbüren sandstone
TERRAZZO = '#bdb2a4'
CONCRETE = '#a6a398'
RUST = '#6a4330'          # Corten / cast iron gone rust brown
COPPER = '#5e3f2f'        # weathered copper, dark brown
IRON = '#3b3f43'
GRANITE = '#7d816d'       # mossy boulder
PAVING = '#8f8c86'

SEG = (12, 8, 5)


def ell(base, rx, ry, h, tint, lv, top=1.0, name='ell'):
    """An elliptic cylinder (ry across front-back), tapering to `top` × its radii."""
    o = K.cylinder(base, 1, h, tint, seg=SEG[lv], r_top=top, name=name)
    for v in o.data.vertices:
        v.co.x = base[0] + (v.co.x - base[0]) * rx
        v.co.y = base[1] + (v.co.y - base[1]) * ry
    return o


def limb(a, b, r, tint, lv, r2=None, name='limb'):
    """A round limb from a to b (a tapered cylinder along the segment)."""
    from mathutils import Vector
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    o = K.cylinder((0, 0, 0), r, L, tint, seg=max(4, SEG[lv] - 3), r_top=r2 if r2 is not None else r * .85, name=name)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    for v in o.data.vertices: v.co = q @ v.co + a
    return o


def head(c, r, tint, lv):
    return K.sphere(c, r, tint, sub=(2, 1, 1)[lv], scale=(.9, .95, 1.1), name='head')


def person(x, y, z, h, cols, lv, arms='side', coat=0.0, hat=None, out=None):
    """A standing figure reduced to form, facing −Y: legs, (coat), torso, arms, head. cols: dict of skin/top/legs/coat;
    arms: side | pockets | bound | scroll | hold; coat: hem height (0 = no coat). Returns its objects."""
    k = h / 1.75; o = [] if out is None else out
    c = lambda key: cols.get(key, cols.get('all'))
    for s in (-1, 1):
        o.append(ell((x + s * .1 * k, y, z), .075 * k, .085 * k, .88 * k, c('legs'), lv, top=1.25, name='leg'))
        o.append(K.box((x + s * .1 * k, y - .05 * k, z + .03 * k), (.11 * k, .26 * k, .08 * k), c('shoes'), 'shoe'))
    if coat:
        o.append(ell((x, y, z + coat * k), .27 * k, .2 * k, (1.42 - coat) * k, c('coat'), lv, top=.78, name='coat'))
    o.append(ell((x, y, z + .82 * k), .19 * k, .13 * k, .62 * k, c('top'), lv, top=1.18, name='torso'))
    o.append(ell((x, y, z + 1.44 * k), .05 * k, .05 * k, .1 * k, c('skin'), lv, name='neck'))
    o.append(head((x, y, z + 1.63 * k), .115 * k, c('skin'), lv))
    if hat: o.append(ell((x, y, z + 1.71 * k), .14 * k, .14 * k, .09 * k, c('hat'), lv, top=.9, name='hat'))
    if cols.get('hair'): o.append(K.sphere((x, y + .02 * k, z + 1.68 * k), .112 * k, cols['hair'], sub=1, scale=(.95, .95, .7), name='hair'))
    for s in (-1, 1):
        sh = (x + s * .22 * k, y, z + 1.38 * k)
        if arms == 'side': hand = (x + s * .27 * k, y - .02 * k, z + .78 * k); el = None
        elif arms == 'pockets': hand = (x + s * .17 * k, y - .07 * k, z + .82 * k); el = (x + s * .27 * k, y + .02 * k, z + 1.06 * k)
        elif arms == 'bound': hand = (x + s * .06 * k, y + .17 * k, z + .9 * k); el = (x + s * .2 * k, y + .14 * k, z + 1.1 * k)
        elif arms == 'scroll' and s < 0: hand = (x - .16 * k, y - .3 * k, z + 1.08 * k); el = (x - .28 * k, y - .06 * k, z + 1.1 * k)
        elif arms == 'hold': hand = (x + s * .12 * k, y - .3 * k, z + 1.0 * k); el = (x + s * .25 * k, y - .08 * k, z + 1.06 * k)
        else: hand = (x + s * .26 * k, y - .02 * k, z + .8 * k); el = None
        if el: o += [limb(sh, el, .055 * k, c('arms') or c('top'), lv), limb(el, hand, .047 * k, c('arms') or c('top'), lv)]
        else: o.append(limb(sh, hand, .055 * k, c('arms') or c('top'), lv))
        if arms not in ('pockets',): o.append(K.sphere(hand, .045 * k, c('skin'), sub=1, name='hand'))
    return o


def prism(poly, y0, y1, tint, xf=lambda p: p, name='prism'):
    """A slab: a polygon in the X–Z plane [(x, z)…] (counter-clockwise seen from −Y), from y0 to y1, mapped by xf."""
    n = len(poly)
    V = [xf((x, y0, z)) for x, z in poly] + [xf((x, y1, z)) for x, z in poly]
    F = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    o = K.from_pydata(V, [f[::-1] for f in F], tint, name)
    o.data.validate(); o.data.update()
    # (orientation-proof: recompute outward normals)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def rot_y(a, about=(0, 0, 0), move=(0, 0, 0)):
    """Rotation about the Y axis (in the X–Z plane, + lifts +X), then a move."""
    c, s = math.cos(a), math.sin(a)
    def f(p):
        x, y, z = p[0] - about[0], p[1], p[2] - about[2]
        return (about[0] + x * c - z * s + move[0], y + move[1], about[2] + x * s + z * c + move[2])
    return f


# ================================================================ the pieces (each: lv → [objects])
def luegner(lv):
    o = [K.cylinder((0, 0, -.3), .62, 2.2, TERRAZZO, seg=SEG[lv] + 4, name='stele'),
         K.cylinder((0, 0, 1.9), .68, .1, BRONZE, seg=SEG[lv] + 4, name='plate')]
    for s in (-1, 1):   # the two kneeling men face each other across the stele (along X), coats spread on the plate
        x = s * .32
        o.append(ell((x, 0, 2.0), .3, .36, .95, BRONZE, lv, top=.6, name='coat'))
        o.append(ell((x - s * .03, 0, 2.9), .18, .16, .18, BRONZE, lv, top=.7, name='shoulders'))
        o.append(head((x - s * .05, 0, 3.2), .14, BRONZE, lv))
        o.append(limb((x - s * .15, 0, 3.2), (x - s * .36, 0, 3.22), .04, BRONZE, lv, r2=.015, name='nose'))
        for q in o[-4:]:   # both lean in towards the other, hunched
            for v in q.data.vertices: v.co.x -= s * max(0, v.co.z - 2.0) * .12
    return o


def torso(lv):
    o = [K.box((0, .1, .3), (.7, .7, 1.2), CONCRETE, 'plinth')]   # 0.9 m over the paving
    o.append(ell((0, .15, .9), .3, .22, .75, RUST, lv, top=1.2, name='hips'))
    o.append(ell((0, .15, 1.65), .36, .2, .7, RUST, lv, top=.72, name='chest'))
    o.append(K.sphere((-.12, -.05, 2.05), .1, RUST, sub=1, name='breast')); o.append(K.sphere((.12, -.05, 2.05), .1, RUST, sub=1, name='breast'))
    o.append(ell((0, .15, 2.35), .2, .15, .12, RUST, lv, top=.6, name='neck'))
    # the legs: one slab from the plinth's front edge down to the paving in front
    o.append(K.beam((.18, -.3, 1.05), (.25, -.95, -.1), .28, .2, RUST, 'legs'))
    return o


def gefesselte(lv):
    o = [K.box((0, 0, .3), (.8, .75, 1.2), BASALT, 'pedestal'),
         K.box((0, 0, 1.35), (.62, .55, .9), BASALT, 'inscription'),
         K.box((0, -.28, 1.38), (.4, .02, .22), '#5b5a57', 'letters')]
    person(0, 0, 1.8, 2.05, {'all': BASALT, 'skin': BASALT, 'shoes': BASALT}, lv, arms='bound', out=o)
    o.append(ell((0, 0, 1.8 + .78 * 1.17), .2 * 1.17, .14 * 1.17, .16, '#3d3c3a', lv, top=1.05, name='loincloth'))
    for zz in (1.15, 1.3):   # the rope round the chest
        o.append(ell((0, 0, 1.8 + zz * 1.17), .215 * 1.17, .15 * 1.17, .05, '#3a3937', lv, name='rope'))
    return o


def krieger(lv):
    """Faces −Y; its back (+Y) against the Bucksturm's wall."""
    o = [K.box((0, .1, .2), (2.0, .75, 1.0), ANROCHT, 'plinth'),
         K.box((0, .3, 2.3), (1.9, .3, 3.2), ANROCHT, 'back'),
         K.box((0, -.05, .8), (1.5, .55, .2), ANROCHT, 'console')]
    for s in (-1, 1): o.append(K.box((s * .84, -.02, 2.3), (.22, .42, 3.2), ANROCHT, 'jamb'))
    o.append(prism([(-1.05, 3.9), (1.05, 3.9), (0, 4.75)], -.18, .45, ANROCHT, name='gable'))
    o.append(K.box((0, -.05, 3.92), (2.1, .5, .14), ANROCHT, 'lintel'))
    o += person(0, -.05, .9, 2.4, {'all': '#76827a', 'coat': '#76827a'}, lv, arms='side', coat=.25, hat=True)
    o.append(K.box((-.72, -.15, 2.0), (.06, .06, 1.9), '#6c776f', 'rifle'))
    return o


def pudel(lv):
    o = [K.box((0, 0, .1), (1.05, .9, .8), SANDSTONE_OLD, 'foot'),
         K.box((0, 0, 1.15), (.85, .72, 1.3), SANDSTONE_OLD, 'stele'),
         K.box((0, 0, 1.9), (1.05, .9, .2), SANDSTONE_OLD, 'cornice')]
    z, k = 2.0, 1.45
    o.append(K.sphere((0, .12 * k, z + .35 * k), .36 * k, SANDSTONE_OLD, sub=(2, 1, 1)[lv], scale=(1, 1.2, .85), name='haunch'))
    o.append(ell((0, -.05 * k, z + .3 * k), .3 * k, .26 * k, .75 * k, SANDSTONE_OLD, lv, top=1.15, name='chest'))
    o.append(K.sphere((0, -.12 * k, z + 1.05 * k), .33 * k, '#686450', sub=(2, 1, 1)[lv], scale=(1, .9, 1.05), name='mane'))
    o.append(K.sphere((0, -.33 * k, z + 1.08 * k), .17 * k, SANDSTONE_OLD, sub=1, scale=(1, 1.1, .9), name='muzzle'))
    for s in (-1, 1): o.append(ell((s * .14 * k, -.28 * k, z), .07 * k, .07 * k, .62 * k, SANDSTONE_OLD, lv, name='foreleg'))
    return o


def toleranz(lv):
    n = (16, 10, 6)[lv]
    R = 2.2
    arc = [(R * math.cos(math.pi + math.pi * i / n), R + R * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)]
    # the steel half disc rocks on its curve (the chord ~12° off level, left high), 0.3 m thick
    disc = prism(arc[::-1], -.15, .15, RUST, xf=rot_y(-.2, about=(0, 0, R), move=(0, 0, -.12)), name='disc')
    # the copper slab, 4.6 × 1.3 × 0.3, through the disc's top, low end to the right; the stepped notch at its high end
    slab = prism([(-2.3, 0), (2.3, 0), (2.3, 1.3), (-1.6, 1.3), (-1.6, .95), (-2.3, .95)], .18, .48, COPPER,
                 xf=rot_y(-.33, move=(.7, 0, 1.35)), name='slab')
    return [disc, slab]


def rad(lv):
    o = [K.box((0, 0, 1.6), (.14, .14, 3.8), IRON, 'mast'), K.box((0, 0, -.1), (.36, .36, .5), IRON, 'shoe')]
    n = (16, 12, 8)[lv]; R = 1.05; cz = 1.55
    pts = [(R * math.cos(2 * math.pi * i / n), cz + R * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n): o.append(K.beam((pts[i][0], 0, pts[i][1]), (pts[(i + 1) % n][0], 0, pts[(i + 1) % n][1]), .1, .12, IRON, 'rim'))
    for i in range(6):
        a = math.pi / 6 + i * math.pi / 3
        o.append(K.beam((0, 0, cz), (R * math.cos(a), 0, cz + R * math.sin(a)), .07, .06, IRON, 'spoke'))
    o.append(K.cylinder((0, .1, cz), .14, .2, IRON, seg=SEG[lv], name='hub'))
    for s in (-1, 1): o.append(K.box((s * .17, 0, 3.35), (.07, .07, .7), IRON, 'fork'))
    o.append(K.box((0, 0, 3.0), (.42, .08, .08), IRON, 'crossbar'))
    if lv < 2:   # the scroll beside the fork
        for i in range(5):
            a0, a1 = i * 1.1, (i + 1) * 1.1
            r0, r1 = .22 - i * .03, .22 - (i + 1) * .03
            o.append(K.beam((.45 + r0 * math.cos(a0), 0, 2.85 + r0 * math.sin(a0)), (.45 + r1 * math.cos(a1), 0, 2.85 + r1 * math.sin(a1)), .04, .04, IRON, 'scroll'))
    return o


def windthorst(lv):
    o = [K.box((0, .2, -.1), (2.4, 1.8, .7), SANDSTONE, 'step'),
         K.box((0, .2, .7), (.85, .75, 1.0), SANDSTONE, 'pedestal'),
         K.box((0, .2, 1.24), (.95, .85, .08), SANDSTONE, 'cap'),
         K.box((0, -.18, .8), (.5, .02, .22), BRONZE_DARK, 'plaque')]
    person(0, .2, 1.28, 1.62, {'all': BRONZE, 'legs': '#45574e'}, lv, arms='scroll', coat=.62, out=o)
    o.append(limb((-.17, -.15, 2.25), (-.1, -.08, 2.6), .045, BRONZE, lv, name='scroll'))
    return o


def november(lv):
    o = [K.box((0, 0, -.18), (1.0, .8, .5), CONCRETE, 'slab'), K.box((0, 0, .1), (.55, .45, .06), BRONZE_DARK, 'base')]
    person(0, 0, .13, 1.66, {'all': '#5a4b3b'}, lv, arms='pockets', coat=.55, out=o)
    return o


def spiral(lv):
    o = [K.cylinder((0, 0, -.3), 1.55, .32, PAVING, seg=SEG[lv] + 8, name='bed')]
    turns = (40, 24, 12)[lv]
    pts = []
    for i in range(turns + 1):
        a = i / turns * 2.6 * math.pi; r = 1.35 - .5 * i / turns * 2.6
        pts.append((max(.12, r) * math.cos(a), max(.12, r) * math.sin(a)))
    for a, b in zip(pts, pts[1:]): o.append(K.beam((a[0], a[1], .03), (b[0], b[1], .03), .12, .07, '#5e6a63', 'spiral'))
    for i in range(3):   # the three spouts on their three legs, 2.6 m out
        a = -math.pi / 2 + i * 2 * math.pi / 3 + .4
        x, y = 2.6 * math.cos(a), 2.6 * math.sin(a)
        for j in range(3):
            b = j * 2 * math.pi / 3
            o.append(K.beam((x + .32 * math.cos(b), y + .32 * math.sin(b), -.1), (x + .1 * math.cos(b), y + .1 * math.sin(b), .5), .09, .09, BRONZE, 'leg'))
        o.append(K.cylinder((x, y, .4), .17, .45, BRONZE, seg=SEG[lv], r_top=.13, name='body'))
        o.append(K.cylinder((x, y, .85), .1, .12, BRONZE, seg=SEG[lv], name='neck'))
        o.append(K.sphere((x, y, 1.02), .14, '#3f4743', sub=1, scale=(1, 1, .7), name='knob'))
    return o


def steckenpferd(lv):
    o = [K.lathe((0, 0, -.3), [(1.6, 0), (1.6, .75), (1.45, .75), (1.45, .4), (0, .4)], '#9d9a90', seg=SEG[lv] + 8, name='basin'),
         K.cylinder((0, 0, .4), 1.45, .3, '#5d6f73', seg=SEG[lv] + 8, name='water'),
         K.lathe((0, 0, .4), [(.22, 0), (.08, .1), (.06, .85), (.3, 1.0), (.32, 1.06), (0, 1.06)], BRONZE, seg=SEG[lv], name='stem')]
    person(.05, 0, 1.46, 1.25, {'all': '#6f7d78', 'coat': '#6f7d78'}, lv, arms='hold', coat=.35, hat=True, out=o)
    # the hobby horse: its head forward-left on the stick that trails back to the ground behind
    o.append(K.beam((-.35, -.35, 2.15), (.35, .35, 1.47), .04, .04, '#5d6a65', 'stick'))
    o.append(K.box((-.42, -.42, 2.25), (.14, .3, .32), '#6f7d78', 'horsehead'))
    o.append(K.box((-.47, -.55, 2.13), (.1, .22, .14), '#6f7d78', 'muzzle'))
    return o


def solara(lv):
    S = SEG[lv] + 2
    o = [K.lathe((0, 0, -.2), [(.75, 0), (.72, .4), (.55, 1.0), (.32, 1.7), (.18, 2.3), (0, 2.3)], '#2f5aa8', seg=S, name='trunk')]
    o.append(K.sphere((-.65, -.45, .25), .38, '#d23a2a', sub=1, scale=(1.3, .8, .7), name='redfoot'))
    o.append(K.sphere((.75, -.2, .25), .26, '#f0c419', sub=1, name='yellowball'))
    o.append(K.sphere((.2, .7, .2), .3, '#e6e8ee', sub=1, scale=(1.4, .8, .6), name='swirl'))
    o.append(K.lathe((0, 0, 2.2), [(.1, 0), (1.15, .18), (1.05, .32), (0, .26)], '#d9e3f2', seg=S, name='dish'))
    o.append(K.lathe((0, 0, 2.2), [(.0, -.06), (1.0, .12), (.1, .02)], '#3b69c2', seg=S, name='dishunder'))
    o.append(K.cylinder((0, 0, 2.45), .12, 1.4, '#e5a21c', seg=S, r_top=.08, name='stem'))
    o.append(K.sphere((0, 0, 2.85), .16, '#1f8f7a', sub=1, name='knot'))
    # the horn arm: a yellow sweep out to the left, the red ball at its end
    o.append(limb((0, 0, 2.95), (-1.0, 0, 2.75), .16, '#f1c21b', lv, r2=.09, name='horn'))
    o.append(limb((-1.0, 0, 2.75), (-1.75, 0, 2.6), .09, '#e57b1c', lv, r2=.06, name='horn2'))
    o.append(K.sphere((-1.9, 0, 2.55), .24, '#d8281f', sub=(2, 1, 1)[lv], name='redball'))
    o.append(K.lathe((0, 0, 3.8), [(.06, 0), (.35, .35), (.45, .55), (.38, .6), (.08, .2)], '#f2c623', seg=S, name='calyx'))
    o.append(K.cylinder((0, 0, 4.2), .05, .45, '#9aa0a6', seg=6, name='mast'))
    o.append(prism([(-.55, 0), (.55, 0), (.55, .04), (-.55, .04)], -.32, .32, '#24324a', xf=lambda p: (p[0], p[1] * .94, p[2] + 4.62 + p[1] * .35), name='panel'))
    return o


def lyra(lv):
    o = []
    b = K.sphere((0, .1, 1.0), 1.0, GRANITE, sub=(3, 2, 1)[lv], scale=(1.05, .7, 1.25), name='boulder')
    for v in b.data.vertices:   # the erratic's form: a broad foot, a rounded wedge top leaning back
        if v.co.z < .2: v.co.z = -.3
        v.co.x *= 1 + .12 * math.sin(v.co.z * 2.3)
        if v.co.z > 1.6: v.co.y += (v.co.z - 1.6) * .25
    o.append(b)
    o.append(K.box((0, -.62, 1.2), (.62, .1, .78), '#3e5b53', 'relief'))
    o.append(K.cylinder((0, -.69, 1.33), .24, .04, '#4f6f66', seg=SEG[lv], name='medallion'))
    for v in o[-1].data.vertices: v.co.y, v.co.z = -.67 + (v.co.z - 1.33), 1.33 + (v.co.y + .69)
    for x, y, r in ((-1.0, -.5, .38), (.9, -.55, .42), (.2, -.85, .3), (-1.15, .5, .35)):
        o.append(K.sphere((x, y, .05), r, '#8a8a7c', sub=1, scale=(1.2, 1, .75), name='stone'))
    return o


def drums(lv):
    o = []
    S = (20, 14, 8)[lv]
    for x, s in ((-2.15, 1.0), (2.15, 1.0)):   # two drums in the 7 m installation
        o.append(K.lathe((x, 0, -.2), [(1.1, 0), (1.1, .2), (1.35, 2.9), (1.3, 2.9), (1.06, .35), (0, .35)], RUST, seg=S, name='drum'))
        if lv < 2:   # the figures cut through the rim: dark openings round the top band
            for i in range(10):
                a = 2 * math.pi * i / 10 + .2
                r = 1.33
                o.append(K.box((x + r * math.cos(a), r * math.sin(a), 2.4 + (i % 3) * .05), (.04, .04, .04), '#1c1410', 'cut'))
                c = o[-1]; zc = 2.4 + (i % 3) * .05
                for v in c.data.vertices:   # a tall slit tangent to the drum
                    dx, dy, dz = v.co.x - (x + r * math.cos(a)), v.co.y - r * math.sin(a), v.co.z - zc
                    t = (dx * -math.sin(a) + dy * math.cos(a)) / .04 * .12
                    v.co.x = x + (r + .015) * math.cos(a) - math.sin(a) * t
                    v.co.y = (r + .015) * math.sin(a) + math.cos(a) * t
                    v.co.z = zc + dz / .04 * .5
    return o


def homo(lv):
    o = []
    for s in (-1, 1): o.append(K.box((0, s * .55, -.03), (3.2, .07, .1), '#5f6266', 'rail'))
    for x in (-.8, -.2, .4, 1.0): o.append(K.box((x, 0, -.1), (.22, 1.5, .12), '#6b6a64', 'sleeper'))
    o.append(K.box((0, 0, .62), (1.7, 1.05, .14), '#2d2f31', 'platform'))
    for x in (-.6, .6):
        for s in (-1, 1):
            w = K.cylinder((x, s * .6, .4), .4, .1, '#c1272d', seg=SEG[lv] + 4, name='wheel')
            for v in w.data.vertices:   # stand the disc up (axle along Y)
                dz = v.co.z - .45; v.co.z = .42 + (v.co.y - s * .6); v.co.y = s * .6 + dz
            o.append(w)
            hub = K.cylinder((x, s * .66, .42), .1, .04, '#e8e6e0', seg=SEG[lv], name='hub')
            for v in hub.data.vertices: dz = v.co.z - .44; v.co.z = .42 + (v.co.y - s * .66); v.co.y = s * .66 + dz
            o.append(hub)
        o.append(K.beam((x, -.6, .42), (x, .6, .42), .08, .08, '#3a3c3e', 'axle'))
    person(0, 0, .69, 2.0, {'skin': '#d9b394', 'top': '#f1f0ea', 'arms': '#f1f0ea', 'legs': '#1d1d1f', 'shoes': '#141414', 'hair': '#3a2a1e'}, lv, arms='side', out=o)
    return o


PIECES = {
    'os_art_luegner': luegner, 'os_art_torso': torso, 'os_art_gefesselte': gefesselte, 'os_art_krieger': krieger,
    'os_art_pudel': pudel, 'os_art_toleranz': toleranz, 'os_art_rad': rad, 'os_art_windthorst': windthorst,
    'os_art_november': november, 'os_art_spiral': spiral, 'os_art_steckenpferd': steckenpferd, 'os_art_solara': solara,
    'os_art_lyra': lyra, 'os_art_drums': drums, 'os_art_homo': homo,
}


def main():
    K.reset()
    assets = {name: tuple(fn(lv) for lv in range(3)) for name, fn in PIECES.items()}
    K.export_lods('models/osnabrueck/art.json', assets, scale=100,
                  note='Osnabrück · art (v2 work package D): tools/blender/osnabrueck/art.py')


if __name__ == '__main__':
    main()
