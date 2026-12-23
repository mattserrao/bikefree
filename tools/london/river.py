#!/usr/bin/env python3
"""[london treatment, 23 Dec 2026] The Thames for London: its outline off the map (the relation's banks), brought to the foot of the Embankment's wall, which stands WALL metres right of the road's middle from EMB[0] to EMB[1].
  python3 tools/london/river.py      needs tools/.cache/osm-london      → tools/london/thames.json { level, rings }; then python3 tools/build_terrain_grid.py london (scene terrainBuild.waterFile)"""
import glob, json, os, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lap import ROOT, city
LEVEL, WALL, EMB = 1.2, 13.0, (1868, 4212)
RELATIONS = ('28934', '70347')      # (above and below London Bridge)


def main():
    from shapely.geometry import LineString, Polygon, box
    from shapely.ops import linemerge, polygonize, unary_union
    C = city('london'); M = C.Lap(); N, W, R = {}, {}, []
    for f in glob.glob(os.path.join(ROOT, 'tools/.cache/osm-london/t_*.osm')):
        r = ET.parse(f).getroot()
        for n in r.iter('node'): N[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
        for w in r.iter('way'): W[w.get('id')] = [x.get('ref') for x in w.iter('nd')]
        for q in r.iter('relation'):
            if q.get('id') in RELATIONS: R += [m.get('ref') for m in q.iter('member') if m.get('role') == 'outer']
    L = [LineString([tuple(map(float, M.xy(*N[a]))) for a in W[i]]) for i in dict.fromkeys(R) if i in W]
    B = box(-2300, -1500, 3300, 2600); G = unary_union([q.intersection(B) for q in L] + [B.exterior]); P = [q for q in polygonize(G)]
    from shapely.geometry import Point
    river = unary_union([q for q in P if any(q.contains(Point(*M.off(s, l))) for s, l in ((2000, 150), (3000, 150), (4300, 200), (5150, 200), (5600, 330)))])
    edge = [tuple(M.off(s, WALL)) for s in range(EMB[0], EMB[1] + 1, 12)]; out = [tuple(M.off(s, WALL + 60)) for s in range(EMB[1], EMB[0] - 1, -12)]; dry = [tuple(M.off(s, -30)) for s in range(EMB[1], EMB[0] - 1, -12)]
    river = river.union(Polygon(edge + out).buffer(0)).difference(Polygon(edge + dry).buffer(0)).buffer(6).buffer(-12).buffer(6).simplify(1.5)
    if river.geom_type != 'Polygon': river = max(river.geoms, key=lambda q: q.area)
    json.dump({'level': LEVEL, 'rings': [[M.ll(*q) for q in river.exterior.coords]]}, open(os.path.join(ROOT, 'tools/london/thames.json'), 'w'), separators=(',', ':')); print(round(river.area / 1e4), 'ha', len(river.exterior.coords), 'corners', [round(v) for v in river.bounds])


if __name__ == '__main__': main()
