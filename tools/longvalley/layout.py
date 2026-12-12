"""Long Valley's road network (Project doc claude/long-valley-plan.md; user, 1 Dec 2026): a fictional "Atlantic-Alpine"
valley — a 45-ish km loop from a lighthouse on a sea headland, inland up Valley A (harbour, canal, orchards, forest,
lake), up the Wall's 21 hairpins, across the Sky Bridges between sandstone pillars, down Valley B (vineyards, fort,
viaduct) and home along the cliffs; plus three shortcuts (Mill Lane, Lakeshore Gorge, Harbour Lane).

Everything is authored in local metres: x east, y north, z up, from ORIGIN (a point in open sea — no real land, so
nothing real is overwritten). Each way is a list of control points (x, y, z); the build splines them (centripetal
Catmull-Rom, 5 m samples) and runs z linearly in arc length between the control points that carry one. A way's
`spans` mark bridges and tunnels by arc-length fraction.

    from layout import ROADS, JUNCTIONS, ORIGIN, sample_road
"""
import math

ORIGIN = (44.30, -3.50)   # lat, lon of local (0, 0): the Bay of Biscay's open water — the valley is fictional

# Named junctions (shared endpoints): ways that meet here share one OSM node.
J = {
    'lighthouse': (-700, 0, 108),
    'harbour_s': (60, 860, 7),          # the bottom of the lighthouse road: Harbour Lane (S3) branches south
    'canal_w': (2100, 3300, 11),        # the harbour road becomes the canal towpath
    'mill': (3560, 3120, 21),           # west end of the aqueduct: Mill Lane (S1) leaves south
    'orchard_w': (6400, 3400, 51),
    'forest_foot': (8650, 3850, 142),
    'lake_w': (11120, 3600, 392),       # the lake's west shore: the Lakeshore Gorge (S2) leaves south
    'wall_foot': (12110, 3300, 392),
    'wall_top': (12230, 1890, 910),
    'sky_s': (12700, -2200, 975),
    'gorge_join': (6650, -2700, 395),   # S2 meets the descent
    'coast_e': (3200, -3380, 165),      # bottom of the descent: the coast cliff road starts
    'mill_join': (2050, -2720, 138),    # S1 meets the coast road
    'headland_s': (-330, -560, 42),     # the coast road at the headland's foot: Harbour Lane (S3) joins; the ramp starts
}


def hairpins(start, top, n_turns=21, x_w=11990, x_e=12215, r=30.0):
    """The Wall: legs across the slope, alternately east and west, `n_turns` hairpins (semicircles of radius r), from
    `start` (lake level) to `top` (the plateau's lip). z rises at one grade over the whole length."""
    pts = [start]
    y0, y1 = start[1] - 40, top[1] + 40
    legs = n_turns + 1
    dy = (y0 - y1) / n_turns
    # the first leg runs west from the foot
    xs = [x_w, x_e]
    for k in range(legs):
        y = y0 - k * dy
        going_west = k % 2 == 0
        a, b = (x_e, x_w) if going_west else (x_w, x_e)
        if k: pts.append((a, y, None))
        pts.append((b, y, None))
        if k < legs - 1:   # the hairpin: a semicircle to the next leg (dy apart, so the radius is dy / 2)
            rr = dy / 2
            cx = b + (-1 if going_west else 1) * 0.0
            for i in range(1, 8):
                t = math.pi * i / 8
                side = -1 if going_west else 1
                pts.append((b + side * rr * math.sin(t), y - rr + rr * math.cos(t), None))
    pts.append(top)
    return pts


# (7 Dec, route A Quais et Écluses: the towpath's last stretch past the head basin under its own name, so the graph
#  keeps a junction at the basin's end — the ride's U-turn — without moving a metre of road)
WAY_SPLITS = {'Chemin de Halage': ((6120, 3362), 'Quai du Bassin')}


# The loop, in riding order. Each segment: (name, highway, surface, points, spans)
#   spans: [(c0, c1, 'bridge' | 'tunnel', name)] in control-point index space (5.5: halfway from point 5 to point 6)
LOOP = [
    ('Route du Phare', 'secondary', 'asphalt',
     [J['lighthouse'], (-520, 180, None), (-300, 420, None), (-90, 640, None), J['harbour_s']], []),
    ('Quai des Lanternes', 'secondary', 'paving_stones',
     [J['harbour_s'], (200, 1150, 6), (330, 1500, 5), (420, 1880, 5), (470, 2250, 5), (420, 2620, 6), (330, 2950, 7),
      (420, 3300, 8), (760, 3540, 9), (1250, 3600, 10), (1700, 3460, 10), J['canal_w']],
     [(5.4, 5.64, 'bridge', 'Pont de la Marée')]),
    ('Chemin de Halage', 'tertiary', 'compacted',
     [J['canal_w'], (2420, 3240, 11), (2700, 3215, 21), (3100, 3160, 21), (3400, 3130, 21), J['mill'],
      (3760, 3110, 21), (4060, 3110, 21), (4260, 3120, 21), (4500, 3140, 21), (4760, 3160, 31), (5200, 3220, 31),
      (5500, 3275, 31), (5760, 3312, 41), (6050, 3350, 41), (6120, 3362, 41), J['orchard_w']],
     [(6.2, 7.8, 'bridge', 'Aqueduc de la Gorge')]),
    ('Route des Vergers', 'tertiary', 'asphalt',
     [J['orchard_w'], (6800, 3780, 70), (7150, 3560, 82), (7480, 3920, 100), (7820, 3640, 96), (8080, 3700, 106),
      (8280, 3760, 122), (8420, 3800, 134), (8560, 3830, 140), J['forest_foot']], []),
    ('Route de la Forêt', 'tertiary', 'asphalt',
     [J['forest_foot'], (8950, 4300, 178), (9300, 4900, 224), (9780, 5180, 261), (10220, 4960, 294), (10520, 4520, 329),
      (10700, 4130, 357), (10900, 3880, 368), J['lake_w']],
     [(6.15, 6.85, 'tunnel', 'Tunnel du Chemin de Fer')]),
    ('Route du Lac', 'tertiary', 'asphalt',
     [J['lake_w'], (11400, 3760, 392), (11760, 3720, 392), (12000, 3520, 392), J['wall_foot']], []),
    ('Le Mur', 'tertiary', 'asphalt', hairpins(J['wall_foot'], J['wall_top']), []),
    ('Route des Ponts du Ciel', 'tertiary', 'asphalt',
     [J['wall_top'], (12420, 1450, 935), (12640, 900, 948), (12650, 640, 948), (12600, 300, 955), (12560, 0, 962),
      (12660, -300, 950), (12780, -760, 970), (12760, -1100, 972), (12900, -1500, 978), (12880, -1720, 978),
      (12820, -1980, 976), J['sky_s']],
     [(2.0, 3.0, 'bridge', 'Pont du Ciel'), (5.05, 5.95, 'bridge', 'Pont des Brumes'), (9.0, 10.0, 'bridge', 'Pont des Aigles')]),
    ('Route des Vignes', 'secondary', 'asphalt',
     [J['sky_s'], (12300, -2550, 929), (11800, -2380, 883), (11300, -2700, 831), (10800, -2500, 785), (10250, -2850, 728),
      (9700, -2600, 692), (9250, -2950, 643), (8800, -2750, 600), (8200, -3050, 542), (7600, -2800, 485), (7100, -2950, 440),
      J['gorge_join'], (6100, -2900, 358), (5500, -3150, 317), (4900, -3000, 278), (4300, -3300, 236), (3750, -3250, 201),
      J['coast_e']],
     [(5.25, 5.75, 'bridge', 'Viaduc de la Bonne')]),
    ('Corniche', 'secondary', 'asphalt',
     [J['coast_e'], (2700, -3150, 150), J['mill_join'], (1500, -2400, 120), (1000, -1950, 105), (520, -1500, 80),
      (150, -1050, 60), J['headland_s']], []),
    ('Montée du Phare', 'secondary', 'asphalt',
     [J['headland_s'], (-560, -470, 62), (-760, -300, 85), (-800, -120, 102), J['lighthouse']], []),
]

SHORTCUTS = [
    # S1 Mill Lane: over the central ridge's low west end, from the aqueduct to the cliff road
    ('Chemin du Moulin', 'tertiary', 'asphalt',
     [J['mill'], (3500, 2600, 34), (3470, 2400, 45), (3380, 1800, 90), (3200, 1000, 150), (3050, 300, 182), (2900, -400, 175),
      (2650, -1200, 160), (2350, -2000, 148), J['mill_join']],
     [(0.0, 0.1, 'bridge', 'Pont de l\'Écluse'), (0.5, 0.74, 'bridge', 'Pont du Moulin')]),   # ([2 Dec, QC edgeLip] Mill Lane leaves the towpath straight over the canal: a bridge, not the water at its edge)
    # S2 Lakeshore Gorge: from the lake down its outflow's gorge through the central ridge to the descent
    ('Route des Gorges', 'tertiary', 'asphalt',
     [J['lake_w'], (10950, 3200, 386), (10700, 2400, 370), (10150, 1650, 352), (9500, 1100, 340), (8900, 450, 332),
      (8450, -300, 335), (8000, -1150, 345), (7500, -1900, 362), (7050, -2400, 380), J['gorge_join']], []),
    # S3 Harbour Lane: along the headland's sheltered side, harbour to cliff road (the Headland Laps circuit)
    ('Rue du Port', 'residential', 'sett',
     [J['harbour_s'], (60, 500, 9), (40, 120, 14), (-90, -250, 28), J['headland_s']], []),
]

# The harbour town's back street (a loop behind the quay) and the orchard village's square
TOWN = [
    ('Rue Haute', 'residential', 'sett', [(330, 1500, 5), (520, 1560, 9), (640, 1900, 12), (660, 2300, 12), (560, 2620, 10), (420, 2620, 6)], []),
    ('Rue de la Halle', 'residential', 'sett', [(640, 1900, 12), (420, 1880, 5)], []),
]

# The lighthouse's ring: round the tower and its keeper's house, from the plaza to the top of the finish ramp — so the
# lighthouse is a junction (the rides start and finish there)
RING = [('Tour du Phare', 'residential', 'paving_stones', [J['lighthouse'], (-745, 55, 108), (-820, 62, 110), (-872, 5, 110), (-860, -75, 106), (-800, -120, 102)], [])]


def _square(pts, r=9.0):
    """Control points with tight corners: a point r m either side of each interior corner (z None) holds the spline's
    radius near r (a street corner, not a sweep)."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        for p, q in ((b, a),):
            t = r / math.dist(p[:2], q[:2]); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, None))
        out.append(b)
        t = r / math.dist(b[:2], c[:2]); out.append((b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t, None))
    out.append(pts[-1])
    return out


# Kerbrume (user, 5 Dec 2026: "a town with cobblestone roads for a classic sprint"; Project doc
# claude/long-valley-kerbrume.md): the inland market town on la Brume between Port-Lanterne and the canal — the boulevard on
# the north bank (the finish straight, smooth setts), the walled old town (Ville-Close) on its knoll south of the river, a
# rough pavé lane past the paper mill. The circuit (5.3 km, clockwise): Boulevard → Pont Neuf → Rue du Faubourg → Pavé des
# Moulins → Côte de la Ville-Close (cobbles, 9 %) → Ville-Close (four square corners) → Rue Basse (cobbled descent) → Quai de
# la Brume → Pont Vieux → the Boulevard: the last corner 420 m before the line (KB_FINISH).
# Surfaces: paving_stones = smooth setts (the trim sheet's sett cell); sett = cobbles (its cobble cell); pave = the rough
# pavé (its own look: graph-road.js and lv-trim.js surface 8).
KB = {
    'quai': (330, 2950, 7),            # Quai des Lanternes's control point north of Pont de la Marée
    'w': (880, 2905, 9),               # the boulevard's west end: Pont Vieux comes in (the last corner)
    'e': (2250, 2905, 10),             # its east end: Pont Neuf leaves south, Rue de l'Écluse north to the canal
    'faub': (2150, 2520, 12),          # the faubourg's end: the pavé starts
    'mill': (2800, 2150, 17),          # the pavé's turn by the mill: Chemin des Moulins leaves east for Mill Lane
    'cote': (1950, 2020, 22),          # the foot of the Côte
    'place': (1700, 2240, 52),         # Place du Marché, inside the east gate
    'top': (1310, 2266, 48),           # the old town's west corner: Rue Basse drops north
    'quaib': (1180, 2765, 10),         # the foot of Rue Basse on the river's south quay
    'pv': (905, 2770, 9),              # the south end of Pont Vieux
    'lane': (3470, 2400, 45),          # Mill Lane's control point where Chemin des Moulins meets it
    'line': (1318, 2905, 9),           # 18 m past the finish line: Rue des Halles leaves north here, so a ride can end
                                       # just over the line and the laps run junction to junction (the gantry's north leg
                                       # stands clear of the street's mouth)
    'ecl': (2190, 3110, 10),           # Rue de l'Écluse's control point where Rue des Halles comes in
}
KB_FINISH = (1300, 2905)               # the painted line and the gantry on the boulevard (eastbound)
KB_FINISH_BEFORE_NODE = 18             # metres from the line to the junction after it (the sprint's timing)
KERBRUME = [
    ('Boulevard de la Brume', 'primary', 'paving_stones', [KB['quai'], (600, 2925, 8), KB['w'], KB['line'], (1800, 2905, 10), KB['e']], []),
    ('Rue du Faubourg', 'tertiary', 'paving_stones', [KB['e'], (2252, 2830, 10), (2245, 2660, 11), KB['faub']], [(0.3, 1.25, 'bridge', 'Pont Neuf')]),
    ('Pavé des Moulins', 'unclassified', 'pave',
     [KB['faub'], (2400, 2380, 13), (2650, 2300, 15), KB['mill'], (2700, 2010, 18), (2400, 1960, 20), (2100, 1985, 21), KB['cote']], []),
    ('Côte de la Ville-Close', 'residential', 'sett', [KB['cote'], (1860, 2090, 31), (1770, 2190, 45), KB['place']], []),
    ('Rue des Remparts', 'unclassified', 'paving_stones',
     _square([KB['place'], (1600, 2242, 53), (1598, 2345, 51), (1460, 2347, 50), (1456, 2268, 49), KB['top']], r=12.0), []),
    ('Rue Basse', 'residential', 'sett', [KB['top'], (1290, 2320, 46), (1250, 2400, 40), (1225, 2550, 25), (1200, 2690, 13), KB['quaib']], []),
    ('Quai de la Brume', 'residential', 'paving_stones', [KB['quaib'], (1000, 2772, 9), KB['pv']], []),
    ('Pont Vieux', 'residential', 'paving_stones', [KB['pv'], (885, 2840, 9), KB['w']], [(0.2, 1.4, 'bridge', 'Pont Vieux')]),
    ('Rue de l\'Écluse', 'tertiary', 'asphalt', [KB['e'], KB['ecl'], J['canal_w']], []),
    ('Rue des Halles', 'residential', 'paving_stones', [KB['line'], (1322, 2990, 10), (1380, 3040, 10), (1900, 3060, 10), KB['ecl']], []),
    ('Chemin des Moulins', 'tertiary', 'asphalt', [KB['mill'], (3150, 2300, 30), KB['lane']], []),
]
# the OSM tags a way adds to its own (tools/longvalley/world.py write_osm); the lanes' narrow widths are the map config's
# widthByName (tools/city/longvalley.json: the pavé 4.5 m, the old town's lane 5 m)
EXTRA_TAGS = {}
# the town's level ground (world.py: no hills rise in it) and its built-up cover: the boulevard's blocks, the knoll, the
# faubourg and the mill's yard inside the pavé's bend
KERBRUME_TOWN = [(800, 2700), (1100, 2720), (1150, 2160), (1850, 2120), (2150, 2120), (2700, 2150), (2900, 2350), (2850, 2700),
                 (2400, 2780), (2350, 3150), (1900, 3170), (800, 3150)]
# level pads (world.py: the ground fixed at z inside each ring) where the borrowed buildings stand: the market square
# inside the old town's lanes, the church's terrace beside it, the paper mill's yard in the pavé's bend
KB_PADS = [
    {'name': 'Place du Marché', 'ring': [(1468, 2205), (1588, 2205), (1588, 2337), (1468, 2337)], 'z': 50.5},
    {'name': 'Notre-Dame-de-la-Brume', 'ring': [(1612, 2258), (1720, 2258), (1720, 2372), (1612, 2372)], 'z': 52.5},
    {'name': 'Moulin de la Brume', 'ring': [(2330, 2440), (2600, 2380), (2760, 2430), (2760, 2660), (2330, 2690)], 'z': 14.0},
]
# the old town's ring wall (placements/town.py builds it, broken by gates where a way runs through; world.py keeps the
# plain houses 2 m off it)
KB_WALL = [(1215, 2225), (1450, 2185), (1600, 2172), (1705, 2160), (1760, 2170), (1795, 2240), (1790, 2330), (1765, 2425),
           (1500, 2428), (1200, 2422)]
# no plain footprints here (world.py buildings): the pads, the finish esplanade (fan zone, podium), the chapel on the
# boulevard, the east gate, the gable row facing the square (all heroes: placements/town.py)
KB_KEEP = [p['ring'] for p in KB_PADS] + [
    [(1120, 2840), (1530, 2840), (1530, 2897), (1120, 2897)],      # the esplanade
    [(1870, 2840), (1975, 2840), (1975, 2897), (1870, 2897)],      # the chapel
    [(1715, 2150), (1810, 2150), (1810, 2245), (1715, 2245)],      # the east gate
    [(1455, 2349), (1605, 2349), (1605, 2385), (1455, 2385)],      # the gable row
]

def _switchbacks(x0, x1, y0, y1, n):
    """Hairpin legs across the slope between x0 and x1, alternately, climbing from y0 to y1 (either way: north or south)
    with n semicircle hairpins (radius |y1 - y0| / n / 2) out past the legs' ends. Control points with z None: the climb
    runs at one grade between the stack's ends."""
    pts, dy = [], (y1 - y0) / n
    for k in range(n + 1):
        y = y0 + k * dy
        a, b = (x0, x1) if k % 2 == 0 else (x1, x0)
        pts.append((a, y, None)); pts.append((b, y, None))
        if k < n:
            r, side = dy / 2, (1 if b > a else -1)
            for i in range(1, 8):
                t = math.pi * i / 8
                pts.append((b + side * abs(r) * math.sin(t), y + r - r * math.cos(t), None))
    return pts


# Route du Pic des Brumes (user, 5 Dec 2026: "a Skyrim inspired map … start in Kerbrume, leave out towards a valley, then
# head towards a mountain … villages, gradually more alpine … snowy, rugged rocks, pine trees, snow banks and bluffs …
# switchbacks then flats, a tunnel flat relax section … a climb to a summit peak"; revised to 25–30 km; Project doc
# claude/long-valley-pic.md): from the canal junction by Kerbrume up la Brume's valley (Saint-Aubin, Valbrume), the Combe
# de Fer's hairpins, the Plateau des Granges and the Tunnel des Neiges, the Haut-Col's hairpins into the snow, the snowy
# ledge, the summit's hairpins and the loop round the top (two halves: a rider can turn round there and descend).
PIC = {
    'valbrume': (4700, 6900, 215),
    'granges': (5750, 7850, 650),
    'col_foot': (8300, 7980, 700),
    'col': (9250, 7080, 1120),
    'ledge_end': (10300, 7120, 1180),
    'summit_s': (11080, 7930, 1540),    # the top of the climb: the loop leaves and comes back here
    'summit': (11180, 8130, 1550),      # the loop's far side: the summit finish
    'summit_w': (11040, 8100, 1548),    # the loop's west corner
}
PIC_ROADS = [
    ('Route de la Brume', 'tertiary', 'asphalt',
     [J['canal_w'], (3000, 3700, 35), (3850, 4400, 72), (3990, 4750, 85), (4070, 4900, 90), (4150, 5300, 110), (4300, 6300, 170),
      PIC['valbrume']], [(2.85, 4.15, 'bridge', 'Pont de Saint-Aubin')]),
    ('Combe de Fer', 'tertiary', 'asphalt',
     [PIC['valbrume'], (4950, 7000, None)] + _switchbacks(5050, 5650, 7050, 7750, 8) + [PIC['granges']], []),
    ('Route des Granges', 'tertiary', 'asphalt',
     [PIC['granges'], (6500, 8030, 665), (7100, 8100, 672), (7700, 8060, 690), PIC['col_foot']],
     [(2.85, 3.7, 'tunnel', 'Tunnel des Neiges')]),
    ('Montée du Haut-Col', 'tertiary', 'asphalt',
     [PIC['col_foot'], (8450, 7920, None)] + _switchbacks(8550, 9100, 7850, 7150, 8) + [PIC['col']], []),
    ('Corniche des Neiges', 'tertiary', 'asphalt', [PIC['col'], (9800, 7020, 1150), PIC['ledge_end']], []),
    ('Montée du Pic', 'tertiary', 'asphalt',
     [PIC['ledge_end'], (10420, 7200, None)] + _switchbacks(10500, 10950, 7250, 7810, 8) + [(11010, 7880, None), PIC['summit_s']], []),
    # (the loop in three named pieces: two ways between the same two nodes would be one too many for the graph's builder
    #  — it keeps one of a pair of near-equal parallel ways)
    ('Boucle du Pic (est)', 'residential', 'asphalt', [PIC['summit_s'], (11200, 8000, 1546), PIC['summit']], []),
    ('Boucle du Pic (nord)', 'residential', 'asphalt', [PIC['summit'], (11110, 8165, 1549), PIC['summit_w']], []),
    ('Boucle du Pic (ouest)', 'residential', 'asphalt', [PIC['summit_w'], (11030, 8000, 1543), PIC['summit_s']], []),
]
# the massif the route climbs into (world.py: its peaks and ridges rise here, the summit kept the top of its own knoll;
# the snow cover's box: graph-world.js profile.snow)
PIC_MASSIF = [(4600, 6600), (9000, 6300), (12600, 6300), (14500, 8000), (14500, 9500), (4600, 9500)]

# Île de Braise (7 Dec): the volcanic island off the headland — its viaduct, ring road, climb and crest loop
# (tools/longvalley/island.py: one place for the island's shape and roads)
import island as _ISL   # (tools/longvalley is on the path wherever layout is imported)
ISLAND_ROADS = _ISL.ROADS

ROADS = LOOP + SHORTCUTS + TOWN + RING + KERBRUME + PIC_ROADS + ISLAND_ROADS


def catmull(pts, step=5.0):
    """Centripetal Catmull-Rom through pts (x, y) → samples every ~step m, with each control point's index kept."""
    P = [(p[0], p[1]) for p in pts]
    if len(P) == 2:
        L = math.dist(P[0], P[1]); n = max(1, int(L / step))
        return [(P[0][0] + (P[1][0] - P[0][0]) * i / n, P[0][1] + (P[1][1] - P[0][1]) * i / n) for i in range(n + 1)], [0, n]
    ext = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1])] + P + [(2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]
    out, idx = [P[0]], [0]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        def tj(ti, a, b): return ti + max(1e-6, math.dist(a, b)) ** 0.5
        t0 = 0; t1 = tj(t0, p0, p1); t2 = tj(t1, p1, p2); t3 = tj(t2, p2, p3)
        seg = math.dist(p1, p2); n = max(1, int(seg / step))
        for k in range(1, n + 1):
            t = t1 + (t2 - t1) * k / n
            def lerp(a, b, ta, tb):
                if tb == ta: return a
                return ((tb - t) / (tb - ta) * a[0] + (t - ta) / (tb - ta) * b[0], (tb - t) / (tb - ta) * a[1] + (t - ta) / (tb - ta) * b[1])
            A1 = lerp(p0, p1, t0, t1); A2 = lerp(p1, p2, t1, t2); A3 = lerp(p2, p3, t2, t3)
            B1 = lerp(A1, A2, t0, t2); B2 = lerp(A2, A3, t1, t3)
            out.append(lerp(B1, B2, t1, t2))
        idx.append(len(out) - 1)
    return out, idx


def sample_road(road, step=5.0):
    """(name, kind, surface, [(x, y, z)], spans as [(i0, i1, kind, name)] sample indices, s (arc length per sample))."""
    name, kind, surf, pts, spans = road
    xy, idx = catmull(pts, step)
    s = [0.0]
    for a, b in zip(xy, xy[1:]): s.append(s[-1] + math.dist(a, b))
    # z: linear in arc length between the control points that carry a z
    known = [(s[i], p[2]) for i, p in zip(idx, pts) if p[2] is not None]
    z = []
    k = 0
    for si in s:
        while k + 1 < len(known) - 1 and known[k + 1][0] < si: k += 1
        (sa, za), (sb, zb) = known[k], known[min(k + 1, len(known) - 1)]
        z.append(za if sb == sa else za + (zb - za) * max(0, min(1, (si - sa) / (sb - sa))))
    # ease the corners of the profile (a 120 m window; the ends stay put so junctions match)
    if len(z) > 50:
        w = 12
        zz = z[:]
        for i in range(w, len(z) - w): zz[i] = sum(z[i - w:i + w + 1]) / (2 * w + 1)
        z = zz
    def at(c):   # control-point index space → sample index
        i = int(math.floor(c)); f = c - i
        if i >= len(idx) - 1: return idx[-1]
        return int(round(idx[i] + (idx[i + 1] - idx[i]) * f))
    sp = [(at(c0), at(c1), k_, n_) for c0, c1, k_, n_ in spans]
    return name, kind, surf, [(x, y, zz_) for (x, y), zz_ in zip(xy, z)], sp, s


# The river from the north hills: through the ravine under the aqueduct, then west along Valley A's floor to the harbour
RIVER = [(4060, 7600), (4040, 5200), (4010, 3800), (3995, 3110), (3960, 2860), (3500, 2800), (2600, 2810), (1600, 2830),
         (900, 2800), (380, 2790), (150, 2790)]
# The canal's pounds (towpath x ranges → water level) and its locks: computed below from the towpath's profile.
# ([2 Dec, QC edgeLip] each lock at the TOP of its towpath ramp — the ramp beside the lower pound, the towpath already a
#  metre over the upper pound where it starts; three locks, the canal's head basin where the last ramp begins)
# (the canal's water is a ribbon under its towpath — js/world/toolbox/landmarks/cny-landmarks.js 'canal' — not a pool)
AQUEDUCT = (3760, 4260)
LAKE = {'c': (11470, 3380), 'a': 420, 'b': 240, 'level': 386.0, 'name': 'Lac des Brumes'}
# The pillar basin under the Sky Bridges (the cloud sea's floor)
BASIN = [(11900, 1500), (12300, 1600), (12900, 1550), (13500, 1200), (13800, 500), (13900, -400), (13800, -1300), (13500, -2000),
         (13000, -2350), (12500, -2300), (12050, -1900), (11850, -1100), (11800, -200), (11850, 700)]
BASIN_FLOOR = 520.0
# la Bonne: the side gorge from the central ridge that the viaduct crosses on the descent, down into la Vive
BONNE = [(9820, -1300), (9900, -2100), (9980, -2730), (10040, -3150)]
# la Vive: Valley B's river, below the descent on its south side, over the cliff into the cove (the waterfall)
VIVE = [(12350, -2950), (11700, -2900), (11000, -2950), (10500, -3100), (10040, -3150), (9300, -3250), (8600, -3150),
        (7900, -3350), (7200, -3200), (6500, -3150), (5900, -3350), (5200, -3400), (4500, -3550), (3800, -3600), (3350, -3640)]
VIVE_FLOOR = [(0, 930), (.12, 820), (.25, 700), (.32, 600), (.45, 500), (.6, 410), (.72, 330), (.85, 230), (.95, 160), (1, 140)]


# ([2 Dec, QC edgeDitch] the canal's centre line this far south of the towpath (was 12: the towpath's edge was the
#  water's edge, and its bank had no room to fall to a lower pound)
def canal_off(x):
    """18 m; easing to 12 m by the aqueduct, whose trunk runs 12 m beside the towpath's deck."""
    d = max(AQUEDUCT[0] - x, x - AQUEDUCT[1], 0.0)
    t = min(1.0, max(0.0, (d - 60) / 120)); t = t * t * (3 - 2 * t)
    return 12.0 + 6.0 * t


CANAL_OFF = canal_off


def _canal_flight(x_start=2150.0, x_end=6130.0, lift=2.5, head=1.0, base=10.0):
    """The canal's pounds and locks from the towpath's own profile ([2 Dec, QC edgeDitch]: a flight of small locks, not
    three 10 m ones — the towpath climbs beside each pound only `lift` m before the next lock, at the top of its ramp,
    so it is never more than lift + head over the water beside it). Pounds: [(x0, x1, level)]; locks: [x]."""
    tow = [r for r in LOOP if r[0] == 'Chemin de Halage'][0]
    P = sample_road(tow)[3]
    pounds, locks, x0, lv = [], [], x_start, base
    for x, _, z in P:
        if x < x_start or x >= x_end: continue
        if AQUEDUCT[0] <= x < AQUEDUCT[1]:   # (the aqueduct's trunk: no pound, no lock; the pound before it ends there)
            if x0 < AQUEDUCT[0]: pounds.append((x0, AQUEDUCT[0], lv)); x0 = AQUEDUCT[1]
            continue
        while z - head >= lv + lift - 1e-6:
            pounds.append((x0, round(x, 1), lv)); locks.append(round(x, 1)); x0, lv = round(x, 1), lv + lift
    pounds.append((x0, x_end, lv))
    return pounds, locks


POUNDS, LOCKS = _canal_flight()


# Route B · Tour des Gorges (7 Dec; Project doc claude/long-valley-flat-routes-plan.md, revised: a 60–80 m valley floor,
# not 250 m; the south-shore road dropped — the lake's south bank is the Wall's escarpment): the gorge road's east bank,
# Chemin de la Rive, from the Pont des Gorges north to rejoin the gorge road below the lake; between the two roads the
# stream (la Brumette) and, at the low point, the tarn (Étang des Gorges). The gorge road itself is not moved a metre.
def _route_b():
    gr = [r for r in ROADS if r[0] == 'Route des Gorges'][0]
    _, _, _, P, _, s = sample_road(gr)
    def near_s(t):
        i = min(range(len(P)), key=lambda k: abs(s[k] - t))
        return i - (i % 2)   # (an even sample: the gorge road's OSM ways keep every other one — the junction's node)
    i_pont, i_join, i_tarn = near_s(6840), near_s(600), near_s(4020)
    def nrm(i):
        a, b = P[max(0, i - 2)], P[min(len(P) - 1, i + 2)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        return -dy / L, dx / L   # (left of the samples' run south-west: the valley's east side)
    def off(i):
        t = s[i]
        o = 70.0 + 50.0 * math.exp(-((t - s[i_tarn]) / 260.0) ** 2)   # (wider round the tarn)
        return o
    pts = []
    for i in [k for k in range(i_pont, i_join, -30) if k > i_join + 45] + [i_join + 16, i_join]:   # (the last leg comes in across, at ~45°: not alongside — the builder drops a way drawn over another)
        nx, ny = nrm(i); o = off(i) if i != i_pont else 70.0
        if i == i_join + 16: o = 55.0
        z = P[i][2] + (1.0 if i != i_join else 0.0)
        pts.append((P[i][0] + nx * o, P[i][1] + ny * o, z) if i != i_join else tuple(P[i]))
    nx, ny = nrm(i_pont)
    pont = [tuple(P[i_pont]), (P[i_pont][0] + nx * 70, P[i_pont][1] + ny * 70, P[i_pont][2] + 1.0)]
    mid = [(P[i][0] + nrm(i)[0] * off(i) * .5, P[i][1] + nrm(i)[1] * off(i) * .5, P[i][2]) for i in range(i_pont, i_join + 40, -10)]
    tn = nrm(i_tarn); tc = (P[i_tarn][0] + tn[0] * 52, P[i_tarn][1] + tn[1] * 52)
    a_ = P[min(len(P) - 1, i_tarn + 2)]; b_ = P[max(0, i_tarn - 2)]
    tarn = {'c': tc, 'a': 170.0, 'b': 30.0, 'ang': math.atan2(a_[1] - b_[1], a_[0] - b_[0]), 'level': round(P[i_tarn][2] - 1.8, 1), 'name': 'Étang des Gorges'}
    roads = [('Pont des Gorges', 'tertiary', 'asphalt', pont, [(0.25, 0.75, 'bridge', 'Pont des Gorges')]),
             ('Chemin de la Rive', 'tertiary', 'asphalt', pts, [])]
    return roads, mid, tarn, {'pont': tuple(P[i_pont]), 'join': tuple(P[i_join]), 'rive_s': pont[1]}


ROUTE_B_ROADS, BRUMETTE, ETANG, ROUTE_B_J = _route_b()
ROADS += ROUTE_B_ROADS


def _gorge_places():
    """(7 Dec, pass 2) the gorge's mill beside the stream (its wheel on the water), a hut by the tarn: (x, y, yaw)."""
    i = len(BRUMETTE) * 3 // 10   # (the stream's line runs from the Pont north: the mill ~30 % up it)
    (x, y, _), (x2, y2, _) = BRUMETTE[i], BRUMETTE[i + 1]
    dx, dy = x2 - x, y2 - y; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    mill = (x + nx * 10.5, y + ny * 10.5, math.atan2(dy, dx))   # (8 m deep: clear of the Route des Gorges' verge)
    tx, ty = ETANG['c']; a = ETANG['ang']
    b = a + math.pi / 2   # ([8 Dec] on the tarn's flank, clear of la Brumette's inflow at its end)
    hut = (tx + math.cos(b) * (ETANG['b'] + 24), ty + math.sin(b) * (ETANG['b'] + 24), a)
    return mill, hut, (x + nx * 1.9, y + ny * 1.9, math.atan2(dy, dx))   # (the wheel in the channel, against the mill's bank)


GORGE_MILL, GORGE_HUT, GORGE_WHEEL = _gorge_places()


# The moor's road (7 Dec; tools/longvalley/moor.py): a stem off Route des Vignes, a loop round the Landes des Brumes
def _moor():
    import moor as _M
    return _M.roads(catmull, J['gorge_join'])   # (off the junction already there — Route des Gorges meets the vineyard road: no new node on the rides' road)


MOOR_ROADS = _moor()
ROADS += MOOR_ROADS


# The north shore desert (9 Dec; tools/longvalley/desert.py): Route des Dunes off the Quai des Lanternes, the trails to
# the oasis, the circuit round it
def _desert():
    import desert as _D
    q = [r for r in ROADS if r[0] == 'Quai des Lanternes'][0]
    _, _, _, P, _, _ = sample_road(q)
    i = min(range(len(P)), key=lambda k: math.dist(P[k][:2], _D.JQ))
    i -= i % 2   # (an even sample: the quay's OSM ways keep every other one — the junction's node)
    return _D.build(catmull, P[i])


DESERT_ROADS, DESERT_J = _desert()
ROADS += DESERT_ROADS
