"""Osnabrück · town — work package C (docs/osnabrueck/AGENTS.md): the station quarter and the Altstadt's extras
(models/osnabrueck/town.json, three authored LODs each), placed by js/world/toolbox/landmarks/osnabrueck/town.js.

  os_town_hbf          Osnabrück Hauptbahnhof (1890-95, Friedrich Schultze; a two-level Turmbahnhof): the entrance hall
                       (14 × 28 m inside) under its gable to Theodor-Heuss-Platz — the great round-arched window with the
                       clock, the red sandstone gable with its crowning and the two pinnacles, the round turret with its
                       conical roof south of it; the two-storey wings (yellow brick between red sandstone pilasters, string
                       courses and window surrounds; round-arched ground-floor openings, paired upper windows): the north
                       wing's dark tile hipped roof with its long dormer band, the south wing's red tile roof with its
                       gabled dormers; the flat canopy along the north wing; the entrance canopy (a dark flat slab with its
                       sign fascia, no logos)
  os_town_bahnsteig_a  the platform roofs behind it (OSM building=roof 87377155, 87377173): flat steel roofs on one row
  os_town_bahnsteig_b  of columns over the platforms

Sources:
  - OpenStreetMap (© OpenStreetMap contributors, ODbL): station way 35818237 (building=train_station, brick, 3 levels) and its
    building:parts 298306072 (north wing, hipped), 305062541 (its flat front strip), 298306071 (the hall, gabled), 298306070
    (south wing, hipped), 305062540 (south end), 404136076 / 404136082 (the round turrets either side of the gable); the
    entrance canopy 149429458 (building=roof); the platform roofs 87377155, 87377173; the clock node 1950099033
    (amenity=clock, analog, outdoors). Cut into town_osm.json by town_osm.py.
  - de.wikipedia "Osnabrück Hauptbahnhof": built 1890-1894 (partly by Friedrich Schultze), finished 1895; the 14 × 28 m main
    hall with its round-arched window front to the south-west, the forecourt Theodor-Heuss-Platz; the wooden windows (2010).
  - Wikimedia Commons photographs (looked at for the forms, proportions and colours): "Panorama-os-hbf.jpg", "Osnabrück Hbf
    Exterior.jpg", "Osnabrück Hbf Exterior View.jpg", "Osnabrück Hauptbahnhof (18. Aug 2025)-1.jpg" and "-2.jpg",
    "20240727 144126 Eingangsportal Bahnhof Osnabrück 01.jpg", "20240107 150058 Hauptbahnhof Osnabrück.jpg", "Osnabrück -
    Hauptbahnhof 01.jpg", "20230504 174144 Obere Ebene Bahnhof Osnabrück.jpg", "Homo mobilis, vorne.jpg" (the south wing).
  - Heights (no published figures found): from the photographs, scaled by people and doors — wings' eaves 11.5 m, hall eaves
    15 m, gable apex 24 m, crowning to 26.5 m, pinnacles to 25 m, turret 14 m + 5.5 m roof.

    $BLENDER_PY tools/blender/osnabrueck/town.py        (the Blender Python module: see kitlib.py)
    python3 tools/blender/osnabrueck/town_osm.py        (re-cut the OSM footprints from the city build's tile cache)
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import altstadt as AL   # (its geometry helpers; its main() runs only as a script)
from altstadt import A, ALL, NEAR, FINE, walls, cap, fbox, window, roof, rface, lathe, pyramid, obb, ccw, poly, edge_frames, Frame, disc, gable_face

HERE = os.path.dirname(os.path.abspath(__file__))
OSM = json.load(open(os.path.join(HERE, 'town_osm.json')))['heroes']
CITY_LAT = 52.279
KM = 6378137 * math.pi / 180
KX = KM * math.cos(math.radians(CITY_LAT))

# ---------------------------------------------------------------- colours (from the photographs)
RED_SST = '#8f5b50'; RED_SST2 = '#825247'; RED_DARK = '#7a463b'; YBRICK = '#c9b892'; YBRICK2 = '#c2a26c'
TILE_DARK = '#5a4038'; TILE_RED = '#8c4632'; ZINC = '#8d9295'; GLASS = '#2d3338'; GLASS_BIG = '#4d5c66'; GLASS_W = '#41505a'; FRAME = '#4a3328'
CANOPY = '#3a3d41'; CANOPY_UNDER = '#55585c'; FASCIA = '#2a2c2f'; SIGN = '#e9e6dc'; STEEL = '#45494d'; CONCRETE = '#a3a19a'
CLOCK = '#eceae2'; CLOCK_RING = '#3f7f86'; HANDS = '#1e2224'; PLINTH_C = '#7e4c40'


def site(name):
    """The hero's anchor (the first way's centroid) and a lat/lon → local metres frame about it."""
    r = OSM[name][0]['ring']
    la = sum(p[0] for p in r) / len(r); lo = sum(p[1] for p in r) / len(r)
    return (round(la, 7), round(lo, 7)), K.geo_frame(la, lo, CITY_LAT)


def loc(fr, ring): return K.ring_local(fr, ring)


def part(name, wid):
    for w in OSM[name]:
        if w['id'] == wid: return w['ring']
        for p in w['parts']:
            if p['id'] == wid: return p['ring']
    raise KeyError(wid)


def circle_of(r):
    c = AL.centroid(r); return c, sum(math.dist(c, p) for p in r) / len(r)


# ---------------------------------------------------------------- a wing's facade
def wing_facade(A_, F, ze, bay=4.2, lv_full=FINE, ground_round=True, door_at=None):
    """Yellow brick between red sandstone pilasters, a plinth, a string course and the cornice; per bay a round-arched
    ground-floor opening and a pair of round-arched upper windows (lod0 with surrounds, lod1 flat glass)."""
    L = F.L
    if L < 3: return
    n = max(1, int(L // bay)); b = L / n
    fbox(A_, F, 0, L, AL.PLINTH, 1.0, 0, .12, PLINTH_C, NEAR, top=True)            # the plinth
    fbox(A_, F, 0, L, 5.3, 5.8, 0, .2, RED_SST, NEAR, top=True)                     # the string course
    fbox(A_, F, 0, L, ze - .9, ze, 0, .35, RED_SST2, NEAR, top=True, bottom=True)   # the cornice
    for k in range(n + 1):                                                           # the pilasters
        s = min(L - .35, max(.35, k * b))
        fbox(A_, F, s - .35, s + .35, 1.0, ze - .9, 0, .14, RED_SST, NEAR, top=False)
    for k in range(n):
        s = (k + .5) * b
        if b < 2.4: continue
        door = door_at is not None and abs(s - door_at) < b / 2
        w0 = min(2.0, b * .5)
        window(A_, F, s, .3 if door else 1.2, w0, 3.6 if door else 3.0, 'round' if ground_round else 'rect', frame=RED_SST, glass=GLASS,
               fw=.25, fd=.16, lv_flat=(1,), lv_full=lv_full, mull=1 if not door else 0, transom=2.0 if not door else None, mcol=FRAME)
        for o in (-.36, .36):
            window(A_, F, s + o * min(1.6, b * .38) * 1.6, 6.6, min(.9, b * .2), 2.6, 'round', frame=RED_SST, glass=GLASS_W, fw=.16,
                   fd=.12, lv_flat=(1,), lv_full=lv_full, mull=0, transom=1.8, mcol=FRAME)


class Two:
    """A_ with every face drawn both ways (small roof pieces whose winding is fiddly to get right by hand)."""
    def __init__(s, A_): s.A = A_; s.m = A_.m
    def face(s, pts, col, lv=ALL): s.A.face(pts, col, lv); s.A.face(pts[::-1], col, lv)
    def fan(s, pts, col, lv=ALL): s.A.fan(pts, col, lv); s.A.fan(pts[::-1], col, lv)


def gabled_dormer(A_, c, ang, z, w, d, h, col_roof, col_wall):
    A_ = Two(A_)
    """A small gabled dormer on a roof slope: its front at c (on the eave line, z up), facing ang (outward)."""
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    P = lambda a, b, zz: (c[0] + u[0] * a + v[0] * b, c[1] + u[1] * a + v[1] * b, zz)
    # cheeks and front
    A_.face([P(0, -w / 2, z), P(0, w / 2, z), P(0, w / 2, z + h), P(0, -w / 2, z + h)][::-1], col_wall, NEAR)
    A_.face([P(0, -w / 2, z + h), P(0, w / 2, z + h), P(0, 0, z + h + w * .45)][::-1], col_wall, NEAR)
    F = Frame(P(0, w / 2, 0)[:2], P(0, -w / 2, 0)[:2])
    A_.fan([F.P(w * .2, z + .25, .06), F.P(w * .8, z + .25, .06), F.P(w * .8, z + h - .2, .06), F.P(w * .2, z + h - .2, .06)], GLASS_W, NEAR)
    for sg in (-1, 1):
        A_.face([P(0, sg * w / 2, z), P(-d, sg * w / 2, z + h), P(0, sg * w / 2, z + h)][::sg], col_wall, NEAR)
        rface(A_, [P(.3, sg * (w / 2 + .2), z + h - .15), P(-d, sg * (w / 2 + .2), z + h - .15), P(-d, 0, z + h + w * .45), P(.3, 0, z + h + w * .45)][::(-sg)], col_roof, NEAR)


def chimney(A_, c, z0, z1, w=.9):
    AL.box(A_, c, 0, w, w * .7, z0, z1, '#7d4d3e', NEAR)
    AL.box(A_, c, 0, w + .2, w * .7 + .2, z1, z1 + .25, '#6a4034', FINE)


# ================================================================ the Hauptbahnhof
def hbf():
    anchor, fr = site('hbf')
    A_ = A('os_town_hbf')
    nw = loc(fr, part('hbf', 298306072)); nstrip = loc(fr, part('hbf', 305062541)); hall = loc(fr, part('hbf', 298306071))
    sw = loc(fr, part('hbf', 298306070)); send = loc(fr, part('hbf', 305062540)); east = loc(fr, part('hbf', 404136090))
    tn, rn = circle_of(loc(fr, part('hbf', 404136076))); ts, rs = circle_of(loc(fr, part('hbf', 404136082)))
    WE = 11.5   # the wings' eaves
    # ---- the wings: walls, facades on every face longer than 6 m, roofs over their oriented boxes
    for ring, ridge, rc, dormers in ((nw, 18.5, TILE_DARK, 'band'), (sw, 18.0, TILE_RED, 'gabled'), (send, 17.5, TILE_RED, None), (east, 0, TILE_DARK, None)):
        ze = WE if ridge else 10.5
        walls(A_, ring, AL.PLINTH, ze, YBRICK, ALL, top=not ridge)
        for F in edge_frames(ccw(ring)):
            if F.L > 6: wing_facade(A_, F, ze)
        if not ridge: continue
        c, ang, L, W = obb(ring)
        roof(A_, c, ang, L, W, ze, ridge, rc, None, ALL, kind='hip', hip=min(L / 2 - .1, W / 2), ov=.45, ov_end=.45)
        u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
        front = -1 if (v[0] * -1 + v[1] * -.3) < 0 else 1   # (the slope facing the forecourt: west / south-west)
        if dormers == 'band':   # the north wing's long glazed dormer band on its forecourt slope (Panorama-os-hbf.jpg)
            A2 = Two(A_)
            slope = (ridge - ze) / (W / 2)
            dd = W / 2 - 1.6; z0 = ze + (W / 2 - dd) * slope; z1 = z0 + 1.7
            P = lambda a, b, zz: (c[0] + u[0] * a + v[0] * b * front, c[1] + u[1] * a + v[1] * b * front, zz)
            a0, a1 = -L * .38, L * .38
            q = [P(a0, dd, z0), P(a1, dd, z0), P(a1, dd, z1), P(a0, dd, z1)]
            A2.face(q if front > 0 else q[::-1], '#5b5048', NEAR)
            k = 14
            for j in range(k):   # its windows
                t0, t1 = a0 + (a1 - a0) * (j + .12) / k, a0 + (a1 - a0) * (j + .88) / k
                q = [P(t0, dd + .05, z0 + .25), P(t1, dd + .05, z0 + .25), P(t1, dd + .05, z1 - .25), P(t0, dd + .05, z1 - .25)]
                A2.face(q if front > 0 else q[::-1], GLASS_W, NEAR)
            dz = (dd - (W / 2 - 1.6 - (z1 - z0) / slope))
            q = [P(a0, dd, z1), P(a1, dd, z1), P(a1, dd - (z1 - z0) / slope, z1), P(a0, dd - (z1 - z0) / slope, z1)]
            A2.face(q if front < 0 else q[::-1], '#5b5048', NEAR)
            for e in (a0, a1):
                q = [P(e, dd, z0), P(e, dd, z1), P(e, dd - (z1 - z0) / slope, z1)]
                A2.face(q if (e > 0) == (front > 0) else q[::-1], '#5b5048', NEAR)
            chimney(A_, P(-L * .25, 1.0, 0)[:2], ridge - 2, ridge + 1.4); chimney(A_, P(L * .2, -1.0, 0)[:2], ridge - 2, ridge + 1.4)
        elif dormers == 'gabled':   # the south wing's gabled dormers (Hauptbahnhof (18. Aug 2025)-2.jpg)
            slope = (ridge - ze) / (W / 2)
            n = int(L * .7 // 6)
            for j in range(n):
                a = -L * .35 + (j + .5) * L * .7 / n
                for sg in (1, -1):
                    cc = (c[0] + u[0] * a + v[0] * sg * (W / 2 - .9), c[1] + u[1] * a + v[1] * sg * (W / 2 - .9))
                    gabled_dormer(A_, cc, math.atan2(v[1] * sg, v[0] * sg), ze + .9 * slope, 2.2, 1.6, 1.5, TILE_RED, '#d9d2c0')
            chimney(A_, (c[0] + u[0] * L * .2, c[1] + u[1] * L * .2), ridge - 2, ridge + 1.6)
            chimney(A_, (c[0] - u[0] * L * .1, c[1] - u[1] * L * .1), ridge - 2, ridge + 1.6)
    # ---- the north wing's flat front strip: a canopy on slim posts before the shop fronts
    walls(A_, nstrip, 3.7, 4.2, CANOPY, ALL, top=True)
    A_.fan([(p[0], p[1], 3.7) for p in ccw(nstrip)][::-1], CANOPY_UNDER, NEAR)
    for F in edge_frames(ccw(nstrip)):
        if F.L < 8: continue
        for k in range(int(F.L // 5.5) + 1):
            s = min(F.L - .3, .3 + k * 5.5)
            fbox(A_, F, s - .09, s + .09, 0, 3.7, -.35, -.17, STEEL, NEAR, top=False)
    # ---- the entrance hall: walls, the gabled roof, the front gable
    HE, HR = 15.0, 24.0
    walls(A_, hall, AL.PLINTH, HE, RED_SST, ALL)
    c, ang, L, W = obb(hall)
    roof(A_, c, ang, L, W, HE, HR, TILE_DARK, RED_SST, ALL, kind='gable', ov=.5, ov_end=.3)
    for F in edge_frames(ccw(hall)):   # the hall's side windows (tall, round-arched) where they show
        if F.L > 12:
            for k in range(3):
                window(A_, F, F.L * (k + 1) / 4, 6.0, 2.4, 7.0, 'round', frame=RED_SST2, glass=GLASS, fw=.3, fd=.2, lv_flat=(1,), lv_full=FINE, mull=1, transom=4.5, mcol=FRAME)
    # the front: the hall's west edge (the one nearest the forecourt)
    # (the front is mapped as a few short segments between the two turrets: one plane from the north corner to the
    #  south one, its outward side to the forecourt)
    front = [q for q in hall if q[0] < -2.0]
    pn = max(front, key=lambda q: q[1]); ps = min(front, key=lambda q: q[1])
    G = Frame(pn, ps)
    gw = G.L; mid = gw / 2
    # the gable above the eaves (red sandstone), its yellow brick field and its coping
    gable_face(A_, G, 0, gw, HE, [(0, 0), (1, 0), (.5, HR - HE)], RED_SST, d=.0, lv=ALL)
    gable_face(A_, G, gw * .18, gw * .82, HE + .8, [(0, 0), (1, 0), (.5, (HR - HE - .8) * .64)], YBRICK, d=.03, lv=NEAR)
    for sg in (0, 1):   # the coping along the gable's two rakes
        a = G.P(0 if sg == 0 else gw, HE, 0); b = G.P(mid, HR, 0)
        dx, dy = b[0] - a[0], b[1] - a[1]
        AL.slab(A_, [add3(a, G.n, .45, 0), add3(b, G.n, .45, 0), add3(b, G.n, -.2, 0), add3(a, G.n, -.2, 0)][::(1 if sg else -1)], .55, RED_SST2, NEAR)
    ww = gw * .64
    for a0, a1 in ((-.4, mid - ww / 2 - .9), (mid + ww / 2 + .9, gw + .4)):   # the cornice, either side of the arch
        fbox(A_, G, a0, a1, HE - .8, HE + .1, 0, .45, RED_SST2, NEAR, top=True, bottom=True)
    # the great round-arched window, with its archivolt; the entrance below it
    ww, wz, wh = gw * .64, 5.4, 13.2
    window(A_, G, mid, wz, ww, wh, 'round', frame=RED_SST2, glass=GLASS_BIG, fw=.8, fd=.45, lv_flat=(1, 2), lv_full=FINE, mull=3, transom=None, mcol=FRAME, seg=12)
    for zt in (wz + 3.6, wz + 7.4):   # its transoms (lod0)
        fbox(A_, G, mid - ww / 2, mid + ww / 2, zt - .07, zt + .07, 0, .16, FRAME, FINE)
    fbox(A_, G, mid - ww / 2 - .3, mid + ww / 2 + .3, 0, 4.4, 0, .12, '#3b3631', NEAR)   # the entrance's glazing and doors
    for k in range(6):
        s0 = mid - ww / 2 + ww * (k + .1) / 6
        fbox(A_, G, s0, s0 + ww / 6 * .8, .1, 3.9, .12, .16, GLASS_W, FINE, top=False)
    # the clock in the window (OSM node 1950099033)
    cz = wz + 6.3
    disc(A_, G, mid, cz, 1.25, CLOCK_RING, d=.55, seg=20, lv=NEAR)
    disc(A_, G, mid, cz, 1.05, CLOCK, d=.6, seg=20, lv=ALL)
    for a, l, w in ((math.radians(62), .55, .1), (math.radians(-28), .85, .07)):   # the hands (ten past two)
        AL.spoke(A_, G, mid, cz, 0, l, a, w, HANDS, d=.64, lv=FINE)
    # the pinnacles either side of the gable: square piers, then stone spires (Eingangsportal … 01.jpg)
    for s in (.2, gw - .2):
        fbox(A_, G, s - 1.0, s + 1.0, AL.PLINTH, HE + 5.5, -.6, .9, RED_SST, ALL, top=True)
        cpt = G.P(s, 0, .15)
        AL.box(A_, cpt[:2], math.atan2(G.t[1], G.t[0]), 1.5, 1.5, HE + 5.5, HE + 6.4, RED_SST2, NEAR)
        pyramid(A_, poly(cpt[:2], 1.0, 8, math.pi / 8), HE + 6.4, HE + 10.2, RED_SST2, NEAR)
        pyramid(A_, poly(cpt[:2], 1.0, 4, math.atan2(G.t[1], G.t[0]) + math.pi / 4), HE + 5.5, HE + 8.5, RED_SST2, (2,))
    # the crowning at the apex: a pedestal and its round top
    apex = G.P(mid, 0, -.3)
    AL.box(A_, apex[:2], math.atan2(G.t[1], G.t[0]), 2.2, 1.6, HR - 1.2, HR + 1.4, RED_SST2, ALL)
    lathe(A_, apex[:2], [(1.0, 0), (1.1, .3), (.8, .6), (.95, 1.3), (.5, 1.8), (.15, 2.1), (0, 2.3)], 10, RED_SST2, NEAR, z=HR + 1.4)
    # ---- the round turret south of the gable (and the stair turret north), conical roofs
    lathe(A_, tn, [(rn, AL.PLINTH), (rn, WE), (0, WE)], 12, RED_SST, ALL)   # (the north stair turret, behind the pier: under the wing's eaves)
    for (tc, r, ztop, roofz) in ((ts, rs * 1.25, 13.0, 5.5),):
        lathe(A_, tc, [(r, AL.PLINTH), (r, ztop)], 16, RED_SST, ALL)
        lathe(A_, tc, [(r + .25, ztop - .7), (r + .35, ztop), (r + .45, ztop + .05)], 16, RED_SST2, NEAR)
        lathe(A_, tc, [(r + .5, ztop), (r * .25, ztop + roofz * .85), (0, ztop + roofz)], 16, TILE_DARK, ALL)
        lathe(A_, tc, [(.08, ztop + roofz), (.05, ztop + roofz + 1.2), (0, ztop + roofz + 1.3)], 4, '#3a3d40', FINE)
        for k in range(5):   # its windows (two storeys), on the forecourt side
            a = math.radians(140 + k * 25)
            F = Frame((tc[0] + r * math.cos(a - .12), tc[1] + r * math.sin(a - .12)), (tc[0] + r * math.cos(a + .12), tc[1] + r * math.sin(a + .12)), -1)
            for z in (1.4, 6.6):
                window(A_, F, F.L / 2, z, .9, 2.4, 'rect', frame=RED_SST2, glass=GLASS_W, fw=.15, fd=.1, lv_flat=(1,), lv_full=FINE, transom=1.7, mcol=FRAME)
    # ---- the entrance canopy (OSM 149429458): a dark flat slab, the sign fascia round its edge, two posts
    can = loc(fr, OSM['hbf'][1]['ring'])
    walls(A_, can, 4.4, 5.0, CANOPY, ALL, top=True)
    A_.fan([(p[0], p[1], 4.4) for p in ccw(can)][::-1], CANOPY_UNDER, ALL)
    for F in edge_frames(ccw(can)):
        if F.L < 6: continue
        fbox(A_, F, F.L * .2, F.L * .8, 4.45, 4.95, .02, .06, FASCIA, NEAR, top=False)
        fbox(A_, F, F.L * .27, F.L * .73, 4.58, 4.82, .06, .08, SIGN, FINE, top=False)   # the welcome board's lettering band (no text)
        far = max(range(len(can)), key=lambda i: math.dist(can[i], AL.centroid(hall)))
    cc = AL.centroid(can); hc = AL.centroid(hall)
    for k in (-1, 1):   # two posts near its outer edge
        dvec = (cc[0] - hc[0], cc[1] - hc[1]); dl = math.hypot(*dvec); dvec = (dvec[0] / dl, dvec[1] / dl)
        pp = (cc[0] + dvec[0] * 2.5 - dvec[1] * k * 4.0, cc[1] + dvec[1] * 2.5 + dvec[0] * k * 4.0)
        lathe(A_, pp, [(.16, 0), (.16, 4.4)], 8, STEEL, NEAR)
    plan = ccw(loc(fr, OSM['hbf'][0]['ring']))
    return A_, anchor, plan, [can, nstrip]


def add3(p, n, k, dz):
    return (p[0] + n[0] * k, p[1] + n[1] * k, p[2] + dz)


def bahnsteig(idx):
    """A platform roof (OSM building=roof): a raised platform under it, one row of columns, a flat steel roof."""
    w = OSM['hbf'][idx]
    r = w['ring']; la = sum(p[0] for p in r) / len(r); lo = sum(p[1] for p in r) / len(r)
    fr = K.geo_frame(la, lo, CITY_LAT)
    ring = ccw(K.ring_local(fr, r))
    A_ = A(f"os_town_bahnsteig_{'ab'[idx - 2]}")
    c, ang, L, W = obb(ring)
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    walls(A_, ring, 4.3, 4.75, CANOPY, ALL, top=True)
    A_.fan([(p[0], p[1], 4.3) for p in ring][::-1], CANOPY_UNDER, NEAR)
    AL.box(A_, c, ang, L * .98, max(3, W * .55), AL.PLINTH, .76, CONCRETE, ALL)   # the platform
    n = int(L // 13)
    for k in range(n + 1):
        a = -L / 2 + 4 + (L - 8) * k / max(1, n)
        p = (c[0] + u[0] * a, c[1] + u[1] * a)
        lathe(A_, p, [(.18, .76), (.18, 4.3)], 6, STEEL, NEAR)
        AL.box(A_, p, ang + math.pi / 2, max(3, W * .8), .3, 3.95, 4.3, STEEL, FINE)   # its cross beam
    return A_, (round(la, 7), round(lo, 7)), ring, []


# ================================================================ the Altstadt's extras
def _route_ll():
    import re
    t = open(os.path.join(K.ROOT, 'routes', 'parks', 'osnabrueck.gpx')).read()
    return [(float(a), float(b)) for a, b in re.findall(r'lat="([\d.]+)"\s+lon="([\d.]+)"', t)]


ROUTE_LL = _route_ll()


def route_d(fr, p):
    """Distance (m) from local point p (frame fr) to the lap's line."""
    pts = [fr(la, lo) for la, lo in ROUTE_LL]
    pts = [q for q in pts if abs(q[0] - p[0]) < 400 and abs(q[1] - p[1]) < 400]
    best = 1e9
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1
        t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        best = min(best, math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t))
    return best


def axes_row(A_, F, z, h, n, wcol, frame, kind='rect', s0=0.0, s1=None, fw=.2):
    s1 = F.L if s1 is None else s1
    for k in range(n):
        window(A_, F, s0 + (s1 - s0) * (k + .5) / n, z, min(1.25, (s1 - s0) / n * .42), h, kind, frame=frame, glass=wcol, fw=fw, fd=.14,
               lv_flat=(1,), lv_full=FINE, mull=1, transom=h * .68, mcol='#e8e4da')


def pediment(A_, F, s0, s1, z, rise, col, d0=0.0, d1=.5, oculus=None):
    """A triangular pediment standing proud of a wall: its tympanum, the raking cornices, the cornice beneath."""
    m = (s0 + s1) / 2
    A_.face([F.P(s0, z, d1), F.P(s1, z, d1), F.P(m, z + rise, d1)][::-1], col, ALL)
    for (a, b) in ((s0, m), (m, s1)):   # the roof of the pediment back to the wall (its rakes)
        za, zb = z + (rise if a == m else 0), z + (rise if b == m else 0)
        A_.face([F.P(a, za, d1), F.P(b, zb, d1), F.P(b, zb, d0 - .8), F.P(a, za, d0 - .8)], shade_(col, .9), ALL)
    fbox(A_, F, s0 - .3, s1 + .3, z - .45, z, d0, d1 + .2, shade_(col, .92), NEAR)
    if oculus: disc(A_, F, m, z + rise * .4, oculus, GLASS_W, d=d1 + .05, seg=12, lv=NEAR)


def shade_(col, k):
    r, g, b = K.rgb(col); return (r * k, g * k, b * k)


def classic(key, name, storeys, sh, rise, wall, roofc, front_fn=None, axis=3.3, base=0.0, kind='hip', long_sides=False):
    """A listed house on its OSM footprint: walls to the eaves, a cornice, rows of windows on every face over 5 m, a
    hipped (or gabled) roof over its oriented box; front_fn(A_, F, ze) dresses the face nearest the route."""
    anchor, fr = site(key)
    ring = ccw(loc(fr, OSM[key][0]['ring']))
    A_ = A(name)
    ze = base + storeys * sh
    walls(A_, ring, AL.PLINTH, ze, wall, ALL)
    faces = [F for F in edge_frames(ring) if F.L > 5]
    front = min(faces, key=lambda F: route_d(fr, F.P(F.L / 2, 0)[:2]))
    dressed = sorted(faces, key=lambda F: -F.L)[:2] if long_sides else [front]
    for F in faces:
        fbox(A_, F, 0, F.L, ze - .7, ze, 0, .35, shade_(wall, .9), NEAR, bottom=True)
        fbox(A_, F, 0, F.L, AL.PLINTH, base + .9, 0, .12, shade_(wall, .85), NEAR)
        if F in dressed and front_fn: continue
        n = max(1, round(F.L / axis))
        for k in range(storeys):
            axes_row(A_, F, base + 1.0 + k * sh, sh * .55, n, GLASS_W, shade_(wall, 1.06))
    if front_fn:
        near = min(dressed, key=lambda F: route_d(fr, F.P(F.L / 2, 0)[:2]))
        for F in dressed: front_fn(A_, F, ze, F is near) if long_sides else front_fn(A_, F, ze)
    c, ang, L, W = obb(ring)
    roof(A_, c, ang, L, W, ze, ze + rise, roofc, wall, ALL, kind=kind, hip=min(L / 2 - .1, W / 2), ov=.4, ov_end=.4)
    return A_, anchor, ring, []


TILE = '#9a4f3a'; SST_OCHRE = '#c9ae7c'; SST_GREY = '#b6a684'; RUBBLE = '#978a74'


def tenge():
    """Haus Tenge (Krahnstraße, 1813-14, classicist): three storeys of sandstone under a hipped roof; seven axes, the
    middle three a shallow risalit with four giant pilasters and a pediment with an oculus (Commons "Haus Tenge,
    Osnabrück 2008.jpg"; de.wikipedia "Haus Tenge")."""
    def front(A_, F, ze):
        n = 7; ax = F.L / n; m = F.L / 2
        fbox(A_, F, m - 1.5 * ax, m + 1.5 * ax, AL.PLINTH, ze, 0, .3, SST_OCHRE, ALL, top=False)   # the risalit
        for k in range(4):   # its four pilasters, from the first floor up
            s = m - 1.5 * ax + k * ax
            fbox(A_, F, s - .3, s + .3, 4.6, ze - .7, .3, .5, shade_(SST_OCHRE, 1.04), NEAR)
        fbox(A_, F, 0, F.L, 4.2, 4.6, 0, .3, shade_(SST_OCHRE, .92), NEAR)   # the band over the ground floor
        for k in range(n):
            s = (k + .5) * ax; d = .3 if abs(s - m) < 1.5 * ax else 0
            G = F
            window(A_, G, s, 1.0, 1.1, 2.4 if abs(s - m) > .1 else 2.9, 'rect' if abs(s - m) > .1 else 'round', frame=shade_(SST_OCHRE, 1.06),
                   glass=GLASS_W if abs(s - m) > .1 else '#4a3a30', fw=.2, fd=.14 + d, lv_flat=(1,), lv_full=FINE, mull=1, transom=1.7, mcol='#e8e4da')
            for z, h, kd in ((5.0, 2.5, 'round' if abs(s - m) < 1.5 * ax else 'rect'), (9.0, 2.2, 'rect')):
                window(A_, G, s, z, 1.1, h, kd, frame=shade_(SST_OCHRE, 1.06), glass=GLASS_W, fw=.2, fd=.14 + d, lv_flat=(1,), lv_full=FINE,
                       mull=1, transom=h * .7, mcol='#e8e4da')
        pediment(A_, F, m - 1.5 * ax - .2, m + 1.5 * ax + .2, ze, 3.0, SST_OCHRE, 0, .55, oculus=.45)
    return classic('tenge', 'os_town_tenge', 3, 4.1, 5.0, SST_OCHRE, TILE, front)


def kanzlei():
    """The Bischöfliche Kanzlei (1782-85): a free-standing two-storey sandstone building under a hipped roof (red tiles,
    OSM roof:colour red, 2 roof levels); three-axis centre risalits on its long sides with a triangular pediment (the
    one to Hasestraße with three vases on it), single-axis risalits on the short sides; lisenes and cornice bands
    (de.wikipedia "Bischöfliche Kanzlei"; OSM way 237650159)."""
    def front(A_, F, ze, vases=True):
        n = max(5, round(F.L / 3.4)); n += (n + 1) % 2; ax = F.L / n; m = F.L / 2
        fbox(A_, F, m - 1.5 * ax, m + 1.5 * ax, AL.PLINTH, ze, 0, .45, SST_GREY, ALL, top=False)
        for s in (.3, F.L - .3, m - 1.5 * ax + .3, m + 1.5 * ax - .3):   # the lisenes
            fbox(A_, F, s - .3, s + .3, 1.0, ze - .7, .45 if abs(s - m) < 1.6 * ax else 0, .6 if abs(s - m) < 1.6 * ax else .15, shade_(SST_GREY, 1.05), NEAR)
        fbox(A_, F, 0, F.L, 5.0, 5.35, 0, .3, shade_(SST_GREY, .92), NEAR)
        for k in range(n):
            s = (k + .5) * ax; d = .45 if abs(s - m) < 1.5 * ax else 0
            door = abs(s - m) < .1
            window(A_, F, s, .9 if door else 1.6, 1.3, 3.0 if door else 2.4, 'rect', frame=shade_(SST_GREY, 1.06), glass='#4a3a30' if door else GLASS_W,
                   fw=.2, fd=.14 + d, lv_flat=(1,), lv_full=FINE, mull=0 if door else 1, transom=1.8, mcol='#e8e4da')
            window(A_, F, s, 6.0, 1.3, 2.6, 'rect', frame=shade_(SST_GREY, 1.06), glass=GLASS_W, fw=.2, fd=.14 + d, lv_flat=(1,), lv_full=FINE, mull=1, transom=1.9, mcol='#e8e4da')
        pediment(A_, F, m - 1.5 * ax - .1, m + 1.5 * ax + .1, ze, 2.6, SST_GREY, .45, .75)
        for k in ((-1, 0, 1) if vases else ()):   # the three vases
            pt = F.P(m + k * 1.5 * ax, 0, .5)[:2]; z0 = ze + (2.6 if k == 0 else .2)
            lathe(A_, pt, [(.3, 0), (.3, .25), (.18, .35), (.38, .8), (.2, 1.2), (.28, 1.35), (0, 1.5)], 8, SST_GREY, NEAR, z=z0)
        # the double-flight stair to the main door
        if not vases: return
        for sg in (-1, 1):
            fbox(A_, F, m + sg * .9 - 1.0, m + sg * .9 + 1.0, AL.PLINTH, .45, .75, 2.4, shade_(SST_GREY, .9), NEAR)
        fbox(A_, F, m - 1.9, m + 1.9, AL.PLINTH, .9, .75, 1.6, shade_(SST_GREY, .9), NEAR)
    return classic('kanzlei', 'os_town_kanzlei', 2, 4.6, 6.0, SST_GREY, TILE, front, base=.8, long_sides=True)


def buergergehorsam():
    """The Bürgergehorsam (1517-19, raised 1542): a round defence tower of rubble sandstone on the Wall, walls up to 3.5 m
    thick, big gun loops, a door on the first floor (an iron spiral stair, 1977), a steep tiled roof (de.wikipedia
    "Bürgergehorsam (Osnabrück)"; Kunstdenkmäler 1907; OSM way 183028249: tower, 3 levels, stone, red pyramidal roof)."""
    anchor, fr = site('buergergehorsam')
    ring = ccw(loc(fr, OSM['buergergehorsam'][0]['ring']))
    c, r = circle_of(ring)
    A_ = A('os_town_buergergehorsam')
    zt = 12.5
    lathe(A_, c, [(r + .3, AL.PLINTH), (r + .3, 1.0), (r, 1.4), (r, zt)], 16, RUBBLE, ALL)
    lathe(A_, c, [(r + .35, zt - .3), (r + .4, zt), (0.0001, zt + .01)], 16, shade_(RUBBLE, .9), NEAR)
    lathe(A_, c, [(r + .55, zt), (r * .2, zt + 9.0), (0, zt + 9.6)], 16, TILE, ALL)
    lathe(A_, c, [(.08, zt + 9.6), (.05, zt + 10.6), (0, zt + 10.7)], 4, '#3a3d40', FINE)
    for k in range(6):   # the gun loops (two rows) and the first-floor door
        a = k * math.pi / 3 + .3
        F = Frame((c[0] + r * math.cos(a - .1), c[1] + r * math.sin(a - .1)), (c[0] + r * math.cos(a + .1), c[1] + r * math.sin(a + .1)), -1)
        for z in ((3.0, 7.5) if k % 2 else (5.2, 9.8)):
            window(A_, F, F.L / 2, z, .45, .7, 'oval', glass='#1e2023', lv_flat=(1,), lv_full=FINE)
    F = Frame((c[0] + r, c[1] - .6), (c[0] + r, c[1] + .6), -1)
    window(A_, F, .6, 4.2, 1.1, 2.2, 'round', frame=shade_(RUBBLE, 1.1), glass='#4a3a30', lv_flat=(1,), lv_full=FINE)
    return A_, anchor, ring, []


def to_latlon(anchor, x, y): return round(anchor[0] + y / KM, 7), round(anchor[1] + x / KX, 7)


def main():
    K.reset(2026)
    built = {'hbf': hbf(), 'bahnsteig_a': bahnsteig(2), 'bahnsteig_b': bahnsteig(3), 'tenge': tenge(), 'kanzlei': kanzlei(),
             'buergergehorsam': buergergehorsam()}
    assets, anchors = {}, {}
    for key, (A_, anchor, plan, extra) in built.items():
        assets[A_.name] = tuple(A_.objs())
        anchors[A_.name] = {'lat': anchor[0], 'lon': anchor[1], 'plan': [[round(p[0], 2), round(p[1], 2)] for p in plan],
                            'extra': [[[round(p[0], 2), round(p[1], 2)] for p in e] for e in extra], 'tris': [M.tris() for M in A_.m]}
    stats = K.export_lods('models/osnabrueck/town.json', assets, scale=50,
                          note='Osnabrück station quarter and Altstadt extras (tools/blender/osnabrueck/town.py). Footprints © OpenStreetMap contributors (ODbL).')
    js = ['// Generated by tools/blender/osnabrueck/town.py — do not edit. Each town kit model: its anchor (the kit\'s origin, its',
          '// foot), the outline it replaces in the city data and any further outlines it covers (metres east, north of the anchor).',
          'export const TOWN = {']
    for n, a in anchors.items():
        js.append(f"  {n}: {{ lat: {a['lat']}, lon: {a['lon']}, plan: {json.dumps(a['plan'], separators=(',', ':'))}, extra: {json.dumps(a['extra'], separators=(',', ':'))} }},")
    js.append('};')
    open(os.path.join(K.ROOT, 'js', 'world', 'toolbox', 'city', 'osnabrueck', 'town-plans.js'), 'w').write('\n'.join(js) + '\n')
    for n, a in anchors.items(): print(f"  {n}: {a['lat']}, {a['lon']}  tris {a['tris']}")


if __name__ == '__main__': main()
