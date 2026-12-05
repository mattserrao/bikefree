"""The feature half of tools/osnabrueck/extras_osm.py: the non-building OSM features of the three detail areas, as the
extras JSON the hero modules read, and the Belmer Bach as chained narrow ponds for the city data. See extras_osm.py."""
import array, base64, json, math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CITY = os.path.join(ROOT, 'routes', 'scenes', 'osnabrueck-city.json')

HBF = (52.2690, 52.2748, 8.0568, 8.0640)
GARDEN = (52.2682, 52.2725, 8.0410, 8.0480)
WORKS = (52.2660, 52.2890, 8.0990, 8.1330)
Q = lambda p: [round(p[0], 6), round(p[1], 6)]


def inbox(p, b): return b[0] < p[0] < b[1] and b[2] < p[1] < b[3]


def build_features(nodes, ntags, ways, rels, loc, LAT0, LON0, route_points):
    def pts(nd): return [nodes[i] for i in nd if i in nodes]
    def cen(r): return (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
    def way_in(box, pred):
        for wid, (nd, t) in ways.items():
            if not nd or not pred(t): continue
            r = pts(nd)
            if r and inbox(cen(r), box): yield wid, nd, t, r
    def node_in(box, pred):
        for i, t in ntags.items():
            if pred(t) and inbox(nodes[i], box): yield i, nodes[i], t
    closed = lambda nd: nd[0] == nd[-1]
    F = {'format': 'bikefree-osn-extras-1', 'attribution': 'Map data © OpenStreetMap contributors (ODbL), API 0.6, fetched 2026-12-05'}

    # ------------------------------------------------------------------------------------------ Hauptbahnhof
    hb = {}
    g = ways['35817990']; gt = g[1]
    hb['garage'] = {'way': '35817990', 'name': gt.get('name', 'Bahnhofs-Garage'), 'ring': [Q(p) for p in pts(g[0])], 'levels': 4}
    hb['canopies'] = [{'way': w, 'layer': int(t.get('layer', '1')), 'ring': [Q(p) for p in r]} for w, nd, t, r in way_in(HBF, lambda t: t.get('building') == 'roof' and t.get('layer')) if closed(nd)]
    hb['shelters'] = [{'way': w, 'ring': [Q(p) for p in r]} for w, nd, t, r in way_in(HBF, lambda t: t.get('amenity') == 'shelter' and t.get('building'))]
    hb['taxi'] = [Q(p) for i, p, t in node_in(HBF, lambda t: t.get('amenity') == 'taxi')]
    hb['guideposts'] = [Q(p) for i, p, t in node_in(HBF, lambda t: t.get('tourism') == 'information' and t.get('information') in ('guidepost', 'map'))]
    hb['bikeParking'] = [{'p': Q(p), 'cap': int(t.get('capacity', '20')), 'covered': t.get('covered') == 'yes', 'name': t.get('name', ''), 'type': t.get('bicycle_parking', 'stands')}
                         for i, p, t in node_in(HBF, lambda t: t.get('amenity') == 'bicycle_parking')]
    hb['bikeParking'] += [{'p': Q(cen(r)), 'ring': [Q(p) for p in r], 'cap': int(t.get('capacity', '20')), 'covered': t.get('covered') == 'yes', 'name': t.get('name', ''), 'type': t.get('bicycle_parking', 'stands')}
                          for w, nd, t, r in way_in(HBF, lambda t: t.get('amenity') == 'bicycle_parking')]
    hb['busStops'] = [{'p': Q(p), 'ref': t.get('ref', '')} for i, p, t in node_in(HBF, lambda t: t.get('highway') == 'bus_stop' and t.get('name') == 'Hauptbahnhof')]
    hb['bins'] = [Q(p) for i, p, t in node_in(HBF, lambda t: t.get('amenity') == 'waste_basket')]
    hb['bollards'] = [Q(p) for i, p, t in node_in(HBF, lambda t: t.get('barrier') == 'bollard')]
    F['hbf'] = hb

    # ------------------------------------------------------------------------------------------ Schlossgarten
    ga = {}
    ga['park'] = [Q(p) for p in pts(ways['24503151'][0])]
    ga['fountain'] = [Q(p) for p in pts(ways['360602764'][0])]
    ga['playground'] = [Q(p) for p in pts(ways['991913974'][0])]
    ga['courtyard'] = [Q(p) for p in pts(ways['24563789'][0])]
    ga['grass'] = [[Q(p) for p in r] for w, nd, t, r in way_in(GARDEN, lambda t: t.get('landuse') == 'grass') if closed(nd)]
    ga['paths'] = [{'way': w, 'surface': t.get('surface', ''), 'pts': [Q(p) for p in r], 'tunnel': bool(t.get('tunnel')), 'bridge': bool(t.get('bridge')), 'steps': t.get('highway') == 'steps'}
                   for w, nd, t, r in way_in(GARDEN, lambda t: t.get('highway') in ('footway', 'path', 'steps', 'cycleway') and not t.get('tunnel'))]
    ga['treeRows'] = [[Q(p) for p in r] for w, nd, t, r in way_in(GARDEN, lambda t: t.get('natural') == 'tree_row')]
    ga['hedges'] = [[Q(p) for p in r] for w, nd, t, r in way_in(GARDEN, lambda t: t.get('barrier') == 'hedge')]
    ga['benches'] = [Q(p) for i, p, t in node_in(GARDEN, lambda t: t.get('amenity') == 'bench')]
    ga['trees'] = [Q(p) for i, p, t in node_in(GARDEN, lambda t: t.get('natural') == 'tree')]
    ga['boules'] = [Q(p) for p in pts(ways['503984480'][0])]
    ga['bikeParking'] = [{'p': Q(cen(r)), 'ring': [Q(p) for p in r], 'cap': int(t.get('capacity', '20'))} for w, nd, t, r in way_in(GARDEN, lambda t: t.get('amenity') == 'bicycle_parking')]
    ga['bikeParking'] += [{'p': Q(p), 'cap': int(t.get('capacity', '20'))} for i, p, t in node_in(GARDEN, lambda t: t.get('amenity') == 'bicycle_parking')]
    F['garden'] = ga

    # ------------------------------------------------------------------------------------------ the east loop: sports ground, stream, woods
    wk = {}
    pit = ways['278424240']
    wk['pitch'] = {'way': '278424240', 'sport': 'soccer', 'ring': [Q(p) for p in pts(pit[0])], 'note': 'OSM leisure=pitch, Am Gretescher Turm, beside the works; the TSG 07 Burg Gretesch ground (the club is not tagged in OSM)'}
    wk['park'] = [Q(p) for p in pts(ways['278424241'][0])]
    # woods: Bornheide (relation 5822799) and the wood ways near the works
    wood = []
    for w, nd, t, r in way_in(WORKS, lambda t: t.get('natural') == 'wood' or t.get('landuse') == 'forest'):
        if closed(nd) and len(r) > 3: wood.append({'way': w, 'ring': [Q(p) for p in r]})
    wk['woods'] = wood
    born = []
    rel = rels.get('5822799')
    if rel:
        for typ, ref, role in rel[0]:
            if typ == 'way' and role == 'outer' and ref in ways:
                r = pts(ways[ref][0])
                if len(r) > 3: born.append({'way': ref, 'closed': closed(ways[ref][0]), 'ring': [Q(p) for p in r]})
    wk['bornheide'] = born
    # the Belmer Bach: open reaches (tunnels and culverts are the map's own)
    streams = []
    for w, (nd, t) in ways.items():
        if t.get('waterway') == 'stream' and t.get('name') == 'Belmer Bach':
            r = pts(nd)
            if r and inbox(cen(r), WORKS): streams.append({'way': w, 'tunnel': bool(t.get('tunnel')), 'pts': [Q(p) for p in r]})
    wk['stream'] = streams
    # where a road or path crosses an open reach: a small bridge (the map's bridge=yes ways are the city's own)
    def seg_x(a, b, c, d):
        r = (b[0] - a[0], b[1] - a[1]); s = (d[0] - c[0], d[1] - c[1]); den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-14: return None
        t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den; u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
        return (a[0] + r[0] * t, a[1] + r[1] * t, t) if 0 <= t <= 1 and 0 <= u <= 1 else None
    cross = []
    for s in streams:
        if s['tunnel']: continue
        sp = s['pts']
        for w, nd, t, r in way_in(WORKS, lambda t: t.get('highway') in ('residential', 'tertiary', 'unclassified', 'service', 'path', 'footway', 'track', 'cycleway', 'secondary')):
            for i in range(len(r) - 1):
                for j in range(len(sp) - 1):
                    x = seg_x(r[i], r[i + 1], sp[j], sp[j + 1])
                    if x:
                        dx, dz = loc(*r[i + 1]); ex, ez = loc(*r[i]); ang = math.atan2(dx - ex, dz - ez)
                        cross.append({'p': Q(x), 'yaw': round(ang, 3), 'hwy': t.get('highway'), 'name': t.get('name', ''), 'bridge': bool(t.get('bridge')), 'way': w, 'stream': s['way']})
    wk['crossings'] = cross
    F['works'] = wk

    # ------------------------------------------------------------------------------------------ the Belmer Bach as chained ponds
    d = json.load(open(CITY)); G = d['grid']
    h = array.array('H'); h.frombytes(base64.b64decode(G['h']))
    nx, ny = G['nx'], G['ny']; n_, w_, s_, e_ = float(G['north']), float(G['west']), float(G['south']), float(G['east'])
    def dem(la, lo):
        u = (lo - w_) / (e_ - w_) * (nx - 1); v = (n_ - la) / (n_ - s_) * (ny - 1)
        i, j = int(u), int(v); a, b = u - i, v - j
        H = lambda ii, jj: h[min(ny - 1, jj) * nx + min(nx - 1, ii)] * G['scale'] + G['base']
        return (H(i, j) * (1 - a) + H(i + 1, j) * a) * (1 - b) + (H(i, j + 1) * (1 - a) + H(i + 1, j + 1) * a) * b
    rp = route_points()
    ponds = []
    # (the road, the route and the bridges keep a gap: a pond cuts the ground)
    near_route = lambda x, z, r: any(math.hypot(px - x, pz - z) < r for px, pz in rp[::2] if abs(px - x) < r + 20 and abs(pz - z) < r + 20)
    xings = [loc(*c['p']) for c in cross]
    for s in streams:
        if s['tunnel']: continue
        P = [loc(*p) for p in s['pts']]
        # resample to 7 m
        rs = []
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L // 7))
            for k in range(n): rs.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
        rs.append(P[-1])
        if len(rs) < 3: continue
        if (rs[0][1] - rs[-1][1]) < 0: pass   # (OSM's direction is the flow's: north to south, z grows southwards)
        ok = [not any(math.hypot(x - q[0], z - q[1]) < 11 for q in xings) and not near_route(x, z, 9) for x, z in rs]
        # chunks of ~4 samples, each its own pond; level: the grid's ground under the chunk's middle less half a metre, never rising downstream
        lev = None; seq = 0
        for i in range(0, len(rs) - 3, 3):
            seg = rs[i:i + 4]
            if not all(ok[i:i + 4]): continue
            mid = seg[len(seg) // 2]
            la, lo = LAT0 - mid[1] / (6378137 * math.pi / 180), LON0 + mid[0] / (6378137 * math.pi / 180 * math.cos(math.radians(LAT0)))
            ground = dem(la, lo) - .5
            lev = ground if lev is None else min(lev, ground)
            hw = 1.25; L_, R_ = [], []
            for k, (x, z) in enumerate(seg):
                a = seg[max(0, k - 1)]; b = seg[min(len(seg) - 1, k + 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1
                nxn, nzn = -dz / l, dx / l
                L_.append((x + nxn * hw, z + nzn * hw)); R_.append((x - nxn * hw, z - nzn * hw))
            ring = L_ + R_[::-1]
            ll = [(LAT0 - zz / (6378137 * math.pi / 180), LON0 + xx / (6378137 * math.pi / 180 * math.cos(math.radians(LAT0)))) for xx, zz in ring]
            if math.hypot((la - 52.278214) * 111132, (lo - 8.12497) * 111320 * math.cos(math.radians(52.278))) < 320: seq += 1; continue   # (the Bach's cut beside the Schoeller gate road makes QC street-bank at 15.07-15.13 km)
            ponds.append({'name': 'Belmer Bach', 'way': f"{s['way']}.{seq}", 'level': round(lev * 20) / 20, 'areaM2': round(hw * 2 * 21), 'ring': ll}); seq += 1
    F['works']['ponds'] = len(ponds)
    return F, ponds
