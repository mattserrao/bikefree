#!/usr/bin/env python3
"""Build the scenic-route GPX files in routes/parks/.

Each route is routed on real roads with BRouter (OpenStreetMap data), then its
elevation is re-sampled from the same AWS Terrain Tiles the 3D world uses, so the
road sits exactly on the rendered terrain.

Three kinds:
  loop          waypoints go round and return to the first one
  out-and-back  waypoints run A -> B; the GPX rides there and back (A -> B -> A),
                so it still laps endlessly. The app draws the road once and the
                rider U-turns into the other lane at B.
  one-way       waypoints run A -> B and the GPX stops at B (catalog "oneWay": true), e.g. a
                Tour stage to a summit finish. The app mirrors it into A -> B -> A when ridden.

    python3 tools/build_park_routes.py              # build all
    python3 tools/build_park_routes.py bigsur zion  # build some (index.json is merged)
    python3 tools/build_park_routes.py --prune-existing [ids]   # offline: cut spurs and smooth jogs in existing GPX
"""
import io, json, math, os, re, sys, urllib.request, urllib.parse
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib import dem, geo, net, provenance  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'routes', 'parks')
CACHE = os.path.join(ROOT, 'tools', '.cache')
DEM_Z = 14

# Waypoints are (lat, lon) in riding order; the loop returns to the first one.
# Routing definitions share the same catalog as GPX imports and the app.
with open(os.path.join(ROOT, 'routes', 'catalog.json')) as catalog_file:
    PARKS = {p['id']: {**p['routing'], 'name': p['name'], 'park': p['park'],
                        'out_and_back': p.get('outAndBack', False),
                        'one_way': p.get('oneWay', False), 'lap_loop': p.get('lapLoop', False)}
             for p in json.load(catalog_file) if p.get('routing')}


UA = {'User-Agent': 'bikefree-route-builder/0.6 (personal project)'}


def http_get(url):
    # (be polite to the free public services; offline mode refuses: citylib/net.py)
    return net.http_get(url, pause=3, timeout=90, headers=UA)


haversine = geo.hv
DEM = dem.Sampler(DEM_Z, pause=3, timeout=90, headers=UA, nodata_fallback=True)
NODATA_M = dem.NODATA_M   # Terrain Tiles has holes (whole z14 tiles of -32768 near Valbonnais, France)


def dem_tile(x, y, z=DEM_Z):
    return DEM.rgb(z, x, y)


def elevation(lat, lon, z=DEM_Z):
    return DEM(lat, lon, z)


def route(key, park):
    os.makedirs(CACHE, exist_ok=True)
    pts = park['waypoints'] + ([] if park.get('out_and_back') or park.get('one_way') else [park['waypoints'][0]])
    lonlats = '|'.join(f'{lon:.5f},{lat:.5f}' for lat, lon in pts)
    url = 'https://brouter.de/brouter?' + urllib.parse.urlencode(
        {'lonlats': lonlats, 'profile': park['profile'], 'alternativeidx': 0, 'format': 'geojson'}, safe='|,')
    cache = os.path.join(CACHE, f'brouter-{key}.json')
    raw = open(cache, 'rb').read() if os.path.exists(cache) and json.load(open(cache)).get('_url') == url else None
    if raw is None:
        data = json.loads(http_get(url))
        data['_url'] = url
        net.write_atomic(cache, json.dumps(data).encode())
    else:
        data = json.loads(raw)
    provenance.used(cache)
    coords = data['features'][0]['geometry']['coordinates']
    return [(c[1], c[0]) for c in coords]


def street_leg(key, i, leg):
    """[france, 15 Dec] a leg by "street": the shortest way along the streets' own centre lines (OpenStreetMap's map API), through
    the waypoints — a closed-road race rides one-way streets either way, and OSRM's walking network wanders along pavements.
    "oneway": true keeps to the traffic's direction (an avenue mapped as two carriageways); "offsetM" moves the line to its right."""
    import heapq, xml.etree.ElementTree as ET
    import fetch_osm_corridor as C
    W = [tuple(w) for w in leg['waypoints']]
    dense = [tuple(a[m] + (b[m] - a[m]) * k / 12 for m in (0, 1)) for a, b in zip(W, W[1:]) for k in range(13)]
    need, th, tw = C.tiles_for([q for q in dense for _ in range(5)], 220, .005)
    folder = os.path.join(CACHE, f'streets-{key}'); os.makedirs(folder, exist_ok=True)
    N, G = {}, {}
    ok = {'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'pedestrian', 'primary_link', 'secondary_link', 'tertiary_link', 'trunk', *leg.get('also', [])}
    for y, x in need:
        for f in C.fetch_box(folder, round(y * th, 4), round(x * tw, 4), round(y * th + th, 4), round(x * tw + tw, 4)):
            root = ET.parse(f).getroot()
            for n in root.iter('node'): N[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
            for w in root.iter('way'):
                t = {q.get('k'): q.get('v') for q in w.iter('tag')}
                if t.get('highway') not in ok or t.get('area') == 'yes': continue
                r = [q.get('ref') for q in w.iter('nd')]
                for a, b in zip(r, r[1:]):
                    if a not in N or b not in N: continue
                    d = haversine(N[a], N[b]); G.setdefault(a, {})[b] = d
                    if not (leg.get('oneway') and (t.get('oneway') == 'yes' or t.get('junction') == 'roundabout')): G.setdefault(b, {})[a] = d
                    else: G.setdefault(b, {})
    U, left, best = {}, set(G), set()      # (only the joined-up net counts: a mapped stub on its own would catch a waypoint)
    for a in G:
        for b in G[a]: U.setdefault(a, []).append(b); U.setdefault(b, []).append(a)
    while left:
        comp, todo = set(), [left.pop()]
        while todo:
            u = todo.pop()
            if u in comp: continue
            comp.add(u); todo += [v for v in U.get(u, []) if v not in comp]
        left -= comp
        if len(comp) > len(best): best = comp
    snap = [min(best, key=lambda k: haversine(N[k], w)) for w in W]
    out = []
    for a, b, wa, wb in zip(snap, snap[1:], W, W[1:]):
        D, P, Q = {a: 0}, {}, [(0, a)]
        while Q:
            d, u = heapq.heappop(Q)
            if u == b: break
            if d > D[u]: continue
            for v, c in G[u].items():
                if d + c < D.get(v, 1e9): D[v] = d + c; P[v] = u; heapq.heappush(Q, (d + c, v))
        assert b in D, f'{key} leg {i}: no street from {wa} to {wb}'
        path = [b]
        while path[-1] != a: path.append(P[path[-1]])
        out += [N[q] for q in path[::-1]][1 if out else 0:]
    print(f'  {key} street leg {i}: {sum(haversine(p, q) for p, q in zip(out, out[1:])):.0f} m, snapped within {max(haversine(N[s], w) for s, w in zip(snap, W)):.0f} m')
    off = leg.get('offsetM')
    if off:
        k = math.cos(math.radians(out[0][0])); P2 = resample(out, 10.0); res = []
        for j, (la, lo) in enumerate(P2):
            (a1, b1), (a2, b2) = P2[max(0, j - 1)], P2[min(len(P2) - 1, j + 1)]
            dx, dy = (b2 - b1) * k, a2 - a1; L = math.hypot(dx, dy) or 1
            res.append((la - dx / L * off / 111320, lo + dy / L * off / 111320 / k))
        out = res
    return out


def route_legs(key, park):
    """[italy, 15 Dec] routing.legs: a route joined from OSRM legs (routing.openstreetmap.de), each on its own network —
    { "by": "car" | "bike" | "foot", "waypoints": [[lat, lon], …] }. Siena's finale needs it: roads to the Fontebranda gate,
    then the old town's lanes, which no single BRouter profile takes without stairs or footpaths."""
    os.makedirs(CACHE, exist_ok=True)
    out = []
    for i, leg in enumerate(park['legs']):
        if leg['by'] in ('street', 'line'):   # ([france] 'line': the waypoints themselves)
            out += [q for q in (street_leg(key, i, leg) if leg['by'] == 'street' else [tuple(w) for w in leg['waypoints']]) if not out or q != out[-1]]
            continue
        url = f"https://routing.openstreetmap.de/routed-{leg['by']}/route/v1/driving/" + ';'.join(
            f'{lon:.5f},{lat:.5f}' for lat, lon in leg['waypoints']) + '?overview=full&geometries=geojson&continue_straight=true'
        cache = os.path.join(CACHE, f'osrm-{key}-{i}.json')
        data = json.load(open(cache)) if os.path.exists(cache) else None
        if not data or data.get('_url') != url:
            data = json.loads(http_get(url))
            data['_url'] = url
            net.write_atomic(cache, json.dumps(data).encode())
        provenance.used(cache)
        for lon, lat in data['routes'][0]['geometry']['coordinates']:
            if not out or out[-1] != (lat, lon):
                out.append((lat, lon))
    return out


def resample(points, step=10.0):
    out = [points[0]]
    carry = 0.0
    for a, b in zip(points, points[1:]):
        d = haversine(a, b)
        if d == 0:
            continue
        t = step - carry
        while t <= d:
            f = t / d
            out.append(tuple(a[m] + (b[m] - a[m]) * f for m in range(len(a))))   # (lat, lon[, ele])
            t += step
        carry = d - (t - step)
    if haversine(out[-1], points[-1]) > 1:
        out.append(points[-1])
    return out


SHORT_SPUR = (3, 40, 5)   # a 30–400 m stretch (3–40 points) that returns to within 5 m: a dead-end stub


def _is_spur(k, d, long_min, near_m):
    """k points apart along the route, d metres apart on the ground."""
    lo, hi, near_short = SHORT_SPUR
    return (k > long_min and d < near_m) or (lo <= k <= hi and d < near_short)


def prune_spurs(pts, max_spur_m=6000, near_m=15, spans=None):
    """Remove out-and-back spurs and small detours (circular: the route is a loop).

    Wherever the route comes back to a point it already passed within `max_spur_m`
    along the route, everything in between is cut. Waypoints that snapped onto a
    parking lot or side road leave exactly this kind of spur — long ones, and short
    stubs that run a few dozen metres up a side road and straight back.
    `spans`, if given, collects (index, points removed) for each cut, in the original numbering."""
    removed = 0
    while True:
        n = len(pts)
        limit = min(int(max_spur_m / 10), n // 3)
        grid = {}
        for i, p in enumerate(pts):
            grid.setdefault((round(p[0] * 3000), round(p[1] * 3000)), []).append(i)
        best = None
        for i, p in enumerate(pts):
            c = (round(p[0] * 3000), round(p[1] * 3000))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in grid.get((c[0] + dx, c[1] + dy), []):
                        k = (j - i) % n
                        if k <= limit and _is_spur(k, haversine(pts[i], pts[j]), 40, near_m) and (best is None or k > best[1]):
                            best = (i, k)
        if best is None:
            return pts, removed
        i, k = best
        if i + k < n:   # cut in place, the start stays where it is
            if spans is not None:
                spans.append((i, k))
            pts = pts[:i + 1] + pts[i + k + 1:]
        else:           # the stretch wraps past the start: restart the loop at j
            keep = [(i + m) % n for m in range(k, n + 1)]
            pts = [pts[x] for x in keep]
        removed += k * 10


def prune_spurs_linear(pts, max_spur_m=4000, near_m=15, spans=None):
    """Same as prune_spurs for a one-way leg: cut any stretch that leaves the road and comes back."""
    removed = 0
    while True:
        limit = int(max_spur_m / 10)
        grid = {}
        for i, p in enumerate(pts):
            grid.setdefault((round(p[0] * 3000), round(p[1] * 3000)), []).append(i)
        best = None
        for i, p in enumerate(pts):
            c = (round(p[0] * 3000), round(p[1] * 3000))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in grid.get((c[0] + dx, c[1] + dy), []):
                        k = j - i
                        if k <= limit and _is_spur(k, haversine(pts[i], pts[j]), 20, near_m) and (best is None or k > best[1]):
                            best = (i, k)
        if best is None:
            return pts, removed
        i, k = best
        if spans is not None:
            spans.append((i, k))
        pts = pts[:i + 1] + pts[i + k + 1:]
        removed += k * 10


def _turn(a, b, c):
    """Signed turn in degrees at b (flat-earth, fine over 10 m)."""
    k = math.cos(math.radians(b[0]))
    t1 = math.atan2(b[0] - a[0], (b[1] - a[1]) * k)
    t2 = math.atan2(c[0] - b[0], (c[1] - b[1]) * k)
    return (math.degrees(t2 - t1) + 540) % 360 - 180


def _jogs(pts, min_turn):
    out = []
    for i in range(2, len(pts) - 3):
        a, b = _turn(*pts[i - 1:i + 2]), _turn(*pts[i:i + 3])
        if a * b < 0 and min(abs(a), abs(b)) > min_turn:
            out.append(i)
    return out


def fair_jogs(pts, min_turn=8.0, reach=3, rounds=20):
    """Smooth sideways jogs: opposite turns of more than `min_turn` degrees on consecutive 10 m segments.

    Real roads don't zig-zag like that within 20 m; it is where a cut spur's way in and way out met a few
    metres apart, or where BRouter stepped across a junction. The points around each jog are relaxed
    toward their neighbours (lat/lon only; elevation stays as it was), then the line is resampled to
    10 m — what the app draws — and checked again. Returns (points at 10 m, jogs fixed)."""
    pts = resample(list(pts), 10.0)
    fixed = 0
    for _ in range(rounds):
        jogs = _jogs(pts, min_turn)
        if not jogs:
            break
        for i in jogs:
            lo, hi = max(1, i - reach), min(len(pts) - 2, i + reach + 1)
            for _ in range(4):
                for j in range(lo, hi + 1):
                    a, b, c = pts[j - 1], pts[j], pts[j + 1]
                    pts[j] = ((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) + tuple(b[2:])
        fixed += len(jogs)
        pts = resample(pts, 10.0)
    return pts, fixed


def seam_bend(pts, before, after, radius, on):
    """[kigali treatment, 25 Dec 2026] A lap whose line lies in a sharp corner meets itself there at an angle on every lap. The road `before` m ahead of the line and `after` m past it are drawn on
    to where they cross, that corner gets one arc of `radius` m, and the line lies `on` m past the arc, on the straight."""
    la0, lo0 = pts[0][:2]; ky = 111195.; kx = ky * math.cos(math.radians(la0)); q = [((p[1] - lo0) * kx, (p[0] - la0) * ky) for p in pts]; D = [0.]
    for a, b in zip(q, q[1:]): D.append(D[-1] + math.dist(a, b))
    def at(s): i = max(1, next((i for i, d in enumerate(D) if d >= s), len(D) - 1)); k = (s - D[i - 1]) / (D[i] - D[i - 1] or 1); return tuple(a + (b - a) * k for a, b in zip(q[i - 1], q[i]))
    def way(s): a, b = at(s - 6), at(s + 6); l = math.dist(a, b); return (b[0] - a[0]) / l, (b[1] - a[1]) / l
    A, u, B, v = at(D[-1] - before), way(D[-1] - before), at(after), way(after); c = u[0] * v[1] - u[1] * v[0]; t = ((B[0] - A[0]) * v[1] - (B[1] - A[1]) * v[0]) / c; X = (A[0] + u[0] * t, A[1] + u[1] * t)
    turn = math.atan2(c, u[0] * v[0] + u[1] * v[1]); T = radius * math.tan(abs(turn) / 2); sg = 1 if turn > 0 else -1; O = (X[0] - u[0] * T - u[1] * radius * sg, X[1] - u[1] * T + u[0] * radius * sg); a0 = math.atan2(X[1] - u[1] * T - O[1], X[0] - u[0] * T - O[0])
    arc = [(O[0] + radius * math.cos(a0 + turn * k / 12), O[1] + radius * math.sin(a0 + turn * k / 12)) for k in range(13)]; S = (X[0] + v[0] * (T + on), X[1] + v[1] * (T + on))
    new = [S] + [p for p, d in zip(q, D) if after <= d <= D[-1] - before] + arc + [S]; print(f'the line moves {math.hypot(*S):.1f} m; the bend turns {math.degrees(turn):.0f} degrees, {t:.0f} m on'); return [(la0 + y / ky, lo0 + x / kx) for x, y in new]


def _window(vals, w, fn):
    n = len(vals)
    return [fn(vals[max(0, i - w):min(n, i + w + 1)]) for i in range(n)]


def limit_grade(eles, max_pct, span_m=50, step=10, rounds=600):
    """Ease any stretch steeper than max_pct over span_m: a z14 elevation model on a road cut into a
    mountainside (hairpins, gorge ledges) reads 20–25 % in places where the real road is 10–12 %.
    Only the over-steep stretches are averaged, a little each round, so the rest of the profile
    (and the summits) stay where the terrain puts them."""
    e = list(eles)
    k = max(1, span_m // step)
    lim = max_pct / 100 * span_m
    for _ in range(rounds):
        hot = [i for i in range(len(e) - k) if abs(e[i + k] - e[i]) > lim]
        if not hot:
            break
        touch = set()
        for i in hot:
            touch.update(range(max(1, i - k), min(len(e) - 1, i + 2 * k + 1)))
        prev = e[:]
        for j in touch:
            e[j] = (prev[j - 1] + prev[j] + prev[j + 1]) / 3
    return e


def road_profile(eles, bridge_m=400, cliff_m=200, smooth_m=60, step=10, max_grade=None, gauss_m=0, flat_end_m=0):
    """Turn raw terrain samples into a rideable road profile.

    A 30 m elevation model doesn't know about bridges or cliff-cut roads: at Bixby Bridge it
    follows the canyon floor 80 m below the deck, and on a hairpin it picks up the cliff face.
    An 'opening' (min then max) shaves spikes narrower than cliff_m; a 'closing' (max then min)
    fills dips narrower than bridge_m — exactly where bridges are. Then a light smoothing."""
    c = cliff_m // step // 2
    b = bridge_m // step // 2
    # hold the ends level beyond the track, so the start of a climb isn't read as a dip to fill
    # (nor a summit finish as a spike to shave)
    pad = 2 * (b + c) + 1
    eles = [eles[0]] * pad + list(eles) + [eles[-1]] * pad
    e = _window(_window(eles, c, min), c, max)
    e = _window(_window(e, b, max), b, min)
    s = max(1, smooth_m // step // 2)
    e = _window(e, s, lambda v: sum(v) / len(v))[pad:-pad]
    # [colombia, 13 Dec] gauss_m: a light Gaussian after the window (the elevation model's 100 m spikes on a hairpin cut, as KM18's
    # σ 90 m: the climb keeps its ramps, the stutter goes); 0 (the default) leaves every other route as it was
    if gauss_m:
        sg = gauss_m / step
        r = int(3 * sg) + 1
        w = [math.exp(-0.5 * (i / sg) ** 2) for i in range(-r, r + 1)]
        ep = [e[0]] * r + list(e) + [e[-1]] * r
        tw = sum(w)
        e = [sum(w[q] * ep[i + q] for q in range(len(w))) / tw for i in range(len(e))]
    e = limit_grade(e, max_grade, step=step) if max_grade else e
    # [colombia, 13 Dec] flat_end_m: the last metres held level (a one-way climb's last sample is a fraction of a step, and its
    # rise over it read as a 20 %+ grade in build_routes.mjs's check); 0 (the default) leaves every other route as it was
    if flat_end_m:
        k = max(1, flat_end_m // step)
        e = list(e[:-k]) + [e[-k - 1]] * k
    return e


def profile_from_gpx(pts, gpx_path, close_m=200, sigma_m=90, step=10):
    """[km18 feel, 13 Dec] The road's heights from a recorded GPX (the owner's ride or Strava route) in place of the
    terrain model: each of our points takes the height of the nearest spot on the recorded line (walked forward, so a
    hairpin never jumps to the other leg), dips narrower than close_m are filled (a 'closing'), then a light Gaussian
    (sigma_m). No grade cap: the recorded climb keeps its own ramps. Only heights change: the line, and so the road's
    surfaces, paint and everything placed by metre, stay where they are."""
    path = gpx_path if os.path.isabs(gpx_path) else os.path.join(ROOT, gpx_path)
    rec = [(float(a), float(b), float(e)) for a, b, e in
           re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"[^>]*>\s*<ele>([-\d.]+)', open(path).read())]
    lat0 = rec[0][0]
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110574
    R = [(lon * kx, lat * ky) for lat, lon, _ in rec]
    P = [(lon * kx, lat * ky) for lat, lon in pts]
    out, j = [], 0
    for g in P:
        best = None
        for k in range(max(0, j - 50), min(len(R) - 1, j + 400)):
            (ax, ay), (bx, by) = R[k], R[k + 1]
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy or 1e-9
            t = max(0.0, min(1.0, ((g[0] - ax) * vx + (g[1] - ay) * vy) / l2))
            d = math.hypot(g[0] - ax - t * vx, g[1] - ay - t * vy)
            if best is None or d < best[0]:
                best = (d, k, t)
        _, j, t = best
        out.append(rec[j][2] + t * (rec[j + 1][2] - rec[j][2]))
    if close_m:
        b = max(1, close_m // step // 2)
        pad = [out[0]] * (2 * b + 1) + out + [out[-1]] * (2 * b + 1)
        out = _window(_window(pad, b, max), b, min)[2 * b + 1:-(2 * b + 1)]
    if sigma_m:
        s = sigma_m / step
        r = int(3 * s) + 1
        w = [math.exp(-0.5 * (i / s) ** 2) for i in range(-r, r + 1)]
        pad = [out[0]] * r + out + [out[-1]] * r
        tw = sum(w)
        out = [sum(w[q] * pad[i + q] for q in range(len(w))) / tw for i in range(len(out))]
    return out


def write_gpx(key, park, pts, eles, oab):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'{key}.gpx'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<gpx version="1.1" creator="bikefree" xmlns="http://www.topografix.com/GPX/1/1">\n')
        f.write(f'  <metadata><name>{escape(park["name"])}</name><desc>{escape(park["park"])}.{" Out and back." if oab else ""} Routed with BRouter on '
                'OpenStreetMap data (© OpenStreetMap contributors, ODbL); elevation from AWS Terrain Tiles.</desc></metadata>\n')
        # (code review P1: what the line was built from — the BRouter answer and DEM tiles in tools/.cache)
        prov = provenance.block(__file__, ['BRouter (brouter.de) on OpenStreetMap, live at fetch time (ODbL)', dem.SOURCE], map_id=f'park-{key}')
        f.write(f'  <!-- bikefree-provenance {json.dumps(prov, separators=(",", ":")).replace("--", "- -")} -->\n')
        f.write(f'  <trk><name>{escape(park["name"])}</name><trkseg>\n')
        for (lat, lon), e in zip(pts, eles):
            f.write(f'    <trkpt lat="{lat:.6f}" lon="{lon:.6f}"><ele>{e:.1f}</ele></trkpt>\n')
        f.write('  </trkseg></trk>\n</gpx>\n')


# Scene fields that are distances along the outbound route (metres)
SCENE_DISTANCE_KEYS = ('atM', 'fromM', 'toM', 'positionM')


def prune_existing(key):
    """Prune spurs and smooth jogs in an already-built GPX without re-routing (no network).

    Keeps the points and elevations as they are, cuts each spur, and moves the scene's
    distance-based placements (signs, lookouts, roadside rails, preview) that lie after a cut."""
    import re
    park = PARKS[key]
    oab = park.get('out_and_back', False)
    path = os.path.join(OUT, f'{key}.gpx')
    text = open(path).read()
    rows = [(float(a), float(b), float(c)) for a, b, c in
            re.findall(r'<trkpt lat="([^"]+)" lon="([^"]+)"><ele>([^<]+)</ele></trkpt>', text)]
    half = (len(rows) + 1) // 2 if oab else len(rows)
    pts = resample(rows[:half], 10.0)   # the app works on exact 10 m steps: fair the same polyline it draws
    spans = []
    pts, removed = (prune_spurs_linear if oab else prune_spurs)(pts, spans=spans)
    pts, jogs = fair_jogs(pts)
    if not spans and not jogs:
        print(f'{key}: no spurs or jogs')
        return []
    # cuts in original distances: each cut removes k points (k × 10 m) after point i of the leg as it was then
    cuts, offset = [], []
    for i, k in spans:
        start = i
        for (pi, pk) in offset:          # map back to the original numbering
            if start > pi:
                start += pk
        offset.append((start, k))
        cuts.append((start * 10.0, k * 10.0))
    eles = [p[2] for p in pts]
    pts = [(p[0], p[1]) for p in pts]
    if oab:
        pts, eles = pts + pts[-2::-1], eles + eles[-2::-1]
    if jogs:
        print(f'{key}: smoothed {jogs} sideways jog(s)')
    write_gpx(key, park, pts, eles, oab)
    scene_path = os.path.join(ROOT, 'routes', 'scenes', f'{key}.json')
    if cuts and os.path.exists(scene_path):   # only cuts move distances
        scene = json.load(open(scene_path))
        def shift(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in SCENE_DISTANCE_KEYS and isinstance(v, (int, float)):
                        # past a cut: move back by its length; on a cut (on the stub itself): move to the junction
                        o[k] = round(v - sum(min(length, v - at) for at, length in cuts if v > at), 1)
                    else:
                        shift(v)
            elif isinstance(o, list):
                for v in o:
                    shift(v)
        shift(scene)
        with open(scene_path, 'w') as f:
            f.write(json.dumps(scene, indent=2, ensure_ascii=False) + '\n')
    for at, length in cuts:
        print(f'{key}: cut a {length:.0f} m spur at {at/1000:.2f} km')
    return cuts


def build(key):
    provenance.reset()   # (this route's own inputs only)
    park = PARKS[key]
    oab = park.get('out_and_back', False)
    one = park.get('one_way', False)
    raw = route_legs(key, park) if park.get('legs') else route(key, park)
    pts = resample(raw, 10.0)
    if one:
        pts, removed = prune_spurs_linear(pts) if not park.get('keepLoops') and not any(l['by'] in ('street', 'line') for l in park.get('legs', [])) else (pts, 0)   # (a street race comes back along the same boulevard)
        pts, _ = fair_jogs(pts, min_turn=park.get('jogDeg', 8.0))   # ([spain] jogDeg: Sa Calobra's S-bends are real)
        pts = resample(pts, 10.0)
        print(f'{key}: pruned {removed/1000:.1f} km of spurs')
    elif oab:
        pts, removed = prune_spurs_linear(pts)
        pts, _ = fair_jogs(pts)
        # a waypoint that snapped onto a parking loop at either end leaves a dead-end stub: trim back to the road
        pts = resample(pts, 10.0)
        print(f'{key}: pruned {removed/1000:.1f} km of spurs')
        one_way = sum(haversine(a, b) for a, b in zip(pts, pts[1:]))
        # there and back: the same points in reverse (the turnaround point once)
        pts = pts + pts[-2::-1]
    else:
        pts, removed = prune_spurs(pts) if not any(l['by'] in ('street', 'line') for l in park.get('legs', [])) else (pts, 0)   # ([spain] Madrid's lap goes up and back down its avenues)
        pts, _ = fair_jogs(pts)
        if haversine(pts[0], pts[-1]) > 0.5:
            pts.append(pts[0])
        if park.get('seamBend'): pts = seam_bend(pts, **park['seamBend'])
        pts = resample(pts, 10.0)
        print(f'{key}: pruned {removed/1000:.1f} km of spurs')
    total = sum(haversine(a, b) for a, b in zip(pts, pts[1:]))
    gap = haversine(pts[0], pts[-1])
    # ([italy] routing.nudge [[lat, lon, lat2, lon2], …]: single points moved — a hairpin the map draws with one corner)
    for la, lo, la2, lo2 in park.get('nudge', []):
        k = min(range(len(pts)), key=lambda i: (pts[i][0] - la) ** 2 + (pts[i][1] - lo) ** 2)
        assert abs(pts[k][0] - la) + abs(pts[k][1] - lo) < 8e-5, f'{key}: nudge finds no point at {la}, {lo}'
        pts[k] = (la2, lo2)
    if one and park.get('ele_line'):
        # [venice, 24 Dec 2026] an invented road: its heights given [[m, ele], …], no survey read
        K = park['ele_line']; eles = []; j = 0
        for m in (i * 10 for i in range(len(pts))):
            while j < len(K) - 2 and K[j + 1][0] < m: j += 1
            (a, x), (b, y) = K[j], K[j + 1]; eles.append(x + (y - x) * max(0, min(1, (m - a) / (b - a))))
    elif one and park.get('ele_gpx'):
        # [km18 feel, 13 Dec] heights from a recorded GPX (routing.ele_gpx, routing.ele_opts)
        eles = profile_from_gpx(pts, park['ele_gpx'], **park.get('ele_opts', {}))
    elif one:
        ground = dem.bare_sampler(pts, park['bareEarthM'], spots=park.get('spotHeights'), river=park.get('walledRiver')) if park.get('bareEarthM') else elevation
        eles = road_profile([max(park.get('min_ele', -1e9), ground(lat, lon)) for lat, lon in pts], **park.get('profile_opts', {}))
        for a, b in park.get('ele_ramps', []):   # [spain] one even grade from a to b (metres): Sa Calobra's knot, which the 30 m model can't tell from the bridge it passes under
            i0, i1 = a // 10, b // 10; y0, y1 = eles[i0], eles[i1]
            for i in range(i0, i1 + 1): eles[i] = y0 + (y1 - y0) * (i - i0) / (i1 - i0)
            src = list(eles)
            for j in (i0, i1):
                for i in range(j - 10, j + 11): eles[i] = sum(src[i + o] * (6 - abs(o)) for o in range(-5, 6)) / 36
        for K in park.get('ele_fix', []):   # [japan] a bridge's deck and its ramps given [[m, ele], …] (the model has the strait below it); eases out of the model's heights over 60 m at either end
            src = list(eles)
            for i in range(max(0, K[0][0] // 10 - 6), min(len(eles), K[-1][0] // 10 + 7)):
                m = i * 10; m2 = max(K[0][0], min(K[-1][0], m))
                x = next(y0 + (y1 - y0) * (m2 - m0) / (m1 - m0) for (m0, y0), (m1, y1) in zip(K, K[1:]) if m2 <= m1)
                w = max(0, min(1, 1 + min(m - K[0][0], K[-1][0] - m) / 60)); src[i] = x * w + eles[i] * (1 - w)
            lo, hi = max(0, K[0][0] // 10 - 12), min(len(eles), K[-1][0] // 10 + 13)
            for i in range(lo, hi): eles[i] = sum(src[max(0, min(len(src) - 1, i + o))] * (9 - abs(o)) for o in range(-8, 9)) / 81
        if park.get('ele_lead'):   # [peru-bolivia] a gorge road's first metres given [[m, ele], …] (the model puts the river's bank 20 m up and down); eases into the model's over 500 m
            K = park['ele_lead']; mL = K[-1][0]
            for i in range(len(eles)):
                m = i * 10
                if m > mL + 500: break
                x = K[-1][1]
                for (a, p), (b, q) in zip(K, K[1:]):
                    if m <= b: x = p + (q - p) * max(0, (m - a) / (b - a)); break
                w = max(0, min(1, (m - mL) / 500)); w = w * w * (3 - 2 * w); eles[i] = x * (1 - w) + eles[i] * w
        if any(l['by'] == 'street' for l in park.get('legs') or []):   # [france] an avenue ridden both ways: its two carriageways at one height
            for _ in range(3):
                e2 = list(eles)
                for i, q in enumerate(pts):
                    d, k = min(((haversine(q, pts[j]), j) for j in range(len(pts)) if abs(i - j) > 25 and abs(q[0] - pts[j][0]) < 2.2e-4 and abs(q[1] - pts[j][1]) < 3.3e-4), default=(99, 0))
                    if d < 24: e2[i] = (eles[i] + eles[k]) / 2
                eles = [sum(e2[max(0, min(len(e2) - 1, i + o))] * w for o, w in zip(range(-4, 5), (1, 2, 3, 4, 5, 4, 3, 2, 1))) / 25 for i in range(len(e2))]
    elif oab:
        # road profile on the outbound leg, mirrored for the way back (both legs identical)
        half = (len(pts) + 1) // 2
        out = road_profile([max(park.get('min_ele', -1e9), elevation(lat, lon)) for lat, lon in pts[:half]], **park.get('profile_opts', {}))
        if park.get('ele_knots'):   # [peru-bolivia] heights given [[m, ele], …] (a salt flat the model ripples by 2 m)
            K = park['ele_knots']
            def at(m):
                for (a, x), (b, y) in zip(K, K[1:]):
                    if m <= b: q = max(0, min(1, (m - a) / (b - a))); return x + (y - x) * q * q * (3 - 2 * q)
                return K[-1][1]
            out = [at(i * 10) for i in range(half)]
        eles = out + out[-2::-1]
    elif park.get('lap_loop') and park.get('profile_opts'):
        # [spain, 16 Dec 2026] a city lap (Madrid): the bare-earth ground at surveyed heights, the road's profile taken round the join
        ground = dem.bare_sampler(pts, park['bareEarthM'], spots=park.get('spotHeights')) if park.get('bareEarthM') else elevation
        raw_e = [max(park.get('min_ele', -1e9), ground(lat, lon)) for lat, lon in pts[:-1]]; n = len(raw_e)
        e3 = road_profile(raw_e * 3, **park['profile_opts'])[n:2 * n]
        for _ in range(3):   # the two carriageways of an avenue at one height
            e2 = list(e3)
            for i in range(n):
                d, k = min(((haversine(pts[i], pts[j]), j) for j in range(n) if min(abs(i - j), n - abs(i - j)) > 25 and abs(pts[i][0] - pts[j][0]) < 4e-4 and abs(pts[i][1] - pts[j][1]) < 5e-4), default=(99, 0))
                if d < 40: e2[i] = (e3[i] + e3[k]) / 2
            e3 = [sum(e2[(i + o) % n] * w for o, w in zip(range(-4, 5), (1, 2, 3, 4, 5, 4, 3, 2, 1))) / 25 for i in range(n)]
        eles = e3 + e3[:1]
    elif park.get('ele_ring'):
        # [monaco, 27 Dec 2026] a whole lap's heights given [[m, ele], …], no survey read (it has a city's houses in it); the last point is the first again
        K = park['ele_ring']; end = sum(haversine(p, q) for p, q in zip(pts, pts[1:])); D = 0.0; eles = []
        for i, p in enumerate(pts):
            D += haversine(pts[i - 1], p) if i else 0.0; m = min(D, end) * K[-1][0] / end; j = max(0, min(len(K) - 2, next((k for k, q in enumerate(K) if q[0] >= m), len(K) - 1) - 1)); (c, x), (d, y) = K[j], K[j + 1]; eles.append(x + (y - x) * max(0, min(1, (m - c) / (d - c))))
        eles[-1] = eles[0]
    else:
        eles = [max(park.get('min_ele', -1e9), elevation(lat, lon)) for lat, lon in pts]
    if not one and not oab:      # [kigali treatment, 25 Dec 2026] a lap's heights given over a stretch [[m, ele], …], eased out of the model's over 60 m at either end (as above for one-way roads)
        for K in park.get('ele_lap', []):
            for i in range(max(0, K[0][0] // 10 - 6), min(len(eles), K[-1][0] // 10 + 7)):
                m = i * 10; m2 = max(K[0][0], min(K[-1][0], m)); x = next(y0 + (y1 - y0) * (m2 - m0) / (m1 - m0) for (m0, y0), (m1, y1) in zip(K, K[1:]) if m2 <= m1); w = max(0, min(1, 1 + min(m - K[0][0], K[-1][0] - m) / 60)); eles[i] = x * w + eles[i] * (1 - w)
            lo, hi = max(0, K[0][0] // 10 - 12), min(len(eles), K[-1][0] // 10 + 13); src = list(eles)
            for i in range(lo, hi): eles[i] = sum(src[max(0, min(len(src) - 1, i + o))] * (9 - abs(o)) for o in range(-8, 9)) / 81
    ascent = 0.0
    # light smoothing for the ascent estimate only
    sm = [sum(eles[max(0, i - 4):i + 5]) / len(eles[max(0, i - 4):i + 5]) for i in range(len(eles))]
    for a, b in zip(sm, sm[1:]):
        if b > a:
            ascent += b - a
    # Out-and-back spurs: two points far apart along the route but close on the ground.
    spurs = 0
    grid = {}
    for i, (lat, lon) in enumerate(pts):
        grid.setdefault((round(lat * 2000), round(lon * 2000)), []).append(i)
    half = (len(pts) + 1) // 2 if oab else len(pts)   # check only the outbound leg of an out-and-back
    for i, (lat, lon) in enumerate(pts[:half]):
        cell = (round(lat * 2000), round(lon * 2000))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid.get((cell[0] + dx, cell[1] + dy), []):
                    if j >= half:
                        continue
                    sep = abs(i - j) * 10
                    sep = min(sep, total - sep)
                    if sep > 400 and haversine(pts[i], pts[j]) < 12:
                        spurs += 1
    lo, hi = park['expect_km']
    ok = lo <= (one_way if oab else total) / 1000 <= hi and (one or gap < 150) and (spurs == 0 or park.get('keepLoops') or any(l['by'] in ('street', 'line') for l in park.get('legs') or []))
    if oab:
        print(f'{key}: out and back, {one_way/1000:.1f} km ({one_way/1609.344:.1f} mi) each way')
    print(f'{key:11s} {total/1000:6.1f} km ({total/1609.344:5.1f} mi)  climb {ascent:6.0f} m ({ascent*3.28084:5.0f} ft)  '
          f'ele {min(eles):6.0f}–{max(eles):6.0f} m  gap {gap:5.1f} m  points {len(pts)}  overlap {spurs//2} pts  {"OK" if ok else "CHECK"}')
    for name, p in park['pois'].items():
        dmin = min(haversine(p, q) for q in pts)
        print(f'    passes {name:18s} within {dmin:5.0f} m')
    write_gpx(key, park, pts, eles, oab)
    out = {'id': key, 'name': park['name'], 'park': park['park'], 'km': round(total / 1000, 1),
           'climbM': round(ascent), 'file': f'routes/parks/{key}.gpx', 'ok': ok}
    if oab:
        out['outAndBack'] = True
    if one:
        out['oneWay'] = True
    return out


if __name__ == '__main__':
    if '--prune-existing' in sys.argv:
        # offline: cut spurs from the GPX files already in routes/parks/ (no routing, no elevation download)
        for key in [k for k in sys.argv[1:] if not k.startswith('--')] or list(PARKS):
            prune_existing(key)
        sys.exit(0)
    keys = sys.argv[1:] or list(PARKS)
    results = {r['id']: {k: v for k, v in r.items() if k != 'ok'} for r in (build(k) for k in keys)}
    # merge into index.json, in the order routes are listed above
    path = os.path.join(OUT, 'index.json')
    old = {r['id']: r for r in json.load(open(path))} if os.path.exists(path) else {}
    old.update(results)
    json.dump([old[k] for k in PARKS if k in old], open(path, 'w'), indent=2)
