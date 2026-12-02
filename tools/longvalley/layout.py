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


# The loop, in riding order. Each segment: (name, highway, surface, points, spans)
#   spans: [(c0, c1, 'bridge' | 'tunnel', name)] in control-point index space (5.5: halfway from point 5 to point 6)
LOOP = [
    ('Lighthouse Road', 'secondary', 'asphalt',
     [J['lighthouse'], (-520, 180, None), (-300, 420, None), (-90, 640, None), J['harbour_s']], []),
    ('Quai des Lanternes', 'secondary', 'paving_stones',
     [J['harbour_s'], (200, 1150, 6), (330, 1500, 5), (420, 1880, 5), (470, 2250, 5), (420, 2620, 6), (330, 2950, 7),
      (420, 3300, 8), (760, 3540, 9), (1250, 3600, 10), (1700, 3460, 10), J['canal_w']],
     [(5.4, 5.64, 'bridge', 'Pont de la Marée')]),
    ('Canal Towpath', 'tertiary', 'compacted',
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
     [J['mill'], (3500, 2600, 30), (3380, 1800, 90), (3200, 1000, 150), (3050, 300, 182), (2900, -400, 175),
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

ROADS = LOOP + SHORTCUTS + TOWN + RING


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
# (the canal's water is a ribbon under its towpath — js/world/toolbox/city/cny-landmarks.js 'canal' — not a pool)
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
    tow = [r for r in LOOP if r[0] == 'Canal Towpath'][0]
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
