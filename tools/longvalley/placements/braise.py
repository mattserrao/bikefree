"""Long Valley — Île de Braise's placements (7 Dec 2026; Project doc claude/long-valley-biomes-plan.md). Built by
js/world/toolbox/landmarks/longvalley/island.js (lv_braise) and, as they are, high.js (lv_viaduct: the stone arches)
and valley.js (lv_tunnel: the portals and lining, here the lava tube's).

  lv_braise   the island's dressing: basalt boulders by the roads and on the lava, steam from vents on the shelf and the
              crater, the crater's plume and its glow at night, and race day on the Montée du Cratère (the flamme rouge,
              flags up the spiral, barriers and the crowd on the crest, the line)

The island's shape is tools/longvalley/island.py's; heights are read at run time. No randomness: a seeded hash.
"""
import math
import island as ISL


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def CURRAIS_IN(x, y):
    t0, t1 = ISL.CURRAIS['t']; r0, r1 = ISL.CURRAIS['rho']
    u, v = ISL.local(x, y); t = math.atan2(v / ISL.B, u / ISL.A) % (2 * math.pi); r = ISL.rho(x, y)
    return t0 <= t <= t1 and r0 <= r <= r1


def placements(road, ll, offset_line, LY):
    out = []
    # ---- Viaduc de Braise: high.js's stone viaduct (piers down to the sea floor, round arches, parapets)
    name, kind, surf, P, spans, s = road('Viaduc de Braise')
    a, b = [(a, b) for a, b, k, n in spans if k == 'bridge'][0]
    m = P[(a + b) // 2]
    out.append({'label': 'Viaduc de Braise', 'model': 'lv_viaduct', 'center': ll(m[0], m[1]), 'bridge': {'name': 'Viaduc de Braise', 'c': ll(m[0], m[1])}})

    # ---- the lava tube: valley.js's tunnel portals and lining
    name, kind, surf, P, spans, s = road('Route de Braise (sud)')
    t0, t1 = [(a, b) for a, b, k, n in spans if k == 'tunnel'][0]
    out.append({'label': 'Tunnel de Lave', 'model': 'lv_tunnel', 'center': ll((P[t0][0] + P[t1][0]) / 2, (P[t0][1] + P[t1][1]) / 2),
                'path': [ll(x, y) for x, y, _ in P[t0:t1 + 1]], 'year': 1922})

    # ---- the steam vents: fumaroles in the lava fields on the shelf (west and south-west), a few in the crater's walls
    vents = []
    k = 0
    while len(vents) < 14 and k < 400:
        k += 1
        t = _h(k * 3.1) * 2 * math.pi; rr = 0.55 + 0.33 * _h(k * 5.7)
        x, y = ISL.ell_pt(ISL.A * rr, ISL.B * rr, t)
        if math.cos(t - 2.6) < 0.2: continue   # (the west and south-west: the young lava's side)
        if float(ISL.cone_z(x, y)) > 60: continue
        vents.append(ll(x, y) + [round(0.6 + 0.8 * _h(k * 9.3), 2)])
    for j in range(5):
        t = j * 2 * math.pi / 5 + 0.4
        x, y = ISL.CONE[0] + ISL.RIM_R * 0.55 * math.cos(t), ISL.CONE[1] + ISL.RIM_R * 0.55 * math.sin(t)
        vents.append(ll(x, y) + [1.4])

    # ---- (7 Dec, pass 2) planting and the island's places
    import layout as _L
    road_pts = [(p[0], p[1]) for r in ISL.ROADS for p in _L.sample_road(r)[3][::3]]
    def clear_of_roads(x, y, d):
        return all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in road_pts)
    def clear_of_flow(x, y, d):
        return all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in ISL.FLOW)
    sc, sa_ = ISL.SPRING['c'], ISL.SPRING['a']
    plants = []   # [lat, lon, kind, height]
    k = 0
    while len(plants) < 260 and k < 6000:
        k += 1
        t = _h(k * 1.7) * 2 * math.pi; rr = 0.42 + 0.55 * _h(k * 2.3)
        x, y = ISL.ell_pt(ISL.A * rr, ISL.B * rr, t)
        if float(ISL.cone_z(x, y)) > 2 or not clear_of_roads(x, y, 9) or not clear_of_flow(x, y, 25): continue
        north = math.sin(t - 0.3) > -0.15 or rr > 0.86   # (the sheltered north shelf and the shore)
        if not north: continue
        if CURRAIS_IN(x, y): continue
        dl = math.dist((x, y), ISL.JUNCTIONS['landing'][:2]); ds = math.dist((x, y), sc)
        u = _h(k * 5.3)
        kind = 'treefern' if (ds < 90 and u < .7) else 'banana' if (dl < 260 and u < .45) else 'palm' if u < .7 else 'banana' if u < .82 else 'agave'
        hgt = {'palm': 7 + 6 * _h(k * 7.1), 'banana': 3 + 2 * _h(k * 7.1), 'treefern': 3.5 + 2.5 * _h(k * 7.1), 'agave': 1.2 + .8 * _h(k)}[kind]
        plants.append(ll(x, y) + [kind, round(hgt, 1)])
    # the vineyards' walled plots (currais): a grid of cells in their patch, each a low lava-stone wall round its vines
    currais = []
    t0, t1 = ISL.CURRAIS['t']; r0, r1 = ISL.CURRAIS['rho']; cell = ISL.CURRAIS['cell']
    cx, cy = ISL.ell_pt(ISL.A * (r0 + r1) / 2, ISL.B * (r0 + r1) / 2, (t0 + t1) / 2)
    ang = math.atan2(cy - ISL.C[1], cx - ISL.C[0])
    for i in range(-14, 15):
        for j in range(-14, 15):
            x = cx + (i * math.cos(ang) - j * math.sin(ang)) * cell; y = cy + (i * math.sin(ang) + j * math.cos(ang)) * cell
            if not CURRAIS_IN(x, y) or not clear_of_roads(x, y, 14) or math.dist((x, y), sc) < sa_ + 18: continue
            if _h(i * 31.7 + j * 7.3) < 0.32: continue   # (gaps: a fallow plot, a track, a ruin)
            # (irregular: each plot a little off the grid, its own size and turn — walled by hand, field by field)
            jx = (_h(i * 3.1 + j) - .5) * cell * .35; jy = (_h(i + j * 5.3) - .5) * cell * .35
            currais.append(ll(x + jx, y + jy) + [round(cell * (0.7 + .35 * _h(i * 7 + j)), 1), round((_h(i * 13 + j * 3) - .5) * .5, 3)])
    # the quay at the landing: from the shore nearest the landing out into the bay
    L0 = ISL.JUNCTIONS['landing']
    tq = min((2 * math.pi * k / 720 for k in range(720)), key=lambda t: math.dist(ISL.ell_pt(ISL.A, ISL.B, t), L0[:2]))
    qx, qy = ISL.ell_pt(ISL.A, ISL.B, tq); qx2, qy2 = ISL.ell_pt(ISL.A * 1.06, ISL.B * 1.06, tq)
    # the sea arches and stacks off the south-west, where the cone meets the sea
    arches = []
    for k, (t, rr, span, hgt) in enumerate([(3.95, 1.07, 22, 24), (4.25, 1.1, 16, 18)]):
        x, y = ISL.ell_pt(ISL.A * rr, ISL.B * rr, t); x2, y2 = ISL.ell_pt(ISL.A * rr, ISL.B * rr, t + .05)
        arches.append({'at': ll(x, y), 'dir': round(math.atan2(y2 - y, x2 - x), 3), 'span': span, 'h': hgt})
    stacks = []
    for k in range(7):
        t = 3.7 + 0.12 * k + 0.05 * _h(k); rr = 1.05 + 0.1 * _h(k * 3)
        x, y = ISL.ell_pt(ISL.A * rr, ISL.B * rr, t); stacks.append(ll(x, y) + [round(6 + 9 * _h(k * 5), 1), round(14 + 18 * _h(k * 7), 1)])

    # ---- the climb's line (for race day): the Montée du Cratère, its metres to the line (the crest loop after it)
    crest_len = sum(road(n)[5][-1] for n in ('Bord du Cratère (est)', 'Bord du Cratère (nord)', 'Bord du Cratère (ouest)'))
    out.append({'label': 'Île de Braise', 'model': 'lv_braise', 'center': ll(*ISL.C),
                'cone': ll(*ISL.CONE), 'rimM': ISL.RIM_R, 'footM': ISL.CONE_R, 'floorZ': ISL.FLOOR_Z, 'rimZ': ISL.RIM_Z,
                'island': [ll(x, y) for x, y in ISL.coast(48)], 'vents': vents,
                'finish': ll(*ISL.JUNCTIONS['crest'][:2]), 'crestM': round(crest_len, 1),
                'lighthouse': ll(*ISL.ell_pt(ISL.A * .93, ISL.B * .93, math.pi)) + [round(math.pi + ISL.ROT + 1.2, 3)],
                'birds': [ll(*ISL.ell_pt(ISL.A * .97, ISL.B * .97, math.pi)) + [14, 90, 26], ll(*ISL.ell_pt(ISL.A * 1.08, ISL.B * 1.08, 4.0)) + [16, 120, 18],
                          ll(qx2, qy2) + [12, 80, 14]],
                'flow': [ll(x, y) for x, y in ISL.FLOW], 'eruptS': 210, 'burstS': 20,
                'plants': plants, 'currais': currais, 'currAng': round(ang, 3), 'quay': [ll(qx, qy), ll(qx2, qy2)],
                'arches': arches, 'stacks': stacks, 'spring': ll(*sc) + [ISL.SPRING['a'], ISL.SPRING['b']]})
    return out
