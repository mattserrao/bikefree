#!/usr/bin/env python3
"""Bake real elevation around a route into a bundled height grid ("bikefree-terrain-grid-1").

Used by the Big Sur hero map: the stylized renderer draws the real landform (sea cliffs,
the Bixby Creek gorge, Hurricane Point) from this grid, offline, with no tile requests.
Pittsburgh uses it too (inland: "rivers" mode), for Mount Washington's bluff and the hills to the horizon.

  python3 tools/build_terrain_grid.py bigsur
  python3 tools/build_terrain_grid.py pittsburgh

Reads   routes/parks/<id>.gpx, routes/scenes/<id>.json ("terrainBuild": settings; a city's areas share
        one "box" and "lat0" there)
Writes  routes/scenes/<id>-terrain.grid.bin.gz (the binary container in js/terrain-grid.js, gzipped;
        the same JSON header, with the height rows as raw bytes)
Source  AWS Terrain Tiles (terrarium, z14 ≈ 8 m), cached in ~/.cache/bikefree-dem

Layout
  coarse  one grid over the whole box (route + pad), 40 m (every 4th fine sample)
  fine    10 m blocks of 64×64 cells, only where a block lies within `fineM` of the road
  heights uint16 (h - base) / scale, stored as wrapping differences along each row, base64;
          ocean floor clamped to `floorM`
  water   (inland "rivers" mode) a 20 m river mask over the whole box, as run lengths [value, run, …]:
          the hydro-flattened river surfaces (dead flat, near the city's water level) connected to the
          rivers the city's own data maps. The city's land grid covers only the middle of the box.
"""
import base64, io, json, math, os, re, sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from citylib import dem, provenance  # noqa: E402
Z = 14
BASE, SCALE = -100.0, 0.1


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    r = math.radians(lat)
    y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n
    return x, y


NODATA_M = dem.NODATA_M   # Terrain Tiles has holes: whole z14 tiles of -32768 m (near Valbonnais, France)


def fetch(z, x, y):
    # (code review P8: citylib/dem.py — tools/.cache/dem-<z>-<x>-<y>.png, or one already in the old ~/.cache/bikefree-dem)
    h = dem.tile_heights(z, x, y)
    bad = h < NODATA_M
    if bad.any() and z > 10:
        # fill the hole from the coarser parent tile (its quadrant, upsampled ×2)
        parent = fetch(z - 1, x >> 1, y >> 1)
        q = parent[(y & 1) * 128:(y & 1) * 128 + 128, (x & 1) * 128:(x & 1) * 128 + 128]
        up = ndimage.zoom(q, 2, order=1)
        h[bad] = up[bad]
        print(f'  z{z} {x}/{y}: filled {bad.mean() * 100:.0f}% no-data from z{z - 1}')
    return h


class Mosaic:
    """Bilinear elevation lookup over a block of z14 tiles."""
    def __init__(self, north, west, south, east):
        x0, y0 = tile_xy(north, west, Z); x1, y1 = tile_xy(south, east, Z)
        self.tx0, self.ty0 = int(x0), int(y0)
        nx, ny = int(x1) - self.tx0 + 1, int(y1) - self.ty0 + 1
        self.h = np.zeros((ny * 256, nx * 256))
        print(f'  {nx * ny} terrain tiles (z{Z})')
        for j in range(ny):
            for i in range(nx):
                self.h[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = fetch(Z, self.tx0 + i, self.ty0 + j)

    def sample(self, lat, lon):
        lat, lon = np.asarray(lat, float), np.asarray(lon, float)
        x, y = tile_xy_vec(lat, lon)
        px, py = (x - self.tx0) * 256 - .5, (y - self.ty0) * 256 - .5
        px = np.clip(px, 0, self.h.shape[1] - 1.001); py = np.clip(py, 0, self.h.shape[0] - 1.001)
        i, j = px.astype(int), py.astype(int); a, b = px - i, py - j
        H = self.h
        return (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b


def tile_xy_vec(lat, lon):
    n = 2 ** Z
    r = np.radians(lat)
    return (lon + 180) / 360 * n, (1 - np.log(np.tan(r) + 1 / np.cos(r)) / np.pi) / 2 * n


def pack(h, floor):
    """Quantize, then store each row as differences along the row (small numbers: compresses ~3× better)."""
    q = np.clip(np.round((np.maximum(h, floor) - BASE) / SCALE), 0, 65535).astype(np.int64)
    d = np.diff(q, axis=-1, prepend=0)
    return base64.b64encode((d & 0xFFFF).astype('<u2').tobytes()).decode()


def pack_terrain_grid(grid):
    """The binary container (js/terrain-grid.js), gzipped: "BFTG", uint32 header length, header JSON,
    padding to 4 bytes, then the coarse/fine height rows as raw bytes (each `h` → {"$bin": [offset, length]})."""
    import copy, gzip, struct
    header, blobs, offset = copy.deepcopy(grid), [], 0
    for key in ('coarse', 'fine'):
        h = header.get(key, {}).get('h')
        if isinstance(h, str):
            raw = base64.b64decode(h)
            header[key]['h'] = {'$bin': [offset, len(raw)]}
            blobs.append(raw); offset += len(raw)
    js = json.dumps(header, separators=(',', ':')).encode()
    pad = (4 - (8 + len(js)) % 4) % 4
    return gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + b'\0' * pad + b''.join(blobs), 9, mtime=0)


def main():
    rid = sys.argv[1] if len(sys.argv) > 1 else 'bigsur'
    scene = json.loads((ROOT / f'routes/scenes/{rid}.json').read_text())
    cfg = {'padM': 6000, 'coarseM': 40, 'fineM': 900, 'fineCellM': 10, 'floorM': -45, 'seaBelowM': 3.0, **scene.get('terrainBuild', {})}
    gpx = (ROOT / scene.get('terrainBuild', {}).get('gpx', f'routes/parks/{rid}.gpx')).read_text()
    pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', gpx)])
    lat0 = cfg.get('lat0', pts[:, 0].mean())
    mlat, mlon = 111320.0, 111320.0 * math.cos(math.radians(lat0))
    pad = cfg['padM']
    north, south = pts[:, 0].max() + pad / mlat, pts[:, 0].min() - pad / mlat
    west, east = pts[:, 1].min() - pad / mlon, pts[:, 1].max() + pad / mlon
    if cfg.get('box'):
        # a city of areas (PLAN 5.4): every area's grid on one box and lattice ("box": [north, west, south, east],
        # "lat0"), so their heights are the same samples; only the fine blocks near each area's own line differ
        north, west, south, east = cfg['box']
    print(f'{rid}: box {north:.4f} {west:.4f} → {south:.4f} {east:.4f}')
    M = Mosaic(north, west, south, east)

    # One 10 m master raster over the box, then fix the sea: the source fills the near-shore ocean
    # with flat 0–3 m "land". Sea = low ground connected to the open ocean (west edge); it gets a
    # gently shelving sea floor so the water shader can shade shallows and break surf on the shore.
    fm = cfg['fineCellM']
    fnx, fny = int((east - west) * mlon / fm) + 1, int((north - south) * mlat / fm) + 1
    east, south = west + (fnx - 1) * fm / mlon, north - (fny - 1) * fm / mlat
    LO, LA = np.meshgrid(west + np.arange(fnx) * fm / mlon, north - np.arange(fny) * fm / mlat)
    H = M.sample(LA, LO)
    if cfg.get('bareEarthM'): H = dem.bare_earth(H, fm, cfg['bareEarthM'])   # ([france] a city's roofs shaved off)
    # [peru-bolivia] a needle in the elevation model (bad pixels: 900 m high at Chuspipata) goes to the ground round it
    if cfg.get('despikeM'):
        small = H[::5, ::5]; med = ndimage.median_filter(small, 13); bad = ndimage.binary_dilation(np.abs(small - med) > cfg['despikeM'], iterations=6)
        if bad.any(): m = np.kron(med, np.ones((5, 5)))[:H.shape[0], :H.shape[1]]; b = np.kron(bad, np.ones((5, 5), bool))[:H.shape[0], :H.shape[1]]; m = ndimage.gaussian_filter(m, 8); w = np.clip(ndimage.gaussian_filter(b.astype(float), 6), 0, 1); H = H * (1 - w) + m * w; print(f'  needles taken out: {b.sum()} cells')
    # [peru-bolivia] a flat the model ripples (a salt pan): all ground below `fromM` goes to `level`, easing back to the model by `toM`
    if cfg.get('flatten'): F = cfg['flatten']; q = np.clip((H - F['fromM']) / (F['toM'] - F['fromM']), 0, 1); H = F['level'] * (1 - q) + H * q
    for k in cfg.get('caps', []): b = k['box']; m = (LA > b[0]) & (LO > b[1]) & (LA < b[2]) & (LO < b[3]); H = np.where(m, np.minimum(H, k['m'] + np.maximum(0, H - k['m']) * .02), H)   # [colombia 2] a flat city whose towers the elevation model took for hills: the ground in the box no higher than this
    # [pittsburgh] a side with a view: the ground beside the road no higher than the road, falling away from it: [[[lat, lon, ele], …] along the edge, out to m, slope]
    for q in cfg.get('openSides', []):
        P = np.array(q['points'], float); X, Y = P[:, 1] * mlon, P[:, 0] * mlat; best = np.full(H.shape, 1e9); lim = np.full(H.shape, 1e9)
        for x, y, e, nx, ny in zip(X, Y, P[:, 2], P[:, 3], P[:, 4]):
            dx, dy = LO * mlon - x, LA * mlat - y; out = dx * nx + dy * ny; d = np.hypot(dx, dy); m = (d < best) & (out > 1) & (out < q['outM']); best[m] = d[m]; lim[m] = (e - .6 - np.maximum(0, out - 9) * q['slope'])[m]
        if q.get('maxCutM'): lim = np.maximum(lim, H - q['maxCutM'] * np.clip(2 - 2 * best / q['outM'], 0, 1))   # [new regions 2] (a shoulder shaved off, never a pit dug: at most this deep, less towards the far edge)
        n0 = int((H > lim).sum()); H = np.minimum(H, lim); print(f'  opened to the view: {n0} cells')
    if cfg.get('spotHeights'): H = dem.to_spots(H, LA, LO, cfg['spotHeights'], cfg.get('spotReachM', 420))
    if cfg.get('walledRiver'): H = dem.walled_river(H, LA, LO, cfg['walledRiver'])
    if cfg.get('rivers'):
        water = rivers(H, LA, LO, scene, cfg)
        finish(rid, cfg, pts, gpx, M, H, north, west, south, east, fnx, fny, mlat, mlon, water)
        return
    # ([hetchhetchy] a reservoir the elevation tiles flattened at two levels — a seam between two sources, 2.7 m — set to
    #  one: "lakeLevels": [{ "lat", "lon", "level", "belowM", "aboveM" }], the connected surface round the seed point)
    for L in cfg.get('lakeLevels', []):
        band = (H > L['level'] - L.get('belowM', 4)) & (H < L['level'] + L.get('aboveM', .6))
        lab, _ = ndimage.label(band)
        sy, sx = int((north - L['lat']) * mlat / fm), int((L['lon'] - west) * mlon / fm)
        if lab[sy, sx]:
            comp = lab == lab[sy, sx]
            H[comp] = L['level']
            print(f"  lake level {L['level']} m set over {comp.sum() * fm * fm / 1e4:.0f} ha")
        # "toLine": [[lat, lon], [lat, lon]] (a dam's crest): the water brought up to it — low ground within "toLineM"
        # of the line on the seed's side (the bank the DEM leaves between a dam's face and its reservoir) set to the level
        if L.get('toLine'):
            (a0, o0), (a1, o1) = L['toLine'][0], L['toLine'][-1]
            ky = 111320.0; kx = ky * np.cos(np.radians(a0))
            ux, uy = (o1 - o0) * kx, (a1 - a0) * ky; ln = np.hypot(ux, uy); ux, uy = ux / ln, uy / ln
            px, py = (LO - o0) * kx, (LA - a0) * ky
            along, side = px * ux + py * uy, px * -uy + py * ux
            seed = ((L['lon'] - o0) * kx) * -uy + ((L['lat'] - a0) * ky) * ux
            near = (np.sign(side) == np.sign(seed)) & (np.abs(side) < L.get('toLineM', 40)) & (along > L.get("toLineFromM", -10)) & (along < ln + 10)
            fill = near & (H < L['level'] + L.get('toLineAboveM', 12))
            H[fill] = L['level']
            print(f"  lake brought up to its dam: {fill.sum()} cells")
            # "gorge": { floorM, halfM, wall, lengthM } — the river's gorge below the dam carved out of the elevation
            # model, which has the dam itself in it (a ramp of fill where the downstream face stands): a floor halfM
            # either side of the dam's middle, walls rising `wall` m per m out to the abutments, for lengthM downstream
            G = L.get('gorge')
            if G:
                down = (np.sign(side) == -np.sign(seed)) & (np.abs(side) < G.get('lengthM', 300)) & (along > -5) & (along < ln + 5)
                g = G['floorM'] + np.maximum(0, np.abs(along - ln / 2) - G.get('halfM', 15)) * G.get('wall', 1.5) + np.abs(side) * G.get('fallM', .01)
                cut = down & (g < H)
                H[cut] = g[cut]
                print(f"  the gorge below the dam carved: {cut.sum()} cells")
            # "abutments": { crestM, flatM, slope } — rock shoulders the dam's ends are set into: beyond each end of the
            # crest line the ground is raised to the crest (out to flatM from the end), then falls away `slope` m per m
            # (the elevation model has the reservoir and the gorge right up to the line's ends: the dam stood free)
            A = L.get('abutments')
            if A:
                crest, flat, sl = A['crestM'], A.get('flatM', 30), A.get('slope', .7)
                d0 = np.hypot(px, py)                                  # from the south end
                d1 = np.hypot(px - ux * ln, py - uy * ln)              # from the north end
                beyond = np.where(along < 0, d0, np.where(along > ln, d1, np.abs(side)))
                rise = crest - np.maximum(0, beyond - flat) * sl
                ends = (along < 8) | (along > ln - 8)
                up = ends & (rise > H) & (beyond < flat + 60)
                H[up] = rise[up]
                print(f"  abutments raised: {up.sum()} cells")
    if cfg.get('coastline'):
        H = coast_sea(rid, cfg, H, LA, LO, north, west, south, east, mlat, mlon)
        if cfg.get('seaSpots'):   # [norway] a causeway: the ground under a road that the coast's lines leave in the sea, [[lat, lon, the road's height]]
            n0 = 0
            for la, lo, e in cfg['seaSpots']:
                j, i = int((north - la) * mlat / fm), int((lo - west) * mlon / fm); r = 4; sl = (slice(max(0, j - r), j + r + 1), slice(max(0, i - r), i + r + 1)); d = np.hypot((LA[sl] - la) * mlat, (LO[sl] - lo) * mlon)
                top = e - .25 - np.maximum(0, d - 13) * .3; m = (H[sl] < top) & (H[sl] < .8) & (d < 27) & (top > .4); H[sl] = np.where(m, top, H[sl]); n0 += int(m.sum())
            print(f"  causeways raised: {n0} cells")
    for b in cfg.get('levels', []):   # [greece] a levelled site: [lat, lon, bearing, length m, half width m, height]: a stadium's floor, its box running from the point along the bearing
        la0, lo0, brg, ln, hw, lv = b; t = math.radians(brg); X, Y = (LO - lo0) * mlon, (LA - la0) * mlat; u, v = X * math.sin(t) + Y * math.cos(t), np.abs(X * math.cos(t) - Y * math.sin(t))
        ins = (u > -14) & (u < ln) & (v < hw); H[ins] = lv; print(f"  levelled: {int(ins.sum())} cells")
    for mt in cfg.get('moats', []):   # [japan] a castle's tidal moat: sea between two boxes [south, west, north, east], clear of the road by clearM
        box = lambda b: (LA > b[0]) & (LA < b[2]) & (LO > b[1]) & (LO < b[3])
        ring = box(mt['outer']) & ~box(mt['inner'])
        for p in pts[::2]: ring &= np.hypot((LA - p[0]) * mlat, (LO - p[1]) * mlon) > mt.get('clearM', 16)
        H[ring] = mt.get('bedM', -2.5); print(f"  moat: {int(ring.sum())} cells")
    if cfg.get('lakes'):
        del LA, LO
        osm = osm_water(rid, cfg, H.shape, north, west, mlat, mlon, pts) if cfg.get('osmWater') else None
        for la, lo, level in cfg.get('riverPools', []) if osm else []:   # [japan] a mapped river reach held flat at a level (a weir's pool under a bridge): [lat, lon (inside it), m]
            k = osm[0][int((north - la) * mlat / fm), int((lo - west) * mlon / fm)]
            if not k: print(f'  river pool {la}, {lo}: no mapped water there'); continue
            m = osm[0] == k; near = ndimage.binary_dilation(m, iterations=2); H[m] = level; H[near & ~m] = np.maximum(H[near & ~m], level + .5)
            cfg.setdefault('lakeLevels', []).append({'lat': la, 'lon': lo, 'level': level})
        if cfg.get('mapLakes'): map_lakes(rid, cfg, H, pts, south, north, west, east, mlat, mlon)
        if cfg.get('waterFile'):   # [new regions] a lagoon the map holds only in pieces: its shore joined, { level, rings: [[[lat, lon], …], …] }; name it in lakeLevels too
            from PIL import ImageDraw
            whole = json.load(open(ROOT / cfg['waterFile'])); fm_ = cfg['fineCellM']      # ([bealach treatment] "pools": [{ level, rings }, …]: more of them, each at its own level)
            for wf in [whole, *whole.get('pools', [])]:
                im = Image.new('L', (H.shape[1], H.shape[0]), 0)
                for ring in wf['rings']: ImageDraw.Draw(im).polygon([((lo - west) * mlon / fm_, (north - la) * mlat / fm_) for la, lo in ring], fill=1)
                w = np.asarray(im) > 0; near = np.zeros(H.shape, bool)
                for p in pts: near[int((north - p[0]) * mlat / fm_), int((p[1] - west) * mlon / fm_)] = True
                w &= ndimage.distance_transform_edt(~near) * fm_ > 9; H[~w & (H < wf['level'] + .6) & (ndimage.distance_transform_edt(~w) * fm_ < 160)] = wf['level'] + .6; H[w] = wf['level']; print(f'  lagoon laid: {int(w.sum())} cells')
        ids, lakes = find_lakes(H, cfg, north, west, mlat, mlon, osm, pts)
        finish(rid, cfg, pts, gpx, M, H, north, west, south, east, fnx, fny, mlat, mlon, ids, lakes)
        return
    if cfg.get('inland'):   # [peru-bolivia] no sea and no lakes to look for (a salt pan is as flat as either)
        finish(rid, cfg, pts, gpx, M, H, north, west, south, east, fnx, fny, mlat, mlon, None)
        return
    low = H < cfg['seaBelowM']
    lab, _ = ndimage.label(low)
    edge = np.unique(lab[:, 0]); edge = edge[edge > 0]
    sea = np.isin(lab, edge)
    sea = ndimage.binary_closing(ndimage.binary_opening(sea, iterations=2), iterations=2)
    sea[:, 0] = True
    # islands of flat fill out at sea (rectangular source seams) are sea too; real rocks stand tall
    land, n = ndimage.label(~sea)
    tall = ndimage.maximum(H, land, index=np.arange(1, n + 1))
    sizes = ndimage.sum(np.ones_like(H), land, index=np.arange(1, n + 1))
    main = 1 + int(np.argmax(sizes))
    drop = [i + 1 for i in range(n) if i + 1 != main and tall[i] < 12]
    sea |= np.isin(land, drop)
    offshore = ndimage.distance_transform_edt(sea) * fm
    noise = ndimage.gaussian_filter(np.random.default_rng(7).standard_normal(H.shape), 12) * 30
    floor = -(1.2 + np.minimum(offshore * .055 + np.maximum(noise, -1), -cfg['floorM'] - 1.2))
    H = np.where(sea, np.minimum(floor, -0.6), np.maximum(H, 0.4))
    print(f'  master {fnx}×{fny} @ {fm} m; sea {sea.mean() * 100:.0f}% of the box')
    finish(rid, cfg, pts, gpx, M, H, north, west, south, east, fnx, fny, mlat, mlon, None)


def coast_sea(rid, cfg, H, LA, LO, north, west, south, east, mlat, mlon):
    """[italy, 15 Dec] terrainBuild.coastline: the sea beside a real-mountain route (Liguria's Riviera), from OSM's mapped
    coastline: the elevation tiles blend sea-floor depths into the first 50-100 m of land there, so the road itself read
    5 m under water. The coast's lines (ways: land on the left) are drawn as a barrier; what connects to the box's
    seaward edge ("coastline": "s" | "n" | "e" | "w") is sea: a shelving floor; land is held above 1.2 m."""
    from PIL import ImageDraw
    from citylib import net
    fm = cfg['fineCellM']
    path = ROOT / 'tools' / '.cache' / f'coastline-{rid}.json'
    if not path.exists():
        import urllib.parse
        q = f'[out:json][timeout:80];way["natural"="coastline"]({south - .02:.3f},{west - .02:.3f},{north + .02:.3f},{east + .02:.3f});out geom;'
        net.download('https://maps.mail.ru/osm/tools/overpass/api/interpreter?' + urllib.parse.urlencode({'data': q}), str(path))
    ways = json.loads(path.read_text())['elements']
    if cfg.get('harbours'):   # [australia] a harbour OSM maps as water areas, not as coastline (Port Jackson): their outlines are shore lines too, and seaPoints says which side is water
        hp = ROOT / 'tools' / '.cache' / f'harbours-{rid}.json'
        if not hp.exists():
            import urllib.parse
            q = f'[out:json][timeout:120];relation["water"="harbour"]({south:.3f},{west:.3f},{north:.3f},{east:.3f});out geom;'
            net.download('https://maps.mail.ru/osm/tools/overpass/api/interpreter?' + urllib.parse.urlencode({'data': q}), str(hp))
        ways = ways + [m for r in json.loads(hp.read_text())['elements'] for m in r.get('members', []) if m.get('geometry')]
    img = Image.new('L', (H.shape[1], H.shape[0]), 0)
    draw = ImageDraw.Draw(img)
    for w in ways:
        draw.line([((p['lon'] - west) * mlon / fm, (north - p['lat']) * mlat / fm) for p in w['geometry']], fill=1, width=2)
    line = np.asarray(img) > 0
    lab, _ = ndimage.label(~line)
    at = lambda la, lo: lab[int((north - la) * mlat / fm), int((lo - west) * mlon / fm)]
    edge = np.array([at(*p) for p in cfg['seaPoints']]) if cfg['coastline'] == 'points' else {'s': lab[-1], 'n': lab[0], 'e': lab[:, -1], 'w': lab[:, 0]}[cfg['coastline']]   # ("points": a channel with land on every side of the box)
    n = np.bincount(edge[edge > 0]).argmax()
    sea = lab == n
    if cfg.get('coastlineAll'):   # [norway] fjord arms and sounds cut off by the box's edge or a causeway: every part between the coast's lines that lies at sea level
        cnt = np.bincount(lab.ravel()); low = np.bincount(lab.ravel(), weights=(H < .35).ravel()); more = np.flatnonzero((cnt > 60) & (low > .8 * cnt)); more = more[more > 0]
        sea = np.isin(lab, np.append(more, n)); print(f'  coastline: {len(more)} parts at sea level')
    for la, lo in cfg.get('seaPoints', []):   # [australia] a harbour named by a point on it (Sydney: the tiles hold it a metre or two above the sea)
        sea |= lab == lab[int((north - la) * mlat / fm), int((lo - west) * mlon / fm)]
    sea = ndimage.binary_dilation(sea, iterations=1)
    if cfg.get('lagoonsAtSea'):   # [colombia 2] mapped water on a low coast stands at sea level (Cartagena's lagoons: the tiles held them at 4 m, over the road)
        from japan_scenes import line as _line
        road = [(p[0], p[1]) for p in _line(rid)]; m = osm_water(rid, cfg, H.shape, north, west, mlat, mlon, road)[0] > 0
        for la, lo in road: j, i = int((north - la) * mlat / fm), int((lo - west) * mlon / fm); m[max(0, j - 1):j + 2, max(0, i - 1):i + 2] = False
        sea |= m; print(f'  lagoons at sea level: {int(m.sum())} cells')
    offshore = ndimage.distance_transform_edt(sea) * fm
    inland = ndimage.distance_transform_edt(~sea) * fm
    noise = ndimage.gaussian_filter(np.random.default_rng(7).standard_normal(H.shape), 12) * 30
    floor = -(1.2 + np.minimum(offshore * .055 + np.maximum(noise, -1), -cfg['floorM'] - 1.2))
    out = np.where(sea, np.minimum(floor, -.6), np.maximum(H, np.minimum(1.2 + inland * .03, cfg.get('lowLandM', 4))))
    from region_kit import line as _road   # [region toolbox, 18 Dec] a wrong edge drowns the land: say so here, not in a photo
    wet = [k * 10 for k, p in enumerate(_road(rid)) if sea[int((north - p[0]) * mlat / fm), int((p[1] - west) * mlon / fm)]]
    if len(wet) > 60: print(f'  !! the sea covers {len(wet) / 100:.1f} km of the road (from {wet[0]} m): choose another "coastline" edge, or "points" with seaPoints')
    if os.environ.get('BF_SEA_PNG'): Image.fromarray((lab % 200 + 55).astype(np.uint8) * (~sea) + (sea * 20).astype(np.uint8)).save(os.environ['BF_SEA_PNG']); print('  box', north, west, fm)   # (a look at the mask)
    print(f'  coastline: {len(ways)} ways, sea {sea.mean() * 100:.0f}% of the box')
    return out


def rivers(H, LA, LO, scene, cfg):
    """Inland: rivers are the dead-flat surfaces near the city's water level that touch its mapped rivers."""
    city = json.loads((ROOT / scene['cityData']).read_text())
    level = city['waterLevelM']
    g, L = city['grid'], city['land']
    land = np.zeros(L['nx'] * L['ny'], np.uint8)
    k = 0
    for v, n in zip(L['rle'][0::2], L['rle'][1::2]): land[k:k + n] = v; k += n
    land = land.reshape(L['ny'], L['nx'])
    # city land cell under each master cell (or -1 outside the city's box)
    u = np.round((LO - g['west']) / (g['east'] - g['west']) * (L['nx'] - 1)).astype(int)
    v = np.round((g['north'] - LA) / (g['north'] - g['south']) * (L['ny'] - 1)).astype(int)
    inside = (u >= 0) & (v >= 0) & (u < L['nx']) & (v < L['ny'])
    mapped = np.zeros(H.shape, bool)
    mapped[inside] = land[v[inside], u[inside]] == 3
    span = ndimage.maximum_filter(H, 5) - ndimage.minimum_filter(H, 5)
    flat = (span < cfg.get('flatM', .35)) & (np.abs(H - level) < cfg.get('poolsM', 5))
    flat = ndimage.binary_opening(flat, iterations=2) | mapped
    lab, _ = ndimage.label(flat)
    keep = np.unique(lab[mapped]); keep = keep[keep > 0]
    water = np.isin(lab, keep)
    # the next pools up and down the rivers (beyond the locks) aren't connected: any large surface that is
    # dead flat (hydro-flattened water) within a few metres of the city's level is river too
    pool = (span < .12) & (np.abs(H - level) < cfg.get('otherPoolsM', 9))
    plab, n = ndimage.label(ndimage.binary_opening(pool, iterations=2))
    if n:
        size = ndimage.sum(np.ones_like(H), plab, index=np.arange(1, n + 1))
        big = np.flatnonzero(size >= cfg.get('poolCells', 2000)) + 1
        water |= np.isin(plab, big)
    water = ndimage.binary_closing(water, iterations=3)
    water[inside] = mapped[inside]   # inside the city's box its own (OSM) rivers are the truth
    print(f'  rivers: {water.mean() * 100:.1f}% of the box is water (level {level} m)')
    return water


def map_lakes(rid, cfg, H, pts, south, north, west, east, mlat, mlon):
    """[region toolbox, 18 Dec] terrainBuild.mapLakes: every lake on the map of minLakeHa or more, whole, laid flat at its own height. Where the elevation
    tiles come from radar (the far south, the Himalaya) a lake is a rough field and find_lakes sees none: Torres del Paine had no lakes at all."""
    from PIL import ImageDraw
    import urllib.parse
    from citylib import net
    path = ROOT / 'tools' / '.cache' / f'lakes-{rid}.json'; fm = cfg['fineCellM']
    if not path.exists():
        q = f'[out:json][timeout:120];(way["natural"="water"]["water"!~"river|stream|canal"]({south:.3f},{west:.3f},{north:.3f},{east:.3f});relation["natural"="water"]["water"!~"river|stream|canal"]({south:.3f},{west:.3f},{north:.3f},{east:.3f}););out geom;'
        net.download('https://maps.mail.ru/osm/tools/overpass/api/interpreter?' + urllib.parse.urlencode({'data': q}), str(path))
    def rings(parts):
        parts, out = [[(p['lon'], p['lat']) for p in g] for g in parts if g and len(g) > 1], []
        while parts:
            r = parts.pop()
            while r[0] != r[-1]:
                k = next((i for i, p in enumerate(parts) if r[-1] in (p[0], p[-1])), None)
                if k is None: break
                p = parts.pop(k); r += (p if p[0] == r[-1] else p[::-1])[1:]
            if r[0] == r[-1] and len(r) > 3: out.append(r)
        return out
    from region_kit import line; R_ = line(rid); ele = [p[2] for p in R_]; road = [(int((north - p[0]) * mlat / fm), int((p[1] - west) * mlon / fm)) for p in R_]; n = 0
    dense = [(int((north - la) * mlat / fm), int((lo - west) * mlon / fm)) for p, q in zip(R_, R_[1:]) for k in (0, .25, .5, .75) for la, lo in [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)]]
    for e in json.loads(path.read_text())['elements']:
        if (e.get('tags') or {}).get('name') in cfg.get('mapLakesSkip', ()): continue      # ([Skaneateles, 24 Dec 2026] a group drawn as one shape, "Finger Lakes": it laid every lake at the lowest one's level)
        outer = rings([e['geometry']]) if e['type'] == 'way' else rings([m.get('geometry') for m in e.get('members', []) if m.get('role') != 'inner'])
        inner = [] if e['type'] == 'way' else rings([m.get('geometry') for m in e.get('members', []) if m.get('role') == 'inner'])
        if not outer: continue
        px = lambda r: [((lo - west) * mlon / fm, (north - la) * mlat / fm) for lo, la in r]; img = Image.new('L', (H.shape[1], H.shape[0]), 0); d = ImageDraw.Draw(img)
        for r in outer: d.polygon(px(r), fill=1)
        for r in inner: d.polygon(px(r), fill=0)
        m = np.asarray(img) > 0
        if m.sum() * fm * fm / 1e4 < cfg.get('minLakeHa', 4): continue
        if cfg.get('lakeClearM'):      # ([hanoi treatment, 23 Dec 2026] a road along the very shore: no water nearer to it than this; opt-in)
            dry = np.ones(H.shape, bool); [dry.__setitem__((j, i), False) for j, i in dense]; bank = m & (ndimage.distance_transform_edt(dry) * fm < cfg['lakeClearM']); m &= ~bank
        else: bank = None
        level = float(np.percentile(H[m], 30)); near = ndimage.binary_dilation(m, iterations=6); low = [e_ for e_, (j, i) in zip(ele, road) if 0 <= j < H.shape[0] and 0 <= i < H.shape[1] and near[j, i]]
        if low: level = min(level, min(low) - 1.5)
        level = cfg.get('mapLakeLevels', {}).get((e.get('tags') or {}).get('name'), level)      # ([Hunza, 22 Dec 2026] a lake younger than the survey: Attabad's floor is still the old valley there)
        rim = ndimage.binary_dilation(m, iterations=2) & ~m; H[rim] = np.maximum(H[rim], level + .4); H[m] = level; core = np.argwhere(ndimage.binary_erosion(m, iterations=3) if m.sum() > 400 else m)
        if bank is not None: 
            far_ = ndimage.distance_transform_edt(dry); lie = np.zeros(H.shape); [lie.__setitem__((j, i), e_) for e_, (j, i) in zip(ele, road) if 0 <= j < H.shape[0] and 0 <= i < H.shape[1]]
            d2, i2 = ndimage.distance_transform_edt(lie == 0, return_indices=True); top = lie[i2[0], i2[1]]; shore = (far_ * fm < 46) & (ndimage.distance_transform_edt(~m) * fm < 46) & ~m      # (from the road down to the water: no mound of radar heights between them)
            H[shore] = np.clip(H[shore], level + .5, np.maximum(level + .6, top[shore] - .35 - np.maximum(0, far_[shore] * fm - 9) * .12)); H[bank] = np.maximum(H[bank], level + .5)
        if len(core): j, i = core[len(core) // 2]; cfg.setdefault('lakeLevels', []).append({'lat': north - (j + .5) * fm / mlat, 'lon': west + (i + .5) * fm / mlon, 'level': level}); n += 1
    print(f'  lakes from the map: {n} laid flat')


def osm_water(rid, cfg, shape, north, west, mlat, mlon, pts):
    """Mapped water (tools/fetch_osm_corridor.py) on the master grid, and where the map was fetched (the
    corridor): inside it a flat basin is a lake only if the map has water there, and takes the map's name."""
    from PIL import ImageDraw
    path = ROOT / 'tools' / '.cache' / f'osm-{rid}' / 'features.json'
    if not path.exists():
        print('  (no OSM features: run tools/fetch_osm_corridor.py first; lakes unchecked)')
        return None
    feat = json.loads(path.read_text())
    fm = cfg['fineCellM']
    to_px = lambda la, lo: ((lo - west) * mlon / fm, (north - la) * mlat / fm)
    img = Image.new('I', (shape[1], shape[0]), 0)
    draw = ImageDraw.Draw(img)
    names = {}
    for a in feat['areas']:
        t = a['tags']
        if t.get('natural') == 'water' or t.get('water') in ('lake', 'reservoir', 'pond', 'basin'):
            k = len(names) + 1
            names[k] = t.get('name')
            draw.polygon([to_px(la, lo) for la, lo in a['ring']], fill=k)
    water = np.asarray(img)
    covered = np.zeros(shape, bool)
    for la, lo in pts[::10]:
        x, y = to_px(la, lo)
        if 0 <= int(y) < shape[0] and 0 <= int(x) < shape[1]: covered[int(y), int(x)] = True
    corridor = (cfg.get('osmCorridorM') or 1500) - 300
    covered = ndimage.distance_transform_edt(~covered) * fm < corridor
    print(f'  OSM water: {len(names)} mapped water areas')
    return water, names, covered


def find_lakes(H, cfg, north, west, mlat, mlon, osm=None, pts=None):
    """Inland mountains: lakes are the hydro-flattened surfaces — connected, dead-flat areas that sit in a
    basin (the ground rises all round). Each gets its own level. Returns a lake-id raster (0 = land) and the list."""
    fm = cfg['fineCellM']
    span = ndimage.maximum_filter(H, 3) - ndimage.minimum_filter(H, 3)
    flat = ndimage.binary_opening(span < cfg.get('flatM', .08), iterations=1)
    lab, n = ndimage.label(flat)
    if not n: return np.zeros(H.shape, np.uint8), []
    size = ndimage.sum(np.ones_like(H), lab, index=np.arange(1, n + 1)) * fm * fm / 1e4   # hectares
    names = cfg.get('lakeNames', [])
    ids, lakes = np.zeros(H.shape, np.uint8), []
    for k in np.argsort(-size):
        if size[k] < cfg.get('minLakeHa', 4) or len(lakes) >= 250: break
        comp = lab == k + 1
        ys, xs = np.nonzero(comp)
        y0, y1, x0, x1 = max(ys.min() - 12, 0), ys.max() + 13, max(xs.min() - 12, 0), xs.max() + 13
        sub, hs = comp[y0:y1, x0:x1], H[y0:y1, x0:x1]
        level = float(np.median(hs[sub]))
        if cfg.get('coastline') and level < .5: continue   # [italy] the sea floor is not a lake
        # [italy] a lake set by lakeLevels (its seed point inside) is taken as given: no basin or map check
        forced = any(comp[min(H.shape[0] - 1, max(0, int((north - L['lat']) * mlat / fm))), min(H.shape[1] - 1, max(0, int((L['lon'] - west) * mlon / fm)))] for L in cfg.get('lakeLevels', []))
        sub = ndimage.binary_dilation(sub, iterations=2) & (np.abs(hs - level) < .2)
        ring = ndimage.binary_dilation(sub, iterations=8) & ~ndimage.binary_dilation(sub, iterations=3)
        if not forced and ring.any() and np.mean(hs[ring] > level + .25) < .6: continue   # a flat field or river, not a basin
        sub = ndimage.binary_closing(sub, iterations=2) & (hs < level + .6)
        if cfg.get('lakeOffRoadM') and pts is not None:   # [norway] on a low coast the flat ground under a road reads as a lake: none that the road would cross
            py, px, d = ((north - pts[:, 0]) * mlat / fm).astype(int) - y0, ((pts[:, 1] - west) * mlon / fm).astype(int) - x0, ndimage.distance_transform_edt(~sub) * fm
            ok = (py >= 0) & (py < sub.shape[0]) & (px >= 0) & (px < sub.shape[1])
            if ok.any() and d[py[ok], px[ok]].min() < cfg['lakeOffRoadM']: continue
        osm_name = None
        if osm is not None and not forced:
            water, wnames, covered = osm
            ow, oc = water[y0:y1, x0:x1][sub], covered[y0:y1, x0:x1][sub]
            if oc.mean() > .5 and (ow > 0).mean() < .3: continue   # inside the mapped corridor, but the map has no water here
            if (ow > 0).any(): osm_name = wnames.get(int(np.bincount(ow[ow > 0]).argmax()))
        ids[y0:y1, x0:x1][sub & (ids[y0:y1, x0:x1] == 0)] = len(lakes) + 1
        lat, lon = north - ys.mean() * fm / mlat, west + xs.mean() * fm / mlon
        lake = {'id': len(lakes) + 1, 'level': round(level, 2), 'areaHa': round(float(sub.sum() * fm * fm / 1e4), 1),
                'lat': round(lat, 5), 'lon': round(lon, 5)}
        if osm_name: lake['name'] = osm_name
        for name, la, lo in ([] if osm_name else names):
            if math.hypot((la - lat) * mlat, (lo - lon) * mlon) < cfg.get('nameRadiusM', 2500) and not any(l.get('name') == name for l in lakes):
                lake['name'] = name; break
        lakes.append(lake)
    print(f'  lakes: {len(lakes)} ({(ids > 0).mean() * 100:.1f}% of the box)')
    for l in lakes[:12]: print(f"    {l.get('name', '(unnamed)'):24s} {l['areaHa']:8.1f} ha  level {l['level']:7.1f} m")
    return ids, lakes


def finish(rid, cfg, pts, gpx, M, H, north, west, south, east, fnx, fny, mlat, mlon, water, lakes=None):
    fm = cfg['fineCellM']

    # coarse grid (every k-th master sample)
    k = max(1, round(cfg['coarseM'] / fm))
    coarse = H[::k, ::k]
    cny, cnx = coarse.shape
    print(f'  coarse {cnx}×{cny} @ {k * fm} m, {coarse.min():.0f}–{coarse.max():.0f} m')

    # fine blocks near the road (blocks share their edge row/column)
    B = 64
    bnx, bny = (fnx - 2) // B + 1, (fny - 2) // B + 1
    Hp = np.pad(H, ((0, bny * B + 1 - fny), (0, bnx * B + 1 - fnx)), mode='edge')
    rx = (pts[::3, 1] - west) * mlon; rz = (north - pts[::3, 0]) * mlat
    blocks, data = [], []
    for bj in range(bny):
        for bi in range(bnx):
            cx, cz = (bi + .5) * B * fm, (bj + .5) * B * fm
            d = np.min(np.maximum(np.abs(rx - cx) - B * fm / 2, 0) ** 2 + np.maximum(np.abs(rz - cz) - B * fm / 2, 0) ** 2)
            if math.sqrt(d) > cfg['fineM']: continue
            blocks.append(bj * bnx + bi)
            data.append(Hp[bj * B:bj * B + B + 1, bi * B:bi * B + B + 1])
    fine = np.stack(data)
    print(f'  fine {len(blocks)} blocks of {B}×{B} @ {fm} m ({len(blocks) * (B * fm / 1000) ** 2:.0f} km²)')

    out = {
        'format': 'bikefree-terrain-grid-1', 'rowDelta': True,
        'attribution': 'Elevation: AWS Terrain Tiles (USGS 3DEP, NOAA and others)',
        'provenance': provenance.block(__file__, [dem.SOURCE], map_id=f'scene-{rid}', box=(south, west, north, east)),
        'north': north, 'west': west, 'south': south, 'east': east,
        'base': BASE, 'scale': SCALE, 'floorM': cfg['floorM'],
        'coarse': {'nx': cnx, 'ny': cny, 'step': k, 'h': pack(coarse, cfg['floorM'])},
        'fine': {'cellM': fm, 'block': B, 'bnx': bnx, 'bny': bny, 'nx': fnx, 'ny': fny,
                 'blocks': blocks, 'h': pack(fine, cfg['floorM'])},
    }
    if lakes is not None:
        # lake ids on a 20 m raster (run lengths; the lake bed is pressed down at load time; a route's own 'lakeStep': 1 keeps every cell)
        ls = cfg.get('lakeStep', 2)
        w = water[::ls, ::ls].astype(int).ravel()
        edges = np.flatnonzero(np.diff(w)) + 1
        starts = np.concatenate([[0], edges]); runs = np.diff(np.concatenate([starts, [len(w)]]))
        out['lakes'] = {'cellM': fm * ls, 'nx': water[::ls, ::ls].shape[1], 'ny': water[::ls, ::ls].shape[0],
                        'rle': [int(x) for pair in zip(w[starts], runs) for x in pair], 'list': lakes}
    elif water is not None:
        w = water[::2, ::2].astype(int).ravel() if fm == 10 else water.astype(int).ravel()
        edges = np.flatnonzero(np.diff(w)) + 1
        starts = np.concatenate([[0], edges]); runs = np.diff(np.concatenate([starts, [len(w)]]))
        out['water'] = {'cellM': fm * 2 if fm == 10 else fm, 'nx': water[::2, ::2].shape[1] if fm == 10 else fnx,
                        'ny': water[::2, ::2].shape[0] if fm == 10 else fny,
                        'rle': [int(x) for pair in zip(w[starts], runs) for x in pair]}
    path = ROOT / f'routes/scenes/{rid}-terrain.grid.bin.gz'
    path.write_bytes(pack_terrain_grid(out))
    print(f'  wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1e6:.1f} MB)')

    # Report spans where the real ground drops well below the road: bridges to add to the scene.
    r = np.array([(float(a), float(b), float(c)) for a, b, c in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)', gpx)])
    g = M.sample(r[:, 0], r[:, 1])   # raw source (before the sea fix)
    dist = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r[:, 0]) * mlat, np.diff(r[:, 1]) * mlon))])
    low = (r[:, 2] - g) > 8
    k = 0
    while k < len(low):
        if low[k]:
            e = k
            while e + 1 < len(low) and low[e + 1]: e += 1
            print(f'  ground below road {dist[k]:.0f}–{dist[e]:.0f} m (max {np.max(r[k:e + 1, 2] - g[k:e + 1]):.0f} m) at {r[k, 0]:.5f},{r[k, 1]:.5f}')
            k = e + 1
        else: k += 1


if __name__ == '__main__':
    main()
