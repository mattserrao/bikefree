#!/usr/bin/env python3
"""Osnabrück v2, work package A: the land along the lake loop and through Heger Holz, from OSM, for the route woods.

    python3 tools/osnabrueck/lake_woods.py            # print what it found
    python3 tools/osnabrueck/lake_woods.py --write    # write routes/scenes/osnabrueck-woods.json (scene routeWoods.areasFile)

The city's land grid (tools/build_city.py) folds park, grass and meadow into one class, so the woods planner
(js/world/toolbox/vegetation/route-woods.js) reads its own polygons, clipped to a box round the route's first
`UNTIL_M` metres (the lake loop and the stick to the fields) and simplified to ~1.5 m:
  wood   natural=wood / scrub, landuse=forest                  → the stand (dense)
  open   landuse=meadow / grass / farmland / residential / farmyard / allotments, leisure=playground / pitch /
         miniature_golf / garden / sports_centre / horse_riding, amenity=bbq / parking   → lawn and fields: no trees
  park   leisure=park (Rubbenbruchsee's park)                  → planted lighter where nothing else is mapped
  row    natural=tree_row (lines)                              → a tree every ~8 m along it
Sources: OpenStreetMap (ODbL), the cached tiles in tools/.cache/osm-osnabrueck (the same as tools/build_city.py).
"""
import glob
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GPX = os.path.join(ROOT, 'routes', 'parks', 'osnabrueck.gpx')
SCENE = os.path.join(ROOT, 'routes', 'scenes', 'osnabrueck.json')
TILES = os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck')
OUT = os.path.join(ROOT, 'routes', 'scenes', 'osnabrueck-woods.json')
UNTIL_M = 4200      # package A's stretch (package B: 4200–6400)
PAD_M = 170         # the box round it
SIMPLIFY_M = 1.5
LAT0, LON0 = 52.287, 7.99
KY = 111320.0
KX = KY * math.cos(math.radians(LAT0))


def kind_of(t):
    if t.get('natural') in ('wood', 'scrub') or t.get('landuse') == 'forest': return 'wood'
    if t.get('landuse') in ('meadow', 'grass', 'farmland', 'residential', 'farmyard', 'allotments', 'village_green'): return 'open'
    if t.get('leisure') in ('playground', 'pitch', 'miniature_golf', 'garden', 'sports_centre', 'horse_riding'): return 'open'
    if t.get('amenity') in ('bbq', 'parking'): return 'open'
    if t.get('leisure') == 'park': return 'park'
    return None


def xy(p): return ((p[1] - LON0) * KX, (p[0] - LAT0) * KY)
def ll(q): return (round(q[1] / KY + LAT0, 6), round(q[0] / KX + LON0, 6))


def dp(pts, eps):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
    best, bi = 0, 0
    for i in range(1, len(pts) - 1):
        p = pts[i]
        d = abs(dy * (p[0] - a[0]) - dx * (p[1] - a[1])) / L if L > 1e-9 else math.dist(p, a)
        if d > best: best, bi = d, i
    if best <= eps: return [a, b]
    return dp(pts[:bi + 1], eps)[:-1] + dp(pts[bi:], eps)


def clip(ring, box):
    """Sutherland–Hodgman against an axis box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    edges = [(lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))),
             (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0]))),
             (lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0)),
             (lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1]), y1))]
    out = ring
    for inside, cut in edges:
        src, out = out, []
        for i in range(len(src)):
            a, b = src[i - 1], src[i]
            if inside(b):
                if not inside(a): out.append(cut(a, b))
                out.append(b)
            elif inside(a): out.append(cut(a, b))
        if not out: return []
    return out


def join(parts):
    rings, cur = [], None
    for r in parts:
        if r[0] == r[-1]: rings.append(r); continue
        if cur is None: cur = list(r)
        elif cur[-1] == r[0]: cur += r[1:]
        elif cur[-1] == r[-1]: cur += r[::-1][1:]
        elif cur[0] == r[-1]: cur = r + cur[1:]
        elif cur[0] == r[0]: cur = r[::-1] + cur[1:]
        else: rings.append(cur); cur = list(r)
        if cur and cur[0] == cur[-1]: rings.append(cur); cur = None
    if cur: rings.append(cur)
    return rings


def main():
    pts = [(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([\d.-]+)" lon="([\d.-]+)"', open(GPX).read())]
    P = [xy(p) for p in pts]; cum = [0.0]
    for a, b in zip(P, P[1:]): cum.append(cum[-1] + math.dist(a, b))
    near = [p for p, c in zip(P, cum) if c <= UNTIL_M + 20]
    box = (min(p[0] for p in near) - PAD_M, min(p[1] for p in near) - PAD_M, max(p[0] for p in near) + PAD_M, max(p[1] for p in near) + PAD_M)
    nodes, ways, rels = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(TILES, 't_*.osm'))):
        for ev, el in ET.iterparse(f):
            if el.tag == 'node': nodes[el.get('id')] = (float(el.get('lat')), float(el.get('lon'))); el.clear()
            elif el.tag == 'way':
                ways[el.get('id')] = ([n.get('ref') for n in el.findall('nd')], {t.get('k'): t.get('v') for t in el.findall('tag')}); el.clear()
            elif el.tag == 'relation':
                rels[el.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in el.findall('member')], {t.get('k'): t.get('v') for t in el.findall('tag')}); el.clear()
    inbox = lambda q: box[0] <= q[0] <= box[2] and box[1] <= q[1] <= box[3]
    areas = []

    def add(kind, oid, name, ring):
        if ring[0] == ring[-1]: ring = ring[:-1]
        if not any(inbox(q) for q in ring) and not (min(q[0] for q in ring) < box[0] and max(q[0] for q in ring) > box[2]): return
        c = clip(ring, box)
        if len(c) < 3: return
        s = dp(c + [c[0]], SIMPLIFY_M)[:-1]
        if len(s) < 3: return
        a = {'k': kind, 'osm': oid, 'r': [v for q in s for v in ll(q)]}
        if name: a['n'] = name
        areas.append(a)

    for wid, (nd, t) in ways.items():
        q = [xy(nodes[n]) for n in nd if n in nodes]
        if len(q) < 2: continue
        if t.get('natural') == 'tree_row':
            if any(inbox(p) for p in q):
                s = dp(q, SIMPLIFY_M)
                areas.append({'k': 'row', 'osm': 'w' + wid, 'r': [v for p in s for v in ll(p)]})
            continue
        k = kind_of(t)
        if k and len(q) > 3 and nd[0] == nd[-1]: add(k, 'w' + wid, t.get('name', ''), q)
    for rid, (mm, t) in rels.items():
        k = kind_of(t)
        if not k or t.get('type') != 'multipolygon': continue
        outer = [[xy(nodes[n]) for n in ways[ref][0] if n in nodes] for typ, ref, role in mm if typ == 'way' and ref in ways and role == 'outer']
        for r in join([o for o in outer if len(o) > 1]):
            if len(r) > 3: add(k, 'r' + rid, t.get('name', ''), r)
    areas.sort(key=lambda a: ('row', 'park', 'wood', 'open').index(a['k']))
    from collections import Counter
    print(Counter(a['k'] for a in areas), sum(len(a['r']) // 2 for a in areas), 'vertices', file=sys.stderr)
    if '--write' in sys.argv:
        json.dump({'format': 'bikefree-woods-1', 'attribution': 'Map data © OpenStreetMap contributors (ODbL)',
                   'note': 'tools/osnabrueck/lake_woods.py: wood, open, park and row (tree_row) within %d m of the route\'s first %d m' % (PAD_M, UNTIL_M),
                   'areas': areas}, open(OUT, 'w'), separators=(',', ':'), ensure_ascii=False)
        scene = json.load(open(SCENE))
        scene.setdefault('routeWoods', {})['areasFile'] = os.path.relpath(OUT, ROOT)
        json.dump(scene, open(SCENE, 'w'), indent=2, ensure_ascii=False); open(SCENE, 'a').write('\n')
    else:
        for a in areas: print(a['k'], a['osm'], a.get('n', ''), len(a['r']) // 2)


if __name__ == '__main__':
    main()
