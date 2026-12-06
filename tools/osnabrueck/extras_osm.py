#!/usr/bin/env python3
"""Osnabrück detail pass 4 (v0.17.23): what the city data lacks round the Hauptbahnhof, the Schlossgarten and the Schoeller
works, from the OSM tiles in tools/.cache/osm-osnabrueck (tools/osnabrueck/fetch_extras_osm.py; the city builder's own tile
cache and lattice). Two outputs:

  1. the missing BUILDINGS and the Belmer Bach as narrow hill-water ponds are appended to routes/scenes/osnabrueck-city.json
     (the building kit and the pond system then draw them like every other: "through the building engine"). Idempotent:
     data["extras"] remembers the base counts and a rerun starts from them. After `python3 tools/build_city.py osnabrueck`
     run this again (it is not part of build_city.py: the city build needs the whole 96-tile bbox, this needs 18 tiles).
  2. routes/scenes/osnabrueck-extras.json: the features the hero modules (js/world/toolbox/landmarks/osnabrueck/extras-*.js) place:
     the Parkhaus footprint, platform canopies and station-front points, the Schlossgarten's outline, paths, fountain, grass and
     tree rows, the TSG 07 Burg Gretesch pitch, the Belmer Bach and Hase courses, the woods. Coordinates are [lat, lon] to 1e-6.
     (tools/osnabrueck/extras_features.py)

  python3 tools/osnabrueck/extras_osm.py            # both
Sources: OpenStreetMap contributors (ODbL), API 0.6, fetched 5 Dec 2026.
"""
import array, base64, glob, json, math, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck')
CITY = os.path.join(ROOT, 'routes', 'scenes', 'osnabrueck-city.json')
OUT = os.path.join(ROOT, 'routes', 'scenes', 'osnabrueck-extras.json')
GPX = os.path.join(ROOT, 'routes', 'parks', 'osnabrueck.gpx')
LAT0, LON0 = 52.280182044733955, 8.052309704634672   # the scene's origin (local metres)
K = 6378137 * math.pi / 180
KX = K * math.cos(math.radians(LAT0))
loc = lambda la, lo: ((lo - LON0) * KX, -(la - LAT0) * K)

# [lat0, lat1, lon0, lon1] and how far from the ride a building may stand to be added (the city's own radius is 650 m)
BOXES = {
    'hbf': ([52.2680, 52.2750, 8.0560, 8.0670], 420),
    'works': ([52.2790, 52.2890, 8.1000, 8.1275], 800),      # the housing northwest of the works (Gretescher Weg, Strothmannsweg, Belmer Straße)
    'works-s': ([52.2665, 52.2790, 8.1090, 8.1260], 330),
}
SKIP = ('no', 'roof', 'construction', 'ruins', 'shelter', 'carport', 'bunker')


def read_osm():
    nodes, ntags, ways, rels = {}, {}, {}, {}
    for f in sorted(glob.glob(os.path.join(CACHE, 't_*.osm')) + glob.glob(os.path.join(CACHE, 'rel_*.osm'))):
        r = ET.parse(f).getroot()
        for n in r.iter('node'):
            nodes[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
            t = {x.get('k'): x.get('v') for x in n.iter('tag')}
            if t: ntags[n.get('id')] = t
        for w in r.iter('way'): ways[w.get('id')] = ([x.get('ref') for x in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
        for rel in r.iter('relation'):
            rels[rel.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in rel.iter('member')], {t.get('k'): t.get('v') for t in rel.iter('tag')})
    return nodes, ntags, ways, rels


def route_points():
    s = open(GPX).read()
    return [loc(float(a), float(b)) for a, b in re.findall(r'lat="([\d.]+)" lon="([\d.]+)"', s)]


class RouteDist:
    def __init__(self, pts, cell=100):
        self.cell = cell; self.g = {}
        for x, z in pts: self.g.setdefault((int(x // cell), int(z // cell)), []).append((x, z))
    def d(self, x, z, r):
        n = int(r // self.cell) + 1; best = 1e9
        for i in range(int(x // self.cell) - n, int(x // self.cell) + n + 1):
            for j in range(int(z // self.cell) - n, int(z // self.cell) + n + 1):
                for px, pz in self.g.get((i, j), ()): best = min(best, math.hypot(px - x, pz - z))
        return best


def inside(ring, la, lo):
    r = False
    for i in range(len(ring)):
        a = ring[i]; c = ring[i - 1]
        if (a[0] > la) != (c[0] > la) and lo < (c[1] - a[1]) * (la - a[0]) / (c[0] - a[0]) + a[1]: r = not r
    return r


def simplify(pts, tol):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1e-9
    k, dm = 0, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - a[0]) * dz - (pts[i][1] - a[1]) * dx) / l
        if d > dm: dm, k = d, i
    if dm <= tol: return [a, b]
    return simplify(pts[:k + 1], tol)[:-1] + simplify(pts[k:], tol)


BTAGS = {'building': 'b', 'building:material': 'mat', 'roof:shape': 'rs', 'roof:material': 'rm', 'roof:colour': 'rc', 'building:colour': 'bc',
         'building:levels': 'lv', 'roof:levels': 'rl', 'roof:orientation': 'ro', 'heritage': 'her'}
def building_tags(t):   # (tools/build_city.py building_tags)
    out = {}
    for k, short in BTAGS.items():
        v = t.get(k)
        if not v or (k == 'building' and v in ('yes', 'part')): continue
        if short in ('lv', 'rl'):
            try: out[short] = round(float(v.split(';')[0].replace(',', '.')), 1)
            except ValueError: continue
        else: out[short] = v.strip().lower()[:24]
    return out or None


def parse_m(v):
    if not v: return None
    m = re.match(r'\s*([\d.,]+)', v)
    try: return float(m.group(1).replace(',', '.')) if m else None
    except ValueError: return None


# ---------------------------------------------------------------------------------------------------- the city file
def b64(a): return base64.b64encode(a.tobytes()).decode()
def unb64(t, code):
    a = array.array(code); a.frombytes(base64.b64decode(t)); return a


def merge_city(add_buildings, add_ponds):
    d = json.load(open(CITY)); B = d['buildings']
    ex = d.setdefault('extras', {})
    base_b = ex.get('baseBuildings', B['count']); base_p = ex.get('basePonds', len(d['ponds']))
    h, mh, st, xy = unb64(B['h'], 'H'), unb64(B['mh'], 'H'), unb64(B['starts'], 'I'), unb64(B['xy'], 'h')
    # back to the base (a rerun)
    h, mh = h[:base_b], mh[:base_b]; xy = xy[:st[base_b] * 2]; st = st[:base_b + 1]
    kind = B['kind'][:base_b]
    names = {k: v for k, v in B['names'].items() if int(k) < base_b}; tags = {k: v for k, v in B['tags'].items() if int(k) < base_b}
    lat0, lon0 = d['origin']; u = d['unit']
    n = base_b
    for b in add_buildings:
        ring = [(round((la - lat0) / u), round((lo - lon0) / u)) for la, lo in b['ring']]
        h.append(round(b['h'] * 10)); mh.append(round(b.get('mh', 0) * 10)); kind.append(b['kind'])
        for a, o in ring: xy.extend((a, o))
        st.append(st[-1] + len(ring))
        if b.get('name'): names[str(n)] = b['name']
        if b.get('tags'): tags[str(n)] = b['tags']
        n += 1
    B.update({'count': n, 'h': b64(h), 'mh': b64(mh), 'kind': kind, 'starts': b64(st), 'xy': b64(xy), 'names': names, 'tags': tags})
    ponds = d['ponds'][:base_p]
    for p in add_ponds:
        ponds.append({'name': p['name'], 'way': p['way'], 'kind': 'pond', 'level': p['level'], 'areaM2': p['areaM2'],
                      'ring': [[round((la - lat0) / u), round((lo - lon0) / u)] for la, lo in p['ring']]})
    d['ponds'] = ponds
    ex.update({'baseBuildings': base_b, 'basePonds': base_p, 'addedBuildings': len(add_buildings), 'addedPonds': len(add_ponds),
               'source': 'tools/osnabrueck/extras_osm.py: OpenStreetMap API 0.6, fetched 2026-12-05 (ODbL); missing buildings and the Belmer Bach'})
    json.dump(d, open(CITY, 'w'), separators=(',', ':'), ensure_ascii=False)
    return d


def missing_buildings(nodes, ways, rels, city_rings, rd):
    bb = [(min(p[0] for p in r), max(p[0] for p in r), min(p[1] for p in r), max(p[1] for p in r)) for r in city_rings]
    grid = {}
    for k, b in enumerate(bb):
        for i in range(int(b[0] * 400), int(b[1] * 400) + 1):
            for j in range(int(b[2] * 400), int(b[3] * 400) + 1): grid.setdefault((i, j), []).append(k)
    parts = [[nodes[i] for i in nd if i in nodes] for nd, t in ways.values() if 'building:part' in t and nd and nd[0] == nd[-1]]
    out = []
    for wid, (nd, t) in ways.items():
        if not nd or nd[0] != nd[-1] or len(nd) < 4 or 'building' not in t or t['building'] in SKIP or 'building:part' in t: continue
        pts = [nodes[i] for i in nd if i in nodes]
        if len(pts) < 4: continue
        la = sum(p[0] for p in pts) / len(pts); lo = sum(p[1] for p in pts) / len(pts)
        box = next((v for v in BOXES.values() if v[0][0] < la < v[0][1] and v[0][2] < lo < v[0][3]), None)
        if not box: continue
        x, z = loc(la, lo)
        if rd.d(x, z, box[1]) > box[1]: continue
        cand = grid.get((int(la * 400), int(lo * 400)), [])
        if any(bb[k][0] <= la <= bb[k][1] and bb[k][2] <= lo <= bb[k][3] and inside(city_rings[k], la, lo) for k in cand): continue
        # a city footprint's middle inside this one (it was drawn a little differently): not missing
        if any(inside(pts, sum(p[0] for p in city_rings[k]) / len(city_rings[k]), sum(p[1] for p in city_rings[k]) / len(city_rings[k]))
               for k in cand): continue
        if any(inside(pts, sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)) for q in parts if q): continue   # drawn by its parts
        lp = [loc(*p) for p in pts]
        if lp[0] == lp[-1]: lp = lp[:-1]
        far = max(range(len(lp)), key=lambda k: math.hypot(lp[k][0] - lp[0][0], lp[k][1] - lp[0][1]))
        sp = simplify(lp[:far + 1], 0.5)[:-1] + simplify(lp[far:] + [lp[0]], 0.5)[:-1]
        if len(sp) < 3: continue
        area = sum(sp[i][0] * sp[i - 1][1] - sp[i - 1][0] * sp[i][1] for i in range(len(sp))) / 2
        if abs(area) < 12: continue
        bt = t['building']; name = t.get('name', '')
        h = parse_m(t.get('height'))
        if h is None and t.get('building:levels'):
            try: h = float(t['building:levels'].split(';')[0]) * 3.4 + 1.2
            except ValueError: h = None
        if h is None:
            h = {'house': 8.5, 'detached': 8.5, 'semidetached_house': 9, 'terrace': 10, 'residential': 10.5, 'apartments': 14, 'garage': 3.2,
                 'garages': 3.2, 'shed': 3, 'commercial': 9, 'retail': 7.5, 'industrial': 9.5, 'warehouse': 10, 'church': 16, 'school': 11,
                 'office': 18, 'parking': 12, 'hotel': 24, 'roundhouse': 12, 'service': 4}.get(bt, 8.5) * (0.9 + (int(wid) % 7) * 0.04)
        if bt in ('industrial', 'warehouse', 'manufacture', 'service', 'shed', 'garage', 'garages'): kind = 3
        elif bt in ('house', 'detached', 'semidetached_house', 'bungalow'): kind = 1
        elif bt in ('terrace', 'residential', 'apartments'): kind = 0
        elif bt in ('commercial', 'retail', 'office', 'hotel', 'school', 'university', 'hospital', 'civic', 'public', 'government'): kind = 2
        else: kind = 1 if abs(area) < 220 else 2
        out.append({'wid': wid, 'h': h, 'mh': 0, 'kind': kind, 'name': name if h >= 30 else '', 'tags': building_tags(t),
                    'ring': [(LAT0 - z / K, LON0 + x / KX) for x, z in sp], 'bt': bt, 'area': abs(area)})
    return out


if __name__ == '__main__':
    nodes, ntags, ways, rels = read_osm()
    print(f'OSM: {len(nodes)} nodes, {len(ways)} ways, {len(rels)} relations')
    rd = RouteDist(route_points())
    # city rings for the "missing" test (the base only: a rerun must not see its own additions)
    d = json.load(open(CITY)); B = d['buildings']; base = d.get('extras', {}).get('baseBuildings', B['count'])
    st = unb64(B['starts'], 'I'); xy = unb64(B['xy'], 'h'); lat0, lon0 = d['origin']; u = d['unit']
    rings = [[(lat0 + xy[i * 2] * u, lon0 + xy[i * 2 + 1] * u) for i in range(st[k], st[k + 1])] for k in range(base)]
    add = missing_buildings(nodes, ways, rels, rings, rd)
    import collections
    print('missing buildings to add:', len(add), dict(collections.Counter(b['bt'] for b in add)))
    if '--dry' in sys.argv: sys.exit(0)
    from extras_features import build_features   # (the features file; ponds for the streams)
    feats, ponds = build_features(nodes, ntags, ways, rels, loc, LAT0, LON0, route_points)
    merge_city(add, ponds)
    json.dump(feats, open(OUT, 'w'), separators=(',', ':'), ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT), 'bytes;', len(add), 'buildings,', len(ponds), 'ponds added to the city data')
