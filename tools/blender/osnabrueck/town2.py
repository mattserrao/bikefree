"""Osnabrück · town2 — work package G of Osnabrück v2 (docs/osnabrueck/AGENTS.md): more of the Altstadt and the station
quarter (models/osnabrueck/town2.json, three authored LODs each), placed by js/world/toolbox/landmarks/osnabrueck/town2.js.
It builds on package C's town kit (town.py: its helpers) and on package A's altstadt.py primitives.

  os_town2_ledenhof      the Ledenhof (Am Ledenhof): the 14th-century Steinwerk (9.15 × 9.13 m, raised to seven storeys,
                         white-limed rubble, a steep saddle roof), the palas with its two Welsch gables (three tiers of
                         quarter-round shoulders and a round top, golden balls, the yellow-and-white diamond plaster, grey
                         quoins), its dormers, and the late-16th-century polygonal stair tower (red-and-white diamond plaster,
                         a copper-green welsche Haube)
  os_town2_landgericht   the Landgericht (Neumarkt 2, 1874-78): four storeys of ochre brick with sandstone dressings, the
                         ground floor's round-arched windows, the entrance risalit with its three arches, the dark hipped roofs
  os_town2_stadtwaage    the Stadtwaage (Markt, 1531-32, rebuilt 1553): rubble sandstone, two storeys, the four-step
                         Staffelgiebel to the market with its cornices and a narrow top, the pointed portal, cross windows
  os_town2_dominikaner   the Dominikanerkirche (Kunsthalle; choir 1297, finished in the 15th c.): the two-naved white hall,
                         the long choir, pointed windows in sandstone, buttresses, the steep red roofs with the side gables
  os_town2_steinwerk     a Steinwerk (Bierstraße): the stone house behind its hall, rubble walls, a steep gable roof
  os_town2_stuevehaus    the Stüvehaus (Bergstraße 8, 1862-64, Wilhelm Richard): the Rundbogenstil hospital, three storeys
                         of yellow sandstone, round-arched windows, the centre risalit's low gable
  os_town2_kleinekirche  the Kleine Kirche (Paulskirche, 1682-85, rebuilt 1950-59): the white three-naved church, its west
                         gable with curved shoulders and a round crown with the clock, the pointed niche with the Calvary
                         group (c. 1520), round-arched windows, the slate ridge turret over the west end
  os_town2_ratsgym       the Ratsgymnasium (Schlosswall): the white wings with sandstone dressings and red roofs, the
                         sandstone block with its Weser-Renaissance scroll gable, the slate ridge lantern
  os_town2_pluemersturm  the Plümersturm (Schlosswall): the square sandstone tower and its red pyramid roof
  os_town2_hellingsturm  the Hellingsturm on the Hase: the round rubble tower, its low cap, the Hellingsmauer

Sources (REFERENCES.md, "Altstadt and station quarter", lists them all):
  - OpenStreetMap (© OpenStreetMap contributors, ODbL): footprints, building:parts, levels and roof tags (town2_osm.py).
  - E. Fink, Die Kunstdenkmäler der Provinz Hannover IV, Stadt Osnabrück (1907): the Stadtwage (Fig. 226 and text: rubble
    Staffelgiebel), the Kleine Kirche (text; Fig. 192 the ridge turret), the Dominikanerkloster (Fig. 203 plan), the
    Steinwerk Bierstraße 7 (Figs. 252-253), the Plümersturm (Fig. 310: square), the Hellingsturm (text).
  - de.wikipedia "Ledenhof" (Steinwerk 9.15 × 9.13 m, seven storeys, saddle roof; palas with two Ziergiebel; Deele 4 m high;
    polygonal stair tower, late 16th c.), "Stadtwaage (Osnabrück)" (two storeys, four-step gable, six cornices, pointed
    portal, cross windows), "Stüvehaus", "Kleine Kirche (Osnabrück)", "Kunsthalle Osnabrück".
  - Photographs looked at for forms, proportions and colours: Bundesstiftung Friedensforschung "ledenhof10.jpg",
    "ledenhof20.jpg"; Commons "OsnabrückLedenhof.jpg", "Neumarkt Osnabrück 2014.jpg" (the Landgericht), "Stüvehaus,
    Osnabrück.jpg", "Osnabrueck Kleine Kirche 07.jpg", "OSRatsgymnasium.JPG", "Hellingsturm Osnabrück.jpg"; the city's walk
    leaflet "Eine Stunde Frieden" (erleben.osnabrueck.de: the Stadtwaage beside the Rathaus, the Kunsthalle, the Ledenhof).
  - Heights with no published figure are scaled from those photographs (people, doors, storeys); each is noted below.

    $BLENDER_PY tools/blender/osnabrueck/town2.py        (the Blender Python module: see kitlib.py)
    python3 tools/blender/osnabrueck/town2_osm.py        (re-cut the OSM footprints from the city build's tile cache)
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitlib as K
import altstadt as AL
from altstadt import A, ALL, NEAR, FINE, walls, fbox, window, roof, rface, lathe, pyramid, obb, ccw, poly, edge_frames, Frame, disc, gable_face, figure
import town as T
from town import route_d, axes_row, shade_, gabled_dormer, chimney, Two

HERE = os.path.dirname(os.path.abspath(__file__))
OSM = json.load(open(os.path.join(HERE, 'town2_osm.json')))['heroes']
CITY_LAT = T.CITY_LAT
P0 = AL.PLINTH

TILE = '#9a4f3a'; TILE2 = '#8f4733'; SLATE = '#474c52'; COPPER = '#6f9d86'; GOLD = '#c9a54a'
GLASS_W = T.GLASS_W; GLASS = T.GLASS; DOOR = '#5a3a28'; WHITE_F = '#e8e4da'


def site(key, idx=0):
    r = OSM[key][idx]['ring']
    la = sum(p[0] for p in r) / len(r); lo = sum(p[1] for p in r) / len(r)
    return (round(la, 7), round(lo, 7)), K.geo_frame(la, lo, CITY_LAT)


def raw(fr, key, idx=0):
    """The OSM ring in local metres, in its own order (the plan sketches' vertex numbers), without the closing point."""
    return [fr(la, lo) for la, lo in OSM[key][idx]['ring']][:-1]


def ring_of(fr, key, idx=0): return ccw(K.ring_local(fr, OSM[key][idx]['ring']))


def part_ring(fr, key, pid):
    for p in OSM[key][0]['parts']:
        if p['id'] == pid: return ccw(K.ring_local(fr, p['ring']))
    raise KeyError(pid)


def nearest_face(fr, ring, min_len=5.0):
    faces = [F for F in edge_frames(ccw(ring)) if F.L >= min_len]
    return min(faces, key=lambda F: route_d(fr, F.P(F.L / 2, 0)[:2]))


def out_frame(a, b, inside):
    """The wall frame a–b facing away from the point `inside`."""
    F = Frame(a, b)
    m = F.P(F.L / 2, 0)
    return F if (inside[0] - m[0]) * F.n[0] + (inside[1] - m[1]) * F.n[1] < 0 else Frame(b, a)


def rect(F, depth):
    """The rectangle behind the wall F, depth deep (counter-clockwise)."""
    return ccw([F.P(0, 0)[:2], F.P(F.L, 0)[:2], F.P(F.L, 0, -depth)[:2], F.P(0, 0, -depth)[:2]])


def depth_behind(F, ring):
    return max(-((p[0] - F.o[0]) * F.n[0] + (p[1] - F.o[1]) * F.n[1]) for p in ring)


def deco_gable(A_, F, s0, s1, ze, outline, col, cope, d=.02, th=.35, lv=ALL, cope_lv=NEAR):
    """A free-standing ornamental gable on wall F (s0..s1, from ze): its face, its back toward the roof, and the coping
    round its edge. outline: [(t, dz)], t 0..1 across, counter-clockwise seen from outside, (0, 0) → (1, 0) first."""
    W = s1 - s0
    pts = [F.P(s0 + W * t, ze + dz, d) for t, dz in outline]
    A_.fan(pts, col, lv)
    A_.fan([F.P(s0 + W * t, ze + dz, -th) for t, dz in outline][::-1], col, NEAR)
    n = len(outline)
    for i in range(1, n):
        j = (i + 1) % n
        p0, p1 = F.P(s0 + W * outline[i][0], ze + outline[i][1], d + .06), F.P(s0 + W * outline[j][0], ze + outline[j][1], d + .06)
        p2, p3 = F.P(s0 + W * outline[j][0], ze + outline[j][1], -th - .02), F.P(s0 + W * outline[i][0], ze + outline[i][1], -th - .02)
        A_.face([p0, p3, p2, p1], cope, cope_lv)


def quarter(x0, z0, x1, z1, n=4):
    """A convex quarter-round shoulder from (x0, z0) (outer, low) to (x1, z1) (inner, high), half-widths from the middle."""
    return [(x1 + (x0 - x1) * math.cos(math.pi / 2 * k / n), z0 + (z1 - z0) * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]


def mirror_outline(right):
    """right: [(half-width 0..0.5, dz)] from the eaves corner up to the middle; returns the whole gable outline (t, dz)."""
    r = [(.5 + hw, z) for hw, z in right]
    l = [(.5 - hw, z) for hw, z in right][::-1]
    if r[-1][0] == .5: l = l[1:]
    return [(0, 0), (1, 0)] + r[1:] + l[:-1]


def mass_part(A_, ring, tags, wall, roofc, sh=3.7, trim=None, rows=True, axis=3.4, base=0.0, eaves=None, roof_h=None):
    """A building:part from its OSM tags: walls to its levels, a cornice, window rows, its roof (hipped, gabled,
    half-hipped or flat) over its oriented box."""
    ring = ccw(ring)
    lev = float(tags.get('building:levels', 3)); ze = eaves or base + lev * sh
    shape = tags.get('roof:shape', 'flat'); rh = roof_h if roof_h is not None else float(tags.get('roof:levels', 1)) * 2.9
    trim = trim or shade_(wall, .9)
    walls(A_, ring, P0, ze, wall, ALL, top=shape == 'flat')
    for F in edge_frames(ring):
        if F.L < 3: continue
        fbox(A_, F, 0, F.L, ze - .6, ze, 0, .3, trim, NEAR, bottom=True)
        if rows and F.L > 7:
            n = max(1, round(F.L / axis))
            for k in range(int(lev)):
                for j in range(n):   # (plain windows: no mullions, to keep the kit small)
                    window(A_, F, F.L * (j + .5) / n, base + 1.1 + k * sh, min(1.25, F.L / n * .42), sh * .55, 'rect', frame=trim, glass=GLASS_W, fw=.2, fd=.12, lv_flat=(1,), lv_full=FINE)
    if shape == 'flat': return ze
    c, ang, L, W = obb(ring)
    if shape in ('gabled', 'half-hipped') and tags.get('roof:orientation') == 'across': ang += math.pi / 2; L, W = W, L
    kind = {'hipped': 'hip', 'gabled': 'gable', 'half-hipped': 'half'}.get(shape, 'hip')
    roof(A_, c, ang, L, W, ze, ze + rh, roofc, wall, ALL, kind=kind, hip=min(L / 2 - .1, W / 2) if kind == 'hip' else 1.6, ov=.4, ov_end=.4)
    return ze


# ================================================================ the Ledenhof
LED_Y = '#e9d29a'; LED_Q = '#9c9c98'; LED_RED = '#c98f84'; LED_SW = '#e4e0d6'; SHUTTER = '#6b5a48'


def ledenhof():
    anchor, fr = site('ledenhof')
    full = raw(fr, 'ledenhof')
    A_ = A('os_town2_ledenhof')
    sw = ccw([full[i] for i in (0, 1, 2, 6, 7)])          # the Steinwerk (9.6 × 9.3 m on the map; 9.15 × 9.13 published)
    pal = ccw([full[i] for i in (6, 2, 3, 4, 5)])         # the palas
    # ---- the Steinwerk: seven storeys of limed rubble (eaves 14 m, ridge 20 m: photo "OsnabrückLedenhof.jpg")
    SE, SR = 14.0, 20.0
    walls(A_, sw, P0, SE, LED_SW, ALL)
    c, ang, L, W = obb(sw)
    F_s = out_frame(full[7], full[6], AL.centroid(sw))   # (its south face, beside the palas: the gable side in "ledenhof10.jpg")
    gang = math.atan2(F_s.n[1], F_s.n[0])
    roof(A_, c, gang, L if abs(math.cos(gang - ang)) > .7 else W, W if abs(math.cos(gang - ang)) > .7 else L, SE, SR, TILE, LED_SW, ALL, kind='gable', ov=.3, ov_end=.2)
    for F in edge_frames(sw):
        if F.L < 4: continue
        for k in range(1, 6):   # small deep windows up the storeys, the loading hatches on the south
            window(A_, F, F.L * (.35 if k % 2 else .65), 1.5 + k * 2.2, .7, 1.1, 'rect', frame=shade_(LED_SW, .86), glass='#2e2a26', fw=.12, fd=.1, lv_flat=(1,), lv_full=FINE)
    # ---- the palas: eaves 8.5 m, the Welsch gables 9 m over them (scaled from "ledenhof10.jpg": the 11 m front)
    PE, PR = 8.5, 15.0
    walls(A_, pal, P0, PE, LED_Y, ALL)
    Fs = out_frame(full[4], full[5], AL.centroid(pal))    # the south gable front (edge 4→5)
    Fn = out_frame(full[2], full[3], AL.centroid(pal))    # the north gable (over the Steinwerk's shoulder)
    depth = depth_behind(Fs, pal)
    rc = Fs.P(Fs.L / 2, 0, -depth / 2)[:2]
    roof(A_, rc, math.atan2(-Fs.n[1], -Fs.n[0]), depth, Fs.L, PE, PR, TILE, None, ALL, kind='gable', ov=.35, ov_end=0)
    right = [(.5, 0), (.5, .5)] + quarter(.5, .5, .32, 4.0)[1:] + [(.32, 4.5)] + quarter(.32, 4.5, .14, 6.8)[1:] + [(.14, 7.4)] + \
            [(.14 * math.cos(math.pi / 2 * k / 4), 7.4 + 1.55 * math.sin(math.pi / 2 * k / 4)) for k in range(1, 5)]
    outline = mirror_outline(right)
    for F in (Fs, Fn):
        deco_gable(A_, F, 0, F.L, PE, outline, LED_Y, '#b9b4a8')
        fbox(A_, F, -.1, F.L + .1, PE - .35, PE, 0, .3, '#b9b4a8', NEAR)
        for t in (0, 1):   # the golden balls on the shoulders and the top
            for (hw, z) in ((.5, .6), (.32, 4.6), (.14, 7.5)):
                q = F.P(F.L * (.5 + (hw if t else -hw)), 0, .0)
                lathe(A_, q[:2], [(.0, 0), (.22, .2), (.22, .35), (0, .55)], 6, GOLD, FINE, z=PE + z)
        q = F.P(F.L / 2, 0, -.1); lathe(A_, q[:2], [(0, 0), (.25, .2), (.25, .4), (0, .65)], 6, GOLD, FINE, z=PE + 8.95)
    for F in (Fs,):   # the quoins and the windows (two rows in the gable, shuttered)
        for s in (0, F.L):
            for k in range(7):
                z = .2 + k * 1.2
                fbox(A_, F, s - (.55 if k % 2 else .35) if s else -.05, s + .05 if s else (.55 if k % 2 else .35), z, z + .6, 0, .08, LED_Q, NEAR, top=False)
        for z, w, h, xs, kind in ((1.2, .9, 2.0, (.3, .7), 'rect'), (4.9, .9, 1.7, (.3, .7), 'round'), (PE + 1.6, .85, 1.5, (.33, .67), 'round'), (PE + 5.3, .6, 1.0, (.44, .56), 'round')):
            for x in xs:
                window(A_, F, F.L * x, z, w, h, kind, frame=LED_Q, glass='#3a3c3e', fw=.14, fd=.1, lv_flat=(1,), lv_full=FINE)
                for sg in (-1, 1):   # the shutters
                    fbox(A_, F, F.L * x + sg * (w / 2 + .1) - .25, F.L * x + sg * (w / 2 + .1) + .25, z, z + h * .92, .02, .08, SHUTTER, FINE, top=False)
    for F in edge_frames(pal):   # the long sides: windows, two dormers on the east
        if F.L < 9 or F is Fs: continue
        for k in range(3):
            window(A_, F, F.L * (k + .5) / 3, 1.2, .9, 2.0, 'rect', frame=LED_Q, glass='#3a3c3e', fw=.14, fd=.1, lv_flat=(1,), lv_full=FINE)
            window(A_, F, F.L * (k + .5) / 3, 4.9, .9, 1.7, 'round', frame=LED_Q, glass='#3a3c3e', fw=.14, fd=.1, lv_flat=(1,), lv_full=FINE)
    Fe = out_frame(full[3], full[4], AL.centroid(pal))
    slope = (PR - PE) / (Fs.L / 2)
    for t in (.35, .7):
        cc = Fe.P(Fe.L * t, 0, -1.0)[:2]
        gabled_dormer(A_, cc, math.atan2(Fe.n[1], Fe.n[0]), PE + 1.0 * slope, 2.0, 1.6, 1.6, TILE, LED_Y)
    chimney(A_, Fs.P(Fs.L * .3, 0, -depth * .55)[:2], PR - 2.5, PR + 1.2)
    # ---- the stair tower: octagonal, against the east wall near the south gable; walls 10.5 m, the welsche Haube to 14 m
    c4, c3 = full[4], full[3]   # (3.3 m up the east wall from the south-east corner, 1.4 m out: "ledenhof10.jpg", "ledenhof20.jpg")
    e = ((c3[0] - c4[0]) / math.dist(c3, c4), (c3[1] - c4[1]) / math.dist(c3, c4))
    tc = (c4[0] + e[0] * 3.3 + Fe.n[0] * 1.4, c4[1] + e[1] * 3.3 + Fe.n[1] * 1.4); tr = 1.9
    lathe(A_, tc, [(tr, P0), (tr, 10.5)], 8, LED_RED, ALL, phase=math.pi / 8)
    lathe(A_, tc, [(tr + .12, 3.6), (tr + .12, 3.9)], 8, LED_Q, NEAR, phase=math.pi / 8)
    lathe(A_, tc, [(tr + .12, 7.0), (tr + .12, 7.3)], 8, LED_Q, NEAR, phase=math.pi / 8)
    lathe(A_, tc, [(tr + .2, 10.3), (tr + .3, 10.6), (tr + .3, 10.75)], 8, '#8d8c86', NEAR, phase=math.pi / 8)
    lathe(A_, tc, [(tr + .3, 10.75), (tr + .2, 11.6), (tr * .75, 12.5), (tr * .38, 13.1), (.25, 13.35), (.45, 13.6), (.25, 13.9), (0, 14.0)], 8, COPPER, ALL, phase=math.pi / 8)
    lathe(A_, tc, [(.05, 14.0), (.04, 15.0), (0, 15.05)], 4, '#3a3d40', FINE)
    for k in range(3):
        a = math.atan2(Fe.n[1], Fe.n[0]) + (k - 1) * math.pi / 4
        F = Frame((tc[0] + tr * .93 * math.cos(a - .38), tc[1] + tr * .93 * math.sin(a - .38)), (tc[0] + tr * .93 * math.cos(a + .38), tc[1] + tr * .93 * math.sin(a + .38)), -1)
        window(A_, F, F.L / 2, 2.0 + k * 3.2, .5, .8, 'rect', frame=LED_Q, glass='#2e2a26', fw=.1, fd=.08, lv_flat=(1,), lv_full=FINE)
    return A_, anchor, ccw(full), []


# ================================================================ the Landgericht
LG_BRICK = '#c58d5a'; LG_SST = '#d8c7a1'; LG_ROOF = '#4a4f56'


def landgericht():
    anchor, fr = site('landgericht')
    ring = ring_of(fr, 'landgericht')
    A_ = A('os_town2_landgericht')
    ZE = 17.6   # the eaves: a tall ground floor and three storeys over it ("Neumarkt Osnabrück 2014.jpg")
    walls(A_, ring, P0, ZE, LG_BRICK, ALL)
    for pid, rh in ((298136939, 5.0), (298136935, 5.6), (298136937, 5.6)):   # the hipped roofs: the long block, the end risalits
        pr = part_ring(fr, 'landgericht', pid)
        c, ang, L, W = obb(pr)
        if pid == 298136939:
            W = min(W, 15.0)
            # (the long block: its own middle strip, between the risalits)
        roof(A_, c, ang, L, W, ZE, ZE + rh, LG_ROOF, None, ALL, kind='hip', hip=min(L / 2 - .1, W / 2), ov=.45, ov_end=.45)
    flat = part_ring(fr, 'landgericht', 301460107)
    AL.cap(A_, flat, ZE, LG_ROOF, NEAR)
    rw = raw(fr, 'landgericht')
    front = out_frame(rw[2], rw[6], AL.centroid(rw))   # the long front to Neumarkt (between the end risalits)
    for F in edge_frames(ring):
        if F.L < 4: continue
        fbox(A_, F, 0, F.L, P0, 1.2, 0, .14, LG_SST, NEAR)                # the plinth
        fbox(A_, F, 0, F.L, 5.4, 5.9, 0, .2, LG_SST, NEAR)                # the string course over the ground floor
        fbox(A_, F, 0, F.L, ZE - 1.0, ZE, 0, .45, LG_SST, NEAR, bottom=True)   # the cornice
        n = max(1, round(F.L / 3.6))
        mid = F.L / 2
        on_front = abs(F.t[0] * front.t[0] + F.t[1] * front.t[1]) > .99 and abs((F.o[0] - front.o[0]) * front.n[0] + (F.o[1] - front.o[1]) * front.n[1]) < 1.0
        for k in range(n):
            s = F.L * (k + .5) / n
            q = F.P(s, 0)
            portal = on_front and abs((q[0] - front.o[0]) * front.t[0] + (q[1] - front.o[1]) * front.t[1] - front.L / 2) < 6.0
            if not portal:
                window(A_, F, s, 1.5, 1.25, 3.0, 'round', frame=LG_SST, glass=GLASS_W, fw=.2, fd=.14, lv_flat=(1,), lv_full=FINE, mull=1, transom=2.0, mcol=WHITE_F)
            for z, kind in ((6.6, 'rect'), (10.6, 'rect'), (14.3, 'round')):
                window(A_, F, s, z, 1.2, 2.4 if kind == 'rect' else 2.2, kind, frame=LG_SST, glass=GLASS_W, fw=.2, fd=.14, lv_flat=(1,), lv_full=FINE, seg=4)
    # the entrance risalit on Neumarkt: sandstone, three round arches, a low gable over the cornice
    F = front; m = F.L / 2
    fbox(A_, F, m - 6, m + 6, P0, ZE, 0, .6, LG_SST, ALL, top=True)
    for k in (-1, 0, 1):
        window(A_, F, m + k * 3.4, .2, 2.4, 4.6, 'round', frame=shade_(LG_SST, .92), glass='#3b3631', fw=.35, fd=.85, lv_flat=(1,), lv_full=FINE)
    deco_gable(A_, F, m - 6.2, m + 6.2, ZE, [(0, 0), (1, 0), (.5, 3.2)], LG_SST, shade_(LG_SST, .9), d=.62, th=.0)
    return A_, anchor, ring, []


# ================================================================ the Stadtwaage
SW_STONE = '#b8a47f'; SW_DRESS = '#cdbb94'


def stadtwaage():
    anchor, fr = site('stadtwaage')
    full = raw(fr, 'stadtwaage')
    A_ = A('os_town2_stadtwaage')
    F = out_frame(full[1], full[2], AL.centroid(full))   # the gable to the market (edge 1→2, 12.7 m)
    depth = depth_behind(F, full)
    ring = rect(F, depth)
    ZE, RISE = 9.5, 10.0   # two storeys (Fink Fig. 226; the leaflet's photo): eaves 9.5 m, the gable 12.4 m over them
    walls(A_, ring, P0, ZE, SW_STONE, ALL)
    roof(A_, F.P(F.L / 2, 0, -depth / 2)[:2], math.atan2(-F.n[1], -F.n[0]), depth, F.L, ZE, ZE + RISE, TILE, SW_STONE, ALL, kind='gable', ov=.3, ov_end=0, ends=(True, False))
    # the Staffelgiebel: four steps, each capped by a cornice running on as a horizontal band, and the narrow top
    steps = [(1.0, 2.6), (.80, 5.2), (.60, 7.8), (.42, 10.2), (.24, 12.4)]
    right = [(.5, 0)]
    for k, (f, z) in enumerate(steps):
        right += [(f / 2, z)] + ([(steps[k + 1][0] / 2, z)] if k + 1 < len(steps) else [(0, z)])
    outline = mirror_outline(right)
    deco_gable(A_, F, 0, F.L, ZE, outline, SW_STONE, SW_DRESS)
    for f, z in [(1.0, 0)] + steps[:-1]:   # the cornices (six with the eaves line)
        fbox(A_, F, F.L * (.5 - f / 2) - .2, F.L * (.5 + f / 2) + .2, ZE + z - .3, ZE + z, 0, .35, SW_DRESS, NEAR, bottom=True)
    fbox(A_, F, F.L * .38 - .2, F.L * .62 + .2, ZE + 12.4, ZE + 12.7, -.3, .2, SW_DRESS, NEAR, bottom=True)
    for s in (0, F.L):   # the quoins
        fbox(A_, F, s - .45 if s else -.02, s + .02 if s else .45, P0, ZE, 0, .06, SW_DRESS, NEAR, top=False)
    # the pointed portal, its four fanlights, the stone windows below, the cross windows above, the gable's small ones
    m = F.L / 2
    window(A_, F, m, .1, 2.4, 3.9, 'pointed', frame=SW_DRESS, glass='#3b3631', fw=.3, fd=.2, lv_flat=(1,), lv_full=FINE)
    for k in range(4):
        window(A_, F, m - 3.4 + k * 2.27 if k < 2 else m + 1.1 + (k - 2) * 2.27, 4.3, .8, .8, 'rect', frame=SW_DRESS, glass=GLASS_W, fw=.12, fd=.1, lv_flat=(1,), lv_full=FINE)
    for s in (F.L * .14, F.L * .27, F.L * .73, F.L * .86):
        window(A_, F, s, 1.0, 1.1, 2.6, 'rect', frame=SW_DRESS, glass=GLASS_W, fw=.18, fd=.12, lv_flat=(1,), lv_full=FINE, mull=1, transom=1.8, mcol=SW_DRESS)
    for s in (.14, .3, .7, .86):
        window(A_, F, F.L * s, 5.8, 1.2, 2.5, 'rect', frame=SW_DRESS, glass=GLASS_W, fw=.18, fd=.12, lv_flat=(1,), lv_full=FINE, mull=1, transom=1.6, mcol=SW_DRESS)
    for (f, z), n in zip([(1.0, 0)] + steps[:-1], (4, 3, 2, 2, 1)):
        for k in range(n):
            window(A_, F, m + (k - (n - 1) / 2) * F.L * f / (n + .6), ZE + z + .5, .7, 1.4, 'rect', frame=SW_DRESS, glass='#2c2e30', fw=.12, fd=.1, lv_flat=(1,), lv_full=FINE, mull=1)
    # the coat of arms between the wild men, in the gable (reduced to its shield)
    disc(A_, F, m, ZE + 3.7, .55, '#c4b087', d=.12, seg=8, lv=NEAR)
    return A_, anchor, ccw(full), []


# ================================================================ the Dominikanerkirche (Kunsthalle)
DK_WHITE = '#e4e0d4'; DK_SST = '#b9a47c'


def dominikaner():
    anchor, fr = site('kunsthalle')
    full = raw(fr, 'kunsthalle')
    A_ = A('os_town2_dominikaner')
    cen = AL.centroid(full)
    N = out_frame(full[4], full[5], cen)   # the church's north wall along the street (56 m); the plan (Fink Fig. 203) behind it
    u, n_in = N.t, (-N.n[0], -N.n[1])
    P = lambda a, d: (N.o[0] + u[0] * a + n_in[0] * d, N.o[1] + u[1] * a + n_in[1] * d)
    NAVE_L, NAVE_W, CHOIR_W = 41.1, 24.3, 13.2
    nave = ccw([P(0, -.3), P(NAVE_L, -.3), P(NAVE_L, NAVE_W), P(0, NAVE_W)])
    choir = ccw([P(NAVE_L, -.3), P(N.L, -.3), P(N.L, CHOIR_W), P(NAVE_L, CHOIR_W)])
    ZE = 12.5   # the eaves; the ridges at 22 m (the leaflet's photo: the west gable, people for scale)
    walls(A_, nave, P0, ZE, DK_WHITE, ALL); walls(A_, choir, P0, ZE, DK_WHITE, ALL)
    ang = math.atan2(u[1], u[0])
    # the north nave: one long roof over the nave and on over the choir; the south nave: its own roof with side gables
    roof(A_, P(N.L / 2, CHOIR_W / 2 - .15), ang, N.L, CHOIR_W + .3, ZE, ZE + 9.5, TILE, DK_WHITE, ALL, kind='gable', ov=.4, ov_end=.2)
    sw = NAVE_W - CHOIR_W
    roof(A_, P(NAVE_L / 2, CHOIR_W + sw / 2), ang, NAVE_L, sw, ZE, ZE + 6.5, TILE2, DK_WHITE, ALL, kind='gable', ov=.4, ov_end=.2)
    for k in range(2):   # the south nave's two side gables (photo)
        a0 = NAVE_L * (.18 + k * .42)
        roof(A_, P(a0 + 4.5, CHOIR_W + sw * .75), ang + math.pi / 2, sw * .5 + .6, 9.0, ZE, ZE + 6.5, TILE, DK_WHITE, ALL, kind='gable', ov=.3, ov_end=.0)
    # pointed windows in sandstone between buttresses on the north side, the west and east ends' windows
    nF = out_frame(P(0, -.3), P(N.L, -.3), cen)
    bays = 9
    for k in range(bays + 1):
        AL.buttress(A_, nF, nF.L * k / bays, 1.0, 1.3, ZE - 1.0, DK_SST, NEAR, steps=2)
    for k in range(bays):
        window(A_, nF, nF.L * (k + .5) / bays, 3.5, 1.7, 7.0, 'pointed', frame=DK_SST, glass='#3b464e', fw=.25, fd=.18, lv_flat=(1,), lv_full=FINE, mull=1)
    west = out_frame(P(0, -.3), P(0, CHOIR_W), cen)
    window(A_, west, west.L / 2, 4.0, 2.2, 8.0, 'pointed', frame=DK_SST, glass='#3b464e', fw=.25, fd=.18, lv_flat=(1,), lv_full=FINE, mull=1)
    window(A_, west, west.L / 2, ZE + 3.0, .8, 1.6, 'rect', frame=DK_SST, glass='#3b464e', fw=.2, fd=.12, lv_flat=(1,), lv_full=FINE)
    eF = out_frame(P(N.L, -.3), P(N.L, CHOIR_W), cen)
    for s in (eF.L * .3, eF.L * .7):
        window(A_, eF, s, 4.0, 1.5, 7.0, 'pointed', frame=DK_SST, glass='#3b464e', fw=.25, fd=.18, lv_flat=(1,), lv_full=FINE)
    plan = ccw([P(0, -.3), P(N.L, -.3), P(N.L, CHOIR_W), P(NAVE_L, CHOIR_W), P(NAVE_L, NAVE_W), P(0, NAVE_W)])
    return A_, anchor, plan, []


# ================================================================ a Steinwerk (Bierstraße)
RUBBLE = '#a99c82'; RUBBLE_D = '#c2b59a'


def steinwerk():
    anchor, fr = site('steinwerk')
    ring = ring_of(fr, 'steinwerk')
    A_ = A('os_town2_steinwerk')
    ZE = 9.0   # three storeys of rubble (Fink Fig. 252: Bierstraße 7), the steep gable roof over them
    walls(A_, ring, P0, ZE, RUBBLE, ALL)
    c, ang, L, W = obb(ring)
    roof(A_, c, ang, L, W, ZE, ZE + W / 2 * 1.35, TILE, RUBBLE, ALL, kind='gable', ov=.25, ov_end=.15)
    for F in edge_frames(ring):
        if F.L < 4: continue
        short = F.L < W + 1
        n = 2 if short else 4
        for k in range(n):
            s = F.L * (k + .5) / n
            for z in (1.4, 4.6):
                window(A_, F, s, z, .9, 1.6, 'rect', frame=RUBBLE_D, glass='#2e2a26', fw=.15, fd=.1, lv_flat=(1,), lv_full=FINE, mull=1, transom=.9, mcol=RUBBLE_D)
        if short:   # the gable's paired round-arched lights
            for o in (-.5, .5):
                window(A_, F, F.L / 2 + o, ZE + 1.0, .5, 1.3, 'round', frame=RUBBLE_D, glass='#2e2a26', fw=.1, fd=.08, lv_flat=(1,), lv_full=FINE)
    return A_, anchor, ring, []


# ================================================================ the Stüvehaus
ST_SST = '#d4c08c'; ST_DRESS = '#c8b07a'


def stuevehaus():
    anchor, fr = site('stuevehaus')
    ring = ring_of(fr, 'stuevehaus')
    A_ = A('os_town2_stuevehaus')
    ZE = 14.5   # three storeys over a raised ground floor ("Stüvehaus, Osnabrück.jpg")
    for pid in (974094351, 974094350):
        pr = part_ring(fr, 'stuevehaus', pid)
        tags = next(p['tags'] for p in OSM['stuevehaus'][0]['parts'] if p['id'] == pid)
        walls(A_, pr, P0, ZE, ST_SST, ALL)
        longest = sorted(F.L for F in edge_frames(pr))[-2]
        for F in edge_frames(pr):
            if F.L < 7: continue
            pair = F.L >= longest
            fbox(A_, F, 0, F.L, ZE - .8, ZE, 0, .4, ST_DRESS, NEAR, bottom=True)
            fbox(A_, F, 0, F.L, 4.6, 4.9, 0, .18, ST_DRESS, NEAR)
            fbox(A_, F, 0, F.L, 9.2, 9.5, 0, .18, ST_DRESS, NEAR)
            n = max(1, round(F.L / 3.6))
            for k in range(n):
                s = F.L * (k + .5) / n
                for z, h in ((1.4, 2.4), (5.6, 2.6), (10.1, 2.6)):
                    for o in ((-.32, .32) if z > 5 and pair else (0,)):
                        window(A_, F, s + o, z, .55 if z > 5 and pair else 1.0, h, 'round', frame=ST_DRESS, glass=GLASS_W, fw=.14, fd=.12, lv_flat=(1,), lv_full=FINE, seg=4)
        c, ang, L, W = obb(pr)
        if pid == 974094350:
            roof(A_, c, ang, L, W, ZE, ZE + 3.4, '#8e5745', ST_SST, ALL, kind='gable', ov=.5, ov_end=.5)
        else:
            AL.cap(A_, pr, ZE + .05, '#7e6a5a', ALL)
            for F in edge_frames(pr):   # the shallow hipped roof: a low slope inward from each eave
                if F.L < 2: continue
                q = [F.P(-.3, ZE, .4), F.P(F.L + .3, ZE, .4), F.P(F.L, ZE + 1.4, -3.0), F.P(0, ZE + 1.4, -3.0)]
                rface(A_, q, '#8e5745', ALL)
    for pid in (974094348, 974094349):   # the glazed links (modern)
        pr = part_ring(fr, 'stuevehaus', pid)
        walls(A_, pr, P0, ZE - 1.0, '#5d6f78', ALL, top=True)
    return A_, anchor, ring, []


# ================================================================ the Kleine Kirche
KK_WHITE = '#ebe8df'; KK_SST = '#c9ab72'


def kleinekirche():
    anchor, fr = site('kleinekirche')
    full = raw(fr, 'kleinekirche')
    A_ = A('os_town2_kleinekirche')
    ZE, ZR = 11.0, 19.0   # OSM: height 19, roof 8
    walls(A_, ccw(full), P0, 5.5, KK_WHITE, ALL, top=False)
    xw = min(p[0] for p in full); ys, yn = -10.7, 6.3
    nave = ccw([(xw + .15, ys), (10.2, ys), (10.2, yn), (xw + .15, yn)])
    choir = ccw([(10.2, -4.4), (18.4, -4.4), (18.4, 3.2), (10.2, 3.2)])
    walls(A_, nave, 5.5, ZE, KK_WHITE, ALL); walls(A_, choir, 5.5, ZE, KK_WHITE, ALL)
    roof(A_, ((xw + 10.2) / 2, (ys + yn) / 2), 0.0, 10.2 - xw, yn - ys, ZE, ZR, TILE, None, ALL, kind='gable', ov=.35, ov_end=.0, ends=(True, False))
    roof(A_, (14.3 + .5, -.6), 0.0, 8.2 + 1.0, 7.6, ZE, ZE + 5.0, TILE, KK_WHITE, ALL, kind='gable', ov=.3, ov_end=.3, ends=(True, False))
    AL.cap(A_, ccw(full), 5.5, '#8b6a55', NEAR)   # (the low annexes' roofs)
    # the west gable: raking sides, curved shoulders, the round crown with the clock ("Osnabrueck Kleine Kirche 07.jpg")
    W = Frame((xw, yn), (xw, ys)); W = W if W.n[0] < 0 else Frame((xw, ys), (xw, yn))
    RH = ZR - ZE
    right = [(.5, 0), (.36, RH * .40), (.37, RH * .44)] + [(.37 - .17 * (1 - math.cos(math.pi * k / 6)) / 2, RH * (.44 + .30 * k / 6)) for k in range(1, 7)] + \
            [(.2, RH * .80)] + [(.1 + .1 * math.cos(math.pi / 2 * k / 3), RH * .80 + .1 * W.L * math.sin(math.pi / 2 * k / 3)) for k in range(1, 4)] + \
            [(.1 * math.cos(math.pi / 2 * k / 3), RH * .80 + .1 * W.L + .1 * W.L * math.sin(math.pi / 2 * k / 3)) for k in range(1, 4)]
    deco_gable(A_, W, 0, W.L, ZE, mirror_outline(right), KK_WHITE, KK_SST)
    fbox(A_, W, -.2, W.L + .2, ZE - .3, ZE + .1, 0, .3, KK_SST, NEAR)
    m = W.L / 2; ztop = ZE + RH * .80 + .2 * W.L
    disc(A_, W, m, ZE + RH * .80 + .1 * W.L, .85, KK_SST, d=.1, seg=12, lv=NEAR); disc(A_, W, m, ZE + RH * .80 + .1 * W.L, .7, '#e9e0c6', d=.14, seg=12, lv=NEAR)
    lathe(A_, W.P(m, 0, -.1)[:2], [(.07, 0), (.07, 1.4), (0, 1.45)], 4, '#3a3d40', FINE, z=ztop)
    fbox(A_, W, m - .5, m + .5, ztop + .9, ztop + 1.0, -.15, .05, '#3a3d40', FINE)
    window(A_, W, m, ZE + 2.0, 1.4, 2.4, 'round', frame=KK_SST, glass='#f0ece2', fw=.15, fd=.1, lv_flat=(1,), lv_full=FINE)   # the blind round panel
    # the pointed niche with the Calvary group (c. 1520): its sandstone surround, the three figures
    window(A_, W, m, 1.0, 5.2, 7.6, 'pointed', frame=KK_SST, glass='#d6d2c6', fw=.35, fd=.2, lv_flat=(1,), lv_full=FINE)
    for o, h in ((-1.4, 1.9), (0, 2.3), (1.4, 1.9)):
        figure(A_, W.P(m + o, 0, .35)[:2], 3.2 if o else 3.4, h, GOLD, FINE)
    fbox(A_, W, m - .09, m + .09, 3.1, 6.6, .3, .4, GOLD, FINE); fbox(A_, W, m - .8, m + .8, 5.6, 5.75, .3, .4, GOLD, FINE)
    for s, z in ((W.L * .16, 1.4), (W.L * .84, 1.4), (W.L * .16, 6.0), (W.L * .84, 6.0)):
        window(A_, W, s, z, 1.3, 2.6, 'round', frame=KK_SST, glass=GLASS_W, fw=.15, fd=.1, lv_flat=(1,), lv_full=FINE, mull=1, transom=1.8, mcol=WHITE_F)
    for F in edge_frames(nave):   # the long sides: two rows of round-arched windows
        if F.L < 15 or abs(F.n[0]) > .7: continue
        for k in range(4):
            for z in (1.6, 6.4):
                window(A_, F, F.L * (k + .5) / 4, z, 1.3, 2.8, 'round', frame=KK_SST, glass=GLASS_W, fw=.15, fd=.1, lv_flat=(1,), lv_full=FINE, mull=1, transom=1.9, mcol=WHITE_F)
    # the hexagonal ridge turret over the west end, slate-hung (Fink Fig. 192)
    tc = (xw + 4.5, (ys + yn) / 2)
    lathe(A_, tc, [(1.0, ZR - 2.5), (1.0, ZR + 2.2)], 6, SLATE, ALL)
    for k in range(6):
        a = math.pi * k / 3 + math.pi / 6
        F = Frame((tc[0] + 1.0 * math.cos(a - .5), tc[1] + 1.0 * math.sin(a - .5)), (tc[0] + 1.0 * math.cos(a + .5), tc[1] + 1.0 * math.sin(a + .5)), -1)
        window(A_, F, F.L / 2, ZR + .4, .45, 1.2, 'round', glass='#1f2224', lv_flat=(1,), lv_full=FINE)
    lathe(A_, tc, [(1.2, ZR + 2.2), (1.0, ZR + 2.9), (.55, ZR + 3.5), (.3, ZR + 4.0), (.42, ZR + 4.4), (.18, ZR + 4.8), (0, ZR + 5.0)], 6, SLATE, ALL)
    lathe(A_, tc, [(.05, ZR + 5.0), (.04, ZR + 6.3), (0, ZR + 6.35)], 4, '#3a3d40', FINE)
    return A_, anchor, ccw(full), []


# ================================================================ the Ratsgymnasium
RG_WHITE = '#e9e5db'; RG_SST = '#c8b085'


def ratsgym():
    anchor, fr = site('ratsgym')
    A_ = A('os_town2_ratsgym')
    gable_part = 940534579
    for p in OSM['ratsgym'][0]['parts']:
        pr = ccw(K.ring_local(fr, p['ring'])); t = dict(p['tags'])
        if t.get('building:levels') is None: continue
        sst = t.get('building:material') == 'sandstone'
        if p['id'] == gable_part: t['roof:levels'] = '0'
        ze = mass_part(A_, pr, t, RG_SST if sst else RG_WHITE, TILE, sh=4.0, trim=RG_SST, axis=3.8)
        if p['id'] != gable_part: continue
        # the sandstone block's Weser-Renaissance gable to the street: scroll-edged steps, obelisks ("OSRatsgymnasium.JPG")
        F = nearest_face(fr, pr, 6)
        d = depth_behind(F, pr)
        roof(A_, F.P(F.L / 2, 0, -d / 2)[:2], math.atan2(-F.n[1], -F.n[0]), d, F.L, ze, ze + 7.5, TILE, RG_SST, ALL, kind='gable', ov=.3, ov_end=0)
        steps = [(1.0, 2.4), (.74, 4.6), (.48, 6.6), (.24, 8.6)]
        right = [(.5, 0)]
        for k, (f, z) in enumerate(steps):
            nf = steps[k + 1][0] if k + 1 < len(steps) else 0
            right += [(f / 2, z - .9)] + quarter(f / 2, z - .9, nf / 2 + .02, z, 2)[1:] if nf else [(f / 2, z), (0, z + .9)]
        deco_gable(A_, F, 0, F.L, ze, mirror_outline(right), RG_SST, shade_(RG_SST, .9))
        for f, z in steps[:-1]:
            lathe(A_, F.P(F.L * (.5 + f / 2) - .2, 0, -.1)[:2], [(.2, 0), (.08, 1.1), (0, 1.2)], 4, RG_SST, FINE, z=ze + z)
            lathe(A_, F.P(F.L * (.5 - f / 2) + .2, 0, -.1)[:2], [(.2, 0), (.08, 1.1), (0, 1.2)], 4, RG_SST, FINE, z=ze + z)
        for (f, z), n in zip([(1.0, 0)] + steps[:-1], (3, 2, 2, 1)):
            for k in range(n):
                window(A_, F, F.L * (.5 + (k - (n - 1) / 2) * f / (n + .5)), ze + z + .5, .7, 1.4, 'rect', frame=RG_SST, glass=GLASS_W, fw=.12, fd=.1, lv_flat=(1,), lv_full=FINE, mull=1)
    # the slate ridge lantern (photo), on the long wing behind the gable block
    lg = max(OSM['ratsgym'][0]['parts'], key=lambda p: obb(K.ring_local(fr, p['ring']))[2])
    c, ang, L, W = obb(ccw(K.ring_local(fr, lg['ring'])))
    zr = float(lg['tags'].get('building:levels', 3)) * 4.0 + float(lg['tags'].get('roof:levels', 1)) * 2.9
    lathe(A_, c, [(1.1, zr - 1.5), (1.1, zr + 1.8), (1.25, zr + 1.9), (.7, zr + 2.8), (.5, zr + 3.6), (0, zr + 4.4)], 8, SLATE, ALL, phase=math.pi / 8)
    lathe(A_, c, [(.05, zr + 4.4), (.04, zr + 5.4), (0, zr + 5.45)], 4, '#3a3d40', FINE)
    return A_, anchor, ring_of(fr, 'ratsgym'), []


# ================================================================ two towers of the walls
def pluemersturm():
    """Fink 1907: the square ("viereckige") Plümersturm on the Schlosswall before the Ratsgymnasium, Fig. 310: a stone
    shaft and a tall pyramid roof; OSM: 2 levels, sandstone, a red pyramidal roof."""
    anchor, fr = site('pluemersturm')
    ring = ring_of(fr, 'pluemersturm')
    A_ = A('os_town2_pluemersturm')
    walls(A_, ring, P0, 8.5, '#b5a684', ALL)
    pyramid(A_, ring, 8.5, 14.8, TILE, ALL, ov=.35)
    for F in edge_frames(ring):
        window(A_, F, F.L / 2, 4.6, .6, 1.0, 'rect', frame='#c5b796', glass='#1e2023', fw=.12, fd=.08, lv_flat=(1,), lv_full=FINE)
        window(A_, F, F.L / 2, 1.8, .35, .7, 'rect', glass='#1e2023', lv_flat=(1,), lv_full=FINE)
    return A_, anchor, ring, []


def hellingsturm():
    """The Hellingsturm on the Hase (Fink 1907: built up with gun loops when the walls were strengthened; "Hellingsturm
    Osnabrück.jpg": a round rubble drum, its low grey cap; OSM 554560087: tower, 2 levels, roof dome) and the stretch of
    the Hellingsmauer (OSM 554560088, historic=citywalls) beside it."""
    anchor, fr = site('hellingsturm')
    ring = ring_of(fr, 'hellingsturm')
    A_ = A('os_town2_hellingsturm')
    c, r = T.circle_of(ring)
    lathe(A_, c, [(r + .2, P0), (r + .2, .8), (r, 1.2), (r, 7.0)], 14, RUBBLE, ALL)
    lathe(A_, c, [(r + .25, 7.0), (r * .65, 8.2), (r * .2, 8.7), (0, 8.8)], 14, '#7d7f80', ALL)
    for k in range(4):
        a = k * math.pi / 2 + .4
        F = Frame((c[0] + r * math.cos(a - .1), c[1] + r * math.sin(a - .1)), (c[0] + r * math.cos(a + .1), c[1] + r * math.sin(a + .1)), -1)
        window(A_, F, F.L / 2, 3.2 + (k % 2) * 1.6, .35, .6, 'rect', glass='#1e2023', lv_flat=(1,), lv_full=FINE)
    wall = K.ring_local(fr, OSM['hellingsturm'][2]['ring'])
    for a, b in zip(wall, wall[1:]):
        L = math.dist(a, b)
        if L < .5: continue
        AL.box(A_, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.atan2(b[1] - a[1], b[0] - a[0]), L + .4, 1.1, P0, 3.6, RUBBLE, ALL)
    return A_, anchor, ring, []


def main():
    K.reset(2026)
    built = {'ledenhof': ledenhof(), 'landgericht': landgericht(), 'stadtwaage': stadtwaage(), 'dominikaner': dominikaner(),
             'steinwerk': steinwerk(), 'stuevehaus': stuevehaus(), 'kleinekirche': kleinekirche(), 'ratsgym': ratsgym(),
             'pluemersturm': pluemersturm(), 'hellingsturm': hellingsturm()}
    assets, anchors = {}, {}
    for key, (A_, anchor, plan, extra) in built.items():
        assets[A_.name] = tuple(A_.objs())
        anchors[A_.name] = {'lat': anchor[0], 'lon': anchor[1], 'plan': [[round(p[0], 2), round(p[1], 2)] for p in plan],
                            'extra': [[[round(p[0], 2), round(p[1], 2)] for p in e] for e in extra], 'tris': [M.tris() for M in A_.m]}
    K.export_lods('models/osnabrueck/town2.json', assets, scale=50,
                  note='Osnabrück Altstadt and station quarter, second kit (tools/blender/osnabrueck/town2.py). Footprints © OpenStreetMap contributors (ODbL).')
    js = ['// Generated by tools/blender/osnabrueck/town2.py — do not edit. Each town2 kit model: its anchor (the kit\'s origin, its',
          '// foot), the outline it replaces in the city data and any further outlines it covers (metres east, north of the anchor).',
          'export const TOWN2 = {']
    for n, a in anchors.items():
        js.append(f"  {n}: {{ lat: {a['lat']}, lon: {a['lon']}, plan: {json.dumps(a['plan'], separators=(',', ':'))}, extra: {json.dumps(a['extra'], separators=(',', ':'))} }},")
    js.append('};')
    open(os.path.join(K.ROOT, 'js', 'world', 'toolbox', 'city', 'osnabrueck', 'town2-plans.js'), 'w').write('\n'.join(js) + '\n')
    for n, a in anchors.items(): print(f"  {n}: {a['lat']}, {a['lon']}  tris {a['tris']}")


if __name__ == '__main__': main()
