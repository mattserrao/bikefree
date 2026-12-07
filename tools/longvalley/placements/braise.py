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

    # ---- the climb's line (for race day): the Montée du Cratère, its metres to the line (the crest loop after it)
    crest_len = sum(road(n)[5][-1] for n in ('Bord du Cratère (est)', 'Bord du Cratère (nord)', 'Bord du Cratère (ouest)'))
    out.append({'label': 'Île de Braise', 'model': 'lv_braise', 'center': ll(*ISL.C),
                'cone': ll(*ISL.CONE), 'rimM': ISL.RIM_R, 'footM': ISL.CONE_R, 'floorZ': ISL.FLOOR_Z, 'rimZ': ISL.RIM_Z,
                'island': [ll(x, y) for x, y in ISL.coast(48)], 'vents': vents,
                'finish': ll(*ISL.JUNCTIONS['crest'][:2]), 'crestM': round(crest_len, 1)})
    return out
