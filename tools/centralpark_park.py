#!/usr/bin/env python3
"""[central park, 19 Dec 2026] The park inside its wall → routes/parks/centralpark-grounds.json: every tree the map knows there, the mapped woods filled with trees, the
tree rows (the Mall's elms), a loose scatter on the open ground; and the paths. Lawns, ball fields, water, rock, the sights and the opened views stay free.
  python3 tools/centralpark_park.py       (after tools/fetch_osm_corridor.py centralpark and tools/newyork_scenes.py)"""
import json, math, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
import sys; sys.path.insert(0, P('tools'))
from japan_scenes import line
from centralpark import W as LAP, woods as CP      # [central park treatment, 24 Dec 2026] which trees grow in which part of the park
KX, KY = 111320 * math.cos(math.radians(40.782)), 111320
xy = lambda q: ((q[1] + 73.966) * KX, (q[0] - 40.782) * KY); ll = lambda x, y: (round(40.782 + y / KY, 6), round(-73.966 + x / KX, 6))
SPECIES = [('elm0', 12), ('elm1', 11), ('redoak0', 9), ('redoak1', 8), ('pinoak0', 8), ('pinoak1', 6), ('sugar0', 10), ('sugar1', 9), ('scarlet0', 6), ('scarlet1', 6), ('plane0', 5), ('plane1', 4), ('tupelo0', 4), ('ginkgo0', 3), ('late0', 6), ('late1', 5)]


class Area:
    def __init__(self, ring): self.p = [xy(q) for q in ring]; self.x0, self.x1, self.y0, self.y1 = min(a for a, _ in self.p), max(a for a, _ in self.p), min(b for _, b in self.p), max(b for _, b in self.p)
    def has(self, x, y):
        if not (self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1): return False
        c, j = False, len(self.p) - 1
        for i in range(len(self.p)):
            (a, b), (d, e) = self.p[i], self.p[j]
            if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a: c = not c
            j = i
        return c


def main():
    F = json.load(open(P('tools/.cache/osm-centralpark/features.json'))); D = json.load(open(P('tools/sources/centralpark-landmarks.json'))); S = json.load(open(P('routes/scenes/centralpark.json'))); W = json.load(open(P('tools/sources/centralpark-paths.json')))['ways']
    park = Area(D['outline']); R = random.Random(101); kind = lambda t: t.get('natural') or t.get('leisure') or t.get('landuse') or t.get('water')
    A = [(kind(a['tags']), Area(a['ring'])) for a in F['areas']]; A = [(k, a) for k, a in A if park.has(a.p[0][0], a.p[0][1]) or k == 'water']
    woods = [a for k, a in A if k in ('wood', 'scrub')]; shut = [a for k, a in A if k in ('water', 'bare_rock', 'pitch', 'playground', 'sand', 'flowerbed', 'garden', 'construction')] + [Area(b['ring']) for b in F['buildings'] if park.has(*xy(b['ring'][0]))]; lawn = [a for k, a in A if k in ('grass', 'grassland', 'village_green')]
    G = 24; seg = {}
    def lay(pts, half):
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a, b) / 4))
            for i in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; seg.setdefault((int(x // G), int(y // G)), []).append((x, y, half))
    road = [xy(q) for q in line('centralpark')]; lay(road, 10.8)
    for k, w in W: lay([xy(q) for q in w], {'path': 2.6, 'bridle': 3, 'plaza': 5, 'drive': 6}[k])
    for q in S['viewLanes']:
        if 'lat' in q: x, y = xy((q['lat'], q['lon'])); seg.setdefault((int(x // G), int(y // G)), []).append((x, y, min(22, q['widthM'] / 2 + 3)))
    for q in S['place']:
        if q.get('lat'): x, y = xy((q['lat'], q['lon'])); r = min(60, q.get('clearM', 8) + 5); [seg.setdefault((i, j), []).append((x, y, r)) for i in range(int((x - r) // G), int((x + r) // G) + 1) for j in range(int((y - r) // G), int((y + r) // G) + 1)]
    trees, spots, R3 = [], {}, random.Random(303)
    def part(x, y):      # a chapter's own kinds within 190 m of its road
        r, m, _, _ = LAP.near(*ll(x, y)); return CP.chapter(float(m[0])) if r[0] < 190 else (None, 1)
    def free(x, y, gap):
        i, j = int(x // G), int(y // G)
        for a in (i - 1, i, i + 1):
            for b in (j - 1, j, j + 1):
                if any((x - u) ** 2 + (y - v) ** 2 < h * h for u, v, h in seg.get((a, b), ())): return False
                if any((x - u) ** 2 + (y - v) ** 2 < gap * gap for u, v in spots.get((a, b), ())): return False
        return True
    def clump(x, y):                     # kinds stand together: a slow wave over the park shifts the mix
        w = [k * (1 + 1.4 * math.sin(x / 61 + i * 1.7) * math.sin(y / 53 + i * 2.3)) for i, (_, k) in enumerate(SPECIES)]; return R.choices([s for s, _ in SPECIES], [max(.1, v) for v in w])[0]
    def add(x, y, gap, sp=None, s=None):
        if not park.has(x, y) or not free(x, y, gap) or any(a.has(x, y) for a in shut): return
        k, stay = part(x, y)
        if stay < 1 and not any(w.has(x, y) for w in woods) and R3.random() > stay: return
        if k: names, w = zip(*CP.KINDS[k]); sp = R3.choices(names, w)[0]
        spots.setdefault((int(x // G), int(y // G)), []).append((x, y)); trees.append([*ll(x, y), sp or clump(x, y), round(s or R.uniform(.72, 1.08), 2)])
    for l in F['lines']:
        if l['tags'].get('natural') == 'tree_row':
            p = [xy(q) for q in l['pts']]
            for a, b in zip(p, p[1:]):
                n = max(1, round(math.dist(a, b) / 10)); [add(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, 6, R.choice(['elm0', 'elm1']), R.uniform(.9, 1.05)) for i in range(n)]
    rows = len(trees)
    for q in F['points']:
        if q['tags'].get('natural') == 'tree': add(*xy((q['lat'], q['lon'])), 4.5)
    mapped = len(trees) - rows; near = lambda x, y: min((x - u) ** 2 + (y - v) ** 2 for u, v in road[::4]) ** .5
    y = park.y0
    while y < park.y1:
        x = park.x0
        while x < park.x1:
            a, b = x + R.uniform(-4, 4), y + R.uniform(-4, 4); d = near(a, b) if park.has(a, b) else 1e9
            if d < 1e8:
                wood = any(w.has(a, b) for w in woods)
                if wood and (d < 170 or R.random() < .45): add(a, b, 6.8)
                elif not wood and not any(w.has(a, b) for w in lawn) and R.random() < (.2 if d < 150 else .1): add(a, b, 9)
            x += 9
        y += 9
    # ---- [second pass, 19 Dec 2026] the ground's own things: the mapped outcrops, planting, the wall round it all
    from shapely.geometry import Polygon, Point, LineString
    RL = LineString(road); dist = lambda x, y: RL.distance(Point(x, y)); rocks, shrubs = [], []; R2 = random.Random(202)
    roomy = lambda x, y, g: not any((x - u) ** 2 + (y - v) ** 2 < (h + g) ** 2 for a in range(int(x // G) - 1, int(x // G) + 2) for b in range(int(y // G) - 1, int(y // G) + 2) for u, v, h in path.get((a, b), ()))
    path = {}
    for k, w in [('road', None)] + W:
        pts = road if w is None else [xy(q) for q in w]; half = 8.6 if w is None else {'path': 2, 'bridle': 2.4, 'plaza': 4, 'drive': 4.6}[k]
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a, b) / 3)); [path.setdefault((int((a[0] + (b[0] - a[0]) * i / n) // G), int((a[1] + (b[1] - a[1]) * i / n) // G)), []).append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, half)) for i in range(n + 1)]
    sights = [(*xy((q['lat'], q['lon'])), min(30, q.get('clearM', 8))) for q in S['place'] if q.get('lat')]; wet = [a for k, a in A if k == 'water']; dry = lambda x, y: not any(a.has(x, y) for a in wet) and not any((x - u) ** 2 + (y - v) ** 2 < r * r for u, v, r in sights)
    ROCK = [('rock1', 3.3), ('rock3', 2.1), ('rock4', 5.1), ('rock5', 2.8), ('rock2', 1.3)]
    for a in F['areas']:      # Manhattan schist: long backs, all lying one way (north-north-east), the biggest in the middle
        if a['tags'].get('natural') != 'bare_rock': continue
        q = Polygon([xy(p) for p in a['ring']]).buffer(0); c = q.representative_point()
        if q.is_empty or not park.has(c.x, c.y) or RL.distance(q) > 150: continue
        n = max(1, min(16, round(q.area / 55))); got = []
        for t in range(n * 14):
            if len(got) >= n: break
            x0, y0, x1, y1 = q.bounds; x, y = (c.x, c.y) if not t else (R2.uniform(x0, x1), R2.uniform(y0, y1)); deep = q.exterior.distance(Point(x, y)) if q.geom_type == 'Polygon' else 2
            if not q.contains(Point(x, y)): continue
            name, r = ROCK[2 if deep > 5 and R2.random() < .6 else R2.choice([0, 0, 1, 3, 3, 2])]; k = round(min(2.7, max(.9, (deep + 1.5) / r * R2.uniform(1.0, 1.5))), 2)
            if any((x - u) ** 2 + (y - v) ** 2 < ((r * k + s) * .62) ** 2 for u, v, s in got) or dist(x, y) < 8.6 + r * k * .75 or not roomy(x, y, r * k * .3) or not dry(x, y): continue
            got.append((x, y, r * k)); rocks.append([name, *ll(x, y), round(68 + R2.uniform(-9, 9) + (180 if R2.random() < .5 else 0)), k])
    ice = 0
    for _ in range(6000):      # boulders the ice left
        x, y = R2.uniform(park.x0, park.x1), R2.uniform(park.y0, park.y1)
        if ice < 130 and park.has(x, y) and 11 < dist(x, y) < 70 and roomy(x, y, 1) and dry(x, y): rocks.append([R2.choice(['rock2', 'rock3', 'rock5']), *ll(x, y), R2.randrange(360), round(R2.uniform(.5, 1.25), 2)]); ice += 1
    lanes = [(*xy((q['lat'], q['lon'])), q['widthM'] / 2) for q in S['viewLanes'] if 'lat' in q]; seen = lambda x, y: any((x - u) ** 2 + (y - v) ** 2 < r * r for u, v, r in lanes)
    rocks = [q for q in rocks if not (q[4] > 1.2 and seen(*xy((q[1], q[2])))) ]      # (none so big that it stands in an opened view)
    big = [xy((q['lat'], q['lon'])) for q in S['place'] if q['asset'] in ('cq_wornrockoa', 'cq_wornrockob', 'cq_wornrockoc', 'cq_wornrockod', 'cq_wornrockcat')]; rocks = [q for q in rocks if q[4] < .8 or not any(math.dist(xy((q[1], q[2])), c) < 24 for c in big)]      # (where an outcrop of the park's own stands: tools/centralpark/north.py)
    rk = [(*xy((q[1], q[2])), 2.2 * q[4]) for q in rocks]; put = {}
    def bush(kind, x, y, k, gap=.8, low=False):
        if not park.has(x, y) or dist(x, y) < 8.7 or not roomy(x, y, .5) or not dry(x, y) or (not low and seen(x, y)) or any((x - u) ** 2 + (y - v) ** 2 < r * r * .5 for u, v, r in rk): return
        if any((x - u) ** 2 + (y - v) ** 2 < gap * gap for i in range(int(x // 6) - 1, int(x // 6) + 2) for j in range(int(y // 6) - 1, int(y // 6) + 2) for u, v in put.get((i, j), ())): return
        put.setdefault((int(x // 6), int(y // 6)), []).append((x, y)); shrubs.append([kind, *ll(x, y), round(k * R2.uniform(.8, 1.2), 2)])
    beds = [(a['tags'], Polygon([xy(p) for p in a['ring']]).buffer(0)) for a in F['areas'] if (a['tags'].get('natural') == 'shrubbery' or a['tags'].get('leisure') == 'garden' or a['tags'].get('landuse') in ('flowerbed', 'greenery'))]
    for t, q in beds:      # the beds on the map
        if q.is_empty or not park.has(*q.representative_point().coords[0]) or RL.distance(q) > 110: continue
        fl = t.get('landuse') == 'flowerbed'; mix = ['mums', 'mums', 'asters', 'fountaingrass'] if fl else R2.choice([['hydrangea', 'azalea', 'fernclump'], ['viburnum', 'azalea', 'barberry'], ['yew', 'hydrangea', 'mums'], ['sumac', 'barberry', 'fountaingrass']]); x0, y0, x1, y1 = q.bounds; n = min(90, int(q.area / (1.5 if fl else 4.5)))
        for _ in range(n * 2):
            x, y = R2.uniform(x0, x1), R2.uniform(y0, y1)
            if q.contains(Point(x, y)): bush(R2.choice(mix), x, y, .95, .75 if fl else 1.5, fl)
    GROUPS = [(['viburnum', 'viburnum', 'fernclump', 'witchhazel'], 5), (['azalea', 'azalea', 'fernclump', 'hydrangea'], 4), (['sumac', 'sumac', 'barberry', 'asters'], 4), (['yew', 'azalea', 'yew'], 2), (['hydrangea', 'hydrangea', 'asters'], 3), (['witchhazel', 'barberry', 'fernclump'], 3), (['fountaingrass', 'asters', 'mums'], 2)]
    s = 345
    while s < RL.length - 440:      # groups along the drive, at the foot of the trees behind the fence: now a drift, now none, so the lawns stay open between
        for side in (1, -1):
            if R2.random() < .62 * (.45 + .9 * (math.sin(s / 137 + side) * .5 + .5)):
                p, q = RL.interpolate(s), RL.interpolate(s + 2); dx, dy = (q.x - p.x) / 2, (q.y - p.y) / 2; lat = R2.uniform(12.5, 30) if R2.random() < .7 else R2.uniform(30, 55); cx, cy = p.x + dy * side * lat, p.y - dx * side * lat; mix = R2.choices([g for g, _ in GROUPS], [w for _, w in GROUPS])[0]
                for _ in range(R2.randrange(5, 16)): a, r = R2.uniform(0, 6.283), 5.5 * R2.random() ** .6; bush(R2.choice(mix), cx + math.cos(a) * r * 1.5 * dx - math.sin(a) * r * .7 * dy, cy + math.cos(a) * r * 1.5 * dy + math.sin(a) * r * .7 * dx, 1, 1.25)
        s += 15
    for x, y, r in rk:      # ferns and azalea at the rocks' feet
        for _ in range(3):
            a = R2.uniform(0, 6.283); bush(R2.choice(['fernclump', 'fernclump', 'azalea', 'barberry']), x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25, .9, 1.1)
    for a in F['areas']:      # the understorey of the mapped woods, and reeds along the waters
        k = kind(a['tags'])
        if k == 'wood':
            q = Polygon([xy(p) for p in a['ring']]).buffer(0)
            if q.is_empty or RL.distance(q) > 60 or not park.has(*q.representative_point().coords[0]): continue
            x0, y0, x1, y1 = q.bounds
            for _ in range(min(700, int(q.area / 45))):
                x, y = R2.uniform(x0, x1), R2.uniform(y0, y1)
                if q.contains(Point(x, y)) and dist(x, y) < 62: bush(R2.choice(['viburnum', 'fernclump', 'witchhazel', 'barberry', 'fernclump']), x, y, .95, 3)
    for p in D['pools']:
        q = LineString([xy(v) for v in p['ring']])
        if RL.distance(q) > 260 or 'Reservoir' in p['name'] or 'Conservatory' in p['name']: continue
        t = 0
        while t < q.length:
            if math.sin(t / 19 + len(p['name'])) > .25:
                a, b = q.interpolate(t), q.interpolate(min(q.length, t + 1)); L = math.hypot(b.x - a.x, b.y - a.y) or 1
                for o in (R2.choice((-.7, .9)),):
                    x, y = a.x + (b.y - a.y) / L * o + R2.uniform(-.5, .5), a.y - (b.x - a.x) / L * o + R2.uniform(-.5, .5)
                    if not any((x - u) ** 2 + (y - v) ** 2 < r * r * .3 for u, v, r in sights) and (not seen(x, y) or R2.random() < .22): shrubs.append(['reeds', *ll(x, y), round(R2.uniform(.75, 1.1), 2)])
            t += 1.9
    boats = []; lake = Polygon([xy(v) for v in next(p for p in D['pools'] if p['name'] == 'The Lake')['ring']]).buffer(-9)      # rowboats out on the Lake
    for _ in range(900):
        x0, y0, x1, y1 = lake.bounds; x, y = R2.uniform(x0, x1), R2.uniform(y0, y1)
        if len(boats) < 22 and lake.contains(Point(x, y)) and dist(x, y) < 330 and all((x - u) ** 2 + (y - v) ** 2 > 400 for u, v in [xy(b[:2]) for b in boats]): boats.append([*ll(x, y), R2.randrange(360), 16.3])
    ring = Polygon([xy(q) for q in D['outline']]).buffer(0).simplify(7); edge = {'ring': [ll(x, y) for x, y in list(ring.exterior.coords)[:-1]], 'gates': [g['at'] for g in D['gates']]}
    from centralpark.sights import BARE
    bare = [(*xy((la, lo)), r) for la, lo, r in BARE]; kept = []; wet2 = [Area(p['ring']) for p in D['pools']]
    dense = lambda w: [w[0]] + [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for a, b in zip(w, w[1:]) for n in [max(1, round(math.dist(xy(a), xy(b)) / 5))] for i in range(1, n + 1)]
    crosses = lambda w: any(a.has(*xy(q)) for q in dense(w) for a in wet2)      # (nor does it run on over the water)
    for k, w in ((k, [(round(a, 6), round(b, 6)) for a, b in dense(w)] if crosses(w) else w) for k, w in W):      # (a path stops where the ground was cut away for a view)
        run = []
        for q in [*w, None]:
            if q is not None and not any(math.dist(xy(q), (x, y)) < r for x, y, r in bare) and not any(a.has(*xy(q)) for a in wet2): run.append(q); continue
            if len(run) > 1: kept.append([k, run])
            run = []
    W = kept
    json.dump({'format': 'bikefree-park-1', 'attribution': 'Map data © OpenStreetMap contributors (ODbL)', 'trees': trees, 'paths': [[k, w] for k, w in W], 'rocks': rocks, 'shrubs': shrubs, 'boats': boats, 'edge': edge}, open(P('routes/parks/centralpark-grounds.json'), 'w'), separators=(',', ':'))
    from collections import Counter
    print(f"{len(trees)} trees ({rows} in rows, {mapped} mapped), {len(W)} paths, {len(rocks)} rocks, {len(shrubs)} plants {dict(Counter(q[0] for q in shrubs))}, wall of {len(edge['ring'])} corners, {os.path.getsize(P('routes/parks/centralpark-grounds.json')) // 1024} KB")


if __name__ == '__main__': main()
