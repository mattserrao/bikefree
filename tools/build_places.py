#!/usr/bin/env python3
"""Bake the real places along a route from OpenStreetMap, for the real-place toolbox kits.

  python3 tools/fetch_osm_corridor.py <id>      # first: the map data in the corridor
  python3 tools/build_places.py <id>            # then: routes/scenes/<id>-places.bin.gz

Reads   tools/.cache/osm-<id>/features.json, routes/parks/<id>.gpx, routes/scenes/<id>.json ("places": settings)
Writes  routes/scenes/<id>-places.bin.gz ("bikefree-places-1", the BFTG container of js/terrain-grid.js):
  landcover   a 20 m class grid over the mapped corridor (uint8 rows, raw bytes):
                0 unknown · 1 broadleaf wood · 2 conifer wood · 3 mixed wood · 4 meadow/grass · 5 farmland
                6 scrub/heath · 7 bare rock · 8 scree · 9 glacier · 10 built-up · 11 water · 12 orchard · 13 pasture
              read by landscape/real-terrain.js (vegetation: forest where the map has woods, open where it has
              meadows, farmland and rock)
  buildings   footprints within `buildingsM` of the road, sorted along it:
              [lat, lon, [dx, dz, …] (decimetres from the centre, x east, z south), levels, kind, roof, height,
               metres along the route, metres off it, (name: churches, chapels, hotels, public)]
              read by structures/footprints.js
  lifts       aerialways within `liftsM`: { kind, pts: [[lat, lon]…] }, read by structures/resort.js
  power       power lines within `powerM` of the road: { kind, pts }, read by structures/cables.js (poles and wires)
  dams        dams within 1.5 km of the road: { name, pts }, read by structures/dam.js

Settings ("places" in the scene): buildingsM (400), liftsM (3000), powerM (300), landcoverCellM (20),
  footprints (["osm"]; add "ms" for the Microsoft footprints of tools/fetch_open_landdata.py where OSM is thin),
  landcover ("osm"; "worldcover" fills the cells OSM leaves unknown from ESA WorldCover).
Data © OpenStreetMap contributors (ODbL); Microsoft Global ML Building Footprints (ODbL); ESA WorldCover 2021 (CC BY 4.0).
"""
import base64, gzip, json, math, os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from fetch_osm_corridor import route_points, RouteIndex, hv  # noqa: E402
from citylib import provenance  # noqa: E402

KINDS = ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin']
ROOFS = ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion']
LC = {'broadleaved': 1, 'needleleaved': 2, 'mixed': 3}


def kind_of(t):
    b = t.get('building', 'yes')
    if b in ('church', 'cathedral') or (t.get('amenity') == 'place_of_worship' and b != 'chapel'):
        return 'church'
    if b == 'chapel':
        return 'chapel'
    if b in ('apartments', 'residential', 'dormitory'):
        return 'apartments'
    if b == 'hotel' or t.get('tourism') in ('hotel', 'chalet', 'apartment', 'hostel'):
        return 'hotel'
    if b in ('farm', 'farm_auxiliary'):
        return 'farm'
    if b in ('barn', 'stable', 'cowshed', 'sty'):
        return 'barn'
    if b in ('shed', 'hut', 'cabin', 'roof', 'carport', 'kiosk', 'service', 'transformer_tower'):
        return 'shed'
    if b in ('garage', 'garages'):
        return 'garage'
    if b in ('commercial', 'retail', 'supermarket', 'office'):
        return 'commercial'
    if b in ('public', 'school', 'civic', 'government', 'townhall', 'train_station', 'hospital', 'sports_hall', 'gymnasium'):
        return 'public'
    if b in ('industrial', 'warehouse', 'factory'):
        return 'industrial'
    if b == 'ruins':
        return 'ruin'
    return 'house'


def landcover_class(t):
    lu, nat, lei = t.get('landuse'), t.get('natural'), t.get('leisure')
    if lu == 'forest' or nat == 'wood':
        return LC.get(t.get('leaf_type'), 3)
    if nat == 'glacier':
        return 9
    if nat == 'scree' or nat == 'shingle':
        return 8
    if nat in ('bare_rock', 'cliff', 'rock'):
        return 7
    if nat in ('scrub', 'heath'):
        return 6
    if nat == 'water' or t.get('water'):
        return 11
    if lu in ('residential', 'commercial', 'industrial', 'retail', 'construction', 'garages', 'railway') or t.get('amenity') == 'parking':
        return 10
    if lu in ('orchard', 'vineyard'):
        return 12
    if lu in ('meadow', 'grass', 'village_green', 'recreation_ground') or nat == 'grassland' or lei in ('park', 'golf_course', 'pitch'):
        return 4
    if lu == 'farmland':
        return 5
    if lu == 'pasture' or nat == 'fell':
        return 13
    return 0


# draw order: broad covers first, then the specific (a meadow inside a wood, a village inside farmland)
ORDER = [3, 1, 2, 13, 5, 4, 12, 6, 8, 7, 9, 10, 11]


def simplify(ring, tol):
    """Douglas–Peucker on a closed ring of (x, z) metres (first point repeated at the end). Returns the open ring."""
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    if len(pts) <= 4:
        return pts
    def dp(chain):
        if len(chain) < 3:
            return chain
        (ax, az), (bx, bz) = chain[0], chain[-1]
        L = math.hypot(bx - ax, bz - az) or 1e-9
        best, bi = -1, 0
        for i in range(1, len(chain) - 1):
            px, pz = chain[i]
            d = abs((bx - ax) * (pz - az) - (bz - az) * (px - ax)) / L
            if d > best:
                best, bi = d, i
        if best < tol:
            return [chain[0], chain[-1]]
        return dp(chain[:bi + 1])[:-1] + dp(chain[bi:])
    # split the ring at the point farthest from the first
    far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    a = dp(pts[:far + 1])
    b = dp(pts[far:] + [pts[0]])
    out = a[:-1] + b[:-1]
    return out if len(out) >= 3 else pts


def split_lots(poly, min_area, lot_m, seed):
    """[ascenso polish, 12 Dec] A merged footprint (a terrace the ML footprints drew as one outline) cut into house lots:
    strips across its long axis lot_m = [min, max] metres wide (each from the footprint's own seed), clipped from the
    outline. Returns a list of (polygon, centre offset); the polygon as given when it is small or not long."""
    def area_of(p):
        return 0.5 * abs(sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(p, p[1:] + p[:1])))
    pts = poly[:-1] if len(poly) > 3 and poly[0] == poly[-1] else poly[:]
    a = area_of(pts)
    if a < min_area or len(pts) < 3:
        return [(poly, (0.0, 0.0))]
    # the long axis: the minimum-area rectangle's longer side (rotating each edge)
    best = None
    for i in range(len(pts)):
        (ax, az), (bx, bz) = pts[i], pts[(i + 1) % len(pts)]
        L = math.hypot(bx - ax, bz - az)
        if L < .5:
            continue
        ux, uz = (bx - ax) / L, (bz - az) / L
        us = [x * ux + z * uz for x, z in pts]; vs = [-x * uz + z * ux for x, z in pts]
        ar = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or ar < best[0]:
            best = (ar, ux, uz, max(us) - min(us), max(vs) - min(vs))
    if best is None:
        return [(poly, (0.0, 0.0))]
    _, ux, uz, lu, lv = best
    if lv > lu:
        ux, uz, lu, lv = -uz, ux, lv, lu
    if lu < lot_m[1] * 1.4:
        return [(poly, (0.0, 0.0))]
    us = [x * ux + z * uz for x, z in pts]
    u0, u1 = min(us), max(us)
    rnd = (seed * 2654435761) & 0xffffffff
    def r():
        nonlocal rnd
        rnd = (rnd * 1664525 + 1013904223) & 0xffffffff
        return rnd / 4294967296
    cuts = [u0]
    while cuts[-1] < u1 - lot_m[0]:
        cuts.append(cuts[-1] + lot_m[0] + r() * (lot_m[1] - lot_m[0]))
    cuts[-1] = u1
    if u1 - cuts[-2] < lot_m[0] * .6 and len(cuts) > 2:
        cuts.pop(-2)
    def clip(p, k, c):
        # keep the side where (x*ux + z*uz) * k >= c * k
        out = []
        for i in range(len(p)):
            P, Q = p[i], p[(i + 1) % len(p)]
            dp, dq = (P[0] * ux + P[1] * uz - c) * k, (Q[0] * ux + Q[1] * uz - c) * k
            if dp >= 0:
                out.append(P)
            if (dp >= 0) != (dq >= 0):
                t = dp / (dp - dq)
                out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
        return out
    lots = []
    for a0, a1 in zip(cuts, cuts[1:]):
        piece = clip(clip(pts, 1, a0), -1, a1)
        if len(piece) < 3 or area_of(piece) < 10:
            continue
        cx = sum(x for x, _ in piece) / len(piece); cz = sum(z for _, z in piece) / len(piece)
        lots.append(([(x - cx, z - cz) for x, z in piece] + [(piece[0][0] - cx, piece[0][1] - cz)], (cx, cz)))
    return lots or [(poly, (0.0, 0.0))]


def main():
    rid = sys.argv[1]
    scene = json.load(open(os.path.join(ROOT, 'routes', 'scenes', f'{rid}.json')))
    cfg = {'buildingsM': 400, 'liftsM': 3000, 'powerM': 300, 'landcoverCellM': 20, **scene.get('places', {})}
    feat_path = os.path.join(ROOT, 'tools', '.cache', f'osm-{rid}', 'features.json')
    feat = json.load(open(feat_path))
    pts = route_points(rid)
    idx = RouteIndex(pts)
    lat0 = sum(p[0] for p in pts) / len(pts)
    mlat, mlon = 110540.0, 111320.0 * math.cos(math.radians(lat0))

    # ---- land cover: a 20 m grid over the corridor box
    corridor = scene.get('osm', {}).get('corridorM', 1500)
    north = max(p[0] for p in pts) + corridor / mlat
    south = min(p[0] for p in pts) - corridor / mlat
    west = min(p[1] for p in pts) - corridor / mlon
    east = max(p[1] for p in pts) + corridor / mlon
    cell = cfg['landcoverCellM']
    nx, ny = int((east - west) * mlon / cell) + 1, int((north - south) * mlat / cell) + 1
    img = Image.new('L', (nx, ny), 0)
    draw = ImageDraw.Draw(img)
    to_px = lambda la, lo: ((lo - west) * mlon / cell, (north - la) * mlat / cell)
    by_class = {}
    for a in feat['areas']:
        c = landcover_class(a['tags'])
        if c:
            by_class.setdefault(c, []).append(a['ring'])
    for c in ORDER:
        for ring in by_class.get(c, []):
            draw.polygon([to_px(la, lo) for la, lo in ring], fill=c)
    # built-up under every building too (hamlets without a mapped residential area)
    for b in feat['buildings']:
        draw.polygon([to_px(la, lo) for la, lo in b['ring']], fill=10)
    lc = np.asarray(img, dtype=np.uint8)
    # outside the fetched corridor the map says nothing: unknown
    mask = Image.new('L', (nx, ny), 0)
    md = ImageDraw.Draw(mask)
    r = corridor / cell
    for la, lo in pts[::20]:
        x, y = to_px(la, lo)
        md.ellipse([x - r, y - r, x + r, y + r], fill=1)
    lc = np.where(np.asarray(mask) > 0, lc, 0).astype(np.uint8)
    open_dir = os.path.join(ROOT, 'tools', '.cache', f'open-{rid}')
    sources = ['tools/.cache/osm-<id>/features.json (tools/fetch_osm_corridor.py)']
    if cfg.get('landcover') == 'worldcover':
        # [km18, 12 Dec] ESA WorldCover where OSM says nothing: 10 tree → broadleaf, 20 shrub → scrub, 30 grass → pasture,
        # 40 crops → farmland, 50 built → built-up, 60 bare → rock, 80 water, 90 wetland → meadow, 95 mangrove → broadleaf
        wcm = json.load(open(os.path.join(open_dir, 'worldcover.json')))
        wc = np.asarray(Image.open(os.path.join(open_dir, 'worldcover.png')))
        lut = np.zeros(256, np.uint8)
        for k, v in {10: 1, 20: 6, 30: 13, 40: 5, 50: 10, 60: 7, 70: 9, 80: 11, 90: 4, 95: 1, 100: 4}.items(): lut[k] = v
        ys, xs = np.mgrid[0:ny, 0:nx]
        la = north - (ys + .5) * cell / mlat; lo = west + (xs + .5) * cell / mlon
        wx = ((lo - wcm['west']) / wcm['dx']).astype(int).clip(0, wcm['nx'] - 1)
        wy = ((la - wcm['north']) / wcm['dy']).astype(int).clip(0, wcm['ny'] - 1)
        fill = lut[wc[wy, wx]]
        # water only where OSM maps it (WorldCover's 10 m water flags the odd tank and shadow)
        fill = np.where(fill == 11, 4, fill)
        lc = np.where((lc == 0) & (np.asarray(mask) > 0), fill, lc).astype(np.uint8)
        sources.append('tools/.cache/open-<id>/worldcover.png (ESA WorldCover 2021 v200, CC BY 4.0)')
    # [new regions 2, 22 Dec 2026] places.recast [{ from: [classes], to, fromM, toM, keep, patchM, offM }]: open land the satellite takes for something else (tea gardens under their
    # shade trees read as forest), along a stretch of the road; keep: the share left as it was, in patches; only where the map itself says nothing (mapped: there too)
    for q in cfg.get('recast', []):
        im = Image.new('L', (nx, ny), 0); dr = ImageDraw.Draw(im)
        for c in ORDER:
            for ring in by_class.get(c, []): dr.polygon([to_px(la, lo) for la, lo in ring], fill=1)
        from scipy import ndimage
        R_ = np.array([(to_px(la, lo)[1], to_px(la, lo)[0]) for la, lo in pts]); L_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R_[:, 0]), np.diff(R_[:, 1])) * cell)])
        seed = np.full((ny, nx), -1.); [seed.__setitem__((min(ny - 1, max(0, int(y))), min(nx - 1, max(0, int(x)))), m) for (y, x), m in zip(R_, L_)]
        d, (iy, ix) = ndimage.distance_transform_edt(seed < 0, return_indices=True); at = seed[iy, ix]
        nz = ndimage.gaussian_filter(np.random.default_rng(q.get('seed', 5)).standard_normal((ny, nx)), q.get('patchM', 160) / cell / 2.2); wood = nz > np.quantile(nz, 1 - q.get('keep', .2))
        hit = np.isin(lc, q['from']) & ((np.asarray(im) == 0) | bool(q.get('mapped'))) & (at >= q.get('fromM', 0)) & (at <= q.get('toM', 1e9)) & ~wood & (d * cell < q.get('offM', 1e9))
        lc = np.where(hit, q['to'], lc).astype(np.uint8); print(f'  recast {q["from"]} → {q["to"]}: {hit.mean() * 100:.0f}% of the box')
    # [central park, 19 Dec 2026] places.lawn: a ring of mown grass (a city park, its trees planted one by one): all in it but water and rock is meadow
    if cfg.get('lawn'):
        lm = Image.new('L', (nx, ny), 0); ImageDraw.Draw(lm).polygon([to_px(la, lo) for la, lo in cfg['lawn']], fill=1)
        lc = np.where((np.asarray(lm) > 0) & (lc != 11) & (lc != 7), 4, lc).astype(np.uint8)
    counts = np.bincount(lc.ravel(), minlength=14)
    names = ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture']
    known = counts[1:].sum() or 1
    print(f'{rid}: land cover {nx}×{ny} @ {cell} m; ' + ', '.join(f'{names[i]} {counts[i] / known * 100:.0f}%' for i in range(1, 14) if counts[i]))

    # ---- buildings near the road
    buildings = []
    allb = list(feat['buildings'])
    if 'ms' in cfg.get('footprints', ['osm']):
        # [km18, 12 Dec] Microsoft footprints where OSM has none: one is dropped when its centre falls inside (or within
        # 3 m of the centre of) a mapped building
        ms = json.load(open(os.path.join(open_dir, 'ms-footprints.json')))['buildings']
        grid = {}
        for b in feat['buildings']:
            r = b['ring']; la = sum(p[0] for p in r) / len(r); lo = sum(p[1] for p in r) / len(r)
            grid.setdefault((round(la * 2000), round(lo * 2000)), []).append((la, lo, r))
        def inside(la, lo, r):
            c = False
            for (a0, o0), (a1, o1) in zip(r, r[1:] + r[:1]):
                if (a0 > la) != (a1 > la) and lo < (o1 - o0) * (la - a0) / (a1 - a0 + 1e-15) + o0: c = not c
            return c
        added = 0
        for m in ms:
            r = m['ring']; la = sum(p[0] for p in r) / len(r); lo = sum(p[1] for p in r) / len(r)
            key = (round(la * 2000), round(lo * 2000)); hit = False
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for a, o, rr in grid.get((key[0] + dx, key[1] + dy), []):
                        if hv((la, lo), (a, o)) < 3 or inside(la, lo, rr): hit = True
            if not hit: allb.append({'ring': r, 'tags': {'building': 'yes', 'source': 'ms'}}); added += 1
        print(f'  + {added} Microsoft footprints ({len(ms) - added} already mapped)')
        sources.append('tools/.cache/open-<id>/ms-footprints.json (Microsoft Global ML Building Footprints, ODbL)')
    for x in cfg.get('extra', []): allb.append({'ring': [list(p) for p in x['ring']], 'tags': {'building': 'apartments', 'building:levels': str(x.get('levels', 6))}, 'extra': True})   # [spain] a plain outline for one whose own the kit can't follow
    for b in allb:
        ring = b['ring']
        la = sum(p[0] for p in ring[:-1]) / max(1, len(ring) - 1)
        lo = sum(p[1] for p in ring[:-1]) / max(1, len(ring) - 1)
        s, d = idx.near(la, lo, cfg.get('reachCells', 3))      # (cells of 200 m: 3 finds the road up to 600–800 m off)
        # [peru-bolivia] "none": [[lat, lon, radiusM]]: no buildings there (ruins drawn by a kit of their own)
        if not b.get('extra') and any(math.hypot((la - a) * 111320, (lo - b) * 111320 * math.cos(math.radians(a))) < c for a, b, c in cfg.get('none', [])): continue
        if s is None or d > cfg['buildingsM']:
            continue
        xy = [((p[1] - lo) * mlon, (la - p[0]) * mlat) for p in ring]   # x east, z south
        area = 0.5 * abs(sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(xy, xy[1:])))
        if area < 6:
            continue
        poly = simplify(xy, .6 if area < 400 else 1.2)
        t = b['tags']
        # [ascenso polish, 12 Dec] places.splitLots: { minAreaM2, lotM: [min, max] } — the ML footprints' merged terraces
        # cut into house lots (each its own building: height, colour, roofline); OSM's own buildings are kept whole
        SL = cfg.get('splitLots')
        if SL and t.get('source') == 'ms':
            lots = split_lots(poly, SL.get('minAreaM2', 120), SL.get('lotM', [5, 8]), int(abs(la * 1e6)) ^ int(abs(lo * 1e6)))
        else:
            lots = [(poly, (0.0, 0.0))]
        for poly, (ox, oz) in lots:
            lla, llo = la - oz / mlat, lo + ox / mlon
            if len(lots) > 1:
                s2, d2 = idx.near(lla, llo, 3)
                if s2 is None:
                    continue
            else:
                s2, d2 = s, d
            emit(buildings, b, t, poly, lla, llo, s2, d2)
    buildings.sort(key=lambda e: e[7])
    print(f'  {len(buildings)} buildings within {cfg["buildingsM"]} m of the road; kinds ' +
          ', '.join(f'{k} {sum(1 for e in buildings if e[4] == i)}' for i, k in enumerate(KINDS) if any(e[4] == i for e in buildings)))
    _after_buildings(cfg, feat, idx, rid, north, south, west, east, cell, nx, ny, mlat, mlon, lc, names, sources, feat_path, buildings)


def emit(buildings, b, t, poly, la, lo, s, d):
    if True:
        kind = kind_of(t)
        lv = t.get('building:levels')
        try:
            lv = max(1, min(20, int(float(lv))))
        except (TypeError, ValueError):
            lv = 0
        hgt = t.get('height')
        try:
            hgt = round(float(str(hgt).replace('m', '').strip()), 1)
        except (TypeError, ValueError):
            hgt = 0
        roof = t.get('roof:shape')
        roof = ROOFS.index(roof) if roof in ROOFS else -1
        entry = [round(la, 6), round(lo, 6), [round(c * 10) for xz in poly for c in xz], lv, KINDS.index(kind), roof, hgt, round(s), round(d)]
        if t.get('name') and kind in ('church', 'chapel', 'hotel', 'public'):
            entry.append(t['name'])
        buildings.append(entry)


def _after_buildings(cfg, feat, idx, rid, north, south, west, east, cell, nx, ny, mlat, mlon, lc, names, sources, feat_path, buildings):

    # ---- lifts and power lines
    lifts, power = [], []
    for l in feat['lines']:
        t = l['tags']
        p = l['pts']
        if 'aerialway' in t and t['aerialway'] not in ('station', 'pylon', 'zip_line', 'goods'):
            near = min(idx.near(a, b, 16)[1] or 1e9 for a, b in p[::max(1, len(p) // 6)])
            if near < cfg['liftsM']:
                lifts.append({'kind': t['aerialway'], 'name': t.get('name', ''), 'pts': [[round(a, 6), round(b, 6)] for a, b in p]})
        if t.get('power') in ('line', 'minor_line'):
            near = min(idx.near(a, b, 3)[1] or 1e9 for a, b in p[::max(1, len(p) // 8)])
            if near < cfg['powerM']:
                power.append({'kind': t['power'], 'pts': [[round(a, 6), round(b, 6)] for a, b in p]})
    dams = []
    for l in feat['lines']:
        t = l['tags']
        if t.get('waterway') == 'dam' or t.get('man_made') == 'dam':
            p = l['pts']
            near = min(idx.near(a, b, 16)[1] or 1e9 for a, b in p)
            if near < 1500 and len(p) >= 2:
                dams.append({'name': t.get('name', ''), 'pts': [[round(a, 6), round(b, 6)] for a, b in p]})
    print(f'  {len(lifts)} lifts, {len(power)} power lines, {len(dams)} dams')

    header = {
        'format': 'bikefree-places-1', 'attribution': 'Data © OpenStreetMap contributors (ODbL)' + ('; building footprints © Microsoft (ODbL)' if 'ms' in cfg.get('footprints', ['osm']) else '') + ('; land cover © ESA WorldCover project 2021 (CC BY 4.0)' if cfg.get('landcover') == 'worldcover' else ''),
        # (code review P1: what it was built from — the features file, and the OSM tiles behind it)
        'provenance': provenance.block(__file__, sources, files=[feat_path],
                                       **({'extra': {'osm': feat['provenance']}} if feat.get('provenance') else {})),
        'kinds': KINDS, 'roofs': ROOFS, 'landcoverClasses': names,
        'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': cell, 'nx': nx, 'ny': ny, 'mlat': mlat, 'mlon': mlon,
                      'h': base64.b64encode(lc.tobytes()).decode()},
        'buildings': buildings, 'lifts': lifts, 'power': power, 'dams': dams,
        # [ascenso polish, 12 Dec] the side streets touching the road (tools/fetch_open_landdata.py), for roadside/andenes.js
        **({'streets': json.load(open(os.path.join(ROOT, 'tools', '.cache', f'open-{rid}', 'osm-streets.json')))['streets']}
           if cfg.get('streets') and os.path.exists(os.path.join(ROOT, 'tools', '.cache', f'open-{rid}', 'osm-streets.json')) else {}),
    }
    blob = base64.b64decode(header['landcover']['h'])
    header['landcover']['h'] = {'$bin': [0, len(blob)]}
    js = json.dumps(header, separators=(',', ':'), ensure_ascii=False).encode()
    pad = (4 - (8 + len(js)) % 4) % 4
    data = gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + b'\0' * pad + blob, 9, mtime=0)
    out = os.path.join(ROOT, 'routes', 'scenes', f'{rid}-places.bin.gz')
    open(out, 'wb').write(data)
    print(f'  wrote {os.path.relpath(out, ROOT)} ({len(data) / 1e6:.2f} MB)')


if __name__ == '__main__':
    main()
