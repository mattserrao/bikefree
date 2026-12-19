#!/usr/bin/env python3
"""[central park, 19 Dec 2026] The park inside its wall → routes/parks/centralpark-grounds.json: every tree the map knows there, the mapped woods filled with trees, the
tree rows (the Mall's elms), a loose scatter on the open ground; and the paths. Lawns, ball fields, water, rock, the sights and the opened views stay free.
  python3 tools/centralpark_park.py       (after tools/fetch_osm_corridor.py centralpark and tools/newyork_scenes.py)"""
import json, math, os, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(ROOT, *a)
import sys; sys.path.insert(0, P('tools'))
from japan_scenes import line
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
    trees, spots = [], {}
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
    json.dump({'format': 'bikefree-park-1', 'attribution': 'Map data © OpenStreetMap contributors (ODbL)', 'trees': trees, 'paths': [[k, w] for k, w in W]}, open(P('routes/parks/centralpark-grounds.json'), 'w'), separators=(',', ':'))
    print(f"{len(trees)} trees ({rows} in rows, {mapped} mapped), {len(W)} paths, {os.path.getsize(P('routes/parks/centralpark-grounds.json')) // 1024} KB")


if __name__ == '__main__': main()
