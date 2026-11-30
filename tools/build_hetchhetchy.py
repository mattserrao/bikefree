#!/usr/bin/env python3
"""Hetch Hetchy: the loop round the reservoir (user, 30 Nov 2026 — "Single route around the reservoir and over the
dam"; chose an invented full loop, a single scenic route you can keep riding round).

No road or trail goes all the way round Hetch Hetchy: Hetch Hetchy Road ends at O'Shaughnessy Dam, and the
Rancheria Falls trail crosses the dam, goes through the tunnel and follows the north shore. So the loop is:

  1. the last ~1.2 km of Hetch Hetchy Road (paved), from where it swings out over the south shore, down to the dam
  2. across the dam's crest
  3. the real trail (BRouter, OpenStreetMap) through the tunnel and along the north shore past Tueeulala and
     Wapama Falls
  4. from just past Wapama Falls, an invented path ~55 m back from the shore (a contour round the reservoir's mask
     from the elevation model, which also gives the water): east along the north shore, round the head of the
     reservoir over the Tuolumne, and back west along the roadless south shore
  5. a short climb back up to the road where the lap began

  python3 tools/build_hetchhetchy.py      → routes/parks/hetchhetchy.gpx (a closed loop; the catalog rides it in laps)

Sources: BRouter (OpenStreetMap, ODbL) for the road and the trail; AWS Terrain Tiles for the elevation and the
reservoir (its hydro-flattened surface). Both cached (tools/.cache, ~/.cache/bikefree-dem).
"""
import json, math, os, sys, urllib.parse
import numpy as np
from scipy import ndimage
from skimage import measure

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_park_routes as bpr  # noqa: E402
from citylib import dem  # noqa: E402

KEY = 'hetchhetchy'
DAM_S = (37.94608, -119.78857)      # the road's end at the dam's south abutment (BRouter's last point)
DAM_N = (37.94772, -119.78792)      # the trail's start at the north abutment
LAP_AT = (37.94212, -119.78600)     # where the lap starts and ends: the road's swing out over the south shore
CREST_M = 1162.0                    # O'Shaughnessy Dam's crest (3,812 ft)
SWITCH_M = 4000                     # off the real trail onto the shore path: just past Wapama Falls
SHORE_OFFSET_M = 55                 # the invented path's distance back from the water
Z = 13                              # the elevation model for the reservoir mask (≈15 m)
LEVEL_M = 1153.0                    # the reservoir's level (the terrain grid's lakeLevels: the tiles have it at two levels)


def brouter(name, a, b, profile):
    url = 'https://brouter.de/brouter?' + urllib.parse.urlencode(
        {'lonlats': f'{a[1]:.5f},{a[0]:.5f}|{b[1]:.5f},{b[0]:.5f}', 'profile': profile, 'alternativeidx': 0, 'format': 'geojson'}, safe='|,')
    cache = os.path.join(bpr.CACHE, f'brouter-{KEY}-{name}.json')
    os.makedirs(bpr.CACHE, exist_ok=True)
    if os.path.exists(cache) and json.load(open(cache)).get('_url') == url:
        data = json.load(open(cache))
    else:
        data = json.loads(bpr.http_get(url)); data['_url'] = url
        open(cache, 'w').write(json.dumps(data))
    return [(c[1], c[0]) for c in data['features'][0]['geometry']['coordinates']]


def tile_of(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n


def reservoir_ring():
    """The reservoir from the elevation model (its flat surface, the connected part behind the dam), and a smooth
    contour SHORE_OFFSET_M back from it all round: [(lat, lon), …] (closed), plus the mask's own outline."""
    x0, y0 = map(int, tile_of(38.00, -119.86, Z)); x1, y1 = map(int, tile_of(37.86, -119.62, Z))
    rows = [np.hstack([dem.tile_heights(Z, i, j, headers=bpr.UA) for i in range(x0, x1 + 1)]) for j in range(y0, y1 + 1)]
    E = np.vstack(rows)
    n = 2 ** Z * 256
    def px(lat, lon):
        tx, ty = tile_of(lat, lon, Z); return tx * 256 - x0 * 256, ty * 256 - y0 * 256
    def ll(x, y):
        lon = (x0 * 256 + x) / n * 360 - 180; yy = (y0 * 256 + y) / n
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * yy)))), lon
    cell = 40075016.686 * math.cos(math.radians(37.95)) / n
    dx, _ = px(*DAM_S)
    water = (E < 1154.5) & (E > 1140) & (np.arange(E.shape[1])[None, :] > dx)   # (east of the dam: below it is the gorge)
    lab, _ = ndimage.label(water)
    sx, sy = px(37.952, -119.775)
    M = ndimage.binary_fill_holes(lab == lab[int(sy), int(sx)])
    dist = ndimage.gaussian_filter(ndimage.distance_transform_edt(~M) * cell, 3)
    ring = max(measure.find_contours(dist, SHORE_OFFSET_M), key=len)
    level = float(np.median(E[M]))
    print(f'reservoir: {M.sum() * cell * cell / 1e6:.2f} km², surface ~{level:.1f} m; shore path ring {len(ring)} points')
    return [ll(c, r) for r, c in ring], level


def nearest(pts, p):
    return min(range(len(pts)), key=lambda i: bpr.haversine(pts[i], p))


def main():
    road = brouter('road', (37.8862, -119.8423), (37.9462, -119.7887), 'trekking')
    trail = brouter('trail', DAM_N, (37.9549, -119.7105), 'hiking-mountain')
    ring, level = reservoir_ring()
    # 1. the road from the lap's start to the dam
    road = road[nearest(road, LAP_AT):]
    # 3. the trail to just past Wapama Falls
    cum, keep = 0.0, [trail[0]]
    for a, b in zip(trail, trail[1:]):
        cum += bpr.haversine(a, b); keep.append(b)
        if cum > SWITCH_M: break
    # 4. the shore path: from the ring point nearest the trail's end, on round the head and back along the south
    #    shore to the point nearest the lap's start (the ring runs east along the north shore with falling index)
    i0, n = nearest(ring, keep[-1]), len(ring)
    step = -1 if bpr.haversine(ring[(i0 - 20) % n], (37.95, -119.70)) < bpr.haversine(ring[(i0 + 20) % n], (37.95, -119.70)) else 1
    # walk the ring from there: past the head (its east end), then back west along the south shore; the lap's
    # end is the walked point nearest the lap's start (before the ring comes back round the dam to the north shore)
    walk = [(i0 + j * step) % n for j in range(n)]
    head = max(range(len(walk)), key=lambda j: ring[walk[j]][1])
    back = [j for j in range(head, len(walk)) if bpr.haversine(ring[walk[j]], DAM_N) > 150]
    back = back[:next((q for q in range(1, len(back)) if back[q] != back[q - 1] + 1), len(back))]   # (up to the dam)
    j1 = min(back, key=lambda j: bpr.haversine(ring[walk[j]], LAP_AT))
    shore = [ring[walk[j]] for j in range(j1 + 1)]
    # where the shore path comes back to the road (within 35 m of it, past the head) it joins it, and the lap
    # starts there: no shore path running alongside the road (two carves side by side)
    q = next((q for q in range(head, len(shore)) if min(bpr.haversine(shore[q], r) for r in road[::3]) < 35), None)
    if q is not None:
        k = nearest(road, shore[q]); shore = shore[:q]; road = road[k:]
        print(f'shore path meets the road {k} points in; the lap starts there')
    print(f'shore path ends {bpr.haversine(shore[-1], road[0]):.0f} m from the lap start')
    pts = road + [DAM_N] + keep[1:] + shore + [road[0]]
    pts = bpr.resample(pts, 10.0)
    if bpr.haversine(pts[0], pts[-1]) > 0.5: pts.append(pts[0])
    pts = bpr.resample(pts, 10.0)
    # a rideable line: the joins (road–dam–trail–shore) and BRouter's junction steps relaxed, a light smoothing
    # all round (cyclic: the lap's seam too), then any sideways jog left faired out
    pts = pts[:-1]
    held = {i for i, q in enumerate(pts) if bpr.haversine(q, DAM_N) < 60}   # (the dam's north end hugs the shore: kept, not cut across the water)
    for _ in range(6):
        n = len(pts)
        pts = [pts[i] if i in held else ((pts[i - 1][0] + 2 * pts[i][0] + pts[(i + 1) % n][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[(i + 1) % n][1]) / 4) for i in range(n)]
    # the turn onto the dam (a right angle at its south end): a ~20 m radius, not a corner
    near = [i for i, q in enumerate(pts) if bpr.haversine(q, DAM_S) < 30]
    for _ in range(25):
        for i in near: pts[i] = ((pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4)
    pts, fixed = bpr.fair_jogs(pts + [pts[0]], min_turn=6.0, reach=4, rounds=40)
    print(f'path: {fixed} jogs faired')
    # the profile: the elevation model, the dam's crest held level (and the tunnel through the rock beyond it), then a
    # rideable profile all round (a loop: padded with its own other end, not held)
    raw = [bpr.elevation(lat, lon) for lat, lon in pts]
    total = len(pts) * 10
    crest = [i for i, p in enumerate(pts) if bpr.haversine(p, DAM_S) + bpr.haversine(p, DAM_N) < bpr.haversine(DAM_S, DAM_N) + 25]
    for i in crest: raw[i] = CREST_M
    P = 200
    loop = raw[-P:] + raw + raw[:P]
    prof = bpr.road_profile(loop, bridge_m=350, cliff_m=260, smooth_m=90, max_grade=11)[P:-P]
    for i in crest: prof[i] = CREST_M
    prof = [max(e, LEVEL_M + 5) for e in prof]   # (never under the water: the shore path stays above the reservoir)
    # a last grade cap, both ways round the loop (the profile pass's cap is softened by its smoothing): 10 % at most
    n, step = len(prof), 0.95
    for _ in range(4):
        for i in range(1, n): prof[i] = min(max(prof[i], prof[i - 1] - step), prof[i - 1] + step)
        for i in range(n - 2, -1, -1): prof[i] = min(max(prof[i], prof[i + 1] - step), prof[i + 1] + step)
        for i in crest: prof[i] = CREST_M
    asc = sum(max(0, b - a) for a, b in zip(prof, prof[1:]))
    print(f'{KEY}: {total / 1000:.1f} km loop, climb {asc:.0f} m, ele {min(prof):.0f}–{max(prof):.0f} m; dam crest at {crest[0] * 10 / 1000:.2f}–{crest[-1] * 10 / 1000:.2f} km;'
          f' trail to {(len(road) + len(keep)) * 10 / 1000:.1f} km (approx.)')
    park = {'name': 'Hetch Hetchy · Round the Reservoir', 'park': "Hetch Hetchy, Yosemite National Park"}
    bpr.write_gpx(KEY, park, pts, prof, False)
    marks = {'start': pts[0], 'dam (south)': DAM_S, 'dam (north)': DAM_N, 'Tueeulala Falls': (37.9618, -119.7706),
             'Wapama Falls': (37.9663, -119.7655), 'head of the reservoir': (37.9170, -119.6631)}
    for name, p in marks.items():
        i = nearest(pts, p); print(f'    {name:24s} at {i * 10:6d} m  ({bpr.haversine(pts[i], p):5.0f} m off)')


if __name__ == '__main__':
    main()
