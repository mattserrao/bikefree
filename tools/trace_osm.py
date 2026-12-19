#!/usr/bin/env python3
"""A road line from OpenStreetMap's own ways, no routing service needed (brouter.de refuses a machine that asks often). [region toolbox, 18 Dec 2026]

  python3 tools/trace_osm.py "lat,lon;lat,lon;…" [--from-m 12400] [--to-m 40500] [--any]     → [[lat, lon], …] on standard output

The shortest path along drivable ways through the points in order (each snapped to its nearest way). --any also takes tracks and paths. Use the
line as a catalog entry's routing.legs [{ "by": "line", "waypoints": … }], as tools/region_kit.py's add_route does. Data (c) OpenStreetMap contributors, ODbL."""
import heapq, json, math, os, subprocess, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ENDS = ('https://overpass.private.coffee/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass-api.de/api/interpreter')
ROADS = 'motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|road|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link'
COST = {'service': 2.2, 'track': 2.5, 'path': 4, 'footway': 5, 'residential': 1.25, 'living_street': 1.4, 'unclassified': 1.1}
dist = lambda a, b: math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0])))


def ways(points, pad=.03, extra=False):
    s, n = min(p[0] for p in points) - pad, max(p[0] for p in points) + pad; w, e = min(p[1] for p in points) - pad * 1.5, max(p[1] for p in points) + pad * 1.5
    q = f'[out:json][timeout:150];way["highway"~"^({ROADS}{"|track|path|footway|pedestrian" if extra else ""})$"]({s:.5f},{w:.5f},{n:.5f},{e:.5f});out tags geom;'
    for ep in ENDS:
        r = subprocess.run(['curl', '-sS', '-m', '170', '-A', 'bikefree-route-builder/0.6 (personal project)', '--data', 'data=' + urllib.parse.quote(q), ep], capture_output=True, text=True)
        try: return [(x['tags'], [(g['lat'], g['lon']) for g in x['geometry']]) for x in json.loads(r.stdout)['elements'] if len(x.get('geometry') or []) > 1]
        except (ValueError, KeyError): print(f'{ep}: no answer', file=sys.stderr); time.sleep(3)
    sys.exit('no map server answered')


def trace(points, extra=False):
    G, key = {}, lambda p: (round(p[0], 7), round(p[1], 7))
    for tags, g in ways(points, extra=extra):
        c = COST.get(tags['highway'], 1)
        for a, b in zip(g, g[1:]):
            a, b = key(a), key(b); d = dist(a, b) * c; G.setdefault(a, []).append((b, d)); G.setdefault(b, []).append((a, d))
    out = []
    for p, q in zip(points, points[1:]):
        s, t = (min(G, key=lambda k: dist(k, z)) for z in (p, q)); D, F, H = {s: 0}, {}, [(0, s)]
        while H:
            d, u = heapq.heappop(H)
            if u == t: break
            if d > D[u]: continue
            for v, w in G[u]:
                if d + w < D.get(v, 1e18): D[v] = d + w; F[v] = u; heapq.heappush(H, (d + w, v))
        else: sys.exit(f'no road between {p} and {q}')
        L = [t]
        while L[-1] != s: L.append(F[L[-1]])
        out += L[::-1][1 if out else 0:]
    return out


def cut(L, a=0, b=1e12):
    s, o = 0, []
    for p, q in zip(L, L[1:]):
        d = dist(p, q)
        if d and s + d >= a and s <= b:
            at = lambda m: (p[0] + (q[0] - p[0]) * (m - s) / d, p[1] + (q[1] - p[1]) * (m - s) / d)
            if not o: o.append(at(max(a, s)))
            o.append(at(min(b, s + d)))
        s += d
    return o


if __name__ == '__main__':
    A = sys.argv[1:]; opt = lambda k, d: float(A[A.index(k) + 1]) if k in A else d
    L = cut(trace([tuple(map(float, p.split(','))) for p in A[0].split(';')], '--any' in A), opt('--from-m', 0), opt('--to-m', 1e12))
    print(f'{sum(dist(p, q) for p, q in zip(L, L[1:])) / 1000:.2f} km, {len(L)} points', file=sys.stderr); print(json.dumps([[round(a, 6), round(b, 6)] for a, b in L]))
