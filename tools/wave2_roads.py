#!/usr/bin/env python3
"""[new regions 2, 22 Dec 2026] Six roads' catalog entries from traced lines (OpenStreetMap data, ODbL): python3 tools/wave2_roads.py <folder with <id>_final.json, [[lat, lon], …]>, then python3 tools/build_park_routes.py <ids>.
Song-Kul runs on past the first trace's end (4.7 km short of the water) along the M-082 and the camps' road to the south shore: OpenStreetMap ways 352620397, 1305886003 (the bridge), 1305886002, 27278607, 1243453194, 1243453086, 1243452922; the lake is relation 15576907."""
import json, math, sys
D = lambda a, b: math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0])))
R = {   # id: name, park, cut to km, steepest %, height smoothing m, bridges/tunnel bridging m, places
 'hunza': ('Hunza', 'Attabad Lake → Gulmit → Passu → the Passu Cones, Hunza, Pakistan', None, 10, 160, 200, {'Attabad Lake': (36.3225, 74.8774), 'Gulmit': (36.3842, 74.8654), 'Hussaini': (36.4209, 74.8794), 'Passu': (36.4855, 74.8807), 'Passu Cones': (36.5033, 74.8898)}),
 'songkul': ('Song-Kul', 'Naryn valley → the Moldo-Ashuu hairpins → the yurts at Song-Kul lake, Naryn, Kyrgyzstan', None, 11, 120, 60, {'The bridge': (41.6061, 75.0499), 'The first hairpins': (41.6589, 75.0107), 'Moldo-Ashuu': (41.6714, 75.0376), 'Song-Kul': (41.7582, 75.1282)}),
 'nuwaraeliya': ('Tea Country', 'Ramboda → Labookellie → Nuwara Eliya, Central Province, Sri Lanka', None, 11, 140, 60, {'Ramboda': (7.0516, 80.6992), 'Labookellie': (7.0203, 80.7256), 'The top': (6.9886, 80.7509), 'Nuwara Eliya': (6.9753, 80.7668)}),
 'jebeljais': ('Jebel Jais', 'Wadi Bih → the Jebel Jais hairpins → the top of the road, Ras Al Khaimah, United Arab Emirates', None, 10, 140, 100, {'The wadi': (25.8945, 56.1143), 'The first hairpins': (25.9099, 56.1402), 'The top': (25.9449, 56.1641)}),
 'denali': ('Denali Park Road', 'Teklanika → Sable Pass → East Fork → Pretty Rocks → Polychrome Overlook, Denali National Park, Alaska, United States', 26850, 9, 120, 160, {'Teklanika': (63.6693, -149.5775), 'Sable Pass': (63.554, -149.671), 'East Fork': (63.559, -149.7944), 'Pretty Rocks': (63.5363, -149.817), 'Polychrome Overlook': (63.5352, -149.8303)}),
 'kotor': ('Kotor', 'Kotor → the twenty-five hairpins → Krstac → Njeguši, Bay of Kotor, Montenegro', None, 11, 120, 60, {'Kotor': (42.415, 18.7677), 'The first hairpin': (42.4022, 18.775), 'Krstac': (42.4041, 18.7866), 'Njeguši': (42.4311, 18.8227)}),
}
if __name__ == '__main__':
    C = json.load(open('routes/catalog.json')); C = [r for r in C if r['id'] not in R]
    for k, (name, park, end, grade, sm, br, pois) in R.items():
        L = [tuple(p) for p in json.load(open(f'{sys.argv[1]}/{k}_final.json'))]; out = [L[0]]; s = 0
        for p in L[1:]:
            d = D(out[-1], p)
            if end and s + d > end: q = (end - s) / d; out.append((out[-1][0] + (p[0] - out[-1][0]) * q, out[-1][1] + (p[1] - out[-1][1]) * q)); s = end; break
            if d > .8: out.append(p); s += d
        km = s / 1000; E = [round(km * .96, 1), round(km * 1.03, 1)]
        C.append({'id': k, 'name': name, 'park': park, 'file': f'routes/parks/{k}.gpx', 'outAndBack': False, 'oneWay': True, 'expectedKm': E, 'routing': {'profile': 'car-fast', 'expect_km': E, 'waypoints': [[round(x, 6) for x in out[0]], [round(x, 6) for x in out[-1]]],
                  'profile_opts': {'smooth_m': sm, 'cliff_m': br, 'bridge_m': br, 'gauss_m': 100, 'max_grade': grade, 'flat_end_m': 60}, 'pois': {n: list(p) for n, p in pois.items()}, 'legs': [{'by': 'line', 'waypoints': [[round(x, 6) for x in p] for p in out]}], 'jogDeg': 20}, 'scene': f'routes/scenes/{k}.json'})
        print(k, round(km, 2), len(out))
    json.dump(C, open('routes/catalog.json', 'w'), ensure_ascii=False, indent=2); open('routes/catalog.json', 'a').write('\n')
