#!/usr/bin/env python3
"""Osnabrück event day (work package C): what each stretch of the ride really is — the street look by stretch.

    python3 tools/osnabrueck/road_look.py            # print the stretches
    python3 tools/osnabrueck/road_look.py --write    # write them into routes/scenes/osnabrueck.json (road.stretches)

The route (routes/parks/osnabrueck.gpx, the whole lap; --outbound: 0…turnM only) is matched every 2 m to the OSM way it runs on
(the cached OSM tiles in tools/.cache/osm-osnabrueck, the same as tools/build_city.py), and each run of one kind of
way becomes a stretch: its surface, its paved width and its centre line, by the German rules:

  - streets (primary, secondary, tertiary): asphalt, a white dashed Leitlinie (3 m line, 6 m gap: innerorts, RMS)
    where the street has two lanes; residential and service streets and living streets: asphalt, no centre line
  - cycle paths (highway=cycleway, asphalt): red asphalt, no paint
  - park paths and tracks: their mapped surface — fine gravel or compacted ("wassergebundene Wegedecke"), or asphalt
  - pedestrian streets and squares (the Altstadt's Fußgängerzone, the Domhof): light sett / paving, no paint
  - surface=sett / cobblestone / paving_stones wins over the default of the way's kind

The paved width is the way's mapped `width` where it has one, else a default by kind; never under 4 m (the ride
goes both ways on the stick, a rider each side of the centre: ±1.54 m, js/world/toolbox/core/road-frame.js) and
never over the 7 m road strip. Sources: OpenStreetMap (ODbL); RMS 1980 (Richtlinien für die Markierung von Straßen):
Leitlinie innerorts 3 m / 6 m.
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
R = 6371008.8
STEP = 2.0

# the look of each kind of way: (surface, default paved width m, centre line)
STREET = {'primary': ('asphalt', 7, 'dash'), 'secondary': ('asphalt', 7, 'dash'), 'tertiary': ('asphalt', 6.5, 'dash'),
          'primary_link': ('asphalt', 6, 'none'), 'secondary_link': ('asphalt', 6, 'none'), 'tertiary_link': ('asphalt', 6, 'none'),
          'unclassified': ('asphalt', 6, 'none'), 'residential': ('asphalt', 6, 'none'), 'living_street': ('paving', 5.5, 'none'),
          'service': ('asphalt', 4.5, 'none'), 'cycleway': ('cycle', 4, 'none'), 'path': ('gravel', 4, 'none'),
          'footway': ('gravel', 4, 'none'), 'track': ('gravel', 4, 'none'), 'pedestrian': ('sett', 7, 'none'),
          'bridleway': ('gravel', 4, 'none'), 'steps': ('paving', 4, 'none')}
SURFACE = {'asphalt': 'asphalt', 'concrete': 'asphalt', 'concrete:plates': 'paving', 'paved': 'asphalt',
           'paving_stones': 'paving', 'sett': 'sett', 'cobblestone': 'cobble', 'unhewn_cobblestone': 'cobble',
           'compacted': 'gravel', 'fine_gravel': 'gravel', 'gravel': 'gravel', 'pebblestone': 'gravel', 'unpaved': 'gravel',
           'ground': 'gravel', 'dirt': 'gravel', 'grass_paver': 'paving', 'bricks': 'paving', 'brick': 'paving'}


# [osn-v2a] package A (0–4200 m): the lake loop's and Heger Holz's paths as the owner rode them — about 3 m of
# compacted sandy gravel (OSM: highway=path / track, surface=compacted / fine_gravel, lit=no, no width mapped; the
# 4 m floor above is the city streets' two lanes, not these paths), and through Heger Holz's closed canopy the track
# under fallen leaves. (surface None: keep the stretch's own.) The café's paved footway (2644–2684) keeps its look.
OVERRIDES = [
    {'fromM': 0, 'toM': 2644, 'pavedM': 3.2, 'surface': None, 'why': 'lake loop path, ~3 m (owner; OSM no width)'},
    {'fromM': 2684, 'toM': 2700, 'pavedM': 3.2, 'surface': None, 'why': 'Karl-Kühling-Weg track, ~3 m'},
    {'fromM': 2700, 'toM': 3200, 'pavedM': 3.2, 'surface': 'litter', 'why': 'Heger Holz: the track under the closed canopy, leaf litter (owner)'},
    {'fromM': 3200, 'toM': 3960, 'pavedM': 3.2, 'surface': None, 'why': 'path out of Heger Holz to the fields, ~3 m'},
    {'fromM': 15128, 'toM': 15742, 'pavedM': 6.0, 'surface': None, 'why': 'Felix Schoeller works roads: paved to the full width of the ride (a works yard, no soft shoulder)'},
]


def apply_overrides(out, overrides):
    """Split the stretches at each override's ends and set its look inside (its `why` added)."""
    for o in overrides:
        res = []
        for st in out:
            a, b = st['fromM'], st['toM']
            if b <= o['fromM'] or a >= o['toM']: res.append(st); continue
            if a < o['fromM']: res.append({**st, 'toM': o['fromM']})
            mid = {**st, 'fromM': max(a, o['fromM']), 'toM': min(b, o['toM']), 'pavedM': o['pavedM']}
            if o['surface']: mid['surface'] = o['surface']
            mid['why'] = f"{st['why']} — {o['why']}"
            res.append(mid)
            if b > o['toM']: res.append({**st, 'fromM': o['toM']})
        out = res
    return out


def hv(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    d = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(d))


def load_osm():
    nodes, ways = {}, {}
    for f in sorted(glob.glob(os.path.join(TILES, 't_*.osm'))):
        for ev, el in ET.iterparse(f):
            if el.tag == 'node':
                nodes[el.get('id')] = (float(el.get('lat')), float(el.get('lon')))
            elif el.tag == 'way':
                tags = {t.get('k'): t.get('v') for t in el.findall('tag')}
                if 'highway' in tags and tags['highway'] in STREET:
                    ways[el.get('id')] = ([n.get('ref') for n in el.findall('nd')], tags)
                el.clear()
            elif el.tag == 'relation':
                el.clear()
    return nodes, ways


def main():
    write = '--write' in sys.argv
    cat = json.load(open(os.path.join(ROOT, 'routes', 'catalog.json')))
    entry = next(e for e in cat if e.get('id') == 'osnabrueck')
    pts = [(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([\d.-]+)" lon="([\d.-]+)"', open(GPX).read())]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + hv(a, b))
    # the whole lap: with the catalog's retrace (js/routes.js) only 0…turnM is drawn and the way back maps onto it;
    # without it (a route index built without "retrace") the way back is drawn as its own road, so it needs its stretches
    turn = cum[-1] if '--outbound' not in sys.argv else entry['retrace']['turnM']
    lat0, lon0 = pts[0]
    kx, ky = R * math.pi / 180 * math.cos(math.radians(lat0)), R * math.pi / 180
    xy = lambda p: ((p[1] - lon0) * kx, (p[0] - lat0) * ky)
    nodes, ways = load_osm()
    # way segments in a 20 m grid
    grid = {}
    for wid, (refs, tags) in ways.items():
        P = [xy(nodes[r]) for r in refs if r in nodes]
        for a, b in zip(P, P[1:]):
            for gx in range(int(min(a[0], b[0]) // 20) - 1, int(max(a[0], b[0]) // 20) + 2):
                for gy in range(int(min(a[1], b[1]) // 20) - 1, int(max(a[1], b[1]) // 20) + 2):
                    grid.setdefault((gx, gy), []).append((a, b, wid))
    # samples every 2 m along the outbound leg
    samples, j = [], 0
    s = 0.0
    while s < turn:
        while j < len(cum) - 2 and cum[j + 1] < s: j += 1
        f = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        p = (pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f)
        a, b = xy(pts[j]), xy(pts[j + 1])
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        samples.append((s, xy(p), ((b[0] - a[0]) / l, (b[1] - a[1]) / l)))
        s += STEP
    match = []
    for s, (x, y), (dx, dy) in samples:
        best, bw = 1e9, None
        for a, b, wid in grid.get((int(x // 20), int(y // 20)), []):
            ex, ey = b[0] - a[0], b[1] - a[1]
            l2 = ex * ex + ey * ey or 1
            t = max(0, min(1, ((x - a[0]) * ex + (y - a[1]) * ey) / l2))
            d = math.hypot(a[0] + ex * t - x, a[1] + ey * t - y)
            c = abs(ex * dx + ey * dy) / math.sqrt(l2)
            cost = d + (1 - c) * 12   # a way across the route (a side street) costs more than one along it
            if d < 14 and cost < best: best, bw = cost, wid
        match.append(bw)
    # smooth: the way most samples within ±12 m match (a junction's crossing street doesn't win a sample or two)
    sm = []
    for i in range(len(match)):
        cnt = {}
        for k in range(max(0, i - 6), min(len(match), i + 7)):
            if match[k]: cnt[match[k]] = cnt.get(match[k], 0) + 1
        sm.append(max(cnt, key=cnt.get) if cnt else None)

    def look(wid):
        if not wid: return ('asphalt', 6, 'none', '', '')
        refs, t = ways[wid]
        h = t['highway']
        surf, w, centre = STREET[h]
        ms = t.get('surface')
        if ms in SURFACE:
            k = SURFACE[ms]
            if h == 'cycleway' and k == 'asphalt': k = 'cycle'
            elif h in ('path', 'footway', 'track') and k == 'asphalt': k = 'park'
            elif h == 'pedestrian' and k == 'asphalt': k = 'asphalt'
            surf = k
        elif h in ('path', 'footway') and t.get('bicycle') == 'designated': surf = 'park'
        if surf in ('sett', 'cobble', 'paving', 'gravel', 'park', 'cycle'): centre = 'none'
        if t.get('lanes') == '1' or t.get('oneway') == 'yes': centre = 'none'
        try: w = float(re.sub(r'[^\d.]', '', t.get('width', '')) or w)
        except ValueError: pass
        if h == 'pedestrian':   # the Altstadt's Fußgängerzone and the Domhof: light setts, whatever the pavers are mapped as
            w = 7
            if surf != 'asphalt': surf = 'sett'
        w = max(4.0, min(7.0, w))
        return (surf, w, centre, h, t.get('name', ''))

    runs = []
    for (s, _, _), wid in zip(samples, sm):
        lk = look(wid)
        if runs and runs[-1]['look'][:3] == lk[:3]:
            runs[-1]['toM'] = s + STEP
            if lk[4] and lk[4] not in runs[-1]['names']: runs[-1]['names'].append(lk[4])
        else:
            runs.append({'fromM': s, 'toM': s + STEP, 'look': lk, 'names': [lk[4]] if lk[4] else []})
    # short runs (< 20 m) join the longer neighbour
    changed = True
    while changed:
        changed = False
        for i, r in enumerate(runs):
            if r['toM'] - r['fromM'] < 20 and len(runs) > 1:
                nb = runs[i - 1] if i and (i == len(runs) - 1 or runs[i - 1]['toM'] - runs[i - 1]['fromM'] >= runs[i + 1]['toM'] - runs[i + 1]['fromM']) else runs[i + 1]
                nb['fromM'], nb['toM'] = min(nb['fromM'], r['fromM']), max(nb['toM'], r['toM'])
                runs.pop(i); changed = True; break
        for i in range(len(runs) - 1, 0, -1):
            if runs[i]['look'][:3] == runs[i - 1]['look'][:3]:
                runs[i - 1]['toM'] = runs[i]['toM']; runs[i - 1]['names'] += [n for n in runs[i]['names'] if n not in runs[i - 1]['names']]; runs.pop(i); changed = True
    # a street whose mapped width flickers (a bridge, a narrowing) keeps one width: a short run that differs from a
    # neighbour only in width takes the neighbour's
    for i, r in enumerate(runs):
        if r['toM'] - r['fromM'] >= 60: continue
        for nb in (runs[i - 1] if i else None, runs[i + 1] if i + 1 < len(runs) else None):
            if nb and nb['look'][0] == r['look'][0] and nb['toM'] - nb['fromM'] >= 60:
                r['look'] = nb['look']; break
    for i in range(len(runs) - 1, 0, -1):
        if runs[i]['look'][:3] == runs[i - 1]['look'][:3]:
            runs[i - 1]['toM'] = runs[i]['toM']; runs[i - 1]['names'] += [n for n in runs[i]['names'] if n not in runs[i - 1]['names']]; runs.pop(i)
    out = []
    for r in runs:
        surf, w, centre, h, _ = r['look']
        st = {'fromM': round(r['fromM']), 'toM': round(min(turn, r['toM'])), 'surface': surf, 'pavedM': round(w, 1)}
        if centre != 'none': st['centre'] = centre
        st['why'] = f"{h} {'/'.join(r['names'])}".strip()
        out.append(st)
    out = apply_overrides(out, OVERRIDES)
    for st in out: print(f"{st['fromM']:6d}–{st['toM']:6d}  {st['surface']:8s} {st['pavedM']:4.1f} m  {st.get('centre', ''):5s} {st['why']}")
    if write:
        sc = json.load(open(SCENE))
        road = sc.setdefault('road', {})
        road['markings'] = 'de'
        road['stretches'] = out
        json.dump(sc, open(SCENE, 'w'), indent=2, ensure_ascii=False)
        open(SCENE, 'a').write('\n')
        print(f'wrote {len(out)} stretches to {os.path.relpath(SCENE, ROOT)}')


if __name__ == '__main__':
    main()
