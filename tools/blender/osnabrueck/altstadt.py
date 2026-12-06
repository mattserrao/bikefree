"""Osnabrück · altstadt — the Altstadt's hero kit (models/osnabrueck/altstadt.json), work package A (docs/osnabrueck/AGENTS.md):
Dom St. Peter, St. Marien, the Rathaus des Westfälischen Friedens, the Marktplatz's gabled south side, the Marktbrunnen and
the Theater am Domhof (1909). Built with kitlib (Z up, metres, real scale): each model's origin is its foot on the ground at
its anchor (ANCHORS below; the scene's "heroes" entries carry the same lat/lon), +Y north, +X east.

    $BLENDER_PY tools/blender/osnabrueck/altstadt.py        (the Blender Python module: see kitlib.py)
    python3 tools/blender/osnabrueck/altstadt_osm.py        (re-cut the OSM footprints, from the city build's tile cache)

Sources (footprints, heights, colours):
  - OpenStreetMap (© OpenStreetMap contributors, ODbL): the outlines and building:part heights — Dom St. Peter way 26844628
    with parts 684869120–143 (SW tower 50 m with a 10 m roof, NW tower 42 m, octagonal crossing tower 42 m, nave 24 m, choir
    25 m, copper roofs); St. Marien way 26844629 with parts 684825316–326 (four transverse bay roofs 27–28 m, the tower);
    Rathaus way 36333047 (sandstone, black hipped roof, 1512); the Marktplatz houses 841892846–858 (building:colour beige,
    yellow, coral, white, orange, tan, wheat; red roofs; levels and roof levels); Theater am Domhof way 35910052 with parts
    685012321–330; the Marktbrunnen node 3181328945. Cut into altstadt_osm.json by altstadt_osm.py.
  - de.wikipedia "Dom St. Peter (Osnabrück)": sandstone ashlar; SW tower late Gothic (1509–44), NW tower Romanesque; both
    given low pyramid roofs after 1945; rose window (1305–50); late-Gothic west portal (1531); Romanesque crossing tower;
    nave of three bays, aisles of six; rectangular choir (1270) with ambulatory (1434–44). mvp.de: "knapp 100 Meter lang".
  - de.wikipedia "St. Marien (Osnabrück)": 80 m west tower; three-aisled hall without transept, nave 25.5 × 24.5 m, 20.56 m
    high; four bays; basilican polygonal choir with ambulatory; four tracery-decorated gables on the market side with sandstone
    figures; buttresses dividing the south front into four zones; the Brautportal.
  - de.wikipedia "Rathaus Osnabrück": the 18 m hipped roof (about the height of the walls below it); six turrets at the foot
    of the roof; the double Freitreppe (1846) to the door; Charlemagne over the door, eight emperors beside it.
  - de.wikipedia "Theater Osnabrück": Jugendstil, 1909 (Martin Dülfer, Friedrich Lehmann); sandstone cladding and render;
    a rounded front.
  - Wikimedia Commons photographs (looked at for the forms and colours): "Osnabrück Dom Westseite.jpg", "St. Marien
    Osnabrueck.jpg", "OSRathaus.JPG", "Marktplatz Os 2017.jpg", "Erich Maria Remarque-Friedenszentrum.jpg" (Markt 6),
    "Theater Osnabrueck.jpg", "OSMarktbrunnen.JPG" (an octagonal bronze well head with a six-spoked wheel lid).

LODs are authored, not decimated: lod0 everything (window reveals, tracery, statues, pinnacles), lod1 the masses, roofs and
flat windows, lod2 the masses and roofs.
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K

HERE = os.path.dirname(os.path.abspath(__file__))
OSM = json.load(open(os.path.join(HERE, 'altstadt_osm.json')))
CITY_LAT = 52.279   # the city's local frame origin latitude (routes/scenes/osnabrueck-city.json "origin": the cos factor)
SITE = (52.2776, 8.0430)   # the site frame these coordinates are written in (x east, y north, metres)
FR = K.geo_frame(SITE[0], SITE[1], CITY_LAT)
KM = 6378137 * math.pi / 180
KX = KM * math.cos(math.radians(CITY_LAT))
to_latlon = lambda x, y: (round(SITE[0] + y / KM, 7), round(SITE[1] + x / KX, 7))

ALL, NEAR, FINE = (0, 1, 2), (0, 1), (0,)


def _route():
    import re
    t = open(os.path.join(K.ROOT, 'routes', 'parks', 'osnabrueck.gpx')).read()
    pts = [FR(float(a), float(b)) for a, b in re.findall(r'lat="([\d.]+)"\s+lon="([\d.]+)"', t)]
    return [p for p in pts if -200 < p[0] < 250 and -200 < p[1] < 100]


ROUTE = _route()
PLINTH = -1.15   # walls run this far below the foot (the hero code sets each model on the lowest ground under it)
rnd = random.Random(1648)

# ---------------------------------------------------------------- colours (real: from the photographs above)
DOM_STONE = '#a69579'; DOM_STONE2 = '#9a8a70'; DOM_DARK = '#867860'; COPPER = '#6f9d86'; COPPER_OLD = '#68897b'
MAR_STONE = '#b3aa90'; MAR_STONE2 = '#a69d84'; MAR_TRIM = '#8f866f'; SPIRE = '#4b3f37'; GOLD = '#c9a54a'
RAT_STONE = '#b4a487'; RAT_TRIM = '#c6b698'; SLATE = '#3d4348'; SLATE2 = '#454b50'; FIGURE = '#9d917a'; DOOR = '#6f3a24'
GLASS = '#3b4753'; SHOP_GLASS = '#8a7556'; SHOP_GOODS = '#d6b470'; GLASS_T = '#4f606c'; FRAME_W = '#ece9e1'; TILE = '#8f5a48'; TILE2 = '#84503f'
TH_STONE = '#c8b993'; TH_STONE2 = '#bcae88'; RENDER = '#e7e3d8'; COPPER_B = '#5f9f8a'; BRICK = '#8b6a55'; DARK = '#2a2c2f'
BRONZE = '#56625a'; COBBLE = '#8e8a82'; BASALT = '#6d6a64'


def jit(col, a=.035):
    """A stone colour, a little varied (weathering, courses)."""
    r, g, b = K.rgb(col) if isinstance(col, str) else col
    k = 1 + rnd.uniform(-a, a)
    return (min(1, r * k), min(1, g * k), min(1, b * k))


# ---------------------------------------------------------------- an asset: three LOD meshes
SATURATION = .72   # the app's golden light and cartoon look warm and saturate vertex colours: the photographs' colours, muted


def muted(col):
    r, g, b = K.rgb(col) if isinstance(col, str) else col
    y = .2126 * r + .7152 * g + .0722 * b
    return (y + (r - y) * SATURATION, y + (g - y) * SATURATION, y + (b - y) * SATURATION)


# [pass 3] this builder mutes every colour (SATURATION): the glass tags (kitlib.glass_kind) must know the muted colours too
K.GLASS_SHOP.append(tuple(round(x * 255) for x in muted(SHOP_GLASS)))
K.GLASS_SKY.append(tuple(round(x * 255) for x in muted(GLASS)))


class A:
    def __init__(s, name):
        s.name = name; s.m = [K.Mesh(f'{name}-lod{i}') for i in range(3)]

    def face(s, pts, col, lv=ALL):
        col = muted(col)
        for i in lv: s.m[i].face(pts, col)

    def fan(s, pts, col, lv=ALL):
        tris = K.triangulate(pts); col = muted(col)
        for i in lv:
            for t in tris: s.m[i].face(t, col)

    def shift(s, dx, dy):
        for M in s.m: M.v = [(x - dx, y - dy, z) for x, y, z in M.v]

    def objs(s):
        return [[M.obj()] if M.f else [] for M in s.m]


def add(p, q, k=1.0): return (p[0] + q[0] * k, p[1] + q[1] * k, p[2] + q[2] * k)
def unit2(dx, dy): L = math.hypot(dx, dy) or 1; return (dx / L, dy / L)
def lerp2(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def centroid(r): return (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
def ccw(r):
    a = sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))
    return r if a > 0 else r[::-1]
def poly(c, r, n, phase=0.0, sy=None): return [(c[0] + r * math.cos(phase + 2 * math.pi * k / n), c[1] + (sy or r) * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


RELIEF = []   # [pass 2] wall frames the relief bake (relief_bake.py) lays its panels on: {id, asset, o, t, n, L}


class Frame:
    """A wall plane: origin o (x, y on the ground line), along t (unit, 2D), outward n (unit, 2D). P(s, z, d) is the point
    s along the wall, z up, d out from it."""
    def __init__(s, a, b, outward_sign=1):
        if outward_sign < 0: a, b = b, a   # (the outward side is always the right of a→b: faces built on it face out)
        s.o = a; s.t = unit2(b[0] - a[0], b[1] - a[1]); s.n = (s.t[1], -s.t[0])
        s.L = math.hypot(b[0] - a[0], b[1] - a[1])

    def P(s, sx, z, d=0.0):
        return (s.o[0] + s.t[0] * sx + s.n[0] * d, s.o[1] + s.t[1] * sx + s.n[1] * d, z)


def edge_frames(ring):
    """Each edge of a counter-clockwise ring as an outward-facing wall Frame."""
    return [Frame(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]


SEAMS = {COPPER: ('v', 1.3), COPPER_OLD: ('v', 1.4), COPPER_B: ('v', 1.1), SPIRE: ('v', .9), SLATE: ('h', .7), SLATE2: ('h', .7), TILE: ('h', .6), TILE2: ('h', .6)}


def shade(col, k):
    r, g, b = K.rgb(col) if isinstance(col, str) else col
    return (r * k, g * k, b * k)


def rface(A_, pts, col, lv=ALL):
    """A roof face, with its copper's standing seams or its slates' and tiles' courses on lod0."""
    A_.face(pts, col, lv)
    if 0 not in lv or col not in SEAMS: return
    kind, gap = SEAMS[col]
    n = len(pts)
    lo = min(range(n), key=lambda i: pts[i][2] + pts[(i + 1) % n][2])   # the eave: the lowest edge
    q = pts[lo:] + pts[:lo]
    p0, p1 = q[0], q[1]
    rr, rl = (q[2], q[-1]) if n > 3 else (q[2], q[2])
    _, _, nv = K._plane_basis(pts)
    off = (nv.x * .035, nv.y * .035, nv.z * .035)
    L3 = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
    sc = shade(col, .82 if kind == 'h' else 1.12)
    if kind == 'v':
        m = int(math.dist(p0, p1) // gap)
        for k in range(1, m):
            t = k / m; w = .045 / max(.5, math.dist(p0, p1))
            a0, a1 = L3(p0, p1, t - w), L3(p0, p1, t + w)
            b0, b1 = L3(rl, rr, t - w), L3(rl, rr, t + w)
            A_.face([add(a0, off), add(a1, off), add(b1, off), add(b0, off)], sc, FINE)
    else:
        sl = math.dist(p0, rl)
        m = int(sl // gap)
        for k in range(1, m):
            f0, f1 = k / m, k / m + .05 / max(.5, sl)
            A_.face([add(L3(p0, rl, f0), off), add(L3(p1, rr, f0), off), add(L3(p1, rr, f1), off), add(L3(p0, rl, f1), off)], sc, FINE)


# ---------------------------------------------------------------- primitives
def walls(A_, ring, z0, z1, col, lv=ALL, bands=0, top=False):
    """The side walls of a (counter-clockwise) ring from z0 to z1; bands: stone courses of that height on lod0 (each a
    shade apart); top: a cap."""
    ring = ccw(ring)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        if bands and 0 in lv:
            bands = max(bands, 2.8)
            z = z0
            while z < z1 - 1e-6:
                zz = min(z1, z + bands)
                A_.face([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], zz), (a[0], a[1], zz)], jit(col), FINE)
                z = zz
            rest = tuple(l for l in lv if l)
            if rest: A_.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, rest)
        else:
            A_.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, lv)
    if top: A_.fan([(p[0], p[1], z1) for p in ring], col, lv)


def cap(A_, ring, z, col, lv=ALL):
    A_.fan([(p[0], p[1], z) for p in ccw(ring)], col, lv)


def box(A_, c, ang, lx, ly, z0, z1, col, lv=ALL, top=True):
    ca, sa = math.cos(ang), math.sin(ang)
    r = [(c[0] + ca * x - sa * y, c[1] + sa * x + ca * y) for x, y in ((-lx / 2, -ly / 2), (lx / 2, -ly / 2), (lx / 2, ly / 2), (-lx / 2, ly / 2))]
    walls(A_, r, z0, z1, col, lv, top=top)


def fbox(A_, F, s0, s1, z0, z1, d0, d1, col, lv=ALL, top=True, bottom=False):
    """A box on a wall frame: s0..s1 along, z0..z1 up, d0..d1 out."""
    r = [F.P(s0, 0, d0)[:2], F.P(s1, 0, d0)[:2], F.P(s1, 0, d1)[:2], F.P(s0, 0, d1)[:2]]
    walls(A_, r, z0, z1, col, lv, top=top)
    if bottom: A_.fan([(p[0], p[1], z0) for p in ccw(r)][::-1], col, lv)


def lathe(A_, c, prof, seg, col, lv=ALL, phase=0.0, z=0.0, cols=None):
    """A turned solid about the vertical at c: prof [(r, z)] bottom to top. cols: a colour per ring band."""
    rings = [[(c[0] + r * math.cos(phase + 2 * math.pi * k / seg), c[1] + r * math.sin(phase + 2 * math.pi * k / seg), z + h) for k in range(seg)] for r, h in prof]
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        cc = cols[j] if cols else col
        for k in range(seg):
            k2 = (k + 1) % seg
            if prof[j + 1][0] < 1e-4: A_.face([a[k], a[k2], b[k]], cc, lv)
            elif prof[j][0] < 1e-4: A_.face([a[k], b[k2], b[k]], cc, lv)
            else: A_.face([a[k], a[k2], b[k2], b[k]], cc, lv)
    if prof[-1][0] > 1e-4: A_.face(rings[-1], cols[-1] if cols else col, lv)


def pyramid(A_, ring, z0, apex, col, lv=ALL, ov=0.0, soffit=None, apex_xy=None):
    ring = ccw(ring)
    c = apex_xy or centroid(ring)
    if ov:
        ring = [(p[0] + (p[0] - c[0]) * ov / max(.1, math.dist(p, c)), p[1] + (p[1] - c[1]) * ov / max(.1, math.dist(p, c))) for p in ring]
        z0 -= ov * .35
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        rface(A_, [(a[0], a[1], z0), (b[0], b[1], z0), (c[0], c[1], apex)], col, lv)
    if soffit: A_.fan([(p[0], p[1], z0) for p in ring][::-1], soffit, lv)


def obb(ring):
    """The minimum-area oriented box of a ring: (centre, angle of its long side, length, width)."""
    best = None
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        ang = math.atan2(b[1] - a[1], b[0] - a[0]); ca, sa = math.cos(ang), math.sin(ang)
        us = [p[0] * ca + p[1] * sa for p in ring]; vs = [-p[0] * sa + p[1] * ca for p in ring]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            uc, vc = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (area, (uc * ca - vc * sa, uc * sa + vc * ca), ang, max(us) - min(us), max(vs) - min(vs))
    _, c, ang, L, W = best
    if W > L: ang += math.pi / 2; L, W = W, L
    return c, ang, L, W


def roof(A_, c, ang, L, W, ze, zr, col, wall=None, lv=ALL, kind='gable', hip=0.0, ov=.45, ov_end=.35, edge='#3a3a3a', ends=(True, True)):
    """A pitched roof over the box (c, ang: ridge direction, L along, W across): gable (wall-coloured gable ends when
    `wall`), hip (hip: how far the hips run in), half (a half-hip: the gable's top clipped by `hip` metres), with eaves
    `ov` out and a fascia under the eaves (lod0)."""
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    P = lambda a, b, z: (c[0] + u[0] * a + v[0] * b, c[1] + u[1] * a + v[1] * b, z)
    hw, hl = W / 2, L / 2
    slope = (zr - ze) / hw
    zeo = ze - slope * ov
    if kind == 'hip':
        r = hl - hip
        for sgn in (1, -1):   # the long slopes
            rface(A_, [P(-hl - ov_end, sgn * (hw + ov), zeo), P(hl + ov_end, sgn * (hw + ov), zeo), P(r, 0, zr), P(-r, 0, zr)][::(1 if sgn < 0 else -1)], col, lv)
        for e in (1, -1):     # the hips
            rface(A_, [P(e * (hl + ov_end), -hw - ov, zeo), P(e * (hl + ov_end), hw + ov, zeo), P(e * r, 0, zr)][::(1 if e > 0 else -1)], col, lv)
    else:
        e0 = hl + ov_end
        clip = hip if kind == 'half' else 0
        zc = zr - clip * slope if clip else zr   # (half-hip: the clipped gable's top)
        for sgn in (1, -1):
            rface(A_, [P(-e0, sgn * (hw + ov), zeo), P(e0, sgn * (hw + ov), zeo), P(e0 - clip, 0, zr) if clip else P(e0, 0, zr), P(-e0 + clip, 0, zr) if clip else P(-e0, 0, zr)][::(1 if sgn < 0 else -1)], col, lv)
        if clip:   # the little hips at the top of each gable
            for e in (1, -1):
                bw = clip   # (the clipped part's half-width at its foot)
                A_.face([P(e * e0, -bw, zc), P(e * e0, bw, zc), P(e * (e0 - clip), 0, zr)][::(1 if e > 0 else -1)], col, lv)
        if wall:
            for e, on in zip((1, -1), ends):
                if not on: continue
                tri = [P(e * hl, -hw, ze), P(e * hl, hw, ze), P(e * hl, 0, zr)] if not clip else [P(e * hl, -hw, ze), P(e * hl, hw, ze), P(e * hl, bw, zc), P(e * hl, -bw, zc)]
                A_.face(tri[::(1 if e > 0 else -1)], wall, lv)
    if 0 in lv and ov > .05:   # the eaves' fascia
        for sgn in (1, -1):
            a, b = P(-hl - ov_end, sgn * (hw + ov), zeo), P(hl + ov_end, sgn * (hw + ov), zeo)
            q = [a, b, add(b, (0, 0, -.22)), add(a, (0, 0, -.22))]
            A_.face(q if sgn < 0 else q[::-1], edge, FINE)


def lean_to(A_, outer, inner, z_out, z_in, col, lv=ALL, ov=.35):
    """Lean-to roofs between matching outer (eaves) and inner (wall head) rings: each outer edge to its inner edge."""
    for i in range(len(outer) - 1):
        a, b, c2, d = outer[i], outer[i + 1], inner[i + 1], inner[i]
        na = unit2(a[0] - d[0], a[1] - d[1]); nb = unit2(b[0] - c2[0], b[1] - c2[1])
        a2 = (a[0] + na[0] * ov, a[1] + na[1] * ov); b2 = (b[0] + nb[0] * ov, b[1] + nb[1] * ov)
        zo = z_out - (z_in - z_out) / max(1, math.dist(a, d)) * ov
        q = [(a2[0], a2[1], zo), (b2[0], b2[1], zo), (c2[0], c2[1], z_in), (d[0], d[1], z_in)]
        # (counter-clockwise from above: outer edge first, as the ring runs)
        rface(A_, q, col, lv)


def opening(kind, w, h, seg=6):
    """An opening's outline in its wall plane: (s, z) from the sill centre, counter-clockwise seen from outside."""
    if kind == 'rect': return [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    if kind == 'round':
        hs = max(0.01, h - w / 2)
        return [(-w / 2, 0), (w / 2, 0), (w / 2, hs)] + [(w / 2 * math.cos(math.pi * k / seg), hs + w / 2 * math.sin(math.pi * k / seg)) for k in range(1, seg)] + [(-w / 2, hs)]
    if kind == 'pointed':   # an equilateral arch
        hs = max(0.01, h - w * .866)
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, hs)]
        n = max(2, seg // 2)
        pts += [(-w / 2 + w * math.cos(math.radians(60) * k / n), hs + w * math.sin(math.radians(60) * k / n)) for k in range(1, n)]
        pts += [(0, hs + w * .866)]
        pts += [(w / 2 - w * math.cos(math.radians(60) * k / n), hs + w * math.sin(math.radians(60) * k / n)) for k in range(n - 1, 0, -1)]
        return pts + [(-w / 2, hs)]
    if kind == 'oval':
        return [(w / 2 * math.cos(2 * math.pi * k / (2 * seg) - math.pi / 2), h / 2 + h / 2 * math.sin(2 * math.pi * k / (2 * seg) - math.pi / 2)) for k in range(2 * seg)]
    raise ValueError(kind)


def window(A_, F, s, z, w, h, kind='rect', frame=None, glass=GLASS, fw=.18, fd=.2, lv_flat=(1,), lv_full=FINE, mull=0, transom=None, mcol=None, seg=6):
    """A window (or door) on wall frame F, its sill centre at (s, z): lod0 a stone surround fw wide standing fd proud with the
    dark glass in the wall's plane (a reveal), mullions; lod1 just the glass."""
    O = opening(kind, w, h, seg)
    P = lambda q, d: F.P(s + q[0], z + q[1], d)
    if lv_flat: A_.fan([P(q, .1) for q in O], glass, lv_flat)   # (far enough out of the wall not to fight it in the depth buffer)
    if not lv_full: return
    A_.fan([P(q, .07) for q in O], glass, lv_full)
    if frame:
        Ou = opening(kind, w + 2 * fw, h + fw, seg)
        Ou = [(q[0], q[1] - fw) for q in Ou]
        n = len(O)
        for i in range(n):
            j = (i + 1) % n
            if i == 0: continue   # (no sill band across the bottom: a sill below instead)
            A_.face([P(O[i], fd), P(O[j], fd), P(Ou[j], fd), P(Ou[i], fd)][::-1], frame, lv_full)   # the front
            A_.face([P(O[i], 0), P(O[j], 0), P(O[j], fd), P(O[i], fd)], jit(frame, .06), lv_full)  # the reveal
        fbox(A_, F, s - w / 2 - fw, s + w / 2 + fw, z - fw * 1.2, z, -0.02, fd + .06, frame, lv_full)   # the sill
    for k in range(1, mull + 1):
        sx = s - w / 2 + w * k / (mull + 1)
        fbox(A_, F, sx - .06, sx + .06, z, z + (h - (w * .45 if kind != 'rect' else 0)), 0, .14, mcol or frame or '#777', lv_full)
    if transom is not None:
        fbox(A_, F, s - w / 2, s + w / 2, z + transom - .05, z + transom + .05, 0, .14, mcol or frame or '#777', lv_full)


def disc(A_, F, s, z, r, col, d=.03, seg=16, lv=ALL):
    d = max(d, .09)
    A_.face([F.P(s + r * math.cos(2 * math.pi * k / seg), z + r * math.sin(2 * math.pi * k / seg), d) for k in range(seg)], col, lv)


def ring_band(A_, F, s, z, r0, r1, col, d0=0, d1=.15, seg=16, lv=FINE):
    """A circular moulding (a rose window's or oculus's surround) on a wall."""
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        p = lambda r, a, d: F.P(s + r * math.cos(a), z + r * math.sin(a), d)
        A_.face([p(r0, a0, d1), p(r0, a1, d1), p(r1, a1, d1), p(r1, a0, d1)][::-1], col, lv)
        A_.face([p(r1, a0, d0), p(r1, a0, d1), p(r1, a1, d1), p(r1, a1, d0)][::-1], col, lv)


def spoke(A_, F, s, z, r0, r1, a, w, col, d=.16, lv=FINE):
    ca, sa = math.cos(a), math.sin(a)
    q = lambda r, o: F.P(s + r * ca - o * sa, z + r * sa + o * ca, d)
    A_.face([q(r0, -w / 2), q(r1, -w / 2), q(r1, w / 2), q(r0, w / 2)], col, lv)   # [pass 3] CCW seen from outside (was reversed: the hands and marks faced the wall)



# ---------------------------------------------------------------- [pass 2] tower details: clock faces, louvred belfry openings, finials
def clock_face(A_, F, s, z, r, face='#e8e2d0', rim=None, ink='#24262a', hour=4.17, minute=10, lv=NEAR):
    """A tower clock: a gilded rim, a pale dial, twelve hour marks (the quarters longer), an hour and a minute hand (set for a
    golden afternoon's ten past four). Dial and rim lod0..1 as discs, marks and hands lod0 only."""
    rim = rim or GOLD
    disc(A_, F, s, z, r * 1.14, rim, .09, 28, lv)
    disc(A_, F, s, z, r, face, .13, 28, lv)
    for k in range(12):
        a = math.pi / 2 - 2 * math.pi * k / 12
        spoke(A_, F, s, z, r * (.66 if k % 3 == 0 else .78), r * .92, a, .16 if k % 3 == 0 else .1, ink, d=.17, lv=FINE)
    ah = math.pi / 2 - 2 * math.pi * hour / 12; am = math.pi / 2 - 2 * math.pi * minute / 60
    spoke(A_, F, s, z, 0, r * .5, ah, .2, ink, d=.2, lv=FINE)
    spoke(A_, F, s, z, 0, r * .8, am, .12, ink, d=.23, lv=FINE)
    disc(A_, F, s, z, r * .07, rim, .26, 8, FINE)


def louvres(A_, F, s, z, w, h, col='#5b5342', lv=NEAR, arch=0.0, pitch=.26):
    """A belfry opening's louvre boards: slanted slats across the opening's rectangle (below its arch), standing proud of the glass."""
    y = .35
    while y < h - arch - .15:
        a, b = F.P(s - w / 2 + .06, z + y, .13), F.P(s + w / 2 - .06, z + y, .13)
        c, d = F.P(s + w / 2 - .06, z + y + pitch * .62, .26), F.P(s - w / 2 + .06, z + y + pitch * .62, .26)
        A_.face([a, b, c, d], col, lv)                                            # the board's upper face, sloping out
        A_.face([F.P(s - w / 2 + .06, z + y - .02, .13), F.P(s + w / 2 - .06, z + y - .02, .13), b, a][::-1], shade(col, .45), lv)   # its dark edge
        y += pitch


def finial(A_, c, z, kind='cross', ang=0.0, col=None, lv=NEAR):
    """What stands on a roof's apex: a gilded ball and cross, or a weathercock (a plate on a rod: the vane)."""
    col = col or GOLD
    lathe(A_, c, [(.06, 0), (.06, .6), (.34, .8), (.42, 1.0), (.34, 1.22), (.07, 1.4), (.05, 1.6)], 8, col, lv, z=z)   # the rod and its ball
    if kind == 'cross':
        box(A_, c, ang, .09, .09, z + 1.55, z + 3.2, col, lv); box(A_, c, ang, .09, .9, z + 2.5, z + 2.64, col, lv)
    else:
        box(A_, c, ang, .05, .05, z + 1.55, z + 2.3, '#2c2c2a', lv)
        u = (math.cos(ang), math.sin(ang))
        z0 = z + 2.3
        A_.face([(c[0] - u[0] * .55, c[1] - u[1] * .55, z0 - .08), (c[0] + u[0] * .5, c[1] + u[1] * .5, z0 - .02), (c[0] + u[0] * .85, c[1] + u[1] * .85, z0 + .3), (c[0] + u[0] * .5, c[1] + u[1] * .5, z0 + .38), (c[0] - u[0] * .1, c[1] - u[1] * .1, z0 + .22), (c[0] - u[0] * .75, c[1] - u[1] * .75, z0 + .5)], '#2c2c2a', lv)
        A_.face([(c[0] - u[0] * .75, c[1] - u[1] * .75, z0 + .5), (c[0] - u[0] * .1, c[1] - u[1] * .1, z0 + .22), (c[0] + u[0] * .5, c[1] + u[1] * .5, z0 + .38), (c[0] + u[0] * .85, c[1] + u[1] * .85, z0 + .3), (c[0] + u[0] * .5, c[1] + u[1] * .5, z0 - .02), (c[0] - u[0] * .55, c[1] - u[1] * .55, z0 - .08)], '#2c2c2a', lv)

def buttress(A_, F, s, w, d, h, col, lv=NEAR, steps=2, z0=PLINTH, cap_col=None, pinnacle=0.0):
    """A stepped buttress at s on wall F: w wide, d deep at the foot, h high; each set-off sloped; optional pinnacle."""
    z = z0; dd = d
    for k in range(steps):
        zt = z0 + (h - z0) * (k + 1) / steps
        fbox(A_, F, s - w / 2, s + w / 2, z, zt - .5, 0, dd, col, lv, top=False)
        nd = dd * .62 if k < steps - 1 else .15
        # the sloped set-off
        A_.face([F.P(s - w / 2, zt - .5, dd), F.P(s + w / 2, zt - .5, dd), F.P(s + w / 2, zt, nd), F.P(s - w / 2, zt, nd)][::-1], cap_col or col, lv)
        A_.face([F.P(s - w / 2, zt - .5, 0), F.P(s - w / 2, zt - .5, dd), F.P(s - w / 2, zt, nd), F.P(s - w / 2, zt, 0)][::-1], col, lv)
        A_.face([F.P(s + w / 2, zt - .5, dd), F.P(s + w / 2, zt - .5, 0), F.P(s + w / 2, zt, 0), F.P(s + w / 2, zt, nd)][::-1], col, lv)
        z = zt; dd = nd
    if pinnacle:
        c = F.P(s, 0, d * .35)
        box(A_, c[:2], math.atan2(F.t[1], F.t[0]), w * .55, w * .55, h, h + pinnacle * .45, col, FINE, top=False)
        pyramid(A_, poly(c[:2], w * .42, 4, math.atan2(F.t[1], F.t[0]) + math.pi / 4), h + pinnacle * .45, h + pinnacle, cap_col or col, FINE)


def figure(A_, c, z, hgt, col, lv=FINE, seg=6):
    """A standing statue reduced to form: a robed body, shoulders, a head."""
    k = hgt / 1.9
    lathe(A_, c, [(.30 * k, 0), (.34 * k, .25 * k), (.27 * k, 1.05 * k), (.30 * k, 1.38 * k), (.20 * k, 1.52 * k), (.09 * k, 1.56 * k),
                  (.12 * k, 1.66 * k), (.12 * k, 1.8 * k), (0, 1.9 * k)], seg, col, lv, z=z)


def canopy(A_, F, s, z, w, col, lv=FINE):
    """A Gothic canopy over a statue niche: a little hood and a spirelet."""
    fbox(A_, F, s - w / 2, s + w / 2, z, z + .35, 0, .5, col, lv, bottom=True)
    c = F.P(s, 0, .28)
    pyramid(A_, poly(c[:2], w * .45, 4, math.atan2(F.t[1], F.t[0]) + math.pi / 4), z + .35, z + 1.0, col, lv)


def gable_face(A_, F, s0, s1, ze, outline, col, d=0.0, lv=ALL):
    """A gable wall on frame F over s0..s1 from height ze: outline [(t, dz)] with t 0..1 across, dz up (counter-clockwise
    seen from outside, starting at (0, 0) → (1, 0))."""
    pts = [F.P(s0 + (s1 - s0) * t, ze + dz, d) for t, dz in outline]
    A_.fan(pts, col, lv)
    return pts


def slab(A_, pts_top, th, col, lv=ALL):
    """A thin slab (a coping, a sill) under a planar top outline (counter-clockwise from above)."""
    A_.fan(pts_top, col, lv)
    n = len(pts_top)
    for i in range(n):
        a, b = pts_top[i], pts_top[(i + 1) % n]
        A_.face([add(a, (0, 0, -th)), add(b, (0, 0, -th)), b, a], col, lv)


# ================================================================ Dom St. Peter
def dom():
    A_ = A('os_altstadt_dom')
    H = {p['id']: K.ring_local(FR, p['ring']) for p in OSM['heroes']['dom'][0]['parts']}
    ang = math.atan2(7.9 - 4.7, 141.4 - 85.7)   # the church's axis (the nave's north wall, OSM part 684869143): ~3.3° north of east
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    W = lambda s, w: (85.9 + u[0] * s + v[0] * w, -3.3 + u[1] * s + v[1] * w)   # the church frame: s east from the west front, w north of the axis
    # --- the west towers (OSM 684869141: 50 m, a 10 m roof; 684869142: 42 m) — thick Gothic SW, slim Romanesque NW
    sw = [W(.6, -18.6), W(15.9, -17.1), W(15.6, -4.0), W(.6, -4.8)]
    nw = [W(-.1, 4.8), W(7.3, 5.2), W(7.6, 12.7), W(.1, 12.6)]
    for t, eav, apex, col in ((sw, 40.0, 50.0, DOM_STONE), (nw, 36.5, 43.0, DOM_STONE2)):
        walls(A_, t, PLINTH, eav, col, ALL, bands=2.2)
        A_.face([(p[0], p[1], eav) for p in ccw(t)], DOM_DARK, FINE)
        pyramid(A_, t, eav, apex, COPPER, ALL, ov=.5, soffit=DOM_DARK)
        c = centroid(t)
        finial(A_, c, apex, 'cross' if col == DOM_STONE else 'cock', ang, lv=NEAR)   # [pass 2] the SW tower's cross, the NW tower's weathercock
    # string courses and windows, tower by tower (only the faces clear of the church)
    for i, F in enumerate(edge_frames(ccw(sw))):
        if abs(F.n[0] * v[0] + F.n[1] * v[1]) > .7 and (F.n[0] * v[0] + F.n[1] * v[1]) > 0: continue   # (the face on the nave)
        RELIEF.append({'id': f'dom_sw_{i}', 'asset': 'os_altstadt_dom', 'o': F.o, 't': F.t, 'n': F.n, 'L': F.L})
        for zc in (14.5, 25.5, 39.4):
            fbox(A_, F, -.2, F.L + .2, zc, zc + .45, 0, .25, DOM_DARK, NEAR)
        for zz, hh in ((17.0, 7.5), (28.0, 9.0)):
            for sx in (.33, .67):
                window(A_, F, F.L * sx, zz, 1.25, hh, 'pointed', DOM_DARK, GLASS, lv_flat=(1,), mull=1)
                if zz > 20: louvres(A_, F, F.L * sx, zz, 1.25, hh, arch=.9, lv=NEAR)   # [pass 2] the belfry's louvre boards
        clock_face(A_, F, F.L / 2, 35.2, 1.45)                                          # [pass 2] a clock on each face of the tower
    for i, F in enumerate(edge_frames(ccw(nw))):
        if (F.n[0] * v[0] + F.n[1] * v[1]) < -.7: continue
        for zc in (12.0, 18.5, 25.0, 31.0, 36.0):
            fbox(A_, F, -.15, F.L + .15, zc, zc + .35, 0, .2, DOM_DARK, NEAR)
        for zz in (13.3, 19.8, 26.3, 32.0):
            for sx in ((.27, .5, .73) if zz > 20 else (.36, .64)):
                window(A_, F, F.L * sx, zz, .7, 2.2 if zz < 32 else 2.6, 'round', DOM_DARK, GLASS, fw=.14, lv_flat=(1,))
                if zz >= 32: louvres(A_, F, F.L * sx, zz, .7, 2.6, arch=.35, pitch=.22, lv=NEAR)   # [pass 2]
        # the Romanesque round-arch frieze under the eaves, as a corbel band
        fbox(A_, F, -.1, F.L + .1, 35.4, 36.0, 0, .3, DOM_STONE, FINE)
    # --- the west front between them: the rose window (1305–50) over the late-Gothic portal (1531), an arcade, the gable
    wf = [W(.6, -4.8), W(7.0, -4.4), W(7.3, 5.2), W(-.1, 4.8)]
    walls(A_, wf, PLINTH, 22.0, DOM_STONE, ALL, bands=2.2)
    F = Frame(W(-.1, 4.8), W(.6, -4.8))   # facing west
    RELIEF.append({'id': 'dom_west', 'asset': 'os_altstadt_dom', 'o': F.o, 't': F.t, 'n': F.n, 'L': F.L})
    ze, zr = 22.0, 29.0
    roof(A_, W(26, .3), ang, 52.5, 10.2, ze, zr, COPPER_OLD, DOM_STONE, ALL, ov=.3, ov_end=0, ends=(False, True))
    gable_face(A_, F, 0, F.L, ze, [(0, 0), (1, 0), (.5, zr - ze)], DOM_STONE, 0, ALL)
    fbox(A_, F, -.2, F.L + .2, ze - .2, ze + .3, 0, .3, DOM_DARK, NEAR)
    clock_face(A_, F, F.L / 2, 24.6, 1.15)                              # the clock [pass 2: a real dial]
    for sx in (.2, .4, .6, .8): window(A_, F, F.L * sx, 18.0, .8, 2.3, 'round', DOM_DARK, GLASS, fw=.14, mull=1)
    disc(A_, F, F.L / 2, 11.8, 2.75, GLASS, .03, 24, ALL)               # the rose
    ring_band(A_, F, F.L / 2, 11.8, 2.75, 3.25, DOM_DARK, 0, .35, 24, NEAR)
    ring_band(A_, F, F.L / 2, 11.8, .45, .7, DOM_DARK, 0, .2, 12, FINE)
    for k in range(16): spoke(A_, F, F.L / 2, 11.8, .6, 2.75, 2 * math.pi * k / 16, .2, DOM_STONE2)
    ring_band(A_, F, F.L / 2, 11.8, 1.55, 1.7, DOM_DARK, 0, .1, 16, FINE)
    window(A_, F, F.L / 2, 0, 3.0, 6.4, 'pointed', DOM_DARK, '#4a2e22', fw=.45, fd=.5, lv_flat=(1,), mull=1)   # the portal
    for sx in (F.L / 2 - 2.1, F.L / 2 + 2.1):
        fbox(A_, F, sx - .25, sx + .25, PLINTH, 7.6, 0, .55, DOM_STONE2, FINE)
    # the stair turrets in the corners (OSM's rounded bulges), with little domes
    for c in (W(.2, -5.6), W(-.2, 3.9)):
        lathe(A_, c, [(1.1, PLINTH), (1.1, 15.6), (1.2, 15.7), (1.2, 16.0), (.85, 16.6), (.35, 17.1), (0, 17.2)], 12, DOM_STONE2, NEAR)
    # --- the nave (three bays) and its aisles (six), Romanesque walls with Gothic vaults inside
    nave_s0, nave_s1 = 7.0, 53.2
    walls(A_, [W(nave_s0, -8.0), W(nave_s1, -8.0), W(nave_s1, 8.4), W(nave_s0, 8.4)], 12.0, 22.0, DOM_STONE, ALL, bands=2.5)
    for sgn, w_in, w_out in ((1, 8.4, 13.5), (-1, -8.0, -13.0)):
        r = [W(7.4, w_in), W(53.0, w_in), W(53.0, w_out), W(7.4, w_out)]
        walls(A_, r, PLINTH, 12.0, DOM_STONE2, ALL, bands=2.4)
        outer = [W(7.4, w_out), W(53.0, w_out)]; inner = [W(7.4, w_in), W(53.0, w_in)]
        if sgn > 0: lean_to(A_, outer[::-1], inner[::-1], 12.0, 16.5, COPPER_OLD, ALL)
        else: lean_to(A_, outer, inner, 12.0, 16.5, COPPER_OLD, ALL)
        Fa = Frame(W(53.0, w_out), W(7.4, w_out)) if sgn > 0 else Frame(W(7.4, w_out), W(53.0, w_out))
        for k in range(6):   # the aisle windows and pilaster strips
            sx = Fa.L * (k + .5) / 6
            window(A_, Fa, sx, 4.5, 1.6, 4.2, 'round', DOM_DARK, GLASS, lv_flat=(1,))
            fbox(A_, Fa, Fa.L * k / 6 - .45, Fa.L * k / 6 + .45, PLINTH, 11.6, 0, .35, DOM_STONE, NEAR)
        fbox(A_, Fa, -.1, Fa.L + .1, 11.4, 12.0, 0, .35, DOM_DARK, NEAR)
        Fc = Frame(W(53.0, w_in), W(7.0, w_in)) if sgn > 0 else Frame(W(7.0, w_in), W(53.0, w_in))
        for k in range(3):   # the clerestory over the lean-to
            window(A_, Fc, Fc.L * (k + .5) / 3, 17.3, 1.5, 3.6, 'round', DOM_DARK, GLASS, lv_flat=(1,))
        fbox(A_, Fc, -.1, Fc.L + .1, 21.5, 22.0, 0, .3, DOM_DARK, NEAR)
    # --- the transept (OSM 684869140: 24 m, copper) and the octagonal crossing tower (684869138: 42 m)
    tr = [W(53.2, -15.3), W(67.9, -14.6), W(67.9, 21.5), W(53.2, 21.4)]
    walls(A_, tr, PLINTH, 22.0, DOM_STONE, ALL, bands=2.5)
    roof(A_, W(60.5, 3.0), ang + math.pi / 2, 36.6, 14.7, 22.0, 29.0, COPPER_OLD, DOM_STONE, ALL, ov=.35, ov_end=.1)
    for wn, sgn in ((21.45, 1), (-15.25, -1)):
        Ft = Frame(W(67.9, wn), W(53.2, wn)) if sgn > 0 else Frame(W(53.2, wn), W(67.9, wn))
        for sx in (.3, .7): window(A_, Ft, Ft.L * sx, 6.0, 1.9, 7.0, 'round', DOM_DARK, GLASS, lv_flat=(1,))
        disc(A_, Ft, Ft.L / 2, 17.0, 1.6, GLASS, .03, 16, NEAR)
        ring_band(A_, Ft, Ft.L / 2, 17.0, 1.6, 2.0, DOM_DARK, 0, .25, 16)
        disc(A_, Ft, Ft.L / 2, 24.6, .7, GLASS, .03, 12, FINE)
        for sx in (0, Ft.L): fbox(A_, Ft, sx - .6, sx + .6, PLINTH, 21.5, 0, .5, DOM_STONE2, NEAR)
    cx = W(60.5, .1)
    sq = [W(54.0, -7.0), W(67.2, -7.0), W(67.2, 7.2), W(54.0, 7.2)]
    walls(A_, sq, 22.0, 30.2, DOM_STONE, ALL, bands=2.2)
    oc = poly(cx, 6.1, 8, ang + math.pi / 8)
    walls(A_, oc, 29.8, 33.2, DOM_STONE2, ALL, bands=1.7)
    cap(A_, sq, 30.2, COPPER_OLD, NEAR)
    for F in edge_frames(ccw(oc)):
        window(A_, F, F.L / 2, 30.5, .75, 1.9, 'round', DOM_DARK, GLASS, fw=.12, lv_flat=(1,))
        louvres(A_, F, F.L / 2, 30.5, .75, 1.9, arch=.4, pitch=.2, lv=NEAR)   # [pass 2]
    for F in edge_frames(ccw(sq)):
        for sx in (.3, .7): window(A_, F, F.L * sx, 24.0, .8, 2.6, 'round', DOM_DARK, GLASS, fw=.12, lv_flat=(1,))
    pyramid(A_, oc, 33.2, 42.0, COPPER, ALL, ov=.45, soffit=DOM_DARK)
    finial(A_, cx, 42.0, 'cross', ang, lv=NEAR)   # [pass 2]
    # --- the choir (1270; OSM 684869139: 25 m) and the ambulatory with its chapels (1434–44, 684869121–127)
    ch = [W(67.8, -7.4), W(82.3, -6.6), W(82.3, 8.1), W(67.8, 8.4)]
    walls(A_, ch, PLINTH, 21.0, DOM_STONE, ALL, bands=2.5)
    roof(A_, W(75.0, .4), ang, 14.6, 15.0, 21.0, 27.8, COPPER_OLD, DOM_STONE, ALL, ov=.35, ov_end=.1, ends=(True, False))
    for wn, sgn in ((8.3, 1), (-7.2, -1)):
        Fh = Frame(W(82.3, wn), W(67.8, wn)) if sgn > 0 else Frame(W(67.8, wn), W(82.3, wn))
        for sx in (.25, .5, .75): window(A_, Fh, Fh.L * sx, 12.5, 1.8, 7.2, 'pointed', DOM_DARK, GLASS, lv_flat=(1,), mull=1)
    for pid in (684869121, 684869122, 684869123, 684869124, 684869125, 684869126, 684869127, 684869120, 684991643, 684991644, 684991645):
        part = next((p for p in OSM['heroes']['dom'][0]['parts'] if p['id'] == pid), None)
        if part: mass(A_, H[pid], part['tags'], DOM_STONE2, TILE2 if part['tags'].get('roof:material') == 'roof_tiles' else COPPER_OLD, ALL)
    for F in edge_frames(ccw(H[684869125])):   # the ambulatory's Gothic buttresses and windows
        if F.L < 4: continue
        for k in range(int(F.L // 4.5) + 1): buttress(A_, F, min(F.L - .4, .4 + k * 4.5), .9, 1.1, 9.0, DOM_STONE2, NEAR, cap_col=DOM_DARK)
        for k in range(int(F.L // 4.5)): window(A_, F, .4 + (k + .5) * 4.5, 3.0, 1.5, 5.0, 'pointed', DOM_DARK, GLASS, lv_flat=(1,), mull=1)
    # the Domhof's paving before the west front is the city's: nothing more here
    origin = W(0, 0)
    return A_, origin, ccw(K.ring_local(FR, OSM['heroes']['dom'][0]['ring']))


def mass(A_, ring, tags, wall, roofc, lv=ALL):
    """A building:part from its OSM tags: walls to height − roof:height, then its roof shape (flat, gabled, hipped,
    pyramidal, skillion) over the part's oriented box."""
    h = float(tags.get('height', 10)); rh = float(tags.get('roof:height', 0) or 0); mh = float(tags.get('min_height', 0) or 0)
    shape = tags.get('roof:shape', 'flat')
    if shape == 'flat': rh = 0
    ze = h - rh
    walls(A_, ring, PLINTH if mh <= 0 else mh, ze, wall, lv, bands=0, top=(shape == 'flat'))
    if shape == 'flat': return
    c, ang, L, W_ = obb(ring)
    if tags.get('roof:orientation') == 'across': ang += math.pi / 2; L, W_ = W_, L
    if shape in ('gabled', 'hipped', 'half-hipped'):
        roof(A_, c, ang, L, W_, ze, h, roofc, wall, lv, kind={'gabled': 'gable', 'hipped': 'hip', 'half-hipped': 'half'}[shape], hip=min(L / 2 - .1, W_ / 2) if shape == 'hipped' else 1.2, ov=.3, ov_end=.25)
    elif shape == 'pyramidal':
        pyramid(A_, ring, ze, h, roofc, lv, ov=.3)
    elif shape == 'skillion':
        d = {'N': 90, 'S': 270, 'E': 0, 'W': 180, 'NNW': 112.5, 'SW': 225}.get(tags.get('roof:direction', 'S'), 270)
        dv = (math.cos(math.radians(d)), math.sin(math.radians(d)))   # the way the roof falls
        proj = [p[0] * dv[0] + p[1] * dv[1] for p in ring]
        lo, hi = min(proj), max(proj)
        zz = lambda p: h - rh * ((p[0] * dv[0] + p[1] * dv[1]) - lo) / max(.1, hi - lo)
        r = ccw(ring)
        A_.fan([(p[0], p[1], zz(p)) for p in r], roofc, lv)
        for i in range(len(r)):   # (the walls up to the sloping roof)
            a, b = r[i], r[(i + 1) % len(r)]
            A_.face([(a[0], a[1], ze), (b[0], b[1], ze), (b[0], b[1], zz(b)), (a[0], a[1], zz(a))], wall, lv)
    else:
        cap(A_, ring, ze, roofc, lv)


# ================================================================ St. Marien
def marien():
    A_ = A('os_altstadt_marien')
    ang = math.atan2(8.3 - 6.9, -65.2 + 101.4)   # the south wall (OSM 26844629), ~2.2° north of east
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    W = lambda s, w: (-101.4 + u[0] * s + v[0] * w, 6.9 + u[1] * s + v[1] * w)   # s east from the west wall, w north of the south wall
    LEN, WID, EAV = 36.2, 28.0, 20.6
    bays = [0, 8.5, 16.8, 26.1, 36.2]   # the four bays (OSM parts 684825326, 325, 324, 322)
    hall = [W(0, 0), W(LEN, 0), W(LEN, WID), W(0, WID)]
    walls(A_, hall, PLINTH, EAV, MAR_STONE, ALL, bands=2.3)
    fS = Frame(W(0, 0), W(LEN, 0)); fN = Frame(W(LEN, WID), W(0, WID)); fW = Frame(W(0, WID), W(0, 0))
    for F, south in ((fS, True), (fN, False)):
        fbox(A_, F, -.2, F.L + .2, EAV - .3, EAV + .15, 0, .35, MAR_TRIM, NEAR)
        fbox(A_, F, -.2, F.L + .2, PLINTH, .9, 0, .25, MAR_STONE2, NEAR)
        for k in range(4):
            b0, b1 = (bays[k], bays[k + 1]) if south else (LEN - bays[k + 1], LEN - bays[k])
            mid = (b0 + b1) / 2
            # the bay's tall three-light window (photo: one per bay), the gable above it
            window(A_, F, mid, 4.2 if not (south and k in (1, 3)) else 8.6, 3.4, 13.0 if not (south and k in (1, 3)) else 8.6, 'pointed', MAR_TRIM, GLASS, lv_flat=(1,), mull=2, transom=None, mcol=MAR_TRIM, seg=8)
            g = gable_face(A_, F, b0, b1, EAV, [(0, 0), (1, 0), (.5, 7.2)], MAR_STONE, 0, ALL)
            # its coping and finial figure, its tracery: clock and roundels (west), trefoils, oculi
            gw = b1 - b0
            for t0, t1 in ((0, .5), (1, .5)):
                a = F.P(b0 + gw * t0, EAV, .05); b = F.P(b0 + gw * t1, EAV + 7.2, .05)
                A_.face([a, b, add(b, (F.n[0] * .3, F.n[1] * .3, 0)), add(a, (F.n[0] * .3, F.n[1] * .3, 0))][::(1 if t0 == 0 else -1)], MAR_TRIM, FINE)
            figure(A_, F.P(mid, 0, .2)[:2], EAV + 7.2, 1.5, MAR_TRIM)
            kind = ('clock', 'tracery', 'oculi', 'tracery')[k if south else 3 - k]
            if kind == 'clock' and south:
                disc(A_, F, mid, EAV + 2.6, 1.05, '#24364f', .05, 14, NEAR); ring_band(A_, F, mid, EAV + 2.6, 1.05, 1.25, GOLD, 0, .1, 14)
                for sx in (-2.5, 2.5): disc(A_, F, mid + sx, EAV + 1.4, .45, MAR_TRIM, .05, 10, FINE)
            elif kind == 'tracery':
                for sx, zz, r in ((-1.9, 1.5, 1.0), (1.9, 1.5, 1.0), (0, 3.6, 1.0), (0, 5.4, .55)):
                    ring_band(A_, F, mid + sx, EAV + zz, r * .7, r, MAR_TRIM, 0, .2, 10)
                    disc(A_, F, mid + sx, EAV + zz, r * .7, MAR_STONE2, .04, 10, FINE)
            else:
                for sx, zz in ((-1.6, 1.8), (1.6, 1.8), (0, 4.0)): disc(A_, F, mid + sx, EAV + zz, .45, GLASS, .04, 10, NEAR)
        # buttresses with pinnacles at the bay divisions (the south front's four zones)
        for sx in (bays[1], bays[2], bays[3]):
            buttress(A_, F, sx if south else LEN - sx, 1.3, 1.9, EAV + .2, MAR_STONE2, NEAR, steps=3, cap_col=MAR_TRIM, pinnacle=4.5)
        for sx in (0.0, LEN):
            buttress(A_, F, (sx if south else LEN - sx) + (.65 if sx == 0 else -.65), 1.3, 1.9, EAV + .2, MAR_STONE2, NEAR, steps=3, cap_col=MAR_TRIM, pinnacle=3.0)
    # portals on the market side (two bays): pointed doors under a gabled canopy (the Brautportal)
    for k in (1, 3):
        mid = (bays[k] + bays[k + 1]) / 2
        window(A_, fS, mid, 0, 2.6, 5.2, 'pointed', MAR_TRIM, '#3a2a20', fw=.5, fd=.6, lv_flat=(1,), mull=1)
        a, b, c2 = fS.P(mid - 2.2, 5.6, .6), fS.P(mid + 2.2, 5.6, .6), fS.P(mid, 9.4, .6)
        A_.face([a, b, c2][::-1], MAR_TRIM, NEAR)
        ring_band(A_, fS, mid, 6.9, .55, .8, MAR_STONE2, .6, .75, 10)
        for sx in (-2.3, 2.3): box(A_, fS.P(mid + sx, 0, .55)[:2], ang, .4, .4, 5.3, 9.6, MAR_TRIM, FINE)
    # the four transverse bay roofs (ridges N–S, OSM 27–28 m) and the longitudinal roof between them (684825323)
    for k in range(4):
        c = W((bays[k] + bays[k + 1]) / 2, WID / 2)
        roof(A_, c, ang + math.pi / 2, WID, bays[k + 1] - bays[k], EAV, EAV + 7.2, COPPER, None, ALL, ov=.35, ov_end=.25)
    roof(A_, W(20.0, 13.9), ang, 32.0, 12.6, EAV + 1.0, EAV + 7.6, COPPER, None, ALL, ov=0, ov_end=0)
    # the west wall's tall window under the tower
    window(A_, fW, 4.0, 5.0, 2.6, 10.5, 'pointed', MAR_TRIM, GLASS, lv_flat=(1,), mull=1)
    window(A_, fW, WID - 4.0, 5.0, 2.6, 10.5, 'pointed', MAR_TRIM, GLASS, lv_flat=(1,), mull=1)
    # --- the choir: a basilican polygon (684825321, 28 m) in its lower ambulatory (684825320, 16 m)
    outer = [W(LEN, 0), W(44.9, .5), W(51.0, 7.9), W(51.0, 18.9), W(45.0, 26.7), W(LEN, 26.6 + 1.4)]
    inner = [W(LEN, 7.6), W(44.0, 7.8), W(47.4, 11.2), W(47.4, 16.4), W(44.0, 19.8), W(LEN, 20.0)]
    walls(A_, outer, PLINTH, 11.0, MAR_STONE, ALL, bands=2.3)
    lean_to(A_, outer, inner, 11.0, 15.5, COPPER, ALL)
    walls(A_, inner, 11.0, 20.0, MAR_STONE, ALL, bands=2.3)
    pyramid(A_, inner[1:-1] + [W(LEN, 13.8)], 20.0, 27.6, COPPER, ALL, ov=.3, apex_xy=W(43.0, 13.8))
    roof(A_, W(39.5, 13.8), ang, 7.0, 12.4, 20.0, 27.6, COPPER, None, ALL, ov=.3, ov_end=0)
    for F in edge_frames(ccw(outer))[:-1]:
        if F.L < 3: continue
        n = max(1, int(F.L // 4.6))
        for k in range(n): window(A_, F, F.L * (k + .5) / n, 2.5, 1.7, 6.6, 'pointed', MAR_TRIM, GLASS, lv_flat=(1,), mull=1)
        for k in range(n + 1): buttress(A_, F, min(F.L - .3, max(.3, F.L * k / n)), .9, 1.2, 10.6, MAR_STONE2, NEAR, cap_col=MAR_TRIM)
    for F in edge_frames(ccw(inner))[1:-1]:
        window(A_, F, F.L / 2, 13.2, 1.5, 5.4, 'pointed', MAR_TRIM, GLASS, lv_flat=(1,), mull=1)
    # the north sacristy (684825316, 12 m)
    sac = next(p for p in OSM['heroes']['marien'][0]['parts'] if p['id'] == 684825316)
    mass(A_, K.ring_local(FR, sac['ring']), sac['tags'], MAR_STONE2, COPPER, ALL)
    # --- the west tower: stone to the balustrade (~40 m), the dark copper spire with its bulb and lantern to 80 m
    tc = W(5.0, 13.9); TS = 10.0
    tw = [W(0, 8.9), W(TS, 8.9), W(TS, 18.9), W(0, 18.9)]
    walls(A_, tw, EAV - 1.0, 40.0, MAR_STONE2, ALL, bands=2.0)
    for F in edge_frames(ccw(tw)):
        fbox(A_, F, -.25, F.L + .25, 39.6, 40.3, 0, .4, MAR_TRIM, NEAR)
        for k in range(9): fbox(A_, F, -.25 + k * (F.L + .5) / 8 - .12, -.25 + k * (F.L + .5) / 8 + .12, 40.3, 41.3, .05, .3, MAR_TRIM, FINE, top=True)
        fbox(A_, F, -.25, F.L + .25, 41.3, 41.55, 0, .4, MAR_TRIM, NEAR)
        fbox(A_, F, -.2, F.L + .2, 33.5, 33.9, 0, .3, MAR_TRIM, NEAR)
        for sx in (.3, .7):
            window(A_, F, F.L * sx, 34.4, 1.1, 4.4, 'pointed', MAR_TRIM, GLASS, fw=.18, lv_flat=(1,), mull=1)
            louvres(A_, F, F.L * sx, 34.4, 1.1, 4.4, arch=.8, lv=NEAR)   # [pass 2] the belfry's louvre boards
            window(A_, F, F.L * sx, 28.2, .9, 3.6, 'pointed', MAR_TRIM, GLASS, fw=.15, lv_flat=(1,))
        clock_face(A_, F, F.L / 2, 36.4, 1.5, rim=GOLD)                                  # [pass 2] a clock on each face of the tower
        for sx in (0, F.L): buttress(A_, F, sx + (.55 if sx == 0 else -.55), 1.1, 1.0, 39.4, MAR_STONE2, NEAR, steps=3, z0=EAV - 1.0, cap_col=MAR_TRIM)
    for p in tw:   # corner pinnacles on the balustrade
        lathe(A_, p, [(.35, 0), (.35, 1.4), (0, 3.2)], 6, MAR_TRIM, FINE, z=40.3)
    # the spire (OSM 684825317–319): a square skirt to an octagon, the taper, the bulb, the lantern, the needle, the cross
    sk = [W(.6, 9.5), W(TS - .6, 9.5), W(TS - .6, 18.3), W(.6, 18.3)]
    oc = poly(tc, 3.1, 8, ang + math.pi / 8)
    for i in range(4):   # (each skirt face from a square edge up to two octagon edges)
        a, b = ccw(sk)[i], ccw(sk)[(i + 1) % 4]
    sq_r = ccw(sk)
    for i in range(8):
        a, b = oc[i], oc[(i + 1) % 8]
        m = ((a[0] + b[0]) / 2 - tc[0], (a[1] + b[1]) / 2 - tc[1])
        # nearest square edge points below this octagon edge
        pa = (tc[0] + (a[0] - tc[0]) * 1.55, tc[1] + (a[1] - tc[1]) * 1.55); pb = (tc[0] + (b[0] - tc[0]) * 1.55, tc[1] + (b[1] - tc[1]) * 1.55)
        A_.face([(pa[0], pa[1], 41.4), (pb[0], pb[1], 41.4), (b[0], b[1], 46.0), (a[0], a[1], 46.0)], SPIRE, ALL)
    cap(A_, [(tc[0] + (p[0] - tc[0]) * 1.55, tc[1] + (p[1] - tc[1]) * 1.55) for p in oc], 41.4, SPIRE, FINE)
    lathe(A_, tc, [(3.1, 46.0), (2.7, 52.0), (2.15, 58.0), (1.5, 62.0), (1.75, 63.0), (1.85, 64.0), (1.4, 65.2), (.55, 66.0), (.62, 66.2),
                   (.62, 69.2), (.75, 69.4), (.42, 70.0), (.3, 73.0), (.12, 78.2), (0, 78.6)], 8, SPIRE, ALL, phase=ang + math.pi / 8)
    for zz in (51.0, 56.5):   # the spire's little dormer windows
        for k in range(4):
            a = ang + math.pi / 2 * k
            r = 2.75 if zz < 54 else 2.3
            box(A_, (tc[0] + math.cos(a) * r, tc[1] + math.sin(a) * r), a, .6, .5, zz, zz + 1.3, SPIRE, FINE)
    finial(A_, tc, 78.6, 'cock', ang, lv=NEAR)   # [pass 2] the spire's weathercock (was a bare cross)
    origin = W(17.0, 0)
    return A_, origin, ccw(K.ring_local(FR, OSM['heroes']['marien'][0]['ring']))


# ================================================================ the Rathaus des Westfälischen Friedens (1487–1512)
def rathaus():
    A_ = A('os_altstadt_rathaus')
    Af, Bf, Cb, Db = (-122.71, -1.11), (-109.22, -27.07), (-124.49, -35.01), (-137.98, -9.05)   # OSM 36333047
    ring = [Af, Bf, Cb, Db]
    EAV, RIDGE = 16.5, 34.5   # (an 18 m roof, about the height of the walls below it)
    walls(A_, ring, PLINTH, EAV, RAT_STONE, ALL, bands=1.8)
    F = Frame(Af, Bf, -1) if (Frame(Af, Bf).n[0] < 0) else Frame(Af, Bf)   # the market front (facing east-north-east)
    if F.n[0] < 0: F = Frame(Af, Bf, -1)
    c, ang, L, W_ = obb(ring)
    roof(A_, c, ang, L, W_, EAV, RIDGE, SLATE, None, ALL, kind='hip', hip=6.2, ov=.5, ov_end=.5, edge='#2e3236')
    # chimney at the north end of the ridge (photo)
    u = (math.cos(ang), math.sin(ang))
    ch = (c[0] + u[0] * (L / 2 - 7.5), c[1] + u[1] * (L / 2 - 7.5))
    box(A_, ch, ang, 1.2, .9, RIDGE - 3, RIDGE + 1.6, RAT_STONE, ALL)
    # cornice, string course, plinth
    for Fx in edge_frames(ccw(ring)):
        fbox(A_, Fx, -.3, Fx.L + .3, EAV - .55, EAV, 0, .45, RAT_TRIM, NEAR)
        fbox(A_, Fx, -.2, Fx.L + .2, 7.6, 7.9, 0, .2, RAT_TRIM, NEAR)
        fbox(A_, Fx, -.15, Fx.L + .15, PLINTH, 1.0, 0, .2, '#a8915f', NEAR)
    RELIEF.append({'id': 'rathaus_front', 'asset': 'os_altstadt_rathaus', 'o': F.o, 't': F.t, 'n': F.n, 'L': F.L})
    mid = F.L / 2
    cols_w = [-12.4, -8.6, -4.6, 4.6, 8.6, 12.4]
    for sx in cols_w:   # two storeys of stone-cross windows, the basement's small ones
        window(A_, F, mid + sx, 3.3, 1.9, 3.3, 'rect', RAT_TRIM, GLASS, lv_flat=(1,), mull=1, transom=2.2)
        window(A_, F, mid + sx, 9.2, 1.9, 3.5, 'rect', RAT_TRIM, GLASS, lv_flat=(1,), mull=1, transom=2.3)
        window(A_, F, mid + sx, 1.1, 1.5, .9, 'rect', RAT_TRIM, GLASS, lv_flat=(1,), fw=.12)
    for sx in (-14.1, -10.6, -6.6, -2.6, 2.6, 6.6, 10.6, 14.1):   # the eight emperors on consoles under canopies
        fbox(A_, F, mid + sx - .35, mid + sx + .35, 3.4, 3.75, 0, .55, RAT_TRIM, NEAR, bottom=True)
        figure(A_, F.P(mid + sx, 0, .3)[:2], 3.75, 1.85, FIGURE)
        canopy(A_, F, mid + sx, 5.85, .8, RAT_TRIM)
    # Charlemagne over the door, the centre turret corbelled out above him
    fbox(A_, F, mid - .45, mid + .45, 7.95, 8.3, 0, .6, RAT_TRIM, NEAR, bottom=True)
    figure(A_, F.P(mid, 0, .32)[:2], 8.3, 2.1, FIGURE)
    canopy(A_, F, mid, 10.6, .95, RAT_TRIM)
    window(A_, F, mid, 2.25, 1.9, 3.3, 'round', RAT_TRIM, DOOR, fw=.3, fd=.3, lv_flat=(1,))   # the door (its bronze handle: 1648)
    # the Freitreppe (1846): two flights up from either side to a landing before the door, under a balustrade
    lz = 2.25
    fbox(A_, F, mid - 2.0, mid + 2.0, 0 + PLINTH * 0, lz, 0, 1.9, RAT_TRIM, ALL)
    fbox(A_, F, mid - 2.0, mid + 2.0, PLINTH, 0, 0, 1.9, RAT_TRIM, FINE, top=False)
    for sgn in (-1, 1):
        n = 9
        for k in range(n):
            z1 = lz * (n - k) / n
            s0, s1 = (mid + 2.0 + k * .48, mid + 2.0 + (k + 1) * .48) if sgn > 0 else (mid - 2.0 - (k + 1) * .48, mid - 2.0 - k * .48)
            fbox(A_, F, s0, s1, PLINTH, z1, .15, 1.75, RAT_TRIM if k % 2 else RAT_STONE, ALL)
        # the parapet along the outside of each flight, sloping
        s_far = mid + sgn * (2.0 + n * .48)
        for d0, d1 in ((1.75, 1.95),):
            a, b = F.P(mid + sgn * 2.0, lz + 1.0, d1), F.P(s_far, 1.0, d1)
            a0, b0 = F.P(mid + sgn * 2.0, 0, d1), F.P(s_far, 0, d1)
            A_.face([a0, b0, b, a][::(1 if sgn > 0 else -1)], RAT_TRIM, NEAR)
            A_.face([add(a, (0, 0, 0)), add(b, (0, 0, 0)), F.P(s_far, 1.0, d0), F.P(mid + sgn * 2.0, lz + 1.0, d0)][::(-1 if sgn > 0 else 1)], RAT_TRIM, NEAR)
        fbox(A_, F, s_far - .3, s_far + .3, PLINTH, 1.3, 1.5, 2.1, RAT_TRIM, NEAR)
    fbox(A_, F, mid - 2.0, mid + 2.0, lz, lz + 1.0, 1.75, 1.95, RAT_TRIM, NEAR)
    # dormers: two rows on the front (photo: six below, three above), three below on the back
    Fb = Frame(Cb, Db) if Frame(Cb, Db).n[0] < 0 else Frame(Cb, Db, -1)
    slope_run = W_ / 2 / (RIDGE - EAV)
    for Fx, rows in ((F, ((20.2, (-11.8, -7.6, -3.6, 3.6, 7.6, 11.8)), (26.0, (-5.4, 0.0, 5.4)))), (Fb, ((20.2, (-9.0, 0.0, 9.0)),))):
        for zz, xs in rows:
            back = (zz - EAV) * slope_run + .5
            for sx in xs:
                p = Fx.P(Fx.L / 2 + sx, 0, -back + 1.2)
                w, h = 1.5, 1.8
                fbox(A_, Fx, Fx.L / 2 + sx - w / 2, Fx.L / 2 + sx + w / 2, zz - .6, zz + h, -back - .4, -back + 1.0, SLATE2, NEAR, top=False)
                window(A_, Fx, Fx.L / 2 + sx, zz, .9, 1.3, 'rect', FRAME_W, GLASS, fw=.08, fd=.04, lv_flat=(1,), lv_full=FINE) if False else None
                A_.fan([Fx.P(Fx.L / 2 + sx + q[0], zz + q[1], -back + 1.09) for q in opening('rect', .9, 1.3)], GLASS, NEAR)
                q0, q1 = Fx.P(Fx.L / 2 + sx - w / 2 - .1, zz + h, -back + 1.1), Fx.P(Fx.L / 2 + sx + w / 2 + .1, zz + h, -back + 1.1)
                qt = Fx.P(Fx.L / 2 + sx, zz + h + .9, -back + 1.1)
                A_.face([q0, q1, qt][::-1], SLATE2, NEAR)
                r0, r1 = Fx.P(Fx.L / 2 + sx - w / 2 - .1, zz + h, -back - .6), Fx.P(Fx.L / 2 + sx + w / 2 + .1, zz + h, -back - .6)
                rt = Fx.P(Fx.L / 2 + sx, zz + h + .9, -back - .6)
                A_.face([q0, qt, rt, r0], SLATE, NEAR); A_.face([qt, q1, r1, rt], SLATE, NEAR)
    # the six turrets at the foot of the roof: the four corners, the middle of the front and of the back
    def turret(p, z0):
        lathe(A_, p, [(.25, z0 - 1.8), (.95, z0), (.95, EAV + 3.2), (1.08, EAV + 3.35), (1.08, EAV + 3.6)], 10, RAT_STONE, NEAR)
        lathe(A_, p, [(1.1, EAV + 3.6), (.75, EAV + 5.2), (.3, EAV + 7.4), (0, EAV + 8.6)], 10, SLATE, ALL)
        lathe(A_, p, [(.05, EAV + 8.6), (.05, EAV + 9.4), (0, EAV + 9.5)], 4, '#2a2a2a', FINE)
        lathe(A_, p, [(1.0, EAV - 1.5), (1.0, EAV + 3.6)], 10, RAT_STONE, (2,))
    cc = centroid(ring)
    for p in ring:
        q = (p[0] + (cc[0] - p[0]) * .045, p[1] + (cc[1] - p[1]) * .045)
        turret(q, EAV - 3.0)
    turret(F.P(mid, 0, .35)[:2], 11.6)
    turret(Fb.P(Fb.L / 2, 0, .35)[:2], EAV - 3.0)
    origin = F.P(mid, 0, 0)[:2]
    return A_, origin, ring


# ================================================================ the Marktplatz's south side: the gabled houses
GIEBEL = {   # OSM way → (gable, wall colour from building:colour, roof levels, ornament)
    841892848: ('pediment', '#ddd4b4', 1.2, 'Markt 6, Löwen-Apotheke (Remarque-Friedenszentrum): classicist, sandstone dressings'),
    841892853: ('stepped', '#ddd0b4', 3, 'beige, the tall stepped gable with its pinnacle'),
    841892847: ('curved', '#d9d0b2', 2, 'yellow, a curved gable'),
    841892857: ('stepped', '#b39482', 3, 'coral'),
    841892858: ('stepped', '#ecebe3', 2, 'white'),
    841892846: ('curved', '#cb9f76', 2, 'orange'),
    841892855: ('stepped', '#c6b393', 2, 'tan'),
    841892852: ('plain', '#dccfae', 2, 'wheat'),
    841892854: ('hip', '#ecebe3', 3, 'white, hipped'),
    841892851: ('half', '#e8dcc0', 2, 'half-hipped'),
}


def route_dist(p):
    """Distance from p to the lap's line (routes/parks/osnabrueck.gpx) through the Altstadt."""
    best = 1e9
    for a, b in zip(ROUTE, ROUTE[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        best = min(best, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t))
    return best


def clip_route(ring, margin=5.0):
    """Cut a footprint back so that it keeps `margin` metres off the lap's line (the rider's tube is 4.1 m either side
    of it: anything inside is dropped from the mesh). Each nearby route segment clips the ring by its offset line."""
    ring = ccw(ring)
    c = centroid(ring)
    for a, b in zip(ROUTE, ROUTE[1:]):
        if min(route_seg_dist(p, a, b) for p in ring) > margin + .5: continue
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        side = 1 if (c[0] - a[0]) * nx + (c[1] - a[1]) * ny > 0 else -1
        f = lambda p: side * ((p[0] - a[0]) * nx + (p[1] - a[1]) * ny) - margin
        out = []
        for i in range(len(ring)):
            p, q = ring[i], ring[(i + 1) % len(ring)]
            fp, fq = f(p), f(q)
            if fp >= 0: out.append(p)
            if (fp >= 0) != (fq >= 0):
                t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        ring = [q for k, q in enumerate(out) if math.dist(q, out[k - 1]) > .05]
        if len(ring) < 3: return ring
    return ccw(ring)


def route_seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)


def giebel(way):
    gtype, col, rlev, note = GIEBEL[way['id']]
    tags = way['tags']
    ring = ccw(K.ring_local(FR, way['ring']))
    A_ = A(f"os_altstadt_giebel_{way['id'] % 1000}")
    if way['parts']:   # (the Löwen-Apotheke: its front part 841963201 is the house; the back part, a low copper-roofed wing)
        main = next(p for p in way['parts'] if p['id'] == 841963201)
        for p in way['parts']:
            if p['id'] != 841963201: mass(A_, K.ring_local(FR, p['ring']), {**p['tags'], 'height': 4.5, 'roof:height': 1.2}, '#d9c98a', COPPER_B, ALL)
        ring = ccw(K.ring_local(FR, main['ring']))
        if len(ring) > 4:
            c, ang, L, W_ = obb(ring); ca, sa = math.cos(ang), math.sin(ang)
            ring = ccw([(c[0] + ca * x - sa * y, c[1] + sa * x + ca * y) for x, y in ((-L / 2, -W_ / 2), (L / 2, -W_ / 2), (L / 2, W_ / 2), (-L / 2, W_ / 2))])
    if min(route_dist(p) for p in ring) < 5.0:   # (Markt 17 and 18 stand within the rider's tube's reach: their fronts kept 5 m off the line)
        ring = clip_route(ring, 5.0)
    # the front: the edge whose middle is nearest the lap's line across the square
    lens = [math.dist(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))]
    fr = min((i for i in range(len(ring)) if lens[i] >= .4 * max(lens)), key=lambda i: route_dist(lerp2(ring[i], ring[(i + 1) % len(ring)], .5)))
    a, b = ring[fr], ring[(fr + 1) % len(ring)]
    F = Frame(a, b)
    depth = max(abs((p[0] - a[0]) * F.n[0] + (p[1] - a[1]) * F.n[1]) for p in ring)
    lev = int(float(tags.get('building:levels', 3)))
    if way['id'] == 841892848: lev = 3
    EAV = 4.2 + (lev - 1) * 3.3
    RH = rlev * 2.9 if gtype != 'pediment' else 3.4
    walls(A_, ring, PLINTH, EAV, col, ALL, bands=0)
    Wd = F.L
    back_c = F.P(Wd / 2, 0, -depth / 2)[:2]
    ang_d = math.atan2(-F.n[1], -F.n[0])   # the ridge runs from the front to the back
    if gtype == 'hip':
        roof(A_, back_c, ang_d + math.pi / 2, Wd, depth, EAV, EAV + RH, TILE, None, ALL, kind='hip', hip=min(Wd, depth) / 2 - .5, ov=.4, ov_end=.4)
    else:
        roof(A_, back_c, ang_d, depth, Wd, EAV, EAV + RH, TILE if way['id'] % 2 else TILE2, col, ALL, kind='half' if gtype == 'half' else 'gable', hip=1.4, ov=.25 if gtype != 'pediment' else .1, ov_end=.0 if gtype in ('stepped', 'curved', 'plain') else .3)
    # the front gable (stepped, curved, plain, a classical pediment), standing a little proud of the roof
    if gtype in ('stepped', 'curved', 'plain', 'pediment'):
        if gtype == 'stepped':
            n = 4 if rlev < 3 else 5
            o = [(0, 0), (1, 0)]
            for k in range(n):   # each step: up, then in (right side, top-down later mirrored)
                t = 1 - .5 * k / n; z0 = RH * k / n; z1 = RH * (k + 1) / n
                o += [(t, z1 + .35), (1 - .5 * (k + 1) / n, z1 + .35)] if k < n - 1 else [(t, z1 + .35)]
            right = o[2:]
            left = [(1 - t, z) for t, z in right][::-1]
            outline = [(0, 0), (1, 0)] + right + [(.5, RH + .35)] + left
            outline = [outline[0], outline[1]] + [p for p in outline[2:] if p[0] != .5] + []
            outline = [(0, 0), (1, 0)] + right + left
        elif gtype == 'curved':
            pts = []
            for k in range(9):   # an S-curve each side (a Schweifgiebel), a small round top
                t = k / 8
                x = .5 + .5 * (1 - t) - .08 * math.sin(math.pi * 2 * t)
                pts.append((min(1, max(.5, x)) if k else 1, RH * t))
            right = pts[1:-1] + [(.58, RH), (.58, RH + .6)]
            left = [(1 - t, z) for t, z in right][::-1]
            outline = [(0, 0), (1, 0)] + right + [(.5, RH + .9)] + left
        elif gtype == 'plain':
            outline = [(0, 0), (1, 0), (.5, RH + .2)]
        else:
            outline = [(0, 0), (1, 0), (.5, RH)]
        gable_face(A_, F, 0, Wd, EAV, outline, col, .02, ALL)
        # its back face (the gable's own thickness, toward the roof) and the copings
        pts = [F.P(Wd * t, EAV + dz, -.3) for t, dz in outline]
        A_.fan(pts[::-1], col, NEAR)
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            if i == 0: continue
            p0, p1 = F.P(Wd * outline[i][0], EAV + outline[i][1], .02), F.P(Wd * outline[j][0], EAV + outline[j][1], .02)
            p2, p3 = F.P(Wd * outline[j][0], EAV + outline[j][1], -.3), F.P(Wd * outline[i][0], EAV + outline[i][1], -.3)
            A_.face([p0, p3, p2, p1], '#d7cbb2' if col != '#ecebe3' else '#cfc9bd', NEAR)
        if gtype == 'stepped':
            top = max(z for _, z in outline)
            lathe(A_, F.P(Wd / 2, 0, -.14)[:2], [(.18, 0), (.18, .9 if rlev < 3 else 2.2), (0, (1.4 if rlev < 3 else 3.0))], 6, '#d7cbb2', FINE, z=EAV + top)
        if gtype == 'pediment':   # the cornice and the oval window (photo)
            fbox(A_, F, -.25, Wd + .25, EAV - .35, EAV + .1, 0, .45, '#c9ab7a', NEAR)
            window(A_, F, Wd / 2, EAV + 1.0, 1.2, 1.0, 'oval', '#c9ab7a', GLASS, fw=.18, lv_flat=(1,), seg=6)
    # the front's windows: shop windows and a door below, three storeys over them, smaller ones in the gable
    n = max(2, int(round(Wd / 2.6)))
    dress = '#c9ab7a' if gtype == 'pediment' else '#d9d0bd'
    for k in range(n):
        sx = Wd * (k + .5) / n
        if k == n // 2 and n > 2: window(A_, F, sx, 0, 1.3, 2.7, 'rect', dress, '#3b3129', fw=.15, lv_flat=(1,))
        else:
            sw = min(1.9, Wd / n - .7)
            window(A_, F, sx, .45, sw, 2.4, 'rect', dress, SHOP_GLASS, fw=.12, lv_flat=(1,), mull=1)   # [pass 3] a shop's window: warm glass, not a black bay
            fbox(A_, F, sx - sw / 2 + .08, sx + sw / 2 - .08, 1.15, 1.5, .1, .13, SHOP_GOODS, NEAR)   # a lit display band: the goods on a shelf
            fbox(A_, F, sx - sw / 2 + .08, sx + sw / 2 - .08, 1.7, 1.78, .1, .13, jit(SHOP_GOODS, .1), NEAR)
        for f in range(1, lev):
            window(A_, F, sx, 4.2 + (f - 1) * 3.3 + .9, min(1.15, Wd / n - .9), 1.75, 'rect', dress, GLASS, fw=.14, lv_flat=(1,), mull=1, transom=1.2, mcol=FRAME_W)
    if gtype in ('stepped', 'curved', 'plain'):
        for r in range(int(rlev)):
            z = EAV + .7 + r * 2.9
            frac = 1 - (r + .6) / (rlev + .4)   # (the gable's width at this row)
            m = max(1, int(round(n * frac)))
            for k in range(m):
                sx = Wd / 2 + (k - (m - 1) / 2) * (Wd * frac / max(1, m))
                window(A_, F, sx, z, .9, 1.4, 'rect', dress, GLASS, fw=.12, lv_flat=(1,), mull=1, mcol=FRAME_W)
    fbox(A_, F, -.05, Wd + .05, 3.85, 4.05, 0, .15, dress, FINE)
    # [pass 2] string courses at the storey lines (a cove and a fillet), a cornice under the eaves, a zinc downpipe with its
    # brackets at the end away from the door, and a sandstone cap on each step of a stepped gable
    for f in range(1, lev):
        z = 4.2 + (f - 1) * 3.3 - .1
        fbox(A_, F, -.06, Wd + .06, z - .16, z - .02, 0, .1, dress, NEAR); fbox(A_, F, -.06, Wd + .06, z - .02, z + .04, 0, .06, dress, NEAR)
    if gtype != 'pediment': fbox(A_, F, -.22, Wd + .22, EAV - .34, EAV + .02, 0, .3, '#cfc6b2', NEAR)
    dpx = Wd - .3 if (n // 2 + .5) / n < .5 else .3
    fbox(A_, F, dpx - .05, dpx + .05, PLINTH + .8, EAV - .35, 0, .1, '#8a8e91', NEAR)
    zz = 1.4
    while zz < EAV - .8:
        fbox(A_, F, dpx - .08, dpx + .08, zz, zz + .06, 0, .13, '#8a8e91', NEAR); zz += 2.0
    if gtype == 'stepped':
        for i in range(2, len(outline)):
            j = (i + 1) % len(outline)
            if abs(outline[i][1] - outline[j][1]) < 1e-6 and outline[i][1] > 0:   # a tread: the step's top
                x0, x1 = sorted((outline[i][0], outline[j][0]))
                fbox(A_, F, Wd * x0 - .06, Wd * x1 + .06, EAV + outline[i][1], EAV + outline[i][1] + .12, -.3, .14, '#d7cbb2', NEAR)
    origin = F.P(Wd / 2, 0, 0)[:2]
    return A_, origin, ring


# ================================================================ the Marktbrunnen (an octagonal well head, a six-spoked wheel lid)
def brunnen():
    A_ = A('os_altstadt_brunnen')
    o = (0.0, 0.0)
    ph = math.pi / 8
    lathe(A_, o, [(2.4, -.3), (2.4, .04), (2.2, .08), (0, .08)], 16, COBBLE, ALL)                                  # the paved ring
    lathe(A_, o, [(1.32, -.2), (1.32, .55), (1.12, .55), (1.12, .3), (0, .3)], 8, BASALT, ALL, phase=ph)           # the stone curb
    for k in range(8):   # the bronze frame: posts and a rail
        a = ph + 2 * math.pi * k / 8
        box(A_, (math.cos(a) * 1.28, math.sin(a) * 1.28), a, .14, .14, .3, .98, BRONZE, NEAR)
    lathe(A_, o, [(1.36, .55), (1.36, .72), (1.26, .72), (1.26, .55)], 8, BRONZE, NEAR, phase=ph)
    lathe(A_, o, [(1.52, .98), (1.6, 1.12), (1.6, 1.32), (1.46, 1.38), (0, 1.38)], 8, BRONZE, ALL, phase=ph)        # the lid
    for k in range(6):   # the wheel's six openings (dark)
        a0 = 2 * math.pi * k / 6 + .12; a1 = 2 * math.pi * (k + 1) / 6 - .12
        A_.face([(math.cos(a0) * .3, math.sin(a0) * .3, 1.41), (math.cos(a0) * 1.25, math.sin(a0) * 1.25, 1.41),
                 (math.cos(a1) * 1.25, math.sin(a1) * 1.25, 1.41), (math.cos(a1) * .3, math.sin(a1) * .3, 1.41)], '#1f2421', NEAR)
    n = OSM['nodes']['marktbrunnen']
    p = FR(n['lat'], n['lon'])
    A_.shift(-p[0], -p[1])   # (built at the origin: shift so the common shift below lands it back at its node)
    return A_, p, poly(p, 2.4, 8)


# ================================================================ the Theater am Domhof (1909)
def theater():
    A_ = A('os_altstadt_theater')
    T = OSM['heroes']['theater'][0]
    parts = {p['id']: p for p in T['parts']}
    R = {pid: clip_route(K.ring_local(FR, p['ring']), 5.0) for pid, p in parts.items()}   # (Schwedenstraße: the later wings cut back off the lap's line)
    R = {pid: r for pid, r in R.items() if len(r) >= 3}
    modern = {685012330: BRICK, 685100201: BRICK, 685100202: BRICK, 685012322: TH_STONE2, 685012323: TH_STONE2, 685012324: TH_STONE2, 685012321: TH_STONE2, 685012327: TH_STONE2}
    for pid, wc in modern.items():
        if pid in R:
            t = dict(parts[pid]['tags'])
            mass(A_, R[pid], t, wc, COPPER_B if t.get('roof:material') == 'copper' else ('#55585a' if t.get('roof:material') == 'tar_paper' else TILE2), ALL)
    # the auditorium (685012328: 19 m, gabled across) and the stage house (685012329: 28 m, gabled across), the stage
    # house's gable rendered white with its oval window over the front (photo)
    # (OSM gives the auditorium 19 m; the photo shows its rendered gable rising well over the front's parapet: 26.5 m)
    for pid, ze, zr in ((685012328, 16.5, 26.5), (685012329, 22.0, 29.0)):
        r = R[pid]
        walls(A_, r, PLINTH, ze, TH_STONE if pid == 685012328 else RENDER, ALL, bands=0)
        c, ang, L, W_ = obb(r)
        ang += math.pi / 2; L, W_ = W_, L
        roof(A_, c, ang, L, W_, ze, zr, TILE, RENDER, ALL, ov=.4, ov_end=.3)
        if pid == 685012328:   # the gable over the front: its oval window and the stone pilasters framing it
            u = (math.cos(ang), math.sin(ang))
            e = 1 if math.dist((c[0] + u[0] * L / 2, c[1] + u[1] * L / 2), (79.6, -102.4)) < math.dist((c[0] - u[0] * L / 2, c[1] - u[1] * L / 2), (79.6, -102.4)) else -1
            g = (c[0] + u[0] * L / 2 * e, c[1] + u[1] * L / 2 * e); tng = (-u[1], u[0])
            Fg = Frame((g[0] - tng[0] * W_ / 2, g[1] - tng[1] * W_ / 2), (g[0] + tng[0] * W_ / 2, g[1] + tng[1] * W_ / 2))
            if Fg.n[0] * u[0] * e + Fg.n[1] * u[1] * e < 0: Fg = Frame((g[0] + tng[0] * W_ / 2, g[1] + tng[1] * W_ / 2), (g[0] - tng[0] * W_ / 2, g[1] - tng[1] * W_ / 2))
            window(A_, Fg, Fg.L / 2, ze + 3.2, 1.6, 2.5, 'oval', TH_STONE, GLASS, fw=.3, lv_flat=(1,), seg=7)
            for sx in (Fg.L / 2 - 2.8, Fg.L / 2 + 2.8): fbox(A_, Fg, sx - .45, sx + .45, ze - .5, ze + 4.2 - abs(sx - Fg.L / 2) * .4, 0, .25, TH_STONE, NEAR)
            fbox(A_, Fg, Fg.L / 2 - 3.25, Fg.L / 2 + 3.25, ze + 6.2, ze + 6.6, 0, .25, TH_STONE, NEAR)
    # --- the 1909 front (685012326): a stone front block with three great window bays over three doors, rounded wings,
    # corner towers with copper domes, a parapet with carved finials, steps across the front
    P0, P1 = (67.4, -111.2), (91.8, -93.5)
    F = Frame(P0, P1)
    if F.n[1] < 0: F = Frame(P0, P1, -1)   # (facing north-west, onto the Domhof)
    L = F.L
    H_ = 16.2
    ring = [F.P(6.6, 0, 1.4)[:2], F.P(23.5, 0, 1.4)[:2], F.P(23.5, 0, -6.2)[:2], F.P(6.6, 0, -6.2)[:2]]
    walls(A_, ring, PLINTH, H_, TH_STONE, ALL, bands=1.6, top=True)
    Fc = Frame(F.P(6.6, 0, 1.4)[:2], F.P(23.5, 0, 1.4)[:2]); Fc.n = F.n
    fbox(A_, Fc, -.3, Fc.L + .3, H_ - .7, H_, 0, .55, TH_STONE2, NEAR)                       # the cornice
    fbox(A_, Fc, -.1, Fc.L + .1, H_, H_ + 1.3, -.4, .1, TH_STONE, ALL)                        # the parapet
    fbox(A_, Fc, -.2, Fc.L + .2, 4.6, 5.1, 0, .35, TH_STONE2, NEAR)                           # the band over the doors
    bays_c = (2.8, 8.45, 14.1)                                                                # the three bays (photo)
    for sx in (0.0, 5.65, 11.25, 16.9):                                                       # pilasters between them
        fbox(A_, Fc, sx - .45, sx + .45, 1.2, H_ - .7, 0, .3, TH_STONE2, NEAR)
    for sx in bays_c:                                                                         # a door on the top step, a tall window bay over it
        window(A_, Fc, sx, 1.2, 1.9, 2.9, 'rect', FRAME_W, '#c9c6bd', fw=.12, fd=.08, lv_flat=(1,), mull=1, transom=2.2, mcol='#8d8b86')
        for dx in (-1.35, 0, 1.35):
            window(A_, Fc, sx + dx, 7.4, 1.0, 6.0, 'rect', FRAME_W, GLASS_T, fw=.1, fd=.06, lv_flat=(1,), transom=4.4, mcol=FRAME_W)
        disc(A_, Fc, sx, 6.2, .55, TH_STONE2, .18, 8, FINE)                                     # medallions over the doors
        fbox(A_, Fc, sx - 2.2, sx + 2.2, 13.9, 14.3, 0, .2, TH_STONE2, FINE)                    # the bays' carved heads
    for sx in (-.1, 5.65, 11.25, 17.0):                                                        # carved finials on the parapet
        lathe(A_, Fc.P(sx, 0, -.15)[:2], [(.55, 0), (.6, .4), (.45, .9), (.6, 1.4), (.3, 2.0), (0, 2.3)], 6, TH_STONE2, FINE, z=H_ + 1.3)
    # the rounded wings either side, a copper half-dome each, two rows of windows facing out
    for sw, sgn in ((4.4, -1), (L - 4.4, 1)):
        c = F.P(sw, 0, -1.6)[:2]
        lathe(A_, c, [(4.1, PLINTH), (4.1, 12.4), (4.35, 12.6), (4.35, 13.1), (3.9, 13.2)], 20, TH_STONE, ALL)
        lathe(A_, c, [(3.9, 13.2), (3.6, 14.6), (2.7, 15.8), (1.4, 16.5), (0, 16.7)], 20, COPPER_B, ALL)
        for a_deg in (-50, -20, 20, 50):
            a = math.atan2(F.n[1], F.n[0]) + math.radians(a_deg) + sgn * math.radians(15)
            p = (c[0] + math.cos(a) * 4.1, c[1] + math.sin(a) * 4.1)
            Fw = Frame((p[0] - math.sin(a) * .01, p[1] + math.cos(a) * .01), (p[0] + math.sin(a) * .01, p[1] - math.cos(a) * .01))
            if Fw.n[0] * math.cos(a) + Fw.n[1] * math.sin(a) < 0: Fw = Frame((p[0] + math.sin(a) * .01, p[1] - math.cos(a) * .01), (p[0] - math.sin(a) * .01, p[1] + math.cos(a) * .01))
            window(A_, Fw, .01, 4.6, .95, 1.9, 'rect', FRAME_W, GLASS_T, fw=.1, fd=.05, lv_flat=(1,), transom=1.3, mcol=FRAME_W)
            window(A_, Fw, .01, 8.6, .95, 1.9, 'rect', FRAME_W, GLASS_T, fw=.1, fd=.05, lv_flat=(1,), transom=1.3, mcol=FRAME_W)
        a = math.atan2(F.n[1], F.n[0])
        p = (c[0] + math.cos(a) * 4.05, c[1] + math.sin(a) * 4.05)
        Fd = Frame((p[0] - math.sin(a), p[1] + math.cos(a)), (p[0] + math.sin(a), p[1] - math.cos(a)))
        if Fd.n[0] * math.cos(a) + Fd.n[1] * math.sin(a) < 0: Fd = Frame((p[0] + math.sin(a), p[1] - math.cos(a)), (p[0] - math.sin(a), p[1] + math.cos(a)))
        window(A_, Fd, 1.0, 1.2, 1.6, 2.6, 'rect', FRAME_W, '#c9c6bd', fw=.1, fd=.05, lv_flat=(1,), mull=1, mcol='#8d8b86')
        fbox(A_, Fd, -.1, 2.1, 3.9, 4.15, 0, .9, COPPER_B, NEAR)   # the little copper canopy over the side door
    # the corner towers behind the wings, their copper domes (photo: left, over the brick wing)
    for sx in (1.6, L - 1.6):
        c = F.P(sx, 0, -5.4)[:2]
        box(A_, c, math.atan2(F.t[1], F.t[0]), 5.6, 5.0, PLINTH, 16.6, TH_STONE, ALL)
        lathe(A_, c, [(3.3, 16.6), (3.0, 17.8), (2.2, 18.9), (1.1, 19.6), (0, 19.8)], 16, COPPER_B, ALL, phase=math.pi / 4)
        Ft = Frame(F.P(sx - 2.8, 0, -2.9)[:2], F.P(sx + 2.8, 0, -2.9)[:2]); Ft.n = F.n
        lathe(A_, F.P(sx, 0, -2.7)[:2], [(.7, 0), (.75, .5), (.55, 1.2), (.75, 1.9), (.35, 2.6), (0, 3.0)], 6, TH_STONE2, FINE, z=16.6)
        window(A_, Ft, 2.8, 13.3, .8, .8, 'oval', TH_STONE2, GLASS, fw=.12, lv_flat=(1,), seg=6)
    # the steps across the front (the photo's long flight, people sitting on it)
    for k in range(5):
        fbox(A_, F, 5.6 - k * .25, L - 5.6 + k * .25, PLINTH, 1.2 - k * .24, 1.4 + k * .5, 1.9 + k * .5, '#b6ad99' if k % 2 else '#aca38f', ALL)
    origin = F.P(L / 2, 0, 0)[:2]
    return A_, origin, clip_route(K.ring_local(FR, T['ring']), 5.0)


# ================================================================ build, export
def main():
    K.reset(1648)
    built = {}
    built['dom'] = dom()
    built['marien'] = marien()
    built['rathaus'] = rathaus()
    built['brunnen'] = brunnen()
    built['theater'] = theater()
    for w in OSM['heroes']['giebel']:
        built[f"giebel_{w['id'] % 1000}"] = giebel(w)
    assets, anchors = {}, {}
    for key, (A_, origin, plan) in built.items():
        A_.shift(origin[0], origin[1])
        lvl = A_.objs()
        assets[A_.name] = tuple(lvl)
        lat, lon = to_latlon(*origin)
        anchors[A_.name] = {'lat': lat, 'lon': lon, 'plan': [[round(p[0] - origin[0], 2), round(p[1] - origin[1], 2)] for p in plan],
                            'tris': [M.tris() for M in A_.m]}
    stats = K.export_lods('models/osnabrueck/altstadt.json', assets, scale=50,
                          note='Osnabrück Altstadt heroes (tools/blender/osnabrueck/altstadt.py): Dom St. Peter, St. Marien, the Rathaus, the Marktplatz houses, the Marktbrunnen, the Theater am Domhof. Footprints © OpenStreetMap contributors (ODbL).')
    # the anchors and plans for the hero code (js/world/toolbox/landmarks/osnabrueck/altstadt.js): where each model stands
    # and the outline it replaces (metres east, north of its anchor)
    js = ['// Generated by tools/blender/osnabrueck/altstadt.py — do not edit. Each Altstadt kit model: its anchor (the kit\'s',
          '// origin, its foot) and the outline it replaces in the city data (metres east, north of the anchor; OSM footprints).',
          'export const ALTSTADT = {']
    for n, a in anchors.items():
        js.append(f"  {n}: {{ lat: {a['lat']}, lon: {a['lon']}, plan: {json.dumps(a['plan'], separators=(',', ':'))} }},")
    js.append('};')
    open(os.path.join(K.ROOT, 'js', 'world', 'toolbox', 'city', 'osnabrueck', 'altstadt-plans.js'), 'w').write('\n'.join(js) + '\n')
    # [pass 2] the relief panels' wall frames, in each asset's own coordinates (relief_bake.py reads them)
    org = {A_.name: o for (A_, o, _p) in built.values()}
    fr = []
    for R in RELIEF:
        o = org[R['asset']]
        fr.append({'id': R['id'], 'asset': R['asset'], 'o': [round(R['o'][0] - o[0], 3), round(R['o'][1] - o[1], 3)], 't': [round(R['t'][0], 5), round(R['t'][1], 5)],
                   'n': [round(R['n'][0], 5), round(R['n'][1], 5)], 'L': round(R['L'], 3)})
    json.dump(fr, open(os.path.join(K.ROOT, 'tools', 'blender', 'osnabrueck', 'relief_frames.json'), 'w'), indent=1)
    tot = [sum(v for k, v in stats.items() if (k.endswith(f'-lod{i}') if i else '-lod' not in k)) for i in range(3)]
    print('  totals by LOD:', tot)
    for n, a in anchors.items(): print(f"  {n}: {a['lat']}, {a['lon']}  tris {a['tris']}")


if __name__ == "__main__": main()
