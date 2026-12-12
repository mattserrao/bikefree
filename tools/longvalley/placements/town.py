"""Long Valley — Kerbrume's placements (user, 5 Dec 2026: "a town with cobblestone roads for a classic sprint"; Project doc
claude/long-valley-kerbrume.md), merged into routes/cities/longvalley-heroes.json by heroes.py and built by
js/world/toolbox/landmarks/longvalley/town.js (model lv_kerbrume): the walled old town (ramparts, towers, two gates), the
market square (town hall, weigh house, fountain, stalls), the church on its terrace, the gable row facing the square,
the paper mill in the pavé's bend, the boulevard (lamps, awnings, barriers, crowds), the finish (gantry, line, podium,
fan zone on the esplanade, the 500/300/200/100 m boards, the flamme rouge on Rue Basse), bunting over the Côte and
Rue Basse, the chapel by the river.

The borrowed pieces are models/longvalley/kerbrume.json (tools/longvalley/slice_kerbrume.py): each centred on its
footprint; a "house" piece's front faces its +z, the others' long axis is +x. Here a piece is placed by its spot and
either `x` (the map direction [east, north] its +x runs along) or `z` (the direction its +z — its front — faces).
Heights are taken at run time (the builder: the ground's lowest under the footprint).
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = json.load(open(os.path.join(HERE, '..', '..', '..', 'models', 'longvalley', 'kerbrume.json')))['assets']


def bbox(k):
    return KIT[f'kb_{k}']['bbox']


def _dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])


def _cross(p, q, a, b):
    """The crossing of segments pq and ab: (t on pq, point) or None."""
    d1 = (q[0] - p[0], q[1] - p[1]); d2 = (b[0] - a[0], b[1] - a[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9: return None
    t = ((a[0] - p[0]) * d2[1] - (a[1] - p[1]) * d2[0]) / den
    u = ((a[0] - p[0]) * d1[1] - (a[1] - p[1]) * d1[0]) / den
    if 0 <= t <= 1 and 0 <= u <= 1: return t, (p[0] + d1[0] * t, p[1] + d1[1] * t), d2
    return None


def placements(road, ll, offset_line, LY):
    KB = LY.KB
    L = lambda p: ll(p[0], p[1])
    out = {'label': 'Kerbrume', 'model': 'lv_kerbrume', 'center': ll(1500, 2600), 'pieces': [], 'walls': [], 'gates': [],
           'lamps': [], 'awnings': [], 'barriers': [], 'crowds': [], 'boards': [], 'bunting': []}
    # the streets' sidewalks by way name (routes/cities/longvalley-city.json, written before this step): the builder stands
    # the barriers, boards and crowds on the sidewalk's top, not on the ground cut 0.35 m under the road beside it
    # (user, 5 Dec: "street signs are too low as are crowds cheering")
    try:
        CJ = json.load(open(os.path.join(HERE, '..', '..', '..', 'routes', 'cities', 'longvalley-city.json')))
        GJ = json.load(open(os.path.join(HERE, '..', '..', '..', 'routes', 'cities', 'longvalley.json')))
        names = {e['id']: e.get('name', '') for e in GJ['edges']}
        out['walks'] = {}
        for eid, d in CJ.get('edges', {}).items():
            if d.get('walk', 0) > 0 and names.get(eid): out['walks'][names[eid]] = max(out['walks'].get(names[eid], 0), d['walk'])
    except (OSError, ValueError):
        out['walks'] = {}
    put = lambda k, p, **kw: out['pieces'].append({'k': f'kb_{k}', 'p': L(p), **{a: [round(v, 4) for v in b] for a, b in kw.items()}})

    # ---- the circuit, line to line (for the boards and the flamme rouge): the ways in riding order, joined
    order = [('Boulevard de la Brume', LY.KB_FINISH, KB['e']), ('Rue du Faubourg', None, None), ('Pavé des Moulins', None, None),
             ('Côte de la Ville-Close', None, None), ('Rue des Remparts', None, None), ('Rue Basse', None, None),
             ('Quai de la Brume', None, None), ('Pont Vieux', None, None), ('Boulevard de la Brume', KB['w'], LY.KB_FINISH)]
    lap, deck = [], []
    for nm, a, b in order:
        _, _, _, P, sp, _ = road(nm)
        i0 = 0 if a is None else min(range(len(P)), key=lambda i: _dist(P[i], a))
        i1 = len(P) - 1 if b is None else min(range(len(P)), key=lambda i: _dist(P[i], b))
        on = [any(x0 - 1 <= i <= x1 + 1 for x0, x1, k, _ in sp if k == 'bridge') for i in range(i0, i1 + 1)]
        lap += P[i0:i1 + 1] if not lap else P[i0 + 1:i1 + 1]
        deck += on if not deck else on[1:]
    s = [0.0]
    for p, q in zip(lap, lap[1:]): s.append(s[-1] + _dist(p, q))
    total = s[-1]
    out['lapM'] = round(total)

    def at_to_go(m):
        """The circuit's point m metres before the line: (x, y, z), its direction of travel."""
        t = total - m
        i = max(1, min(len(s) - 2, next(k for k, v in enumerate(s) if v >= t)))
        while deck[i] and i < len(s) - 2: i += 1   # (off a bridge's deck: on toward the line to its end)
        p, q = lap[i - 1], lap[i + 1]
        d = _dist(p, q) or 1
        return lap[i], ((q[0] - p[0]) / d, (q[1] - p[1]) / d)

    # ---- the walls: the old town's ring, broken where a way runs through (a gate there: the Côte's east gate, Rue Basse's
    # north gate) and kept 7 m clear of every other way
    ring = LY.KB_WALL
    ways = {nm: [(p[0], p[1]) for p in road(nm)[3]] for nm in ('Côte de la Ville-Close', 'Rue Basse', 'Rue des Remparts')}
    loop = ring + [ring[0]]
    for k in range(len(ring)):
        p, q = loop[k], loop[k + 1]
        cuts = []
        for nm, W in ways.items():
            for a, b in zip(W, W[1:]):
                c = _cross(p, q, a, b)
                if c and not any(abs(c[0] - o[0]) * _dist(p, q) < 6 for o in cuts):   # (a crossing at a sample: once)
                    t, pt, d2 = c
                    cuts.append((t, pt, d2, nm))
        seg_len = _dist(p, q)
        t0 = 0.0
        for t, pt, d2, nm in sorted(cuts):
            gap = 14.0 / seg_len   # (the gate: ±14 m along the wall — the road and a tower each side)
            if t - gap > t0: out['walls'].append([L((p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0)), L((p[0] + (q[0] - p[0]) * (t - gap), p[1] + (q[1] - p[1]) * (t - gap)))])
            dl = math.hypot(*d2)
            out['gates'].append({'name': 'Porte de l\'Est' if nm.startswith('Côte') else 'Porte de la Brume', 'p': L(pt),
                                 'road': [round(d2[0] / dl, 4), round(d2[1] / dl, 4)],
                                 'wall': [round((q[0] - p[0]) / seg_len, 4), round((q[1] - p[1]) / seg_len, 4)],
                                 'hw': 3.5 if nm != 'Rue des Remparts' else 2.5})
            t0 = t + gap
        if t0 < 1: out['walls'].append([L((p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0)), L(q)])
    # the towers at the ring's corners (the gates have their own)
    for k, p in enumerate(ring):
        put('os_gates_bucksturm' if k in (0, 7) else ('os_town2_hellingsturm' if k % 2 else 'os_town2_pluemersturm'), p)

    # the squares' paving (the market square and the church's terrace: their pads, inset from the lanes)
    out['paved'] = [[L(p) for p in pad['ring']] for pad in LY.KB_PADS if pad['name'] != 'Moulin de la Brume']
    # ---- the market square (Place du Marché: its pad, z 50.5; the lane round it on three sides)
    put('os_altstadt_rathaus', (1528, 2228), x=(1, 0))                    # the town hall, its long side on the square
    put('os_altstadt_brunnen', (1528, 2292))
    put('os_town2_stadtwaage', (1556, 2292), z=(-1, 0))                  # the weigh house, facing west across the square
    put('os_town2_steinwerk', (1488, 2316), z=(1, 0))
    put('os_town2_ledenhof', (1490, 2262), z=(1, 0))
    out['stalls'] = [{'p': L((1510 + 12 * k, 2318)), 'face': [0, -1], 'v': k % 3} for k in range(4)] + \
                    [{'p': L((1510 + 12 * k, 2262)), 'face': [0, 1], 'v': (k + 1) % 3} for k in range(3)]
    for k, (x, y) in enumerate([(1500, 2300), (1556, 2300), (1500, 2275), (1556, 2275)]):
        put('os_ends_parasol', (x, y)); put('os_west_beerset', (x + 2.6, y + 1.5))
    # the church on its terrace (z 52.5), the nave east–west
    put('os_altstadt_marien', (1666, 2315), x=(1, 0))
    # the gable row facing the square across the lane (its north side), from the east corner west
    lane_y = 2347 + 2.5 + 1.4
    x = 1594.0
    for k in ['os_altstadt_giebel_853', 'os_altstadt_giebel_857', 'os_altstadt_giebel_846', 'os_altstadt_giebel_858', 'os_altstadt_giebel_847',
              'os_altstadt_giebel_855', 'os_altstadt_giebel_852', 'os_altstadt_giebel_854', 'os_altstadt_giebel_851', 'os_altstadt_giebel_846',
              'os_altstadt_giebel_847']:
        b = bbox(k[3:] if k.startswith('kb_') else k)
        w, d = b[3] - b[0], b[5] - b[2]
        if x - w < 1462: break
        put(k, (x - w / 2, lane_y + d / 2), z=(0, -1))
        x -= w + 0.25

    # ---- the paper mill (Moulin de la Brume) in the pavé's bend: its yard's pad, z 14
    put('os_schoeller_mill2', (2440, 2600), x=(1, 0))
    put('os_schoeller_mill6', (2560, 2530), x=(1, 0))
    put('os_schoeller_silos', (2660, 2600), x=(1, 0))
    put('os_schoeller_chimney', (2690, 2520))
    put('os_schoeller_boiler', (2690, 2452))
    # ([cdb polish 2, 12 Dec] review item 47, "the lone tower on a lawn in the Faubourg": it stood 70 m west of the mill, alone
    #  in the grass — now the mill's stair tower, against the east gable of the main block)
    put('os_schoeller_tower', (2480.5, 2597))
    put('os_schoeller_yard', (2500, 2470), x=(1, 0))

    # ---- the chapel on the boulevard's river side
    put('os_town2_kleinekirche', (1922, 2868), x=(1, 0))

    # ---- the boulevard: its samples, eastbound (right of travel: south, the river side)
    B = road('Boulevard de la Brume')[3]
    iw = min(range(len(B)), key=lambda i: _dist(B[i], KB['w'])); ie = min(range(len(B)), key=lambda i: _dist(B[i], KB['e']))
    def side_line(off, x0, x1, skip=()):
        """Runs of the boulevard's offset line between x0 and x1, broken where x falls in a skip range."""
        pts = offset_line(B, off, iw, ie, 1)
        runs, cur = [], []
        for x, y, _ in pts:
            ok = x0 <= x <= x1 and not any(a <= x <= b for a, b in skip)
            if ok: cur.append(L((x, y)))
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
        return [r for r in runs if len(r) > 1]
    mouth = [(1303, 1338)]   # Rue des Halles's mouth just past the line (north side)
    # the sidewalks kept clear (no city tree on the barriers' or the lamps' line): runs both sides, 6.5–10 m off
    out['keep'] = side_line(7.2, 880, 2250) + side_line(-7.2, 880, 2250) + side_line(9.4, 880, 2250) + side_line(-9.4, 880, 2250)
    out['barriers'] = [{'side': 'S', 'runs': side_line(6.7, 935, 1660)}, {'side': 'N', 'runs': side_line(-6.7, 935, 1660, mouth)}]
    out['crowds'] = [{'runs': side_line(7.35, 940, 1650), 'dens': .9, 'back': .8}, {'runs': side_line(-7.35, 940, 1650, mouth), 'dens': .8, 'back': .8}]   # (on the sidewalk, behind the barriers)
    # lamps both sides every 28 m (not in the junctions' mouths, not by the gantry's legs)
    for off, skip in ((7.7, [(870, 900), (1286, 1314), (2238, 2262)]), (-7.7, [(870, 900), (1288, 1340), (2238, 2262)])):
        last = None
        for x, y, _ in offset_line(B, off, iw, ie, 1):
            if any(a <= x <= b for a, b in skip): continue
            if last is None or _dist(last, (x, y)) >= 28:
                last = (x, y); out['lamps'].append({'p': L((x, y)), 'side': 1 if off > 0 else -1})
    # awnings on the north side's shop fronts (the builder keeps those with a wall behind)
    for x, y, _ in offset_line(B, -8.8, iw, ie, 9):   # ([7 Dec] on the terraces' fronts: the sidewalk's back edge)
        if 1300 <= x <= 1340: continue
        out['awnings'].append({'p': L((x, y)), 'wall': [0, 1]})
    # the finish: the gantry and the line across the boulevard, the podium on the esplanade
    out['finish'] = {'p': L(LY.KB_FINISH), 'dir': [1, 0], 'hw': 6.0, 'name': 'KERBRUME'}
    out['podium'] = L((1338, 2879))
    # the boards before the line (right side) and the flamme rouge over the road at 1 km
    for m in (500, 300, 200, 100):
        (x, y, _), (dx, dy) = at_to_go(m)
        hw = 6.0 if m <= 420 else 3.5
        out['boards'].append({'m': m, 'p': L((x + dy * (hw + 1.4), y - dx * (hw + 1.4))), 'dir': [round(dx, 4), round(dy, 4)]})
    (x, y, _), (dx, dy) = at_to_go(1000)
    out['flamme'] = {'p': L((x, y)), 'dir': [round(dx, 4), round(dy, 4)], 'hw': 3.5}

    # ---- the esplanade's fan zone (between the boulevard and the river, the line's side)
    for x in (1170, 1232, 1440):
        put('os_west_tent', (x, 2867), x=(1, 0))
    put('os_west_kiosk', (1385, 2862)); put('os_west_kiosk', (1492, 2858))
    for k in range(10):
        put('os_west_beerset', (1372 + 11 * (k % 5), 2846 + 9 * (k // 5)), x=(1, 0))
    for k, x in enumerate((1378, 1400, 1422, 1444)):
        put('os_ends_parasol', (x + 4, 2850 + 9 * (k % 2)))
    put('os_west_bauwagen', (1205, 2849), x=(1, 0))
    put('nyc_cart_pretzel', (1505, 2880)); put('nyc_cart_icecream', (1517, 2866)); put('nyc_cart_hotdog', (1150, 2884))
    put('nyc_pedicab', (1520, 2888))
    for k in range(6): put('os_west_deckchair', (1455 + 3 * k, 2846), z=(0, -1))
    for x in (1130, 1268, 1360): put('nyc_bench', (x, 2850))

    # ---- bunting over the Côte and Rue Basse (strings across the way, ends on the house walls or on poles)
    for nm, fr in (('Côte de la Ville-Close', (.35, .5, .65)), ('Rue Basse', (.08, .16, .45, .55))):
        P = road(nm)[3]
        for f in fr:
            i = max(1, min(len(P) - 2, int(f * (len(P) - 1))))
            dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; d = math.hypot(dx, dy) or 1
            out['bunting'].append({'p': L(P[i]), 'dir': [round(dx / d, 4), round(dy / d, 4)]})
    # spectators on the Côte (the climb: both verges) and along the square's inner side of the lane
    P = road('Côte de la Ville-Close')[3]; n = len(P)
    out['crowds'].append({'runs': [[L(p) for p in offset_line(P, 4.3, n // 5, n - 4, 1)], [L(p) for p in offset_line(P, -4.3, n // 5, n - 4, 1)]], 'dens': .7, 'back': .8})
    R = road('Rue des Remparts')[3]; n = len(R)
    out['crowds'].append({'runs': [[L(p) for p in offset_line(R, -3.0, int(n * .2), int(n * .74), 1)]], 'dens': .45, 'back': 1.0})
    # ---- [7 Dec, the review: claude/kerbrume-review-2026-12-07.md] the river front, the lanes' detail, the square's
    # trees and terraces, the street names
    from kerbrume_rows import half_of, KB_WALK
    # the river la Brume through the town: its line every 4 m, broken round the two bridges (Pont Vieux, Pont Neuf)
    R = [p for p in LY.RIVER]
    def cross_of(nm):
        P = road(nm)[3]
        best = None
        for a, b in zip(R, R[1:]):
            for q, r in zip(P, P[1:]):
                c = _cross((q[0], q[1]), (r[0], r[1]), a, b)
                if c: best = c[1]
        return best
    bridges = [c for c in (cross_of('Pont Vieux'), cross_of('Rue du Faubourg')) if c]
    line, runs = [], []
    for a, b in zip(R, R[1:]):
        n = max(1, int(_dist(a, b) / 4))
        for k in range(n):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            if not (860 <= x <= 2290): continue
            if any(_dist((x, y), c) < 18 for c in bridges):
                if line: runs.append(line); line = []
                continue
            line.append((x, y))
    if line: runs.append(line)
    out['river'] = {'runs': [[L(p) for p in r] for r in runs if len(r) > 3], 'hw': 6.0}
    # the town's streets: their lines every 6 m, half widths and sidewalks (wall lamps, street names, retaining walls)
    out['lanes'] = []
    for nm in ('Côte de la Ville-Close', 'Rue des Remparts', 'Rue Basse', 'Rue des Halles', 'Rue du Faubourg', 'Quai de la Brume', 'Boulevard de la Brume'):
        rd = [r_ for r_ in LY.ROADS if r_[0] == nm][0]
        _, kind, _, P, sp, _ = LY.sample_road(rd)
        deck = set(i for a, b, k, _ in sp if k == 'bridge' for i in range(a - 2, b + 3))
        out['lanes'].append({'name': nm, 'pts': [L(P[i]) for i in range(0, len(P), 1) if i not in deck][::1], 'half': half_of(nm, kind),
                             'walk': KB_WALK.get(nm, 0), 'old': nm in ('Côte de la Ville-Close', 'Rue des Remparts', 'Rue Basse')})
    # the square: two rows of pollarded planes along its free edges, a café's terrace by the weigh house, bollards
    # round its edge where the lane passes
    out['trees'] = [L((x, y)) for y in range(2244, 2334, 11) for x in (1474, 1582)] + [L((x, 2212)) for x in range(1478, 1586, 12)]
    out['cafe'] = [{'p': L((1560 + 4.2 * (k % 4), 2252 + 3.4 * (k // 4))), 'x': [1, 0]} for k in range(8)]
    sq = LY.KB_PADS[0]['ring']
    out['bollards'] = []
    for a, b in zip(sq, sq[1:] + sq[:1]):
        n = int(_dist(a, b) / 4)
        for k in range(1, n):
            out['bollards'].append(L((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)))
    # café terraces on the boulevard's north sidewalk (the shop side) and on Rue des Halles' mouth
    out['terraces'] = []
    for x0, x1 in ((1700, 1790), (2040, 2130), (1420, 1470)):
        for x, y, _ in offset_line(B, -7.6, iw, ie, 1):
            if x0 <= x <= x1 and int(x) % 6 == 0: out['terraces'].append({'p': L((x, y)), 'x': [1, 0]})
    # laundry over the old town's back lanes (strings across Rue Basse's upper part and the Côte)
    out['laundry'] = []
    for nm, fr in (('Rue Basse', (.12, .2, .5)), ('Côte de la Ville-Close', (.42, .58))):
        P = road(nm)[3]
        for f in fr:
            i = max(1, min(len(P) - 2, int(f * (len(P) - 1))))
            dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; d = math.hypot(dx, dy) or 1
            out['laundry'].append({'p': L(P[i]), 'dir': [round(dx / d, 4), round(dy / d, 4)]})
    return [out]
