"""Long Valley — the HIGH COUNTRY's hero placements (tools/longvalley/heroes.py merges them into
routes/cities/longvalley-heroes.json; js/world/toolbox/landmarks/longvalley/high.js builds them):

  lv_pillars     the Zhangjiajie-style sandstone pillars standing in the basin under the Sky Bridges (12 heroes, ~30 more)
  lv_skybridges  the three suspension bridges' towers, cables, hangers and railings round the graph's ridden decks
  lv_cloudsea    the cloud sea in the basin (layered sheets 720–815 m, faded where they meet the rock)
  lv_wall        the Wall's dressing: hairpin walls and signs (21 → 1), the waterfall, the KOM banner, the crowd
  lv_viaduct     Viaduc de la Bonne's stone piers and arches down to the gorge
  lv_vineyards   dry-stone terraces and vine rows on Valley B's slopes
  lv_fort        the hill fort's ruin on a knoll over the descent

Everything here is in the layout's metres (x east, y north) turned into [lat, lon]; heights are taken at run time.
No randomness: a seeded hash.
"""
import math


def _hash(k):
    s = math.sin(k * 12.9898 + 78.233) * 43758.5453
    return s - math.floor(s)


def _inside(poly, x, y):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def _edge_dist(poly, x, y):
    best = 1e9
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1; L2 = dx * dx + dy * dy or 1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L2))
        best = min(best, math.hypot(x - x1 - dx * t, y - y1 - dy * t))
    return best


def placements(road, ll, offset_line, LY):
    out = []
    # every road sample near the basin (pillars keep their distance from all of them)
    near = []
    for nm in ('Route des Ponts du Ciel', 'Le Mur', 'Route des Vignes'):
        P = road(nm)[3]
        near += [(x, y) for x, y, _ in P[::2] if 11500 < x < 14200 and -2800 < y < 2200]

    def road_d(x, y): return min(math.hypot(x - a, y - b) for a, b in near)

    # ---- the pillars: 12 heroes framing the road (each 150–300 m off it, both sides, by each bridge), then variants
    heroes = [  # x, y, base radius, top (m above sea)
        (12130, 1260, 40, 1015), (12730, 1270, 30, 965), (12440, 790, 34, 1045), (12890, 700, 42, 1000),
        (12330, 250, 46, 1055), (12860, 170, 30, 990), (12390, -340, 36, 1025), (12910, -430, 33, 985),
        (12500, -950, 40, 1048), (13060, -1150, 42, 1030), (12640, -1660, 35, 1005), (13130, -1860, 38, 1040),
    ]
    pil = []
    for k, (x, y, r, top) in enumerate(heroes):
        pil.append({'p': ll(x, y), 'r': r, 'top': top, 'hero': 1, 'seed': 100 + k, 'roadM': round(road_d(x, y))})
    placed = [(x, y, r) for x, y, r, _ in heroes]
    k = 0; tries = 0
    while len(pil) < 44 and tries < 4000:
        tries += 1; k += 1
        x = 11850 + _hash(k * 1.7) * 2000; y = -2300 + _hash(k * 3.1 + 9) * 3850
        if not _inside(LY.BASIN, x, y) or _edge_dist(LY.BASIN, x, y) < 70: continue
        r = 14 + _hash(k * 5.3) * 18
        d = road_d(x, y)
        if d < 125 + r: continue
        if any(math.hypot(x - a, y - b) < (r + c) * 1.6 + 30 for a, b, c in placed): continue
        far = min(1, (d - 120) / 600)
        top = 880 + _hash(k * 7.9) * 90 + far * 60
        twin = 1 if _hash(k * 11.3) < .3 else 0
        pil.append({'p': ll(x, y), 'r': round(r, 1), 'top': round(top), 'hero': 0, 'seed': 300 + k, 'twin': twin, 'roadM': round(d)})
        placed.append((x, y, r * (1.8 if twin else 1)))
    out.append({'label': 'Ponts du Ciel pillars', 'model': 'lv_pillars', 'center': ll(12700, 0), 'pillars': pil})

    # ---- the Sky Bridges: the graph's bridge runs, found by their middles (the high country is one joined edge)
    out.append({'label': 'Ponts du Ciel', 'model': 'lv_skybridges', 'center': ll(12700, -400),
                'bridges': [{'name': 'Pont du Ciel', 'c': ll(12645, 770)}, {'name': 'Pont des Brumes', 'c': ll(12608, -150)},
                            {'name': 'Pont des Aigles', 'c': ll(12890, -1610)}]})

    # ---- the cloud sea: the basin's outline and the sheets' levels
    out.append({'label': 'Mer de Nuages', 'model': 'lv_cloudsea', 'center': ll(12800, -300),
                'ring': [ll(x, y) for x, y in LY.BASIN], 'levels': [722, 760, 798], 'cellM': 22})

    # ---- the Wall: its hairpins (apex, numbered from the bottom 21 → 1 at the top), the waterfall, the KOM
    x_w, x_e = 11990, 12215
    y0, y1 = 3300 - 40, 1890 + 40
    dy = (y0 - y1) / 21; rr = dy / 2
    pins = []
    for kk in range(21):
        y = y0 - kk * dy
        west = kk % 2 == 0
        b = x_w if west else x_e
        pins.append({'n': 21 - kk, 'c': ll(b, y - rr), 'apex': ll(b + (-rr if west else rr), y - rr), 'r': rr, 'side': -1 if west else 1})
    # the waterfall: off the plateau's lip west of the hairpins (a free fall over a rock step, then cascades to the lake)
    fall = [(11885, 2010), (11888, 2060), (11880, 2160), (11872, 2300), (11880, 2450), (11870, 2600), (11866, 2760), (11872, 2900), (11880, 3040), (11888, 3170)]
    out.append({'label': 'Le Mur', 'model': 'lv_wall', 'center': ll(12100, 2600), 'pins': pins,
                'fall': [ll(x, y) for x, y in fall], 'lip': ll(11885, 2040),
                'kom': ll(12226, 1915), 'top': ll(*LY.J['wall_top'][:2])})

    # ---- Viaduc de la Bonne: the graph's deck, found by its middle
    out.append({'label': 'Viaduc de la Bonne', 'model': 'lv_viaduct', 'center': ll(9975, -2720), 'bridge': {'name': 'Viaduc de la Bonne', 'c': ll(9972, -2722)}})

    # ---- the vineyards: terrace plots beside the descent (where the land is crops), between the viaduct and the hamlet
    P = road('Route des Vignes')[3]
    plots = []
    k = 0
    for i in range(0, len(P) - 1, 18):
        x, y, z = P[i]
        if not (5900 < x < 9650): continue
        if 5250 < x < 5800: continue
        dx, dy_ = P[min(i + 1, len(P) - 1)][0] - P[i - 1][0], P[min(i + 1, len(P) - 1)][1] - P[i - 1][1]
        L = math.hypot(dx, dy_) or 1
        for side in (-1, 1):
            k += 1
            if _hash(k * 2.31) < .3: continue
            off = side * (45 + _hash(k * 4.7) * 90)
            cx, cy = x + dy_ / L * off, y - dx / L * off
            if road_d_all(cx, cy, road) < 26: continue
            plots.append({'c': ll(cx, cy), 'w': round(50 + _hash(k * 1.3) * 40), 'd': round(30 + _hash(k * 6.1) * 25), 'seed': k})
    out.append({'label': 'Vignes de la Vive', 'model': 'lv_vineyards', 'center': ll(7600, -2900), 'plots': plots})

    # ---- the hill fort: on a knoll south of the descent, over la Vive (seen from the road above the hamlet)
    out.append({'label': 'Château de la Vive', 'model': 'lv_fort', 'center': ll(7600, -3100)})
    return out


_ALL = None


def road_d_all(x, y, road):
    """Distance from (x, y) to the nearest sample of any road (the vineyards keep off every way)."""
    global _ALL
    if _ALL is None:
        import layout as LY_
        _ALL = []
        for r in LY_.ROADS:
            _ALL += [(a, b) for a, b, _ in road(r[0])[3][::2]]
    return min(math.hypot(x - a, y - b) for a, b in _ALL)
