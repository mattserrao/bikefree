#!/usr/bin/env python3
"""PGH's city data (user, 21 Nov: "proceed on all phases" of claude/pgh-assets-plan.md): the Pittsburgh map's own
extraction (tools/build_city.py: land use, buildings and their kinds and heights, the map's trees, the street kit's
furniture, shops, car parks and fences) run over PGH's whole network instead of one route — everything within
250 m of a PGH way (towers of 40 m and more anywhere in the box: the skyline) — plus what each PGH edge is made of
(OSM's surface, one-way, lanes, sidewalks), sample by sample.

    python3 tools/pgh_city.py          (after npm run pgh:build: PGH's edges and their ids)

Reads tools/.cache/osm-pgh (the tiles tools/build_pgh.py fetched) and routes/cities/pgh.json; writes
routes/cities/pgh-city.json ("bikefree-pgh-city-1"):
  origin, unit                   coordinates packed as in the city data: [qlat, qlon] Int16 from origin, unit degrees
  land {west, south, east, north, nx, ny, m, rle}
                                 the land-use grid (codes as LAND in js/world/toolbox/city/landscape.js: 0 paved, 1 grass,
                                 2 woods, 3 water, 4 building, 5 sand, 6 plaza, 7 outside, 8 yards)
  buildings {count, h, mh, kind, starts, xy, names}
                                 as the city data's (kinds: 0 rowhouse, 1 house, 2 commercial, 3 industrial, 4 stone tower,
                                 5 glass tower, 6 PPG, 7 church, 8 garage, 11 civic)
  trees                          the map's trees (natural=tree), packed
  streetKit                      tools/citylib/street_kit.py's block
  edges {<id>: {s: [[i0, i1, code], …], ow, lanes, walk}}
                                 per PGH edge: surface runs over its samples (codes SURF), one-way (1, -1: against the
                                 edge's direction), lanes, sidewalks (0 none, 1 one side, 2 both)
Data © OpenStreetMap contributors, ODbL.
"""
import json, math, os, re, sys, glob, itertools
import xml.etree.ElementTree as ET
import numpy as np
from scipy import ndimage
from collections import Counter, defaultdict
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib import street_kit, osm_tiles, osm_source, provenance, surface_rules
from citylib.skips import Skips
from build_city import elevation, rings_of, parse_m, simplify, point_in, pack_int16, pack_uint16, pack_uint32, rle, BRICK_SURFACES
UNIT = 3e-6          # coordinate unit (degrees): PGH is bigger than one city scene (±0.098° in Int16)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the city (user, 22 Nov: CNY, "following the guide used for PGH"): routes/cities/<id>.json and its files; PGH by default
CITY = sys.argv[sys.argv.index('--city') + 1] if '--city' in sys.argv else 'pgh'
CFG = json.load(open(os.path.join(ROOT, 'tools', 'city', f'{CITY}.json'))) if os.path.exists(os.path.join(ROOT, 'tools', 'city', f'{CITY}.json')) else {}
REACH = CFG.get('cityReachM', 250)   # m from a PGH way: buildings, trees, the street kit
TALL = 40            # towers this tall are kept anywhere in the box
LAND_M = CFG.get('landM', 6)            # (SKAN: 10 — its long box at 6 m would pass the 4096 texels a phone allows)
UNIT = CFG.get('cityUnit', UNIT)        # (SKAN: 5e-6 — 33 km north to south passes Int16 at 3e-6)
# the land cover's source beyond OSM (user, 22 Nov, SKAN: "There is a lot of farmland, forests, rural housing, then
# villages / towns. Ensure these are accurate"): 'worldcover' — ESA WorldCover 10 m (tools/citylib/landcover.py) for the
# fields, pasture and hay, forest and wetland OSM leaves blank; OSM's own areas (homes, works, parks, water) on top
RURAL = CFG.get('landCover') == 'worldcover'
# (Out West, user 26 Nov 2026: the map's build-time warp, tools/citylib/warp.py — heights, OSM and land cover moved with
#  the road graph's corridors)
from citylib import warp as _warp
WARP = _warp.load(CITY)
if WARP: elevation = WARP.elevation
SURF = ['asphalt', 'brick', 'sett', 'concrete', 'paving', 'gravel', 'dirt', 'wood', 'pave']   # (pave: Long Valley's rough pavé, 5 Dec — OSM never says 'pave', so only its own lanes)
SURF_OF = {'asphalt': 0, 'paved': 0, 'chipseal': 0, 'brick': 1, 'bricks': 1, 'sett': 2, 'cobblestone': 2, 'unhewn_cobblestone': 2,
           'concrete': 3, 'concrete:plates': 3, 'concrete:lanes': 3, 'paving_stones': 4, 'gravel': 5, 'fine_gravel': 5, 'compacted': 5,
           'pebblestone': 5, 'dirt': 6, 'ground': 6, 'earth': 6, 'grass': 6, 'unpaved': 6, 'mud': 6, 'wood': 7, 'pave': 8}


def decode_edges(pgh):
    k = pgh.get('unit', {}).get('latlon', 1e-6), pgh.get('unit', {}).get('ele', 0.1)
    out = []
    for e in pgh['edges']:
        la = list(itertools.accumulate(e['lat'])); lo = list(itertools.accumulate(e['lon']))
        out.append({'id': e['id'], 'name': e.get('name', ''), 'kind': e['kind'], 'lat': [v * k[0] for v in la], 'lon': [v * k[0] for v in lo],
                    'bridges': e.get('bridges', [])})
    return out


def urban_land(img, UNTAGGED, res_n, com_n, lx, ly, gs, gw, gn, ge, E, pix):
    """The land OSM leaves untagged, in a city (PGH, CNY): yards where homes stand round it, lots and paving among shops
    and works, woods on the steep ground away from buildings, grass elsewhere; "outside" beyond the buildings' band."""
    # slope from the terrain tiles on a 24 m lattice
    sx, sy = max(2, int(lx * LAND_M / 24)), max(2, int(ly * LAND_M / 24))
    H = np.array([[elevation(gn - (gn - gs) * j / (sy - 1), gw + (ge - gw) * i / (sx - 1)) for i in range(sx)] for j in range(sy)], dtype=np.float32)
    gy, gx = np.gradient(H, 24.0)
    slope = ndimage.zoom(np.hypot(gx, gy), (ly / sy, lx / sx), order=1)[:ly, :lx]
    L = np.asarray(img).copy()
    un = L == UNTAGGED
    built = (res_n + com_n) > 0.04
    L[un & built & (res_n >= com_n)] = 8
    L[un & built & (res_n < com_n)] = 0
    rest = un & ~built
    L[rest & (slope > 0.16)] = 2
    L[rest & (slope <= 0.16)] = 1
    # beyond the band PGH's buildings reach (no footprints kept there): 7, "outside" — suburbs and hills seen from afar
    wm = Image.new('L', (lx, ly), 0); wd = ImageDraw.Draw(wm)
    for e in E: wd.line([pix(a, o) for a, o in zip(e['lat'], e['lon'])], fill=1, width=1)
    far_ = ndimage.distance_transform_edt(np.asarray(wm) == 0) * LAND_M > REACH + 40
    L[un & far_ & (L == 1)] = 7
    return Image.fromarray(L)


# the land cover codes (js/world/graph-city.js LAND): WorldCover class → code, away from the buildings
WC_LAND = {10: 2, 20: 2, 30: 11, 40: 10, 50: 1, 60: 5, 70: 5, 80: 3, 90: 12, 95: 12, 100: 1}
# (Out West, profile 'desert': WorldCover's 'trees' there are pinyon-juniper, its shrubland and grassland sagebrush flats,
#  its bare ground slickrock; the dunes are sand (5) — js/world/graph-city.js LAND.pj / sage / slick)
DESERT_LAND = {10: 40, 20: 41, 30: 41, 40: 10, 50: 43, 60: 42, 70: 42, 80: 3, 90: 12, 95: 12, 100: 41}   # (50 built-up → 43 the town's ground: gravel, dry lawn — 27 Nov, from photos of Kanab: not bare slickrock)
if (CFG.get('profile') or {}).get('preset') == 'desert': WC_LAND = DESERT_LAND


def rural_land(L, UNTAGGED, res_n, com_n, kept, pix, lx, ly, gs, gw, gn, ge, lat0, lon0):
    """The land OSM leaves untagged, in the country (SKAN): the villages' yards and lots where buildings stand close;
    round each farmhouse its yard and round each barn its farmyard; everywhere else what WorldCover saw — crops (10),
    pasture and hay (11), forest (2), wetland (12), water, bare ground."""
    from citylib.landcover import worldcover_window
    if WARP:   # (the warped box's land cover: sampled back where each piece of it really is)
        _, wc0 = worldcover_window(*WARP.real_box(gs, gw, gn, ge))
        wc = WARP.raster_sampler(wc0)
    else: _, wc = worldcover_window(gs, gw, gn, ge)
    jj, ii = np.mgrid[0:ly, 0:lx]
    lat = gn - (jj + 0.5) / ly * (gn - gs); lon = gw + (ii + 0.5) / lx * (ge - gw)
    W = wc(lat, lon)
    print('  WorldCover (share of the box): ' + ', '.join(f'{c} {np.mean(W == c) * 100:.0f}%' for c in sorted(set(np.unique(W).tolist()))))
    un = L == UNTAGGED
    base = np.full(L.shape, 1, np.uint8)
    for c, code in WC_LAND.items(): base[W == c] = code
    # (a desert map's dunes, config sandAreas [[lat, lon, radius m], …]: the open ground there is sand)
    for la, lo, r in ([[*WARP.fwd_any(a, o), r_] for a, o, r_ in CFG.get('sandAreas', [])] if WARP else CFG.get('sandAreas', [])):
        d = np.hypot((lat - la) * 110540, (lon - lo) * 111320 * np.cos(np.radians(la)))
        base[(d < r) & np.isin(W, (20, 30, 60))] = 5
    # a village: the buildings close together (the same 90 m window as the city's yards)
    built = (res_n + com_n) > 0.04
    out = L.copy()
    out[un] = base[un]
    out[un & built & (res_n >= com_n) & (W != 80)] = 8
    out[un & built & (res_n < com_n) & (W != 80)] = 0
    # the country's houses and barns: a lawn round a house (15 m: grass, not a town's yard — no street lamps or street
    # trees out here), a packed-earth farmyard round a barn (6 m)
    marks = {1: Image.new('L', (lx, ly), 0), 13: Image.new('L', (lx, ly), 0)}
    dr = {k: ImageDraw.Draw(v) for k, v in marks.items()}
    for b in kept:
        if b.get('village') or b['kind'] not in (1, 13): continue
        ll = [(lat0 + a * UNIT, lon0 + o * UNIT) for a, o in b['ring']]
        dr[b['kind']].polygon([pix(*p) for p in ll], fill=1)
    LM = CFG.get('landM', 6)
    yard = ndimage.distance_transform_edt(np.asarray(marks[1]) == 0) * LM <= 15
    farm = ndimage.distance_transform_edt(np.asarray(marks[13]) == 0) * LM <= 6
    free = un & ~built & (W != 80)
    out[free & yard] = 1
    out[free & farm & ~yard] = 42 if WC_LAND is DESERT_LAND else 5   # (desert: a ranch's packed earth, not dune sand)
    return out


def main():
    SKIPS = Skips('pgh_city')
    pgh = json.load(open(os.path.join(ROOT, f'routes/cities/{CITY}.json')))
    E = decode_edges(pgh)
    la_all = [v for e in E for v in e['lat']]; lo_all = [v for e in E for v in e['lon']]
    pad = CFG.get('cityPadM', 444) / 111000   # (NYC: 900 m — the skyline round the park)
    gs, gn, gw, ge = min(la_all) - pad, max(la_all) + pad, min(lo_all) - pad * 1.3, max(lo_all) + pad * 1.3
    lat0, lon0 = (gs + gn) / 2, (gw + ge) / 2
    kx, ky = 111319.49 * math.cos(math.radians(lat0)), 111319.49
    q = lambda la, lo: (round((la - lat0) / UNIT), round((lo - lon0) / UNIT))
    loc = lambda la, lo: ((lo - lon0) * kx, (la - lat0) * ky)
    assert (gn - gs) / 2 / UNIT < 32000 and (ge - gw) / 2 / UNIT < 32000, 'box too big for Int16 coordinates'

    # distance to PGH's ways: a 50 m grid of their samples (every 10 m)
    cell = 50
    grid = defaultdict(list)
    for e in E:
        for la, lo in zip(e['lat'], e['lon']):
            x, y = loc(la, lo); grid[(int(x // cell), int(y // cell))].append((x, y))
    def way_dist(la, lo, limit):
        x, y = loc(la, lo); r = int(limit // cell) + 1; best = 1e9
        cx, cy = int(x // cell), int(y // cell)
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                for px, py in grid.get((cx + dx, cy + dy), ()):
                    d = (px - x) ** 2 + (py - y) ** 2
                    if d < best: best = d
        return math.sqrt(best)

    # OSM (the tiles are big: parse each one and keep only what's needed)
    nodes, ntags, ways, rels = {}, {}, {}, {}
    # (only the tiles inside this box — a larger old box's are left out — and none at all, or too few nodes, stops the
    #  build before it overwrites the committed city with an empty one: code review P2)
    # (the tiles build_pgh.py fetched: the config's osmDate ones when it pins a date — code review P1)
    files = osm_tiles.require_tiles(osm_source.cache_dir(os.path.join(ROOT, 'tools', '.cache'), f'osm-{CITY}', osm_source.config_date(CFG)),
                                    WARP.real_box(gs, gw, gn, ge) if WARP else (gs, gw, gn, ge), CFG.get('osmTile', [0.01, 0.008]), CITY)
    provenance.used(*files)
    for k, f in enumerate(files):
        for ev, el in ET.iterparse(f, events=('end',)):
            if el.tag == 'node':
                i = el.get('id'); nodes[i] = (float(el.get('lat')), float(el.get('lon')))
                t = {x.get('k'): x.get('v') for x in el.iter('tag')}
                if t: ntags[i] = t
                el.clear()
            elif el.tag == 'way':
                ways[el.get('id')] = ([x.get('ref') for x in el.iter('nd')], {x.get('k'): x.get('v') for x in el.iter('tag')})
                el.clear()
            elif el.tag == 'relation':
                rels[el.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in el.iter('member')], {x.get('k'): x.get('v') for x in el.iter('tag')})
                el.clear()
        if (k + 1) % 50 == 0: print(f'  OSM {k + 1}/{len(files)} tiles')
    print(f'  OSM: {len(nodes)} nodes, {len(ways)} ways, {len(rels)} relations')
    osm_tiles.check_nodes(len(nodes), CFG.get('osmMinNodes', 1000), CITY)
    if WARP:   # (moved; a way the warp cut into is dropped whole — a building or an area isn't drawn half)
        had = {w for w, (refs, _) in ways.items() if all(r in nodes for r in refs)}
        nodes = WARP.osm_nodes(nodes)
        ntags = {k: v for k, v in ntags.items() if k in nodes}
        ways = {w: v for w, v in ways.items() if w not in had or all(r in nodes for r in v[0])}

    # the Pittsburgh map's settings, gathered from its scenes
    special, res_boxes, drop_b = {}, [], set()
    for f in (glob.glob(os.path.join(ROOT, 'tools/city/pittsburgh*.json')) if CITY == 'pgh' else []):   # (the Pittsburgh map's own settings: PGH only)
        # (a broken settings file fails the build: it used to be skipped, and its buildings came back — code review P11)
        try: c = json.load(open(f))
        except (OSError, ValueError) as err: raise SystemExit(f'pgh_city: can\'t read {os.path.relpath(f, ROOT)}: {err}')
        special.update(c.get('specialBuildings', {})); res_boxes += c.get('residentialBoxes', [])
        drop_b |= {str(d['way']) for d in c.get('dropBuildings', [])}

    # 1. land use (as build_city.py), at LAND_M
    lx = int((ge - gw) * kx / LAND_M) + 1; ly = int((gn - gs) * ky / LAND_M) + 1
    UNTAGGED = 255   # filled in after the buildings: yards, lots, woods or grass by what stands round it (below)
    img = Image.new('L', (lx, ly), UNTAGGED)
    dr = ImageDraw.Draw(img)
    pix = lambda la, lo: ((lo - gw) / (ge - gw) * (lx - 1), (gn - la) / (gn - gs) * (ly - 1))
    def poly(pts, code):
        if len(pts) > 2: dr.polygon([pix(*p) for p in pts], fill=code)
    green = {'park', 'garden', 'pitch', 'golf_course', 'playground', 'dog_park', 'recreation_ground', 'common'}
    grassy = {'grass', 'meadow', 'village_green', 'cemetery', 'allotments', 'orchard', 'farmland', 'greenfield'}
    woody = {'wood', 'scrub', 'forest', 'heath', 'wetland'}
    layers = {8: [], 9: [], 1: [], 2: [], 5: [], 6: [], 3: []}
    def classify(t):
        # (a rural map: OSM's fields, meadows and woods are coarse and patchy — WorldCover decides those, below)
        if RURAL and (t.get('landuse') in ('farmland', 'meadow', 'orchard', 'vineyard', 'forest', 'farmyard', 'greenfield')
                      or t.get('natural') in ('wood', 'scrub', 'heath', 'wetland', 'grassland')): return None
        if t.get('landuse') == 'residential': return 8
        if t.get('landuse') in ('commercial', 'retail', 'industrial', 'railway', 'construction', 'brownfield') or t.get('amenity') == 'parking': return 9
        if t.get('natural') in woody or t.get('landuse') in ('forest',): return 2
        if t.get('leisure') in green or t.get('landuse') in grassy or t.get('natural') in ('grassland',): return 1
        if t.get('natural') in ('sand', 'bare_rock', 'scree', 'beach'): return 5
        if t.get('highway') == 'pedestrian' and t.get('area') == 'yes' or t.get('place') == 'square': return 6
        if t.get('natural') == 'water' and t.get('water') not in ('river',): return 3
        return None
    for nd, t in ways.values():
        c = classify(t)
        if c and nd and nd[0] == nd[-1]: layers[c].append([nodes[i] for i in nd if i in nodes])
    for rel_id, rel in rels.items():
        c = classify(rel[1])
        if c and rel[1].get('type') == 'multipolygon':
            layers[c] += SKIPS.attempt('land-use multipolygons', f'relation {rel_id}', lambda: rings_of(rel, ways, nodes)) or []
    if CFG.get('landWater') == 'pools':
        # (NYC: the cover draws water only under the map's pools — they have their own water planes; a fountain's
        #  basin or a pool that isn't one is paved (the landmarks draw the fountains), a larger one left to the grass:
        #  as cover cells they were blocky teal patches at ground level — the review, 25 Nov)
        from shapely.geometry import Polygon as _P, Point as _Pt
        rings_ = [_P([(lo, la) for la, lo in q['ring']]) for q in CFG.get('pools', []) if q.get('ring')]
        kx_ = 111320 * math.cos(math.radians((gn + gs) / 2))
        keep, moved = [], 0
        for pts in layers[3]:
            if len(pts) < 3: continue
            P_ = _P([(lo, la) for la, lo in pts])
            if not P_.is_valid: P_ = P_.buffer(0)
            if any(r.contains(P_.representative_point()) for r in rings_):
                # (drawn 5 m inside its outline: the 4 m cells spilled a teal band onto the graded bank — under the
                #  water plane the bed's colour barely shows anyway)
                Q = P_.buffer(-CFG.get('landWaterInsetM', 0) / 100000) if CFG.get('landWaterInsetM') else P_
                for g_ in getattr(Q, 'geoms', [Q]):
                    if not g_.is_empty and g_.geom_type == 'Polygon': keep.append([(la, lo) for lo, la in g_.exterior.coords])
            elif P_.area * kx_ * 110540 < 600: layers[6].append(pts); moved += 1
            else: moved += 1
        layers[3] = keep
        print(f'  water cover: {len(keep)} pools kept, {moved} small waters paved or left to the grass')
    for code in (8, 9, 1, 2, 5, 6, 3):
        for pts in layers[code]: poly(pts, 0 if code == 9 else code)
    # the waterways OSM draws as lines (no area): CNY's Erie Canal, Nine Mile Creek — water at their width (PGH's rivers
    # are areas, under its water plane)
    if CITY != 'pgh' and CFG.get('landWaterLines', True):
        # (CNY: the canal and the creeks are ribbons of water of their own, tools/cny_heroes.py — as cells they were a chain of diamonds)
        WIDE = {} if CITY == 'cny' else {'canal': 14, 'river': 16, 'stream': 4}
        nw_ = 0
        for wid, (nd, t) in ways.items():
            w_m = WIDE.get(t.get('waterway')); 
            if not w_m or t.get('tunnel') in ('culvert', 'yes'): continue
            pts = [nodes[r] for r in nd if r in nodes]
            if len(pts) > 1: dr.line([pix(*q) for q in pts], fill=3, width=max(1, round(w_m / LAND_M))); nw_ += 1
        print(f'  waterways drawn as water: {nw_}')

    # 2. buildings (as build_city.py)
    def height_of(t):
        h = parse_m(t.get('height'))
        if h is None and t.get('building:levels'):
            try: h = float(t['building:levels'].split(';')[0]) * 3.4 + 1.2
            except ValueError: h = None
        return h
    def min_h(t):
        h = parse_m(t.get('min_height'))
        if h is None and t.get('building:min_level'):
            try: h = float(t['building:min_level']) * 3.4
            except ValueError: h = None
        return h or 0.0
    outlines, parts = [], []
    for wid, (nd, t) in ways.items():
        if not nd or nd[0] != nd[-1] or len(nd) < 4: continue
        if 'building:part' in t and t['building:part'] not in ('no',): parts.append((wid, [nodes[i] for i in nd if i in nodes], t))
        elif 'building' in t and t['building'] not in ('no', 'roof', 'construction', 'ruins'): outlines.append((wid, [nodes[i] for i in nd if i in nodes], t))
    for rid, rel in rels.items():
        t = rel[1]
        if t.get('type') == 'multipolygon' and 'building' in t and t['building'] not in ('no', 'roof'):
            for k, ring in enumerate(SKIPS.attempt('building multipolygons', f'relation {rid}', lambda: rings_of(rel, ways, nodes)) or []):
                outlines.append((f'r{rid}_{k}', ring, t))
    part_centres = [(sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) for _, pts, _ in parts if pts]
    pc_grid = defaultdict(list)
    for k, (la, lo) in enumerate(part_centres): pc_grid[(round(la * 500), round(lo * 500))].append(k)
    # PGH's ground ways (not decks): a footprint one runs through is left out (a mapped passage, a mis-drawn outline)
    wgrid = defaultdict(list)
    for e in E:
        deck = set()
        for a, b in e['bridges']: deck |= set(range(a + 1, b))
        for i, (la, lo) in enumerate(zip(e['lat'], e['lon'])):
            if i not in deck: wgrid[(round(la * 2000), round(lo * 2000))].append((la, lo))
    kept, why = [], Counter()
    for wid, pts, t in outlines + parts:
        if len(pts) < 4 or wid in drop_b: continue
        is_part = 'building:part' in t
        clat = sum(p[0] for p in pts) / len(pts); clon = sum(p[1] for p in pts) / len(pts)
        if not is_part and any(point_in([(p[1], p[0]) for p in pts], part_centres[k][1], part_centres[k][0])
                               for a in (-1, 0, 1) for b in (-1, 0, 1) for k in pc_grid.get((round(clat * 500) + a, round(clon * 500) + b), ())):
            continue
        if not (gs < clat < gn and gw < clon < ge): why['box'] += 1; continue
        h = height_of(t); name = t.get('name', '')
        if t.get('building') == 'stadium' or t.get('leisure') == 'stadium': why['stadium'] += 1; continue
        d = way_dist(clat, clon, REACH)
        if d > REACH and not (h and h >= TALL): why['far'] += 1; continue
        ring_ll = [(p[1], p[0]) for p in pts]
        if any(point_in(ring_ll, wlo, wla) for a in (-1, 0, 1) for b in (-1, 0, 1)
               for wla, wlo in wgrid.get((round(clat * 2000) + a, round(clon * 2000) + b), ())):
            why['on a way'] += 1; continue
        b = t.get('building', t.get('building:part', 'yes'))
        if h is None:
            h = {'house': 8.5, 'detached': 8.5, 'semidetached_house': 9, 'terrace': 10, 'residential': 10.5, 'apartments': 14,
                 'garage': 3.2, 'garages': 3.2, 'shed': 3, 'commercial': 9, 'retail': 7.5, 'industrial': 9.5, 'warehouse': 10,
                 'church': 16, 'school': 11, 'hospital': 20, 'office': 18, 'parking': 12, 'hotel': 24}.get(b, 9.5)
            if CITY != 'pgh' and b in ('yes', 'roof', 'shed', 'garage', 'garages', 'service', 'industrial', 'warehouse', 'commercial', 'retail', 'barn', 'farm_auxiliary'):
                # (a suburb: an untagged shed or pavilion is one low storey, a store one tall one — not Pittsburgh's 9.5 m)
                pts_ = pts
                a_ = abs(sum(pts_[i][1] * kx * pts_[i - 1][0] * ky - pts_[i - 1][1] * kx * pts_[i][0] * ky for i in range(len(pts_)))) / 2 if len(pts_) > 2 else 0
                h = 3.2 if a_ < 60 else 4.6 if a_ < 400 else 6.5 if a_ < 2500 else 8
            h *= 0.9 + (int(wid.strip('r').split('_')[0]) % 7) * 0.04
        if name in special: kind = special[name]
        elif b in ('church', 'cathedral', 'chapel') or t.get('amenity') == 'place_of_worship': kind = 7
        elif b in ('parking',) or t.get('amenity') == 'parking': kind = 8
        elif h >= 38: kind = 5 if (int(wid.strip('r').split('_')[0]) % 10) < 5 else 4
        elif b in ('industrial', 'warehouse', 'manufacture', 'service', 'shed', 'garage', 'garages'): kind = 3
        elif b in ('house', 'detached', 'semidetached_house', 'bungalow'): kind = 1
        elif b in ('terrace', 'residential', 'apartments'): kind = 0
        elif b in ('commercial', 'retail', 'office', 'hotel', 'school', 'university', 'hospital', 'civic', 'public', 'government'): kind = 2
        else:
            px_, py_ = pix(clat, clon)
            res = 0 <= px_ < lx and 0 <= py_ < ly and img.getpixel((int(px_), int(py_))) in (8, UNTAGGED)
            area_m2 = abs(sum(a[1] * b_[0] - b_[1] * a[0] for a, b_ in zip(pts, pts[1:] + pts[:1])) / 2 * kx * ky)
            if CITY != 'pgh': kind = 1 if area_m2 < 300 or (res and area_m2 < 400) else 2   # (a suburb or a village: detached houses, not rowhouses or blocks)
            elif res and area_m2 < 220: kind = 0 if (clat < 40.4335 and clon > -79.997) or (int(''.join(ch for ch in wid if ch.isdigit()) or 0) % 3 == 0) else 1
            else: kind = 0 if clat < 40.4335 and clon > -79.997 else 2
        lp = [loc(*p) for p in pts]
        if lp[0] == lp[-1]: lp = lp[:-1]
        far = max(range(len(lp)), key=lambda k: math.hypot(lp[k][0] - lp[0][0], lp[k][1] - lp[0][1]))
        sp = simplify(lp[:far + 1], 0.5)[:-1] + simplify(lp[far:] + [lp[0]], 0.5)[:-1]
        if len(sp) < 3: why['simp'] += 1; continue
        area = sum(sp[i][0] * sp[i - 1][1] - sp[i - 1][0] * sp[i][1] for i in range(len(sp))) / 2
        if abs(area) < 12: why['small'] += 1; continue
        ll = [((y / ky) + lat0, (x / kx) + lon0) for x, y in sp]
        kept.append({'h': h, 'mh': min_h(t), 'kind': kind, 'ring': [q(*p) for p in ll], 'name': name if name in special or h >= TALL else '',
                     '_b': b, 'bt': b, '_a': abs(area), '_c': (clat, clon), '_h': t.get('height') or t.get('building:levels'), '_res': t.get('landuse')})
        if not RURAL: poly(ll, 4)   # (a rural map's 10 m cells: a house would stand on a grey block twice its size — its lawn instead)
    if RURAL:
        # rural housing (user, 22 Nov, SKAN): a village is where the buildings stand close (12+ within 90 m); out in the
        # country a mapped footprint is a farmhouse, its barns and sheds — OSM's footprints there are mostly bare
        # "building=yes" (the Microsoft import), so by size: < 45 m² a shed, < 260 m² a house, bigger a barn
        cgrid = defaultdict(list)
        for k, b in enumerate(kept): x, y = loc(*b['_c']); cgrid[(int(x // 90), int(y // 90))].append((x, y))
        def crowd(c):
            x, y = loc(*c); return sum(1 for i in (-1, 0, 1) for j in (-1, 0, 1) for px, py in cgrid.get((int(x // 90) + i, int(y // 90) + j), ()) if math.hypot(px - x, py - y) < 90)
        FARM = {'barn', 'farm_auxiliary', 'cowshed', 'stable', 'sty', 'shed', 'hut', 'greenhouse', 'carport'}
        rc = Counter()
        for b in kept:
            a, tag = b['_a'], b['_b']
            b['village'] = crowd(b['_c']) >= 12
            if b['name'] and b['h'] >= TALL: continue
            if tag in FARM or (tag in ('yes', 'building') and not b['village']):
                if tag in ('greenhouse', 'carport'): continue
                kind = 14 if a < 45 or tag in ('shed', 'hut') and a < 90 else 1 if a < 260 and tag not in FARM else 13
                if kind != b['kind']:
                    b['kind'] = kind
                    if not b['_h']: b['h'] = {13: 9.5, 14: 3.2, 1: 8.0}[kind] * (0.9 + (len(b['ring']) % 5) * 0.05)
            elif tag in ('yes', 'building') and b['village'] and b['kind'] == 2 and a < 260: b['kind'] = 1
            rc['village' if b['village'] else 'country', b['kind']] += 1
        print(f'  rural buildings (kind 1 house, 2 commercial, 3 works, 13 barn, 14 shed): {dict(sorted(rc.items()))}')
    print(f'  buildings: {len(kept)} kept ({sum(1 for b in kept if b["h"] >= TALL)} tall); left out: {dict(why)}')
    print(f'  kinds: {dict(Counter(b["kind"] for b in kept))}')

    # the land OSM leaves untagged (most of Pittsburgh): yards where houses and rowhouses stand round it, lots and
    # paving among shops and works, woods on the steep ground away from buildings (the city's wooded hillsides),
    # grass elsewhere
    bm = {0: Image.new('L', (lx, ly), 0), 1: Image.new('L', (lx, ly), 0)}
    bd = {k: ImageDraw.Draw(v) for k, v in bm.items()}
    for b in kept:
        if RURAL and b['kind'] in (13, 14): continue   # (a barn or shed is no town: its farmyard is rural_land's)
        ll = [(lat0 + a * UNIT, lon0 + o * UNIT) for a, o in b['ring']]
        bd[0 if b['kind'] in (0, 1) else 1].polygon([pix(*p) for p in ll], fill=1)
    win = int(round(36 / LAND_M)) * 2 + 1
    res_n = ndimage.uniform_filter(np.asarray(bm[0], dtype=np.float32), win)
    com_n = ndimage.uniform_filter(np.asarray(bm[1], dtype=np.float32), win)
    img0 = np.asarray(img).copy()   # (the land as OSM tags it: CNY's country takes only what it leaves untagged)
    if RURAL:
        L = rural_land(np.asarray(img).copy(), UNTAGGED, res_n, com_n, kept, pix, lx, ly, gs, gw, gn, ge, lat0, lon0)
        img = Image.fromarray(L)
    else:
        img = urban_land(img, UNTAGGED, res_n, com_n, lx, ly, gs, gw, gn, ge, E, pix)
    L = np.asarray(img).copy()
    un = img0 == UNTAGGED
    # slope from the terrain tiles on a 24 m lattice (as urban_land)
    sx, sy = max(2, int(lx * LAND_M / 24)), max(2, int(ly * LAND_M / 24))
    H = np.array([[elevation(gn - (gn - gs) * j / (sy - 1), gw + (ge - gw) * i / (sx - 1)) for i in range(sx)] for j in range(sy)], dtype=np.float32) if CITY != 'pgh' and not RURAL else None
    slope = ndimage.zoom(np.hypot(*np.gradient(H, 24.0)), (ly / sy, lx / sx), order=1)[:ly, :lx] if H is not None else None
    # the country (CNY: tools/city/<id>.json "rural"; user, 22 Nov: "find which areas are villages, suburbs, and farms. A
    # lot of land is farmland and requires new texture and models"): villages are the old cores, farms where buildings are
    # sparse; there the open flat land is fields — OSM's farmland and meadows anywhere — cut into fields of corn, grain
    # and hay along their long axis, some with hedgerows between; the barns and farmhouses by their footprints (below)
    cfg_p = os.path.join(ROOT, f'tools/city/{CITY}.json')
    COUNTRY = json.load(open(cfg_p)).get('rural') if CITY != 'pgh' and os.path.exists(cfg_p) else None
    zone = None
    if COUNTRY:
        fimg = Image.new('L', (lx, ly), 0); fd = ImageDraw.Draw(fimg)
        FARM = {'farmland': 1, 'orchard': 1, 'meadow': 2, 'farmyard': 3}
        def fpoly(t, rings):
            c = FARM.get(t.get('landuse'))
            for pts in rings:
                if c and len(pts) > 2: fd.polygon([pix(*p) for p in pts], fill=c)
        for nd, t in ways.values():
            if t.get('landuse') in FARM and nd and nd[0] == nd[-1]: fpoly(t, [[nodes[i] for i in nd if i in nodes]])
        for rel_id, rel in rels.items():
            if rel[1].get('landuse') in FARM and rel[1].get('type') == 'multipolygon':
                SKIPS.attempt('farm multipolygons', f'relation {rel_id}', lambda: fpoly(rel[1], rings_of(rel, ways, nodes)))
        F = np.asarray(fimg)
        bf = np.asarray(bm[0], dtype=np.float32) + np.asarray(bm[1], dtype=np.float32)
        Rc = int(COUNTRY.get('farmR', 180) / LAND_M)
        dens = ndimage.uniform_filter(bf, 2 * Rc + 1)
        yy, xx = np.mgrid[0:ly, 0:lx]
        vil = np.zeros((ly, lx), bool)
        for la, lo, r, _n in COUNTRY.get('villages', []):
            px_, py_ = pix(la, lo); vil |= np.hypot(xx - px_, yy - py_) * LAND_M < r
        rm = Image.new('L', (lx, ly), 0); rd = ImageDraw.Draw(rm)
        for e in E: rd.line([pix(a, o) for a, o in zip(e['lat'], e['lon'])], fill=1, width=1)
        # a suburb is a net of streets (a subdivision) or a road lined with houses; a farm road has a house every few
        # hundred metres and the land between is open (the old test, built share alone, made every road with a few
        # houses on it a suburb)
        W2 = int(250 / LAND_M) * 2 + 1
        road_f = ndimage.uniform_filter(np.asarray(rm, dtype=np.float32), W2)
        hc = np.zeros((ly, lx), np.float32)
        for b in kept:
            P = [pix(lat0 + qa * UNIT, lon0 + qo * UNIT) for qa, qo in b['ring']]
            hx, hy = int(sum(p[0] for p in P) / len(P)), int(sum(p[1] for p in P) / len(P))
            if 0 <= hx < lx and 0 <= hy < ly and b['kind'] == 1: hc[hy, hx] += 1
        house_f = ndimage.uniform_filter(hc, W2)
        road_mha = road_f * 1e4 / LAND_M ** 2 * LAND_M   # m of road per hectare
        per100 = house_f / np.maximum(road_f, 1e-6) / LAND_M * 100   # houses per 100 m of road
        farm = (road_mha < COUNTRY.get('farmRoadMHa', 60)) & (per100 < COUNTRY.get('farmHousesPer100m', 2.2)) & (dens < .03)
        farm = ndimage.binary_closing(ndimage.binary_opening(farm, iterations=4), iterations=4) & ~vil
        zone = np.where(vil, 1, np.where(farm, 3, 2)).astype(np.uint8)   # 1 village, 2 suburb, 3 farm
        d_road = ndimage.distance_transform_edt(np.asarray(rm) == 0) * LAND_M
        d_bld = ndimage.distance_transform_edt(bf == 0) * LAND_M
        fields = farm & np.isin(L, (1, 7)) & un & (slope <= .12)   # (un: land OSM leaves untagged — not a park or a lawn)
        fields = (fields | ((F == 1) | (F == 2)) & ~np.isin(L, (3, 4))) & (d_road > 9) & (d_bld > 12)
        lab, nlab = ndimage.label(fields)
        rng = np.random.default_rng(7)
        min_cells = COUNTRY.get('fieldMinHa', .6) * 1e4 / LAND_M ** 2
        fmin, fmax = COUNTRY.get('fieldM', [170, 330])
        nf = Counter()
        for k, sl in enumerate(ndimage.find_objects(lab), 1):
            if sl is None: continue
            m = lab[sl] == k
            if m.sum() < min_cells: continue
            ys, xs = np.nonzero(m); E_ = xs.astype(np.float64); N_ = -ys.astype(np.float64)
            cov = np.cov(np.vstack([E_ - E_.mean(), N_ - N_.mean()])) if len(xs) > 2 else np.eye(2)
            w_, v_ = np.linalg.eigh(cov); ax = v_[:, 1]
            th = math.atan2(ax[1], ax[0])
            u = (E_ * ax[0] + N_ * ax[1]) * LAND_M; v = (-E_ * ax[1] + N_ * ax[0]) * LAND_M
            A, B = rng.uniform(fmin, fmax), rng.uniform(fmin, fmax) * 1.3
            iv = np.floor((v - v.min()) / B).astype(int)
            shift = rng.uniform(0, A, iv.max() + 2)   # each strip's fields offset from the next (not a chequerboard)
            iu = np.floor((u - u.min() + shift[iv]) / A).astype(int)
            # a field too thin at the end of the strip joins its neighbour
            if (u.max() - u.min()) % A < A * .4: iu = np.minimum(iu, max(0, iu.max() - 1))
            if (v.max() - v.min()) % B < B * .4: iv = np.minimum(iv, max(0, iv.max() - 1))
            fid = iu * 1000 + iv
            d4 = int(round(math.degrees(th) / 45)) % 4   # rows along the long axis: 0 east-west, 1 NE, 2 north-south, 3 NW
            sub = L[sl]
            for f in np.unique(fid):
                sel = fid == f
                hay = bool(np.mean(F[sl][ys[sel], xs[sel]] == 2) > .5)
                r_ = rng.random()
                code = 28 if hay or r_ < .35 else 20 + d4 if r_ < .73 else 24 + d4   # (20-29: CNY's; SKAN's WorldCover fields are 10-12)
                sub[ys[sel], xs[sel]] = code; nf['hay' if code == 28 else 'corn' if code < 24 else 'grain'] += 1
            # hedgerows on some of the lines between fields (trees: the woods' code, one cell wide)
            for axis, idx in ((0, iu), (1, iv)):
                for line in np.unique(idx)[1:]:
                    if rng.random() > .45: continue
                    edge = idx == line
                    # the first cells of the next field along this line
                    if axis == 0: edge &= ((u - u.min() + shift[iv]) - line * A) < LAND_M * 1.1
                    else: edge &= ((v - v.min()) - line * B) < LAND_M * 1.1
                    sub[ys[edge], xs[edge]] = 2; nf['hedgerows'] += 1
        print(f'  country: zones village {np.mean(zone == 1) * 100:.0f}%, suburb {np.mean(zone == 2) * 100:.0f}%, farm {np.mean(zone == 3) * 100:.0f}%; '
              f'fields {dict(nf)} ({np.isin(L, list(range(20, 29))).mean() * 100:.0f}% of the land)')
        # the buildings by zone: in the farms a mid-size outbuilding is a barn (21; a long modern one, 22), a house with a
        # barn within 120 m a farmhouse (20); in the villages' cores a house is a village house (23: older, two storeys)
        def b_info(b):
            ll = [(lat0 + qa * UNIT, lon0 + qo * UNIT) for qa, qo in b['ring']]
            P = [pix(*p) for p in ll]
            ar = abs(sum(P[i][0] * P[i - 1][1] - P[i - 1][0] * P[i][1] for i in range(len(P)))) / 2 * LAND_M ** 2
            cx_, cy_ = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            return P, ar, min(lx - 1, max(0, int(cx_))), min(ly - 1, max(0, int(cy_)))
        barns, kc = [], Counter()
        # farmsteads: the farm zone's buildings within 70 m of each other; the house is the one tagged a house, else the
        # house-sized one nearest the road; the rest barns (21; over 900 m², a long modern barn, 22), or sheds (24) under 90 m²
        info = [b_info(b) for b in kept]
        fz = [k for k, b in enumerate(kept) if b['kind'] in (1, 2, 3) and zone[info[k][3], info[k][2]] == 3 and kept[k]['h'] < 12]
        par = {k: k for k in fz}
        def root(k):
            while par[k] != k: par[k] = par[par[k]]; k = par[k]
            return k
        cg = defaultdict(list)
        for k in fz: cg[(info[k][2] // 12, info[k][3] // 12)].append(k)
        for k in fz:
            ix, iy = info[k][2], info[k][3]
            for a_ in (-1, 0, 1):
                for c_ in (-1, 0, 1):
                    for j in cg.get((ix // 12 + a_, iy // 12 + c_), ()):
                        if j > k and math.hypot(info[j][2] - ix, info[j][3] - iy) * LAND_M < 70: par[root(j)] = root(k)
        groups = defaultdict(list)
        for k in fz: groups[root(k)].append(k)
        for g in groups.values():
            if len(g) == 1:
                k = g[0]
                if info[k][1] > 400: kept[k]['kind'] = 21 if info[k][1] <= 900 else 22; barns.append((info[k][2], info[k][3], info[k][0]))
                continue
            homes = [k for k in g if kept[k]['bt'] == 'house'] or [k for k in g if 70 <= info[k][1] <= 320]
            house = min(homes, key=lambda k: d_road[info[k][3], info[k][2]]) if homes else None
            got = False
            for k in g:
                if k == house: continue
                ar = info[k][1]
                if ar >= 90 and kept[k]['bt'] != 'house':
                    kept[k]['kind'] = 21 if ar <= 900 else 22; barns.append((info[k][2], info[k][3], info[k][0])); got = True
                elif ar < 90: kept[k]['kind'] = 24   # a shed (cny-farms.js: a small gable of boards)
            if house is not None:
                kept[house]['kind'] = 20 if got else 1
        for b, (P, ar, ix, iy) in zip(kept, info):
            if b['kind'] == 1 and zone[iy, ix] == 1: b['kind'] = 23
        kc = Counter(b['kind'] for b in kept)
        # farmyards: gravel and packed earth round the barns
        ym = Image.new('L', (lx, ly), 0); yd = ImageDraw.Draw(ym)
        for _, _, P in barns: yd.polygon(P, fill=1)
        yard = ndimage.binary_dilation(np.asarray(ym) > 0, iterations=int(10 / LAND_M)) & ~np.isin(L, (3, 4)) & (d_road > 5)
        L[yard] = 29
        # the Erie Canal's corridor (user, 22 Nov: "wooded, with a few stretches open into fields"): grass banks to 14 m
        # from its line (the towpath, the berm), woods beyond to 70 m — but for a stretch in five or so, open to the
        # fields; yards, buildings and water left as they are
        cm = Image.new('L', (lx, ly), 0); cd_ = ImageDraw.Draw(cm)
        for nd, t in ways.values():
            if t.get('waterway') == 'canal' and t.get('bridge') != 'aqueduct' and not t.get('tunnel'):
                pts = [nodes[r] for r in nd if r in nodes]
                if len(pts) > 1: cd_.line([pix(*q_) for q_ in pts], fill=1, width=1)
        if np.asarray(cm).any():
            d_can = ndimage.distance_transform_edt(np.asarray(cm) == 0) * LAND_M
            yy2, xx2 = np.mgrid[0:ly, 0:lx]
            # open stretches: a smooth noise along the land (cells of ~500 m), the top fifth of it
            rs = np.random.default_rng(11).random((ly // 80 + 3, lx // 80 + 3)).astype(np.float32)
            op = ndimage.zoom(rs, (ly / (rs.shape[0] - 2), lx / (rs.shape[1] - 2)), order=3)[:ly, :lx]
            soft = np.isin(L, (1, 7, 28) + tuple(range(20, 28)))
            L[(d_can < 14) & (soft | (L == 2))] = 1
            L[(d_can >= 14) & (d_can < 70) & soft & (op < .78)] = 2
            print(f'  canal corridor: woods {np.mean((d_can >= 14) & (d_can < 70) & (L == 2)) / max(np.mean((d_can >= 14) & (d_can < 70)), 1e-9) * 100:.0f}% of its band')
        print(f'  country buildings: farmhouses {kc[20]}, barns {kc[21]}, long barns {kc[22]}, sheds {kc[24]}, village houses {kc[23]}')
    img = Image.fromarray(L)
    print(f'  land (share): ' + ', '.join(f'{n} {np.mean(L == c) * 100:.0f}%' for c, n in [(0, 'paved'), (1, 'grass'), (2, 'woods'), (3, 'water'), (4, 'building'), (6, 'plaza'), (8, 'yards'), (10, 'crops'), (11, 'pasture/hay'), (12, 'wetland')] if np.any(L == c)))

    # 3. trees, the street kit
    trees = []
    for i, t in ntags.items():
        if t.get('natural') == 'tree' and i in nodes:
            la, lo = nodes[i]
            if gs < la < gn and gw < lo < ge and way_dist(la, lo, REACH) < REACH: trees += q(la, lo)
    if CFG.get('treeRows'):
        # (NYC: OSM's tree rows — the Mall's elms, the allées — a tree every treeRowM along each)
        step, nrow = CFG.get('treeRowM', 9), 0
        for nd, t in ways.values():
            if t.get('natural') != 'tree_row': continue
            pts = [nodes[i] for i in nd if i in nodes]
            for a, b in zip(pts, pts[1:]):
                L = math.hypot((b[0] - a[0]) * ky, (b[1] - a[1]) * kx); k = max(1, round(L / step))
                for j in range(k):
                    la, lo = a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k
                    if gs < la < gn and gw < lo < ge and way_dist(la, lo, REACH) < REACH: trees += q(la, lo); nrow += 1
        print(f'  tree rows: {nrow} trees')
    allee_pts = []
    for al in CFG.get('allees', []):
        # (NYC: the Mall — four rows of American elms over Literary Walk; a tree every everyM at each offset, both sides)
        nal = 0
        for wid_, (nd, t) in ways.items():
            if ('way' in al and str(wid_) != al['way']) or ('way' not in al and t.get('name') != al['name']) or 'highway' not in t: continue
            pts = [nodes[i] for i in nd if i in nodes]
            for a, b in zip(pts, pts[1:]):
                dy, dx = (b[0] - a[0]) * ky, (b[1] - a[1]) * kx; L = math.hypot(dx, dy)
                if L < 1: continue
                k = max(1, round(L / al.get('everyM', 8))); ny, nx = dx / L, -dy / L
                for j in range(k):
                    la, lo = a[0] + (b[0] - a[0]) * (j + .5) / k, a[1] + (b[1] - a[1]) * (j + .5) / k
                    for off in al['offsetsM']: trees += q(la + ny * off / ky, lo + nx * off / kx); allee_pts.append([round(la + ny * off / ky, 6), round(lo + nx * off / kx, 6)]); nal += 1
        print(f"  allée {al.get('name', al.get('way'))}: {nal} trees")
    kit = street_kit.extract(nodes, ntags, ways, q, way_dist, radius=REACH)

    # 4. what each PGH edge is made of: the nearest OSM highway (same name preferred) at each sample
    seg = defaultdict(list)
    for wid, (nd, t) in ways.items():
        if 'highway' not in t or t.get('area') == 'yes': continue
        pts = [nodes[i] for i in nd if i in nodes]
        for a, b in zip(pts, pts[1:]):
            for la in (a[0], b[0], (a[0] + b[0]) / 2):
                for lo in (a[1], b[1], (a[1] + b[1]) / 2):
                    seg[(round(la * 2000), round(lo * 2000))].append((wid, a, b))
    def nearest_way(la, lo, name):
        x, y = loc(la, lo); best = None
        seen = set()
        for a_ in (-1, 0, 1):
            for b_ in (-1, 0, 1):
                for wid, a, b in seg.get((round(la * 2000) + a_, round(lo * 2000) + b_), ()):
                    if (wid, a, b) in seen: continue
                    seen.add((wid, a, b))
                    ax, ay = loc(*a); bx, by = loc(*b); dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1
                    u = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L2)); d = math.hypot(ax + dx * u - x, ay + dy * u - y)
                    t = ways[wid][1]
                    if t.get('name', '') != name and name: d += 4   # the same street first
                    if best is None or d < best[0]: best = (d, wid, (dx, dy))
        return best if best and best[0] < 12 else None
    edges, scount = {}, Counter()
    for e in E:
        codes, ow, lanes, walk = [], Counter(), Counter(), Counter()
        n = len(e['lat'])
        for i in range(n):
            hit = nearest_way(e['lat'][i], e['lon'][i], e['name'])
            if not hit: codes.append(None); continue
            t = ways[hit[1]][1]
            s = t.get('surface')
            code = SURF_OF.get(s, 0 if e['kind'] != 'path' or not s else 0)
            # CNY's trails: the Erie Canalway Trail is stone dust through Camillus (user, 22 Nov: "gravel" for the path),
            # and a trail OSM gives no surface is gravel in the country, not asphalt
            if CITY != 'pgh' and e['kind'] == 'path' and (not s or re.search(r'Canalway|Towpath', e['name'] or '', re.I)): code = 5
            # (a map's own surfaces by way name, config surfaceByName — Out West's Butte Valley gravel roads, 26 Nov 2026)
            if e['name'] in CFG.get('surfaceByName', {}): code = SURF.index(CFG['surfaceByName'][e['name']])
            codes.append(code)
            # one-way, against or along this edge's direction
            if not CFG.get('bothWays') and (t.get('oneway') in ('yes', '1', '-1') or t.get('highway') in ('motorway', 'motorway_link')):   # (NYC, user 25 Nov: the drives free both ways)
                i1 = min(n - 1, i + 1); i0 = max(0, i - 1)
                ex, ey = (e['lon'][i1] - e['lon'][i0]) * kx, (e['lat'][i1] - e['lat'][i0]) * ky
                along = ex * hit[2][0] + ey * hit[2][1]
                sgn = (1 if along >= 0 else -1) * (-1 if t.get('oneway') == '-1' else 1)
                ow[sgn] += 1
            else: ow[0] += 1
            try: lanes[int(t.get('lanes', '0').split(';')[0])] += 1
            except ValueError: pass
            sw = t.get('sidewalk') or t.get('sidewalk:both') and 'both'
            walk[{'both': 2, 'left': 1, 'right': 1, 'separate': 2, 'no': 0, 'none': 0}.get(sw, -1)] += 1
        # surface runs (a run under 3 samples takes its neighbours')
        filled = codes[:]
        for i in range(n):
            if filled[i] is None: filled[i] = next((c for c in filled[i::-1] if c is not None), next((c for c in filled[i:] if c is not None), 0))
        runs = []
        for i, c in enumerate(filled):
            if runs and runs[-1][2] == c: runs[-1][1] = i
            else: runs.append([i, i, c])
        for k in range(1, len(runs) - 1):
            if runs[k][1] - runs[k][0] < 2 and runs[k - 1][2] == runs[k + 1][2]: runs[k][2] = runs[k - 1][2]
        merged = []
        for r in runs:
            if merged and merged[-1][2] == r[2]: merged[-1][1] = r[1]
            else: merged.append(r[:])
        merged = surface_rules.apply(merged, n, e['name'], e['kind'], CFG)   # ([11 Dec] the map's surfaceByKind / unpavedNames: citylib/surface_rules.py)
        for r in merged: scount[SURF[r[2]]] += (r[1] - r[0] + 1) * 10
        rec = {}
        if merged != [[0, n - 1, 0]]: rec['s'] = merged
        if e['name'] in CFG.get('widthByName', {}): rec['w'] = CFG['widthByName'][e['name']]   # (Long Valley's Kerbrume lanes, 5 Dec)
        o = ow.most_common(1)[0][0] if ow else 0
        if o: rec['ow'] = o
        if lanes: rec['lanes'] = lanes.most_common(1)[0][0]
        w = walk.most_common(1)[0][0] if walk else -1
        if w >= 0: rec['walk'] = w
        if rec: edges[e['id']] = rec
    print(f'  edge surfaces (km): {", ".join(f"{k} {v / 1000:.1f}" for k, v in scount.most_common())}; one-way edges {sum(1 for r in edges.values() if r.get("ow"))}')

    # ---- what each edge is, decided here once (the world used to work it out at start, over every building):
    # a trail's width, a riverwalk, a street's sidewalks, and the Pittsburgh map's brick rule
    pools = [(p['level'], p['box']) for p in pgh.get('pools', [])]
    def pool_at(la, lo):
        for lev, bx in pools:
            if bx[0] <= la <= bx[2] and bx[1] <= lo <= bx[3]: return lev
        return pgh.get('waterLevelM', 216.6)
    wet = lambda la, lo: elevation(la, lo) < pool_at(la, lo) + 0.5
    bgrid = defaultdict(list)
    for bi, bb in enumerate(kept):
        ll = [(lat0 + qa * UNIT, lon0 + qo * UNIT) for qa, qo in bb['ring']]
        cla = sum(p[0] for p in ll) / len(ll); clo = sum(p[1] for p in ll) / len(ll)
        x, y = loc(cla, clo); r = max(math.hypot(*(a - c for a, c in zip(loc(*p), (x, y)))) for p in ll)
        bb['c'] = (x, y, r); bgrid[(int(x // 40), int(y // 40))].append(bi)
    def building_near(x, y, d):
        for i in range(int((x - d - 60) // 40), int((x + d + 60) // 40) + 1):
            for j in range(int((y - d - 60) // 40), int((y + d + 60) // 40) + 1):
                for bi in bgrid.get((i, j), ()):
                    cx, cy, r = kept[bi]['c']
                    if math.hypot(cx - x, cy - y) - r < d: return kept[bi]
        return None
    Larr = np.asarray(img)
    def land_at(la, lo):
        px_, py_ = pix(la, lo); i, j = int(round(px_)), int(round(py_))
        return int(Larr[j, i]) if 0 <= i < lx and 0 <= j < ly else 7
    MAIN_TRAIL = re.compile(r'Canalway|Heritage|Allegheny Passage|Eliza Furnace|North Shore Trail|South Side Trail|Station Square Trail|Strip District Trail|Hot Metal|Mon Wharf|^Trail$|Riverwalk|Riverfront', re.I)
    widths = pgh.get('widths', {})
    ke = pgh.get('unit', {}).get('ele', 0.1)
    for e, pe in zip(E, pgh['edges']):
        ele = [v * ke for v in itertools.accumulate(pe['ele'])]
        rec = edges.setdefault(e['id'], {})
        n = len(e['lat']) - 1
        nrm = []
        for i in range(n + 1):
            i0, i1 = max(0, i - 1), min(n, i + 1)
            x0, y0 = loc(e['lat'][i0], e['lon'][i0]); x1, y1 = loc(e['lat'][i1], e['lon'][i1]); l = math.hypot(x1 - x0, y1 - y0) or 1
            nrm.append((-(y1 - y0) / l, (x1 - x0) / l))
        off = lambda i, d: ((e['lat'][i] + nrm[i][1] * d / ky), (e['lon'][i] + nrm[i][0] * d / kx))
        runs = rec.get('s') or [[0, n, 0]]
        code = [0] * (n + 1)
        for r0, r1, c in runs:
            for i in range(r0, r1 + 1): code[i] = c
        if e['kind'] == 'path':
            deck = sum(q - p for p, q in e['bridges'])
            river = sum(1 for i in range(0, n + 1, 2) if any(wet(*off(i, d)) for d in (-22, -12, 12, 22)))
            cnt = len(range(0, n + 1, 2))
            paved = sum(1 for i in range(0, n + 1, 2) if code[i] in (3, 4))
            riverside = river / cnt > 0.4 and deck <= n * 0.5
            if riverside and (paved / cnt > 0.5 or re.search(r'Riverwalk|Riverfront', e['name'] or '', re.I)): rec['w'] = 5.5; rec['rw'] = 1
            elif riverside or MAIN_TRAIL.search(e['name'] or ''): rec['w'] = 3.6
            else: rec['w'] = 2.6
            continue
        if e['kind'] in ('plaza', 'alley'): continue
        half = widths.get(e['kind'], 7) / 2
        urban = shops = cnt = 0
        for i in range(0, n + 1, 2):
            for sd in (-1, 1):
                la, lo = off(i, sd * (half + 6)); cnt += 1
                bb = building_near(*loc(la, lo), 18)
                if bb and land_at(la, lo) in (0, 4, 6, 8):
                    urban += 1
                    if bb['kind'] in (2, 4, 5): shops += 1
        long_deck = any(q - p > n * 0.8 for p, q in e['bridges'])
        if rec.get('walk', -1) != 0 and not long_deck and urban / cnt > 0.45:
            rec['walk'] = 1.8 if e['kind'] == 'residential' else 3.2 if shops / cnt > 0.3 else 2.4
        else: rec.pop('walk', None)
        if e['name'] in CFG.get('walkByName', {}): rec['walk'] = CFG['walkByName'][e['name']]   # (Long Valley's Kerbrume, 7 Dec: the sidewalks run to the house fronts)
        if e['kind'] == 'residential' and CITY == 'pgh':   # (the Pittsburgh map's brick rule: steep side streets)
            run = 0
            for i in range(n + 1):
                i0, i1 = max(0, i - 1), min(n, i + 1)
                g = abs(ele[i1] - ele[i0]) / ((i1 - i0) * 10 or 1)
                run = run + 1 if g >= 0.07 and land_at(e['lat'][i], e['lon'][i]) != 0 else 0
                if run >= 3:
                    for k in range(i - run + 1, i + 1):
                        if code[k] == 0: code[k] = 1
            merged = []
            for i, c in enumerate(code):
                if merged and merged[-1][2] == c: merged[-1][1] = i
                else: merged.append([i, i, c])
            if merged != [[0, n, 0]]: rec['s'] = merged
    for k in [k for k, v in edges.items() if not v]: del edges[k]
    print(f"  edges: {sum(1 for v in edges.values() if v.get('walk'))} with sidewalks, {sum(1 for v in edges.values() if v.get('rw'))} riverwalks, "
          f"{sum(r[1] - r[0] + 1 for v in edges.values() for r in v.get('s', []) if r[2] == 1) * 10 / 1000:.1f} km of brick")

    # ---- by sector (~1.6 km): the world fetches a sector's buildings, trees and furniture as the rider nears it
    DLAT, DLON = 0.0144, 0.019
    sec = lambda la, lo: f'{int((la - gs) // DLAT)}_{int((lo - gw) // DLON)}'
    S = defaultdict(lambda: {'b': [], 't': [], 'p': [], 'l': [], 'n': []})
    for bb in kept:
        ll = [(lat0 + qa * UNIT, lon0 + qo * UNIT) for qa, qo in bb['ring']]
        S[sec(sum(p[0] for p in ll) / len(ll), sum(p[1] for p in ll) / len(ll))]['b'].append(bb)
    for k in range(0, len(trees), 2): S[sec(lat0 + trees[k] * UNIT, lon0 + trees[k + 1] * UNIT)]['t'] += [trees[k], trees[k + 1]]
    un16 = lambda t: list(__import__('struct').unpack(f'<{len(__import__("base64").b64decode(t)) // 2}h', __import__('base64').b64decode(t)))
    un32 = lambda t: list(__import__('struct').unpack(f'<{len(__import__("base64").b64decode(t)) // 4}I', __import__('base64').b64decode(t)))
    if kit.get('points'):
        xy = un16(kit['points']['xy'])
        for i, c in enumerate(kit['points']['kind']): S[sec(lat0 + xy[2 * i] * UNIT, lon0 + xy[2 * i + 1] * UNIT)]['p'] += [c, xy[2 * i], xy[2 * i + 1]]
    if kit.get('lots'):
        st, xy = un32(kit['lots']['starts']), un16(kit['lots']['xy'])
        for k in range(len(st) - 1):
            ring = [(xy[2 * i], xy[2 * i + 1]) for i in range(st[k], st[k + 1])]
            if ring: S[sec(lat0 + sum(p[0] for p in ring) / len(ring) * UNIT, lon0 + sum(p[1] for p in ring) / len(ring) * UNIT)]['l'].append(ring)
    if kit.get('lines'):
        st, xy = un32(kit['lines']['starts']), un16(kit['lines']['xy'])
        for k, c in enumerate(kit['lines']['kind']):
            pts = [(xy[2 * i], xy[2 * i + 1]) for i in range(st[k], st[k + 1])]
            if pts: m = pts[len(pts) // 2]; S[sec(lat0 + m[0] * UNIT, lon0 + m[1] * UNIT)]['n'].append((c, pts))
    SKIPS.report()   # (what was left out; too much of it stops the build before anything is written)
    folder = os.path.join(ROOT, f'routes/cities/{CITY}-city')
    os.makedirs(folder, exist_ok=True)
    for f in glob.glob(os.path.join(folder, '*.json')): os.remove(f)
    sectors = {}
    for key, d in S.items():
        bl = d['b']
        out_s = {
            'buildings': {'count': len(bl), 'h': pack_uint16([b['h'] * 10 for b in bl]), 'mh': pack_uint16([b['mh'] * 10 for b in bl]), 'kind': [b['kind'] for b in bl],
                          'starts': pack_uint32([0] + list(itertools.accumulate(len(b['ring']) for b in bl))), 'xy': pack_int16([v for b in bl for p in b['ring'] for v in p]),
                          'names': {str(k): b['name'] for k, b in enumerate(bl) if b['name']}},
            'trees': pack_int16(d['t']),
            'points': {'kind': d['p'][0::3], 'xy': pack_int16([v for i in range(0, len(d['p']), 3) for v in d['p'][i + 1:i + 3]])},
            'lots': {'starts': pack_uint32([0] + list(itertools.accumulate(len(r) for r in d['l']))), 'xy': pack_int16([v for r in d['l'] for p in r for v in p])},
            'lines': {'kind': [c for c, _ in d['n']], 'starts': pack_uint32([0] + list(itertools.accumulate(len(p) for _, p in d['n']))), 'xy': pack_int16([v for _, pts in d['n'] for p in pts for v in p])},
        }
        json.dump(out_s, open(os.path.join(folder, f's_{key}.json'), 'w'), separators=(',', ':'))
        sectors[key] = len(bl)
    # the land cover: raw codes, gzipped (the world inflates it: DecompressionStream)
    import gzip
    open(os.path.join(ROOT, f'routes/cities/{CITY}-land.bin.gz'), 'wb').write(gzip.compress(img.tobytes(), 9, mtime=0))
    out = {
        'format': 'bikefree-pgh-city-2',
        'attribution': 'Map data © OpenStreetMap contributors (ODbL)',
        'provenance': provenance.block(__file__, [osm_source.source(osm_source.config_date(CFG)), provenance.DEM_SOURCE, 'ESA WorldCover 10 m 2021 v200 (CC BY 4.0)'],
                                       map_id=CITY, osm_date=osm_source.config_date(CFG), box=(gs, gw, gn, ge)),
        'note': 'tools/pgh_city.py: the Pittsburgh map\'s city data over PGH (within 250 m of its ways), in sectors fetched as the rider nears them',
        'origin': [lat0, lon0], 'unit': UNIT, 'surfaces': SURF,
        'land': {'west': gw, 'south': gs, 'east': ge, 'north': gn, 'nx': lx, 'ny': ly, 'm': LAND_M, 'file': f'routes/cities/{CITY}-land.bin.gz'},
        'sectors': {'south': gs, 'west': gw, 'dlat': DLAT, 'dlon': DLON, 'folder': f'routes/cities/{CITY}-city', 'pointKinds': kit.get('pointKinds', []), 'lineKinds': kit.get('lineKinds', []), 'list': sectors},
        'edges': edges,
    }
    if allee_pts: out['allee'] = allee_pts   # (the allées' planned trees: tools/qc-park.js counts how many stand)
    path = os.path.join(ROOT, f'routes/cities/{CITY}-city.json')
    json.dump(out, open(path, 'w'), separators=(',', ':'))
    tot = sum(os.path.getsize(f) for f in glob.glob(os.path.join(folder, '*.json')))
    print(f'  wrote routes/cities/{CITY}-city.json ({os.path.getsize(path) / 1e3:.0f} KB), {len(sectors)} sectors ({tot / 1e6:.1f} MB), '
          f'{CITY}-land.bin.gz ({os.path.getsize(os.path.join(ROOT, f"routes/cities/{CITY}-land.bin.gz")) / 1e3:.0f} KB): {len(kept)} buildings, {len(trees) // 2} trees')


if __name__ == '__main__':
    main()
