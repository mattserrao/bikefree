"""Osnabrück · schoeller — work package F (docs/osnabrueck/AGENTS.md, docs/osnabrueck/REFERENCES.md "Felix Schoeller and
the east loop"): the Felix Schoeller works at Burg Gretesch and the Gretescher Steine (models/osnabrueck/schoeller.json,
three authored LODs each), placed by js/world/toolbox/landmarks/osnabrueck/schoeller.js from schoeller-plans.js (written here).

  the mill        the OSM outlines of the works (ways 131922721, 131922726, 131922725, 131922720, 802399052, 131922722-724)
                  as blocks of their own heights and claddings, read off the aerials: the white high-bay store (28 m, flat
                  roof with roof lights), the long paper-machine halls (18 m, raised vent monitors), the long finishing
                  hall to the south (13 m, green-grey roof), the older white-rendered blocks along Burg Gretesch round the
                  chimney (rows of windows), the grey stone range north-west of the tower with its hedge (the 2024 visit
                  photo), the low range round the tower's foot, the boiler house and its white flue stack, the silo group
                  at the north-west yard (8 cylinders)
  the yard        on the spur OSM 291802342: two rust-brown wagons (Esri z19) and the works' green fireless locomotive
                  "Lok Nr 1" (careers.felix-schoeller.com)
  the chimney     OSM node 3152695261: red-brown brick, tapering, the light band and cap at the top and the gallery ring
                  two thirds up (the 2024 visit photo; the aerials). 60 m (the oblique aerial against the 4-storey wing)
  the tower       the windmill tower on the works ground, the tower in the company's and the old Gretesch arms
                  (de.wikipedia "Darum-Gretesch-Lüstringen"): a tapering round tower of grey rubble stone, small square
                  windows, a cornice and the dark green lantern with its dome and rod (the 2024 visit photo; the Esri
                  aerial shows its round top at 52.274923, 8.119460)
  the offices     Burg Gretesch 1: the curved four-storey wing round the lawn (white panels, ribbon windows, the ground
                  floor set back on columns), the tower block at the lawn's south corner, the straight four-storey wing
                  (felix-schoeller.com's "Verwaltung" photo; the aerials; OSM 131922721's outline)
  the gate        the gatehouse (OSM 131923370: the hipped tile roof and its flat wing), the barriers, the round planter
                  with its three clipped box balls and the plain red sign panel at the gate's wedge (no logo), the works
                  fire station (Werkfeuerwehr, OSM node 1912121710 / way 184212364)
  the lawn        the Schoeller lawn (OSM leisure=park 309936990): the works lane down its east side with granite kerbs,
                  the cross path lined with clipped box balls, the narrow diagonal path, the four gravel circles with
                  their box balls, the lawn's trees (the Esri World Imagery z19-z20 aerials)
  the Steine      the Gretescher Steine (OSM node 56979170; Sprockhoff 920): a passage grave 10 × 2.5 m, south-west to
                  north-east, its north-east end lost (de.wikipedia "Gretescher Steine"): the south-west capstone still on
                  its two uprights, the others slid and tilted along the chamber, buff sandstone erratics with moss
                  (Wikimedia Commons "20180717 Gretescher Steine 1-9", "Gretescher steine 10")

The flagpoles: none shows on any photo or aerial found (Esri z20 at 9 cm, two dates; the Wikimedia oblique aerial;
the company's site photos); they stand where the owner places them, on the lawn in front of the offices and the mill
tower (flags()). Burg Gretesch itself (the moated castle, 13th-15th c.) was levelled; nothing stands to model
(EBIDAT 5867).

    $BLENDER_PY tools/blender/osnabrueck/schoeller.py
"""
import json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
from altstadt import A, ALL, NEAR, FINE, Frame, walls, cap, box, fbox, lathe, roof, pyramid, ccw, poly, centroid, edge_frames, shade, jit

HERE = os.path.dirname(os.path.abspath(__file__))
rnd = random.Random(1895)

# ---------------------------------------------------------------- the frame: metres east / north of (52.27, 8.112)
LAT0, LON0 = 52.27, 8.112
KX = 111320.0 * math.cos(math.radians(52.2745)); KY = 111320.0
to_ll = lambda x, y: (round(LAT0 + y / KY, 7), round(LON0 + x / KX, 7))
# the mill's own grid (its halls are all square to it): u along 29.5° (east-north-east), v along 119.5°, from (345, 633)
TH = math.radians(29.5); UX, UY = math.cos(TH), math.sin(TH)
G0 = (345.0, 633.0)
def g(u, v): return (G0[0] + u * UX - v * UY, G0[1] + u * UY + v * UX)
def grect(u0, u1, v0, v1): return [g(u0, v0), g(u1, v0), g(u1, v1), g(u0, v1)]

OSM = json.load(open(os.path.join(HERE, 'schoeller_osm.json')))
KIT_TREES = []   # [v4] (lat, lon, height m): the trees the town's tree engine grows (the lawn, the Steine's wood)
STEINE_LL = (52.2703195, 8.1181973)   # the Gretescher Steine's anchor
def _route():
    import re
    t = open(os.path.join(K.ROOT, 'routes', 'parks', 'osnabrueck.gpx')).read()
    pts = [((float(b) - LON0) * KX, (float(a) - LAT0) * KY) for a, b in re.findall(r'lat="([\d.]+)"\s+lon="([\d.]+)"', t)]
    return [p for p in pts if 100 < p[0] < 700 and 50 < p[1] < 800]
ROUTE = _route()
_RD = []
for _a, _b in zip(ROUTE, ROUTE[1:]):
    _n = max(1, int(math.dist(_a, _b) / 1.5)); _RD += [(_a[0] + (_b[0] - _a[0]) * k / _n, _a[1] + (_b[1] - _a[1]) * k / _n) for k in range(_n)]
def route_d(p): return min(math.dist(p, q) for q in _RD)
CLEAR = 5.2   # the ride's road and its tube (js/world/toolbox/city/landscape.js inRouteTube: road half-width + .6 m)
def clear(ring):
    """An outline's corners pushed back from the ride's road (where the works road runs along the buildings' fronts, the
    ride's 6 m road is wider than it), its edges split so no stretch runs inside CLEAR."""
    dense = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; n = max(1, int(math.dist(a, b) / 4))
        dense += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    out = []
    for p in dense:
        q = min(_RD, key=lambda q: math.dist(p, q)); d = math.dist(p, q)
        if d < CLEAR:
            ux, uy = (p[0] - q[0]) / (d or 1), (p[1] - q[1]) / (d or 1)
            p = (q[0] + ux * CLEAR, q[1] + uy * CLEAR)
        out.append(p)
    return out   # (the outlines, local metres: schoeller_osm.py)



def _sd(p):
    """The signed distance from the ride's line (left of its travel +), its nearest sample's index."""
    i = min(range(len(_RD)), key=lambda k: math.dist(p, _RD[k]))
    a = _RD[max(0, i - 1)]; b = _RD[min(len(_RD) - 1, i + 1)]
    tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1
    return math.copysign(math.dist(p, _RD[i]), tx * (p[1] - _RD[i][1]) - ty * (p[0] - _RD[i][0])), i


def _off(i, side, d):
    a = _RD[max(0, i - 1)]; b = _RD[min(len(_RD) - 1, i + 1)]
    tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) or 1
    return (_RD[i][0] - ty / L * side * d, _RD[i][1] + tx / L * side * d)


def split_route(ring, gap=CLEAR + .15):
    """An outline the ride passes through (the works road runs through OSM 131922721's yard): cut into the parts either
    side of the ride's road, each closed along the road's edge gap m from its line. Outlines clear of it come back whole
    (then clear() as usual)."""
    dense = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]; n = max(1, int(math.dist(a, b) / 1.0))
        dense += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    info = [_sd(p) for p in dense]
    if all(abs(d) >= gap for d, _ in info): return [clear(ring)]
    if all(abs(d) >= gap or d * info[0][0] > 0 for d, _ in info) and False: pass
    keep = [abs(d) >= gap for d, _ in info]
    if not any(keep): return []
    n = len(dense); s0 = keep.index(False)
    runs = []; cur = None   # runs of kept points in ring order, starting after a dropped point
    for k in range(1, n + 1):
        j = (s0 + k) % n
        if keep[j]:
            if cur is None: cur = {'pts': [], 'side': 1 if info[j][0] > 0 else -1, 'i0': info[j][1]}
            cur['pts'].append(dense[j]); cur['i1'] = info[j][1]
        elif cur is not None: runs.append(cur); cur = None
    if cur is not None: runs.append(cur)
    out = []
    for side in (1, -1):
        rs = [r for r in runs if r['side'] == side]
        if not rs: continue
        ringp = []
        for k, r in enumerate(rs):
            ringp += r['pts']
            nxt = rs[(k + 1) % len(rs)]
            i, j = r['i1'], nxt['i0']; st = 2 if j > i else -2
            ringp += [_off(q, side, gap) for q in range(i, j, st)] + [_off(j, side, gap)]
        A2 = sum(ringp[k][0] * ringp[k - 1][1] - ringp[k - 1][0] * ringp[k][1] for k in range(len(ringp))) / 2
        if abs(A2) > 20: out.append(clear(simplify(ringp, 1.0)))
    return out



def simplify(ring, deg=2.0):
    """An outline with its corners of less than deg degrees dropped (clear() splits every edge into ~4 m pieces)."""
    out = list(ring); changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            t1 = math.atan2(b[1] - a[1], b[0] - a[0]); t2 = math.atan2(c[1] - b[1], c[0] - b[0])
            if abs((t2 - t1 + math.pi) % (2 * math.pi) - math.pi) < math.radians(deg):
                out.pop(i); changed = True; break
    return out


def ginv(p):
    """A point's (u, v) on the mill's grid."""
    dx, dy = p[0] - G0[0], p[1] - G0[1]
    return (dx * UX + dy * UY, -dx * UY + dy * UX)


def clip_grid(ring, u0, u1, v0, v1):
    """An outline cut to the mill-grid rectangle u0..u1 × v0..v1 (Sutherland-Hodgman: the rectangle is convex), its
    near-repeated corners dropped."""
    out = [ginv(p) for p in ring]
    for axis, lim, keep_lo in ((0, u0, False), (0, u1, True), (1, v0, False), (1, v1, True)):
        inside = (lambda q: q[axis] <= lim + 1e-9) if keep_lo else (lambda q: q[axis] >= lim - 1e-9)
        src, out = out, []
        for i in range(len(src)):
            a, b = src[i - 1], src[i]
            if inside(b):
                if not inside(a): t = (lim - a[axis]) / (b[axis] - a[axis]); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                out.append(b)
            elif inside(a):
                t = (lim - a[axis]) / (b[axis] - a[axis]); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        if not out: return []
    ded = []
    for q in out:
        if not ded or math.dist(q, ded[-1]) > .05: ded.append(q)
    if len(ded) > 1 and math.dist(ded[0], ded[-1]) < .05: ded.pop()
    return [g(u, v) for u, v in ded]


def walls_where(A_, ring, z0, z1, col, keep, lv=ALL):
    """walls() for the edges keep(a, b) accepts (the cut edges of an outline split in two heights: inner faces left out)."""
    ring = ccw(ring)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        if keep(a, b): A_.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], col, lv)

# ---------------------------------------------------------------- colours (from the photographs and aerials)
CLAD_W = '#e4e6e3'; CLAD_W2 = '#d3d6d4'; CLAD_G = '#b7bcbd'; CLAD_G2 = '#a3a9ab'; ROOF = '#5f6466'; ROOF2 = '#6c7174'
ROOF_LT = '#8d9295'; ROOF_GREEN = '#5d6a5d'; SKY = '#c9ced0'; RENDER_W = '#e2ded3'; RENDER_W2 = '#d4cfc3'; GLASS = '#46525c'
GLASS_B = '#3d4c58'; PANEL = '#eceeed'; BRICK = '#8a4a39'; BRICK2 = '#7c4233'; CONCRETE = '#c7c2b6'; STONE = '#aea596'
STONE2 = '#9c9384'; LANTERN = '#3d5a53'; TILE = '#8f4a36'; TILE_BR = '#6d5a4d'; DARK = '#2b2e31'; STEEL = '#9aa1a4'
GRASS_EDGE = '#9a968c'; GRAVEL = '#cfc8b8'; BOX = '#3f5f34'; BOX2 = '#4a6b3a'; ASPH = '#55585a'; SETT = '#8f8c86'
RED = '#b3202a'; WHITE = '#f1f0ec'; BARK = '#5a4a3c'; SLATE_D = '#4a4e52'
SAND = '#a59c82'; SAND2 = '#958c73'; MOSS = '#7d8858'; EARTH = '#6e5e48'
LEAF = ['#c8862f', '#d9a63a', '#a9682c', '#8f8a3a', '#b9562a', '#d1b04a']


def piece(name):
    return A(f'os_schoeller_{name}')


def prism(A_, ring, z0, z1, wall, roofc, lv=ALL):
    walls(A_, ring, z0, z1, wall, lv)
    cap(A_, ring, z1, roofc, lv)


def bands(A_, ring, z0, z1, every, h, col, lv=NEAR, d=.06, minlen=6):
    """Ribbon windows (or cladding bands): a strip h tall every `every` m up each wall, just proud of it."""
    ring = ccw(ring)
    for F in edge_frames(ring):
        if F.L < minlen: continue
        z = z0
        while z + h <= z1 - .4:
            A_.face([F.P(.6, z, d), F.P(F.L - .6, z, d), F.P(F.L - .6, z + h, d), F.P(.6, z + h, d)], col, lv)
            z += every


def windows(A_, ring, z0, z1, every, w, h, step, col, lv=FINE, d=.06, minlen=6, keep=None):
    """Punched windows: w × h every `step` m along each wall, a row every `every` m up (keep(a, b): only the walls from
    a to b it passes — [v4] not the inner steps of the works' main block)."""
    ring = ccw(ring)
    for F in edge_frames(ring):
        if F.L < minlen: continue
        if keep and not keep(F.P(0, 0, 0)[:2], F.P(F.L, 0, 0)[:2]): continue
        n = int((F.L - 1.5) // step)
        if n < 1: continue
        s0 = (F.L - (n - 1) * step) / 2
        z = z0
        while z + h <= z1 - .6:
            for k in range(n):
                s = s0 + k * step
                A_.face([F.P(s - w / 2, z, d), F.P(s + w / 2, z, d), F.P(s + w / 2, z + h, d), F.P(s - w / 2, z + h, d)], col, lv)
            z += every


def parapet(A_, ring, z, h, col, lv=NEAR):
    """A roof's edge raised: the outer face only (the cap sits at z)."""
    walls(A_, ring, z, z + h, col, lv)


def rooflights(A_, ring, z, rows, col, lv=NEAR, size=2.0, gap=9.0):
    """Roof-light domes in rows across a flat roof (the white squares on the aerials), square to the mill grid."""
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    for p in rows:
        box(A_, p, TH, size, size, z, z + .5, col, lv)


def grid_points(u0, u1, v0, v1, du, dv):
    out = []
    u = u0
    while u <= u1 + 1e-6:
        v = v0
        while v <= v1 + 1e-6: out.append(g(u, v)); v += dv
        u += du
    return out


def tree(A_, c, h, crown, cols, lv=ALL, seed=0):
    """A broadleaf tree: the trunk and a crown of clustered lumps (autumn colours)."""
    r = random.Random(seed)
    lathe(A_, c, [(.35 * h / 14, 0), (.25 * h / 14, h * .45), (.12, h * .62)], 6, BARK, lv)
    lumps = [(0, 0, h * .66, crown)] + [(r.uniform(-.6, .6) * crown, r.uniform(-.6, .6) * crown, h * r.uniform(.5, .75), crown * r.uniform(.55, .75)) for _ in range(4)]
    for k, (dx, dy, z, rr) in enumerate(lumps):
        col = cols[k % len(cols)]
        for lvl, seg in ((0, 8), (1, 6), (2, 5)):
            if lvl not in lv or (lvl == 2 and k > 1): continue
            prof = [(0, -rr * .8), (rr * .75, -rr * .45), (rr, 0), (rr * .8, rr * .45), (0, rr * .85)]
            lathe(A_, (c[0] + dx, c[1] + dy), prof, seg, col, (lvl,), z=z, phase=k)


def boxball(A_, c, r, lv=NEAR, z=0.0):
    col = BOX if rnd.random() < .5 else BOX2
    lathe(A_, c, [(r * .6, z), (r, z + r * .55), (r * .85, z + r * 1.25), (0, z + r * 1.6)], 7, col, lv)


def disc(A_, c, r, z, col, seg=20, lv=NEAR):
    A_.fan([(c[0] + r * math.cos(2 * math.pi * k / seg), c[1] + r * math.sin(2 * math.pi * k / seg), z) for k in range(seg)], col, lv)


def strip(A_, a, b, w, z, col, lv=NEAR):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w / 2, dx / L * w / 2
    A_.face([(a[0] + nx, a[1] + ny, z), (a[0] - nx, a[1] - ny, z), (b[0] - nx, b[1] - ny, z), (b[0] + nx, b[1] + ny, z)][::-1], col, lv)


BASE = -1.15   # every building's walls run this far below its foot (each piece sits on the lowest ground under it)


# ---------------------------------------------------------------- the mill
def store():
    """The high-bay store: white profiled cladding, 28 m, flat dark roof with rows of roof lights."""
    A_ = piece('store'); r = grect(-.8, 113.4, 3.8, 59.2); H = 28
    prism(A_, r, BASE, H, CLAD_W, ROOF)
    parapet(A_, r, H, .8, CLAD_W2)
    bands(A_, r, 2.0, H, 6.5, .35, CLAD_W2, NEAR, minlen=20)      # the cladding's joints
    rooflights(A_, r, H, grid_points(8, 104, 9, 54, 12, 9), SKY, NEAR)
    for u in (20, 52, 84):   # loading doors on the north-west side (the yard)
        a, b = g(u, 59.25), g(u + 5, 59.25)
        A_.face([(b[0], b[1], 0), (a[0], a[1], 0), (a[0], a[1], 5.5), (b[0], b[1], 5.5)], CLAD_G2, NEAR)
    annex = grect(-10.7, 39.6, 59.2, 93.4)
    prism(A_, annex, BASE, 12, CLAD_G, ROOF2)
    bands(A_, annex, 3, 12, 4, .9, GLASS, FINE, minlen=10)
    return A_, annex + r


def silos():
    """The silo group in the north-west yard: two rows of four steel silos with conical tops (the oblique aerial)."""
    A_ = piece('silos'); pts = []
    for u in (-50, -43.5, -37, -30.5):
        for v in (85.5, 92):
            c = g(u, v); pts.append(c)
            lathe(A_, c, [(2.9, BASE), (2.9, 22), (2.9, 22.4), (.6, 24.2), (0, 24.3)], 12, CLAD_G, ALL)
            lathe(A_, c, [(3.0, 7), (3.0, 7.3)], 12, STEEL, FINE)
    box(A_, g(-40, 89), TH, 26, 1.2, 24, 25, STEEL, NEAR)   # the conveyor bridge over them
    return A_, [g(-54, 82), g(-26.5, 82), g(-26.5, 96), g(-54, 96)]


def pm_halls():
    """The paper-machine halls (OSM 131922726): 18 m, light grey cladding, two long raised vent monitors (the steam)."""
    A_ = piece('pmhall'); r = OSM['131922726']; H = 18
    prism(A_, r, BASE, H, CLAD_G, ROOF_LT)
    parapet(A_, r, H, .7, CLAD_G2)
    bands(A_, r, 6.5, H, 5.5, 1.1, GLASS_B, NEAR, minlen=15)
    for u in (-72, -25):
        box(A_, g(u, -180), TH, 7, 190, H, H + 3.2, CLAD_W2, ALL)
        box(A_, g(u, -180), TH, 8, 191, H + 3.2, H + 3.6, ROOF, ALL)
        for v in range(-260, -95, 22): lathe(A_, g(u + 5.5, v), [(1.1, H), (1.1, H + 4.5), (1.4, H + 4.6), (0, H + 5)], 8, STEEL, FINE)
    return A_, r


def long_hall():
    """The long finishing hall to the south (OSM 131922725): 13 m, its green-grey roof with roof lights."""
    A_ = piece('longhall'); r = clear(OSM['131922725']); H = 13
    prism(A_, r, BASE, H, CLAD_W2, ROOF_GREEN)
    parapet(A_, r, H, .6, CLAD_G)
    bands(A_, r, 2.5, H, 5, .5, CLAD_G, NEAR, minlen=15)
    rooflights(A_, r, H, grid_points(-40, -10, -480, -290, 10, 16), SKY, NEAR, size=1.6)
    # the cladding's rhythm on its long walls: a pilaster every 7.5 m, a downpipe every 30 m, and the dark green-grey
    # roof edge (the roof's colour on the aerials) as a fascia over the parapet
    for F in edge_frames(ccw(simplify(r))):
        if F.L < 15: continue
        n = int(F.L // 7.5)
        for k in range(1, n):
            s_ = F.L * k / n
            fbox(A_, F, s_ - .2, s_ + .2, 0, H, 0, .22, CLAD_G, NEAR, top=False)
            if k % 4 == 2: fbox(A_, F, s_ + .8, s_ + .95, 0, H, .05, .2, '#7d8487', NEAR, top=False)
        A_.face([F.P(0, H - .2, .05), F.P(F.L, H - .2, .05), F.P(F.L, H + .6, .05), F.P(0, H + .6, .05)], '#66705f', NEAR)
    return A_, r


LOW = (50, 140, -165, -91)   # the mill grid's u0, u1, v0, v1 of the low range round the mill tower (main_block)
STONE_R = '#918d85'; STONE_R2 = '#98948b'; COPING = '#b2ada3'   # the grey rubble stone of the range by the tower (APA09516)


def _cut_line(a, b, tol=1e-3):
    """Which of LOW's four lines the edge a-b lies on: (axis, value), or None."""
    pa, pb = ginv(a), ginv(b)
    for axis, lim in ((0, LOW[0]), (0, LOW[1]), (1, LOW[2]), (1, LOW[3])):
        if abs(pa[axis] - lim) < tol and abs(pb[axis] - lim) < tol: return axis, lim
    return None


def coursed(A_, ring, z0, z1, col, col2, lv=FINE, every=.85):
    """Rubble-stone walls: courses every ~0.85 m a shade apart (lod0); one plain face each on the other levels."""
    ring = ccw(ring)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        z = z0; k = 0
        while z < z1 - 1e-6:
            zz = min(z1, z + every)
            A_.face([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], zz), (a[0], a[1], zz)], jit(col if k % 2 else col2, .015), lv)
            z = zz; k += 1
    walls(A_, ring, z0, z1, col, tuple(l for l in ALL if l not in lv))


def framed_windows(A_, ring, z0, z1, every, w, h, step, col, frame, lv=FINE, minlen=6, skip=None):
    """windows() with a stone surround (a lighter quad behind each), and none on the edges skip(a, b) names."""
    ring = ccw(ring)
    for F in edge_frames(ring):
        if F.L < minlen or (skip and skip(F)): continue
        n = int((F.L - 1.5) // step)
        if n < 1: continue
        s0 = (F.L - (n - 1) * step) / 2
        z = z0
        while z + h <= z1 - .6:
            for k in range(n):
                s = s0 + k * step
                A_.face([F.P(s - w / 2 - .18, z - .18, .03), F.P(s + w / 2 + .18, z - .18, .03), F.P(s + w / 2 + .18, z + h + .18, .03), F.P(s - w / 2 - .18, z + h + .18, .03)], frame, lv)
                A_.face([F.P(s - w / 2, z, .06), F.P(s + w / 2, z, .06), F.P(s + w / 2, z + h, .06), F.P(s - w / 2, z + h, .06)], col, lv)
            z += every


def main_block():
    """The rest of the works (OSM 131922721): the north-west wing, the central halls and the older white blocks by Burg
    Gretesch, round the chimney and the tower. Returns [(piece, plan, extra outlines)]."""
    parts = split_route(OSM['131922721']); r = max(parts, key=len)
    # The outline's own mass (the low parts and courts) is two heights: one storey (4.5 m) round the mill tower and
    # under the grey stone range north-west of it (the 2012 oblique aerial: 1-2 storey flat roofs there, the lane
    # ending at a low flat block by the tower), two storeys (9 m) elsewhere. Cut along the mill grid (LOW).
    A_ = piece('mill'); out = []
    u0, u1, v0, v1 = LOW; BIG = 1e4
    lows = [q for q in (clip_grid(pr, u0, u1, v0, v1) for pr in parts) if q]
    for low in lows:
        cap(A_, low, 4.5, ROOF2)
        walls_where(A_, low, BASE, 4.5, RENDER_W2, lambda a, b: not _cut_line(a, b))
        walls_where(A_, low, 4.5, 4.95, CONCRETE, lambda a, b: not _cut_line(a, b), NEAR)
        # [v4] its outer walls' windows (the 2012 oblique aerial: the works' low ranges have rows of small windows; the
        # long blank faces along the ride at 15.3 km read as cuts)
        windows(A_, low, 1.2, 4.5, 3.4, 1.4, 1.5, 3.2, GLASS, FINE, keep=lambda a, b: not _cut_line(a, b))
    for pr, rect in [(pr, rect) for pr in parts for rect in ((-BIG, u0, -BIG, BIG), (u1, BIG, -BIG, BIG), (u0, u1, -BIG, v0), (u0, u1, v1, BIG))]:
        part = clip_grid(pr, *rect)
        if not part: continue
        cap(A_, part, 9, ROOF2)
        walls_where(A_, part, BASE, 9, CLAD_G, lambda a, b: not _cut_line(a, b))
        windows(A_, part, 1.4, 9, 3.6, 1.3, 1.6, 3.4, GLASS, FINE, keep=lambda a, b: not _cut_line(a, b))   # [v4] two storeys of windows
        windows(A_, part, 1.4, 9, 3.6, 1.3, 1.6, 6.8, GLASS, (1,), keep=lambda a, b: not _cut_line(a, b))   # (every other one further off)
        ring = ccw(part)
        for i in range(len(ring)):   # the step down to the low range: the 9 m walls along LOW's edges, 4.5 → 9 m
            a, b = ring[i], ring[(i + 1) % len(ring)]; cl = _cut_line(a, b)
            if not cl: continue
            axis, _ = cl; o = 1 - axis; lo, hi = (v0, v1) if axis == 0 else (u0, u1)
            pa, pb = ginv(a), ginv(b)
            ta = (max(lo, min(hi, pa[o])) - pa[o]) / ((pb[o] - pa[o]) or 1); tb = (max(lo, min(hi, pb[o])) - pa[o]) / ((pb[o] - pa[o]) or 1)
            if abs(tb - ta) * abs(pb[o] - pa[o]) < .1: continue
            q0 = (a[0] + (b[0] - a[0]) * ta, a[1] + (b[1] - a[1]) * ta); q1 = (a[0] + (b[0] - a[0]) * tb, a[1] + (b[1] - a[1]) * tb)
            A_.face([(q0[0], q0[1], 4.5), (q1[0], q1[1], 4.5), (q1[0], q1[1], 9), (q0[0], q0[1], 9)], CLAD_G)
    out.append((A_, r, [q for q in parts if q is not r]))
    blocks = [
        (grect(-161.6, -12, -73, 79.7), 15, CLAD_G, ROOF2, 'clad'),           # the north-west wing
        (grect(-140, -95, -40, 30), 21, CLAD_G2, ROOF, 'clad'),                # its stock preparation block (the taller dark roof)
        (grect(-46, 2, -205, -76), 17, CLAD_G, ROOF_LT, 'clad'),               # the central hall beside the machine halls
        (grect(2, 50, -205, -92), 14, CLAD_W2, ROOF2, 'clad'),
        None,                                                                  # (mill5: the stone range, below)
        (grect(50, 94, -205, -136), 16, RENDER_W, ROOF2, 'render'),
        (grect(127, 150, -150, -136), 10, RENDER_W2, ROOF2, 'render'),
        (grect(66, 140, -262, -205), 17, RENDER_W, ROOF2, 'render'),           # the white blocks along Burg Gretesch
    ]
    for k, b in enumerate(blocks):
        if b is None: continue
        ring, H, wall, rf, kind = b
        rings_ = split_route(ring)   # (a block the ride cuts: its larger side only; the blocks are the aerial's, not OSM's)
        rings_ = [max(rings_, key=lambda q: abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))))]
        A_ = piece(f'mill{k + 1}'); out.append((A_, rings_[0], rings_[1:]))
        for ring in rings_:
            prism(A_, ring, BASE, H, wall, rf)
            parapet(A_, ring, H, .6, shade(wall, .92))
            if kind == 'render': windows(A_, ring, 2.2, H, 3.4, 1.2, 1.4, 2.8, GLASS, FINE); bands(A_, ring, 2.2, H, 3.4, 1.5, shade(wall, .9), (1,))
            else: bands(A_, ring, 4, H, 5, .9, GLASS_B, NEAR, minlen=14)
    # mill5: the grey stone range north-west of the tower, south of the lawn. Its outline stops at OSM 131922721's line
    # along the park (OSM 309936990): (433, 579) - (456, 591) - (466, 574) - (482, 582) - (494, 562), two rectangles on
    # the mill grid. Two storeys of grey rubble stone under a flat roof with a light coping and tall windows in stone
    # surrounds (the 2024 visit photo APA09516: the range stands right of the tower, behind the hedge); 7 m (estimate:
    # two storeys on the photo and the 2012 oblique aerial). A few roof vents (the aerial's flat roofs).
    A_ = piece('mill5'); H5 = 7.0
    ra, rb = grect(50, 76, -136, -91), grect(76, 94.5, -136, -111.5)
    for ring in (ra, rb):
        coursed(A_, ring, BASE, H5, STONE_R, STONE_R2)
        cap(A_, ring, H5, ROOF2)
        parapet(A_, ring, H5, .5, COPING)
        cap(A_, ring, H5 + .5, ROOF2, (2,))
        framed_windows(A_, ring, 1.3, H5, 3.2, 1.1, 1.9, 4.2, GLASS, COPING, FINE, minlen=8)
    for p in (g(60, -112), g(70, -120), g(85, -126)): box(A_, p, TH, 2.2, 1.6, H5, H5 + 1.3, STEEL, NEAR)
    out.append((A_, ra, [rb]))
    # the boiler house under the chimney: taller, grey-white, its stair tower and pipes
    bh = grect(104, 134, -206, -176); A_ = piece('boiler'); out.append((A_, bh, [])); prism(A_, bh, BASE, 22, RENDER_W2, ROOF); parapet(A_, bh, 22, .8, CONCRETE)
    windows(A_, bh, 3, 22, 5, 2.2, 3.2, 4.5, GLASS, FINE)
    box(A_, g(100, -200), TH, 4, 4, 0, 25, CONCRETE, NEAR)
    for k in range(5): lathe(A_, g(108 + k * 4.5, -180), [(.7, 22), (.7, 25.5), (0, 25.6)], 6, STEEL, FINE)
    boiler_detail(A_)
    # roof plant across the central halls
    for p in grid_points(-150, -30, -60, 60, 30, 30):
        box(out[1][0], p, TH, 3.5, 2.5, 15, 17.8, STEEL, FINE)
    return out


def boiler_detail(A_):
    """Beside the chimney (the 2012 oblique aerial): the short white flue stack rising from the boiler house roof at the
    chimney's foot. Its height (29.6 m, about half the chimney's) and its place are estimates read off the aerial."""
    c = (536.0, 521.5)
    lathe(A_, c, [(1.05, 20), (1.05, 29), (1.15, 29.1), (1.15, 29.6), (.9, 29.6)], 10, WHITE, ALL)
    lathe(A_, c, [(1.12, 24.2), (1.12, 24.5)], 10, STEEL, FINE)


def small_buildings():
    """The smaller works buildings along Burg Gretesch (OSM 802399052, 131922722, 131922723, 131922724, 131922720)."""
    A_ = piece('sheds')
    rings = []
    r = clear(OSM['802399052']); prism(A_, r, BASE, 6, CLAD_G, ROOF2); rings.append(r)
    r = clear(OSM['131922722']); prism(A_, r, BASE, 7, RENDER_W2, ROOF2); rings.append(r)
    for key, H, wall, col in (('131922723', 5.5, WHITE, TILE), ('131922724', 6.5, RENDER_W, TILE)):
        r = OSM[key]; c, ang, L, W = obb_(r)
        walls(A_, r, BASE, H, wall)
        roof(A_, c, ang, L, W, H, H + W * .3, col, wall=wall)
        windows(A_, r, 1.4, H, 3, 1.2, 1.3, 3.5, GLASS, FINE)
        rings.append(r)
    # OSM 131922720, east of the lawn: the flat two-storey workshop with its barrel roof lights (its north end: the
    # OSM outline, not past it onto the lawn), and the old house north-east of the mill tower: cream render, two storeys,
    # eaves about 7 m (estimate) under a dark hipped roof with dormers (the 2012 oblique aerial)
    ws = clear(clip_grid(OSM['131922720'], 129, 166, -110, -56)); prism(A_, ws, BASE, 8, RENDER_W2, ROOF_LT); parapet(A_, ws, 8, .5, CONCRETE)
    windows(A_, ws, 1.5, 8, 3.3, 1.8, 1.4, 3.4, GLASS, FINE)
    for v in (-95, -75): lathe_barrel(A_, g(147, v), 14, 2.2, 8.5)
    old = clear(grect(124, 147, -140, -124)); c, ang, L, W = obb_(old)
    walls(A_, old, BASE, 7, RENDER_W); rise = W * .3; roof(A_, c, ang, L, W, 7, 7 + rise, SLATE_D, wall=RENDER_W, kind='hip', hip=5)
    windows(A_, old, 1.4, 7, 3.2, 1.1, 1.5, 3.0, GLASS, FINE)
    ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    for side in (-1, 1):   # the dormers: three on each long slope, a third of the way up
        for s_ in (-L * .25, 0, L * .25):
            d0 = W / 2 * .45
            p = (c[0] + ux * s_ + nx * side * d0, c[1] + uy * s_ + ny * side * d0)
            z0 = 7 + rise * .35
            box(A_, p, ang, 1.6, 1.4, z0, z0 + 2.0, RENDER_W, NEAR)
            box(A_, p, ang, 1.9, 1.7, z0 + 2.0, z0 + 2.2, SLATE_D, NEAR)
            q = (p[0] + nx * side * .72, p[1] + ny * side * .72)
            box(A_, q, ang, 1.0, .05, z0 + .9, z0 + 1.85, GLASS, FINE)
    rings += [ws, old]
    # the hedge of dark conifers between the lane's end and the stone range (APA09516: on the lawn side of the lane, in
    # front of the range; about 3.5 m, estimate), along the range's lawn-side walls
    for a, b in ((g(96.4, -134.5), g(96.4, -113.4)), (g(77.5, -109.6), g(96.4, -109.6))):
        n = max(1, int(math.dist(a, b) / 2.2))
        for k in range(n):
            p = (a[0] + (b[0] - a[0]) * (k + .5) / n, a[1] + (b[1] - a[1]) * (k + .5) / n)
            if route_d(p) < 6: continue
            h = 3.5 + .3 * math.sin(k * 1.7)
            lathe(A_, p, [(.9, 0), (1.25, .6), (1.15, h * .7), (.6, h), (0, h + .15)], 6, '#2f4630' if k % 2 else '#34503a', NEAR)
            lathe(A_, p, [(1.2, 0), (1.1, h), (0, h + .1)], 4, '#2f4630', (2,))
    return A_, OSM['131922720'], rings


def obb_(r):
    from altstadt import obb
    return obb(r)


def lathe_barrel(A_, c, L, R, z):
    """A barrel roof light, square to the mill grid."""
    seg = 6
    pts = [(R * math.cos(math.pi * k / seg), R * .6 * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
    ex, ey = (UX * L / 2, UY * L / 2); nx, ny = -UY, UX
    for (a0, h0), (a1, h1) in zip(pts, pts[1:]):
        p = lambda a, s, h: (c[0] + nx * a + ex * s, c[1] + ny * a + ey * s, z + h)
        A_.face([p(a0, -1, h0), p(a1, -1, h1), p(a1, 1, h1), p(a0, 1, h0)], SKY, NEAR)


def chimney():
    """The chimney (OSM node 3152695261): brick, 60 m, tapering 6.2 → 3.6 m, a gallery ring two thirds up, the light
    concrete band and cap at its head."""
    A_ = piece('chimney'); c = (541.4, 525.2)
    lathe(A_, c, [(3.1, BASE), (3.1, 2), (2.55, 40), (2.2, 55)], 16, BRICK, ALL)
    lathe(A_, c, [(2.2, 55), (2.1, 58.2)], 16, CONCRETE, ALL)
    lathe(A_, c, [(2.25, 58.2), (2.25, 60), (1.6, 60)], 16, '#8c8a86', ALL)
    lathe(A_, c, [(3.25, 39.6), (3.25, 40.3), (2.6, 40.4)], 16, CONCRETE, NEAR)   # the gallery
    lathe(A_, c, [(3.2, 36.4), (3.2, 36.9), (2.65, 37.0)], 16, CONCRETE, NEAR)    # the second collar below it (the 2012 oblique aerial shows two; its height an estimate)
    for z in range(6, 54, 6): lathe(A_, c, [(3.1 - .55 * (z / 40) + .06, z), (3.1 - .55 * (z / 40) + .06, z + .25)], 16, BRICK2, FINE)
    return A_, poly(c, 3.2, 8)


def tower():
    """The mill tower (the windmill tower of 1812-14 on the works ground): weathered grey rubble stone in courses over a
    darker plinth, tapering (4.6 → 3.5 m radius), small square windows in stone surrounds, the rust-brown band of the
    cornice and the dark green lantern with its dome and rod (the 2024 visit photo APA09516; the 2012 oblique aerial).
    17.6 m to the cornice and 21.6 m to the lantern's top are estimates (no published height; the Esri z20 tile's lean
    against the chimney's gives ~18 m). The door at its foot on the court side is an estimate (the owner knows it as a
    museum; no photo shows the door)."""
    A_ = piece('tower'); c = (509.0, 546.8)
    R0, R1, ZC = 4.6, 3.5, 16.5
    rad = lambda z: R0 - (R0 - R1) * max(0.0, z) / ZC
    lathe(A_, c, [(R0 + .12, BASE), (R0 + .12, 1.1), (R0, 1.25)], 16, '#77736b', ALL)                 # the plinth
    zs = [1.25 + k * (ZC - 1.25) / 18 for k in range(19)]
    cols = [jit('#9b968c' if k % 2 else '#a09b91', .015) for k in range(18)]
    lathe(A_, c, [(rad(z), z) for z in zs], 16, '#9e998f', (0,), cols=cols)                           # the courses (lod0)
    lathe(A_, c, [(rad(1.25), 1.25), (R1, ZC)], 16, '#9e998f', (1, 2))
    lathe(A_, c, [(R1, ZC), (R1 + .3, ZC + .3), (R1 + .3, 17.4), (R1 + .1, 17.6), (1.7, 17.7)], 16, '#8d6a58', ALL)   # the cornice band
    lathe(A_, c, [(1.6, 17.7), (1.6, 20.0), (1.75, 20.1), (1.1, 21.0), (0, 21.6)], 8, LANTERN, ALL)
    lathe(A_, c, [(1.68, 17.7), (1.68, 18.1)], 8, '#2e3f3a', NEAR)
    lathe(A_, c, [(.05, 21.6), (.05, 24.0)], 4, DARK, NEAR)
    for k in range(8):   # the lantern's windows
        a = 2 * math.pi * (k + .5) / 8
        p = lambda d, s, z: (c[0] + math.cos(a) * 1.62 - math.sin(a) * s, c[1] + math.sin(a) * 1.62 + math.cos(a) * s, z)
        A_.face([p(0, -.35, 18.3), p(0, .35, 18.3), p(0, .35, 19.6), p(0, -.35, 19.6)], GLASS, NEAR)
    for z, n in ((4.5, 3), (9.0, 4), (13.0, 4)):   # the shaft's small square windows, in light stone surrounds
        for k in range(n):
            a = 2 * math.pi * k / n + z
            r0 = rad(z + .45) + .04
            p = lambda s, zz, d=0: (c[0] + math.cos(a) * (r0 + d) - math.sin(a) * s, c[1] + math.sin(a) * (r0 + d) + math.cos(a) * s, zz)
            A_.face([p(-.65, z - .2, -.01), p(.65, z - .2, -.01), p(.65, z + 1.1, -.01), p(-.65, z + 1.1, -.01)], '#bdb6a8', NEAR)
            A_.face([p(-.45, z), p(.45, z), p(.45, z + .9), p(-.45, z + .9)], '#2b3238', NEAR)
    a = math.radians(-35)   # the door at the foot, on the court side (south-east)
    p = lambda s, zz, d: (c[0] + math.cos(a) * (R0 + d) - math.sin(a) * s, c[1] + math.sin(a) * (R0 + d) + math.cos(a) * s, zz)
    A_.face([p(-.8, 0, .14), p(.8, 0, .14), p(.8, 2.6, .14), p(-.8, 2.6, .14)], '#bdb6a8', NEAR)
    A_.face([p(-.55, 0, .17), p(.55, 0, .17), p(.55, 2.3, .17), p(-.55, 2.3, .17)], '#3f4a44', NEAR)
    return A_, poly(c, 4.6, 10)


# ---------------------------------------------------------------- the works yard
# OSM way 291802342 (railway=rail, service=spur, usage=industrial; © OpenStreetMap contributors): the spur along the yard
# west of the works road, local metres
SPUR = [(544.4, 381.5), (493.3, 471.1)]
LOCO_G = '#3e5c3f'; LOCO_R = '#7a2e26'; WAGON = '#6e3b2b'; WAGON_R = '#55585a'; UNDER = '#26282a'


def wheels(A_, F, s, gauge=1.435, r=.48):
    """A wheelset's two wheels as octagons on the vehicle's sides (lod0)."""
    for d in (-gauge / 2 - .08, gauge / 2 + .08):
        pts = [F.P(s + r * math.cos(2 * math.pi * k / 8), .2 + r + r * math.sin(2 * math.pi * k / 8), d) for k in range(8)]
        A_.face(pts if d > 0 else pts[::-1], UNDER, NEAR)


def yard():
    """On the spur in the works yard (OSM 291802342): two rust-brown covered wagons (the Esri z19 aerial: a ~24 m long
    rust-brown rake on this spur) and the works' fireless locomotive "Felix Schoeller jr. Burg Gretesch, Lok Nr 1" coupled
    to them (careers.felix-schoeller.com, Osnabrück photos: a green tank locomotive with a cab at one end, a dark red frame
    and wheels). The vehicles' sizes are a two-axle van's and a small fireless shunter's (estimates); the locomotive's
    place on the spur is an estimate."""
    A_ = piece('yard'); a, b = SPUR
    L = math.dist(a, b); tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L; ang = math.atan2(ty, tx)
    at = lambda s_: (a[0] + tx * s_, a[1] + ty * s_)
    rings = []
    def body_frame(s0, s1):
        p0, p1 = at(s0), at(s1)
        return Frame(p0, p1)
    for s0 in (28.0, 40.8):   # the wagons, 12.5 m over buffers
        s1 = s0 + 12.5; c = at((s0 + s1) / 2)
        box(A_, c, ang, 11.6, 2.9, 1.15, 3.85, WAGON, ALL)
        box(A_, c, ang, 11.9, 3.0, 3.85, 4.05, WAGON_R, ALL)
        lathe_roof = [(c[0] + tx * x, c[1] + ty * x) for x in (-5.9, 5.9)]
        box(A_, c, ang, 10.2, 2.4, .7, 1.15, UNDER, NEAR)
        F = Frame(at(s0 + .45), at(s1 - .45))
        for side in (0, 1):   # the sliding walls' joints
            G = F if side == 0 else Frame(at(s1 - .45), at(s0 + .45))
            for k in (1, 2, 3):
                x = G.L * k / 4
                A_.face([G.P(x - .04, 1.2, 1.46), G.P(x + .04, 1.2, 1.46), G.P(x + .04, 3.8, 1.46), G.P(x - .04, 3.8, 1.46)], shade(WAGON, .8), NEAR)
        Fc = Frame(at(s0), at(s1))
        for s_ in (3.2, 9.3): wheels(A_, Fc, s_)
        for s_ in (.25, 12.25):
            for d in (-.85, .85): box(A_, (at(s0 + s_)[0] - ty * d, at(s0 + s_)[1] + tx * d), ang, .5, .3, .95, 1.3, UNDER, FINE)
        rings.append([at(s0), at(s1)])
    # the locomotive, coupled at the wagons' south-east end: cab to the south-east
    s0, s1 = 18.8, 27.6; Fc = Frame(at(s0), at(s1))
    box(A_, at((s0 + s1) / 2), ang, 8.6, 2.5, .7, 1.4, LOCO_R, ALL)                       # the frame
    m = at(s0 + 5.4)
    sx, sy = tx, ty
    for k in range(8):   # the tank: an octagonal drum lying along the track
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        q = lambda x, aa: (m[0] + sx * x - ty * 1.1 * math.cos(aa), m[1] + sy * x + tx * 1.1 * math.cos(aa), 2.5 + 1.1 * math.sin(aa))
        A_.face([q(-3.0, a0), q(-3.0, a1), q(3.0, a1), q(3.0, a0)][::-1], LOCO_G, ALL)
    for x in (-3.0, 3.0):
        pts = [(m[0] + sx * x - ty * 1.1 * math.cos(2 * math.pi * k / 8), m[1] + sy * x + tx * 1.1 * math.cos(2 * math.pi * k / 8), 2.5 + 1.1 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
        A_.face(pts if x > 0 else pts[::-1], shade(LOCO_G, .9), ALL)
    cab = at(s0 + 1.4)
    box(A_, cab, ang, 2.6, 2.6, 1.4, 3.9, LOCO_G, ALL)
    box(A_, cab, ang, 2.9, 2.8, 3.9, 4.1, '#2a2d2e', ALL)
    for d in (-1.31, 1.31):   # the cab's side windows
        p = (cab[0] - ty * d, cab[1] + tx * d)
        box(A_, p, ang, 1.2, .04, 2.7, 3.5, GLASS, FINE)
    for s_ in (2.0, 6.6): wheels(A_, Fc, s_, r=.5)
    for s_ in (0.0, 8.8):
        for d in (-.85, .85): box(A_, (at(s0 + s_)[0] - ty * d, at(s0 + s_)[1] + tx * d), ang, .4, .3, .95, 1.3, LOCO_R, FINE)
    rings.append([at(s0), at(s1)])
    w = 1.6
    plan = [(p[0] - ty * w, p[1] + tx * w) for p in (at(18.8), at(53.3))] + [(p[0] + ty * w, p[1] - tx * w) for p in (at(53.3), at(18.8))]
    return A_, plan


# ---------------------------------------------------------------- the offices (Burg Gretesch 1)
def offices():
    A_ = piece('offices'); rings = []
    # the curved wing: a quarter ring round the lawn (outer radius 48 m about (385, 675), 13 m deep), 4 storeys on
    # set-back columns, white panels, ribbon windows; its stepped ends
    C = (385.0, 675.0); R1, R0 = 48.5, 35.5; a0, a1 = math.radians(-62), math.radians(-8); n = 14
    arc = lambda R, k: (C[0] + R * math.cos(a0 + (a1 - a0) * k / n), C[1] + R * math.sin(a0 + (a1 - a0) * k / n))
    outer = [arc(R1, k) for k in range(n + 1)]; inner = [arc(R0, k) for k in range(n + 1)][::-1]
    ring = outer + inner; rings.append(ring)
    H = 16.5
    walls(A_, ring, 3.6, H, PANEL); cap(A_, ring, H, ROOF_LT); parapet(A_, ring, H, .7, PANEL)
    core = [arc(R1 - 2.2, k) for k in range(n + 1)] + [arc(R0 + 2.2, k) for k in range(n + 1)][::-1]
    walls(A_, core, BASE, 3.6, GLASS)                                    # the glazed ground floor, set back
    for k in range(0, n + 1, 2):                                         # its columns
        lathe(A_, arc(R1 - .6, k), [(.3, 0), (.3, 3.6)], 6, PANEL, NEAR)
    for k in range(n):                                                   # the ribbon windows of the three upper floors
        p0, p1 = arc(R1 + .06, k), arc(R1 + .06, k + 1)
        for z in (5.0, 8.6, 12.2):
            A_.face([(p0[0], p0[1], z), (p1[0], p1[1], z), (p1[0], p1[1], z + 1.7), (p0[0], p0[1], z + 1.7)], GLASS_B, NEAR)
        A_.face([(p0[0], p0[1], 3.6), (p1[0], p1[1], 3.6), (p1[0], p1[1], 4.2), (p0[0], p0[1], 4.2)], PANEL, FINE)
    # the tower block at the lawn's south corner (6 storeys; its corner bays, the horizontal louvres, the entrance canopy)
    tw = grect(51, 76, -91, -63); rings.append(tw); Ht = 24
    prism(A_, tw, BASE, Ht, PANEL, ROOF_LT); parapet(A_, tw, Ht, .8, PANEL)
    bands(A_, tw, 4.4, Ht, 3.6, 1.6, GLASS_B, NEAR, d=.08, minlen=4)
    bands(A_, tw, 5.0, Ht, 3.6, .25, '#cfd3d4', FINE, d=.2, minlen=4)
    box(A_, g(79, -72), TH, 3, 12, 0, Ht + 1.2, PANEL, ALL)             # the stair bay on its lawn side
    box(A_, g(63.5, -60), TH, 16, 6, 3.6, 4.1, PANEL, NEAR)             # the canopy over the entrance
    for u in (57, 70): lathe(A_, g(u, -58), [(.14, 0), (.14, 3.6)], 6, STEEL, FINE)
    # the straight four-storey wing beyond (OSM 131922721's south-west part) and the low block by the forecourt
    wg = grect(2.7, 51, -90, -67); rings.append(wg)
    prism(A_, wg, 3.4, 15, PANEL, ROOF_LT); parapet(A_, wg, 15, .6, PANEL)
    walls(A_, grect(4, 49.7, -88.7, -68.3), BASE, 3.4, GLASS)
    bands(A_, wg, 4.6, 15, 3.6, 1.7, GLASS_B, NEAR)
    for u in range(6, 50, 6):
        for v in (-89.4, -67.6): lathe(A_, g(u, v), [(.25, 0), (.25, 3.4)], 6, PANEL, FINE)
    return A_, rings


# ---------------------------------------------------------------- the gate
def gate():
    A_ = piece('gate'); rings = []
    gh = OSM['131923370']; rings.append(gh)
    walls(A_, gh, BASE, 3.4, RENDER_W)
    hip = grect(185, 204, 20, 46.6); c, ang, L, W = obb_(hip)
    roof(A_, c, ang, L, W, 3.4, 6.6, TILE_BR, kind='hip', hip=4)
    cap(A_, gh, 3.4, ROOF_LT, ALL)
    windows(A_, gh, 1.0, 3.4, 3, 1.6, 1.4, 2.4, GLASS, NEAR, minlen=3)
    fs = OSM['184212364']; rings.append(fs)
    prism(A_, fs, BASE, 7.5, RENDER_W, ROOF_LT); parapet(A_, fs, 7.5, .5, CONCRETE)
    windows(A_, fs, 4.4, 7.5, 3, 1.4, 1.3, 2.6, GLASS, FINE, minlen=3)
    # its three bay doors on the yard side (the longest wall facing south: the works road)
    F = max(edge_frames(ccw(fs)), key=lambda F: F.L if F.n[1] < 0 else 0)
    for k in range(3):
        s = F.L * (k + 1) / 4
        A_.face([F.P(s - 2, 0, .08), F.P(s + 2, 0, .08), F.P(s + 2, 4.2, .08), F.P(s - 2, 4.2, .08)], '#8f969a', NEAR)
    # the barriers across the gate's two lanes, the planter on the wedge, the red sign panel (no logo)
    for p, q in ():   # (the gate's two barriers: open for the event day, the ride passes through the gate)
        lathe(A_, p, [(.25, 0), (.25, 1.0)], 6, WHITE, NEAR)
        for k in range(4):
            a = (p[0] + (q[0] - p[0]) * k / 4, p[1] + (q[1] - p[1]) * k / 4); b = (p[0] + (q[0] - p[0]) * (k + 1) / 4, p[1] + (q[1] - p[1]) * (k + 1) / 4)
            box(A_, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.atan2(q[1] - p[1], q[0] - p[0]), math.dist(a, b), .1, .9, 1.0, RED if k % 2 == 0 else WHITE, NEAR)
    # (the round planter on the gate's wedge, with its three box balls, lies under the ride's road where it rounds the gate)
    box(A_, (514.3, 686.2), math.radians(75), 3.0, .25, 0, 1.4, RED, NEAR)
    box(A_, (514.3, 686.2), math.radians(75), 3.0, .26, .95, 1.1, WHITE, FINE)
    return A_, rings


# ---------------------------------------------------------------- the lawn
def lawn():
    A_ = piece('lawn')
    lane = [(470.5, 661.9), (495.1, 580.6)]
    # (the lane itself, its granite kerbs and lamp bollards lie under the ride's road: the road is drawn wider than the lane)
    strip(A_, (471.4, 651.9), (458.6, 598.0), 1.4, .05, ASPH)                 # the narrow diagonal path
    strip(A_, (416.6, 634.5), (481.9, 616.3), 2.0, .05, ASPH)                 # the cross path
    a, b = (416.6, 634.5), (481.9, 616.3)
    for k in range(1, 13):                                                    # its box balls, both sides
        t = k / 13; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if abs(p[0] - 466) < 4: continue
        for s in (-1.7, 1.7):
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
            boxball(A_, (p[0] - dy / L * s, p[1] + dx / L * s), .45)
    for c, r, n in (((442.2, 646.4), 2.7, 4), ((450.4, 635.9), 1.8, 3), ((430.3, 623.6), 3.8, 4), ((471.4, 594.8), 2.2, 4)):
        disc(A_, c, r, .05, GRAVEL)
        for k in range(n): boxball(A_, (c[0] + r * .45 * math.cos(k * 2 * math.pi / n), c[1] + r * .45 * math.sin(k * 2 * math.pi / n)), .45 + r * .08)
    trees = [((458.5, 664.4), 16, 6.5), ((451.2, 649.8), 14, 5.0), ((436.6, 640.7), 8, 2.8),
             ((487.7, 664.4), 13, 4.5), ((491.4, 645.0), 12, 4.2), ((498.7, 607.8), 11, 3.8), ((505.5, 586.0), 10, 3.6),
             ((424.0, 652.0), 9, 3.2), ((462.0, 607.0), 9, 3.0)]
    # [v4] the lawn's trees are grown by the town's tree engine (the lake's trees: js town-trees.js), not drawn here:
    # their places (the aerials) go to schoeller-plans.js SCHOELLER_TREES
    for c, h, cr in trees: KIT_TREES.append((*to_ll(*c), h))
    flags(A_, lane)
    return A_, [(470.5, 661.9), (495.1, 580.6)]


def flags(A_, lane):
    """The flagpoles on the lawn in front of the offices and the mill tower (the owner, 3 Dec 2026: on the lawn in front
    of the tower and offices; then "the German flag, Japanese, American, Osnabrück flag" — no photo or aerial found
    shows them, so the spacing is a plain reading): four white poles 9 m in from the lane, a pair either side of the
    cross path, each with a gravel collar, the cloths in that order along the lane, hanging in a light breeze away from
    the road. The cloths drawn as cells of colour (each row's runs of one colour merged):
      - Germany: black, red, gold (3:5);
      - Japan: white, the red disc (3:5 of 2:3 cloth; disc 3/5 of the hoist);
      - the United States: 13 stripes, the blue canton (7 stripes deep, 2/5 of the fly) with its stars as white points
        (50, in the 6-5 rows);
      - Osnabrück: white with a black stripe at top and bottom (1:2:1) and the city's black six-spoked wheel (FOTW,
        "City of Osnabrück": spokes at 2, 4, 6, 8, 10 and 12 o'clock)."""
    a, b = lane; L = math.dist(a, b); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux
    H, FW, FH = 9.0, 2.4, 1.5
    BLK, DRED, GOLD = '#1c1c1c', '#d00000', '#ffcc00'
    JRED, URED, UBLUE = '#bc002d', '#b22234', '#3c3b6e'

    def germany(u, v): return BLK if v < 1 / 3 else DRED if v < 2 / 3 else GOLD
    def japan(u, v):
        x, y = (u - .5) * FW, (v - .5) * FH
        return JRED if math.hypot(x, y) < FH * .3 else WHITE
    def usa(u, v):
        if u < .4 and v < 7 / 13:   # the canton: 50 stars, rows of 6 and 5
            cu, cv = u / .4, v / (7 / 13)
            row = int(cv * 9); fr = cv * 9 - row
            if .28 < fr < .72:
                k = 6 if row % 2 == 0 else 5; off = .5 / 6 if row % 2 == 0 else 1 / 6
                x = (cu - off) * 6
                if x > -.5 and abs(x - round(x)) < .2 and round(x) < k and round(x) >= 0: return WHITE
            return UBLUE
        return URED if int(v * 13) % 2 == 0 else WHITE
    def osnabrueck(u, v):
        if v < .25 or v > .75: return BLK
        x, y = (u - .5) * FW, (v - .5) * FH; r = math.hypot(x, y); R = FH * .2
        if R * .78 < r < R: return BLK            # the rim
        if r < R * .2: return BLK                 # the hub
        if r < R:
            ang = math.degrees(math.atan2(-y, x)) % 360   # (0 = 3 o'clock, counter-clockwise)
            for sp in (30, 90, 150, 210, 270, 330):       # 2, 12, 10, 8, 6, 4 o'clock
                d = abs((ang - sp + 180) % 360 - 180)
                if r * math.sin(math.radians(min(d, 90))) < R * .07 and d < 90: return BLK
        return WHITE
    cloths = ((germany, 6, 3), (japan, 30, 18), (usa, 40, 26), (osnabrueck, 36, 24))

    for k, (s, (paint, nu, nv)) in enumerate(zip((32, 37, 47, 52), cloths)):
        c = (a[0] + ux * s - nx * 9, a[1] + uy * s - ny * 9)
        disc(A_, c, .7, .05, GRAVEL, seg=10)
        lathe(A_, c, [(.07, BASE), (.07, 0), (.055, H), (.09, H + .05), (.09, H + .15), (0, H + .2)], 6, WHITE, ALL)
        top = H - .15
        # the cloth: from the pole away from the road (-n), a few gentle waves along its fly
        def pt(f, v):
            w = math.sin(f * math.pi * 1.6 + k) * .18 * f
            return (c[0] - nx * (.08 + FW * f) + ux * w, c[1] - ny * (.08 + FW * f) + uy * w, top - FH * v)
        for (cu, cv, lv) in ((nu, nv, NEAR), (max(3, nu // 6), max(2, nv // 4), (2,))):   # fine near; coarse far off
            for j in range(cv):
                v0, v1 = j / cv, (j + 1) / cv
                i = 0
                while i < cu:   # a row's run of one colour, one strip (cut at the wave's joints: every 1/6 of the fly)
                    col = paint((i + .5) / cu, (j + .5) / cv); e = i + 1
                    while e < cu and paint((e + .5) / cu, (j + .5) / cv) == col and (e * 6) % cu: e += 1
                    u0, u1 = i / cu, e / cu
                    q = [pt(u0, v1), pt(u1, v1), pt(u1, v0), pt(u0, v0)]
                    A_.face(q, col, lv); A_.face(q[::-1], col, lv)
                    i = e


# ---------------------------------------------------------------- the Gretescher Steine
def boulder(A_, c, size, z, yaw, tilt=(0.0, 0.0), seed=0, lv=ALL):
    """A sandstone erratic: a lumpy rounded block (an icosphere roughed and squashed), mossy on top."""
    r = random.Random(seed)
    for lvl, sub in ((0, 2), (1, 1), (2, 1)):
        if lvl not in lv: continue
        o = K.sphere((0, 0, 0), 1, SAND, sub=sub)
        me = o.data
        for v in me.vertices:
            n = v.co.normalized()
            k = 1 + .13 * math.sin(3.1 * n.x + seed) * math.cos(2.3 * n.y - seed) + .07 * math.sin(5 * n.z + seed * .7)
            if lvl < 2: k += r.uniform(-.03, .03)
            v.co = v.co * k
            v.co.x *= size[0] / 2; v.co.y *= size[1] / 2; v.co.z *= size[2] / 2
        cy, sy = math.cos(yaw), math.sin(yaw)
        ca, sa = math.cos(tilt[0]), math.sin(tilt[0]); cb, sb = math.cos(tilt[1]), math.sin(tilt[1])
        M = A_.m[lvl]
        for poly_ in me.polygons:
            pts = []
            for i in poly_.vertices:
                x, y, zz = me.vertices[i].co
                y, zz = y * ca - zz * sa, y * sa + zz * ca          # tilt about the block's own long axis …
                x, zz = x * cb + zz * sb, -x * sb + zz * cb         # … and along it
                pts.append((c[0] + x * cy - y * sy, c[1] + x * sy + y * cy, z + zz))
            nz = poly_.normal.z
            col = MOSS if nz > .55 and r.random() < .6 else (SAND2 if r.random() < .35 else SAND)
            M.face(pts, jit(col, .05))
        bpy_remove(o)


def bpy_remove(o):
    import bpy
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)


def steine():
    """The passage grave: the chamber 10 × 2.5 m, south-west → north-east (its axis here along +x, turned by the hero)."""
    A_ = A('os_schoeller_steine')
    # the earth floor of the clearing (worn bare round the stones)
    A_.fan([(7.5 * math.cos(2 * math.pi * k / 16), 3.8 * math.sin(2 * math.pi * k / 16), .04) for k in range(16)], EARTH, ALL)
    sd = 0
    # the uprights: two rows along the chamber's sides (the north-east ones fallen inward)
    for x in (-4.2, -2.3, -.4, 1.5, 3.4):
        for y in (-1.55, 1.55):
            sd += 1; h = 1.25 + rnd.uniform(-.2, .25)
            fallen = x > 2.5
            boulder(A_, (x + rnd.uniform(-.2, .2), y * (.8 if fallen else 1)), (1.5 + rnd.uniform(-.2, .3), .95, h * (.7 if fallen else 1)),
                    h * (.32 if fallen else .42), rnd.uniform(-.25, .25), (y * .25 if fallen else 0, 0), seed=sd)
    # the end stone at the south-west
    boulder(A_, (-5.4, 0), (1.0, 2.0, 1.3), .5, 0, seed=31)
    # the capstones: the south-west one still up on its two uprights; the next slid and tilted; the last ones down
    caps = [((-3.3, 0), (3.6, 2.4, 1.15), 1.75, .1, (0, .05)), ((-.6, .2), (3.0, 2.3, 1.0), 1.05, -.12, (.22, -.1)),
            ((2.0, -.1), (3.2, 2.1, .95), .75, .15, (-.25, .12)), ((4.6, .3), (2.6, 1.9, .9), .5, .3, (.3, .2))]
    for k, (c, s, z, yaw, tilt) in enumerate(caps):
        boulder(A_, c, s, z, yaw, tilt, seed=50 + k)
    # loose blocks beside it (the north-east end, lost to the brook's bank)
    for k, (c, s) in enumerate((((6.4, -1.9), (1.4, 1.0, .7)), ((6.9, 1.2), (1.1, .9, .6)), ((-1.0, -3.0), (1.2, .8, .5)))):
        boulder(A_, c, s, s[2] * .35, rnd.uniform(0, 3), seed=70 + k)
    # the beech and oak wood round it (the photographs): tall trunks, the crowns high, turning
    # [v4] grown by the town's tree engine: the kit's +x (the chamber's length) runs to the north-east (schoeller.js
    # turns it 45°), so each place turned so and set off from the stones' anchor
    th = math.radians(45)
    for x, y, h in ((-9, 5, 22), (-2, 8, 24), (6, 7.5, 21), (11, 2, 23), (9, -6, 20), (0, -8.5, 22), (-8, -6, 21), (-13, 0, 19)):
        e, n = x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)
        KIT_TREES.append((round(STEINE_LL[0] + n / KY, 7), round(STEINE_LL[1] + e / KX, 7), h))
    return A_


# ---------------------------------------------------------------- export
def main():
    K.reset(1895)
    pieces = {}
    for fn in (store, silos, pm_halls, long_hall, chimney, tower, yard):
        A_, plan = fn(); pieces[A_.name] = (A_, plan, [])
    for A_, plan, extra in main_block(): pieces[A_.name] = (A_, plan, extra)
    A_, plan, extra = small_buildings(); pieces[A_.name] = (A_, plan, extra)
    A_, rings = offices(); pieces[A_.name] = (A_, rings[0], rings[1:])
    A_, rings = gate(); pieces[A_.name] = (A_, rings[0], rings[1:])
    A_, plan = lawn(); pieces[A_.name] = (A_, None, [])
    groups = {**{f'os_schoeller_mill{k}': 'mill' for k in range(1, 10)}, 'os_schoeller_boiler': 'mill','os_schoeller_store': 'mill', 'os_schoeller_silos': 'mill', 'os_schoeller_pmhall': 'mill', 'os_schoeller_longhall': 'mill',
              'os_schoeller_mill': 'mill', 'os_schoeller_sheds': 'mill', 'os_schoeller_yard': 'mill', 'os_schoeller_chimney': 'tower', 'os_schoeller_tower': 'tower',
              'os_schoeller_offices': 'offices', 'os_schoeller_gate': 'gate', 'os_schoeller_lawn': 'lawn'}
    assets, anchors = {}, {}
    for name, (A_, plan, extra) in pieces.items():   # (clearance from the ride's road: the hero drops what is in its tube)
        M = A_.m[0]; worst = (1e9, None)
        for f in M.f:
            pts = [M.v[i] for i in f]
            if min(p[2] for p in pts) > 4: continue
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                for k in range(0, 5):
                    q = (a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4); d = route_d(q)
                    if d < worst[0]: worst = (d, q)
        cut = sum(1 for f in M.f if any(route_d(M.v[i][:2]) < 3.7 and M.v[i][2] < 4.2 for i in f))
        print(f'  {name}: nearest to the route {worst[0]:.1f} m at {worst[1]}; faces in the tube {cut}')
        pts = [(x, y) for M in A_.m for (x, y, z) in M.v]
        cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2; cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
        A_.shift(cx, cy)
        lat, lon = to_ll(cx, cy)
        rel = lambda r: [[round(p[0] - cx, 2), round(p[1] - cy, 2)] for p in r]
        assets[name] = tuple(A_.objs())
        anchors[name] = {'lat': lat, 'lon': lon, 'group': groups[name], 'plan': rel(plan) if plan else [], 'extra': [rel(e) for e in extra],
                         'tris': [M.tris() for M in A_.m]}
    S = steine(); assets[S.name] = tuple(S.objs())
    anchors[S.name] = {'lat': STEINE_LL[0], 'lon': STEINE_LL[1], 'group': 'steine', 'plan': [], 'extra': [], 'tris': [M.tris() for M in S.m]}
    K.export_lods('models/osnabrueck/schoeller.json', assets, scale=50,
                  note='The Felix Schoeller works at Burg Gretesch and the Gretescher Steine (tools/blender/osnabrueck/schoeller.py). Footprints © OpenStreetMap contributors (ODbL).')
    js = ['// Generated by tools/blender/osnabrueck/schoeller.py — do not edit. Each Schoeller kit model: its anchor (the kit\'s',
          '// origin, its foot), its LOD group, the outline it replaces in the city data and the further outlines it covers (metres',
          '// east, north of the anchor).',
          'export const SCHOELLER = {']
    for n, a in anchors.items():
        js.append(f"  {n}: {{ lat: {a['lat']}, lon: {a['lon']}, group: '{a['group']}', plan: {json.dumps(a['plan'], separators=(',', ':'))}, extra: {json.dumps(a['extra'], separators=(',', ':'))} }},")
    js.append('};')
    # [v4] the steam (atmosphere.js, its steam kind): the boiler's flue stack (boiler_detail) and two of each paper-
    # machine hall's vent-monitor stacks (pm_halls); (lat, lon, height of the outlet above the foot, m)
    steam = [(*to_ll(536.0, 521.5), 29.8)] + [(*to_ll(*g(u + 5.5, v)), 23.2) for u in (-72, -25) for v in (-216, -150)]
    js.append('// [v4] the steam outlets (lat, lon, height m): the boiler\'s flue stack, the paper-machine halls\' vent stacks')
    js.append(f"export const SCHOELLER_STEAM = {json.dumps([list(t) for t in steam], separators=(',', ':'))};")
    js.append('// [v4] the trees on the lawn and round the Gretescher Steine (lat, lon, height m): grown by the town\'s tree engine')
    js.append(f"export const SCHOELLER_TREES = {json.dumps([list(t) for t in KIT_TREES], separators=(',', ':'))};")
    open(os.path.join(K.ROOT, 'js', 'world', 'toolbox', 'city', 'osnabrueck', 'schoeller-plans.js'), 'w').write('\n'.join(js) + '\n')
    for n, a in anchors.items(): print(f"  {n}: {a['lat']}, {a['lon']}  tris {a['tris']}")


if __name__ == '__main__':
    main()
