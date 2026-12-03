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

  python3 tools/build_osnabrueck.py      → routes/parks/osnabrueck.gpx  (+ the retrace numbers for the catalog)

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
DETOURS = {'stick': [{'skip': (360, 370), 'via': [(52.27772, 8.04418), (52.27697, 8.04460), (52.27702, 8.04530), (52.27651, 8.04541)]}]}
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
            if i == d['skip'][0]: out += [(la, lo, True) for la, lo in d['via']]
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
    print(f'lap {L(pts) / 1000:.2f} km · lake loop {lake_m:.0f} m · stick {stick_m:.0f} m · east loop {loop_m:.0f} m')
    print(f'catalog: "lapLoop": true, "retrace": {{ "turnM": {turn_m:.0f}, "loopM": {loop_m:.0f} }}  (gap at the finish {bpr.haversine(pts[0], pts[-1]):.1f} m)')
    json.dump({'turnM': round(turn_m), 'loopM': round(loop_m), 'lakeM': round(lake_m), 'stickM': round(stick_m)},
              open(os.path.join(HERE, 'osnabrueck', 'lap.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
