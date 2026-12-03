#!/usr/bin/env python3
"""Osnabrück: the user's run of 1 Dec 2026 as a lollipop lap (user, 2 Dec 2026 — "a bike ride through the city with
roads blocked off … a true loop … two lollipops on the ends: one at the lake, the other at the Schoeller factory").

The run (tools/osnabrueck/run.gpx, 833 points) is already three pieces:

  1. a loop round Rubbenbruchsee, from J1 back to J1                     (points 14–144)
  2. the stick east through the Westerberg, the Altstadt and Schinkel   (points 144–740)
  3. a loop round the Felix Schoeller works, from J2 back to J2         (points 740–832)

The lap starts and finishes at J1: the lake loop, the stick east, the east loop, then the stick back west. Each piece
is matched to OpenStreetMap through BRouter (waypoints every ~WP_M metres along the run, cached in tools/.cache), so
the line follows the real streets and paths; the run's GPS noise goes (its 300 m lead-in from its own start too).

The lap's last piece retraces the stick: the catalog's "retrace" field (js/routes.js) builds the road and scenery up
to the end of the east loop only and maps the way back onto the stick (the rider in the other lane).

  python3 tools/build_osnabrueck.py               → tools/osnabrueck/matched.gpx: the matched line (stage 1)
  python3 tools/build_city.py osnabrueck           → the city data, following that line street by street
  python3 tools/build_osnabrueck.py --from-city   → routes/parks/osnabrueck.gpx: the lap on the city line's samples (stage 2)
                                                    (+ tools/osnabrueck/lap.json: the catalog's retrace numbers)

Sources: BRouter (brouter.de) on OpenStreetMap (ODbL); AWS Terrain Tiles for the elevation.
"""
import json, math, os, re, sys, urllib.parse
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_park_routes as bpr  # noqa: E402
from citylib import provenance  # noqa: E402

KEY = 'osnabrueck'
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, 'osnabrueck', 'run.gpx')
PIECES = {'lake': (14, 144), 'stick': (144, 740), 'east': (740, 832)}
WP_M = 220            # a waypoint every this many metres of the run
MAX_DEV_M = 30        # the matched line must stay this close to the run
PROFILES = ('trekking', 'shortest', 'hiking-mountain')
# (user, 2 Dec: "Modify to go past the Dom too") off the run on purpose: run points SKIP replaced by VIA — from the
#  Marktplatz on east into the Domhof, past the Dom's west front and the Theater, back onto the run on its way south
DETOURS = {'stick': [{'skip': (360, 370), 'via': [(52.27772, 8.04418), (52.27697, 8.04460), (52.27702, 8.04530), (52.27651, 8.04541)]},
                     # (user, 3 Dec: "Ride past the front please") off the Hase path at the Konrad-Adenauer-Ring, up
                     #  Heinrich-Heine-Straße and the Rad-Boulevard onto Theodor-Heuss-Platz, along the forecourt
                     #  walk before the Hauptbahnhof's entrance, and down the Bruchstraße cycle path to the river
                     #  path before the rail underpass (up one street, down another 60–80 m east: no doubling back)
                     #  (BRouter won't cross the forecourt — a pedestrian and bus square — so the line is drawn
                     #   through the vias as given, 'direct'; build_city's follow leg then routes it on the square's
                     #   ways; tools/city/osnabrueck.json "via" pins it there)
                     {'skip': (520, 529), 'direct': True,
                      'via': [(52.27224, 8.05812), (52.27245, 8.05881), (52.27257, 8.05969), (52.27267, 8.05999), (52.27229, 8.05987), (52.27205, 8.05971), (52.27150, 8.05935)]}],
           # [osn-v2f] (owner, 3 Dec: "a detour through the Schoeller campus … past the tower and the flags … along the
           #  outside of the mill"; an event day, so the works roads are ridden) off Burg Gretesch (K 18) at the works'
           #  main gate (OSM way 131923363, by the gatehouse 131923370), across the gate forecourt, down the lane through
           #  the Schoeller lawn (unmapped: the Esri / Wikimedia aerials; the lane in the Ministerpräsident's visit photo,
           #  felix-schoeller.com 2024), through the yard between the old stone block and the mill tower (the logo's
           #  windmill tower) under the chimney (node 3152695261), onto the works road along the mill's east front
           #  (way 131923375) and on down the long hall's east side (way 131923379) to its south yard, across the siding
           #  onto the path south of the works (way 396480715) where the loop went before. (The lane's vias are set 8 m
           #  west of its centre: the city line's fairing pulls this westward bump 8 m east, onto the lane.) Run points 760–784 (K 18
           #  south of the gate, 685 m) are replaced; no U-turn (right off the K 18, left turns down the mill's front)
           'east': [{'skip': (760, 784), 'direct': True,
                     'via': [(52.2762343, 8.1192819), (52.2761175, 8.1189589), (52.2759648, 8.1187974), (52.2755785, 8.1189736),
                             (52.2751922, 8.1191791), (52.2751114, 8.1194287), (52.2750934, 8.119781), (52.2751024, 8.1200747),
                             (52.2750126, 8.1201774), (52.2748239, 8.1205151), (52.2746622, 8.1206472), (52.2744646, 8.1206032),
                             (52.2741951, 8.120471), (52.2734315, 8.1203389), (52.2731082, 8.1202802), (52.2730363, 8.1202655),
                             (52.2729195, 8.1202361), (52.2727848, 8.1200893), (52.272641, 8.1201481), (52.2722458, 8.1203976),
                             (52.2719134, 8.1205591), (52.2717787, 8.1205738), (52.271617, 8.1206179), (52.2714373, 8.1206325),
                             (52.2712756, 8.1206536)]}]}
#  (the Domhof before the Dom's west towers, Kleine Domsfreiheit along its south flank, Schwedenstraße past the
#   Theater's east side, onto the run again at Nikolaiort)


def run_points():
    s = open(RUN).read()
    return [(float(a), float(b)) for a, b in re.findall(r'lat="([\d.]+)" lon="([\d.]+)"', s)]


def brouter(tag, wps, profile):
    ll = '|'.join(f'{lon:.6f},{lat:.6f}' for lat, lon in wps)
    url = 'https://brouter.de/brouter?' + urllib.parse.urlencode({'lonlats': ll, 'profile': profile, 'alternativeidx': 0, 'format': 'geojson'}, safe='|,')
    cache = os.path.join(bpr.CACHE, f'brouter-{KEY}-{tag}-{profile}.json')
    os.makedirs(bpr.CACHE, exist_ok=True)
    if os.path.exists(cache) and json.load(open(cache)).get('_url') == url:
        data = json.load(open(cache))
    else:
        data = json.loads(bpr.http_get(url)); data['_url'] = url
        open(cache, 'w').write(json.dumps(data))
    return [(c[1], c[0]) for c in data['features'][0]['geometry']['coordinates']]


def seg_dist(p, a, b):
    """metres from p to the segment a–b (local flat frame)."""
    ky, kx = 111320.0, 111320.0 * math.cos(math.radians(p[0]))
    ax, ay, bx, by, px_, py = a[1] * kx, a[0] * ky, b[1] * kx, b[0] * ky, p[1] * kx, p[0] * ky
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px_ - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(ax + t * dx - px_, ay + t * dy - py)


def max_dev(line, ref):
    """the farthest any point of `line` is from the polyline `ref` (metres)."""
    return max(min(seg_dist(p, a, b) for a, b in zip(ref, ref[1:])) for p in line)


def waypoints(run, i0, i1, detours=()):
    """[(lat, lon, forced)] every ~WP_M m along the run; a detour's skipped points dropped and its vias put in
    (forced: the legs to and from them are off the run by design, not checked against it)."""
    out, acc = [(*run[i0], False)], 0.0
    for i in range(i0 + 1, i1 + 1):
        acc += bpr.haversine(run[i - 1], run[i])
        d = next((d for d in detours if d['skip'][0] <= i <= d['skip'][1]), None)
        if d:   # (the run's own waypoint grid kept either side: the matching elsewhere doesn't move)
            if i == d['skip'][0]: out += [(la, lo, 'direct' if d.get('direct') else True) for la, lo in d['via']]
            if acc >= WP_M: acc = 0.0
            continue
        if acc >= WP_M or i == i1 or any(i == d['skip'][0] - 1 or i == d['skip'][1] + 1 for d in detours):
            out.append((*run[i], False))
            if acc >= WP_M: acc = 0.0
    return out


def match(run, name, i0, i1):
    """the piece, matched leg by leg: each leg with the first profile that stays within MAX_DEV_M of the run."""
    wps = waypoints(run, i0, i1, DETOURS.get(name, ()))
    ref = run[i0:i1 + 1]
    line, worst = [], 0.0
    for k in range(len(wps) - 1):
        best = None
        forced = wps[k][2] or wps[k + 1][2]
        if wps[k][2] == 'direct' and wps[k + 1][2] == 'direct':   # (a drawn detour: the straight leg, every ~3 m)
            a, b = wps[k][:2], wps[k + 1][:2]; n = max(1, int(bpr.haversine(a, b) / 3))
            leg = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)]
            line += leg if not line else leg[1:]
            continue
        for prof in (('shortest',) + PROFILES if forced else PROFILES):   # (a detour: the shortest way between its vias)
            leg = brouter(f'{name}-{k}', [w[:2] for w in wps[k:k + 2]], prof)
            dev = max_dev(leg, [w[:2] for w in wps[k:k + 2]]) if forced else max_dev(leg, ref)
            if best is None or dev < best[1]: best = (leg, dev, prof)
            if dev <= MAX_DEV_M: break
        leg, dev, prof = best
        worst = max(worst, dev)
        if dev > MAX_DEV_M: print(f'  {name} leg {k}: {dev:.0f} m off the run ({prof})')
        line += leg if not line else leg[1:]
    print(f'{name}: {len(wps) - 1} legs, worst {worst:.0f} m off the run')
    return line


def main():
    provenance.reset()
    run = run_points()
    lake = match(run, 'lake', *PIECES['lake'])
    stick = match(run, 'stick', *PIECES['stick'])
    east = match(run, 'east', *PIECES['east'])
    # (each piece's ends on its junction: the loops close on themselves, the stick runs between them)
    lake[-1] = lake[0]; stick[0] = lake[0]; stick[-1] = east[0]; east[-1] = east[0]
    lake, _ = bpr.fair_jogs(bpr.resample(lake, 10.0)); stick, _ = bpr.fair_jogs(bpr.resample(stick, 10.0)); east, _ = bpr.fair_jogs(bpr.resample(east, 10.0))
    out = bpr.resample(lake + stick[1:] + east[1:], 10.0)
    eles_out = bpr.road_profile([bpr.elevation(lat, lon) for lat, lon in out], smooth_m=60)
    # the way back: the stick again, reversed — the same points and heights (the retrace maps onto them exactly)
    n_lake, n_stick = len(bpr.resample(lake, 10.0)), len(bpr.resample(lake + stick[1:], 10.0))
    back = out[n_lake - 1:n_stick][::-1][1:]
    eles_back = eles_out[n_lake - 1:n_stick][::-1][1:]
    pts, eles = out + back, eles_out + eles_back
    L = lambda P: sum(bpr.haversine(a, b) for a, b in zip(P, P[1:]))
    turn_m, lake_m, stick_m = L(out), L(out[:n_lake]), L(out[n_lake - 1:n_stick])
    loop_m = turn_m - lake_m - stick_m
    park = {'name': 'Osnabrück', 'park': 'Osnabrück, Lower Saxony, Germany'}
    bpr.write_gpx(KEY, park, pts, eles, False)
    os.replace(os.path.join(bpr.OUT, f'{KEY}.gpx'), os.path.join(HERE, 'osnabrueck', 'matched.gpx'))   # (stage 1's line: what the city builder follows)
    print(f'lap {L(pts) / 1000:.2f} km · lake loop {lake_m:.0f} m · stick {stick_m:.0f} m · east loop {loop_m:.0f} m')
    print(f'catalog: "lapLoop": true, "retrace": {{ "turnM": {turn_m:.0f}, "loopM": {loop_m:.0f} }}  (gap at the finish {bpr.haversine(pts[0], pts[-1]):.1f} m)')
    json.dump({'turnM': round(turn_m), 'loopM': round(loop_m), 'lakeM': round(lake_m), 'stickM': round(stick_m)},
              open(os.path.join(HERE, 'osnabrueck', 'lap.json'), 'w'), indent=1)




def from_city():
    """Stage 2 (after tools/build_city.py osnabrueck): the app's lap from the city builder's line — the same line
    (it follows routes/parks/osnabrueck.gpx street by street, tools/city/osnabrueck.json "follow"), but on the city
    data's own samples and heights (its bridge decks interpolated), so the city data's route metres are the app's.
    The lap: the city line (lake loop, stick, east loop), then the stick again, reversed."""
    import re as _re
    src = os.path.join(bpr.CACHE, 'osnabrueck', 'city-line.gpx')
    P = [(float(a), float(b), float(c)) for a, b, c in _re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', open(src).read())]
    hv = lambda a, b: bpr.haversine(a[:2], b[:2])
    i1 = next(i for i in range(100, len(P)) if hv(P[i], P[0]) < 12)            # back at J1: the lake loop's end
    i1 = min(range(i1, min(len(P), i1 + 6)), key=lambda i: hv(P[i], P[0]))
    i2 = next(i for i in range(i1 + 500, len(P)) if hv(P[i], P[-1]) < 12)      # J2: the east loop's start
    i2 = min(range(i2, min(len(P), i2 + 6)), key=lambda i: hv(P[i], P[-1]))
    # (the lake loop closes exactly on J1 — at the height its own pass has there: the open line's first samples were
    #  pulled ~2 m under the DEM by the profile's end, and J1 taken whole from P[0] put a 2 m dip in the loop's end)
    out = P[:i1] + [(P[0][0], P[0][1], P[i1][2])] + P[i1 + 1:]
    out = out[:i2] + [P[-1]] + out[i2 + 1:]
    # (J2 is passed twice on the way out — where the east loop starts and where it closes — and the two passes must be
    #  one height there, or the junction planned on one covers the other: J2 at the stick's height either side of it,
    #  and each pass eased onto it over its last / first EASE2 samples)
    EASE2 = 6
    h2 = (out[i2 - 1][2] + out[i2 + 1][2]) / 2
    def ease(k, u): out[k] = (out[k][0], out[k][1], out[k][2] + (h2 - out[k][2]) * u)
    for j in range(EASE2 + 1):
        u = 1 - j / (EASE2 + 1)
        ease(i2 - j, u); ease(i2 + j, u); ease(len(out) - 1 - j, u)
    back = out[i1:i2 + 1][::-1][1:]                                              # J2 … J1 (J2 once, at the turn)
    lap = out + back
    # (the lap's turn at J1: the stick comes back heading north-west and the lake loop leaves heading south, beside
    #  the stick — a hairpin once a lap. Rounded: the last FIL samples of the lap and the first FIL of the next are
    #  one smooth curve round J1, a cubic from the stick to the lake loop that keeps both headings)
    FIL = 3
    a_, b_ = lap[-1 - FIL], lap[FIL]
    ky, kx = 111320.0, 111320.0 * math.cos(math.radians(a_[0]))
    def unit(p, q):
        dy, dx = (q[0] - p[0]) * ky, (q[1] - p[1]) * kx; L_ = math.hypot(dx, dy) or 1; return dy / L_, dx / L_
    ta, tb = unit(lap[-2 - FIL], a_), unit(b_, lap[FIL + 1])
    c1 = (a_[0] + ta[0] * 14 / ky, a_[1] + ta[1] * 14 / kx); c2 = (b_[0] - tb[0] * 14 / ky, b_[1] - tb[1] * 14 / kx)
    bez = lambda t: tuple((1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3 for P0, P1, P2, P3 in zip(a_[:2], c1, c2, b_[:2]))
    curve = [bez(j / 200) for j in range(201)]
    clen = sum(math.hypot((q[0] - p[0]) * ky, (q[1] - p[1]) * kx) for p, q in zip(curve, curve[1:]))
    # (resampled to 10 m steps: the lap's end and start share the curve — its first part ends the lap, the rest starts it)
    cum, acc = [0.0], 0.0
    for p, q in zip(curve, curve[1:]): acc += math.hypot((q[0] - p[0]) * ky, (q[1] - p[1]) * kx); cum.append(acc)
    def at(m):
        k = next((i for i in range(1, len(cum)) if cum[i] >= m), len(cum) - 1); f = (m - cum[k - 1]) / max(1e-9, cum[k] - cum[k - 1])
        return (curve[k - 1][0] + (curve[k][0] - curve[k - 1][0]) * f, curve[k - 1][1] + (curve[k][1] - curve[k - 1][1]) * f)
    n_ = max(2, round(clen / 10)); step = clen / n_
    arc = [at(j * step) for j in range(n_ + 1)]
    half = n_ // 2
    # (heights: the curve's first half runs along the stick, at the stick's height — the lap's first metres are drawn
    #  over the stick's own road there, and a straight ramp from the stick to the lake path put them 1.2 m under it:
    #  course QC road-buried at 0.00 km — then it eases down to the lake path, as the DEM falls towards the water)
    ea, eb = a_[2], b_[2]
    e_mid = lap[-1 - FIL + 1][2] if FIL >= 1 else ea   # (the stick beside the curve's middle)
    def arc_h(j):
        t = j / n_
        if t <= .5: return ea + (e_mid - ea) * (t / .5)
        u = (t - .5) / .5; u = u * u * (3 - 2 * u)
        return e_mid + (eb - e_mid) * u
    arc_e = [arc_h(j) for j in range(n_ + 1)]
    start = [(arc[j][0], arc[j][1], arc_e[j]) for j in range(half, n_ + 1)]      # the lap opens on the curve's second half…
    end = [(arc[j][0], arc[j][1], arc_e[j]) for j in range(1, half + 1)]          # …and ends on its first half (closed there)
    lap = start + lap[FIL + 1:-1 - FIL] + [a_] + end
    pts, eles = [p[:2] for p in lap], [p[2] for p in lap]
    # (and the lake path leaving it eases down from the stick's height over its first EASE samples: the curve's road
    #  overlaps the stick's for its first ~8 m, so it can't drop at once — the DEM falls 2 m in the 17 m between them)
    EASE = 6
    for k in range(1, EASE):
        u = k / EASE; u = u * u * (3 - 2 * u)
        eles[k] = max(eles[k], e_mid + (eles[EASE] - e_mid) * u)
    print(f'J1 rounded: a {clen:.0f} m curve, the lap starts and ends at its middle')
    park = {'name': 'Osnabrück', 'park': 'Osnabrück, Lower Saxony, Germany'}
    bpr.write_gpx(KEY, park, pts, eles, False)
    L = lambda Q: sum(bpr.haversine(a[:2], b[:2]) for a, b in zip(Q, Q[1:]))
    shift = len(start) - (FIL + 1)   # (the lap's samples moved by the rounded start: the turn moves with them)
    turn_m, loop_m = L(out) + shift * 10, L(out[i2:])
    print(f'lap {L(lap) / 1000:.2f} km · lake loop {L(out[:i1 + 1]):.0f} m · stick {L(out[i1:i2 + 1]):.0f} m · east loop {loop_m:.0f} m · gap {hv(lap[0], lap[-1]):.1f} m')
    json.dump({'turnM': round(turn_m), 'loopM': round(loop_m), 'lakeM': round(L(out[:i1 + 1])), 'stickM': round(L(out[i1:i2 + 1])), 'from': 'city line'},
              open(os.path.join(HERE, 'osnabrueck', 'lap.json'), 'w'), indent=1)


if __name__ == '__main__':
    from_city() if '--from-city' in sys.argv else main()
